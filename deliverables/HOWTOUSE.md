# HOW TO USE: demonstrate the glider simulation

For a student on a Windows laptop (Linux/macOS commands are given too). CPU only; no GPU, no API keys, no internet needed after installation. All commands below were run in a Linux container; Windows differences are marked. Run every command from the repository root (the folder that contains `run_all.py`).

## 1. Setup (once, about 5 to 10 minutes)

Windows (PowerShell or Command Prompt):
```
py -m venv .venv
.venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
pip install -e . --no-deps
```
Linux / macOS:
```
python3 -m venv .venv
. .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
pip install -e . --no-deps
```
Notes:
- The first `pip install torch ...` line is the CPU-only hint: it avoids the multi-gigabyte CUDA build. If that line fails, skip it; `requirements.txt` then installs torch from PyPI, which also runs on CPU, just with a bigger download. The tested versions are listed in `requirements.txt` (Python 3.13; Python 3.10 or newer should work).
- If PowerShell refuses to run `activate`, run `Set-ExecutionPolicy -Scope Process Bypass` first.
- Check the install: `pytest -q` (next section).

## 2. Run the tests (about 10 seconds)
```
pytest -q
```
Expected: a line such as `72 passed` (the number can grow as tests are added). Any failure means the install is wrong.

## 3. Regenerate all tables, figures and animations without a model (about 1 minute)
```
python run_all.py
```
This reads the saved results in `results/` (no training, no trained model) and rewrites `results/summary*.csv`, `results/b_*.csv` and everything in `results/figures/` (PNG, GIF, MP4). It ends by printing the paths of the demo animations. Training and re-evaluation are separate, slow options (`--evaluate`, `--full`, `--evaluate-b`); do not run them in a demo.

## 4. Live demo: three controllers on a map seed you choose
There are two kinds of plain RL (PPO) in this project, and the demo script names them in the legend:
- **Plain RL (PPO):** the network outputs the heading change and the glide angle itself and learns everything from scratch (committed models `results/models/e_best_tune_std_s0.zip` to `_s4.zip`).
- **Residual RL (hybrid):** the compensated rule proposes the action and a small learned correction is added. `make_demo.py --kind residual` uses the final 2M-step models `results/models/i2_res_r{0,1,4}_s0.zip` (seeds 0 to 4 exist at weight 1). The earlier preliminary models, one seed and 1M steps, are `results/models/i_res_r{0,1,4}_s0.zip`; the script uses them only if the final ones are missing.

Commands (each takes about 15 to 40 seconds and writes a GIF and an MP4 that you double-click to play; they are run from the repository root, with the virtual environment active):
```
python deliverables/make_demo.py --kind plain --map 10006
python deliverables/make_demo.py --kind residual --map 10006
python deliverables/make_demo.py --kind plain --map 100000 --field double_gyre --seed 1
```
The first compares Plain RL (PPO) with the straight line and the energy-aware planner; the second compares residual RL (hybrid) with the compensated rule and the planner; the third is the held-out double gyre (a field type never seen in training). Output goes to `results/figures/my_demo.gif/.mp4`; choose another file with `--out results/figures/name`. Other options: `--seed N` (training seed of the model, 0 to 4 for plain RL; 0 for residual), `--weight {0,1,4}` (residual models only), and `--kind legacy` for the small model of my first (legacy) energy model. Try other map seeds, for example `--map 10010` (seeds 10000 to 10099 are the validation maps). Colours: red = straight line, blue = compensated rule, purple = energy-aware planner, orange = time-optimal planner, green = the plain RL (PPO) agent named in the title.

Pre-made versions need no command at all: `deliverables/assets/demos/demo_plain_rl_val10006.mp4`, `demo_residual_rl_val10006.mp4`, and the earlier legacy-model clips `demo_3way_val10006.mp4`, `demo_heldout_gyre_test100000.mp4`, `demo_rl_failure_val10000.mp4` (a map where plain RL fails). `python deliverables/make_demo.py --all-deliverable` regenerates all five. (The animations that `python run_all.py` writes to `results/figures/` use the older legend "Plain RL (PPO)".)

## 5. Switching the energy model (legacy / buoyancy)
The default is `energy_model: legacy` (constant speed, energy = hotel load x time + turning). The buoyancy-pump model is selected by a config file; each trained model has its own config next to it in `results/models/`. `make_demo.py` picks the right config for you:
- `--kind legacy`: small Plain RL (PPO) model `main_s0.zip`, legacy energy model, no config.
- `--kind plain`: `e_best_tune_std_s*.zip` with `e_best_tune_std_config.yaml` (buoyancy).
- `--kind residual`: `i2_res_r*_s*.zip` with the matching `_config.yaml` (final models; buoyancy, hybrid), falling back to the preliminary `i_res_r*_s0.zip`.

