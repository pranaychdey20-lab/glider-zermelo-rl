# HANDOFF

**Papers behind the build.** Four papers are implemented: Leonard & Graver 2001 (glide physics), Gunnarson et al. 2021 (observation study, comparison with a global planner), Mecanna et al. 2025 (fair local baseline, PPO recipe) and Johannink et al. 2019 (residual RL). Yang 2022 and Rudnick & Cole 2011 only supply parameters and calibration numbers. Hayes 2022, Zhang 2025, Braghin 2026 and the rest of `literature/` are read or related only. Details: `docs/WHAT_EACH_PAPER_DID.md`.

Residual RL follow-up (rerun) (residual RL hybrid, final, 2026-11-29) and residual RL follow-up (first run) (its 1-seed preliminary) are the newest work and come first; observation study, energy-model redesign and the Stage 1 build handoff follow unchanged below it.

## Residual RL follow-up (rerun): Residual RL (hybrid), 3-5 seeds, 2M steps (2026-11-29, last updated 14:15 UTC) - FINAL residual result
**Labels.** *Plain RL* = PPO outputs heading and glide itself (has a glide action, trained on it, ignores it). *Residual RL (hybrid)* = compensated rule + learned bounded correction (Johannink 2019), not RL from scratch. Simulation only.
- Pre-registered (EVAL_PROTOCOL.md residual RL follow-up (rerun), 12:20 UTC + amendment 12:38 UTC) before training; evaluated ONCE on fresh maps 800000-800199. All 11 runs finished (2M steps; weights 0 / 1 / 4 with seeds 0-2 / 0-4 / 0-2).
- Per-run plain-language notes: **docs/RESIDUAL_RUNS.md** (start here). Tables: `results/i2_per_run.csv`, `i2_summary.csv` (also holds the residual RL follow-up (first run) preliminary rows), `i2_criteria.csv`; figure `results/figures/i2_per_seed.png`; demo `results/figures/i2_demo_val10006.gif`; models `results/models/i2_res_r{0,1,4}_s0.zip`.
- **Result:** the hybrid is a small, consistent improvement on the rule (J 0.981 / 0.987 / 0.993; success +2-3 points), far below the planner (success -32 to -36 points; J 1.14-1.23) and 14 points below Plain RL on success at the main weight. "Glide learned": NO; "beats planner": NO.
- Run: `python scripts/i2_train.py` (~85 min on 4 cores), `python scripts/i2_analyze.py base && python scripts/i2_analyze.py rl && python scripts/i2_analyze.py report && python scripts/i2_runs_doc.py`.
- NOT done: residual on the planner (the gap is route choice), per-step glide reward, Plain RL retrained with the consistency fix at 5 seeds.

## Residual RL follow-up (first run) (PRELIMINARY: 1 seed, 1M steps): residual RL on the compensated rule (Johannink 2019) + objective-consistency fix (2026-11-29, last updated 11:10 UTC)
**Residual RL is a HYBRID (hand-written rule + learned correction), not RL from scratch.** Simulation only. Pre-registered in docs/EVAL_PROTOCOL.md (residual RL follow-up (first run) entry, 10:05 UTC) before training; evaluated ONCE on fresh maps 700000-700199 (`fresh3`). Motivation and diagnosis: docs/GLIDE_IDEAS.md (glide diagnosis).
- **Cut:** 1M steps per run (not 2M), and ONE training seed per cell (seed 0). The container restarted at ~10:20 UTC and killed seeds 1-2; `i_cons_r4_s0` is its 400k-step validation checkpoint (docs/ASSUMPTIONS.md, residual RL follow-up (first run)).
- Sources: `results/i_summary.csv`, `i_paired.csv`, `i_glide.csv`, `i_criteria.csv`; raw `results/eval/i_fresh3_*.csv`; figures `results/figures/i_glide_success.png`, `i_demo_val10006.gif/.mp4`. Models: `results/models/i_res_r{0,1,4}_s0.zip` (+ `_vecnorm.npz`, `_config.yaml`).

