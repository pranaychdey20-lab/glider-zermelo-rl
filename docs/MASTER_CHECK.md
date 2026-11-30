# Master check of the repository (2026-11-29)

A final review of the whole repository: every claim in `docs/` and `README.md` was traced back to a file in `results/`, the split usage was checked against `docs/EVAL_PROTOCOL.md`, and the code, tests and `run_all.py` were re-run. `deliverables/` was only read (it is being regenerated separately); its discrepancies are listed at the end so they can be fixed there.

Severity: **high** = a wrong number or conclusion a reader would repeat; **medium** = wrong label, stale pointer or a statement that is true only with a caveat; **low** = wording, typos, stale counts.

## 1. What was checked and holds

| check | result | evidence |
|---|---|---|
| Tests | 72 pass (`pytest -q`, about 14 s) | re-run on the untouched repository |
| `python run_all.py` reproduces the saved tables | yes: on the untouched repository a run leaves `git status` clean (byte-identical CSVs, PNGs, GIFs) | section 5 records the after-clean-up check |
| No test seed used for selection | holds. Checkpoints are selected on validation maps 10000-10099 only (`train.ValSelector` uses `splits.val`); observation study configuration selection uses validation (`scripts/track_e_analyze.py val/tune`); the glide diagnosis (`scripts/diagnostics/h_*.py`) uses validation maps or analytic numbers; demo maps are picked by a fixed rule on validation maps (`scripts/record_demos.py`). The only test map in a demo is the held-out double-gyre clip (first test seed, 100000, no selection). | code reading |
| Pre-registered splits respected | holds. Each fresh split is used by exactly one study: test 100000-100199 and confirm 200000-200199 (legacy study), fresh 400000-400199 (buoyancy study), fresh2 500000-500199 (observation study + tuning), fresh3 700000-700199 (first residual run), fresh4 800000-800199 (residual rerun). The analysis scripts skip CSVs that already exist, so a split is never re-evaluated by accident. The 1.5M-step residual launch that was stopped was never evaluated (EVAL_PROTOCOL amendment, dated before evaluation). | `configs/default.yaml` `splits`, `results/eval/*` file names, `scripts/*_analyze.py` |
| Planner beats Plain RL | holds in every study. Buoyancy model, fresh2: success -20.0 points (CI -26.4 to -13.7), J ratio 1.171 (CI 1.164-1.240). Fresh4: Plain RL J 1.203 (CI 1.187-1.283) vs the planner. | `results/e_paired.csv`, `results/i2_summary.csv` |
| Planner beats Residual RL (hybrid) | holds at every weight: J 1.142 / 1.177 / 1.233, success -32 to -36 points | `results/i2_summary.csv`, `results/i2_criteria.csv` |
| Plain RL did not learn the glide | holds: mean glide 22.5-23.8 deg at every weight in the buoyancy study and 22.8-23.3 deg in every tuning configuration (action midpoint 23.0); the planner moves 8 deg. Why (validation maps only): no action-path bug; a perfect glide is worth only 1-3% of J at the main weight; the glide gradient is noise-dominated (190k-360k steps per reliable sign vs 2,048-step updates); the discount mismatch is real but fixing it alone did not help (0.18 deg). | `results/b_glide.csv`, `e_val_configs.csv`, `h_stillwater.csv`, `h_glide_snr.csv`, `h_poc_val.csv` |
| Residual RL (hybrid) slightly cheaper than the rule | holds: J ratio 0.981 / 0.987 / 0.993 at weights 0 / 1 / 4 (main-weight CI 0.972-1.001); per run 0.971-1.002 over the 11 runs; success +2.3 to +3.3 points | `results/i2_summary.csv`, `results/i2_per_run.csv` |
| Its glide weight-dependence comes from the rule | holds: hybrid gap 3.6 deg, rule alone 4.1 deg, residual contribution -0.5 deg; "glide learned" = NO under both versions of the criterion | `results/i2_criteria.csv` |
| Units and signs | hold: time in h, energy in kJ (J in raw CSVs), glide in deg, J = -(R_time + R_energy) (positive, lower is better); stream-function sign convention tested (`tests/test_fields_dynamics.py`); residual shift = hybrid - rule (negative = shallower) | code + CSVs |
| Numbers agree between docs | mostly; the exceptions are listed in section 2 | - |

## 2. Issues found outside `deliverables/`

