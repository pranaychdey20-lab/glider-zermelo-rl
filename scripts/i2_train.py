"""residual RL follow-up (rerun) launcher: 9 residual-RL (hybrid) runs, seeds 0-2 x weights 0/1/4, seed-major, 2M steps (amendment 12:38 UTC; seeds 3-4 at weight 1 last)
(EVAL_PROTOCOL.md residual RL follow-up (rerun) entry). Usage: python scripts/i2_train.py"""
from glider_rl.experiments import all_runs, launch

runs = [r for r in all_runs() if r.group == "i2_res"]   # already seed-major
launch(runs, parallel=4, timesteps=2_000_000)
