# Track G (Zhang 2025 LASS look-ahead trial): handover (2026-11-28 23:40 UTC)

Branch `zhang-lass` only (based on origin/main afd9b70). Everything is removable: delete the branch.
Nothing has been evaluated on any split, and nothing has been evaluated on seeds 600000-600199.

## Done (committed on this branch)
- **Source read.** I read `README.md`, `env_obs_strategy.py`, `my_environment.py` and `field_predict_double_gyre.py` of github.com/piao233/FieldNav-LASS, fetched with curl from raw.githubusercontent.com. There is **no LICENSE** file (404 on main and master), so **no code was copied**. The paper itself was NOT read.
  - LASS as I understood it from that code: before each decision, roll the agent forward a fixed number of steps along 8 fixed headings through the true field (TrueLASS) or a predicted field (PredLASS, an LSTM over the last 10 (x, y, u, v) readings). Each rollout's endpoint offset to the target and the flow at the endpoint are added to the state.
- **`src/glider_rl/lookahead.py`** (my own implementation; the env appends it last when `env.lookahead.mode` != none).
  - 8 goal-frame headings x horizons 3 h and 9 h x 6 numbers = 96 entries. The 6 numbers are: endpoint displacement (along, across) / (V H), progress / (V H), endpoint current (along, across) / V, and an out-of-domain flag.
  - Rollouts use RK2 with 1.5 h sub-steps and stop at the goal.
  - Mode `true_field`: the TRUE field, including its future time evolution (PRIVILEGED).
  - Mode `pred`: the coarse 11 x 11 map at the current time (persistence) plus the residual of the latest local reading, with weight exp(-r / 5 km). No information beyond the base observation.
  - The mode is named `true_field`, not `true`, because YAML reads `true` as a boolean.
- **`src/glider_rl/env.py`:**
  - `coarse_grid()` and `local_reading()` helpers;
  - the global-map observation is unchanged, and the parity is checked by a test.
- **`configs/default.yaml`:** a new `env.lookahead` block (default `mode: none`) and the split `fresh3: [600000, 600199]`. `evaluate.py` accepts `--split fresh3`.
- **`src/glider_rl/experiments.py`:** group `g_zhang` = runs `g_{base,true,pred}_s{0,1,2}`.
- **`tests/test_lookahead.py`:** 9 tests. The full suite passes: 73 tests (64 existing + 9 new).
- **`docs/EVAL_PROTOCOL.md`:** a Track G pre-registration entry, written before any evaluation. It fixes the variants, the selection, the fresh3 final evaluation with baselines, and the criteria for "great improvement" and "beats planner".

## Training runs started (in the PREVIOUS container; they will not survive it)
- Started 23:37:15 UTC with `nohup python -m glider_rl.experiments --group g_zhang --parallel 4`. The first four were running: g_base_s0, g_true_s0, g_pred_s0, g_base_s1.
- Output: `results/runs/<name>/` (git-ignored: config.yaml, progress.csv, episodes.csv, val_log.csv, model.zip, val_model.zip, *_vecnorm.npz) and logs in `results/logs/<name>.log`.
- Speed measured: ~800 fps for `pred`, so ~45 min per 2M-step run with 4 in parallel on 4 cores. Base and true are faster.
- No run had finished at handover, and **no partial outputs are committed**, so a new session must relaunch all 9.

## Relaunch (new container)
```bash
python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt && pip install -e .
python -m pytest -q                       # expect 73 passed
mkdir -p results/logs
nohup python -m glider_rl.experiments --group g_zhang --parallel 4 > results/logs/g_zhang_launcher.log 2>&1 &
```
The launcher skips runs whose `model.zip` exists, so it can be re-run to resume.

## Not done
- No evaluation (validation or fresh3).
- No analysis script, results CSVs, figure, `docs/ZHANG_TRIAL.md` or STATUS line.
- No learned predictor: `pred` is persistence of the coarse map plus the local residual.
- Training fields (eddies, jet) are static, so the "future time" part of `true_field` matters only for the double gyre, which is not in the pre-registered evaluation.
- Final evaluation as pre-registered: `python -m glider_rl.evaluate --config configs/buoyancy.yaml --split fresh3 ...`, with baselines `straight compensated compensated_nom planner_time planner_energy planner_energy_full random` and runs `g_*`. Paired comparisons can reuse `run_all.b_paired`, with J = -(R_time + R_energy).
