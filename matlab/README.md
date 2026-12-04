# MATLAB / Octave companion simulation (small, supplementary)

A ~150-line re-implementation of the **same physics** as the Python project, in a second
language: one glider flying through a synthetic, divergence-free eddy current field, once
with a naive heading law and once with the current-compensated ("crab") heading law.

**What this is not.** It is *not* the project's main simulator and not a replacement for any
Python result. The core of the project (RL, planner, buoyancy energy model, the evaluation on
200-map splits) stays in Python (`src/glider_rl/`, `results/`). This folder is an independent,
small-scale check and illustration that the equations are implemented correctly: it gives the
*same* numbers as the Python code on the same inputs (table below).

**Status of the code (read this first).**
- Run and verified here with **GNU Octave 8.4.0** (free). All outputs below come from that run.
- **Not run in MATLAB.** No MATLAB licence was available. The code uses only core functions
  (no toolboxes, no Simulink) and MATLAB-compatible syntax (`%` comments, `end`, no `+=`),
  so it should run unchanged, but that is expected, not tested.

## Files

| File | What it does |
|---|---|
| `glider_params.m` | All parameters in one place, each with its Python source (file/line or config key). |
| `eddy_field.m` | Current `(u, v)` and stream function `psi` from Gaussian eddies + weak uniform drift. |
| `crab_heading.m` | Zermelo heading that makes the *ground* velocity point at the goal. |
| `simulate_glider.m` | One trajectory: turn-rate limit, RK2 integration, time / path / energy proxy, stop rules. |
| `glider_sim.m` | **Main script**: checks the field, flies both heading laws, prints table, saves figures + CSVs. |
| `compare_with_python.py` | Optional: runs the same case with the real Python model and writes `results/python_reference.csv`. |
| `results/` | `trajectory.png`, `distance_vs_time.png`, trajectory CSVs, and `summary.csv` / `field_check.csv` (written by `glider_sim.m`; the final report and slides read their numbers from these, via `deliverables/build_final_report.py` and `build_final_deck.py`), plus `python_reference.csv` (Python cross-check). |
| `VIVA_NOTES.md` | Pointer: the 14 viva questions about this code are now in `READABLE/QA_AND_VIVA_PREP.md`, group 18. |

## How to run

Octave (from the repository root):
```
cd matlab
octave --no-gui glider_sim.m
```
MATLAB (same files, same command line inside MATLAB):
```
cd matlab
glider_sim
```
It takes a few seconds and writes `results/trajectory.png`, `results/distance_vs_time.png` and
`results/trajectory_{straight,compensated}.csv`. Optional Python cross-check (needs the project
installed, see `READABLE/HOWTOUSE.md`):
```
python matlab/compare_with_python.py      # from the repository root
```
Linux note: if Octave prints font or Ghostscript errors when saving PNGs, install
`fonts-freefont-otf` and `ghostscript` (`sudo apt install fonts-freefont-otf ghostscript`).
The simulation and the printed table do not need graphics: if plotting fails, the script
prints a message and still finishes the computation.

## The physics (two equations)

Current from a stream function (divergence-free by construction):

    psi(x,y) = sum_i s_i A_i exp(-r_i^2 / (2 R_i^2)) + U y - V x ,   A_i = peak_i R_i sqrt(e)
    u = d psi/dy ,   v = -d psi/dx          (so  du/dx + dv/dy = 0 exactly)

Glider kinematics: ground velocity = through-water velocity + current,

    dp/dt = V (cos h, sin h) + (u, v)(p)

with heading `h` held constant over a 600 s control step, changed by at most 30 deg per step,
and integrated with RK2 (midpoint, 2 sub-steps). The compensated law chooses `h` so that the
ground velocity points at the goal: `V (cos h, sin h) = s d - c` with
`s = c.d + sqrt(V^2 - (c x d)^2)` (`d` = unit vector to goal, `c` = local current).

Energy proxy = the project's *assumed legacy* model `e_step = (e_hotel + e_turn |dh|/pi) dt`.

## Results of the run (Octave 8.4.0)

Field check (grid of 51 x 51 points, central differences with step 1 m):
max |u - dpsi/dy| = 3.4e-9 m/s, max |v + dpsi/dx| = 3.3e-9 m/s, max |du/dx + dv/dy| = 2.1e-13 1/s
(divergence relative to speed/1 km: 3.6e-10; the Python test requires < 1e-6).

| Heading law | Result | Steps | Time [h] | Path [km] | Energy [kJ] |
|---|---|---|---|---|---|
| straight-line (point at goal) | success | 220 | 36.67 | 41.31 | 67.62 |
| current-compensated | success | 139 | 23.17 | 33.43 | 43.79 |

