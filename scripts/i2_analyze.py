"""residual RL follow-up (rerun) evaluation and tables (pre-registered in docs/EVAL_PROTOCOL.md, residual RL follow-up (rerun) entry).

    python scripts/i2_analyze.py base    # baselines on fresh4 (800000-800199) at weights 0, 1, 4 + plain RL (main weight)
    python scripts/i2_analyze.py rl      # the residual RL follow-up (rerun) residual runs on fresh4, ONCE (finished or cut with a val checkpoint)
    python scripts/i2_analyze.py report  # results/i2_per_run.csv, i2_summary.csv, i2_criteria.csv, figures/i2_per_seed.png

Labels: 'plain_rl' = PPO outputs heading and glide itself (observation study best, 5 seeds, 2M steps, not retrained);
'residual_rl_hybrid' = compensated rule + learned bounded correction.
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
from run_all import b_paired  # noqa: E402
from glider_rl.experiments import pareto_weights  # noqa: E402

RES, EVAL, RUNS, MODELS = ROOT / "results", ROOT / "results" / "eval", ROOT / "results" / "runs", ROOT / "results" / "models"
BCFG = str(ROOT / "configs" / "buoyancy.yaml")
BASE = ("straight", "compensated", "planner_time", "planner_energy")
RATIOS = (0.0, 1.0, 4.0)
SPLIT = "fresh4"
HYB, PLAIN = "residual_rl_hybrid", "plain_rl"
N_BOOT = 2000


def ev(out: Path, r: float, *args: str, weights: bool = True) -> list[str]:
    wt, we = pareto_weights(r)
    w = [f"env.reward.w_time={wt}", f"env.reward.w_energy={we}"] if weights else []
    return [sys.executable, "-m", "glider_rl.evaluate", "--config", BCFG, "--split", SPLIT,
            "--set", "env.reward.dense_scale=1.0", *w, *args, "--condition", f"i2_r{r:g}", "--out", str(out)]


def run_jobs(jobs: list[list[str]], parallel: int) -> None:
    active: list[subprocess.Popen] = []
    for j in jobs:
        while len([p for p in active if p.poll() is None]) >= parallel:
            [p for p in active if p.poll() is None][0].wait()
        print(" ".join(j[3:]), flush=True)
        active.append(subprocess.Popen(j, stdout=subprocess.DEVNULL))
    for p in active:
        p.wait()


def runs_avail() -> list[tuple[str, float, int]]:
    out = []
    for s in range(5):
        for r in (RATIOS if s < 3 else (1.0,)):
            name = f"i2_res_r{r:g}_s{s}"
            # finished runs only (model.zip); after the pre-registered cutoff ('--cut') also unfinished
            # runs with a validation checkpoint
            if (RUNS / name / "model.zip").exists() or ("--cut" in sys.argv and (RUNS / name / "val_model.zip").exists()):
                out.append((name, r, s))
    return out


def cmd_base(parallel: int) -> None:
    jobs = [ev(EVAL / f"i2_fresh4_base_r{r:g}.csv", r, "--methods", *BASE) for r in RATIOS
            if not (EVAL / f"i2_fresh4_base_r{r:g}.csv").exists()]
    if not (EVAL / "i2_fresh4_plain_rl_r1.csv").exists():
        jobs.append([sys.executable, __file__, "plain"])
    run_jobs(jobs, parallel)


def eval_plain() -> None:
    from glider_rl.evaluate import evaluate, rl_policy
    from glider_rl.utils import load_config, set_by_path, split_seeds
    cfg = load_config(MODELS / "e_best_tune_std_config.yaml")
    set_by_path(cfg, "env.reward.dense_scale", 1.0)
    rows = []
    for s in range(5):
        z = MODELS / f"e_best_tune_std_s{s}.zip"
        if z.exists():
            rows += evaluate(rl_policy(z), cfg, split_seeds(load_config(BCFG), SPLIT), None,
                             {"method": PLAIN, "run": z.stem, "train_seed": s, "condition": "i2_r1", "split": SPLIT})
    pd.DataFrame(rows).to_csv(EVAL / "i2_fresh4_plain_rl_r1.csv", index=False)


def cmd_rl(parallel: int) -> None:
    jobs = [ev(EVAL / f"i2_fresh4_{n}.csv", r, "--runs", n, "--rl-label", HYB, weights=False)
            for n, r, s in runs_avail() if not (EVAL / f"i2_fresh4_{n}.csv").exists()]
    run_jobs(jobs, parallel)


def load(*paths: Path) -> pd.DataFrame:
    df = pd.concat([pd.read_csv(p) for p in paths if p.exists()], ignore_index=True)
    df["J"] = -(df.R_time + df.R_energy)
    return df


def frames() -> dict[float, pd.DataFrame]:
    return {r: load(EVAL / f"i2_fresh4_base_r{r:g}.csv", *sorted(EVAL.glob(f"i2_fresh4_i2_res_r{r:g}_s*.csv")),
                    *([EVAL / "i2_fresh4_plain_rl_r1.csv"] if r == 1.0 else [])) for r in RATIOS}


def cmd_report() -> None:
    F = frames()
    # ------------------------------------------------------------- per run
    rows = []
    for n, r, s in runs_avail():
        d = F[r][F[r].run == n]
        if d.empty:
            continue
        comp = F[r][F[r].method == "compensated"]
        prog = pd.read_csv(RUNS / n / "progress.csv")
        vl = pd.read_csv(RUNS / n / "val_log.csv")
        best = vl.loc[vl.val_return.idxmax()]
        tt = RUNS / n / "train_time_s.txt"
        pr = b_paired(pd.concat([d, comp]), HYB, "compensated", N_BOOT)
        pp = b_paired(pd.concat([d, F[r][F[r].method == "planner_energy"]]), HYB, "planner_energy", N_BOOT)
        rows.append({"run": n, "weight_ratio": r, "seed": s, "steps_trained": int(prog["time/total_timesteps"].iloc[-1]),
                     "finished": (RUNS / n / "model.zip").exists(),
                     "best_val_step": int(best.timesteps), "val_return_best": best.val_return, "val_success_best": best.val_success,
                     "test_success": d.success.mean(), "test_time_h_on_success": d[d.success].time_s.mean() / 3600,
                     "test_energy_kJ_on_success": d[d.success].energy_J.mean() / 1000, "test_J_on_success": d[d.success].J.mean(),
                     "glide_mean_deg": d.glide_mean_deg.mean(), "compensated_glide_deg": comp.glide_mean_deg.mean(),
                     "residual_glide_shift_deg": d.glide_mean_deg.mean() - comp.glide_mean_deg.mean(),
                     "J_ratio_vs_compensated": pr["J_ratio_mean"], "success_diff_vs_compensated": pr["success_diff"],
                     "J_ratio_vs_planner_energy": pp["J_ratio_mean"], "success_diff_vs_planner_energy": pp["success_diff"],
                     "wall_clock_min": float(tt.read_text()) / 60 if tt.exists() else np.nan})
    PR = pd.DataFrame(rows)
    PR.to_csv(RES / "i2_per_run.csv", index=False)
    # ------------------------------------------------------------- summary (final + preliminary rows)
    summ = []
    for r, df in F.items():
        for m, d in df.groupby("method", sort=False):
            ps = d.groupby("train_seed").success.mean()
            gs = d.groupby("train_seed").glide_mean_deg.mean()
            row = {"status": "final (fresh4)", "ratio": r, "method": m, "n_seeds": len(ps),
                   "success_mean": ps.mean(), "success_seed_std": ps.std(ddof=1) if len(ps) > 1 else 0.0,
                   "time_h_on_success": d[d.success].time_s.mean() / 3600, "energy_kJ_on_success": d[d.success].energy_J.mean() / 1000,
                   "J_on_success": d[d.success].J.mean(),
                   "glide_mean_deg": gs.mean(), "glide_seed_std_deg": gs.std(ddof=1) if len(gs) > 1 else 0.0}
            for ref in ("compensated", "planner_energy", "straight", *([PLAIN] if r == 1.0 and m != PLAIN else [])):
                if m in BASE or ref not in set(df.method):
                    continue
                p = b_paired(df, m, ref, N_BOOT)
                row.update({f"vs_{ref}_success_diff": p["success_diff"],
                            f"vs_{ref}_success_diff_ci": f"[{p['success_diff_ci_lo']:.3f}, {p['success_diff_ci_hi']:.3f}]",
                            f"vs_{ref}_J_ratio": p["J_ratio_mean"], f"vs_{ref}_J_ratio_seed_std": p["J_ratio_std"],
                            f"vs_{ref}_J_ratio_ci": f"[{p['J_ratio_ci_lo']:.3f}, {p['J_ratio_ci_hi']:.3f}]", f"vs_{ref}_n_maps": p["n_maps"],
                            f"_{ref}_J_hi": p["J_ratio_ci_hi"], f"_{ref}_s_hi": p["success_diff_ci_hi"]})
            summ.append(row)
    S = pd.DataFrame(summ)
    old = RES / "i_summary.csv"
    if old.exists():   # residual RL follow-up (first run), kept for comparison
        o = pd.read_csv(old)
        o["status"] = "preliminary (1 seed, 1M steps; fresh3 700000-700199)"
        o["method"] = o.method.replace({"e_best_plain_rl": PLAIN, "plain_rl_consfix": "plain_rl_consfix_ablation"})
        S = pd.concat([S, o], ignore_index=True)
    S.drop(columns=[c for c in S.columns if c.startswith("_")]).to_csv(RES / "i2_summary.csv", index=False)
    # ------------------------------------------------------------- criteria
    fin = S[S.status == "final (fresh4)"].set_index(["ratio", "method"])

    def g(r, m):
        return float(fin.loc[(r, m), "glide_mean_deg"]) if (r, m) in fin.index else np.nan

    gap, cgap = g(0.0, HYB) - g(4.0, HYB), g(0.0, "compensated") - g(4.0, "compensated")
    c = fin.loc[(1.0, HYB)] if (1.0, HYB) in fin.index else None
    crit = {"n_seeds_r0": int(fin.loc[(0.0, HYB), "n_seeds"]) if (0.0, HYB) in fin.index else 0,
            "n_seeds_r1": int(c.n_seeds) if c is not None else 0,
            "n_seeds_r4": int(fin.loc[(4.0, HYB), "n_seeds"]) if (4.0, HYB) in fin.index else 0,
            "glide_r0_deg": g(0.0, HYB), "glide_r4_deg": g(4.0, HYB), "glide_gap_deg": gap,
            "compensated_glide_gap_deg": cgap, "residual_contribution_to_gap_deg": gap - cgap,
            "residual_shift_r0_deg": g(0.0, HYB) - g(0.0, "compensated"), "residual_shift_r1_deg": g(1.0, HYB) - g(1.0, "compensated"),
            "residual_shift_r4_deg": g(4.0, HYB) - g(4.0, "compensated"),
            "part_gap_ge_3": bool(gap >= 3.0), "part_residual_contribution_ge_1": bool(gap - cgap >= 1.0)}
    if c is not None:
        crit.update({"J_ratio_vs_comp_r1": c.vs_compensated_J_ratio, "J_ratio_vs_comp_r1_ci": c.vs_compensated_J_ratio_ci,
                     "success_diff_vs_comp_r1": c.vs_compensated_success_diff, "success_diff_vs_comp_r1_ci": c.vs_compensated_success_diff_ci,
                     "part_J_and_success": bool(c.vs_compensated_J_ratio <= 0.98 and c._compensated_J_hi < 1 and c._compensated_s_hi >= 0)})
        crit["glide_learned_letter_of_test"] = bool(crit["part_gap_ge_3"] and crit["part_J_and_success"])
        crit["glide_learned_with_residual_contribution"] = bool(crit["glide_learned_letter_of_test"] and crit["part_residual_contribution_ge_1"])
    for r in RATIOS:
        if (r, HYB) in fin.index:
            x = fin.loc[(r, HYB)]
            crit[f"beats_planner_r{r:g}"] = bool(x._planner_energy_J_hi < 1 and x._planner_energy_s_hi >= 0)
            crit[f"J_ratio_vs_planner_r{r:g}"] = f"{x.vs_planner_energy_J_ratio:.3f} {x.vs_planner_energy_J_ratio_ci}"
            crit[f"success_diff_vs_planner_r{r:g}"] = f"{x.vs_planner_energy_success_diff:.3f} {x.vs_planner_energy_success_diff_ci}"
    C = pd.DataFrame([crit])
    C.to_csv(RES / "i2_criteria.csv", index=False)
    pd.set_option("display.width", 250)
    print(PR.round(3).to_string())
    print(S[S.status == "final (fresh4)"][["ratio", "method", "n_seeds", "success_mean", "success_seed_std", "glide_mean_deg",
            "vs_compensated_J_ratio", "vs_compensated_J_ratio_ci", "vs_compensated_success_diff_ci", "vs_planner_energy_J_ratio",
            "vs_planner_energy_J_ratio_ci", "vs_planner_energy_success_diff", f"vs_{PLAIN}_J_ratio", f"vs_{PLAIN}_success_diff"]].round(3).to_string())
    print(C.T.to_string())
    figure(PR, S)


def figure(PR: pd.DataFrame, S: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fin = S[S.status == "final (fresh4)"]
    fig, ax = plt.subplots(1, 3, figsize=(13, 4))
    off = {0: -0.12, 1: -0.06, 2: 0.0, 3: 0.06, 4: 0.12}
    for col, a, yl in (("glide_mean_deg", ax[0], "mean glide [deg]"), ("test_success", ax[1], "success rate"),
                       ("J_ratio_vs_compensated", ax[2], "J ratio vs compensated (paired)")):
        for s, d in PR.groupby("seed"):
            a.scatter(d.weight_ratio + off[s], d[col], color="#2e8b3e", s=30, zorder=3, label="residual RL (hybrid), one dot per seed" if s == 0 else None)
        a.set(xlabel="w_energy / w_time", ylabel=yl, xticks=list(RATIOS))
    for m, mk, colr in (("compensated", "s", "#1f77b4"), ("planner_energy", "^", "#8e44ad"), ("straight", "v", "#c62828"), (PLAIN, "D", "#e07b00")):
        f = fin[fin.method == m].sort_values("ratio")
        ax[0].plot(f.ratio, f.glide_mean_deg, marker=mk, color=colr, label=m if m != PLAIN else "plain RL (5 seeds, main weight)")
        ax[1].plot(f.ratio, f.success_mean, marker=mk, color=colr)
    ax[2].axhline(1.0, color="#1f77b4", lw=1)
    ax[2].axhline(0.98, color="grey", lw=0.8, ls="--")
    ax[0].legend(fontsize=7)
    fig.suptitle("residual RL follow-up (rerun) (fresh maps 800000-800199): residual RL = HYBRID (compensated rule + learned correction)", fontsize=9)
    fig.tight_layout()
    fig.savefig(RES / "figures" / "i2_per_seed.png", dpi=130)


if __name__ == "__main__":
    cmd = sys.argv[1]
    par = int(sys.argv[sys.argv.index("--parallel") + 1]) if "--parallel" in sys.argv else 4
    {"base": lambda: cmd_base(par), "rl": lambda: cmd_rl(par), "report": cmd_report, "plain": eval_plain}[cmd]()
