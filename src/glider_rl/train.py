"""Train a PPO agent (stable-baselines3, CPU).

Usage:
    python -m glider_rl.train --seed 0 --run main_s0 [--timesteps N] [--set env.reward.w_energy=0]

Writes to results/runs/<run>/: config.yaml, model.zip (git-ignored), episodes.csv
(one row per finished training episode), progress.csv (SB3 logger) and TensorBoard
events in results/tb/<run>.

Optional (energy-model redesign, ``ppo.normalize_obs`` / ``ppo.val_every``): observation normalisation
(SB3 VecNormalize; statistics saved as ``<model>_vecnorm.npz``) and validation-based
checkpoint selection: every ``val_every`` steps the deterministic policy is run on the
first ``val_maps`` validation maps (splits.val, never test maps) and the checkpoint with
the highest mean episode return (the training objective) is kept as val_model.zip;
val_log.csv records every check.
"""
from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np
import torch
import yaml
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
from stable_baselines3.common.env_util import make_vec_env
from stable_baselines3.common.logger import configure
from stable_baselines3.common.vec_env import VecNormalize

from .env import GliderEnv
from .utils import RESULTS_DIR, load_config, split_seeds


def save_vecnorm(venv: VecNormalize | None, path: Path) -> None:
    """Store observation-normalisation statistics (plain npz, read by evaluate.rl_policy)."""
    if venv is not None:
        np.savez(path, mean=venv.obs_rms.mean, var=venv.obs_rms.var, clip=venv.clip_obs, eps=venv.epsilon)


