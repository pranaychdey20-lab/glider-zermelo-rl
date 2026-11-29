# Residual RL runs, one by one (Track I2)

**Two kinds of learner, named the same way everywhere:**
- **Plain RL** = PPO outputs the heading change AND the glide angle itself (Track D/E). It has a glide action and is trained on it, but it ignores it: it flies about 23 deg (the middle of the range) at every weight. Not retrained here; the 5-seed Track E model is evaluated on the same maps.
- **Residual RL (hybrid)** = the hand-written `compensated` rule decides heading and glide; PPO only learns a small correction added on top (heading change +/-15 deg per step, glide +/-4 deg). Before training the correction is exactly 0, so the untrained agent IS the rule (Johannink et al. 2019). It is a hybrid, not RL from scratch.

**Setup (same for every run).** Simulation only. 2M PPO steps, discount 0.999, gamma-correct progress shaping, VecNormalize, LR decay + target KL 0.02, checkpoint chosen on validation maps 10000-10099. Weights w_energy/w_time 0 (time only), 1 (main) and 4 (energy x4); seeds 0-2 at each weight, plus seeds 3-4 at weight 1. Pre-registered in docs/EVAL_PROTOCOL.md (Track I2, 12:20 UTC; amendment 12:38 UTC). Every run was tested ONCE on 200 fresh maps (800000-800199). Numbers: `results/i2_per_run.csv`, `i2_summary.csv`, `i2_criteria.csv`, figure `results/figures/i2_per_seed.png`.

**How to read a run's line.** "J ratio vs rule" < 1 means cheaper than the compensated rule on the weighted time + energy cost, on maps both solve. "Residual shift" = glide of the hybrid minus glide of the rule on the same maps: it is the part of the glide the learner itself changed. A glide that changes with the weight while the shift is ~0 is the RULE's behaviour, not learning.

SUMMARY_PLACEHOLDER

**Earlier, preliminary result (1 seed, 1M steps, maps 700000-700199; Track I).** Main weight: J ratio vs rule 0.970 (CI 0.949-0.991), success 57.5% vs 57.0%; glide gap 3.3 deg vs the rule's own 4.2 deg (`results/i_criteria.csv`). Kept for comparison; the 3-5-seed result below replaces it.
