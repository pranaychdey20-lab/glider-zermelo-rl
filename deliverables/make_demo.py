"""Make a demo animation (GIF + MP4) whose legend names the two kinds of RL explicitly.

    python deliverables/make_demo.py --kind plain    --map 10006          # plain RL (PPO) vs straight line and planner
    python deliverables/make_demo.py --kind residual --map 10006          # residual RL (hybrid) vs compensated rule and planner
    python deliverables/make_demo.py --kind legacy   --map 10006          # plain RL (PPO) trained with my first (legacy) energy model
    python deliverables/make_demo.py --all-deliverable                    # the demos used in the report and slides
Options: --weight {0,1,4} and --seed (training seed) for --kind residual/plain; --field double_gyre; --out PATH (without extension).
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from glider_rl import animate  # noqa: E402
from glider_rl.utils import load_config  # noqa: E402

PLAIN = ("plain RL (PPO)", "#2e8b3e")
RESID = ("residual RL (hybrid)", "#2e8b3e")
M = ROOT / "results" / "models"


def make(kind, map_seed, out, field=None, seed=0, weight=1):
    if kind == "plain":
        cfg_path, model, methods, style = M / "e_best_tune_std_config.yaml", M / f"e_best_tune_std_s{seed}.zip", ["straight", "planner_energy", "rl"], PLAIN
    elif kind == "residual":
        pre = "i2_res" if (M / f"i2_res_r{weight}_s{seed}.zip").exists() else "i_res"   # final rerun models first
        cfg_path, model, methods, style = M / f"{pre}_r{weight}_s{seed}_config.yaml", M / f"{pre}_r{weight}_s{seed}.zip", ["compensated", "planner_energy", "rl"], RESID
    elif kind == "legacy":
        cfg_path, model, methods, style = None, M / "main_s0.zip", ["straight", "planner_time", "rl"], PLAIN
    else:
        raise SystemExit("unknown kind")
    cfg = load_config(str(cfg_path) if cfg_path else None)
    animate.STYLE["rl"] = style
    task, runs = animate.record_runs(map_seed, methods, cfg, str(model), field)
    for r in runs:
        if r.get("method") == "rl":
            r["label"], r["color"] = style
    title = f"map {map_seed} ({task.kind}); {style[0]}"
    paths = animate.animate_runs(task, runs, cfg, Path(out), title)
    write_summary(runs, cfg, Path(out))
    return paths


def write_summary(runs, cfg, out):
    dt = cfg["glider"]["dt_s"]
    rows = [{"label": r["label"], "method": r.get("method"), "reason": str(r["reason"]), "time_h": (len(r["traj"]) - 1) * dt / 3600.0,
             "energy_kJ": float(r["energy_trace"][-1]) / 1000.0} for r in runs]
    Path(str(out) + ".json").write_text(json.dumps(rows, indent=1))


def relabel_saved(npz, out_dir):
    """Re-render a saved legacy trajectory file with the legend 'plain RL (PPO)'."""
    cfg = load_config()
    task, runs, note = animate.load_runs(Path(npz), cfg)
    for r in runs:
        if r.get("method") == "rl" or "RL" in str(r.get("label", "")):
            r["label"] = PLAIN[0]
    out = Path(out_dir) / Path(npz).stem
    paths = animate.animate_runs(task, runs, cfg, out, f"map {task.seed} ({task.kind}) {note}".strip())
    write_summary(runs, cfg, out)
    return paths


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kind", default="plain", choices=["plain", "residual", "legacy"])
    ap.add_argument("--map", type=int, default=10006)
    ap.add_argument("--field", default=None)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--weight", type=int, default=1, choices=[0, 1, 4])
    ap.add_argument("--out", default=str(ROOT / "results" / "figures" / "my_demo"))
    ap.add_argument("--all-deliverable", action="store_true")
    a = ap.parse_args()
    if a.all_deliverable:
        d = ROOT / "deliverables" / "assets" / "demos"; d.mkdir(parents=True, exist_ok=True)
        for p in make("plain", 10006, d / "demo_plain_rl_val10006"): print("wrote", p)
        for p in make("residual", 10006, d / "demo_residual_rl_val10006"): print("wrote", p)
        for n in ("demo_3way_val10006", "demo_heldout_gyre_test100000", "demo_rl_failure_val10000"):
            for p in relabel_saved(ROOT / "results" / "trajectories" / f"{n}.npz", d): print("wrote", p)
        return
    for p in make(a.kind, a.map, a.out, a.field, a.seed, a.weight):
        print("wrote", p)


if __name__ == "__main__":
    main()
