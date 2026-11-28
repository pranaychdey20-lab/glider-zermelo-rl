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

## Track D: buoyancy-pump energy model study (pre-registered 2026-11-28 ~21:45 UTC, before any evaluation on its test split)
Config: `configs/buoyancy.yaml` (energy_model buoyancy; model and parameter sources in docs/ASSUMPTIONS.md "Track D"). Nothing below has been evaluated on seeds 400000-400199 when this was written. Development so far used only validation maps (results/eval/b_dev_val_baselines.csv: baselines on 10000-10099; a 400k-step PPO pilot `diag_b_pilot` on validation).

**Splits.** train 0-9999 (uniform per reset); validation 10000-10099 (design decisions and checkpoint selection only); TEST = `fresh` 400000-400199 (200 maps, same eddy/jet mixture), evaluated ONCE per final model. Seeds 100000-100199 and 200000-200199 (already used by Track A) are not used for anything in Track D. Held-out field: seeds 400000-400199 with the field forced to the double gyre (never in training).

**Information (fairness).** Main comparison: RL and planners get the same information: an 11 x 11 coarse current map of the whole domain (5 km spacing) plus the local current at the glider (RL additionally sees its 5 x 5 local patch; the planner's follower reads the local current). Planners plan on the coarse map (`planner.field_info: coarse`). A separate, labelled experiment `privileged` adds the planners planning on the true 1 km field (`planner_time_full`, `planner_energy_full`). No forecast or look-ahead experiment is run.

**Methods.** `straight` (nominal glide 20.7 deg); `compensated` (local-current crab heading + local glide choice, same weights) and `compensated_nom` (nominal glide); `planner_time` (w_energy = 0) and `planner_energy` (same weights as RL), both choosing the glide per edge from 5 levels with the same energy model; `random` (sanity, unpaired); `rl` = PPO, deterministic actions, checkpoint selected by mean validation return on maps 10000-10099 (checked every 200k steps and at the end; the final model is a candidate too).

**Training.** PPO 2M steps, "stable" settings (linear LR decay + target_kl 0.02) + observation normalisation (VecNormalize, obs only) + validation checkpoint selection; all other PPO settings as Track A. Main weight (w_time = w_energy = 1): 5 seeds (0-4). Pareto weights w_energy/w_time in {0, 0.25, 4, 16} (w_time + w_energy = 2): 3 seeds (0-2); ratio 1 reuses main seeds 0-2.

**Metrics and aggregation.** As in the Track A protocol (success; time / energy / path on maps every compared method solves, strict pairing; energy ratio vs straight; mean +/- std over seeds; 95% percentile bootstrap over maps, 2000 resamples). Added: the weighted objective J = w_time T/T_scale + w_energy E/E_scale per episode (= -(R_time + R_energy)), and paired per-map ratios RL / planner_energy (time, energy, J) on maps both solve.

**Pre-registered questions and decision rules.**
1. *Does RL beat the planner (main weight, same information)?* "RL beats planner_energy" is claimed only if (a) RL success is not lower (bootstrap CI of the per-map success difference RL - planner includes or exceeds 0) AND (b) the paired objective ratio J_RL / J_planner on maps both solve has a 95% CI entirely below 1. "Planner beats RL" if the success-difference CI is entirely below 0 or the J-ratio CI is entirely above 1. Otherwise "no significant difference". Same rule for RL vs straight and vs compensated.
2. *Is there a genuine time-energy trade-off?* Yes if, among the Pareto points of the same method family (planner_energy at the 5 weights; RL at the 5 weights), there are two points A, B such that on maps both solve A's time ratio A/B has a CI below 1 and its energy ratio A/B has a CI above 1. Reported separately for planner and RL.
3. *Pareto comparison.* Time-vs-energy figure (mean over common maps) for RL, planner_energy, compensated (each at the 5 weights) and straight; planner_energy_full shown as a labelled privileged reference.
4. *Held-out double gyre:* all baselines and the 5 main RL seeds, same summary; no decision rule (descriptive).
Whatever the outcome, it is reported. Any deviation from this entry will be dated in docs/ASSUMPTIONS.md.

## Track E: observation study (Gunnarson 2021) and glide-focused PPO tuning (Mecanna 2025) (pre-registered 2026-11-28 23:10 UTC, before any Track E run was trained or evaluated)
Config: `configs/buoyancy.yaml` (energy_model buoyancy), main weight w_time = w_energy = 1, PPO "stable" + VecNormalize + validation checkpoint selection, 2M steps per run (same budget as Track D). Nothing below has been trained yet; seeds 500000-500199 have never been used.

**Splits.** train 0-9999; validation 10000-10099 (checkpoint selection AND configuration selection; nothing else); TEST = `fresh2` 500000-500199 (200 maps, same eddy/jet mixture), evaluated ONCE per final model. Seeds 100000-100199, 200000-200199 and 400000-400199 are not used for anything in Track E.

**1. Observation study (Gunnarson's central experiment), `env.obs_variant`, 3 training seeds (0-2) each.**
- (a) `goal` = flow-blind: distance and heading relative to the goal, goal bearing, elapsed time, energy used, last glide setting (9 entries). No current, no patch, no absolute position, no global map.
- (b) `goal_current` = (a) + local current at the glider (11 entries).
- (c) `full` = Track D main observation: (b) + 5x5 current patch + absolute position + 11x11 coarse global current map (305 entries).
Note: (c) adds three things to (b), not one; the study measures "flow-blind vs local current vs everything we have", as in Gunnarson (relative position / + local velocity), not a one-factor ablation of the patch.

**2. Tuning for the glide problem (Mecanna-style), selected on validation ONLY.** Six configurations, fixed now, each 3 seeds (0-2), all with the `full` observation; reference = (c):
`clip01` clip_range 0.1; `ent` ent_coef 0.005; `std` log_std_init -1 (initial std 0.37); `mecanna` clip 0.1 + separate actor 2x40 / critic 2x100; `shape10` time, energy and progress reward terms x10 (Gunnarson's shaping scale; the objective's time/energy ratio is unchanged); `gain3` glide action re-scaled: glide = linear map of clip(3a). Every configuration is logged and reported, including those that do nothing.
- Selection metric (fixed now): mean over the 3 seeds of the validation return of each run's selected checkpoint (the same quantity the checkpoint selector maximises, from `val_log.csv`). Reported alongside (not used for selection): validation success, and from a full validation evaluation of each selected checkpoint the mean glide angle, its spread across maps and within episodes, time, energy and J.
- The highest-scoring configuration among the 6 and the reference is the "best configuration". It gets seeds 3 and 4 (5 in total). If the reference wins, "best" = reference and that is reported as "no tuning change helped".

**3. Final evaluation on `fresh2` (once).** Baselines straight, compensated, compensated_nom, planner_time, planner_energy (coarse map, same information as RL), random (sanity); RL: obs variants (a), (b), (c) with 3 seeds each and the best configuration with 5 seeds. Deterministic actions, `val_model.zip`.
- Metrics and aggregation as in the Track D entry (success; time/energy on strictly paired maps; J = weighted time + energy; mean +/- std over seeds; 2000-resample map bootstrap). Added: mean glide angle per method, its std across maps and the mean within-episode std.
- Decision rules as in Track D, question 1, for best-RL vs planner_energy, straight and compensated.
- Observation study comparisons (b vs a, c vs b, c vs a): paired per-map success difference CI and paired J ratio CI on maps both solve; "X better than Y" only if the success CI is entirely above 0, or the J-ratio CI entirely below 1 with success CI not entirely below 0.
- Hypotheses from Track D tested here: H1 weak glide signal (tested by `shape10`), H2 action scaling (`gain3`, `std`), H3 untuned PPO (`clip01`, `ent`, `mecanna`). A hypothesis is "supported" only if its configuration moves the validation glide away from the 23 deg midpoint (mean glide outside 22.0-24.0 deg) AND improves the validation selection metric over the reference by more than the reference's seed std; otherwise "not supported by this test".
Whatever the outcome, it is reported. Deviations will be dated in docs/ASSUMPTIONS.md.

### Track E addendum: glide-control diagnostics and the Hayes condition (pre-registered 2026-11-28 23:35 UTC, before these runs were trained; at this time no Track E run had finished and nothing had been evaluated on 500000-500199)
Requested by the student through the orchestrating session (scope extension, priority below the observation study and the tuning set).
- **(a) `split`**: heading from the compensated rule (Zermelo crab heading from the local current at the speed of the chosen glide); RL outputs ONLY the glide (Box(1)). **(b) `discrete`**: MultiDiscrete([13, 5]) = heading change in 13 levels (-30..30 deg) and the glide as one of the planner's 5 levels. Both: `full` observation, Track D PPO settings, 2M steps, 3 seeds (0-2) at the main weight; plus seed 0 at w_energy/w_time = 0 and = 4 (needed for the criterion below). Validation maps only for selection.
- **"Glide learned" criterion** (for each diagnostic, and for the continuous Track D policy using its existing Track D validation logs is NOT possible because models are missing, so only (a) and (b) are tested): on validation maps 10000-10099, (i) |mean glide(ratio 0) - mean glide(ratio 4)| >= 3 deg (seed 0 at each weight) AND (ii) at the main weight the seed-averaged paired J ratio vs `compensated` on maps both solve is <= 1 (point estimate; 3 seeds).
- **Hayes et al. 2022** (preference-conditioned multi-objective PPO): run ONLY if at least one diagnostic meets the criterion, and only if compute time remains; otherwise it is reported as "not applied, because glide control was not learned (or no time)".
- Diagnostics are evaluated on fresh2 500000-500199 once, alongside the others, as descriptive results (3 seeds, main weight); the same paired comparisons vs baselines are reported.

## Track G: look-ahead observation trial (Zhang et al. 2025 "LASS" idea; branch `zhang-lass` only) (pre-registered 2026-11-28 23:50 UTC, before any Track G run was evaluated; training started 23:37 UTC, nothing evaluated on any split yet; seeds 600000-600199 never used by anyone)
Temporary, removable trial. Source of the idea: README and source files (env_obs_strategy.py, my_environment.py, field_predict_double_gyre.py) of github.com/piao233/FieldNav-LASS (no licence file -> no code copied; re-implemented in `src/glider_rl/lookahead.py`). The paper itself (Ocean Engineering 327:120937) was NOT read.
Config: `configs/buoyancy.yaml` (Track D main: buoyancy energy model, w_time = w_energy = 1, coarse 11 x 11 map in the observation, PPO "stable" + VecNormalize + validation checkpoint selection, 2M steps).

**Variants (3 training seeds each, 0-2; runs `g_<variant>_s<seed>`).**
- `base`: Track D main observation (305 entries), retrained on this branch because Track D's model files are not available, so that the comparison is paired (same seeds, same code).
- `true`: base + 96 look-ahead entries from rollouts on the TRUE field, including its future time evolution (8 goal-frame headings x horizons 3 h and 9 h x 6 numbers). **PRIVILEGED**: neither the coarse-map planner nor base RL has this information; any gain of `true` over the planner is NOT a same-information comparison.
- `pred`: base + the same 96 entries from rollouts on a PREDICTED field = the coarse map at the current time (frozen = persistence in time) + the residual of the latest local current reading (measured - coarse) decaying as exp(-r / 5 km). Uses only information already in the base observation, so `pred` vs planner_energy IS a same-information comparison.
- All look-ahead settings are fixed now (configs/default.yaml `env.lookahead`); no tuning of them.

**Selection.** Checkpoint selection on validation maps 10000-10099 only (mean validation return, as Track D). No variant selection: all three variants are reported.

**Final evaluation, ONCE, on FRESH split `fresh3` = seeds 600000-600199** (200 maps, eddy/jet mixture): `straight`, `compensated`, `compensated_nom`, `planner_time`, `planner_energy` (coarse map, same weights), `random` (sanity), and the labelled privileged reference `planner_energy_full`; RL: 3 seeds x 3 variants, deterministic, `val_model.zip`. Metrics and aggregation as Track D (success, J = weighted time + energy, paired per-map comparisons, 2000-resample map bootstrap; `run_all.b_paired`).

**Criteria (fixed now).**
- *"Great improvement"* of variant X over `base`: (i) seed-averaged success of X minus base >= +10 percentage points AND the 95% paired map-bootstrap CI of the per-map success difference lies entirely above 0; AND (ii) J not worse: the 95% CI of the paired J ratio X / base (maps both solve) is not entirely above 1. (Interpretation of "J not worse than base": not significantly worse.)
- *"Beats planner"*: the 95% CI of the paired J ratio X / planner_energy lies entirely below 1 AND success is not lower (CI of the per-map success difference X - planner_energy is not entirely below 0) - the Track D rule.
- Both are evaluated for `true` (labelled privileged) and `pred`. Base vs planner_energy is reported with the Track D rule as a check against Track D's result.
- Descriptive extra (no decision rule): mean glide angle per variant.
Hard stop 2026-11-29 05:30 UTC: if training is not finished by 04:45 UTC, the seeds that are finished are evaluated and the cut is stated. Whatever the outcome, it is reported; if the criterion is not met it is said plainly.