| # | severity | file | issue | status |
|---|---|---|---|---|
| 1 | high | `README.md` | Showed only the first (legacy energy model) study as the result, called it the current status, said "45 tests", and described the energy model as the assumed turning model only. The buoyancy-model studies, Plain RL vs Residual RL and the final residual result were missing. | open at the first check; fixed in the README rewrite (goal 4) |
| 2 | medium | `docs/WHAT_EACH_PAPER_DID.md`, `docs/PAPER_TO_BUILD.md` | Paper status not limited to the four implemented papers: Braghin 2026 (R10) appeared as a "source" of rows that are marked "Used"; Yang 2022 and Rudnick & Cole 2011 were not marked as supporting sources; Hayes 2022 shared the implemented-papers table. | open at the first check; fixed in the papers pass (goal 2): one status per paper (4 implemented, 2 supporting, rest read/related only) |
| 3 | medium | `docs/RESIDUAL_RUNS.md`, `docs/STATUS.md`, `docs/PAPER_TO_BUILD.md` | "Every run is at or below the rule's J (0.971-1.002)": run `i2_res_r4_s1` has J 1.002, i.e. slightly above the rule. | fixed: "below or within 0.2% of the rule's J" (numbers unchanged) |
| 4 | low | `docs/RESIDUAL_RUNS.md` | The preliminary paragraph says the final result is "below"; it is above. | fixed |
| 5 | medium | `HOWTOUSE.md` | Label typo "Plain Plain RL (PPO)" (8 times, from a search-and-replace). | fixed |
| 6 | medium | `HOWTOUSE.md` | Demo script step 4 quotes 87.5% / 67.5% (fresh2, `e_fresh2.png`) while telling the speaker to open `b_results_main.png`, which shows 90.0% / 69.4% (fresh). | fixed: the step now opens `e_fresh2.png` |
| 7 | medium | `HOWTOUSE.md` | `--kind residual` uses the preliminary 1-seed, 1M-step models (`i_res_r*_s0.zip`) without saying so; the final 2M-step models are `i2_res_r*_s0.zip`. `deliverables/make_demo.py` cannot be changed here. | documented in HOWTOUSE (behaviour unchanged); see D5 |
| 8 | low | `HOWTOUSE.md` | "Expected: 63 passed"; there are 72 tests. | fixed |
| 9 | low | `run_all.py` | `b_paired` uses `np.nan` but numpy was not imported (only reached when a method has no solved map; never hit by the saved results). | fixed (import added; no output change) |
| 10 | low | `docs/EVAL_PROTOCOL.md`, `docs/ASSUMPTIONS.md` | Point to `docs/GLIDE_IDEAS.md` "on branch glide-ideas" and to `scripts/diagnostics/h_*.py`; the files are on main and the scripts moved to `scripts/diagnostics/`. | open at the first check; fixed when the scripts moved (goal 3) |
| 11 | low | `docs/*` | Internal process wording (study labels "Track A-I", session and handover words) replaced by neutral study names. | open at the first check; fixed in the tidy-up (goal 4), see section 5 |
| 12 | low | `docs/ASSUMPTIONS.md` (stats note) | Paired-ratio "mean" and CI are different estimands, so a mean can sit at or just outside its CI (e.g. `e_paired.csv` obs_a vs straight: 1.040 with CI 1.016-1.042). Already documented; no verdict is near a boundary. | not changed (documented) |
| 13 | low | `results/runs/*/events.out.tfevents.*` | 94 TensorBoard event files (about 120 MB) duplicated the `progress.csv` logs; nothing read them (figures use `episodes.csv` / `progress.csv`). The `main_s*` ones were known to be incomplete. | open at the first check; removed in the clean-up (goal 3), see section 5 |
| 14 | info | `results/runs/e_*/model.zip` | 39 observation-study-era model files (about 90 MB) are committed although `*.zip` is git-ignored; they are needed to re-run `scripts/track_e_analyze.py` and the glide diagnostics. | kept |
| 15 | info | fresh4 compensated rule | The rule succeeds on exactly 54.5% of fresh4 maps at all three weights. Checked in `results/eval/i2_fresh4_base_r*.csv`: it is the same set of 109 maps at weights 0, 1 and 4 (the glide choice changes time and energy but not which maps are reachable); not an error. | no action |

## 3. Discrepancies in `deliverables/` (NOT changed here; for the deliverables pass)

