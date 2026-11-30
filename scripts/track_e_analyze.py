"""observation study evaluation and tables (pre-registered in docs/EVAL_PROTOCOL.md, observation study entry).

    python scripts/track_e_analyze.py val          # validation evaluation of finished runs (maps 10000-10099)
    python scripts/track_e_analyze.py tune         # results/e_val_configs.csv + selection (results/e_best.txt)
    python scripts/track_e_analyze.py fresh        # ONE evaluation on fresh2 (500000-500199); skips existing CSVs
    python scripts/track_e_analyze.py report       # results/e_summary.csv, e_paired.csv, e_glide.csv

All RL evaluations use the reference reward (env.reward.dense_scale = 1), so returns and the
objective J = w_t T/T_scale + w_e E/E_scale are comparable across configurations.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
from run_all import b_paired, b_verdict  # noqa: E402
from glider_rl.evaluate import summarize  # noqa: E402
from glider_rl.experiments import E_TUNE  # noqa: E402
from glider_rl.utils import bootstrap_ci  # noqa: E402

RES, EVAL, RUNS = ROOT / "results", ROOT / "results" / "eval", ROOT / "results" / "runs"
BCFG = str(ROOT / "configs" / "buoyancy.yaml")
OBS = {"obs_a_goal": "e_obs_a_goal", "obs_b_goalcur": "e_obs_b_goalcur", "obs_c_full": "e_obs_c_full"}
CONFIGS = {**OBS, **{f"tune_{k}": f"e_tune_{k}" for k in E_TUNE},
           "diag_split": "e_diag_split", "diag_discrete": "e_diag_discrete",
           "diag_split_r0": "e_diag_split_r0", "diag_split_r4": "e_diag_split_r4",
           "diag_discrete_r0": "e_diag_discrete_r0", "diag_discrete_r4": "e_diag_discrete_r4"}
BASE = ("straight", "compensated", "compensated_nom", "planner_time", "planner_energy")
N_BOOT = 2000


def runs_of(prefix: str, seeds=range(5)) -> list[str]:
    return [f"{prefix}_s{s}" for s in seeds if (RUNS / f"{prefix}_s{s}" / "model.zip").exists()]


def ev(split: str, out: Path, *args: str) -> list[str]:
    return [sys.executable, "-m", "glider_rl.evaluate", "--config", BCFG, "--split", split,
            "--set", "env.reward.dense_scale=1.0", *args, "--out", str(out)]


def run_jobs(jobs: list[list[str]], parallel: int = 4) -> None:
    active: list[subprocess.Popen] = []
    for j in jobs:
        while len(active) >= parallel:
            active[0].wait()
            active.pop(0)
        print(" ".join(j[3:]), flush=True)
        active.append(subprocess.Popen(j, stdout=subprocess.DEVNULL))
    for p in active:
        p.wait()


def load(*paths: Path) -> pd.DataFrame:
    df = pd.concat([pd.read_csv(p) for p in paths if p.exists()], ignore_index=True)
    df["J"] = -(df.R_time + df.R_energy)        # dense_scale = 1 in every evaluation
    df["ret"] = df.R_time + df.R_energy + df.R_progress + df.R_terminal
    return df


def cmd_val(parallel: int) -> None:
    jobs = []
    out = EVAL / "e_val_baselines.csv"
    if not out.exists():
        jobs.append(ev("val", out, "--methods", *BASE, "--condition", "e_val"))
    for label, prefix in CONFIGS.items():
        rs = runs_of(prefix)
        if not rs:
            continue
        for r in rs:
            o = EVAL / f"e_val_{r}.csv"
            if not o.exists():
                jobs.append(ev("val", o, "--runs", r, "--rl-label", label, "--condition", "e_val"))
    run_jobs(jobs, parallel)


def glide_stats(d: pd.DataFrame) -> dict:
    per_seed = d.groupby("train_seed").glide_mean_deg
    return {"glide_mean_deg": d.glide_mean_deg.mean(), "glide_seed_std_deg": per_seed.mean().std(ddof=1) if per_seed.ngroups > 1 else 0.0,
            "glide_across_maps_std_deg": per_seed.std(ddof=1).mean(), "glide_within_ep_std_deg": d.glide_std_deg.mean(),
            "glide_min_deg": d.glide_mean_deg.min(), "glide_max_deg": d.glide_mean_deg.max()}


def cmd_tune() -> None:
    rows = []
    for label, prefix in CONFIGS.items():
        files = sorted(EVAL.glob(f"e_val_{prefix}_s*.csv"))
        if not files:
            continue
        d = load(*files)
        per_seed_ret = d.groupby("train_seed").ret.mean()
        logs = [pd.read_csv(RUNS / f"{prefix}_s{s}" / "val_log.csv") for s in sorted(d.train_seed.unique())]
        sel = [l.loc[l.selected.astype(str) == "True"].iloc[-1] for l in logs]
        rows.append({"config": label, "overrides": " ".join(E_TUNE.get(label[5:], [])) if label.startswith("tune_") else
                     prefix, "n_seeds": len(per_seed_ret),
                     "val_return_mean": per_seed_ret.mean(), "val_return_std": per_seed_ret.std(ddof=1),
                     "val_success_mean": d.groupby("train_seed").success.mean().mean(),
                     "val_success_std": d.groupby("train_seed").success.mean().std(ddof=1),
                     "selected_step_mean": float(np.mean([s.timesteps for s in sel])),
                     "J_on_success_mean": d[d.success].J.mean(), "time_h_on_success": d[d.success].time_s.mean() / 3600,
                     "energy_kJ_on_success": d[d.success].energy_J.mean() / 1000, **glide_stats(d)})
    t = pd.DataFrame(rows)
    ref = t[t.config == "obs_c_full"].iloc[0]
    t["delta_return_vs_ref"] = t.val_return_mean - ref.val_return_mean
    t["glide_moved"] = (t.glide_mean_deg < 22.0) | (t.glide_mean_deg > 24.0)
    t["return_gain_gt_ref_std"] = t.delta_return_vs_ref > ref.val_return_std
    t["hypothesis_supported"] = t.glide_moved & t.return_gain_gt_ref_std
    b = load(EVAL / "e_val_baselines.csv")
    bb = b.groupby("method").agg(val_return_mean=("ret", "mean"), val_success_mean=("success", "mean"),
                                 glide_mean_deg=("glide_mean_deg", "mean")).reset_index().rename(columns={"method": "config"})
    t = pd.concat([t, bb.assign(n_seeds=0)], ignore_index=True)
    t.to_csv(RES / "e_val_configs.csv", index=False)
    cand = t[t.config.isin(["obs_c_full", *[f"tune_{k}" for k in E_TUNE]]) & (t.n_seeds > 0)]
    best = cand.sort_values("val_return_mean", ascending=False).iloc[0].config
    (RES / "e_best.txt").write_text(f"{best}\n")
    print(t.round(3).to_string())
    print("best:", best)


def cmd_criterion() -> None:
    """Pre-registered 'glide learned' criterion (EVAL_PROTOCOL.md observation study addendum), validation only.
    -> results/e_glide_criterion.csv"""
    b = load(EVAL / "e_val_baselines.csv")
    rows = []
    for mode in ("split", "discrete"):
        g = {}
        for r in ("r0", "r4"):
            f = EVAL / f"e_val_e_diag_{mode}_{r}_s0.csv"
            g[r] = load(f).glide_mean_deg.mean() if f.exists() else np.nan
        files = sorted(EVAL.glob(f"e_val_e_diag_{mode}_s[0-9].csv"))
        jr = np.nan
        if files:
            d = pd.concat([load(*files), b[b.method == "compensated"]], ignore_index=True)
            jr = b_paired(d, f"diag_{mode}", "compensated", N_BOOT)["J_ratio_mean"]
        diff = abs(g["r0"] - g["r4"])
        rows.append({"mode": mode, "n_seeds_main": len(files), "glide_r0_deg": g["r0"], "glide_r4_deg": g["r4"],
                     "glide_diff_deg": diff, "J_ratio_vs_compensated": jr,
                     "glide_learned": bool(diff >= 3.0 and jr <= 1.0)})
    t = pd.DataFrame(rows)
    t.to_csv(RES / "e_glide_criterion.csv", index=False)
    print(t.round(3).to_string())


def cmd_fresh(parallel: int) -> None:
    best = (RES / "e_best.txt").read_text().strip()
    prefix = CONFIGS[best]
    jobs = []
    o = EVAL / "e_fresh_baselines.csv"
    if not o.exists():
        jobs.append(ev("fresh2", o, "--methods", *BASE, "random", "--condition", "e_fresh"))
    for label, pre in OBS.items():
        for r in runs_of(pre, range(3)):
            o = EVAL / f"e_fresh_{r}.csv"
            if not o.exists():
                jobs.append(ev("fresh2", o, "--runs", r, "--rl-label", label, "--condition", "e_fresh"))
    for label in ("diag_split", "diag_discrete"):   # descriptive (observation study addendum), main weight, 3 seeds
        for r in runs_of(CONFIGS[label], range(3)):
            o = EVAL / f"e_fresh_{r}.csv"
            if not o.exists():
                jobs.append(ev("fresh2", o, "--runs", r, "--rl-label", label, "--condition", "e_fresh"))
    for r in runs_of(prefix):   # the best configuration, 5 seeds (seeds 0-2 shared with its obs entry if best = reference)
        o = EVAL / f"e_fresh_best_{r}.csv"
        if not o.exists():
            jobs.append(ev("fresh2", o, "--runs", r, "--rl-label", "rl_best", "--condition", "e_fresh"))
    run_jobs(jobs, parallel)


def cmd_report() -> None:
    df = load(EVAL / "e_fresh_baselines.csv", *sorted(EVAL.glob("e_fresh_e_*.csv")), *sorted(EVAL.glob("e_fresh_best_*.csv")))
    s = summarize(df, n_boot=N_BOOT)
    s.to_csv(RES / "e_summary.csv", index=False)
    # success / time / energy / J on each method's own successes, and glide statistics
    rows = []
    for m, d in df.groupby("method"):
        rows.append({"method": m, "n_seeds": d.train_seed.nunique(), "success": d.success.mean(),
                     "J_on_success": d[d.success].J.mean(), **glide_stats(d)})
    pd.DataFrame(rows).to_csv(RES / "e_glide.csv", index=False)
    pairs = []
    rls = [m for m in ("rl_best", *OBS, "diag_split", "diag_discrete") if (df.method == m).any()]
    for a in rls:
        for ref in BASE:
            pairs.append({**b_paired(df, a, ref, N_BOOT)})
    for a, ref in (("obs_b_goalcur", "obs_a_goal"), ("obs_c_full", "obs_b_goalcur"), ("obs_c_full", "obs_a_goal"),
                   ("rl_best", "obs_c_full")):
        if (df.method == a).any() and (df.method == ref).any():
            pairs.append({**b_paired(df, a, ref, N_BOOT)})
    pt = pd.DataFrame(pairs)
    pt["verdict"] = [b_verdict(r) for r in pt.to_dict("records")]
    obs_pairs = {("obs_b_goalcur", "obs_a_goal"), ("obs_c_full", "obs_b_goalcur"), ("obs_c_full", "obs_a_goal")}
    pt["verdict_obs_rule"] = [obs_verdict(r) if (r["method"], r["ref"]) in obs_pairs else "" for r in pt.to_dict("records")]
    pt.to_csv(RES / "e_paired.csv", index=False)
    cols = ["method", "ref", "n_maps", "success_diff", "success_diff_ci_lo", "success_diff_ci_hi",
            "J_ratio_mean", "J_ratio_ci_lo", "J_ratio_ci_hi", "verdict"]
    figure(df)
    print(s[["method", "n_seeds", "success_mean", "success_std", "success_ci_lo", "success_ci_hi", "time_h_mean",
             "energy_kJ_mean", "n_common_maps"]].round(3).to_string())
    print(pt[cols].round(3).to_string())


def obs_verdict(r: dict) -> str:
    """Observation-study rule (EVAL_PROTOCOL.md observation study, step 3): 'method better' if the success-difference
    CI is entirely above 0, or the J-ratio CI is entirely below 1 with the success CI not entirely below 0."""
    if r["success_diff_ci_lo"] > 0 or (r["J_ratio_ci_hi"] < 1 and r["success_diff_ci_hi"] >= 0):
        return "method better"
    if r["success_diff_ci_hi"] < 0 or (r["J_ratio_ci_lo"] > 1 and r["success_diff_ci_lo"] <= 0):
        return "ref better"
    return "no significant difference"


def figure(df: pd.DataFrame) -> None:
    """results/figures/e_fresh2.png: success (seed-mean, map-bootstrap CI) and glide per method."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    order = [m for m in ("straight", "compensated", "compensated_nom", "planner_time", "planner_energy",
                         "obs_a_goal", "obs_b_goalcur", "obs_c_full", "rl_best", "diag_split", "diag_discrete")
             if (df.method == m).any()]
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    for i, m in enumerate(order):
        d = df[df.method == m]
        pm = d.groupby("map_seed").success.mean().values
        lo, hi = bootstrap_ci(pm, N_BOOT)
        ax[0].bar(i, pm.mean(), color="C0" if m.startswith(("obs", "rl", "diag")) else "0.6")
        ax[0].errorbar(i, pm.mean(), [[pm.mean() - lo], [hi - pm.mean()]], color="k", capsize=3)
        g = d.groupby("map_seed").glide_mean_deg.mean().values
        ax[1].boxplot(g, positions=[i], widths=0.6, showfliers=False)
    for a, t in zip(ax, ("success rate (95% map-bootstrap CI)", "per-map mean glide angle [deg]")):
        a.set_xticks(range(len(order)), order, rotation=40, ha="right")
        a.set_title(t)
    ax[1].axhline(23.0, ls="--", color="r", lw=0.8)
    ax[1].text(0, 23.1, "action midpoint", color="r", fontsize=8)
    fig.suptitle("observation study, buoyancy model, fresh maps 500000-500199 (simulation only)")
    fig.tight_layout()
    fig.savefig(RES / "figures" / "e_fresh2.png", dpi=120)


if __name__ == "__main__":
    cmd, par = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2
    {"val": lambda: cmd_val(par), "tune": cmd_tune, "criterion": cmd_criterion, "fresh": lambda: cmd_fresh(par), "report": cmd_report}[cmd]()
