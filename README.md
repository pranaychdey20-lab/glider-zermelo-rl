# Navigating an underwater glider through ocean currents: planning versus reinforcement learning

![Demo: Plain RL (PPO) against the straight line and the planners on validation map 10006](results/figures/e_demo_val10006.gif)

*Validation map 10006. Red: straight line. Purple: energy-aware planner. Orange: time-optimal planner. Green: Plain RL (PPO). The map was picked by a fixed rule on validation maps, not on test maps.*

![Demo: Residual RL (hybrid) against the compensated rule and the planner on validation map 10006](results/figures/i2_demo_val10006.gif)

*Same validation map. Blue: current-compensated rule. Purple: energy-aware planner. Green: Residual RL (hybrid), the rule plus a small learned correction (final 2M-step model). Higher-quality video files: [Plain RL demo (MP4)](results/figures/e_demo_val10006.mp4), [Residual RL demo (MP4)](results/figures/i2_demo_val10006.mp4). The time and energy of each controller are printed in the side panel of each animation. This is one hand-picked map, not the average; the averages are in the results section.*

## Start here: student documents (`READABLE/`)
| File | What it is for |
|---|---|
| [READABLE/LEARN_THE_PROJECT.md](READABLE/LEARN_THE_PROJECT.md) | Everything in one plain-language file: problem, the full story step by step, the maths with worked examples, every controller, the tools, the objective, the result, the limits. |
| [READABLE/PAPERS.md](READABLE/PAPERS.md) | All 30 papers (citation, link, verbatim abstract or "not retrieved", relevance) plus a detailed section on the 4 implemented papers. |
| [READABLE/TALK_SCRIPT.md](READABLE/TALK_SCRIPT.md) | A 2-minute spoken script in two parts: explaining the report, then the presentation and live demo. |
| [READABLE/QA_AND_VIVA_PREP.md](READABLE/QA_AND_VIVA_PREP.md) | About 90 likely viva questions grouped by topic, with short honest answers (including the MATLAB/Octave questions). |
| [READABLE/HOWTOUSE.md](READABLE/HOWTOUSE.md) | Tested setup, test, run, demo and MATLAB/Octave commands; what to check before submitting. |
| [READABLE/University files/](READABLE/University%20files/) | **The final Technical_Report (.docx, .pdf) and Presentation.pptx to submit and present.** The report follows the assignment's seven sections (1 Introduction and literature review, 2 Mathematical modelling, 3 Control strategy, 4 Methodology, 5 Results and discussion, 6 Conclusion, 7 References), and the slides follow the same order. |

The technical reference layer stays in `docs/`: `EVAL_PROTOCOL.md` (pre-registered protocol), `ASSUMPTIONS.md` (every parameter, sourced or assumed), `WHAT_EACH_PAPER_DID.md` (paper-to-code table), `MASTER_CHECK.md` (every claim traced to a results file), `STATUS.md` (current status).

This is my student project on getting an underwater glider from a start point to a goal through a strong, changing ocean current while using little time and little energy (a Zermelo navigation problem). I built a simulator, a physics-informed energy model, two classical controllers, a grid planner and two kinds of reinforcement learning, and compared them on pre-registered map splits. **Everything here is a simulation study. Nothing is validated on a real glider.**

![Residual RL (hybrid) against the compensated rule, per training seed](results/figures/i2_per_seed.png)

## 1. The problem
A glider flies at about 0.25-0.3 m/s. Ocean currents (eddies, a jet, a double gyre) can be as fast as the glider itself, so pointing the nose at the goal can end in an eddy that carries it away. I want the cheapest way to reach a goal 50 x 50 km away, where "cheap" is a weighted sum of travel time and energy (`J = time + weight x energy`, lower is better; the weight is the energy weight 0, 1 or 4 in the tables).

## 2. The method
- **Simulator** (`src/glider_rl/`): 2-D domain, divergence-free currents from stream functions (Gaussian eddies with drift, a meandering jet, and a time-varying double gyre used only as held-out field), 10-minute control steps, at most 400 steps.
- **Gymnasium environment** with a goal-frame observation (local currents, goal direction, a coarse 11 x 11 current map) and two actions: heading change and glide angle.
- **Evaluation**: fixed map seeds in separate splits (training, validation 10000-10099 for model selection, and several fresh test splits). Each fresh split was pre-registered in `docs/EVAL_PROTOCOL.md` and used by one study only. Paired comparisons use the same maps for every method, with bootstrap confidence intervals.

