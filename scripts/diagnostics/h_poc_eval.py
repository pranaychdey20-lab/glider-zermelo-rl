"""glide diagnosis PoC evaluation on validation maps 10000-10099: mean glide, success, return, J per run (val_model.zip)."""
import csv, sys
from pathlib import Path
import numpy as np
from glider_rl.utils import RESULTS_DIR, split_seeds
from glider_rl.evaluate import rl_policy, run_config, evaluate

rows = []
for run in sys.argv[1:]:
    rd = RESULTS_DIR / "runs" / run
    cfg = run_config(rd)
    maps = split_seeds(cfg, "val")[:100]
    assert maps.min() >= 10000 and maps.max() <= 10099
    for which in ("auto", "final"):
        eps = evaluate(rl_policy(rd, which), cfg, maps, None, {})
        succ = [e for e in eps if e["success"]]
        rows.append({"run": run, "checkpoint": "val_model" if which == "auto" else "final",
                     "gamma": cfg["ppo"]["gamma"], "w_energy": cfg["env"]["reward"]["w_energy"],
                     "action_mode": cfg["env"]["action_mode"], "success": np.mean([e["success"] for e in eps]),
                     "glide_mean_deg": np.mean([e["glide_mean_deg"] for e in eps]),
                     "glide_within_ep_std_deg": np.mean([e["glide_std_deg"] for e in eps]),
                     "return": np.mean([sum(e[f"R_{k}"] for k in ("time", "energy", "progress", "terminal")) for e in eps]),
                     "J_on_success": np.mean([-(e["R_time"] + e["R_energy"]) for e in succ]) if succ else np.nan})
        print(rows[-1], flush=True)
out = RESULTS_DIR / "h_poc_val.csv"
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
