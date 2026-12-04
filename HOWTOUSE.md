# How to use

The setup, run and demo instructions live in **[READABLE/HOWTOUSE.md](READABLE/HOWTOUSE.md)** (tested commands for Python setup, tests, `run_all.py`, the live demo, the MATLAB/Octave check and rebuilding the report and slides).

Quick start (CPU only, from the repository root):
```
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt && pip install -e . --no-deps
python -m pytest -q          # 72 passed
python run_all.py            # rebuild tables, figures, animations from saved results (~1 min)
python deliverables/make_demo.py --kind plain --map 10006
```
The report and slides to submit are in `READABLE/University files/`.
