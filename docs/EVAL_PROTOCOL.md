# Evaluation protocol (fixed before any test-map result was computed)

Written 2026-11-18 ~04:50 IST, while the main training runs were still running and before any
evaluation on test maps. Changing it later requires a note in docs/ASSUMPTIONS.md.

## Map splits (map seed -> field + start + goal, see `fields.make_task`)
- train: seeds 0-9999 (sampled uniformly at every reset during training)
- validation: seeds 10000-10099 (used for all design decisions: observation design, PPO sanity checks, planner look-ahead)
- test: seeds 100000-100199 (200 maps; used only for the final numbers below; never for training, tuning or model selection)
- held-out field: test seeds 100000-100199 with the field forced to the time-varying double gyre (never seen in training)

## Methods
- `straight`: nose at the goal every step (naive).
- `planner_time`: Dijkstra time-optimal plan + path follower.
- `planner_energy`: Dijkstra with the same time+energy weights as the RL reward + path follower.
- `rl`: PPO, deterministic actions (mean of the Gaussian policy), FINAL model after the full training budget (no checkpoint selection).
- `random` (sanity only).
All methods run in the same environment (same dynamics, turn limit, energy model, start heading). Episode seed = map seed.

## Training seeds
5 independent PPO training seeds (0-4) for the main configuration; 3 seeds (0-2) for each Pareto weight and ablation (compute budget).

## Metrics (per episode)
success (goal within 1 km before 400 steps and without leaving the domain), arrival time [h], energy [kJ], path length [km], energy ratio vs straight-line (same map).

