"""Definition and launcher of all training runs (main, Pareto sweep, ablations).

Usage:
    python -m glider_rl.experiments --group main            # 5 seeds, default config
    python -m glider_rl.experiments --group pareto ablations --parallel 4
    python -m glider_rl.experiments --group long --parallel 5   # extra: 6M-step main runs
    python -m glider_rl.experiments --group stable --parallel 5 # extra: LR decay + target KL
    python -m glider_rl.experiments --group b_main b_pareto --parallel 4   # energy-model redesign buoyancy study
    python -m glider_rl.experiments --list

Each run is ``python -m glider_rl.train --run <name> --seed <s> --set ...`` in its own
process (torch uses 1 thread), logging to results/logs/<name>.log. Finished runs
(model.zip present) are skipped, so the command can be re-run to resume.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from dataclasses import dataclass, field

from .utils import REPO_ROOT, RESULTS_DIR, load_config

PARETO_RATIOS = (0.0, 0.25, 1.0, 4.0, 16.0)   # w_energy / w_time, with w_time + w_energy = 2
LONG_TIMESTEPS = 6_000_000                     # extra experiment: 3x the main budget
BUOYANCY_CONFIG = REPO_ROOT / "configs" / "buoyancy.yaml"   # energy-model redesign (stable PPO + obs norm + val selection)


@dataclass
class Run:
    """One training run."""

    name: str
    seed: int
    overrides: list[str] = field(default_factory=list)
    group: str = "main"
    timesteps: int | None = None   # None -> ppo.total_timesteps
    config: str | None = None      # None -> configs/default.yaml


def pareto_weights(ratio: float) -> tuple[float, float]:
    """(w_time, w_energy) with w_energy / w_time = ratio and w_time + w_energy = 2."""
    return 2.0 / (1.0 + ratio), 2.0 * ratio / (1.0 + ratio)


def all_runs(n_main_seeds: int = 5, n_seeds: int = 3) -> list[Run]:
    """Every training run of the study."""
    runs = [Run(f"main_s{s}", s) for s in range(n_main_seeds)]
    for r in PARETO_RATIOS:
        if r == 1.0:
            continue   # identical to main (w_time = w_energy = 1); main seeds 0-2 are reused
        wt, we = pareto_weights(r)
        runs += [Run(f"pareto_r{r:g}_s{s}", s, [f"env.reward.w_time={wt}", f"env.reward.w_energy={we}"], "pareto")
                 for s in range(n_seeds)]
    ablations = {"abl_nocurrent": ["env.observe_current=false"],
                 "abl_noenergy": ["env.reward.w_energy=0.0"],
                 "abl_fixedmap": ["env.fixed_map_seed=0"]}
    for name, ov in ablations.items():
        runs += [Run(f"{name}_s{s}", s, ov, "ablations") for s in range(n_seeds)]
    runs += [Run(f"long_s{s}", s, [], "long", LONG_TIMESTEPS) for s in range(n_main_seeds)]
    runs += [Run(f"stable_s{s}", s, ["ppo.lr_schedule=linear", "ppo.target_kl=0.02"], "stable")
             for s in range(n_main_seeds)]
    # Energy-model redesign: buoyancy model. Main weight (ratio 1) 5 seeds; other Pareto weights 3 seeds.
    bc = str(BUOYANCY_CONFIG)
    runs += [Run(f"b_main_s{s}", s, [], "b_main", config=bc) for s in range(n_main_seeds)]
    for r in PARETO_RATIOS:
        if r == 1.0:
            continue   # = b_main seeds 0-2
        wt, we = pareto_weights(r)
        runs += [Run(f"b_pareto_r{r:g}_s{s}", s, [f"env.reward.w_time={wt}", f"env.reward.w_energy={we}"],
                     "b_pareto", config=bc) for s in range(n_seeds)]
    # Observation study (docs/EVAL_PROTOCOL.md, observation study entry): observation study (Gunnarson 2021) and a
    # small, fixed set of PPO / action changes aimed at the glide control (Mecanna 2025),
    # all on the buoyancy model at the main weight, 2M steps, selected on validation maps only.
    for v, tag in (("goal", "a_goal"), ("goal_current", "b_goalcur"), ("full", "c_full")):
        runs += [Run(f"e_obs_{tag}_s{s}", s, [f"env.obs_variant={v}"], "e_obs", config=bc) for s in range(n_seeds)]
    for name, ov in E_TUNE.items():
        runs += [Run(f"e_tune_{name}_s{s}", s, ov, "e_tune", config=bc) for s in range(n_seeds)]
    for name, ov in E_TUNE.items():   # extra seeds 3-4 (only the selected configuration is launched)
        runs += [Run(f"e_tune_{name}_s{s}", s, ov, f"e_best_{name}", config=bc) for s in (3, 4)]
    # Observation study glide-control diagnostics (EVAL_PROTOCOL.md observation study addendum): main weight 3 seeds,
    # plus seed 0 at w_energy/w_time = 0 and 4 for the pre-registered "glide learned" criterion.
    for mode in ("split", "discrete"):
        runs += [Run(f"e_diag_{mode}_s{s}", s, [f"env.action_mode={mode}"], "e_diag", config=bc) for s in range(n_seeds)]
        for r in (0.0, 4.0):
            wt, we = pareto_weights(r)
            runs.append(Run(f"e_diag_{mode}_r{r:g}_s0", 0, [f"env.action_mode={mode}", f"env.reward.w_time={wt}",
                                                            f"env.reward.w_energy={we}"], "e_diag_w", config=bc))
    # Residual RL follow-up (first run) (EVAL_PROTOCOL.md residual RL follow-up (first run) entry): residual RL on the compensated rule (Johannink 2019,
    # a HYBRID) + objective-consistency fix (gamma 0.999 + gamma-correct potential shaping), at
    # w_energy/w_time 0, 1, 4 with 3 seeds; ablation 'consistency fix only' at 0 and 4, seed 0.
    for r in (0.0, 1.0, 4.0):
        wt, we = pareto_weights(r)
        w = [f"env.reward.w_time={wt}", f"env.reward.w_energy={we}"]
        runs += [Run(f"i_res_r{r:g}_s{s}", s, I_RESIDUAL + I_CONSIST + w, "i_res", config=bc) for s in range(n_seeds)]
        if r != 1.0:
            runs.append(Run(f"i_cons_r{r:g}_s0", 0, I_CONSIST + ["ppo.log_std_init=-1.0"] + w, "i_cons", config=bc))
    # Residual RL follow-up (rerun) (EVAL_PROTOCOL.md residual RL follow-up (rerun) entry): same residual setup, 3 seeds x weights 0/1/4, longer budget.
    for s in range(n_seeds):
        for r in (0.0, 1.0, 4.0):
            wt, we = pareto_weights(r)
            runs.append(Run(f"i2_res_r{r:g}_s{s}", s, I_RESIDUAL + I_CONSIST + [f"env.reward.w_time={wt}", f"env.reward.w_energy={we}"],
                            "i2_res", config=bc))
    wt, we = pareto_weights(1.0)   # amendment 12:38 UTC: seeds 3-4 at the main weight (5 seeds there)
    runs += [Run(f"i2_res_r1_s{s}", s, I_RESIDUAL + I_CONSIST + [f"env.reward.w_time={wt}", f"env.reward.w_energy={we}"],
                 "i2_res", config=bc) for s in (3, 4)]
    return runs


# Residual RL follow-up (first run) settings (fixed before training). Residual initial std 0.37 (tune_std) and zero-initialised mean.
I_CONSIST = ["ppo.gamma=0.999", "env.reward.potential_gamma=0.999"]
I_RESIDUAL = ["env.action_mode=residual", "ppo.zero_init_action=true", "ppo.log_std_init=-1.0"]


# Observation study tuning configurations, fixed before any of them was trained (EVAL_PROTOCOL.md).
# Reference = e_obs_c_full (energy-model redesign settings). Each changes ONE thing except 'mecanna'.
E_TUNE: dict[str, list[str]] = {
    "clip01": ["ppo.clip_range=0.1"],                                   # Mecanna: clip 0.1
    "ent": ["ppo.ent_coef=0.005"],                                      # small positive entropy bonus
    "std": ["ppo.log_std_init=-1.0"],                                   # initial action std 0.37 (was 1.0)
    "mecanna": ["ppo.clip_range=0.1", "ppo.net_arch={pi: [40, 40], vf: [100, 100]}"],  # separate small actor / critic
    "shape10": ["env.reward.dense_scale=10.0"],                         # Gunnarson: dense terms x10
    "gain3": ["buoyancy.glide_action_gain=3.0"],                        # glide action re-scaled (x3, clipped)
}


def launch(runs: list[Run], parallel: int, timesteps: int | None) -> None:
    """Run training processes with at most ``parallel`` at a time."""
    todo = [r for r in runs if not (RESULTS_DIR / "runs" / r.name / "model.zip").exists()]
    logs = RESULTS_DIR / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    active: list[tuple[Run, subprocess.Popen]] = []
    while todo or active:
        while todo and len(active) < parallel:
            r = todo.pop(0)
            cmd = [sys.executable, "-m", "glider_rl.train", "--run", r.name, "--seed", str(r.seed)]
            if r.config:
                cmd += ["--config", r.config]
            if timesteps or r.timesteps:
                cmd += ["--timesteps", str(timesteps or r.timesteps)]
            if r.overrides:
                cmd += ["--set", *r.overrides]
            fh = open(logs / f"{r.name}.log", "w", encoding="utf-8")
            active.append((r, subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT)))
            print(time.strftime("%H:%M:%S"), "start", r.name, flush=True)
        time.sleep(5)
        for item in list(active):
            if item[1].poll() is not None:
                active.remove(item)
                print(time.strftime("%H:%M:%S"), "end", item[0].name, "rc", item[1].returncode, flush=True)


def main() -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--group", nargs="*", default=["main"], choices=["main", "pareto", "ablations", "long", "stable", "b_main", "b_pareto", "e_obs", "e_tune", "e_diag", "e_diag_w", "i_res", "i_cons", "i2_res",
                             *[f"e_best_{k}" for k in E_TUNE]])
    ap.add_argument("--parallel", type=int, default=4)
    ap.add_argument("--timesteps", type=int, default=None, help="override ppo.total_timesteps")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    cfg = load_config()
    runs = [r for r in all_runs(len(cfg["eval"]["train_seeds"])) if r.group in args.group]
    if args.list:
        for r in runs:
            print(r.name, r.seed, " ".join(r.overrides))
        return
    launch(runs, args.parallel, args.timesteps)


if __name__ == "__main__":
    main()