In the buoyancy model the glider also chooses its glide angle (18.9 to 27.2 degrees); the planners and the plain RL (PPO) agents do, and the straight line flies the nominal glide. Plain RL (PPO) has a glide action and is trained on it but ignores it (its glide stays near 23 degrees). A model only works with the energy model and observation it was trained with, so use the script rather than mixing files by hand. Any single number can be overridden in training and evaluation commands with `--set a.b=value`; see `configs/default.yaml` for all parameters. The low-level tool `python -m glider_rl.animate` still exists (it needs at least one `rl` run in `--methods`; its legend says "Plain RL (PPO)").

## 6. How to read the output figures (in `results/figures/`)
| file | what it shows | how to read it |
|---|---|---|
| `demo_*.gif / .mp4` | Top-down map: current speed in blue, streamlines in grey, start (dot), goal (gold star), each controller's track in a colour | A track that reaches the star is a success; a track that circles an eddy is a failure; the side panel gives time and energy |
| `e_fresh2.png` | Final results on the second fresh split: success, time and energy for the baselines, the three observation variants and the tuned plain RL (PPO) | The planner is highest; the plain RL (PPO) bars are level with straight-line and compensated on the objective |
| `b_results_main.png` | Buoyancy model, fresh test maps: success, time, energy, energy relative to straight line | Higher success is better; lower time and energy are better; bars with error bars are plain RL (PPO) over 5 seeds |
| `b_pareto.png` | Time (x) against energy (y) for each method at different energy weights | Closer to the lower left is better; the planner traces a curve (a real trade-off); the plain RL (PPO) points cluster |
| `b_results_gyre.png` | Same as the main chart on the held-out double gyre | Easier field; planner still best |
| `b_results_privileged.png` | Planner using the true field (a labelled "privileged" extra) | Shows information is not the main limit |
| `b_training_curves.png` | Plain RL (PPO) training progress | Flat curves mean learning stalled |
| `results_main.png`, `pareto.png`, `training_curves.png`, etc. | Equivalents for my first (legacy) energy model | Same reading |

Numbers behind every figure: `results/b_summary.csv` (buoyancy), `results/summary.csv` (legacy). Honest reading of the results: `docs/HANDOFF.md`; a plain-language overview is in `deliverables/STUDY_GUIDE.md`.

## 7. A 2-minute demo script (what to click and say)
1. (0:00) Open `deliverables/assets/demos/demo_plain_rl_val10006.mp4` (or run `python deliverables/make_demo.py --kind plain --map 10006`). Say: "A glider moves at about a quarter of a metre per second; the blue is current, as fast as the glider in places."
2. (0:20) Play it. Say: "Red points at the goal and is captured by an eddy. Purple is a classical planner. Green is Plain RL (PPO)."
3. (0:50) Change the seed: run `python deliverables/make_demo.py --kind plain --map 10010`. Say: "Same code, a new random ocean; I did not tune on this map."
4. (1:10) Open `results/figures/e_fresh2.png`. Say: "Planner with the same information is best (87.5% success); Plain RL (PPO) reaches 67.5%, beats the straight line on success, but on the energy-weighted objective it is level with it." (These are the fresh maps 500000-500199; `b_results_main.png` is the earlier split 400000-400199, where the same comparison gives 90.0% and 69.4%.)
5. (1:35) Open `results/figures/b_pareto.png`. Say: "The planner trades time for energy by gliding shallower; plain RL (PPO) never learned the glide control. It is a negative result and a simulation, not validated on a real glider."
6. (1:55) If asked how to rerun: "`python run_all.py` rebuilds all figures from saved results in about a minute."

## 8. Troubleshooting
- `ModuleNotFoundError: glider_rl`: run `pip install -e . --no-deps` from the repository root, with the virtual environment active.
- `ModuleNotFoundError` for another package: `pip install -r requirements.txt` again.
- `AttributeError: 'NoneType' object has no attribute 'kind'` from `glider_rl.animate`: add an `rl` run to `--methods`, or use `make_demo.py` (section 4).
- Model does not load or shape mismatch: the model and the config do not belong together (section 5); use `make_demo.py`, which pairs them.
- The MP4 does not play: open the `.gif` instead (any browser plays it); the MP4 needs a normal video player.
- Slow or hung training/evaluation: you probably ran `--evaluate` or `--full`; stop with Ctrl+C and run plain `python run_all.py`.
- Windows path errors: use forward slashes in the `--out` and `--rl-run` arguments, as above.
- Files from `run_all.py` appear changed in git: figures are regenerated; that is expected. Do not commit large new files.
