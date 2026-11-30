"""residual RL follow-up (first run) launcher: residual RL + consistency-fix runs, seed-major order (a time cut removes the
same seed everywhere), 1M steps each (EVAL_PROTOCOL.md residual RL follow-up (first run) entry).
Usage: python scripts/i_train.py"""
from glider_rl.experiments import all_runs, launch

runs = sorted([r for r in all_runs() if r.group in ("i_res", "i_cons")], key=lambda r: (r.seed, r.group != "i_res"))
launch(runs, parallel=4, timesteps=1_000_000)
