# Review of the 32 glider/AUV papers you listed (2026-11-28)

Basis: records and abstracts fetched from OpenAlex, Semantic Scholar and Springer. I did not read full texts (you have access), so numbers below are only those in abstracts. #18 (IFAC 2011) and #30 (Ocean Eng 2021 anomaly detection) had no retrievable abstract. Numbers refer to your list order.

## A. Best for energy model and real-trip numbers (sea-trial data)
| # | Paper | What the abstract says | What to extract from the full text |
|---|---|---|---|
| 23 | Sensitivity analysis and parameter optimization of energy consumption for underwater gliders, Energy 2019 | Builds an energy consumption model (ECM) and gliding range model; a field trial in the South China Sea verified the ECM. Sobol analysis of 14 parameters: gliding angle most influential on energy, then velocity, diving depth, drag coefficient. Optimised range is 11.97% above the actual sea trial at 1000 m. | The ECM equations; the parameter table; the measured energy per profile from the trial; hotel power; pump energy. Best single paper for our energy model. |
| 22 | Energy consumption prediction method based on LSSVM-PSO model for AUGs, Ocean Eng 2021 | Gliders run on primary lithium batteries whose state of charge is hard to measure, so energy forecasts are hard and missions have failed. Compares models on sea-trial data against a conventional mathematical energy model. | The sea-trial data table; what the conventional model is; error figures. |
| 27 | Buoyancy engine developed for underwater gliders, Adv. Robotics 2016 | Axial-piston pump tested in a hyperbaric chamber up to 21 MPa (equivalent to about 2100 m); oil can be drawn under pressure with the motor acting as a generator. | Pump power and energy versus pressure; efficiency; regeneration. The actual numbers for a buoyancy-pump energy model. |
| 11 | On sampling the ocean using underwater gliders, JGR 2011 (Rudnick & Cole) | A Spray glider dive to 1000 m and back took 5.6 h and covered 5.3 km, a horizontal speed of 0.26 m/s. | Real dive-cycle numbers; supports our 0.3 m/s and averaging over a cycle. |
| 31 | Vertical water velocities from underwater gliders, JAOT 2010 | A quasi-static flight model with three calibration parameters (drag coefficient, volume, hull compressibility), fitted from real data in the NW Mediterranean. | How the flight model is calibrated from data; usable to check our speed versus glide-angle model. |
| 25 | Optimum design and control of underwater gliders, 1974 | Optimum paths; energy consumption at different operating depths, compared with other propulsion. | Classic energy-versus-depth reasoning. Basics only. |
| 15, 21 | Mahmoudian et al.: analytical turning conditions (JOE 2010); efficient motion control system (Nonlinear Eng 2013) | Steady turning motion as a perturbation from straight flight; used to build energy-efficient paths. | Turn-rate and turning-cost formulas for our turn cost. |

Whether any of these datasets are public: the abstracts do not say. The sea-trial figures are probably in the papers' tables, not in a downloadable dataset.

## B. Best for the goal (time-energy trade-off, forecasts, RL)
| # | Paper | Why it helps |
|---|---|---|
| 8 | Multi-objective path planning optimization for underwater gliders, Sensors 2019 | NSGA-II over 3-D time-varying currents; produces non-dominated (Pareto) solutions. A classical Pareto baseline for our time-energy curve. |
| 13 | Real-time guidance of underwater gliders assisted by predictive ocean models, JAOT 2015 | Real deployments in Long Bay where flow often exceeds glider speed; model predictions feed path planning. Evidence for forecast-driven planning and for our "currents as fast as the glider" setting. |
| 7 | Exploiting ocean energy for improved AUV persistent presence, JMST 2019 | Evolutionary planner using current forecasts for maximum energy use and minimal time; beats a static current map in simulation. |
| 4 | Improved DDPG control of underwater gliders for energy optimization, ICUS 2020 | RL on glide parameters with an energy consumption model. The only paper in the list that combines RL, gliders and energy, but it is a short conference paper with few citations. |
| 19, 20 | Data uncertainty management in glider path planning (OCEANS 2014); Time-series prediction of depth-averaged currents (IEEE Access 2017) | Forecast fusion and current prediction: useful for the forecast-error experiments. |
| 3, 2 | AMPPO path planning and tracking for UUVs (TSMC 2021); NPDDQN with real ocean current data (TASE 2022) | PPO and DQN planners for underwater vehicles; background for the RL side. |

## C. Background, low priority
- #10 Rudnick 2004 (glider basics: Seaglider, Spray, Slocum), #16 Rudnick 2016 review, #29 State of technology 2013: good for how gliders work.
- #12 waves and currents on motion control (JMST 2019): waves reduce range; second-order for us.
- #14 rendezvous with 3-D Dubins and genetic algorithm; #9, #17 terrain-based navigation; #18 IFAC: not central.
- #5 coverage with ant colony; #28 fish acoustics; #24 fuel-cell thermal glider; #32 lake steering; #6 actor-multi-critic AUV; #1 DDQN AUV: little help for our goal (#1 is already in our earlier packs).
- #26, #30 anomaly detection on glider sensor data: possible lead to real glider telemetry, but I cannot tell if engineering variables such as battery or pump are included.

## Suggested use
1. Read #23, #22, #27 first; build the buoyancy-pump energy model from their equations and numbers, and check against the sea-trial figures they report.
2. Check #11 and #31 for speed and dive-cycle numbers.
3. Use #8 as a Pareto baseline and #13 / #7 for forecast-based planning.
4. Say in the report that the model is checked against figures published in these papers, not against our own sea trials.