## Aggregation (`evaluate.summarize`)
- success rate: per training seed over the 200 maps -> mean +/- std over training seeds; 95% CI = percentile bootstrap (2000 resamples) over maps of the seed-averaged per-map success.
- time / energy / path: only on maps where EVERY method in the comparison (every RL seed included) succeeds (strict pairing, identical maps); mean +/- std over training seeds; bootstrap CI over maps. The random policy (sanity check) is excluded from this pairing; amended 05:15 IST after the first summary showed that including it leaves only 4 common maps (no other number changed).
- energy ratio vs straight-line: per (seed, map) where both that method and straight-line succeed; mean +/- std over seeds; bootstrap CI over maps.
- Baselines are deterministic, so their seed std is 0.
- Raw per-episode rows: results/eval/*.csv. Summaries are generated from these files by `run_all.py`.

## Experiments
- 5a Pareto: w_energy/w_time in {0, 0.25, 1, 4, 16} (w_time + w_energy = 2) x 3 seeds; planner_energy evaluated with the same weights.
- 5b Ablations (3 seeds): no current observation; no energy term (w_energy = 0); trained on one fixed map (train seed 0) and tested on the test maps.
- 5c Robustness: main models evaluated with Gaussian current-observation noise std 0.05, 0.1, 0.2, 0.3 m/s (no retraining); all methods on the held-out double gyre.

## Extra experiment (added 2026-11-18 05:42 IST, before it was run)
- `long`: main configuration trained for 6M steps (3x budget), 5 seeds, evaluated on the same test maps with the same summary. Question: is RL limited by the training budget? The headline RL result stays the pre-registered 2M-step one whatever this shows. Run only if compute time remains after stages 5a-5c.

## Extra experiment 2 (added 2026-11-18 07:22 IST, before it was run)
- `stable`: main configuration + linear learning-rate decay to 0 + target_kl = 0.02, 2M steps, 5 seeds. Chosen ONLY from the training diagnostics of the `long` runs (policy-std collapse, rising clip fraction and KL); no validation or test result of this variant was seen before fixing it. Evaluated once on the same test maps; reported alongside, the headline RL result stays the pre-registered `main` one.

## Confirmatory split (added 2026-11-18 07:58 IST, before any evaluation on it)
- `confirm`: map seeds 200000-200199 (200 maps, same eddy/jet mixture), never used before. Evaluated exactly once with: straight, planner_time, planner_energy, `main` (5 seeds) and `stable` (5 seeds), same summary recipe. Purpose: an unbiased check of the `stable` variant, which was designed after the test results were known. Whatever the outcome, it is reported.

## Energy-model redesign: buoyancy-pump energy model study (pre-registered 2026-11-28 ~21:45 UTC, before any evaluation on its test split)
Config: `configs/buoyancy.yaml` (energy_model buoyancy; model and parameter sources in docs/ASSUMPTIONS.md "energy-model redesign"). Nothing below has been evaluated on seeds 400000-400199 when this was written. Development so far used only validation maps (results/eval/b_dev_val_baselines.csv: baselines on 10000-10099; a 400k-step PPO pilot `diag_b_pilot` on validation).

**Splits.** train 0-9999 (uniform per reset); validation 10000-10099 (design decisions and checkpoint selection only); TEST = `fresh` 400000-400199 (200 maps, same eddy/jet mixture), evaluated ONCE per final model. Seeds 100000-100199 and 200000-200199 (already used by Stage 1 build) are not used for anything in energy-model redesign. Held-out field: seeds 400000-400199 with the field forced to the double gyre (never in training).

**Information (fairness).** Main comparison: RL and planners get the same information: an 11 x 11 coarse current map of the whole domain (5 km spacing) plus the local current at the glider (RL additionally sees its 5 x 5 local patch; the planner's follower reads the local current). Planners plan on the coarse map (`planner.field_info: coarse`). A separate, labelled experiment `privileged` adds the planners planning on the true 1 km field (`planner_time_full`, `planner_energy_full`). No forecast or look-ahead experiment is run.

**Methods.** `straight` (nominal glide 20.7 deg); `compensated` (local-current crab heading + local glide choice, same weights) and `compensated_nom` (nominal glide); `planner_time` (w_energy = 0) and `planner_energy` (same weights as RL), both choosing the glide per edge from 5 levels with the same energy model; `random` (sanity, unpaired); `rl` = PPO, deterministic actions, checkpoint selected by mean validation return on maps 10000-10099 (checked every 200k steps and at the end; the final model is a candidate too).

**Training.** PPO 2M steps, "stable" settings (linear LR decay + target_kl 0.02) + observation normalisation (VecNormalize, obs only) + validation checkpoint selection; all other PPO settings as Stage 1 build. Main weight (w_time = w_energy = 1): 5 seeds (0-4). Pareto weights w_energy/w_time in {0, 0.25, 4, 16} (w_time + w_energy = 2): 3 seeds (0-2); ratio 1 reuses main seeds 0-2.

**Metrics and aggregation.** As in the Stage 1 build protocol (success; time / energy / path on maps every compared method solves, strict pairing; energy ratio vs straight; mean +/- std over seeds; 95% percentile bootstrap over maps, 2000 resamples). Added: the weighted objective J = w_time T/T_scale + w_energy E/E_scale per episode (= -(R_time + R_energy)), and paired per-map ratios RL / planner_energy (time, energy, J) on maps both solve.

**Pre-registered questions and decision rules.**
1. *Does RL beat the planner (main weight, same information)?* "RL beats planner_energy" is claimed only if (a) RL success is not lower (bootstrap CI of the per-map success difference RL - planner includes or exceeds 0) AND (b) the paired objective ratio J_RL / J_planner on maps both solve has a 95% CI entirely below 1. "Planner beats RL" if the success-difference CI is entirely below 0 or the J-ratio CI is entirely above 1. Otherwise "no significant difference". Same rule for RL vs straight and vs compensated.
2. *Is there a genuine time-energy trade-off?* Yes if, among the Pareto points of the same method family (planner_energy at the 5 weights; RL at the 5 weights), there are two points A, B such that on maps both solve A's time ratio A/B has a CI below 1 and its energy ratio A/B has a CI above 1. Reported separately for planner and RL.
3. *Pareto comparison.* Time-vs-energy figure (mean over common maps) for RL, planner_energy, compensated (each at the 5 weights) and straight; planner_energy_full shown as a labelled privileged reference.
4. *Held-out double gyre:* all baselines and the 5 main RL seeds, same summary; no decision rule (descriptive).
Whatever the outcome, it is reported. Any deviation from this entry will be dated in docs/ASSUMPTIONS.md.

## Observation study: observation study (Gunnarson 2021) and glide-focused PPO tuning (Mecanna 2025) (pre-registered 2026-11-28 23:10 UTC, before any observation study run was trained or evaluated)
Config: `configs/buoyancy.yaml` (energy_model buoyancy), main weight w_time = w_energy = 1, PPO "stable" + VecNormalize + validation checkpoint selection, 2M steps per run (same budget as energy-model redesign). Nothing below has been trained yet; seeds 500000-500199 have never been used.

**Splits.** train 0-9999; validation 10000-10099 (checkpoint selection AND configuration selection; nothing else); TEST = `fresh2` 500000-500199 (200 maps, same eddy/jet mixture), evaluated ONCE per final model. Seeds 100000-100199, 200000-200199 and 400000-400199 are not used for anything in observation study.

**1. Observation study (Gunnarson's central experiment), `env.obs_variant`, 3 training seeds (0-2) each.**
- (a) `goal` = flow-blind: distance and heading relative to the goal, goal bearing, elapsed time, energy used, last glide setting (9 entries). No current, no patch, no absolute position, no global map.
- (b) `goal_current` = (a) + local current at the glider (11 entries).
- (c) `full` = energy-model redesign main observation: (b) + 5x5 current patch + absolute position + 11x11 coarse global current map (305 entries).
Note: (c) adds three things to (b), not one; the study measures "flow-blind vs local current vs everything we have", as in Gunnarson (relative position / + local velocity), not a one-factor ablation of the patch.

**2. Tuning for the glide problem (Mecanna-style), selected on validation ONLY.** Six configurations, fixed now, each 3 seeds (0-2), all with the `full` observation; reference = (c):
`clip01` clip_range 0.1; `ent` ent_coef 0.005; `std` log_std_init -1 (initial std 0.37); `mecanna` clip 0.1 + separate actor 2x40 / critic 2x100; `shape10` time, energy and progress reward terms x10 (Gunnarson's shaping scale; the objective's time/energy ratio is unchanged); `gain3` glide action re-scaled: glide = linear map of clip(3a). Every configuration is logged and reported, including those that do nothing.
- Selection metric (fixed now): mean over the 3 seeds of the validation return of each run's selected checkpoint (the same quantity the checkpoint selector maximises, from `val_log.csv`). Reported alongside (not used for selection): validation success, and from a full validation evaluation of each selected checkpoint the mean glide angle, its spread across maps and within episodes, time, energy and J.
- The highest-scoring configuration among the 6 and the reference is the "best configuration". It gets seeds 3 and 4 (5 in total). If the reference wins, "best" = reference and that is reported as "no tuning change helped".

**3. Final evaluation on `fresh2` (once).** Baselines straight, compensated, compensated_nom, planner_time, planner_energy (coarse map, same information as RL), random (sanity); RL: obs variants (a), (b), (c) with 3 seeds each and the best configuration with 5 seeds. Deterministic actions, `val_model.zip`.
- Metrics and aggregation as in the energy-model redesign entry (success; time/energy on strictly paired maps; J = weighted time + energy; mean +/- std over seeds; 2000-resample map bootstrap). Added: mean glide angle per method, its std across maps and the mean within-episode std.
- Decision rules as in energy-model redesign, question 1, for best-RL vs planner_energy, straight and compensated.
- Observation study comparisons (b vs a, c vs b, c vs a): paired per-map success difference CI and paired J ratio CI on maps both solve; "X better than Y" only if the success CI is entirely above 0, or the J-ratio CI entirely below 1 with success CI not entirely below 0.
- Hypotheses from energy-model redesign tested here: H1 weak glide signal (tested by `shape10`), H2 action scaling (`gain3`, `std`), H3 untuned PPO (`clip01`, `ent`, `mecanna`). A hypothesis is "supported" only if its configuration moves the validation glide away from the 23 deg midpoint (mean glide outside 22.0-24.0 deg) AND improves the validation selection metric over the reference by more than the reference's seed std; otherwise "not supported by this test".
Whatever the outcome, it is reported. Deviations will be dated in docs/ASSUMPTIONS.md.

### Observation study addendum: glide-control diagnostics and the Hayes condition (pre-registered 2026-11-28 23:35 UTC, before these runs were trained; at this time no observation study run had finished and nothing had been evaluated on 500000-500199)
Requested by the student through a chat request (scope extension, priority below the observation study and the tuning set).
- **(a) `split`**: heading from the compensated rule (Zermelo crab heading from the local current at the speed of the chosen glide); RL outputs ONLY the glide (Box(1)). **(b) `discrete`**: MultiDiscrete([13, 5]) = heading change in 13 levels (-30..30 deg) and the glide as one of the planner's 5 levels. Both: `full` observation, energy-model redesign PPO settings, 2M steps, 3 seeds (0-2) at the main weight; plus seed 0 at w_energy/w_time = 0 and = 4 (needed for the criterion below). Validation maps only for selection.
- **"Glide learned" criterion** (for each diagnostic, and for the continuous energy-model redesign policy using its existing energy-model redesign validation logs is NOT possible because models are missing, so only (a) and (b) are tested): on validation maps 10000-10099, (i) |mean glide(ratio 0) - mean glide(ratio 4)| >= 3 deg (seed 0 at each weight) AND (ii) at the main weight the seed-averaged paired J ratio vs `compensated` on maps both solve is <= 1 (point estimate; 3 seeds).
- **Hayes et al. 2022** (preference-conditioned multi-objective PPO): run ONLY if at least one diagnostic meets the criterion, and only if compute time remains; otherwise it is reported as "not applied, because glide control was not learned (or no time)".
- Diagnostics are evaluated on fresh2 500000-500199 once, alongside the others, as descriptive results (3 seeds, main weight); the same paired comparisons vs baselines are reported.

## Residual RL follow-up (first run): residual RL on the compensated rule (Johannink et al. 2019) + objective-consistency fix (pre-registered 2026-11-29 10:05 UTC (15:35 IST), before any residual RL follow-up (first run) run was trained or evaluated; seeds 700000-700199 have never been used by anyone)
Motivation: Glide diagnosis (`docs/GLIDE_IDEAS.md`, first written on a separate branch and later merged into main) found the glide gradient noise-dominated and the discount mismatched; its top recommendations #1 + #3 + #4 are tested here. **Residual RL is a HYBRID (hand-written rule + learned correction), not RL from scratch**, and is always labelled so.

**Variants** (config `configs/buoyancy.yaml` + overrides in `experiments.py`, groups `i_res`, `i_cons`):
- `i_res` (residual): `env.action_mode=residual`: the env computes the unchanged `compensated` rule (same weights as the reward) and adds the agent's residual: heading change + a[0] x 15 deg (then clipped to the 30 deg/step turn limit), glide + a[1] x 4 deg (clipped to the glide range 18.9-27.2 deg). Policy mean layer zero-initialised (`ppo.zero_init_action`), so the untrained policy IS the rule; initial std 0.37 (`log_std_init -1`, observation study's best `tune_std`). Plus the consistency fix: `ppo.gamma=0.999` and gamma-correct potential shaping `env.reward.potential_gamma=0.999` (progress term k (0.999 Phi(s') - Phi(s)), Phi = -d/d0). Weights w_energy/w_time in {0, 1 (main), 4} (w_time + w_energy = 2), seeds 0-2 each.
- `i_cons` (ablation, consistency fix only, no residual): continuous action (plain RL), gamma 0.999 + gamma-correct shaping, log_std_init -1; weights 0 and 4, seed 0.
- Everything else = Energy-model redesign and observation study: VecNormalize, LR linear decay + target_kl 0.02, validation checkpoint selection every 200k steps on maps 10000-10099 (val_model.zip). Budget: **1M steps per run** (cut from 2M, fixed now, because training had to finish by 11:00 UTC; 11 runs on 4 cores). Launch order seed-major; any run not finished by 11:00 UTC is evaluated from its last validation checkpoint or dropped, and that is stated.

**Selection:** validation only (checkpoint per run). No configuration selection: all variants are reported.

**Final evaluation: ONCE on `fresh3` = seeds 700000-700199** (200 maps, same eddy/jet mixture). At each weight: straight, compensated, planner_time, planner_energy (coarse map, same information), the residual RL follow-up (first run) runs at that weight, and at the main weight the observation study best plain RL (`results/models/e_best_tune_std_s0-4.zip`, plain PPO, continuous action). Deterministic actions. J = -(R_time + R_energy) per episode (weighted time + energy, comparable across reward variants because dense_scale = 1).

**Criteria (fixed now):**
- *Glide learned* (per family: `i_res`, `i_cons`): mean glide angle (total glide actually flown, rule + residual) on fresh3 at weight 0 minus at weight 4 >= 3 deg (seed-averaged; `i_cons` seed 0) AND at the main weight (i_res only; for i_cons this part is not evaluable, reported as such) the paired J ratio vs `compensated` (maps both solve, seed-averaged per map) <= 0.98 with bootstrap 95% CI upper bound < 1 AND success not lower than compensated (paired per-map success difference CI upper bound >= 0, i.e. not entirely below 0). Because the rule's own glide also moves with the weight, the residual's own contribution (glide(i_res) - glide(compensated) at each weight) is reported too.
- *Beats planner* (i_res at each weight): paired J ratio CI vs planner_energy entirely below 1 AND success not lower (success-difference CI not entirely below 0).
- Reported descriptively: the same comparisons at weights 0 and 4, vs observation study best plain RL at weight 1, and i_cons vs plain.
Whatever the outcome (including failures), it is reported with numbers from `results/i_*.csv`. Deviations are dated in docs/ASSUMPTIONS.md.

## Residual RL follow-up (rerun): residual RL (hybrid), 3 seeds, longer training (pre-registered 2026-11-29 12:20 UTC (17:50 IST), before any residual RL follow-up (rerun) run was trained or evaluated; seeds 800000-800199 have never been used by anyone)
Requested by the student through a chat request after residual RL follow-up (first run) (1 seed, 1M steps; that result stays in the tables labelled "preliminary (1 seed, 1M steps)").
**Labels used everywhere:** *Plain RL* = PPO outputs heading change and glide itself (Energy-model redesign and observation study; it has a glide action, is trained on it, and ignores it, staying near 23 deg; not retrained here). *Residual RL (hybrid)* = the compensated rule + a learned bounded correction.
- **Runs** (`experiments.py` group `i2_res`, `scripts/i2_train.py`): exactly the residual RL follow-up (first run) residual setup (residual +/-15 deg heading change, +/-4 deg glide, zero-initialised mean, initial std 0.37, gamma 0.999, gamma-correct potential shaping, VecNormalize, LR decay + target_kl 0.02), weights w_energy/w_time in {0, 1, 4}, seeds 0, 1, 2 = 9 runs. **Budget 1.5M steps** (not 2M), fixed now: at ~16 min per 1M steps with 4 in parallel, 2M would take ~32 min per run and 9 runs would end after the 13:15 UTC cutoff. Seed-major order; any run unfinished at 13:15 UTC is evaluated from its last validation checkpoint (if it has one) or dropped, and that is stated.
- **Selection:** checkpoint per run on validation maps 10000-10099 only (every 200k steps and the final model). No configuration selection.
- **Final evaluation ONCE on `fresh4` = 800000-800199**: the 9 runs; baselines straight, compensated, planner_time, planner_energy (coarse map) at each weight; at the main weight the 5-seed observation study plain RL (`results/models/e_best_tune_std_s0-4.zip`). Nothing else is evaluated on fresh4.
- **Criteria** (seed-averaged; same as residual RL follow-up (first run)): *glide learned* = glide(weight 0) - glide(weight 4) >= 3 deg AND main-weight paired J ratio vs compensated <= 0.98 with bootstrap CI upper bound < 1 AND success not lower than compensated (success-difference CI upper bound >= 0). Reported next to it, so rule-driven gaps are not mistaken for learning: the compensated rule's own glide gap, and the residual's own shift glide(hybrid) - glide(compensated) at each weight; the gap is called "learned" only if additionally the residual's own contribution to the gap, gap(hybrid) - gap(compensated), is >= +1 deg (fixed now). *Beats planner* (each weight) = paired J ratio CI vs planner_energy entirely below 1 AND success not lower. Also reported: vs plain RL (main weight), per-run rows (`results/i2_per_run.csv`).
Whatever the outcome, it is reported. Deviations dated in docs/ASSUMPTIONS.md.

### Residual RL follow-up (rerun) amendment (2026-11-29 12:38 UTC (18:08 IST), before any residual RL follow-up (rerun) evaluation on any split other than the per-run validation checkpoints)
The deadline was extended (final push by 16:00 UTC) and asked for the full budget. Changes, fixed now:
- **Budget 2M steps** (the 1.5M cut is withdrawn). The 1.5M-step launch of 12:20 UTC was stopped at ~1.2M steps (4 runs) and discarded; those runs were never evaluated (only their in-training validation checks on 10000-10099 ran) and are not used.
- **Seeds 3 and 4 at the main weight** (w_energy/w_time = 1) are added, same setup, launched after the 9 runs, so the main weight has 5 seeds (weights 0 and 4 keep 3). Criteria are unchanged: the main-weight parts (J and success vs compensated, vs plain RL) use all 5 seeds; the glide gap is weight 0 minus weight 4 (3 seeds each).
- Same rule for unfinished runs, with the cutoff moved to 15:00 UTC.