## 3. Energy model (physics-informed buoyancy pump)
The first model I built used a constant speed and an assumed hotel and turning power. It was too crude, so I replaced it by a model of a buoyancy-driven glider (`src/glider_rl/energy.py`, selected by `configs/buoyancy.yaml`):
- A steady-glide force balance with a lift/drag polar (Leonard and Graver 2001) gives the horizontal speed for each glide angle.
- A dive cycle costs hotel energy (time-proportional) plus a fixed part plus pump work. Averaged over a cycle this gives a **cycle-averaged speed and power as functions of the glide angle**. Over the allowed range of 18.9 to 27.2 degrees the speed is 0.243-0.297 m/s and the energy is 7.1-9.2 kJ/km (power 1.7-2.7 W): steeper is faster but costs more per kilometre.

| parameter | status |
|---|---|
| force balance, polar shape (K_D0, K_D, K_L from the ROGUE vehicle), minimum glide angle | **sourced** (Leonard and Graver 2001, tests reproduce their Table II) |
| glide-angle range 18.9-27.2 deg from the pitch limits; hotel load 0.5 W | **sourced** (Yang 2022) |
| drag scale and nominal glide angle (calibrated to speed 0.26 m/s, 5.3 km per dive cycle) | **calibrated** to Rudnick and Cole 2011 (so equal by construction, not evidence) |
| pump share of the cycle energy (0.7), net buoyancy (4 N), surface and communication time, zero turning cost, depth-averaged 2-D currents | **assumed** (sensitivity in `results/buoyancy_sensitivity.csv`) |

The full table with the source of every number is in `docs/ASSUMPTIONS.md`.

## 4. The controllers
1. **Straight line:** nose at the goal, nominal glide.
2. **Local compensated rule:** steers against the local cross-current (needs only local information) and picks a glide from the energy weight.
3. **Dijkstra / A\* planner:** plans on a graph with the same glide options as the learners and only the coarse current map, in a time-optimal and an energy-aware version, and follows the path. This is a single planner with a coarse map, not the best a planner could do.
4. **Plain RL (PPO):** the network outputs heading change and glide angle and learns from scratch (Stable-Baselines3, tuned following Mecanna 2025; 5 seeds, 2M steps).
5. **Residual RL (hybrid):** the compensated rule proposes the action and PPO learns a small bounded correction on top (Johannink 2019). It is a hybrid, not RL from scratch.

## 5. Results (all simulation, held-out fresh maps, evaluated once)
**Legacy model (my first model), 200 test maps:** straight line 65.5%, planner 95.0%, PPO 80.4 +/- 2.7% success. RL clearly beat the naive heading but not the planner.

**Buoyancy model, fresh maps 500000-500199 (observation study)**, success rate:

| method | success |
|---|---|
| straight line | 57.5% |
| compensated rule | 54.5% |
| planner, time-optimal | 89.5% |
| planner, energy-aware | **87.5%** |
| RL with goal direction only / + local current / full observation | 56.3% / 60.8% / 64.8% |
| Plain RL (PPO), tuned, 5 seeds | **67.5%** |

- The planner beats Plain RL by 20.0 percentage points (CI -26.4 to -13.7) and uses a J ratio of 1.17 (Plain RL costs about 17% more in `J`). This holds in every study.
- **Observation study:** more local information helps (goal only 56.3% < + current 60.8% < full 64.8%), in the order Gunnarson 2021 reports, but even the full observation stays far below the planner.
- **Plain RL never learned the glide.** Its mean glide stays at 22.5-23.8 degrees at every energy weight (the middle of the action range is 23.0); the planner changes its glide by about 8 degrees. I checked why on validation maps only: there is no bug in the action path; a perfect glide is worth only 1-3% of `J` at the main weight; the glide gradient is dominated by noise (190k-360k steps would be needed per reliable sign, against updates of 2,048 steps); and a discount mismatch exists but fixing it alone did not help (0.18 degrees). Scripts are in `scripts/diagnostics/`.
- **Residual RL (hybrid)**, fresh maps 800000-800199, 11 runs of 2M steps: J ratio versus the compensated rule **0.981 / 0.987 / 0.993** at energy weights 0 / 1 / 4 (main-weight CI 0.972-1.001) and +2 to +3 points of success. So it is slightly and consistently cheaper than the rule, but it does not come close to the planner (success -32 to -36 points, J 1.14-1.23). Its dependence of the glide on the weight comes from the rule: the gap between weights is 3.6 degrees for the hybrid and 4.1 degrees for the rule alone, so the learned part contributes -0.5 degrees. "Glide learned" is therefore **no**.

