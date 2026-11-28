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
Expected: a line such as `63 passed` (the number can grow as tests are added). Any failure means the install is wrong.

## 3. Regenerate all tables, figures and animations without a model (about 1 minute)
```
python run_all.py
```
This reads the saved results in `results/` (no training, no trained model) and rewrites `results/summary*.csv`, `results/b_*.csv` and everything in `results/figures/` (PNG, GIF, MP4). It ends by printing the paths of the demo animations. Training and re-evaluation are separate, slow options (`--evaluate`, `--full`, `--evaluate-b`); do not run them in a demo.

## 4. Live demo: the 3-way animation for a map seed you choose
The committed small model `results/models/main_s0.zip` (training seed 0, earlier "legacy" energy model) can be replayed against the baselines on any map. About 10 seconds.
```
python -m glider_rl.animate --map 10006 --methods straight planner_time rl --rl-run results/models/main_s0.zip --out results/figures/my_demo
```
(Windows: put it on one line, or use the backtick `` ` `` at line ends in PowerShell.) It writes `results/figures/my_demo.gif` and `results/figures/my_demo.mp4`; double-click either file to play it. Try other seeds, for example `--map 10010` or `--map 10003`. Seeds 10000 to 10099 are the validation maps. Colours: red = straight-line, orange = time-optimal planner, purple = energy-aware planner, green = RL (PPO).

Held-out double gyre (a field type the model never saw in training):
```
python -m glider_rl.animate --map 100000 --kind double_gyre --methods straight planner_time rl --rl-run results/models/main_s0.zip --out results/figures/my_gyre_demo
```
Pre-made versions need no command at all: `results/figures/demo_3way_val10006.mp4`, `demo_heldout_gyre_test100000.mp4`, `demo_rl_failure_val10000.mp4` (a map where RL fails).

## 5. Switching the energy model (legacy / buoyancy)
The default is `energy_model: legacy` (constant speed, energy = hotel load x time + turning). The buoyancy-pump model is selected by the config file `configs/buoyancy.yaml`:
```
python -m glider_rl.animate --config configs/buoyancy.yaml --map 10006 --methods straight planner_time planner_energy --out results/figures/my_buoyancy_demo
```
Here the glider can also choose its glide angle (18.9 to 27.2 degrees); the planners do, and the straight line flies the nominal glide. Important:
- The committed model `main_s0.zip` was trained with the legacy model and does not fit the buoyancy observation, so do not add `rl` with `--config configs/buoyancy.yaml`. Buoyancy-model RL models are not committed (they are git-ignored); their results are in `results/b_*.csv` and the figures `results/figures/b_*.png`.
- The animation script has no style for the `compensated` baseline; use `straight`, `planner_time`, `planner_energy` (and `rl` for the legacy model only).
- Any single number can be overridden: `--set a.b=value` is available for training/evaluation commands; see `configs/default.yaml` for all parameters.

## 6. How to read the output figures (in `results/figures/`)
| file | what it shows | how to read it |
|---|---|---|
| `demo_*.gif / .mp4` | Top-down map: current speed in blue, streamlines in grey, start (dot), goal (gold star), each controller's track in a colour | A track that reaches the star is a success; a track that circles an eddy is a failure; the side panel gives time and energy |
| `b_results_main.png` | Buoyancy model, fresh test maps: success, time, energy, energy relative to straight line | Higher success is better; lower time and energy are better; bars with error bars are RL over 5 seeds |
| `b_pareto.png` | Time (x) against energy (y) for each method at different energy weights | Closer to the lower left is better; the planner traces a curve (a real trade-off); the RL points cluster |
| `b_results_gyre.png` | Same as the main chart on the held-out double gyre | Easier field; planner still best |
| `b_results_privileged.png` | Planner using the true field (a labelled "privileged" extra) | Shows information is not the main limit |
| `b_training_curves.png` | RL training progress | Flat curves mean learning stalled |
| `results_main.png`, `pareto.png`, `training_curves.png`, etc. | Legacy-model equivalents (Track A) | Same reading |

Numbers behind every figure: `results/b_summary.csv` (buoyancy), `results/summary.csv` (legacy). Honest reading of the results: `docs/HANDOFF.md`.

## 7. A 2-minute demo script (what to click and say)
1. (0:00) Open `results/figures/demo_3way_val10006.mp4` (or run the section 4 command). Say: "A glider moves at about a quarter of a metre per second; the blue is current, as fast as the glider in places."
2. (0:20) Play it. Say: "Red points at the goal and is captured by an eddy. Orange is a classical planner that knows the map. Green is the learned policy."
3. (0:50) Change the seed: run the section 4 command with `--map 10010`. Say: "Same code, a new random ocean; I did not tune on this map."
4. (1:10) Open `results/figures/b_results_main.png`. Say: "On 200 fresh maps the planner with the same information is best; RL beats the straight line on success but uses more energy."
5. (1:35) Open `results/figures/b_pareto.png`. Say: "The planner trades time for energy by gliding shallower; RL never learned the glide control. It is a negative result and a simulation, not validated on a real glider."
6. (1:55) If asked how to rerun: "`python run_all.py` rebuilds all figures from saved results in about a minute."

## 8. Troubleshooting
- `ModuleNotFoundError: glider_rl`: run `pip install -e . --no-deps` from the repository root, with the virtual environment active.
- `ModuleNotFoundError` for another package: `pip install -r requirements.txt` again.
- `KeyError: 'compensated'` from `animate`: that baseline has no animation style; drop it from `--methods`.
- RL model does not load or shape mismatch: you used `--config configs/buoyancy.yaml` with the legacy model `main_s0.zip`; remove `--config` or remove `rl` (section 5).
- The MP4 does not play: open the `.gif` instead (any browser plays it); the MP4 needs a normal video player.
- Slow or hung training/evaluation: you probably ran `--evaluate` or `--full`; stop with Ctrl+C and run plain `python run_all.py`.
- Windows path errors: use forward slashes in the `--out` and `--rl-run` arguments, as above.
- Files from `run_all.py` appear changed in git: figures are regenerated; that is expected. Do not commit large new files.
