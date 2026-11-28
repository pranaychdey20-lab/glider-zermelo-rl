# Novelty check: existing open-source RL glider/AUV navigation in ocean currents

Written on 2026-11-28 (updated the same day after OpenAlex/Crossref searches across publishers). The GitHub searches and README reads were done on 2026-11-17/18 in this session and **were not repeated today**; the arXiv paper checks (items marked "read") were done today. GitHub search matches names, descriptions and topics only, so "not found" means "not found by this search".

## What I searched
- GitHub repository search (API): queries such as `underwater glider reinforcement learning`, `zermelo reinforcement learning`, `navigation vortical flow reinforcement`, `double gyre reinforcement`, `auv gym environment`, `underwater gymnasium`, `microswimmer reinforcement`, `glider path planning`, `MarineGym`, `OceanPlatformControl`. README text of relevant hits read through raw.githubusercontent.com.
- arXiv searches and full-text reads for the papers below (today).
- OpenAlex and Crossref searches across publishers (IEEE, Elsevier, Springer, Wiley, Frontiers and others), restricted to 2023 onward for the recent set. Google Scholar blocks automated queries and IEEE Xplore rejects them, so I used OpenAlex/Crossref records for IEEE papers; abstracts of Elsevier papers could not be retrieved.

## Closest open-source work found
| Project | What the README/paper says | Overlap | Missing relative to your plan |
|---|---|---|---|
| [piao233/FieldNav-LASS](https://github.com/piao233/FieldNav-LASS) (code of Zhang et al., Ocean Engineering 2025, DOI in the README) | PPO + learned flow prediction for Zermelo-type navigation when the agent is slower than the flow; double-gyre and cylinder-flow environments; README table gives success rates (double gyre 69.23% base, 95.45% with true look-ahead, 94.90% with predicted). | High: PPO, double gyre, slow agent | No energy model or time-energy trade-off in the README; no classical planner baseline seen; fixed flow data files |
| [GTI-UFMG/lat2026-rl-flow](https://github.com/GTI-UFMG/lat2026-rl-flow) | "Energy-efficient navigation in unknown static flow fields": Sarsa, Q-learning, DQN, Dueling DQN, obstacles, vortex-like flow sources. | Medium-high | "Energy" is exposure to flow intensity; static flow; no PPO or planner baseline listed |
| [Kismet22/HRL-FlowNavigation-ObstacleAvoidance](https://github.com/Kismet22/HRL-FlowNavigation-ObstacleAvoidance) | Hierarchical RL in unsteady vortical flows, with an end-to-end PPO baseline. | Medium | Fluid-structure scenarios; no glider or energy-time trade-off described |
| [anandk97/rl-swimmer](https://github.com/anandk97/rl-swimmer), [lauraachoquett/microswimmer_internship](https://github.com/lauraachoquett/microswimmer_internship) | Microswimmer Gym environments / planner + RL tracker in flows. | Medium | Microscale, no energy model or glider |
| [VinamrJain/zermelo](https://github.com/VinamrJain/zermelo) | Zermelo navigation with an unknown flow field (research code). | Medium | Focus on field belief; balloon/drifter examples |
| [MariusWiggert/OceanPlatformControl](https://github.com/MariusWiggert/OceanPlatformControl) | Code from work on low-power ocean platforms riding forecast currents (reachability/dynamic programming; README showed setup only). | Medium | Not RL |
| [Marine-RL/MarineGym](https://github.com/Marine-RL/MarineGym), [OceanGPT/OceanGym](https://github.com/OceanGPT/OceanGym), [narcispr/gym_auv](https://github.com/narcispr/gym_auv), [gokulp01/bluerov2_gym](https://github.com/gokulp01/bluerov2_gym) | AUV/ROV control, docking and perception environments, some with currents as disturbance. | Low | Not long-range, current-exploiting, energy-aware routing |
| [YogangSingh/2D-Simulations-Underwater-Glider-Motion](https://github.com/YogangSingh/2D-Simulations-Underwater-Glider-Motion), [Bhaswanth-A/AUG-Simulator](https://github.com/Bhaswanth-A/AUG-Simulator) | Glider dynamics simulators, no RL routing. | Low | No RL, no current-aware routing |

## Papers (no public code found) that overlap on ideas
- Khalasi, Gadhvi & Manjanna: [arXiv 2512.06912](https://arxiv.org/abs/2512.06912) (read today): SAC, local velocity, energy savings of 30 to 50 percent claimed, surface vehicle, preprint.
- Braghin et al.: [arXiv 2607.13553](https://arxiv.org/abs/2607.13553) (read today): TD3 in a chaotic double gyre, observation strategies, energy efficiency.
- Buzzicotti et al.: [arXiv 2103.00329](https://arxiv.org/abs/2103.00329) (read today): RL with a time-vs-engine-off objective.
- Darvariu et al.: [arXiv 2602.19315](https://arxiv.org/abs/2602.19315) (read today): real-glider MCTS planner versus straight-to-goal.
- **Published glider RL / energy-planning papers (no public code found by my searches):**
  - Jing et al. 2025, IEEE TCST ([DOI](https://doi.org/10.1109/tcst.2025.3573585)): energy-optimised glider paths, comparing A*, MPC and RL; more than 51% better range-to-energy than a non-optimised path (abstract).
  - Li et al. 2025, IEEE IoT Journal ([DOI](https://doi.org/10.1109/jiot.2025.3576911)): Dijkstra plus Q-learning for transoceanic gliders using ocean-forecast currents.
  - Jiang et al. 2024, Ships and Offshore Structures ([DOI](https://doi.org/10.1080/17445302.2024.2335445)): deep-RL 3-D glider planning that uses currents.
  - Zhou et al. 2026, Ocean Engineering 353:124736 ([ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0029801826005706)): Soft Actor-Critic with ocean-current forecasts, a glider-dynamics simulator and sea trials (Chrome's reading of the page; I could not read the abstract).
  - Chen et al. 2026, Ocean Engineering 354:124997 ([ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0029801826008310)): constrained PPO (augmented Lagrangian) for 3-D glider planning, with a reported 106-hour sea trial (Chrome's reading).
  - Zhang et al. 2025, Ocean Engineering 327:120937 ([ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S002980182500650X)): PPO with a look-ahead state for Zermelo navigation; public code at piao233/FieldNav-LASS.
  - Young et al. 2026, IEEE JOE 51(3):1747-1766 ([IEEE Xplore](https://ieeexplore.ieee.org/document/11556408/)): energy-optimal AUV paths by Pontryagin's principle in known flows, with time-energy trade-offs and over 20% predicted savings versus a straight line on one transit (Chrome's reading). Not RL, but it shows the straight-line-versus-energy-optimal comparison is already published for AUVs.
  - Earlier glider DRL: Lan et al. 2022 ([DOI](https://doi.org/10.1016/j.oceaneng.2022.112226)) and 2024 ([DOI](https://doi.org/10.1016/j.oceaneng.2024.117501)), Liu et al. 2025 ([DOI](https://doi.org/10.1016/j.oceaneng.2025.121804)), all in Ocean Engineering; not among the 30.
  Their code was not found by my searches, and I could not read most of these in full, so any overlap with our design may be larger than the abstracts suggest.

## Verdict
**Cannot honestly claim:** first RL for underwater-glider path planning (several published papers exist); first energy-aware glider planning that compares A*, MPC and RL (Jing et al. 2025); first RL solution of the Zermelo problem; first PPO in a double gyre; first energy-aware RL navigation in flows. Existing papers and code cover each of these in part.

**Can claim, if the build delivers it:** an open, CPU-reproducible benchmark for energy-aware glider-scale navigation in procedurally generated currents that compares PPO with straight-line and with time-optimal and energy-aware A*/Dijkstra planners on identical held-out maps, with a time-versus-energy sweep, multiple training seeds and bootstrap confidence intervals, plus a held-out double-gyre test.

Suggested wording: *"I did not find a public repository that combines glider-scale parameters, an explicit vehicle energy model with a time-energy sweep, energy-aware classical planner baselines on paired maps, and multi-seed confidence intervals."* Do not say "first". The claim is about the combination and the evaluation rigour, not a new algorithm, and the energy model is an assumption (real glider energy is dominated by buoyancy pumping and hotel load). Check IEEE and Google Scholar yourself for the glider DRL papers before presenting.