The Python model (`matlab/compare_with_python.py`, real `dynamics.py` / `planner.py` /
`configs/default.yaml`) gives the **identical** table, and the two trajectories agree to
0.0005 m (= the 3-decimal rounding of the CSV files). So the MATLAB code reproduces the
Python physics; that is all it claims.

**How to read the comparison honestly.** The field was *hand-chosen*: a quick random search
over 4-eddy layouts inside the Python parameter ranges, keeping one where both heading laws
reach the goal and the compensated law is clearly faster. It illustrates the effect, it is
not a statistic. The compensated law uses only the local current, and can get stuck: in
several other layouts I tried it did not reach the goal within 400 steps, as in the Python
project (this is why the Python planner and RL are needed). Real comparisons are the 200-map
Python evaluations with bootstrap confidence intervals in `results/`.

## Parameter mapping (MATLAB -> Python source)

`cfg` = `configs/default.yaml` (line numbers as of this commit).

| MATLAB name | Value | Python / config source |
|---|---|---|
| `P.L` | 50 000 m | `cfg:7` `domain.size_m` |
| `P.margin` | 3 000 m | `cfg:8` `domain.margin_m` (used only to choose start/goal) |
| `P.goal_r` | 1 000 m | `cfg:11` `domain.goal_radius_m`; check in `env.py:287` |
| `P.V` | 0.3 m/s | `cfg:14` `glider.speed_mps` |
| `P.dt` | 600 s | `cfg:15` `glider.dt_s` |
| `P.max_steps` | 400 | `cfg:16` `glider.max_steps`; timeout in `env.py:289` |
| `P.max_turn` | 30 deg | `cfg:17` `glider.max_turn_deg`; `env.py:264` |
| `P.substeps` | 2 (RK2 midpoint) | `cfg:18-19` `glider.integrator`, `glider.substeps`; `dynamics.py:55-70` |
| `P.e_hotel` | 0.5 W | `cfg:22` `energy.e_hotel_w`; `dynamics.py:73-76` |
| `P.e_turn` | 5.0 W | `cfg:23` `energy.e_turn_w`; `dynamics.py:73-76` |
| `P.start`, `P.goal` | (8, 10) km, (36, 30) km | **hand-chosen**; obey the rules of `fields.py:271-283` (inside margin, distance 34.4 km in the allowed 20-35 km, `cfg:9-10`) |
| `P.drift` | (0.02, -0.01) m/s | **hand-chosen**; magnitude 0.022 <= 0.05 (`cfg:48` `fields.drift_max_mps`, `fields.py:232-237`) |
| `E.xc`, `E.yc` | 4 centres | **hand-chosen** inside [-0.1 L, 1.1 L] (`fields.py:195-196`) |
| `E.R` | 10, 7, 12, 6 km | **hand-chosen** inside `cfg:52-53` (5-12 km) |
| `E.peak` | 0.25, 0.40, 0.15, 0.30 m/s | **hand-chosen** inside `cfg:54-55` (0.1-0.5 m/s) |
| `E.spin` | -1, +1, +1, +1 | sign convention of `fields.py:1-8` (+1 counter-clockwise) |
| `A_i = peak R sqrt(e)` | in `eddy_field.m` | `fields.py:67-70` |
| `u = dpsi/dy, v = -dpsi/dx` | in `eddy_field.m` | `fields.py:81-87` |
| crab heading | `crab_heading.m` | `planner.py:42-57` |
| initial heading = bearing to goal | `simulate_glider.m` | `env.py:212` |
| straight / compensated laws | `simulate_glider.m` | `baselines.py:39` / `baselines.py:51-74` (legacy-energy branch) |

Only the number of eddies (4) is inside the Python range 3-6 (`cfg:50-51`) by construction;
the *specific* centres, radii, peaks, spins, drift, start and goal are simplifications chosen
by hand so the figure is reproducible (MATLAB/Octave random streams differ from numpy's).

## What is deliberately left out (vs the full Python project)

- **No reinforcement learning** (PPO, plain or residual) and no training/evaluation protocol.
- **No grid planner** (Dijkstra / Zermelo planning on a graph); only the two simple heading laws.
- **No buoyancy-pump energy model** and no glide-angle choice (`configs/buoyancy.yaml`); the
  energy number is the legacy hotel-load + turning proxy, an assumption, not a physical glider model.
- **No jet or time-varying double-gyre fields**, no random maps/splits, no current observation patch or noise.
- One trajectory, not a statistic: no confidence intervals, no 200-map evaluation.

## MATLAB Q&A prep

See `READABLE/QA_AND_VIVA_PREP.md`, group 18 (14 questions with short answers, including why Octave and not MATLAB).
