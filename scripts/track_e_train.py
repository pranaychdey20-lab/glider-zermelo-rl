"""observation study launcher: observation study + tuning runs, ordered seed-major (all configs at seed 0,
then seed 1, then seed 2) so that a time cut removes the same seed from every configuration.
Usage: python scripts/track_e_train.py [group ...]   (default: e_obs e_tune)"""
import sys

from glider_rl.experiments import all_runs, launch

groups = sys.argv[1:] or ["e_obs", "e_tune"]
runs = sorted([r for r in all_runs() if r.group in groups], key=lambda r: (r.seed, r.group != "e_obs"))
launch(runs, parallel=4, timesteps=None)
