# What each paper did, and what we did with it

Simulation study only. Nothing here is validated against a real glider. Every number comes from a file in `results/`. Test numbers are from fresh maps 500000-500199, evaluated once and pre-registered in docs/EVAL_PROTOCOL.md (Track E).

| Paper | What the paper does (plain words) | What we implemented | Where in code | Result file | What did NOT work / was not done |
|---|---|---|---|---|---|
| **Leonard & Graver 2001** (glide physics) | Derives how fast an underwater glider moves forward for a given glide angle from a lift/drag "polar". Steeper glide = faster but more pump strokes per km. | The steady-glide polar (ROGUE coefficients; their Table II reproduced within 1.6%). Calibrated to Spray (Rudnick & Cole). Combined with a cycle-energy model (structure from Yang 2022). The glide angle becomes a second action, 18.9-27.2 deg. | `src/glider_rl/energy.py` (`GlideModel`), `configs/buoyancy.yaml` | `results/buoyancy_sanity.csv`, `results/buoyancy_sensitivity.csv` | Coefficients are for an 11 kg lab vehicle; only the shape is used. Turning cost is 0. No battery capacity, so no mission range in km. |
| **Gunnarson et al. 2021** (what the swimmer should sense) | Trains RL swimmers that see (a) only the target's relative position, or that position plus (b) local flow velocity or (c) vorticity. Local velocity lifts success from 39% to 100%. Also: reward shaping scaled x10, relative (not absolute) position. | Their central observation study on our maps: (a) `goal` flow-blind, (b) `goal_current` + local current, (c) `full` (+ 5x5 patch, absolute position, coarse global map). 3 seeds each, 2M steps. The x10 shaping scale was tried as tuning config `shape10`. | `src/glider_rl/env.py` (`env.obs_variant`, `env.reward.dense_scale`) | `results/e_summary.csv`, `results/e_paired.csv`, `results/e_glide.csv`, `results/e_val_configs.csv`, `results/figures/e_fresh2.png` | Same order as the paper but small steps: success 56.3% (a), 60.8% (b), 64.8% (c). (b) beats (a) on success (+4.5 points, CI 2.0-7.0) but has a worse objective (J ratio 1.020, CI 1.004-1.035). (c) vs (b) and (c) vs (a): no significant J difference. x10 shaping: no effect (validation return 2.93 vs 2.89, within seed spread). Vorticity variant not run. |
| **Mecanna et al. 2025** (how to make PPO work in flows) | Benchmarks RL against a strong local heuristic ("surfing"). Shows PPO only matches it after careful tuning: obs normalisation, LR annealing, target KL 0.02, clip 0.1, entropy 0, separate small actor/critic, best agent kept, many seeds. | Track D: VecNormalize, LR decay, target KL 0.02, validation checkpoint selection, and the `compensated` local heuristic as the fair baseline. Track E: six documented tuning configs, chosen on validation only: clip 0.1, entropy 0.005, initial std 0.37, Mecanna nets (2x40 / 2x100) + clip 0.1, shaping x10, glide gain x3. The best (`tune_std`) got 5 seeds. | `src/glider_rl/train.py`, `src/glider_rl/experiments.py` (`E_TUNE`), `src/glider_rl/baselines.py` (`compensated`) | `results/e_val_configs.csv`, `results/e_paired.csv` | No config moved the glide off the action midpoint (22.8-23.3 deg vs 23.0). The best gain (+0.18 validation return) is below the reference's seed std (0.25). On the test maps the tuned RL reaches 67.5% vs the planner's 87.5% and does not beat straight-line or compensated on the objective. Separate actor/critic learning rates (paper: 1e-4 / 1e-3) were not tried. |
| **Hayes et al. 2022** (multi-objective RL, one policy for all weights) | One policy, conditioned on the time/energy preference, traces a Pareto front. | **Not applied.** It was gated on a pre-registered "glide learned" test: glide changes by at least 3 deg between energy weights 0 and 4, and J is no worse than compensated. Both glide diagnostics failed it. | - | `results/e_glide_criterion.csv` | The glide moved only 0.24 deg (split) and 0.30 deg (discrete) between weights 0 and 4. A preference input cannot help a policy that does not use its glide. |

## Glide-control diagnostics (added at the student's request, pre-registered 23:35 UTC)
- `split`: RL controls only the glide; the heading comes from the compensated rule.
- `discrete`: 13 heading levels x the planner's 5 glide levels.
- Neither learned to change the glide with the energy weight.
- `split` is WORSE than the compensated rule, which uses the same heading logic: success -4.5 points (CI -7.0 to -2.5) and J ratio 1.055 (CI 1.044-1.064) (`results/e_paired.csv`). `discrete`: success 65.5%, no significant J difference vs compensated. So even with steering removed, PPO picked glides worse than a one-line local rule.

## Bottom line
RL still loses to the energy-aware planner given the same coarse map.
- Best RL: success -20.0 points, CI -26.4 to -13.7.
- Paired objective J ratio 1.171, CI 1.164-1.240.

The three Track D hypotheses for the glide problem were each tested by at least one configuration. None changed the glide:
- weak glide signal (`shape10`): not supported;
- action scaling (`gain3`, `std`): not supported;
- untuned PPO (`clip01`, `ent`, `mecanna`): not supported.

These tests contradict "a quick hyper-parameter fix", but they do not rule out the hypotheses in general. A larger budget or a different algorithm was not tried.
