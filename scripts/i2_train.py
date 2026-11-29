"""Track I2 launcher: 9 residual-RL (hybrid) runs, seeds 0-2 x weights 0/1/4, seed-major, 1.5M steps
(EVAL_PROTOCOL.md Track I2 entry). Usage: python scripts/i2_train.py"""
from glider_rl.experiments import all_runs, launch

runs = [r for r in all_runs() if r.group == "i2_res"]   # already seed-major
launch(runs, parallel=4, timesteps=1_500_000)