Numbers live in `results/` (`e_*.csv`, `b_*.csv`, `i2_*.csv`, raw rows in `results/eval/`); `docs/MASTER_CHECK.md` traces each claim to its file.

## 6. Reproduce (CPU only)
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt && pip install -e . --no-deps
pytest -q                       # 72 tests, about 15 seconds
python run_all.py               # rebuilds all tables, figures and GIFs from the saved results (about 1 minute)
python deliverables/make_demo.py --kind plain --map 10006      # live demo GIF + MP4 -> results/figures/my_demo.*
```
`run_all.py` does not train anything and leaves the tracked result files unchanged. Training and re-evaluation are separate and slow (`scripts/*_train.py`, `scripts/*_analyze.py`; see `READABLE/HOWTOUSE.md`, which also has Windows commands, the MATLAB/Octave command and a demo walkthrough). Any parameter can be overridden with `--set a.b=value`.

## 7. Repository structure
| path | content |
|---|---|
| `src/glider_rl/` | `fields.py` currents and maps, `dynamics.py`, `energy.py` energy model, `env.py` environment, `baselines.py`, `planner.py`, `train.py`, `experiments.py`, `evaluate.py`, `plots.py`, `animate.py` |
| `configs/` | `default.yaml` (legacy model, all splits), `buoyancy.yaml` (buoyancy model) |
| `scripts/`, `scripts/diagnostics/` | training launchers and analysis per study; glide diagnosis scripts |
| `tests/` | 72 tests (fields, dynamics, energy, planner, environment, evaluation, residual) |
| `results/` | raw per-episode CSVs, summaries, figures, demo trajectories, committed models |
| `docs/` | protocol (`EVAL_PROTOCOL.md`), assumptions, status, paper notes, `MASTER_CHECK.md` |
| `literature/` | the 30-paper table, abstracts and notes |
| `READABLE/` | student documents and, in `University files/`, the final report and slides |
| `deliverables/` | build scripts for the report and slides, demo script and demo clips, and the older full-length report and deck (superseded by `READABLE/University files/`) |
| `matlab/` | small supplementary MATLAB/Octave simulation (see "Supplementary MATLAB simulation" below) |

## 8. Papers
Implemented (four): **Leonard and Graver 2001** (glide physics, energy model), **Gunnarson et al. 2021** (observation study, comparison with a global planner), **Mecanna et al. 2025** (a fair local baseline, PPO training recipe), **Johannink et al. 2019** (residual RL). Supporting sources for parameters and calibration, not implemented as methods: **Yang et al. 2022** and **Rudnick and Cole 2011**. All other papers in the table below were only read or used as related work. Details: `docs/WHAT_EACH_PAPER_DID.md`.

## 9. Limitations
- A 2-D reduced model: no depth, no vertical currents, depth-averaged flow.
- Synthetic currents, not ocean data.
- The energy parameters are partly assumed (table in section 3).
- No validation against a real glider or sea-trial data.
- One planner with a coarse current map; a better planner, or one with a finer map, would change the gap between planner and RL.
- RL results are for specific training budgets (2M steps, 3-5 seeds); more tuning or a different method could change them.

## Supplementary MATLAB simulation
A small add-on, **not part of the project's core method** (the core is the Python planning and RL work above). `matlab/` re-implements the same current-field and glider physics in about 150 lines of MATLAB/Octave: a divergence-free eddy field from a stream function, RK2 integration, and a straight-line against a current-compensated heading law. It is an independent check that the equations are implemented correctly: on the same field, the real Python code gives identical time, path length and energy proxy (36.67 h and 23.17 h), and the two trajectories agree to 0.0005 m. It leaves out RL, the planner, the buoyancy energy model and the evaluation protocol, and the eddy layout is hand-chosen, so it is an illustration, not a result. I ran it with GNU Octave 8.4.0; I did not run it in MATLAB (no licence), although it uses only core functions.

![MATLAB/Octave companion: straight-line and current-compensated paths over a synthetic eddy field](matlab/results/trajectory.png)

Run it: `cd matlab` then `octave --no-gui glider_sim.m` (or `glider_sim` in MATLAB). Details and parameter mapping: [matlab/README.md](matlab/README.md); viva questions: `READABLE/QA_AND_VIVA_PREP.md` group 18.

## 10. Authorship and further material
Developed with AI coding assistance under my direction; I ran the experiments and checked the results.

The final report and slides are in `READABLE/University files/` (submit these); the study documents are in `READABLE/`; `READABLE/HOWTOUSE.md` explains how to run and demonstrate the simulation.

## 11. References
(from `literature/papers_table.md`; links to the paper pages)

1. Model-based feedback control of autonomous underwater gliders (2001). <https://doi.org/10.1109/48.972106>
2. Optimal Matching Analysis of Net Buoyancy and Pitching Angle for Underwater Gliders (2022). <https://link.springer.com/article/10.1007/s13344-022-0062-3>
3. Energy Optimization Methodologies for Underwater Gliding Robots: A Comprehensive Review (2026). <https://ieeexplore.ieee.org/document/11618570/>
4. Recent advances in path planning for underwater gliders: A comprehensive review (2024). <https://www.sciencedirect.com/science/article/abs/pii/S0029801824005031>
5. Online Navigation Planning for Long-term Autonomous Operation of Underwater Gliders (2026). <https://arxiv.org/abs/2602.19315>
6. An Energy-Optimized Path Spatiotemporal Planning for Underwater Gliders (2025). <https://ieeexplore.ieee.org/document/11032146/>
7. Path Planning for Transoceanic Underwater Glider Based on Hybrid Reinforcement Learning Algorithm (2025). <https://ieeexplore.ieee.org/document/11026000/>
8. Reinforcement learning-based path planning for underwater gliders using ocean current forecasts (2026). <https://www.sciencedirect.com/science/article/abs/pii/S0029801826005706>
9. Sensitivity analysis and parameter optimization of energy consumption for underwater gliders (2020). <https://doi.org/10.1016/j.energy.2019.116506>
10. Energy consumption prediction method based on LSSVM-PSO model for autonomous underwater gliders (2021). <https://doi.org/10.1016/j.oceaneng.2021.108982>
11. Buoyancy engine developed for underwater gliders (2016). <https://doi.org/10.1080/01691864.2015.1102647>
12. On sampling the ocean using underwater gliders (2011). <https://doi.org/10.1029/2010jc006849>
13. Learning efficient navigation in vortical flow fields (2021). <https://doi.org/10.1038/s41467-021-27015-y>
14. A critical assessment of reinforcement learning methods for microswimmer navigation in complex flows (2025). <https://doi.org/10.1140/epje/s10189-025-00522-2>
15. Optimal navigation in two-dimensional flows: Control theory and reinforcement learning (2026). <https://doi.org/10.1103/8gbr-vp2r>
16. Sensing flow gradients is necessary for learning autonomous underwater navigation (2025). <https://doi.org/10.1038/s41467-025-58125-6>
17. Efficient navigation in vortical flows based on reinforcement learning and flow field prediction (2025). <https://www.sciencedirect.com/science/article/abs/pii/S002980182500650X>
18. Zermelo’s problem: Optimal point-to-point navigation in 2D turbulent flows using reinforcement learning (2019). <https://doi.org/10.1063/1.5120370>
19. Optimal control of point-to-point navigation in turbulent time dependent flows using reinforcement learning (2021). <https://doi.org/10.1007/978-3-030-77091-4_14>
20. Navigating Underactuated Agents by Hitchhiking Forecast Flows (2022). <https://ieeexplore.ieee.org/document/9992375/>
21. ODARRL: Obstacle- and Disturbance-Aware End-to-End Residual Reinforcement Learning for Underwater Robot Trajectory Tracking with Obstacle Avoidance (2026). <https://www.mdpi.com/2077-1312/14/16/1501>
22. Residual Reinforcement Learning for Robot Control (2019). <https://ieeexplore.ieee.org/document/8794127/>
23. Energy-Optimal Trajectory Planning for Autonomous Underwater Vehicles Using Pontryagin's Maximum Principle (2026). <https://ieeexplore.ieee.org/document/11556408/>
24. Going with the flow: a graph based approach to optimal path planning in general flows (2018). <https://link.springer.com/article/10.1007/s10514-018-9741-6>
25. Regularizing Action Policies for Smooth Control with Reinforcement Learning (2021). <https://ieeexplore.ieee.org/document/9561138/>
26. A practical guide to multi-objective reinforcement learning and planning (2022). <https://link.springer.com/article/10.1007/s10458-022-09552-y>
27. What Matters for On-Policy Deep Actor-Critic Methods? A Large-Scale Study (2021). <https://openreview.net/forum?id=nIAxjsniDzg>
28. Deep Reinforcement Learning at the Edge of the Statistical Precipice (2021). <https://proceedings.neurips.cc/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html>
29. Proximal Policy Optimization Algorithms (2017). <https://arxiv.org/abs/1707.06347>
30. Stable-Baselines3: Reliable Reinforcement Learning Implementations (2021). <https://jmlr.org/papers/v22/20-1364.html>

Licence: MIT (see `LICENSE`). How to cite: `CITATION.cff`.
