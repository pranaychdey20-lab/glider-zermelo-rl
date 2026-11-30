"""Reproduce every table, figure and animation from saved raw results.

    python run_all.py            # no model needed: CSVs + trajectories -> summaries, figures, GIF/MP4
    python run_all.py --evaluate # re-run all evaluations from trained models (results/runs/*/model.zip)
    python run_all.py --full     # retrain everything, re-evaluate, re-record demos, then regenerate
    python run_all.py --evaluate-b  # energy-model redesign (buoyancy model): run its evaluations (fresh split, once)

Raw inputs: results/eval/*.csv (one row per episode), results/runs/*/episodes.csv
(training logs), results/trajectories/*.npz (recorded demo trajectories).
Outputs: results/summary.csv (main test table), results/summary_all.csv (every condition),
results/paired_ratios.csv (per-map RL / baseline energy and time ratios),
results/figures/*.png|gif|mp4.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from glider_rl import plots  # noqa: E402
from glider_rl.animate import render_saved  # noqa: E402
from glider_rl.evaluate import paired_ratios, summarize  # noqa: E402
from glider_rl.experiments import PARETO_RATIOS, pareto_weights  # noqa: E402
from glider_rl.utils import bootstrap_ci, load_config  # noqa: E402

RES = ROOT / "results"
EVAL = RES / "eval"
FIG = RES / "figures"
NOISE = (0.05, 0.1, 0.2, 0.3)
MAIN_SEEDS = range(5)
SUB_SEEDS = range(3)


def ev(*args: str, split: str = "test") -> list[str]:
    """Command line of one evaluation job."""
    return [sys.executable, "-m", "glider_rl.evaluate", "--split", split, *args]


def eval_jobs() -> list[list[str]]:
    """Every evaluation behind the reported numbers (test maps only)."""
    main_runs = [f"main_s{s}" for s in MAIN_SEEDS]
    jobs = [
        ev("--methods", "straight", "planner_time", "planner_energy", "random", "--condition", "main",
           "--out", str(EVAL / "test_main_baselines.csv")),
        ev("--runs", *main_runs, "--condition", "main", "--out", str(EVAL / "test_main_rl.csv")),
        ev("--kind", "double_gyre", "--methods", "straight", "planner_time", "planner_energy",
           "--condition", "double_gyre", "--out", str(EVAL / "test_gyre_baselines.csv")),
        ev("--kind", "double_gyre", "--runs", *main_runs, "--condition", "double_gyre",
           "--out", str(EVAL / "test_gyre_rl.csv")),
    ]
    for sd in NOISE:
        jobs.append(ev("--runs", *main_runs, "--condition", f"noise_{sd:g}", "--set", f"env.obs_noise_std_mps={sd}",
                       "--out", str(EVAL / f"test_noise{sd:g}_rl.csv")))
    for r in PARETO_RATIOS:
        wt, we = pareto_weights(r)
        runs = [f"main_s{s}" for s in SUB_SEEDS] if r == 1.0 else [f"pareto_r{r:g}_s{s}" for s in SUB_SEEDS]
        jobs.append(ev("--runs", *runs, "--rl-label", f"rl_r{r:g}", "--condition", "pareto",
                       "--out", str(EVAL / f"test_pareto_r{r:g}_rl.csv")))
        jobs.append(ev("--methods", "planner_energy", "--suffix", f"_r{r:g}", "--condition", "pareto",
                       "--set", f"env.reward.w_time={wt}", f"env.reward.w_energy={we}",
                       "--out", str(EVAL / f"test_pareto_r{r:g}_planner.csv")))
    for abl in ("nocurrent", "noenergy", "fixedmap"):
        jobs.append(ev("--runs", *[f"abl_{abl}_s{s}" for s in SUB_SEEDS], "--rl-label", f"rl_{abl}",
                       "--condition", "ablations", "--out", str(EVAL / f"test_abl_{abl}.csv")))
    jobs.append(ev("--runs", *[f"main_s{s}" for s in SUB_SEEDS], "--condition", "ablations",
                   "--out", str(EVAL / "test_abl_main_rl.csv")))
    jobs.append(ev("--runs", *[f"long_s{s}" for s in MAIN_SEEDS], "--rl-label", "rl_long", "--condition", "long",
                   "--out", str(EVAL / "test_long_rl.csv")))   # extra experiment (6M steps)
    jobs.append(ev("--runs", *[f"stable_s{s}" for s in MAIN_SEEDS], "--rl-label", "rl_stable",
                   "--condition", "stable", "--out", str(EVAL / "test_stable_rl.csv")))   # extra 2
    jobs += [   # confirmatory split, used once (EVAL_PROTOCOL.md)
        ev("--methods", "straight", "planner_time", "planner_energy", "--condition", "confirm",
           "--out", str(EVAL / "confirm_baselines.csv"), split="confirm"),
        ev("--runs", *main_runs, "--condition", "confirm", "--out", str(EVAL / "confirm_main_rl.csv"), split="confirm"),
        ev("--runs", *[f"stable_s{s}" for s in MAIN_SEEDS], "--rl-label", "rl_stable", "--condition", "confirm",
           "--out", str(EVAL / "confirm_stable_rl.csv"), split="confirm"),
    ]
    return jobs


def load(*names: str, condition: str | None = None) -> pd.DataFrame:
    """Concatenate raw CSVs (optionally relabelling their condition)."""
    frames = [pd.read_csv(EVAL / n) for n in names if (EVAL / n).exists()]
    if not frames:
        return pd.DataFrame(columns=["method", "condition", "map_seed", "train_seed", "success"])
    df = pd.concat(frames, ignore_index=True)
    if condition:
        df["condition"] = condition
    return df


def summaries(n_boot: int) -> pd.DataFrame:
    """Build every summary table from raw CSVs."""
    base = load("test_main_baselines.csv")
    base_nr = base[base.method != "random"]
    parts = [load("test_main_baselines.csv", "test_main_rl.csv"),
             load("test_gyre_baselines.csv", "test_gyre_rl.csv")]
    for sd in NOISE:   # baselines read true currents: their rows are the noise-free ones
        parts.append(pd.concat([base_nr.assign(condition=f"noise_{sd:g}"),
                                load(f"test_noise{sd:g}_rl.csv")], ignore_index=True))
    pareto = [f"test_pareto_r{r:g}_{k}.csv" for r in PARETO_RATIOS for k in ("rl", "planner")]
    parts.append(pd.concat([base[base.method == "straight"].assign(condition="pareto"),
                            load(*pareto, condition="pareto")], ignore_index=True))
    abl = [f"test_abl_{a}.csv" for a in ("nocurrent", "noenergy", "fixedmap")] + ["test_abl_main_rl.csv"]
    parts.append(pd.concat([base_nr.assign(condition="ablations"), load(*abl, condition="ablations")],
                           ignore_index=True))
    parts.append(pd.concat([base_nr.assign(condition="long"), load("test_main_rl.csv", condition="long"),
                            load("test_long_rl.csv")], ignore_index=True))
    parts.append(pd.concat([base_nr.assign(condition="stable"), load("test_main_rl.csv", condition="stable"),
                            load("test_stable_rl.csv")], ignore_index=True))
    parts.append(load("confirm_baselines.csv", "confirm_main_rl.csv", "confirm_stable_rl.csv"))
    out = []
    for p in parts:
        if not p.empty and (p.method.str.startswith("rl_").any() or p.condition.iloc[0] in ("main", "double_gyre", "confirm")
                            or p.condition.iloc[0].startswith("noise")):
            out.append(summarize(p, n_boot=n_boot))
    s = pd.concat(out, ignore_index=True)
    rl = load("test_main_baselines.csv", "test_main_rl.csv", "test_stable_rl.csv", "test_long_rl.csv")
    pairs = [paired_ratios(rl, m, ref, n_boot) for m in ("rl", "rl_stable", "rl_long")
             for ref in ("planner_energy", "planner_time", "straight") if (rl.method == m).any()]
    conf = load("confirm_baselines.csv", "confirm_main_rl.csv", "confirm_stable_rl.csv")
    pairs += [{"split": "confirm", **paired_ratios(conf, m, ref, n_boot)} for m in ("rl", "rl_stable")
              for ref in ("planner_energy", "planner_time", "straight") if (conf.method == m).any()]
    pd.DataFrame(pairs).fillna({"split": "test"}).to_csv(RES / "paired_ratios.csv", index=False)
    s.to_csv(RES / "summary_all.csv", index=False)
    main = s[s.condition == "main"]
    main.to_csv(RES / "summary.csv", index=False)
    return s


def figures(s: pd.DataFrame, cfg: dict) -> None:
    """All static figures and animations."""
    FIG.mkdir(parents=True, exist_ok=True)
    runs = RES / "runs"
    groups = {"main (w_t=w_e=1)": sorted(runs.glob("main_s*"))}
    for a in ("nocurrent", "noenergy"):   # fixed-map runs train on one map: not comparable, omitted
        groups[f"ablation: {a}"] = sorted(runs.glob(f"abl_{a}_s*"))
    groups = {k: [p for p in v if (p / "episodes.csv").exists()] for k, v in groups.items()}
    groups = {k: v for k, v in groups.items() if v}
    if groups:
        plots.training_curves(groups, FIG / "training_curves.png")
    titles = {"main": "Test maps (200, eddies + jets); RL = 5 training seeds",
              "double_gyre": "Held-out time-varying double gyre (200 test maps); RL = 5 seeds",
              "ablations": "Ablations on test maps (RL variants: 3 seeds each)",
              "long": "Extra: RL trained 2M (rl) vs 6M steps (rl_long), 5 seeds each, test maps",
              "stable": "Extra: RL main (rl) vs LR decay + target KL (rl_stable), 2M steps, 5 seeds each",
              "confirm": "Confirmatory split (200 fresh maps 200000-200199, used once): main vs stable RL"}
    for cond, title in titles.items():
        if (s.condition == cond).any():
            plots.results_bars(s, cond, FIG / f"results_{cond}.png", title)
    if (s.condition == "pareto").any():
        plots.pareto_plot(s, "pareto", FIG / "pareto.png")
    levels = {"main": 0.0, **{f"noise_{sd:g}": sd for sd in NOISE}}
    if s.condition.str.startswith("noise").any():
        plots.robustness_plot(s, levels, FIG / "robustness_noise.png")
    for npz in sorted((RES / "trajectories").glob("*.npz")):
        for p in render_saved(npz, cfg, FIG):
            print("wrote", p)


# ------------------------------------------------------------------ Energy-model redesign (buoyancy)
BCFG = ROOT / "configs" / "buoyancy.yaml"
B_MAIN = [f"b_main_s{s}" for s in MAIN_SEEDS]
B_BASE = ("straight", "compensated", "compensated_nom", "planner_time", "planner_energy")
B_PRIV = ("planner_time_full", "planner_energy_full")


def bev(*args: str, kind: str | None = None) -> list[str]:
    """One energy-model redesign evaluation job on the fresh test split (configs/buoyancy.yaml)."""
    k = ["--kind", kind] if kind else []
    return [sys.executable, "-m", "glider_rl.evaluate", "--config", str(BCFG), "--split", "fresh", *k, *args]


def b_eval_jobs() -> list[list[str]]:
    """Every energy-model redesign evaluation (pre-registered in docs/EVAL_PROTOCOL.md; run once)."""
    jobs = [bev("--methods", *B_BASE, "random", "--condition", "b_main", "--out", str(EVAL / "b_main_baselines.csv")),
            bev("--runs", *B_MAIN, "--condition", "b_main", "--out", str(EVAL / "b_main_rl.csv")),
            bev("--methods", *B_PRIV, "--condition", "b_main", "--out", str(EVAL / "b_priv_baselines.csv")),
            bev("--methods", *B_BASE, *B_PRIV, "--condition", "b_gyre", "--out", str(EVAL / "b_gyre_baselines.csv"),
                kind="double_gyre"),
            bev("--runs", *B_MAIN, "--condition", "b_gyre", "--out", str(EVAL / "b_gyre_rl.csv"), kind="double_gyre")]
    for r in PARETO_RATIOS:
        wt, we = pareto_weights(r)
        runs = B_MAIN[:3] if r == 1.0 else [f"b_pareto_r{r:g}_s{s}" for s in SUB_SEEDS]
        jobs.append(bev("--runs", *runs, "--rl-label", f"rl_r{r:g}", "--condition", "b_pareto",
                        "--out", str(EVAL / f"b_pareto_r{r:g}_rl.csv")))
        jobs.append(bev("--methods", "planner_energy", "compensated", "planner_energy_full", "--suffix", f"_r{r:g}",
                        "--condition", "b_pareto", "--set", f"env.reward.w_time={wt}", f"env.reward.w_energy={we}",
                        "--out", str(EVAL / f"b_pareto_r{r:g}_baselines.csv")))
    return jobs


def b_paired(df: pd.DataFrame, a: str, b: str, n_boot: int, cols=("time_s", "energy_J", "J")) -> dict:
    """Paired comparison of method ``a`` against ``b`` (either may have several training seeds).

    success_diff: per-map seed-averaged success a - b; ratios: per (seed of a, map) a / (seed-mean of b)
    on maps where that seed of a and every seed of b succeed; mean +/- std over a's seeds and a
    bootstrap CI over maps of the seed-averaged per-map ratio.
    """
    da, db = df[df.method == a], df[df.method == b]
    sa, sb = da.groupby("map_seed").success.mean(), db.groupby("map_seed").success.mean()
    diff = (sa - sb).dropna()
    out = {"method": a, "ref": b, "n_seeds": da.train_seed.nunique(), "success_a": float(sa.mean()),
           "success_ref": float(sb.mean()), "success_diff": float(diff.mean())}
    out["success_diff_ci_lo"], out["success_diff_ci_hi"] = bootstrap_ci(diff.values, n_boot)
    ok_b = db.groupby("map_seed").success.all()
    ref = db.groupby("map_seed")[list(cols)].mean()
    d = da[da.success & da.map_seed.map(ok_b).fillna(False).astype(bool)].copy()
    out["n_maps"] = d.map_seed.nunique()
    for c in cols:
        d[c + "_ratio"] = d[c].values / d.map_seed.map(ref[c]).values
        per_seed = d.groupby("train_seed")[c + "_ratio"].mean()
        out[f"{c}_ratio_mean"] = float(per_seed.mean()) if len(per_seed) else np.nan
        out[f"{c}_ratio_std"] = float(per_seed.std(ddof=1)) if len(per_seed) > 1 else 0.0
        out[f"{c}_ratio_ci_lo"], out[f"{c}_ratio_ci_hi"] = bootstrap_ci(
            d.groupby("map_seed")[c + "_ratio"].mean().values, n_boot)
    return out


def b_verdict(r: dict) -> str:
    """Pre-registered decision rule (EVAL_PROTOCOL.md, energy-model redesign question 1)."""
    if r["success_diff_ci_hi"] < 0 or r["J_ratio_ci_lo"] > 1:
        return "ref better"
    if r["J_ratio_ci_hi"] < 1:   # success not lower (CI reaches 0 or above) and objective lower
        return "method better"
    return "no significant difference"


def b_load(*names: str, condition: str | None = None) -> pd.DataFrame:
    df = load(*names, condition=condition)
    if not df.empty and "R_time" in df:
        df["J"] = -(df.R_time + df.R_energy)   # weighted time+energy objective of the run's weights
    return df


def b_summaries(n_boot: int) -> pd.DataFrame | None:
    """energy-model redesign tables: results/b_summary.csv, b_paired.csv, b_tradeoff.csv, b_glide.csv."""
    if not (EVAL / "b_main_baselines.csv").exists():
        return None
    base = b_load("b_main_baselines.csv")
    rl = b_load("b_main_rl.csv")
    priv = b_load("b_priv_baselines.csv")
    gyre = b_load("b_gyre_baselines.csv", "b_gyre_rl.csv")
    parts = {"b_main": pd.concat([base, rl], ignore_index=True),
             "b_privileged": pd.concat([base[base.method != "random"], rl, priv], ignore_index=True),
             "b_gyre": gyre[~gyre.method.isin(B_PRIV)],
             "b_gyre_privileged": gyre}
    pareto_files = [f"b_pareto_r{r:g}_{k}.csv" for r in PARETO_RATIOS for k in ("rl", "baselines")]
    par = b_load(*pareto_files)
    if not par.empty:
        parts["b_pareto"] = pd.concat([base[base.method.isin(["straight", "planner_time"])], par], ignore_index=True)
    summ = []
    for cond, d in parts.items():
        if d.empty:
            continue
        summ.append(summarize(d.assign(condition=cond), n_boot=n_boot))
    s = pd.concat(summ, ignore_index=True)
    s.to_csv(RES / "b_summary.csv", index=False)
    # paired comparisons + pre-registered verdicts
    pairs = []
    for cond in ("b_main", "b_privileged", "b_gyre", "b_gyre_privileged"):
        d = parts[cond]
        if (d.method == "rl").any():
            for ref in [m for m in d.method.unique() if m not in ("rl", "random")]:
                pairs.append({"condition": cond, **b_paired(d, "rl", ref, n_boot)})
        if cond == "b_main":   # baselines among themselves (context)
            for a, ref in (("planner_energy", "planner_time"), ("compensated", "straight"),
                           ("planner_energy", "compensated")):
                pairs.append({"condition": cond, **b_paired(d, a, ref, n_boot)})
    pt = pd.DataFrame(pairs)
    if not pt.empty:
        pt["verdict"] = [b_verdict(r) for r in pt.to_dict("records")]
        pt.to_csv(RES / "b_paired.csv", index=False)
    # pre-registered question 2: is there a genuine time-energy trade-off within a family?
    if "b_pareto" in parts:
        d = parts["b_pareto"]
        rows = []
        for fam in ("rl", "planner_energy", "compensated", "planner_energy_full"):
            ms = [f"{fam}_r{r:g}" for r in PARETO_RATIOS if (d.method == f"{fam}_r{r:g}").any()]
            for i, a in enumerate(ms):
                for b in ms[i + 1:]:
                    r = b_paired(d, a, b, n_boot, cols=("time_s", "energy_J"))
                    faster_costlier = r["time_s_ratio_ci_hi"] < 1 and r["energy_J_ratio_ci_lo"] > 1
                    slower_cheaper = r["time_s_ratio_ci_lo"] > 1 and r["energy_J_ratio_ci_hi"] < 1
                    rows.append({"family": fam, **r, "genuine_tradeoff": faster_costlier or slower_cheaper})
        pd.DataFrame(rows).to_csv(RES / "b_tradeoff.csv", index=False)
    # glide angles actually flown
    allb = pd.concat([parts["b_main"], priv, par if not par.empty else None], ignore_index=True)
    g = allb.groupby("method").agg(glide_mean_deg=("glide_mean_deg", "mean"), glide_std_deg=("glide_mean_deg", "std"),
                                   n=("glide_mean_deg", "size")).reset_index()
    g.to_csv(RES / "b_glide.csv", index=False)
    return s


def b_figures(s: pd.DataFrame) -> None:
    """energy-model redesign figures (b_*.png)."""
    runs = RES / "runs"
    groups = {"buoyancy main (w_t=w_e=1)": sorted(runs.glob("b_main_s*"))}
    for r in (0, 16):
        groups[f"buoyancy w_e/w_t={r}"] = sorted(runs.glob(f"b_pareto_r{r}_s*"))
    groups = {k: [p for p in v if (p / "episodes.csv").exists()] for k, v in groups.items()}
    groups = {k: v for k, v in groups.items() if v}
    if groups:
        plots.training_curves(groups, FIG / "b_training_curves.png")
    titles = {"b_main": "Buoyancy model, fresh test maps 400000-400199; same information for RL and planners",
              "b_privileged": "Buoyancy model: + planners on the TRUE field [privileged, separate experiment]",
              "b_gyre": "Buoyancy model, held-out double gyre (fresh seeds); RL = 5 seeds"}
    for cond, title in titles.items():
        if (s.condition == cond).any():
            plots.results_bars(s, cond, FIG / f"b_results_{cond[2:]}.png", title)
    if (s.condition == "b_pareto").any():
        plots.b_pareto_plot(s, "b_pareto", FIG / "b_pareto.png",
                            "Buoyancy model: time vs energy on fresh test maps (RL 3 seeds per weight)")


def main() -> None:
    """CLI entry point."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--evaluate", action="store_true", help="re-run evaluations from trained models")
    ap.add_argument("--full", action="store_true", help="retrain + re-evaluate + re-record demos")
    ap.add_argument("--evaluate-b", action="store_true", help="energy-model redesign: run the buoyancy-model evaluations")
    args = ap.parse_args()
    py = sys.executable
    if args.full:
        subprocess.run([py, "-m", "glider_rl.experiments", "--group", "main", "pareto", "ablations"], check=True)
        subprocess.run([py, str(ROOT / "scripts" / "record_demos.py")], check=True)
    if args.full or args.evaluate:
        for job in eval_jobs():
            print(" ".join(job[2:]), flush=True)
            subprocess.run(job, check=True)
    if args.evaluate_b:
        for job in b_eval_jobs():
            out = Path(job[job.index("--out") + 1])
            if out.exists():   # evaluated once: never overwrite a test-split result
                print("exists, skipped:", out.name)
                continue
            print(" ".join(job[2:]), flush=True)
            subprocess.run(job, check=True)
    cfg = load_config()
    bs = b_summaries(cfg["eval"]["n_bootstrap"])
    if bs is not None:
        b_figures(bs)
    s = summaries(cfg["eval"]["n_bootstrap"])
    print(s[s.condition == "main"].to_string())
    figures(s, cfg)


if __name__ == "__main__":
    main()