### How to run
```bash
python scripts/i_train.py                       # 11 runs (i_res weights 0/1/4 x 3 seeds, i_cons 0/4 seed 0), 1M steps, 4 parallel
python scripts/i_analyze.py base && python scripts/i_analyze.py rl && python scripts/i_analyze.py report
python -m glider_rl.animate --config results/models/i_res_r1_s0_config.yaml --map 10006 \
    --methods compensated planner_energy rl --rl-run results/models/i_res_r1_s0.zip --out results/figures/my_demo
```

### Results (fresh3, seed 0; [95% map-bootstrap CI])
| weight w_e/w_t | method | success | mean glide [deg] | J ratio vs compensated (maps both solve) | J ratio vs planner_energy |
|---|---|---|---|---|---|
| 0 | compensated | 57.0% | 27.2 | 1 | - |
| 0 | planner_energy | 90.0% | 27.1 | - | 1 |
| 0 | **residual hybrid** | 55.5% | 26.2 | 0.985 [0.970, 1.000] | 1.149 [1.107, 1.199] |
| 0 | plain RL + consistency fix | 66.0% | 23.0 | 1.075 [1.034, 1.117] | 1.230 [1.182, 1.287] |
| 1 | compensated | 57.0% | 24.0 | 1 | - |
| 1 | planner_energy | 88.5% | 21.0 | - | 1 |
| 1 | **residual hybrid** | 57.5% | 23.9 | **0.970 [0.949, 0.991]** | 1.184 [1.130, 1.245] |
| 1 | Observation study best plain RL (5 seeds, 2M) | 66.2% | 23.2 | 1.000 [0.962, 1.033] | 1.171 [1.168, 1.254] |
| 4 | compensated | 56.5% | 23.0 | 1 | - |
| 4 | planner_energy | 87.0% | 19.5 | - | 1 |
| 4 | **residual hybrid** | 57.0% | 22.9 | 0.999 [0.979, 1.017] | 1.235 [1.169, 1.306] |
| 4 | plain RL + consistency fix (400k ckpt) | 69.5% | 22.8 | 1.035 [0.979, 1.092] | 1.259 [1.191, 1.336] |

### Verdicts (pre-registered criteria, `results/i_criteria.csv`)
- **"Glide learned" (residual hybrid): met on the letter of the test**: glide(0) - glide(4) = 3.3 deg >= 3; J ratio vs compensated 0.970 <= 0.98 with CI upper 0.991 < 1; success +0.5 points (CI -2.5 to +3.5), not lower. **Caveat that matters:** the compensated rule alone moves its glide 4.2 deg between those weights; the learned residual shifted the glide by -1.0 deg (weight 0) and -0.0 deg (weight 4). The weight-dependence of the glide is the rule's, not learned. What the residual did learn is a small heading/glide correction worth 3% J at the main weight.
- **"Beats planner": no** at any weight (J ratio CIs 1.11-1.31, success -30 to -35 points).
- Hybrid vs observation study plain RL (main weight): success -8.7 points (CI -13.8 to -4.3); J 1.012 (CI 0.976-1.053), not significant.
- Ablation (consistency fix only, plain RL): glide moves 0.19 deg between weights 0 and 4: fails, as in glide diagnosis's PoC. Its success is higher than compensated (+9 / +13 points), its J is not better.
- Hayes 2022: still not applied (no LEARNED weight-dependent glide).

