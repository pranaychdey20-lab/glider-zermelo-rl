# From papers to the build: what is used, what is not

Status column is updated by the implementation session. "Coincident" = the build did the same thing before the papers were read (not derived from them).

| # | Idea | Source | In our build before this step | Planned change | Status |
|---|---|---|---|---|---|
| 1 | Observe local current velocity | R1, R10 | Yes (local current + 5x5 patch) | keep | Coincident |
| 2 | Observation ablation: position-only / velocity only / patch / patch + short history | R1, R10 | Only "no current" ablation | replicate on our maps | **Used (Track E)**: flow-blind / + local current / full, 3 seeds each, fresh maps 500000-500199. Success 56.3% / 60.8% / 64.8%, same order as R1 but much smaller steps; + local current beats flow-blind on success but not on J (results/e_paired.csv). Short-history variant not done. |
| 3 | Short memory (M past current readings) | R10 | No | add history option, M in {1,5,10} | TODO |
| 4 | No absolute position in the observation | R1 | Absolute x/L, y/L included (to see walls) | ablation without it (walls then seen via distance-to-wall features) | **Used, partly (Track E)**: variants (a) and (b) have no absolute position (as in R1); (c) has it. (c) is not significantly better than (b) on J; it is not a clean one-factor test because (c) also adds the patch and global map. No distance-to-wall features. |
| 5 | Do not give global field parameters | R10 | Not given | keep; document | Coincident |
| 6 | Strong local-information baseline (analog of surfing) | R6 | Only naive straight-line vs a global planner | add "current-compensated heading" heuristic (local current only) | Done (Track D: `compensated`, `compensated_nom`; RL beats it on success but not on the weighted objective, results/b_paired.csv) |
| 7 | PPO recipe: obs normalisation, LR anneal, target KL 0.02, clip 0.1, GAE, small nets, best-checkpoint on validation, more seeds | R6 | LR decay + target KL added after 6M run failed; no obs normalisation, no checkpoint selection | add VecNormalize, clip 0.1, validation checkpoint selection | **Used; tuning tried, no effect on the glide (Track E)**: Track D recipe + 6 configs on validation (clip 0.1, entropy, initial std, R6 nets + clip 0.1, shaping x10, glide gain x3). Best `tune_std`: +0.18 validation return (below seed std); on test J ratio 0.967 vs untuned (CI 0.952-0.986), still 20 points below the planner. Glide stayed 22.8-23.3 deg in every config (results/e_val_configs.csv). R6's separate actor/critic LRs not tried. |
| 8 | Reward = -time + scaled shaping + bonus (+ control penalty) | R1, R10 | Same form | keep; try shaping scale | **Tried, no effect (Track E `shape10`)**: time/energy/progress terms x10, validation return 2.93 vs 2.89 reference (seed std 0.25), glide 22.8 deg. |
| 9 | Compare RL to planner knowing the whole flow; expect gap | R1 | Done | report gap in context of R1 | Done |
| 10 | Privileged-information RL (planner cost-to-go / waypoint as input) to try to beat the planner | not in the 3 papers; motivated by R1's open-loop vs closed-loop argument and R7 (not read) | No | optional hybrid experiment, clearly labelled as privileged-information | TODO |
