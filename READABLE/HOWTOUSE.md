# How to use: set up, run, demonstrate

Everything runs on a CPU; no GPU, no API keys, no internet after installation. Run every command from the **repository root** (the folder that contains `run_all.py`). Commands were tested on Linux (Python 3.13); Windows differences are marked.

**What to submit and present:** `READABLE/University files/Technical_Report.pdf` (and `.docx`) and `READABLE/University files/Presentation.pptx`. These are the final versions; nothing else in the repository is a deliverable.

## 1. Setup (once, 5-10 minutes)

Linux / macOS:
```
python3 -m venv .venv
. .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
pip install -e . --no-deps
```
Windows (PowerShell or Command Prompt):
```
py -m venv .venv
.venv\Scripts\activate
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
pip install -e . --no-deps
```
- The first `pip install torch ...` line fetches the small CPU-only build. If it fails, skip it; `requirements.txt` then installs torch from PyPI (bigger download, still CPU).
- If PowerShell refuses `activate`, run `Set-ExecutionPolicy -Scope Process Bypass` first.

## 2. Run the tests (about 10 seconds)
```
python -m pytest -q
```
Expected: `72 passed`. Any failure means the install is wrong.

## 3. Rebuild every table, figure and animation from the saved results (about 1 minute)
```
python run_all.py
```
This reads the saved raw results in `results/` (no training, no model needed) and rewrites the summary CSVs and everything in `results/figures/` (PNG, GIF, MP4). On an untouched checkout it leaves the tracked files unchanged. Do **not** use `--evaluate`, `--full` or `--evaluate-b` in a demo: those retrain or re-evaluate and take hours.

## 4. Live demo: controllers on a map you choose (15-40 seconds each)
```
python deliverables/make_demo.py --kind plain --map 10006
python deliverables/make_demo.py --kind residual --map 10006
python deliverables/make_demo.py --kind plain --map 100000 --field double_gyre --seed 1
```
1. **Plain RL (PPO)** against the straight line and the energy-aware planner (models `results/models/e_best_tune_std_s0.zip` to `_s4.zip`; choose with `--seed 0..4`).
2. **Residual RL (hybrid)** against the compensated rule and the planner (final 2M-step models `results/models/i2_res_r{0,1,4}_s0.zip`; choose the energy weight with `--weight 0|1|4`).
3. The **held-out double gyre**, a field type never seen in training.

Each writes `results/figures/my_demo.gif` and `.mp4` (change with `--out results/figures/name`). Try other validation maps, e.g. `--map 10010` (10000-10099 are validation maps; do not demo on test seeds). `--kind legacy` shows the small model trained with my first energy model.

Colours: red = straight line, blue = compensated rule, purple = energy-aware planner, orange = time-optimal planner, green = the RL agent named in the title. A track that reaches the gold star is a success; one that circles an eddy is a failure; the side panel gives time and energy.

**Pre-made clips** (no command needed): `deliverables/assets/demos/demo_plain_rl_val10006.mp4` and `demo_residual_rl_val10006.mp4` (GIF versions next to them). `python deliverables/make_demo.py --all-deliverable` regenerates them.

## 5. The MATLAB/Octave cross-check (a few seconds)
```
cd matlab
octave --no-gui glider_sim.m
cd ..
```
In MATLAB, run `glider_sim` inside the `matlab` folder (expected to work, not tested: no licence). It prints the field check and a table (straight line 36.67 h, compensated 23.17 h) and writes `matlab/results/` (figures, `summary.csv`, `field_check.csv`, trajectories). Optional Python cross-check of the same case (needs step 1):
```
python matlab/compare_with_python.py
```
If Octave on Linux prints font or Ghostscript errors when saving PNGs: `sudo apt install fonts-freefont-otf ghostscript`; the computation finishes anyway.

## 6. Rebuild the report and slides (optional, about 2 minutes)
```
pip install python-pptx python-docx pypandoc_binary pillow
python deliverables/build_final_report.py
python deliverables/build_final_deck.py
```
They write `READABLE/University files/Technical_Report.docx`, `.pdf` and `Presentation.pptx`; every number is read from `results/` and `matlab/results/`. The PDF needs LibreOffice (`soffice`); without it only the .docx is written.

## 7. A 2-minute demo walkthrough
The words are in `TALK_SCRIPT.md`. The clicks:

1. Open `University files/Presentation.pptx` and show slides 1-7 quickly (problem, papers, model, controllers, method).
2. Play `deliverables/assets/demos/demo_plain_rl_val10006.mp4` (or run the first command in section 4): red is captured by an eddy, purple routes around it, green (Plain RL) also arrives but later.
3. Optional: run `python deliverables/make_demo.py --kind plain --map 10010` to show a new map the model was not tuned on.
4. Results slides: planner 87.5% vs Plain RL 67.5% (fresh maps 500000-500199); Residual RL 1.3% cheaper than the rule, far below the planner.
5. If asked how it is reproduced: "`python run_all.py` rebuilds all figures from the saved results in about a minute."

## 8. How to read the main figures (`results/figures/`)

| File | What it shows |
|---|---|
| `e_fresh2.png` | Final Plain RL comparison on fresh maps 500000-500199: success, time, energy. Planner highest; Plain RL level with straight line and rule on J. |
| `i2_per_seed.png` | Residual RL (hybrid) vs the compensated rule, per training run (J ratio below 1 = cheaper). |
| `b_pareto.png` | Time (x) vs energy (y) at several energy weights: the planner traces a trade-off curve; Plain RL points cluster. |
| `b_results_main.png` | First buoyancy-model split (400000-400199): planner 90.0%, Plain RL 69.4%. |
| `b_training_curves.png` | Plain RL training progress; flat = learning stalled. |
| `e_demo_val10006.gif`, `i2_demo_val10006.gif` | The two demo animations. |

## 9. Troubleshooting
- `ModuleNotFoundError: glider_rl`: run `pip install -e . --no-deps` from the repository root with the environment active.
- Other `ModuleNotFoundError`: `pip install -r requirements.txt` again.
- Model does not load or shapes mismatch: a model only works with its own config; use `make_demo.py`, which pairs them.
- MP4 does not play: open the GIF (any browser plays it).
- Training or evaluation hangs: you ran `--evaluate` or `--full`; stop with Ctrl+C and run plain `python run_all.py`.
- Windows path errors: use forward slashes in `--out`.
- `octave: command not found`: install GNU Octave (`sudo apt install octave` on Linux, or the installer from octave.org).

## 10. Before you submit or present
- Fill in your name, roll number, course and supervisor on the report title page and the first slide.
- Check your course's AI-use policy against the one-line acknowledgement at the end of the report; keep, edit or remove it accordingly.
- In Word, the table of contents can be refreshed with right-click, Update field.
- Read the report and slides once and change anything that does not match what you did or understand.
- Video playback inside PowerPoint was not tested; play the MP4 or GIF from `deliverables/assets/demos/` instead.
