# Suggestion (version 5, 2026-11-28): 5 papers for your deep read, a glider primer, an energy-model reading list, and a gap-to-paper map

Numbers in brackets (#n) are the paper numbers in `literature_abstracts.docx` / `papers_table.md`. Gliders are the focus: 2 of the 5 picks are glider papers, the other 3 cover the other must-have topics. Version 5 swapped four energy and real-dive papers (#9 to #12) into the pack in place of four weaker ones.

## The 5 deep-read candidates

| Priority | Paper | Link | Access | Why it fits |
|---|---|---|---|---|
| 1 (glider) | **#5 Darvariu, Hawes et al. 2026**, *Online navigation planning for long-term autonomous operation of underwater gliders* (arXiv) | [arXiv](https://arxiv.org/abs/2602.19315) · [PDF](https://arxiv.org/pdf/2602.19315) | Free | Real Slocum gliders, about 3 months and 1000 km. An MCTS planner beats straight-to-goal (9.55% significant path-length cut in the field). The planner side and the real constraints a glider project should respect. |
| 2 (glider) | **#6 Jing, Gao, Liu, Li 2025**, *An energy-optimized path spatiotemporal planning for underwater gliders*, IEEE Trans. Control Systems Technology 33(6):2121-2135 | [IEEE Xplore](https://ieeexplore.ieee.org/document/11032146/) · [DOI](https://doi.org/10.1109/tcst.2025.3573585) | Paywalled: no free legal version found; needs college IEEE access | Closest published match to our design: glider energy model, A*, MPC and RL (three training strategies) on the same problem, with a range-to-energy metric (more than 51% over a non-optimised path, per the abstract). |
| 3 | **#17 Zhang, Zheng, Xu, Cai 2025**, *Efficient navigation in vortical flows based on reinforcement learning and flow field prediction*, Ocean Engineering 327:120937 | [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S002980182500650X) · [code](https://github.com/piao233/FieldNav-LASS) | Paywalled: no free legal version found; the code is public | Exactly our gap: PPO for Zermelo navigation with an agent slower than the flow, and a look-ahead state built from true or predicted flow. Chrome's reading: look-ahead raises success; optimal control is marginally faster but PPO is much cheaper to run online. |
| 4 | **#13 Gunnarson, Mandralis, Novati, Koumoutsakos, Dabiri 2021**, *Learning efficient navigation in vortical flow fields*, Nature Communications 12:7143 | [Nature](https://www.nature.com/articles/s41467-021-27015-y) · [PDF](https://www.nature.com/articles/s41467-021-27015-y.pdf) | Free | Closest method paper: fixed-speed swimmer, local sensing, RL versus optimal control; velocity sensing reached near 100% success. |
| 5 | **#14 Mecanna, Loisy, Eloy 2025**, *A critical assessment of RL methods for microswimmer navigation in complex flows*, Eur. Phys. J. E 48:58 | [DOI](https://doi.org/10.1140/epje/s10189-025-00522-2) · [arXiv PDF](https://arxiv.org/pdf/2505.05525) | Free | PPO done properly: Q-learning and A2C fail, tuned PPO matches the quasi-optimal policy. Tells us which training details to fix. |

**Swap-ins if one is hard to access:** glider-specific review #4 (Zhang et al. 2024, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0029801824005031)); RL glider planner with forecasts and sea trials #8 (Zhou et al. 2026, [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0029801826005706)); forecast-driven closed-loop planner #20 (Wiggert et al. 2022, free eScholarship PDF); energy-optimal AUV paths with time-energy trade-offs #23 (Young et al. 2026, [IEEE Xplore](https://ieeexplore.ieee.org/document/11556408/), open access).

## Glider primer: the 3 basics papers (group 1), in reading order

1. **#3** Energy Optimization Methodologies for Underwater Gliding Robots, review (IEEE TSMC 2026): [IEEE](https://ieeexplore.ieee.org/document/11618570/) (no free version found; needs college IEEE access). Start here for an overview.
2. **#1** Leonard & Graver 2001, Model-based feedback control of autonomous underwater gliders: [Princeton PDF](https://naomi.princeton.edu/wp-content/uploads/sites/744/2021/03/LeoGraJOE01.pdf) (free). The physics behind a constant-speed model.
3. **#2** Optimal matching analysis of net buoyancy and pitching angle (China Ocean Eng. 2022): [free PDF (SciEngine)](https://files.sciengine.com/pdfs/0890-5487/992BA36A998649C5AF2B6BF266784EE8.pdf). How buoyancy and pitch set range and energy.

## Energy-model reading list (new in v5): build the buoyancy-pump model from these

| # | Paper | What to take from it |
|---|---|---|
| 9 | Song et al., *Sensitivity analysis and parameter optimization of energy consumption for underwater gliders*, Energy 191:116506 ([DOI](https://doi.org/10.1016/j.energy.2019.116506)) | Energy and range model structure; parameter list; field-trial figures; glide angle and speed as the main energy levers |
| 10 | Song et al., *Energy consumption prediction method based on LSSVM-PSO model for AUGs*, Ocean Eng. 230:108982 ([DOI](https://doi.org/10.1016/j.oceaneng.2021.108982)) | Sea-trial energy data and the comparison with the conventional mathematical model |
| 11 | Asakawa et al., *Buoyancy engine developed for underwater gliders*, Adv. Robotics 30(1):41-49 ([DOI](https://doi.org/10.1080/01691864.2015.1102647)) | Pump power versus pressure, regeneration while drawing oil |
| 12 | Rudnick & Cole, *On sampling the ocean using underwater gliders*, JGR 116:C08010 ([DOI](https://doi.org/10.1029/2010jc006849)) | Real dive-cycle numbers: 1000 m and back in 5.6 h, 5.3 km, 0.26 m/s |
| 6, 2, 23 | Jing 2025; net buoyancy and pitch; Young 2026 | Gliding-power model; hotel load; time-energy trade-offs |

Access: you told me you have access to #9 to #12. I could not check whether free copies exist.

## What the build found, and which papers address it

| Build problem (from `docs/HANDOFF.md`) | Best papers | Change to try |
|---|---|---|
| RL loses to the full-knowledge planner (80% vs 95% success) because it only sees a local patch | #17 Zhang 2025, #20 Wiggert 2022, #5 Darvariu 2026, #22 Residual RL, #21 ODARRL | Add a look-ahead or coarse forecast to the observation; replan under a noisy forecast for both planner and RL; try planner heading plus a small bounded residual from PPO |
| No energy advantage; energy mostly tracks time | #9, #10, #11, #12 (energy model, new), #2, #23 Young 2026, #6 Jing 2025, #19 Buzzicotti 2021, #26 MORL guide | Replace "hotel load x time" with a model where glide angle and speed set energy per kilometre (buoyancy pump plus hotel load); then test whether a real time-energy trade-off appears; build the Pareto set with preference weights |
| PPO unstable at long budgets | #27 What Matters, #14 Mecanna, #29 PPO, #30 Stable-Baselines3 | Ablate normalisation, initial action std, GAE lambda and minibatch settings |
| Jittery steering under noisy observations | #25 Regularizing Action Policies, #21 ODARRL | Add action-smoothness penalties and noise-augmented training |
| Poor generalisation from one fixed map | #16 Jiao 2025 (egocentric sensing), #15 Parfenyev 2026 (train coarse, test full) | Egocentric observations; train on many procedurally generated maps (no dedicated paper kept in the 30; worth a follow-up search) |
| Evaluation credibility (5 seeds, paired maps) | #28 Agarwal 2021 | Interquartile mean, bootstrap intervals and performance profiles |

## Caveats
- Chrome did not copy abstracts. I fetched them myself; 3 of the 30 (Elsevier papers: #4, #8, #17) have no retrievable abstract, so their "Results" text is Chrome's reading of the page.
- Free copies: 20 of the 30. Paywalled with no free legal version found: #3, #4, #6, #7, #8, #17. Not checked for a free copy: #9 to #12 (you have access). Google Scholar and ResearchGate blocked Chrome with bot checks, so those searches were not completed.
- Extra glider review you found (not in the 30): Wang et al. 2022, *Development and Control of Underwater Gliding Robots: A Review*, IEEE/CAA J. Autom. Sinica, [ResearchGate](https://www.researchgate.net/publication/363190133_Development_and_Control_of_Underwater_Gliding_Robots_A_Review). A different paper from #3.
- The other glider papers you listed are reviewed in `glider_list_review.md`.
