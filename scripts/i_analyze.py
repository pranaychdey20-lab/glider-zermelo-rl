"""residual RL follow-up (first run) evaluation and tables (pre-registered in docs/EVAL_PROTOCOL.md, residual RL follow-up (first run) entry).

    python scripts/i_analyze.py base [--parallel N]   # baselines on fresh3 (700000-700199) at weights 0, 1, 4
    python scripts/i_analyze.py rl [--parallel N]     # finished residual RL follow-up (first run) runs + observation study best plain RL, on fresh3, ONCE
    python scripts/i_analyze.py report                # results/i_summary.csv, i_paired.csv, i_glide.csv, i_criteria.csv, figure

Residual RL (i_res) is a HYBRID: compensated rule + learned bounded correction, not RL from scratch.
Every evaluation uses dense_scale 1; J = -(R_time + R_energy) = w_t T/T_scale + w_e E/E_scale.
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
N_BOOT = 2000
SPLIT = "fresh3"


def wset(r: float) -> list[str]:
    wt, we = pareto_weights(r)
    return [f"env.reward.w_time={wt}", f"env.reward.w_energy={we}"]


def ev(out: Path, r: float, *args: str, weights: bool = True) -> list[str]:
    return [sys.executable, "-m", "glider_rl.evaluate", "--config", BCFG, "--split", SPLIT,
            "--set", "env.reward.dense_scale=1.0", *(wset(r) if weights else []), *args,
            "--condition", f"i_r{r:g}", "--out", str(out)]


def run_jobs(jobs: list[list[str]], parallel: int) -> None:
    active: list[subprocess.Popen] = []
    for j in jobs:
        while len(active) >= parallel:
            active = [p for p in active if p.poll() is None]
            if len(active) >= parallel:
                active[0].wait()
        print(" ".join(j[3:]), flush=True)
        active.append(subprocess.Popen(j, stdout=subprocess.DEVNULL))
    for p in active:
        p.wait()


def finished(prefix: str) -> list[str]:
    return [f"{prefix}_s{s}" for s in range(3) if (RUNS / f"{prefix}_s{s}" / "val_model.zip").exists()]   # finished, or cut with a val checkpoint


def cmd_base(parallel: int) -> None:
    jobs = [ev(EVAL / f"i_fresh3_base_r{r:g}.csv", r, "--methods", *BASE) for r in RATIOS
            if not (EVAL / f"i_fresh3_base_r{r:g}.csv").exists()]
    run_jobs(jobs, parallel)


def eval_e_best() -> None:
    """observation study best plain RL (results/models/e_best_tune_std_s*.zip) at the main weight."""
    from glider_rl.evaluate import evaluate, rl_policy
    from glider_rl.utils import load_config, set_by_path, split_seeds
    out = EVAL / "i_fresh3_e_best_r1.csv"
    if out.exists():
        return
    cfg = load_config(MODELS / "e_best_tune_std_config.yaml")
    set_by_path(cfg, "env.reward.dense_scale", 1.0)
    rows = []
    for s in range(5):
        z = MODELS / f"e_best_tune_std_s{s}.zip"
        if z.exists():
            rows += evaluate(rl_policy(z), cfg, split_seeds(load_config(BCFG), SPLIT), None,
                             {"method": "e_best_plain_rl", "run": z.stem, "train_seed": s, "condition": "i_r1", "split": SPLIT})
    pd.DataFrame(rows).to_csv(out, index=False)


def cmd_rl(parallel: int) -> None:
    jobs = []
    for r in RATIOS:
        for fam, label in (("i_res", "residual_rl_hybrid"), ("i_cons", "plain_rl_consfix")):
            for run in finished(f"{fam}_r{r:g}"):
                o = EVAL / f"i_fresh3_{run}.csv"
                if not o.exists():   # run config carries its own weights
                    jobs.append(ev(o, r, "--runs", run, "--rl-label", label, weights=False))
    if not (EVAL / "i_fresh3_e_best_r1.csv").exists():
        jobs.append([sys.executable, __file__, "ebest"])
    run_jobs(jobs, parallel)


def load(*paths: Path) -> pd.DataFrame:
    df = pd.concat([pd.read_csv(p) for p in paths if p.exists()], ignore_index=True)
    df["J"] = -(df.R_time + df.R_energy)
    return df


def cmd_report() -> None:
    summ, paired, glide, crit = [], [], [], []
    by_r = {}
    for r in RATIOS:
        df = load(EVAL / f"i_fresh3_base_r{r:g}.csv", *sorted(EVAL.glob(f"i_fresh3_i_*_r{r:g}_s*.csv")),
                  *( [EVAL / "i_fresh3_e_best_r1.csv"] if r == 1.0 else []))
        by_r[r] = df
        for m, d in df.groupby("method", sort=False):
            ps = d.groupby("train_seed").success.mean()
            sd = d[d.success]
            glide.append({"ratio": r, "method": m, "n_seeds": d.train_seed.nunique(),
                          "glide_mean_deg": d.glide_mean_deg.mean(),
                          "glide_seed_std_deg": d.groupby("train_seed").glide_mean_deg.mean().std(ddof=1) if d.train_seed.nunique() > 1 else 0.0,
                          "glide_across_maps_std_deg": d.groupby("map_seed").glide_mean_deg.mean().std(),
                          "glide_within_episode_std_deg": d.glide_std_deg.mean()})
            summ.append({"ratio": r, "method": m, "n_seeds": d.train_seed.nunique(), "n_maps": d.map_seed.nunique(),
                         "success_mean": ps.mean(), "success_seed_std": ps.std(ddof=1) if len(ps) > 1 else 0.0,
                         "time_h_on_success": sd.time_s.mean() / 3600, "energy_kJ_on_success": sd.energy_J.mean() / 1000,
                         "J_on_success": sd.J.mean(), "glide_mean_deg": d.glide_mean_deg.mean()})
        for a in [m for m in df.method.unique() if m not in BASE]:
            for b in ("compensated", "planner_energy", "straight", *(["e_best_plain_rl"] if r == 1.0 and a != "e_best_plain_rl" else [])):
                if b in set(df.method):
                    paired.append({"ratio": r, **b_paired(df, a, b, N_BOOT)})
    S, P, G = pd.DataFrame(summ), pd.DataFrame(paired), pd.DataFrame(glide)
    S.to_csv(RES / "i_summary.csv", index=False)
    P.to_csv(RES / "i_paired.csv", index=False)
    G.to_csv(RES / "i_glide.csv", index=False)

    def g(r, m):
        x = G[(G.ratio == r) & (G.method == m)]
        return float(x.glide_mean_deg.iloc[0]) if len(x) else np.nan

    def p(r, a, b):
        x = P[(P.ratio == r) & (P.method == a) & (P.ref == b)]
        return x.iloc[0] if len(x) else None

    for fam in ("residual_rl_hybrid", "plain_rl_consfix"):
        diff = g(0.0, fam) - g(4.0, fam)
        row = {"family": fam, "glide_r0_deg": g(0.0, fam), "glide_r4_deg": g(4.0, fam), "glide_diff_deg": diff,
               "compensated_glide_diff_deg": g(0.0, "compensated") - g(4.0, "compensated"),
               "residual_glide_shift_r0_deg": g(0.0, fam) - g(0.0, "compensated"),
               "residual_glide_shift_r4_deg": g(4.0, fam) - g(4.0, "compensated"),
               "part_glide_diff_ge_3": bool(diff >= 3.0)}
        c = p(1.0, fam, "compensated")
        if c is not None:
            row.update({"J_ratio_vs_comp_r1": c.J_ratio_mean, "J_ratio_vs_comp_r1_ci_hi": c.J_ratio_ci_hi,
                        "success_diff_vs_comp_r1": c.success_diff, "success_diff_vs_comp_r1_ci_hi": c.success_diff_ci_hi,
                        "part_J_and_success": bool(c.J_ratio_mean <= 0.98 and c.J_ratio_ci_hi < 1 and c.success_diff_ci_hi >= 0)})
            row["glide_learned"] = bool(row["part_glide_diff_ge_3"] and row["part_J_and_success"])
        else:
            row["part_J_and_success"] = "not evaluable (no main-weight run)"
            row["glide_learned"] = "not evaluable"
        for r in RATIOS:
            q = p(r, fam, "planner_energy")
            if q is not None:
                row[f"beats_planner_r{r:g}"] = bool(q.J_ratio_ci_hi < 1 and q.success_diff_ci_hi >= 0)
                row[f"J_ratio_vs_planner_r{r:g}"] = q.J_ratio_mean
                row[f"J_ratio_vs_planner_r{r:g}_ci"] = f"[{q.J_ratio_ci_lo:.3f}, {q.J_ratio_ci_hi:.3f}]"
                row[f"success_diff_vs_planner_r{r:g}"] = q.success_diff
        crit.append(row)
    C = pd.DataFrame(crit)
    C.to_csv(RES / "i_criteria.csv", index=False)
    pd.set_option("display.width", 250)
    print(S.round(3).to_string())
    print(P[["ratio", "method", "ref", "n_seeds", "success_a", "success_ref", "success_diff", "success_diff_ci_lo",
             "success_diff_ci_hi", "n_maps", "J_ratio_mean", "J_ratio_ci_lo", "J_ratio_ci_hi"]].round(3).to_string())
    print(G.round(2).to_string())
    print(C.T.to_string())
    figure(S, G)


def figure(S: pd.DataFrame, G: pd.DataFrame) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    for m, mk in (("compensated", "s"), ("planner_energy", "^"), ("residual_rl_hybrid", "o"), ("plain_rl_consfix", "x"),
                  ("straight", "v"), ("e_best_plain_rl", "D")):
        s = S[S.method == m].sort_values("ratio")
        if len(s):
            ax[0].plot(s.ratio, s.glide_mean_deg, marker=mk, label=m)
            ax[1].plot(s.ratio, s.success_mean, marker=mk, label=m)
    ax[0].set(xlabel="w_energy / w_time", ylabel="mean glide angle [deg]", title="Glide vs weight (fresh3)")
    ax[1].set(xlabel="w_energy / w_time", ylabel="success rate", title="Success (fresh3)")
    ax[0].legend(fontsize=7)
    fig.suptitle("residual RL follow-up (first run): residual RL = HYBRID (compensated rule + learned correction)", fontsize=9)
    fig.tight_layout()
    (RES / "figures").mkdir(exist_ok=True)
    fig.savefig(RES / "figures" / "i_glide_success.png", dpi=130)


if __name__ == "__main__":
    cmd = sys.argv[1]
    par = int(sys.argv[sys.argv.index("--parallel") + 1]) if "--parallel" in sys.argv else 4
    {"base": lambda: cmd_base(par), "rl": lambda: cmd_rl(par), "report": cmd_report, "ebest": eval_e_best}[cmd]()