| # | severity | where | discrepancy | should say (source) |
|---|---|---|---|---|
| D1 | high | report Sections 5.11 and Tables 6-7 (`report/report_filled.md` lines ~395, 446, 851), slide 40, slide 10 | The residual rerun is shown as "TBD: results not yet available". The final results exist. | fresh4, 11 runs, 2M steps: J vs rule 0.981 / 0.987 / 0.993 (main CI 0.972-1.001), success +3.3 / +2.3 / +2.3 points; vs planner J 1.14-1.23, success -32 to -36 points; vs Plain RL success -14 points, J 1.003; glide learned NO (gap 3.6 deg vs rule 4.1 deg, residual -0.5 deg) (`results/i2_summary.csv`, `i2_criteria.csv`, `i2_per_run.csv`, `figures/i2_per_seed.png`) |
| D2 | high | `STUDY_GUIDE.md` (lines 15, 23, 43, 107), `QA_prep.md` (line 63), slide 39 headline | The residual result is the preliminary 1-seed, 1M-step one (J 0.970, "beats the compensated rule") presented as the result. The 5-seed result is weaker (J 0.987, CI reaches 1.001; fails the 0.98 bar). | Use the fresh4 numbers above; keep 0.970 only as "preliminary, 1 seed". |
| D3 | high | `STUDY_GUIDE.md` lines 15, 23, 43, 107; `QA_prep.md` line 63 | "so I do not claim that plain RL (PPO) learned the glide control" in the residual paragraph: wrong learner. | "...that residual RL (hybrid) learned the glide control" |
| D4 | medium | report line 74 ("Three of these papers were ... implemented") and Table 2 caption | Johannink 2019 (residual RL) is the fourth implemented paper; Hayes sits in the "papers I implemented" table. | Four implemented (Leonard & Graver, Gunnarson, Mecanna, Johannink); Yang 2022 and Rudnick & Cole 2011 supporting; Hayes, Zhang, Braghin read/related only (`docs/WHAT_EACH_PAPER_DID.md`). |
| D5 | medium | `make_demo.py --kind residual`, `HOWTOUSE.md` section 4/5, `assets/demos/demo_residual_rl_val10006.*` | Uses the preliminary models `i_res_r*_s0.zip`; the final ones are `i2_res_r*_s0.zip` (`results/figures/i2_demo_val10006.gif`). | Switch to `i2_res_*` or label the demo "preliminary model". |
| D6 | medium | `deliverables/HOWTOUSE.md` lines 42, 51, 57, 61, 79, 81 | "Plain Plain RL (PPO)" typo. | "Plain RL (PPO)" |
| D7 | medium | `deliverables/HOWTOUSE.md` line 81 | Quotes 87.5% / 67.5% while opening `b_results_main.png` (which shows 90.0% / 69.4%). | Open `e_fresh2.png`, or quote 90.0% / 69.4%. |
| D8 | low | `deliverables/HOWTOUSE.md` | "Expected: 63 passed"; 72 tests now. | 72 |
| D9 | low | slide 43 / conclusion, report conclusions | Plain RL numbers come from fresh2 (67.5%); fresh4 gives 70.8% for the same models. Both are correct for their split, but the split must be named wherever both appear. | name the split |
| D10 | low | `HOWTOUSE.md` (deliverables) section 6 | Links `docs/HANDOFF.md`; it moved to `docs/dev-notes/HANDOFF.md`; the top-level summary is now `README.md`. | update link |
| D11 | info | `deliverables/NOTES.md` line 14 | "Braghin ... read in full" is about reading, consistent with `docs/PAPER_NOTES.md`; make sure no deliverable lists Braghin as implemented (none found). | - |

## 4. Clean-up (what was removed, moved or kept)
- **Moved:** the glide-diagnosis scripts `scripts/h_*.py` -> `scripts/diagnostics/h_*.py` (they import the installed package and are run from the repository root, so no code change was needed). Re-running `h_discount.py` and the static part of `h_static.py` reproduced `results/h_discount.csv`, `h_action_map.csv` and `h_stillwater.csv` byte for byte. `h_static.py` also rewrites `h_policy_std.csv` from every model on disk, so a re-run now adds 6 rows for models trained after the diagnosis; the committed file was restored and is the one cited.
- **Removed from the working tree:** 94 TensorBoard event files in `results/runs/*/` (about 120 MB; duplicates of `progress.csv`, read by nothing). Training still writes them; `.gitignore` now ignores `events.out.tfevents.*`. They remain in git history (no history rewrite).
- **Fixed:** `run_all.py` missing `import numpy as np` (latent; output unchanged).
- **Kept on purpose:** every `results/*.csv`, `results/eval/*.csv` (raw rows behind every number), `results/runs/*/{config.yaml,episodes.csv,progress.csv,val_log.csv,train_time_s.txt}` (training curves), the 39 committed observation-study-era models in `results/runs/e_*` (needed by `scripts/track_e_analyze.py` and the diagnosis), `results/models/*` (demo and re-evaluation models), `results/logs/*.log` (training stdout, 0.5 MB), `results/trajectories/*.npz` (`run_all.py` renders the demos from them), both configs (`default.yaml`, `buoyancy.yaml`), every experiment group in `experiments.py` (each one backs a result file), all scripts (each is named in a doc as the way to regenerate a result).
- **Code:** no dead functions found (every function in `src/` is used by the package, a script, a test or `run_all.py`); no behaviour change was made.
- No secrets, no file above 6 MB in the tree outside `deliverables/`, no empty directories.

## 5. Reproduction check after the clean-up
- `pytest -q`: 72 passed.
- `python run_all.py`: exit 0; all 50 files `results/*.csv` and `results/e_best.txt` compared with copies taken before any change: **identical (0 differences)**; printed summary table identical; `git status` shows no change under `results/figures/` (PNG, GIF and MP4 regenerated byte-identically).
- `HOWTOUSE.md` commands (run with `--out` to a scratch folder): `make_demo.py --kind plain --map 10006`, `--kind residual --map 10006`, `--kind plain --map 100000 --field double_gyre --seed 1`, `--kind legacy --map 10010`, and `python -m glider_rl.animate` with the final residual model `i2_res_r1_s0`: all wrote GIF + MP4 (0.7-0.9 MB GIFs), together about 75 s. `python -m glider_rl.evaluate --config configs/buoyancy.yaml --split val --methods straight compensated planner_energy --max-maps 5` runs in about 3 s. `make_demo.py --all-deliverable` was not run because it writes into `deliverables/`.