class ValSelector(BaseCallback):
    """Every ``every`` steps: deterministic return on validation maps; keep the best checkpoint."""

    def __init__(self, cfg: dict[str, Any], out: Path, every: int, n_maps: int) -> None:
        super().__init__()
        self.cfg, self.out, self.every = cfg, out, every
        self.maps = split_seeds(cfg, "val")[:n_maps]
        self.env = GliderEnv(cfg, map_seeds=self.maps)
        self.best = -np.inf
        self.next_at = every
        self.rows: list[dict[str, Any]] = []

    def _evaluate(self) -> dict[str, float]:
        vn = self.model.get_vec_normalize_env()
        rets, succ = [], []
        for m in self.maps:
            obs, _ = self.env.reset(seed=int(m), options={"map_seed": int(m)})
            total = 0.0
            while True:
                o = vn.normalize_obs(obs) if vn is not None else obs
                obs, r, term, trunc, info = self.env.step(self.model.predict(o, deterministic=True)[0])
                total += r
                if term or trunc:
                    break
            rets.append(total)
            succ.append(info["episode_metrics"]["success"])
        return {"val_return": float(np.mean(rets)), "val_success": float(np.mean(succ))}

    def _on_step(self) -> bool:
        if self.num_timesteps >= self.next_at:
            self.next_at += self.every
            self._check()
        return True

    def _check(self) -> None:
        res = {"timesteps": self.num_timesteps, **self._evaluate()}
        res["selected"] = res["val_return"] > self.best
        if res["selected"]:
            self.best = res["val_return"]
            self.model.save(self.out / "val_model.zip")
            save_vecnorm(self.model.get_vec_normalize_env(), self.out / "val_model_vecnorm.npz")
        self.rows.append(res)
        with open(self.out / "val_log.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(res))
            w.writeheader()
            w.writerows(self.rows)
        self.logger.record("val/return", res["val_return"])
        self.logger.record("val/success", res["val_success"])

    def _on_training_end(self) -> None:
        if not self.rows or self.rows[-1]["timesteps"] != self.num_timesteps:
            self._check()   # always consider the final model too


class EpisodeLogger(BaseCallback):
    """Write per-episode metrics and reward-term sums to CSV; log means to SB3."""

    def __init__(self, path: Path) -> None:
        super().__init__()
        self.path = path
        self.fh = None
        self.writer = None
        self.recent: list[dict[str, Any]] = []

    def _on_step(self) -> bool:
        for info in self.locals["infos"]:
            m = info.get("episode_metrics")
            if m is None:
                continue
            row = {"timesteps": self.num_timesteps, **m}
            if self.writer is None:
                self.fh = open(self.path, "w", newline="", encoding="utf-8")
                self.writer = csv.DictWriter(self.fh, fieldnames=list(row))
                self.writer.writeheader()
            self.writer.writerow(row)
            self.recent = (self.recent + [m])[-200:]
        return True

    def _on_rollout_end(self) -> None:
        if not self.recent:
            return
        for k in ("success", "time_s", "energy_J", "R_time", "R_energy", "R_progress", "R_terminal"):
            self.logger.record(f"episode/{k}", float(np.mean([m[k] for m in self.recent])))
        for reason in ("timeout", "out_of_domain"):
            self.logger.record(f"episode/frac_{reason}", float(np.mean([m["reason"] == reason for m in self.recent])))
        self.fh.flush()

    def _on_training_end(self) -> None:
        if self.fh:
            self.fh.close()


def learning_rate(p: dict[str, Any]) -> float | Callable[[float], float]:
    """Constant learning rate, or linear decay to 0 (SB3 passes progress_remaining 1 -> 0)."""
    if p["lr_schedule"] == "linear":
        return lambda progress_remaining: p["learning_rate"] * progress_remaining
    return p["learning_rate"]


def train(cfg: dict[str, Any], seed: int, run: str, timesteps: int) -> Path:
    """Train one PPO agent; returns the run directory."""
    p = cfg["ppo"]
    torch.set_num_threads(int(p["torch_threads"]))
    out = RESULTS_DIR / "runs" / run
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "config.yaml", "w", encoding="utf-8") as fh:
        yaml.safe_dump({**cfg, "train_seed": seed, "timesteps": timesteps}, fh, sort_keys=False)
    venv = make_vec_env(lambda: GliderEnv(cfg, split="train"), n_envs=p["n_envs"], seed=seed)
    if p.get("normalize_obs", False):
        venv = VecNormalize(venv, norm_obs=True, norm_reward=False, clip_obs=10.0, gamma=p["gamma"])
    model = PPO("MlpPolicy", venv, seed=seed, device="cpu", verbose=0,
                n_steps=p["n_steps"], batch_size=p["batch_size"], n_epochs=p["n_epochs"],
                learning_rate=learning_rate(p), target_kl=p["target_kl"],
                gamma=p["gamma"], gae_lambda=p["gae_lambda"],
                clip_range=p["clip_range"], ent_coef=p["ent_coef"],
                policy_kwargs={"net_arch": (dict(p["net_arch"]) if isinstance(p["net_arch"], dict)
                                           else list(p["net_arch"])), "log_std_init": p["log_std_init"]})
    if p.get("zero_init_action", False):   # residual RL: start exactly at the base rule (mean residual 0)
        with torch.no_grad():
            model.policy.action_net.weight.zero_()
            model.policy.action_net.bias.zero_()
    model.set_logger(configure(str(out), ["csv", "tensorboard"]))
    t0 = time.time()
    callbacks: list[BaseCallback] = [EpisodeLogger(out / "episodes.csv")]
    if int(p.get("val_every", 0)) > 0:
        callbacks.append(ValSelector(cfg, out, int(p["val_every"]), int(p.get("val_maps", 100))))
    model.learn(total_timesteps=timesteps, callback=callbacks)
    model.save(out / "model.zip")
    save_vecnorm(venv if isinstance(venv, VecNormalize) else None, out / "model_vecnorm.npz")
    (out / "train_time_s.txt").write_text(f"{time.time() - t0:.1f}\n")
    return out


def main() -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--run", required=True, help="run name (folder under results/runs)")
    ap.add_argument("--timesteps", type=int, default=None)
    ap.add_argument("--quick", action="store_true", help="use ppo.quick_timesteps")
    ap.add_argument("--set", nargs="*", default=[], help="config overrides a.b=value")
    args = ap.parse_args()
    cfg = load_config(args.config, args.set)
    steps = args.timesteps or (cfg["ppo"]["quick_timesteps"] if args.quick else cfg["ppo"]["total_timesteps"])
    print("run dir:", train(cfg, args.seed, args.run, steps))


if __name__ == "__main__":
    main()