### What was NOT done
- Seeds 1-2 (lost to the restart), 2M steps, residual on the planner (route choice is where the gap is), per-step glide reward (#2 in GLIDE_IDEAS), validation-map evaluation of the residual RL follow-up (first run) runs beyond checkpoint selection.


## Observation study: did Gunnarson 2021 and Mecanna 2025 help? (2026-11-29, last updated 03:15 UTC)
Everything is on `energy_model: buoyancy` at the main weight (w_time = w_energy = 1), 2M PPO steps per run.
- Pre-registered in docs/EVAL_PROTOCOL.md (observation study entry 23:10 UTC; addendum 23:35 UTC) before any training.
- Configurations were selected ONLY on validation maps 10000-10099.
- Final models were evaluated ONCE on fresh maps 500000-500199.
- Sources: `results/e_summary.csv`, `e_paired.csv`, `e_glide.csv`, `e_val_configs.csv`, `e_glide_criterion.csv`; raw rows in `results/eval/e_*.csv`; figure `results/figures/e_fresh2.png`. One-page paper map: docs/WHAT_EACH_PAPER_DID.md.
- **Simulation only; no real-glider validation.** Reading = DRAFT.

### How to run
```bash
pip install -r requirements.txt && pip install -e . --no-deps      # torch: CPU wheel index works
python scripts/track_e_train.py                                       # 27 runs (obs study + tuning), 4 in parallel, ~2.5 h
python scripts/track_e_queue.py                                       # best-config seeds 3-4 + diagnostics
python scripts/track_e_analyze.py val 4 && python scripts/track_e_analyze.py tune && python scripts/track_e_analyze.py criterion
python scripts/track_e_analyze.py fresh 4 && python scripts/track_e_analyze.py report   # fresh2 (skips existing CSVs)
# live demo without retraining (best config, 1.4 MB model):
python -m glider_rl.animate --config results/models/e_best_tune_std_config.yaml --map 10006 \
    --methods straight planner_energy rl --rl-run results/models/e_best_tune_std_s0.zip --out results/figures/my_demo
```

### Test results (fresh maps 500000-500199; RL mean +/- std over seeds; [95% map-bootstrap CI])
| method | seeds | success | energy / straight (maps both solve) | mean glide [deg] |
|---|---|---|---|---|
| straight-line | - | 57.5% [50.5, 64.0] | 1.00 | 20.7 |
| compensated (local rule) | - | 54.5% [47.5, 61.5] | 1.08 | 24.1 |
| planner, energy-aware (same coarse map) | - | 87.5% [83.0, 92.0] | 0.91 | 21.1 |
| planner, time | - | 89.5% [85.0, 93.5] | 1.13 | 27.1 |
| RL (a) flow-blind | 3 | 56.3 +/- 2.8% [49.8, 62.7] | 1.07 | 21.5 (seed std 1.9) |
| RL (b) + local current | 3 | 60.8 +/- 4.6% [54.3, 67.0] | 1.19 | 24.5 (seed std 1.7) |
| RL (c) full (= energy-model redesign) | 3 | 64.8 +/- 2.3% [59.0, 70.3] | 1.10 | 23.0 (seed std 0.2) |
| RL best tuned (`tune_std`, c + initial std 0.37) | 5 | 67.5 +/- 2.9% [61.5, 73.0] | 1.10 | 23.3 (seed std 0.4) |
| diagnostic `split` (RL glide only, heading = compensated rule) | 3 | 50.0 +/- 0.0% [43.3, 56.8] | 1.14 | 23.1 (seed std 0.5) |
| diagnostic `discrete` (13 x 5 levels) | 3 | 65.5 +/- 2.6% [59.2, 71.5] | 1.10 | 23.0 (seed std 0.2) |

### Verdicts (pre-registered rules)
- **Best RL vs energy-aware planner: the planner is better.**
  - Success: -20.0 points (CI -26.4 to -13.7).
  - On the 147 maps both solve, the J ratio is 1.171 (CI 1.164-1.240). Time ratio 1.079, energy ratio 1.269.
- **Best RL vs straight-line and vs compensated: no significant difference on J.**
  - vs straight: J ratio 1.016 (CI 0.986-1.048).
  - vs compensated: J ratio 1.011 (CI 0.980-1.044).
  - RL succeeds more often (+10.0 and +13.0 points) and is faster (time ratio 0.934 vs straight). It spends more energy (ratio 1.097 vs straight).
- **Tuned vs untuned (c):** J ratio 0.967 (CI 0.952-0.986), "method better". Success +2.7 points (CI -0.3 to +5.7).
- **Observation study (Gunnarson):**
  - (b) vs (a): (b) is better on success (+4.5 points, CI 2.0-7.0) but worse on J (1.020, CI 1.004-1.035).
  - (c) vs (b): success +4.0 points (CI 0.5-7.8); J 0.991 (CI 0.967-1.010).
  - (c) vs (a): success +8.5 points (CI 5.5-11.8); J 1.000 (CI 0.982-1.018).
  - Same direction as Gunnarson (flow information helps reach the goal), but far weaker than their 39% -> 100%. Probable reasons (not tested): currents are stronger than the glider only in parts of our maps (so heading straight often works), our steps are 10 min long, and walls end episodes.

### The glide problem: what was tested and what the tests say
- **Six tuning configs** (validation, 3 seeds each; `results/e_val_configs.csv`):
  - Validation return: reference 2.886 +/- 0.255; std 3.063, shape10 2.927, clip01 2.773, mecanna 2.744, ent 2.716, gain3 2.591.
  - Mean glide 22.8-23.3 deg in every config (action midpoint 23.0; planner_energy 20.7 on validation).
  - The best config also has the smallest glide variation within an episode (0.6 deg vs 1.6 for the reference): it fixes the glide rather than using it.
- **Hypotheses from energy-model redesign, under the pre-registered test** (glide moves outside 22-24 deg AND return gain > reference seed std):
  - H1 weak glide signal (`shape10`): not supported.
  - H2 action scaling (`gain3`, `std`): not supported.
  - H3 untuned PPO (`clip01`, `ent`, `mecanna`): not supported.
  - These small fixes do not help. That does not rule out the hypotheses at larger scale (longer training, other algorithms).
- **Glide diagnostics** (addendum): `split` is worse than the compensated rule whose heading it uses: success -4.5 points (CI -7.0 to -2.5), J ratio 1.055 (CI 1.044-1.064). So PPO's glide choices are worse than the local rule's even when it has nothing else to learn. `discrete` is not significantly different from compensated on J (1.032, CI 0.998-1.067) and loses to the planner (success -22.0 points, J 1.183). Neither changes its glide with the energy weight (`results/e_glide_criterion.csv`).
- **Hayes et al. 2022: not applied.** The pre-registered "glide learned" criterion failed (`results/e_glide_criterion.csv`): the mean glide changed by only 0.24 deg (split) and 0.30 deg (discrete) between energy weights 0 and 4, against the 3 deg threshold.

### Not done
- Vorticity and short-history observations (R1, R10).
- Separate actor/critic learning rates (R6: 1e-4 / 1e-3; unconfirmed reading).
- More than 2M steps; a CNN for the coarse map; residual RL on the planner.
- Hayes (gated off).
- Diagnostics use 3 seeds at the main weight but only seed 0 at weights 0 and 4.

---

## Energy-model redesign: buoyancy-pump energy model (2026-11-28, last updated 23:10 UTC)
All numbers are from the FRESH test split (seeds 400000-400199, 200 maps), each final model evaluated once as pre-registered in docs/EVAL_PROTOCOL.md (energy-model redesign entry, written before any evaluation on these seeds). Sources: `results/b_summary.csv`, `results/b_paired.csv`, `results/b_tradeoff.csv`, `results/b_glide.csv`, raw per-episode rows in `results/eval/b_*.csv`. Regenerate tables and figures with `python run_all.py`; re-run the evaluation from models with `python run_all.py --evaluate-b` (needs `results/runs/b_*/val_model.zip`, git-ignored; it skips CSVs that already exist). Reading = DRAFT. **This is a simulation study. Nothing here is validated against a real glider.**

### What was built
- `energy_model: legacy | buoyancy` switch. Legacy is unchanged and still the default; a parity test pins the Stage 1 build numbers. 61 tests pass.
- Cycle-averaged buoyancy model (`src/glider_rl/energy.py`):
  - steady-glide polar from Leonard & Graver 2001;
  - cycle energy = hotel x time + fixed + pump (2 B d / eta), structured as in Yang 2022;
  - calibrated to Rudnick & Cole (from abstract) and Yang Fig. 10a.
- Action: heading change + glide angle in [18.9, 27.2] deg (pitch limits 6-20 deg). Over that range speed is 0.243-0.297 m/s and energy is 7.1-9.2 kJ/km.
- Sourced vs assumed parameters: docs/ASSUMPTIONS.md. Missing paper values: docs/NEEDS_FROM_USER.md.
- Sanity check (`results/buoyancy_sanity.csv`):
  - the independent Petrel-L cycle agrees within 4-9%;
  - energy per km is 10.7% below Yang Fig. 10a (not independent);
  - the trade-off holds for every assumption varied except a hotel load of 3.5 W (`results/buoyancy_sensitivity.csv`).
- Fairness: RL and planner see the same 11 x 11 coarse current map. The planner chooses the glide per edge from 5 levels with the same energy model. New local baseline `compensated` (crab heading from the local current plus glide choice). Planners on the true field (`*_full`) are a separate, labelled privileged experiment.
- PPO: "stable" (LR decay + target_kl 0.02), VecNormalize observations, checkpoint selected on validation maps 10000-10099. 2M steps per run. 5 seeds at the main weight; 3 seeds at each of 4 other energy weights; 17 runs in total.

### Headline (main weight w_time = w_energy = 1; 91 maps every method solves; RL mean +/- std over 5 seeds; [95% map-bootstrap CI])
| method | success | time [h] | energy [kJ] | energy / straight (maps both solve) |
|---|---|---|---|---|
| straight-line (nominal glide) | 63.0% [56.0, 70.0] | 25.3 | 176.9 | 1.00 |
| current-compensated (local) | 58.5% [52.0, 65.5] | 24.9 | 182.4 | 1.08 [1.03, 1.15] |
| planner, time (w_energy = 0) | 91.5% [87.5, 95.0] | 20.7 | 204.2 | 1.17 [1.15, 1.20] |
| planner, energy-aware (same weights, same coarse map) | 90.0% [85.5, 94.0] | 23.5 | 162.2 | 0.93 [0.91, 0.95] |
| RL (PPO) | 69.4 +/- 3.0% [63.4, 75.2] | 24.6 +/- 0.7 | 193.2 +/- 5.5 | 1.10 [1.08, 1.13] |
| random | 5.0% | - | - | - |
| [privileged] planner, energy, true field | 94.0% [90.5, 97.0] | 23.4 | 161.9 | 0.92 [0.90, 0.94] |

### Pre-registered verdicts (rule: success-difference CI and paired objective ratio J = weighted time + energy)
- **RL vs energy-aware planner (same information): the planner is better.**
  - Success is 20.6 points lower for RL (CI -27.1 to -14.3).
  - On the 151 maps both solve, RL needs more time (ratio 1.07, CI 1.07-1.18), more energy (1.24, CI 1.23-1.35) and has a higher objective (J ratio 1.15, CI 1.15-1.26).
  - The time-optimal planner also beats RL.
- **RL vs straight-line: straight-line is better on the pre-registered objective.** RL reaches the goal more often (+6.4 points, CI +3.2 to +9.8) and is 2.1% faster (CI 0.3-4.3%). It uses 10.3% more energy (CI 8.0-12.7%), so its J ratio is 1.04 (CI 1.02-1.06).
- **RL vs current-compensated: no significant difference on J.** RL has 10.9 points more success (CI 6.0-15.8) but a J ratio of 1.02 (CI 0.98-1.04).
- **Held-out double gyre** (descriptive):
  - success: straight 88.0%, compensated 87.0%, planner (energy) 98.0%, RL 91.9 +/- 0.7%;
  - the planner is again better than RL (J ratio 1.17, CI 1.15-1.22);
  - RL beats compensated (J ratio 0.94, CI 0.91-0.97);
  - RL vs straight shows no significant difference.

### Is there a genuine time-energy trade-off? Yes for the planner and the compensated heuristic; not for RL
- **Planner (energy-aware), across weights.** From w_energy/w_time = 0 to 4, it becomes 15.6% slower (paired time ratio 0.844, CI 0.839-0.849) and uses 31.5% less energy (ratio 1.315, CI 1.304-1.327). On the 82 common maps that is 21.0 h / 206.9 kJ vs 25.3 h / 157.8 kJ. It does this by flying a shallower glide: mean 27.0 deg at ratio 0, 20.8 deg at ratio 1, 19.4 deg at ratio 4. Ratios 4 and 16 are the same point.
- **RL.** No pair of RL weights meets the pre-registered trade-off test. RL points sit at 23.8-24.9 h and 194-203 kJ with no monotone ordering. All of them are dominated by the planner: slower than planner ratio 1 and more energy than planner ratio 0.25.
- Figure: `results/figures/b_pareto.png`.

### Why RL loses (diagnosis from saved logs; causes NOT tested by a new experiment, scope was frozen)
1. **RL did not learn to use the glide setting.** Its mean glide is 22.5-23.8 deg for every seed at every weight (`results/b_glide.csv`). That is the midpoint of the action range (23.0 deg), where an untrained Gaussian policy starts. The planner moves its glide by 8 deg with the weight. So RL pays for a steeper-than-nominal glide in energy without getting the planner's speed. This alone explains most of the +24% energy against the planner and the missing trade-off.
2. **Learning stalled early.**
   - Validation success plateaued at 0.62-0.71 from the first check (200k steps).
   - 9 of 17 selected checkpoints are from 200k or 400k steps.
   - Training success rose only from 0.64 to 0.68 over 2M steps (`results/runs/b_*/val_log.csv`, `episodes.csv`).
   - approx_kl sat at 0.013-0.022 while target_kl was 0.02, so updates were often cut short.
3. **Information is not the bottleneck.** With the same coarse map the planner reaches 90%; with the true field, 94%. RL with that map reaches 69%, only about 11 points above the local heuristic.
4. **Likely causes (untested).**
   - The glide's effect on one 10-minute step's reward is small next to the progress shaping.
   - The KL limit and LR decay keep updates small.
   - A plain MLP has to read 242 coarse-map entries.
   - Compared with Stage 1 build (legacy model: 80-85% success), the larger observation and the 2-D action made learning harder.

### Not done
- No experiment to test the diagnosis: no reward rescaling for the glide, no larger target_kl, no CNN on the coarse map, no residual RL on the planner. Scope was frozen before the deadline.
- No forecast or look-ahead variant.
- No mission range in km: no battery-capacity source was read.
- Turning cost is 0 in the buoyancy model; no turning-cost paper was read.
- Paywalled papers listed in docs/NEEDS_FROM_USER.md were not read.

---

## Stage 1 build build (legacy energy model)

Last updated: 2026-11-18 08:05 IST (02:35 UTC). All numbers below are measured on the 200 TEST maps (seeds 100000-100199) unless stated, and are regenerated by `python run_all.py` from the raw per-episode CSVs in `results/eval/`. Reading of the numbers = DRAFT (one person's interpretation, not peer-reviewed).

## What exists
- `src/glider_rl/`: current fields (eddies, jet, double gyre), RK2 glider dynamics, assumed energy model, Gymnasium env, straight-line / random / Dijkstra-planner baselines, PPO training, experiment launcher, evaluation + paired summary, plots, animations.
- `tests/`: 45 pytest tests (fields, dynamics, planner, env, summary statistics, training determinism). All pass.
- `configs/default.yaml`: every number used. Run configs are copied to `results/runs/<run>/config.yaml`.
- `results/eval/*.csv`: one row per test episode for every method / run / condition (raw data behind every number).
- `results/summary.csv` (main test table), `results/summary_all.csv` (every condition), `results/paired_ratios.csv` (per-map RL vs baseline ratios).
- `results/figures/`: `training_curves.png`, `results_main.png`, `results_double_gyre.png`, `results_ablations.png`, `results_long.png`, `results_stable.png`, `results_confirm.png`, `pareto.png`, `robustness_noise.png`, and GIF+MP4 demos: `demo_3way_val10006` (3-way), `demo_rl_failure_val10000` (failure case), `demo_heldout_gyre_test100000`, `stage1_straight_line`, `stage2_straight_vs_planner`. All GIFs < 1.2 MB.
- `results/trajectories/*.npz`: recorded demo trajectories (animations re-render without a model).
- `results/runs/<run>/`: config, per-episode training log (`episodes.csv`), SB3 progress log for all 39 runs: 36 study runs + 3 stage-3 diagnostics (models are git-ignored except `results/models/main_s0.zip`, 0.6 MB, the training-seed-0 main model).
- Docs: `EVAL_PROTOCOL.md` (fixed before testing; one amendment and two pre-registered extras, all dated), `ASSUMPTIONS.md`, `LEARN.md` (teaching notes per stage with quiz answers), `STATUS.md` (build log with every number).

## How to run / resume
```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt && pip install -e . --no-deps
pytest -q                            # 45 tests, ~5 s
python run_all.py                    # tables + figures + GIFs from saved results (no model needed, ~50 s measured)
python run_all.py --evaluate         # re-run all test evaluations from trained models (needs results/runs/*/model.zip)
python run_all.py --full             # retrain main+Pareto+ablations (26 runs x 2M steps; estimated ~2-2.5 h on 4 cores) + evaluate + demos
python -m glider_rl.experiments --group long stable --parallel 5   # the two extra experiments
python -m glider_rl.animate --map 10010 --methods straight planner_time rl --rl-run results/models/main_s0.zip --out results/figures/my_demo
```
Nothing is left running. To continue the work, start from "Unfinished work" below.

## Headline numbers (main config, PPO 2M steps, 5 training seeds; mean +/- std over seeds, [95% bootstrap CI over maps])
| method | success | time on 120 maps all solve [h] | energy on those maps [kJ] | energy / straight (maps both solve) |
|---|---|---|---|---|
| straight-line | 65.5% [59.0, 71.5] | 26.1 | 47.7 | 1.00 |
| planner (time-optimal) | 95.0% [92.0, 98.0] | 23.5 | 45.7 | 0.987 [0.962, 1.012] |
| planner (energy-aware) | 94.5% [91.0, 97.5] | 23.6 | 45.7 | 0.985 [0.961, 1.010] |
| RL (PPO) | 80.4 +/- 2.7% [75.5, 84.9] | 24.9 +/- 0.3 | 46.5 +/- 1.0 | 0.994 +/- 0.020 [0.975, 1.013] |
| random | 2.5% | - | - | - |

## Honest DRAFT reading
- **RL vs straight-line: RL wins** on success (80.4% vs 65.5%; it solves on average 34 of the 69 maps straight-line fails) and on time where both succeed (per-map time ratio 0.973 +/- 0.012, CI 0.955-0.989). It does not save significant energy (ratio 0.994, CI includes 1).
- **RL vs classical planner: RL loses** on every metric. Planner success 95% vs 80%; on maps both solve RL needs 10.4% more time (CI 9.2-15.5%) and 5.1% more energy (CI 4.0-9.0%) than the energy-aware planner. Diagnosis: the planner sees the whole current field (privileged global information) and solves a near-optimal shortest-path problem; RL sees only an 8 x 8 km patch, so it cannot plan around eddies it has not reached yet. 16 maps are solved by the planner but by no RL seed. This is the expected ordering for a local-sensing policy vs a full-knowledge planner and should be reported as such, not as "RL beats classical planning".
- **Energy model limits the energy story.** Energy = hotel load x time + turning, so energy mostly tracks time. The Pareto sweep shows no real time/energy trade-off: any positive energy weight just suppresses turning (RL energy 57.5 +/- 7.9 kJ at ratio 0 vs 45.2-46.3 kJ for ratios 0.25-16; differences among those within seed std). The planner dominates RL on both axes at every ratio.
- **Ablations (3 seeds)**: no current observation -> 66.8% (straight-line level): RL's advantage comes from using the flow. No energy term -> 78.5% success but energy 1.72x straight-line (constant turning). Single training map -> 50.3 +/- 15.0% on unseen maps (worse than straight-line); the fixed map (train seed 0) happens to be hard.
- **Robustness**: Gaussian noise on observed currents up to 0.3 m/s leaves RL success unchanged (80.6-81.0%) but raises its energy ratio to 1.64 (jittery steering). Baselines read true currents, so they are flat by construction (asymmetric test). Held-out double gyre: straight 96%, planner 99.5-100%, RL 98.8 +/- 0.6%; RL energy ratio 0.952 +/- 0.013 (planner 0.97) but slower than the planner (24.5 vs 23.1 h). This field is easier than the training mix.
- **Training budget / stability (two pre-registered extras)**: 6M steps made RL worse (75.0 +/- 3.2%) because PPO became unstable (policy std collapsed to 0.04, clip fraction 0.2-0.29, KL spikes 0.57). Adding linear learning-rate decay + target_kl 0.02 at 2M steps gave 85.0 +/- 2.6% success [80.4, 89.0], a significant 2.7% energy saving vs straight-line (ratio 0.973, CI 0.955-0.992), but still 3.3% more energy and 9.3% more time than the planner. This variant was designed after the main test results were known, so it was re-checked once on a fresh, pre-registered map set (seeds 200000-200199): stable 85.6 +/- 2.4% vs main 82.4 +/- 1.8% (higher on all 5 paired seeds, but a smaller gain than on test and overlapping CIs); energy ratio vs straight 0.968 (CI 0.942-0.997); vs the planner it still needs 4.6% more energy and 10.8% more time. So: a modest, consistent improvement that does not change the ordering.

## Deviations from the spec (details in docs/ASSUMPTIONS.md)
- Observation in a goal-aligned frame plus world position and goal bearing (62 entries); world-frame version learned only ~5% success in the 300k check.
- torch from PyPI (CUDA build running on CPU) because the CPU wheel index is blocked here.
- PPO: 2M steps per run; 3 seeds (not 5) for each Pareto weight and ablation; main uses 5.
- Pareto weights normalised to w_time + w_energy = 2.
- Random policy excluded from the strict map pairing (protocol amendment, dated).

## Known issues
- TensorBoard event files of `main_s*` are incomplete (a git autostash replaced open files mid-training); `episodes.csv` / `progress.csv` were recovered in full from /proc and are what the figures use.
- Planner path follower turns ~5x more than straight-line (turning energy ~5-6 kJ vs ~0.9 kJ per episode); a smoother tracking controller would likely lower planner energy further.
- Baselines use the true current field (privileged); observation-noise tests therefore only perturb RL.
- 2D kinematic model, no dive cycle, no buoyancy-pump energy; energy model is an assumption.
- The `.venv` with the CUDA torch build is 5.7 GB (not committed).

## Unfinished work / not done
- More seeds for the `stable` vs `main` comparison (5 seeds give overlapping CIs on the confirmatory split); hyper-parameter search (only the two PPO sanity checks in stage 3 were done, on validation maps).
- Validation-based checkpoint selection (final models are used everywhere).
- Retraining under observation noise (robustness tested only at evaluation time).
- Giving RL the same global information as the planner (e.g. a coarse full-field map) or a hybrid planner+RL; a smoother planner controller.
- A Colab notebook (the committed model and the `animate --rl-run <zip>` command are the starting point).
- Literature work (literature/) was not touched here.
