# The papers: all 30, and the four I implemented

This file has two parts.

- **Part A** lists all 30 papers from my literature list (`literature/papers.csv`) with the full citation, a link, the abstract and a short note on why it matters for this project.
- **Part B** goes deeper into the four papers whose ideas actually became code and experiments here: Leonard & Graver 2001, Gunnarson et al. 2021, Mecanna et al. 2025 and Johannink et al. 2019. For each: what the paper did, the key idea, what I implemented and how, what to read and what to skip, and sentences I can say in a viva.

For the whole story of the project and the maths, read `LEARN_THE_PROJECT.md`. For likely questions, read `QA_AND_VIVA_PREP.md`.

## How honest this file is

- **Abstracts.** 27 of the 30 abstracts were retrieved from public indexes (OpenAlex, Semantic Scholar, Crossref, arXiv, Springer, JMLR) and are stored in `literature/literature_abstracts.docx`. Here they are copied **verbatim** from that file (I checked every one word for word against the .docx), with the original source named. For three Elsevier papers (#4, #8, #17) no abstract could be retrieved: these say **NOT RETRIEVED** and give a plain summary from the publisher's page record instead, which is not the authors' wording.
- **"In plain words" summaries are my own wording**, written from the abstract and the page record. They come from a full-text reading only for the papers marked as read in the parts used (#1, #2, #13, #14, #22).
- **Reading status, in one line:** I read the abstracts of all 30; I read four papers in the parts I used (Leonard & Graver, Gunnarson, Mecanna, and Johannink for the idea) and Yang 2022 in the parts used for the energy model. Every other paper I know only through its abstract or record page. I also read one paper outside the list in full (Braghin et al. 2026, arXiv 2607.13553), used only as context.
- Citation counts and access notes were recorded on 28 Nov 2026 and will change.

## Status of every paper (summary)

| Status | Papers |
|---|---|
| **Implemented** (an idea became code and an experiment) | #1 Leonard & Graver 2001 (glide physics, energy model), #13 Gunnarson et al. 2021 (observation study, planner comparison), #14 Mecanna et al. 2025 (PPO recipe, fair local baseline), #22 Johannink et al. 2019 (residual RL) |
| **Supporting source** (numbers or structure for the energy model; not a method) | #2 Yang et al. 2022 (cycle-energy structure, pitch limits, hotel load, calibration figure), #12 Rudnick & Cole 2011 (Spray speed and dive numbers, from the abstract) |
| **Considered, not applied** | #26 Hayes et al. 2022 (multi-objective RL): it was gated on a pre-registered "glide learned" test, which failed |
| **Found, not implemented** | #17 Zhang et al. 2025 (PPO with a look-ahead state): paper paywalled; I found its public code and started my own look-ahead trial on a side branch, but no run finished and nothing was evaluated |
| **Read as abstract / record only** (context and related work) | every other paper |

The five groups below are the groups of the original list: 1 = how gliders work, 2 = glider path planning, energy and RL, 3 = RL navigation in flows and Zermelo problems, 4 = papers chosen to close gaps the build found, 5 = RL tools.

---

# Part A. All 30 papers

### 1. Basics of how underwater gliders work (3 papers)

#### 1. Model-based feedback control of autonomous underwater gliders (Leonard 2001)  
*Status: IMPLEMENTED*

- **Citation:** N.E. Leonard, J.G. Graver (2001). Model-based feedback control of autonomous underwater gliders. IEEE Journal of Oceanic Engineering 26(4), 633-645 (2001). DOI: 10.1109/48.972106.
- **Link:** <https://doi.org/10.1109/48.972106> (free copy: <https://naomi.princeton.edu/wp-content/uploads/sites/744/2021/03/LeoGraJOE01.pdf>)
- **Access:** Free: author copy at Princeton (published version; PDF checked by me, 13 pages)
- **How I read it:** **Read in the parts used** (PDF checked; steady-glide equations, Table II reproduced in code). Implemented.
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: OpenAlex):

> We describe the development of feedback control for autonomous underwater gliders. Feedback is introduced to make the glider motion robust to disturbances and uncertainty. Our focus is on buoyancy-propelled, fixed-wing gliders with attitude controlled by means of active internal mass redistribution. We derive a nonlinear dynamic model of a nominal glider complete with hydrodynamic forces and coupling between the vehicle and the movable internal mass. We use this model to study stability and controllability of glide paths and to derive feedback control laws. For our analysis, we restrict to motion in the vertical plane and consider linear control laws. For illustration, we apply our methodology to a model of our own laboratory-scale underwater glider.

- **In plain words:** Leonard and Graver build a physics model of a glider that dives and climbs by changing its buoyancy while a small mass moves inside the hull to tilt it. They work in the vertical plane only and include lift and drag on the body and wings. They find the steady glides the vehicle can hold, show that these can be controlled, and design a simple feedback controller, illustrated on their laboratory glider ROGUE. The most useful result for us is the force balance that links glide angle, angle of attack and speed: each glide angle has one speed. This is why a glider's speed is nearly constant and why a steeper glide goes faster horizontally.
- **Relevance to this project:** Source of the glide polar and the force balance (eqs. 39-42, Table II) behind `energy.py`; justifies a constant-speed model per glide setting; shows what a 2-D kinematic model leaves out (dynamics, vertical plane). *Limitation:* Vertical plane only; no horizontal routing or currents.

#### 2. Optimal Matching Analysis of Net Buoyancy and Pitching Angle for Underwater Gliders (Yang 2022)  
*Status: SUPPORTING SOURCE*

- **Citation:** Ming Yang, Yan Liang, Yan-hui Wang, Shao-qiong Yang (2022). Optimal Matching Analysis of Net Buoyancy and Pitching Angle for Underwater Gliders. China Ocean Engineering 36(5): 697-706. DOI: 10.1007/s13344-022-0062-3.
- **Link:** <https://link.springer.com/article/10.1007/s13344-022-0062-3> (free copy: <https://files.sciengine.com/pdfs/0890-5487/992BA36A998649C5AF2B6BF266784EE8.pdf>)
- **Access:** Free: open-access PDF on SciEngine (published version; PDF checked by me, 10 pages)
- **How I read it:** **Read in the parts used** for the energy model (structure, pitch limits, Petrel-L numbers, Fig. 10a). Supporting; not fully read.
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: Semantic Scholar / publisher page):

> Control parameter optimization is an efficient way to improve the endurance of underwater gliders (UGs), which influences their gliding efficiency and energy consumption. This paper analyzes the optimal matching between the net buoyancy and the pitching angle and proposes a segmented control strategy of Petrel-L. The optimization of this strategy is established based on the gliding range model of UG, which is solved based on the approximate model, and the variations of the optimal control parameters with the hotel load are obtained. The optimization results indicate that the segmented control strategy can significantly increase the gliding range when the optimal matching between the net buoyancy and the pitching angle is reached, and the increase rate is influenced by the hotel load. The gliding range of the underwater glider can be increased by 10.47% at a hotel load of 0.5 W. The optimal matching analysis adopted in this study can be applied to other UGs to realize endurance improvement.

- **In plain words:** Yang and colleagues study how a glider's net buoyancy and its pitch angle together decide how far it can glide on a battery. They build a gliding-range model for the Petrel-L glider and show that choosing the buoyancy and the pitch together (a segmented control strategy) gives a longer range. The best settings depend on the hotel load, the constant power drawn by electronics. At a hotel load of 0.5 W the range grows by 10.47 percent (from the abstract). The paper shows that glider energy is more than time: it depends on how the glider is flown.
- **Relevance to this project:** Gives the cycle-energy structure (hotel x time + fixed + pump), the pitch limits that set our glide range (18.9 to 27.2 deg), the hotel-load range 0.5 to 3.5 W, the Petrel-L numbers used as an independent check, and the Fig. 10a data used to calibrate the non-hotel energy. *Limitation:* Range optimisation, not path planning.

#### 3. Energy Optimization Methodologies for Underwater Gliding Robots: A Comprehensive Review (Jing 2026)  
*Status: read as abstract / record only*

- **Citation:** Anyan Jing, Hui Zhang, Chenguang Yang, Yexin Fan, Jian Gao, Yaonan Wang (2026). Energy Optimization Methodologies for Underwater Gliding Robots: A Comprehensive Review. IEEE Transactions on Systems, Man, and Cybernetics: Systems 56(11): 6177-6189. DOI: 10.1109/TSMC.2026.3712142.
- **Link:** <https://ieeexplore.ieee.org/document/11618570/>
- **Access:** Paywalled: no free legal version found by a browser search (Unpaywall, Scholar, ResearchGate, web); needs IEEE access via your college
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: OpenAlex):

> Energy limitation remains the primary bottleneck restricting the operational longevity of underwater gliding robots. This article proposes a holistic “Design-Control-Mission” coupled optimization framework to systematically synthesize energy optimization methodologies. We review advancements across three critical dimensions: Design-Level, covering hydrodynamic shape optimization and energy harvesting; control-level, evolving from classical robust control to sparsity-induced strategies and deep reinforcement learning; and mission-level, shifting toward flow-aware and information-driven path planning. Furthermore, quantitative benchmarks are analyzed. Finally, emerging paradigms, such as multidisciplinary design optimization and energy-balanced swarms, are identified as the future frontier, guiding the development of next-generation cognitive ocean agents.

- **In plain words:** This is a review of how to save energy in underwater gliding robots. It organises the field into design (hull shape, energy harvesting), control (from classical robust control to deep reinforcement learning) and mission level (flow-aware and information-driven path planning). It also analyses quantitative benchmarks and names open problems such as energy-balanced swarms. For a student it is a map of where this project sits: mission-level routing with a learned controller. It is paywalled, so only the abstract was available.
- **Relevance to this project:** Context: places the project at the mission level of the energy hierarchy and points to flow-aware planning and deep RL as the trend. Not used for numbers. *Limitation:* Broad scope, so planning is only one of three levels.

### 2. Glider path planning, energy and RL

#### 4. Recent advances in path planning for underwater gliders: A comprehensive review (Zhang 2024)  
*Status: read as abstract / record only*

- **Citation:** Runfeng Zhang, Bing He, Yanhui Wang, Wei Ma, Shaoqiong Yang (2024). Recent advances in path planning for underwater gliders: A comprehensive review. Ocean Engineering 299: 117166. DOI: 10.1016/j.oceaneng.2024.117166.
- **Link:** <https://www.sciencedirect.com/science/article/abs/pii/S0029801824005031>
- **Access:** Paywalled: no free legal version found by a browser search (Unpaywall, Scholar, ResearchGate, web); needs Elsevier (ScienceDirect) access via your college
- **How I read it:** abstract / page record only
- **Abstract: NOT RETRIEVED** (the publisher blocked automated retrieval). Plain summary from the publisher's page record, not the authors' words:

> Reviews recent glider path-planning work and groups the algorithms into three classes. It further separates studies by whether an ocean-current field is considered and by local versus global planning, then discusses key technologies and open directions.

- **In plain words:** This is a review of recent path-planning work for underwater gliders. From the page record, it groups planning algorithms into three classes and separates the studies by whether an ocean-current field is used and whether planning is local or global. It then discusses key technologies and open directions. It was not available to read beyond the record, so it is only used as a way to see which baselines are standard. It supports the choice of a graph-search planner as the classical baseline.
- **Relevance to this project:** Context for the choice of baselines; records that glide path planning is usually split by whether currents are used and by local versus global planning. Not used for numbers. *Limitation:* The abstract gives no quantitative comparison between algorithm classes.

#### 5. Online Navigation Planning for Long-term Autonomous Operation of Underwater Gliders (Darvariu 2026)  
*Status: read as abstract / record only*

- **Citation:** Victor-Alexandru Darvariu, Charlotte Z. Reed, Jan Stratmann, Bruno Lacerda, Benjamin Allsup, Stephen Woodward, Elizabeth Siddle, Trishna Saeharaseelan, Owain Jones, Dan Jones, Tobias Ferreira, Chloe Baker, Kevin Chaplin, James Kirk, Ashley Iceton-Morris, Ryan D. Patmore, Jeff Polton, Charlotte Williams, Christopher D. J. Auckland, Rob A. Hall, Alexandra Kokkinaki, Alvaro Lorenzo Lopez, Justin J. H. Buck, Nick Hawes (2026). Online Navigation Planning for Long-term Autonomous Operation of Underwater Gliders. arXiv preprint (v2, April 2026).
- **Link:** <https://arxiv.org/abs/2602.19315> (free copy: <https://arxiv.org/pdf/2602.19315>)
- **Access:** Free (arXiv)
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: arXiv page):

> Underwater glider robots have become indispensable for ocean sampling, yet fully autonomous long-term operation remains rare in practice. Although stakeholders are calling for tools to manage increasingly large fleets of gliders, existing methods have seen limited adoption due to their inability to account for environmental uncertainty and operational constraints. In this work, we demonstrate that uncertainty-aware online navigation planning can be deployed in real-world glider missions at scale. We formulate the problem as a stochastic shortest-path Markov Decision Process and propose a sample-based online planner based on Monte Carlo Tree Search. Samples are generated by a physics-informed simulator calibrated on real-world glider data that captures uncertain execution of controls and ocean current forecasts while remaining computationally tractable. Our methodology is integrated into an autonomous system for Slocum gliders that performs closed-loop replanning at each surfacing. The system was validated in two North Sea deployments totalling approximately 3 months and 1000 km, representing the longest fully autonomous glider campaigns in the literature to date. Results demonstrate improvements of up to 9.88% in dive duration and 16.51% in path length compared to standard straight-to-goal navigation, including a statistically significant path length reduction of 9.55% in a field deployment.

- **In plain words:** Darvariu and colleagues built an online planner for real Slocum gliders in the North Sea. They treat navigation as a stochastic shortest-path problem and plan with Monte Carlo Tree Search, using a simulator calibrated on real glider data that includes uncertain execution and uncertain current forecasts. The system replans at every surfacing and ran in two deployments of about 3 months and 1000 km. Against straight-to-goal navigation it cut dive duration by up to 9.88 percent and path length by up to 16.51 percent, with a significant 9.55 percent path-length cut in the field (abstract). It shows that a planner, not a learned policy, already beats straight-line steering on real gliders.
- **Relevance to this project:** Defines the real-world baseline (straight-to-goal) and shows a planner beating it on real gliders; the stochastic shortest-path framing and calibrated simulator are ideas for future work (uncertain currents). *Limitation:* A planner, not a learned policy; North Sea specific.

#### 6. An Energy-Optimized Path Spatiotemporal Planning for Underwater Gliders (Jing 2025)  
*Status: read as abstract / record only*

- **Citation:** Anyan Jing, Jian Gao, Chengguo Liu, Longnan Li, Chenguang Yang (2025). An Energy-Optimized Path Spatiotemporal Planning for Underwater Gliders. IEEE Transactions on Control Systems Technology 33(6): 2121-2135. DOI: 10.1109/TCST.2025.3573585.
- **Link:** <https://ieeexplore.ieee.org/document/11032146/>
- **Access:** Paywalled: no free legal version found by a browser search (Unpaywall, Scholar, ResearchGate, web); needs IEEE access via your college
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: OpenAlex):

> In this article, a new spatiotemporal optimization method is proposed for a new underwater glider (UG) energy-optimized path-planning problem, with the objective of planning a UG to glide on the path with the largest range-to-energy ratio. The shear current velocity in profiles is treated as spatiotemporal sequence variables and modeled based on the windowed sparse online noisy input Gaussian process (GP). To design the objective function, the UG single-profile gliding power is modeled. The A* algorithm, the model predictive control (MPC) algorithm, and reinforcement learning (RL) algorithms based on three training strategies (offline learning, incremental learning, and deep learning) are designed to solve the proposed problem. The real data-based ocean current models and hardware-in-the-loop (HIL) simulations are applied to compare the results of the algorithms. It is shown that the proposed method can effectively improve the range-to-energy ratio of the UG. Specifically, the cumulative range-to-energy ratio within 100 half-zigzag profiles is improved by more than 51% over the nonoptimized path. In addition, the robustness performance of the five algorithms is good considering the prediction error of the ocean current model.

- **In plain words:** Jing and colleagues plan glider paths that maximise range per unit of energy. They model the shear current in each profile with a Gaussian process and model the power of a single profile, then solve the planning problem with A*, model predictive control and reinforcement learning with three training strategies. They test with real-data current models and hardware-in-the-loop simulation. The range-to-energy ratio over 100 half-zigzag profiles improves by more than 51 percent over a non-optimised path (abstract). It is the closest published match to this project, with the caveat that the headline gain is against a path that was not optimised.
- **Relevance to this project:** Closest published design to ours (A*, MPC and RL on glider energy). Motivates an energy-to-range metric and the comparison of a planner with RL; not reproduced. *Limitation:* The headline gain is against a non-optimised path.

#### 7. Path Planning for Transoceanic Underwater Glider Based on Hybrid Reinforcement Learning Algorithm (Li 2025)  
*Status: read as abstract / record only*

- **Citation:** Xiaolong Li, Runfeng Zhang, Jutao Wang, Bing He (2025). Path Planning for Transoceanic Underwater Glider Based on Hybrid Reinforcement Learning Algorithm. IEEE Internet of Things Journal 12(15): 32271-32282. DOI: 10.1109/JIOT.2025.3576911.
- **Link:** <https://ieeexplore.ieee.org/document/11026000/>
- **Access:** Paywalled: no free legal version found by a browser search (Unpaywall, Scholar, ResearchGate, web); needs IEEE access via your college
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: OpenAlex):

> Underwater gliders (UGs) represent a class of autonomous underwater vehicles renowned for their extended operational endurance, capable of traversing thousands of kilometers. As the primary environmental factor influencing UG navigation, ocean currents profoundly affect path planning strategies, with temporal variability exhibiting significant regional disparities across marine domains. This study introduces a hybrid path-planning methodology for transoceanic UGs, synergizing classical algorithms with reinforcement learning techniques. The framework initiates by constructing a transoceanic current model through integration of multi-temporal hydrodynamic data from the Global Ocean Physics Analysis and Forecast system. Subsequently, the Dijkstra algorithm generates initial trajectory planning within a static current field derived from long-term averaged flow patterns. Leveraging these preliminary waypoints, a Q-learning algorithm performs segmented trajectory optimization using real-time current data. The refined path undergoes final processing through a smoothing algorithm to yield navigable routes compatible with UG operational constraints. Accompanying this methodology, a dedicated software platform, underwater glider path planning platform (UGPPP), facilitates path planning and performance evaluation. Validation through case studies in the South China Sea, Western Pacific, and transoceanic regions demonstrates the proposed method’s superior overall performance compared to benchmark approaches, achieving a 35.946% hydrodynamic energy utilization rate. This systematic approach establishes a foundational framework for optimizing long-range marine vehicle navigation in dynamic oceanic environments.

- **In plain words:** Li and colleagues plan routes for transoceanic gliders by combining a classical and a learning method. Dijkstra gives a first route on long-term-average currents, then Q-learning refines segments using real-time current data, and a smoothing step makes the route flyable. The current model comes from the Global Ocean Physics Analysis and Forecast system. Case studies in the South China Sea, the Western Pacific and across oceans report better overall performance than the benchmarks, with a 35.946 percent hydrodynamic energy utilisation rate (abstract). It shows that a planner plus RL hybrid is a known idea at ocean scale.
- **Relevance to this project:** Example of a planner plus RL hybrid for gliders (Dijkstra then Q-learning); supports the hybrid idea behind our residual RL; Copernicus-type data are a future-work source. *Limitation:* Tabular Q-learning refinement tied to a Dijkstra prior; long-range scale.

#### 8. Reinforcement learning-based path planning for underwater gliders using ocean current forecasts (Zhou 2026)  
*Status: read as abstract / record only*

- **Citation:** Yatao Zhou, Yang Li, Rongshun Juan, Tianshu Wang, Zezhong Li, Shoufu Liu, Wei Ma, Zhongke Gao (2026). Reinforcement learning-based path planning for underwater gliders using ocean current forecasts. Ocean Engineering 353: 124736. DOI: 10.1016/j.oceaneng.2026.124736.
- **Link:** <https://www.sciencedirect.com/science/article/abs/pii/S0029801826005706>
- **Access:** Paywalled: no free legal version found by a browser search (Unpaywall, Scholar, ResearchGate, web); needs Elsevier (ScienceDirect) access via your college
- **How I read it:** abstract / page record only
- **Abstract: NOT RETRIEVED** (the publisher blocked automated retrieval). Plain summary from the publisher's page record, not the authors' words:

> Combines a Soft Actor-Critic variant (added squeeze-and-excitation features and learning-rate decay) with ocean-current forecasts in a lightweight simulator that includes glider dynamics. Simulations and sea trials are reported to show better task completion, safety, efficiency and generalisation.

- **In plain words:** Zhou and colleagues train a reinforcement-learning glider planner that uses ocean-current forecasts. From the page record, they use a Soft Actor-Critic variant with added squeeze-and-excitation features and learning-rate decay, inside a lightweight simulator that includes glider dynamics. They report simulations and sea trials showing better task completion, safety, efficiency and generalisation. I could not retrieve the abstract, so I cannot give numbers. It shows that RL glider planning with forecasts is already being tried at sea.
- **Relevance to this project:** Shows RL glider planning with forecasts and a glider simulator is a current research line; a pointer for the forecast-input extension we did not do. *Limitation:* The abstract reports no numerical margins.

#### 9. Sensitivity analysis and parameter optimization of energy consumption for underwater gliders (Song 2020)  
*Status: read as abstract / record only*

- **Citation:** Yang Song, Yanhui Wang, Shaoqiong Yang, Shuxin Wang, Ming Yang (2020). Sensitivity analysis and parameter optimization of energy consumption for underwater gliders. Energy 191, 116506 (2020). DOI: 10.1016/j.energy.2019.116506.
- **Link:** <https://doi.org/10.1016/j.energy.2019.116506>
- **Access:** Not checked for a free copy; you reported you have access to this paper through your college
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: Semantic Scholar / OpenAlex):

> Most underwater gliders (UGs) operate on battery power, making energy a decisive factor for their duration and gliding range. Therefore, low power consumption technology is of great significance for enhancing the performance of UGs. In this paper, an accurate energy consumption model (ECM) and a gliding range model (GRM) of UGs are established. A field trial was conducted in the South China Sea to verify the accuracy of the ECM. To quantify the impact of different parameters on the ECM and GRM, the first-order and total sensitivity indexes of fourteen parameters are calculated through the Sobol sensitivity analysis method. The results indicate that gliding angle is the most influencing parameter on ECM, followed by velocity, diving depth, and drag coefficient KD0. For the GRM, the order is diving depth, velocity, KD0 and gliding angle. Based on a prototype UG, several simulations are performed to determine the optimal parameters leading to the maximum profile number and gliding range. The results demonstrate that with the same average diving depth of 1000 m, the optimal gliding range can increase by 11.97% compared with the gliding range in the actual sea trial.

- **In plain words:** Song and colleagues build an energy consumption model and a gliding range model for underwater gliders and check the energy model in a field trial in the South China Sea. They use a Sobol sensitivity analysis on fourteen parameters and find the glide angle is the most influential for energy, then velocity, diving depth and a drag coefficient. Optimising the parameters in simulation raises the gliding range by 11.97 percent over the actual sea trial at 1000 m average depth (abstract). It is the best source for rebuilding a glider energy model, and it says that glide angle is a real energy lever. It is paywalled and was not read; its equations are listed in `docs/NEEDS_FROM_USER.md` as a missing source.
- **Relevance to this project:** Would be the best source for the energy-model equations and parameters; the abstract's sensitivity ranking (glide angle first) supports using glide angle as a second action. Listed as missing in `docs/NEEDS_FROM_USER.md`. *Limitation:* One prototype glider; the abstract gives no energy-per-profile figures, so the equations and tables must be read in the full text.

#### 10. Energy consumption prediction method based on LSSVM-PSO model for autonomous underwater gliders (Song 2021)  
*Status: read as abstract / record only*

- **Citation:** Yang Song, Xudong Xie, Yanhui Wang, Shaoqiong Yang, Wei Ma, Peng Wang (2021). Energy consumption prediction method based on LSSVM-PSO model for autonomous underwater gliders. Ocean Engineering 230, 108982 (2021). DOI: 10.1016/j.oceaneng.2021.108982.
- **Link:** <https://doi.org/10.1016/j.oceaneng.2021.108982>
- **Access:** Not checked for a free copy; you reported you have access to this paper through your college
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: Semantic Scholar / OpenAlex):

> Currently, most autonomous underwater gliders (AUGs) operate on primary lithium batteries. As the state of charge of a primary lithium battery and the influence of marine environment on the glider are difficult to measure, it is hard to forecast the energy consumption of a glider accurately, which has caused the failure of many glider missions. For the purpose of safely deploying the AUG mission and effectively optimizing the motion parameters to increase the endurance, it is very important to make an accurate energy consumption prediction model of the AUG. In this paper, a novel model based on the least squares support vector machine (LSSVM) and particle swarm optimization (PSO) algorithm, namely the LSSVM-PSO model, is proposed to forecast the energy consumption of the AUG. Considering that the kernel function and the LSSVM related parameters have a great influence on the performance of the prediction model, several LSSVM models based on different kernel functions for energy consumption prediction are established, and the parameters are optimized by the PSO algorithm. The performance of LSSVM-PSO models with different kernel functions are compared based on the sea trial data. The results indicate that the LSSVM-PSO model with a radial basis kernel function has a higher accuracy than other models for energy consumption prediction. Moreover, the performance of the LSSVM-PSO model trained by different sample sizes and that of the conventional mathematical energy consumption prediction model are compared. The results demonstrate that the LSSVM-PSO model is superior with a large enough training sample size.

- **In plain words:** Song and colleagues predict a glider's energy use with a machine-learning model (least-squares support vector machine tuned by particle swarm optimisation) trained on sea-trial data. They motivate it by the fact that gliders mostly use primary lithium batteries whose charge is hard to measure, so energy forecasts are hard and some missions have failed. The radial-basis-function version is the most accurate, and it beats a conventional mathematical energy model when the training set is large enough (abstract). It is evidence that physics-only energy models are imperfect. It is paywalled and was not read.
- **Relevance to this project:** Supports the limitation statement that glider energy is hard to model and that a physics model is an approximation; sea-trial data would be the right validation, which we do not have. *Limitation:* Prediction for one glider type; the abstract does not say whether the data are public; it does not plan paths.

#### 11. Buoyancy engine developed for underwater gliders (Asakawa 2016)  
*Status: read as abstract / record only*

- **Citation:** Kenichi Asakawa, Kensuke Watari, Hidetoshi Ohuchi, Masahiko Nakamura, Tadahiro Hyakudome, Yasuhisa Ishihara (2016). Buoyancy engine developed for underwater gliders. Advanced Robotics 30(1), 41-49 (2016). DOI: 10.1080/01691864.2015.1102647.
- **Link:** <https://doi.org/10.1080/01691864.2015.1102647>
- **Access:** Not checked for a free copy; you reported you have access to this paper through your college
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: Semantic Scholar / OpenAlex):

> A buoyancy engine with a swashplate-type axial piston pump was developed. Its oil extrusion and drawing properties under high hydraulic pressure were evaluated. This buoyancy engine is now installed in an underwater glider that will achieve long-term monitoring of ocean environments up to 2100 m depth in a designated area with lower operational costs. This bidirectionally functioning pump can control the amount of oil in extrusion and draw operations. When drawing oil under high pressure, the hydraulic pump and the electric motor, respectively, act as a hydraulic motor and an electric generator. The generated electric power is absorbed by a damping resistor. The oil-drawing and extrusion properties were measured using a large hyperbaric chamber that is able to produce an almost identical environment to that of actual operations. Results confirmed stable oil extrusion operations up to 21 MPa. Regarding oil-drawing properties, although it was measured only up to 10 MPa in the hyperbaric chamber, it can be inferred that the system can draw the oil and can control the buoyancy precisely up to 21 MPa by replacing the two-way ball valve with an electromagnetic latching solenoid valve.

- **In plain words:** Asakawa and colleagues developed a buoyancy engine, the pump that changes a glider's buoyancy, using a swashplate axial-piston pump. They tested it in a hyperbaric chamber: oil could be pushed out stably up to 21 MPa, and drawn in up to 10 MPa, with the motor acting as a generator while drawing under pressure. They infer the system works up to 21 MPa, which corresponds to about 2100 m depth (abstract). The paper shows that pump energy depends on pressure and that some energy can be regenerated. It was not read; our pump energy is a simple assumption (2 B d / eta).
- **Relevance to this project:** Explains why pump energy depends on pressure and why regeneration exists; our 'oil intake at the surface is free' and linear pump-energy assumptions are simplifications of this. *Limitation:* Hardware paper for one vehicle (2100 m class); the abstract gives no power numbers, so read the full text.

#### 12. On sampling the ocean using underwater gliders (Rudnick 2011)  
*Status: SUPPORTING SOURCE*

- **Citation:** Daniel L. Rudnick, Sylvia T. Cole (2011). On sampling the ocean using underwater gliders. Journal of Geophysical Research 116(C8), C08010 (2011). DOI: 10.1029/2010jc006849.
- **Link:** <https://doi.org/10.1029/2010jc006849>
- **Access:** Not checked for a free copy; you reported you have access to this paper through your college
- **How I read it:** **Abstract only** (paywalled). The abstract's numbers (5.6 h, 5.3 km, 0.26 m/s) calibrate the glide model.
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: Semantic Scholar / OpenAlex):

> [1] The sampling characteristics of an underwater glider are addressed through comparison with contemporaneous measurements from a ship survey using a towed vehicle. The comparison uses the underwater glider Spray and the towed vehicle SeaSoar north of Hawaii along 158°W between 22.75°N and 34.5°N. A Spray dive from the surface to 1000 m and back took 5.6 h and covered 5.3 km, resulting in a horizontal speed of 0.26 m s−1. SeaSoar undulated between the surface and 400 m, completing a cycle in 11 min while covering 2.6 km, for a speed of 3.9 m s−1. Adjacent profiles of temperature and salinity are compared between the two platforms to prove that each is accurate. Spray and SeaSoar data are compared through sections, isopycnal spatial series, and wave number spectra. The relative slowness of the glider results in the projection of high-frequency oceanic variability, such as internal waves, onto spatial structure. The projection is caused by Doppler smearing because of finite speed and aliasing due to discrete sampling. The projected variability is apparent in properties measured on depth surfaces or in isopycnal depth. No projected variability is seen in observations of properties on constant density surfaces because internal waves are intrinsically filtered. Wave number spectra suggest that projected variability affects properties at constant depth at wavelengths shorter than 30 km. These results imply that isobaric quantities, like geostrophic shear, are valid at wavelengths longer than 30 km, while isopycnal quantities, like spice, may be analyzed for scales as small as a glider measures.

- **In plain words:** Rudnick and Cole compare a Spray glider with a ship-towed vehicle (SeaSoar) along a line north of Hawaii. A Spray dive from the surface to 1000 m and back took 5.6 h and covered 5.3 km, a horizontal speed of 0.26 m/s, while SeaSoar moved at 3.9 m/s. Because the glider is slow, high-frequency ocean variability such as internal waves gets smeared into the spatial data, so some quantities are valid only at wavelengths longer than about 30 km. For this project the useful part is the real dive-cycle numbers. They anchor the speed (0.26 m/s) and range (5.3 km per 1000 m cycle) of the simulated glider.
- **Relevance to this project:** Provides the calibration targets: 1000 m dive in 5.6 h covering 5.3 km at 0.26 m/s. The glide model reproduces speed and range exactly by construction and cycle time to +1.1% (`results/buoyancy_sanity.csv`). *Limitation:* An oceanographic sampling paper; it says nothing about energy or path planning.

### 3. RL navigation in flows and the Zermelo problem

#### 13. Learning efficient navigation in vortical flow fields (Gunnarson 2021)  
*Status: IMPLEMENTED*

- **Citation:** Peter Gunnarson, Ioannis Mandralis, Guido Novati, Petros Koumoutsakos, John O. Dabiri (2021). Learning efficient navigation in vortical flow fields. Nature Communications 12(1), 7143 (2021). DOI: 10.1038/s41467-021-27015-y.
- **Link:** <https://doi.org/10.1038/s41467-021-27015-y> (free copy: <https://www.nature.com/articles/s41467-021-27015-y.pdf>)
- **Access:** Free
- **How I read it:** **Read** (arXiv v1 Letter, full; deep read 18 Nov). Implemented as the observation study.
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: Crossref/Semantic Scholar/OpenAlex):

> Efficient point-to-point navigation in the presence of a background flow field is important for robotic applications such as ocean surveying. In such applications, robots may only have knowledge of their immediate surroundings or be faced with time-varying currents, which limits the use of optimal control techniques. Here, we apply a recently introduced Reinforcement Learning algorithm to discover time-efficient navigation policies to steer a fixed-speed swimmer through unsteady two-dimensional flow fields. The algorithm entails inputting environmental cues into a deep neural network that determines the swimmer’s actions, and deploying Remember and Forget Experience Replay. We find that the resulting swimmers successfully exploit the background flow to reach the target, but that this success depends on the sensed environmental cue. Surprisingly, a velocity sensing approach significantly outperformed a bio-mimetic vorticity sensing approach, and achieved a near 100% success rate in reaching the target locations while approaching the time-efficiency of optimal navigation trajectories.

- **In plain words:** Gunnarson and colleagues use deep reinforcement learning to steer a fixed-speed swimmer through an unsteady vortex street to a target. Their main experiment changes only what the swimmer senses: relative position only, plus vorticity, or plus local velocity. Local velocity sensing gave near 100 percent success and clearly beat the vorticity (a bio-mimetic cue) and the flow-blind agent, while approaching the time of optimal-control routes. They also point out that planners need the whole flow in advance, while the learned agent uses only local information. It is the template for our observation design and for the RL-versus-optimal-control comparison.
- **Relevance to this project:** Template for the observation study (flow-blind, local velocity, full), the reward form with scaled progress shaping, and the expectation that local-sensing RL ends up behind a planner that knows the flow. Implemented. *Limitation:* Time objective only; one flow family.

#### 14. A critical assessment of reinforcement learning methods for microswimmer navigation in complex flows (Mecanna 2025)  
*Status: IMPLEMENTED*

- **Citation:** Selim Mecanna, Aurore Loisy, Christophe Eloy (2025). A critical assessment of reinforcement learning methods for microswimmer navigation in complex flows. The European Physical Journal E 48(10-12), 58 (2025). DOI: 10.1140/epje/s10189-025-00522-2.
- **Link:** <https://doi.org/10.1140/epje/s10189-025-00522-2> (free copy: <https://arxiv.org/pdf/2505.05525>)
- **Access:** Free
- **How I read it:** **Read** (arXiv, deep read 18 Nov; Table A2 re-checked 29 Nov). Implemented as the PPO recipe and the strong local baseline.
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: Crossref/Semantic Scholar/OpenAlex):

> Navigating in a fluid flow while being carried by it, using only information accessible from on-board sensors, is a problem commonly faced by small planktonic organisms. It is also directly relevant to autonomous robots deployed in the oceans. In the last ten years, the fluid mechanics community has widely adopted reinforcement learning, often in the form of its simplest implementations, to address this challenge. But it is unclear how good are the strategies learned by these algorithms. In this paper, we perform a quantitative assessment of reinforcement learning methods applied to navigation in partially observable flows. We first introduce a well-posed problem of directional navigation for which a quasi-optimal policy is known analytically. We then report on the poor performance and robustness of commonly used algorithms (Q-Learning, Advantage Actor Critic) in flows regularly encountered in the literature: Taylor-Green vortices, Arnold–Beltrami–Childress flow, and two-dimensional turbulence. We show that they are vastly surpassed by PPO (Proximal Policy Optimization), a more advanced algorithm that has established dominance across a wide range of benchmarks in the reinforcement learning community. In particular, our custom implementation of PPO matches the theoretical quasi-optimal performance in turbulent flow and does so in a robust manner. Reaching this result required the use of several additional techniques, such as vectorized environments and generalized advantage estimation, as well as hyperparameter optimization. This study demonstrates the importance of algorithm selection, implementation details, and fine-tuning for discovering truly smart autonomous navigation strategies in complex flows.

- **In plain words:** Mecanna, Loisy and Eloy check how good the reinforcement-learning methods used in flow navigation really are. They define a task for which a quasi-optimal policy is known, then show that simple Q-learning and A2C perform poorly and unreliably in several flows. PPO matches the quasi-optimal policy in turbulence, but only after using vectorised environments, generalised advantage estimation and hyper-parameter tuning. The lesson is that algorithm choice, implementation details and tuning decide whether RL looks smart. It is the reason this project uses PPO with a careful recipe and a strong local baseline.
- **Relevance to this project:** Template for the PPO recipe and the principle of comparing with a strong local baseline (our compensated rule); basis of the six tuning configurations. Implemented. *Limitation:* Microswimmer directional task; no energy objective or planner baseline.

#### 15. Optimal navigation in two-dimensional flows: Control theory and reinforcement learning (Parfenyev 2026)  
*Status: read as abstract / record only*

- **Citation:** Vladimir Parfenyev (2026). Optimal navigation in two-dimensional flows: Control theory and reinforcement learning. Physical Review E 114(1), 015104 (2026). DOI: 10.1103/8gbr-vp2r.
- **Link:** <https://doi.org/10.1103/8gbr-vp2r> (free copy: <https://arxiv.org/pdf/2512.08766>)
- **Access:** Free
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: Crossref/Semantic Scholar/OpenAlex):

> Zermelo's navigation problem seeks the trajectory of minimal travel time between two points in a fluid flow. We address this problem for an agent-such as a floating drone or active particle-that is advected by a two-dimensional flow, self-propels at a fixed speed smaller than or comparable to the characteristic flow velocity, and can steer its direction. The flows considered span increasing levels of complexity, from steady solid-body rotation and time-dependent sink-vortex to the Taylor-Green flow and turbulence in the inverse energy cascade regime. Although optimal-control theory provides time-minimizing trajectories, these solutions become unstable in chaotic regimes characterized by positive finite-time Lyapunov exponents. To design robust navigation strategies, we apply reinforcement learning and compare Q-learning with a one-step actor-critic algorithm. Both methods achieve successful navigation, yielding mean travel times within 3-10% of optimal-control solutions in regular flows, while the discrepancy increases to 35-75% in time-dependent turbulent flows. Finally, we show that agents trained on coarse-grained turbulent flows generalize to the full velocity field. This robustness to incomplete flow information is essential for practical navigation in real-world oceanic and atmospheric environments.

- **In plain words:** Parfenyev studies the fastest route (the Zermelo problem) for an agent that self-propels at a fixed speed, smaller than or comparable to the flow, in several 2-D flows from simple rotation to turbulence. Optimal-control routes become unstable in chaotic flows, so he trains Q-learning and a one-step actor-critic. The mean travel time is within 3 to 10 percent of the optimal-control solution in regular flows but 35 to 75 percent worse in time-dependent turbulent flows. Agents trained on coarse-grained turbulence generalise to the full field. It sets expectations for how close a learner can get to optimal as flows get messier.
- **Relevance to this project:** Sets the expectation that learned agents stay near optimal in regular flows but fall behind in turbulent ones, and that agents trained on coarse flow generalise; supports the use of a coarse map in the observation. *Limitation:* Simple RL algorithms; time-only objective.

#### 16. Sensing flow gradients is necessary for learning autonomous underwater navigation (Jiao 2025)  
*Status: read as abstract / record only*

- **Citation:** Yusheng Jiao, Haotian Hang, Josh Merel, Eva Kanso (2025). Sensing flow gradients is necessary for learning autonomous underwater navigation. Nature Communications 16(1), 3044 (2025). DOI: 10.1038/s41467-025-58125-6.
- **Link:** <https://doi.org/10.1038/s41467-025-58125-6> (free copy: <https://www.nature.com/articles/s41467-025-58125-6.pdf>)
- **Access:** Free
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: Crossref/Semantic Scholar/OpenAlex):

> Aquatic animals are much better at underwater navigation than robotic vehicles. Robots face major challenges in deep water because of their limited access to global positioning signals and flow maps. These limitations, and the changing nature of water currents, support the use of reinforcement learning approaches, where the navigator learns through trial-and-error interactions with the flow environment. But is it feasible to learn underwater navigation in the agent’s Umwelt, without any land references? Here, we tasked an artificial swimmer with learning to reach a specific destination in unsteady flows by relying solely on egocentric observations, collected through on-board flow sensors in the agent’s body frame, with no reference to a geocentric inertial frame. We found that while sensing local flow velocities is sufficient for geocentric navigation, successful egocentric navigation requires additional information of local flow gradients. Importantly, egocentric navigation strategies obey rotational symmetry and are more robust in unfamiliar conditions and flows not experienced during training. Our work expands underwater robot-centric learning, helps explain why aquatic organisms have arrays of flow sensors that detect gradients, and provides physics-based guidelines for transfer learning of learned policies to unfamiliar and diverse flow environments. Aquatic animals outperform robotic vehicles in underwater navigation due to robots’ limited access to GPS and flow maps in deep water. The authors report that to successfully learn navigation, an agent must sense both local flows and flow gradients, enabling adaptable and robust policies under unfamiliar conditions.

- **In plain words:** Jiao and colleagues ask whether a swimmer can learn to reach a destination using only on-board sensors in its own body frame, without any global position. They find that sensing local flow velocity is enough if the agent also knows its global position, but egocentric navigation also needs local flow gradients. Egocentric strategies obey rotational symmetry and are more robust in unfamiliar flows. For us it supports the goal-aligned observation frame and the idea that a patch of currents (a gradient-like signal) is useful.
- **Relevance to this project:** Supports the goal-aligned (egocentric) observation frame and the 5 x 5 current patch as a gradient-like signal; our first world-frame observation failed (5%), which agrees with their rotational-symmetry point. *Limitation:* Idealised flows; no energy model or glider constraints.

#### 17. Efficient navigation in vortical flows based on reinforcement learning and flow field prediction (Zhang 2025)  
*Status: FOUND, NOT IMPLEMENTED*

- **Citation:** Yuanpeng Zhang, Shizhan Zheng, Chao Xu, Shengze Cai (2025). Efficient navigation in vortical flows based on reinforcement learning and flow field prediction. Ocean Engineering 327: 120937. DOI: 10.1016/j.oceaneng.2025.120937.
- **Link:** <https://www.sciencedirect.com/science/article/abs/pii/S002980182500650X>
- **Access:** Paywalled: no free legal version found by a browser search (Unpaywall, Scholar, ResearchGate, web); needs Elsevier (ScienceDirect) access via your college
- **How I read it:** **Not read** (paywalled; abstract NOT RETRIEVED). Public code was looked at; trial on branch `zhang-lass` not completed.
- **Abstract: NOT RETRIEVED** (the publisher blocked automated retrieval). Plain summary from the publisher's page record, not the authors' words:

> Solves Zermelo point-to-point navigation with PPO for an agent slower than the flow, adding a look-ahead state built from true or predicted flow (LSTM with transposed convolutions). Look-ahead raises success rates; optimal control is marginally faster but PPO is much cheaper to compute online.

- **In plain words:** Zhang and colleagues use PPO for Zermelo-type navigation of an agent that is slower than the flow. From the page record, they add a look-ahead state built from the true or the predicted flow (the prediction uses an LSTM with transposed convolutions). The look-ahead raises the success rate, and optimal control is only marginally faster while PPO is much cheaper to run online. The abstract could not be retrieved, so this is only the record summary. It is the closest method to the gap we found (RL with local sensing loses to a planner), and its code is public.
- **Relevance to this project:** The closest method to the gap we found and the source of the 'look-ahead' idea; a trial was started on branch `zhang-lass` but not completed, so it contributes ideas only, no result. *Limitation:* Flow faster than the agent; no energy objective mentioned in the abstract.

#### 18. Zermelo’s problem: Optimal point-to-point navigation in 2D turbulent flows using reinforcement learning (Biferale 2019)  
*Status: read as abstract / record only*

- **Citation:** L. Biferale, F. Bonaccorso, M. Buzzicotti, P. Clark Di Leoni, K. Gustavsson (2019). Zermelo’s problem: Optimal point-to-point navigation in 2D turbulent flows using reinforcement learning. Chaos: An Interdisciplinary Journal of Nonlinear Science 29(10), 103138 (2019). DOI: 10.1063/1.5120370.
- **Link:** <https://doi.org/10.1063/1.5120370> (free copy: <https://arxiv.org/pdf/1907.08591>)
- **Access:** Free
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: Crossref/Semantic Scholar/OpenAlex):

> To find the path that minimizes the time to navigate between two given points in a fluid flow is known as Zermelo’s problem. Here, we investigate it by using a Reinforcement Learning (RL) approach for the case of a vessel that has a slip velocity with fixed intensity, Vs, but variable direction and navigating in a 2D turbulent sea. We show that an Actor-Critic RL algorithm is able to find quasioptimal solutions for both time-independent and chaotically evolving flow configurations. For the frozen case, we also compared the results with strategies obtained analytically from continuous Optimal Navigation (ON) protocols. We show that for our application, ON solutions are unstable for the typical duration of the navigation process and are, therefore, not useful in practice. On the other hand, RL solutions are much more robust with respect to small changes in the initial conditions and to external noise, even when Vs is much smaller than the maximum flow velocity. Furthermore, we show how the RL approach is able to take advantage of the flow properties in order to reach the target, especially when the steering speed is small.

- **In plain words:** Biferale and colleagues pose Zermelo's problem, the fastest route between two points in a flow, for a vessel with fixed slip speed in a 2-D turbulent sea, and solve it with actor-critic reinforcement learning. The learned routes are quasi-optimal for both frozen and chaotically evolving flows. The classical optimal-navigation solution is unstable over a typical trip, while the RL solutions are robust to small changes and noise, even when the vessel is much slower than the maximum flow speed. This is the founding 'Zermelo by RL' paper and the reason a learned policy is worth testing against exact optimal control.
- **Relevance to this project:** Founding paper for 'Zermelo's problem solved by RL' and for the argument that a learned policy can be more robust than an exact optimal route; context for the whole project. *Limitation:* Time objective only; one policy per flow and start/end pair.

#### 19. Optimal control of point-to-point navigation in turbulent time dependent flows using reinforcement learning (Buzzicotti 2021)  
*Status: read as abstract / record only*

- **Citation:** Michele Buzzicotti, Luca Biferale, Fabio Bonaccorso, Patricio Clark di Leoni, Kristian Gustavsson (2021). Optimal control of point-to-point navigation in turbulent time dependent flows using reinforcement learning. AIxIA 2020, Springer LNCS 12414, pp. 223-234 (2021); preprint arXiv:2103.00329. DOI: 10.1007/978-3-030-77091-4_14.
- **Link:** <https://doi.org/10.1007/978-3-030-77091-4_14> (free copy: <https://arxiv.org/pdf/2103.00329>)
- **Access:** Free via arXiv
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: arXiv page (preprint of the same paper):

> We present theoretical and numerical results concerning the problem to find the path that minimizes the time to navigate between two given points in a complex fluid under realistic navigation constraints. We contrast deterministic Optimal Navigation (ON) control with stochastic policies obtained by Reinforcement Learning (RL) algorithms. We show that Actor-Critic RL algorithms are able to find quasi-optimal solutions in the presence of either time-independent or chaotically evolving flow configurations. For our application, ON solutions develop unstable behavior within the typical duration of the navigation process, and are therefore not useful in practice. We first explore navigation of turbulent flow using a constant propulsion speed. Based on a discretized phase-space, the propulsion direction is adjusted with the aim to minimize the time spent to reach the target. Further, we explore a case where additional control is obtained by allowing the engine to power off. Exploiting advection of the underlying flow, allows the target to be reached with less energy consumption. In this case, we optimize a linear combination between the total navigation time and the total time the engine is switched off. Our approach can be generalized to other setups, for example, navigation under imperfect environmental forecast or with different models for the moving vessel.

- **In plain words:** Buzzicotti and colleagues extend the Zermelo-by-RL work to time-dependent turbulent flows. Besides the pure time-minimising case, they let the engine switch off and optimise a combination of total navigation time and total engine-off time, so that riding the flow saves energy. Actor-critic RL finds quasi-optimal routes in both steady and chaotic flows, where deterministic optimal-navigation solutions become unstable. It is the closest precedent for a weighted time-versus-energy objective in an RL Zermelo problem, which is what our reward weights do.
- **Relevance to this project:** Closest precedent for a weighted time and energy objective in an RL Zermelo problem; supports the w_time and w_energy reward weights and the Pareto sweep. *Limitation:* Short proceedings paper; engine-off time is only a proxy for energy.

### 4. Closing the gaps found by the build (RL vs planner, energy, stability, evaluation)

#### 20. Navigating Underactuated Agents by Hitchhiking Forecast Flows (Wiggert 2022)  
*Status: read as abstract / record only*

- **Citation:** Marius Wiggert, Manan Doshi, Pierre F.J. Lermusiaux, Claire J. Tomlin (2022). Navigating Underactuated Agents by Hitchhiking Forecast Flows. IEEE CDC 2022, pp. 2417-2424. DOI: 10.1109/CDC51059.2022.9992375.
- **Link:** <https://ieeexplore.ieee.org/document/9992375/> (free copy: <https://escholarship.org/content/qt0jk2f1v1/qt0jk2f1v1.pdf?v=lg>)
- **Access:** Free: eScholarship PDF (opens in your browser, confirmed by you; the server blocks automated fetches, so I did not check the version)
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: OpenAlex):

> In dynamic flow fields such as winds and ocean currents an agent can navigate by going with the flow, only using minimal propulsion to nudge itself into beneficial flows. This navigation paradigm of hitchhiking flows is highly energy-efficient. However, reliable navigation in this setting remains challenging as typically only forecasts are available which differ significantly from the true currents and the forecast error can be larger than can be handled by the actuation of the agent. In this paper, we propose a novel control method for reliable navigation of underactuated agents hitchhiking flows based on imperfect forecasts. In the spirit of Model Predictive Control our method allows for time-optimal replanning at every time step with only one computation per forecast. Using the recent Multi-Time Hamilton-Jacobi Reachability formulation we obtain a value function which is then used for closed-loop control. We evaluate the reliability of our method empirically over a large set of multi-day start-target missions in the ocean currents of the Gulf of Mexico with realistic forecast errors. Our method outperforms the baselines significantly, achieving high reliability, measured as the success rate of navigating from start to target, at low computational cost.

- **In plain words:** Wiggert and colleagues treat agents that mostly drift with the flow and use only a little propulsion to nudge themselves into favourable currents. Because only forecasts are available and they can differ a lot from the true currents, they propose closed-loop control that replans at every step using a Multi-Time Hamilton-Jacobi reachability value function, with one computation per forecast. On multi-day missions in the Gulf of Mexico with realistic forecast errors it clearly beats baselines on success rate at low computational cost. It suggests the next test for this project: give both the planner and the learner only a noisy forecast.
- **Relevance to this project:** Suggests a forecast-error test (planner and PPO on the same noisy forecast); not run. Also a reminder that real routing is closed-loop. *Limitation:* Time/reachability objective; no energy figure seen.

#### 21. ODARRL: Obstacle- and Disturbance-Aware End-to-End Residual Reinforcement Learning for Underwater Robot Trajectory Tracking with Obstacle Avoidance (Meng 2026)  
*Status: read as abstract / record only*

- **Citation:** Linghan Meng, Zebin Huang, Qingfeng Yao, Yunxiu Zhang, Qifeng Zhang (2026). ODARRL: Obstacle- and Disturbance-Aware End-to-End Residual Reinforcement Learning for Underwater Robot Trajectory Tracking with Obstacle Avoidance. Journal of Marine Science and Engineering 14(16): 1501. DOI: 10.3390/jmse14161501.
- **Link:** <https://www.mdpi.com/2077-1312/14/16/1501> (free copy: <https://www.mdpi.com/2077-1312/14/16/1501>)
- **Access:** free
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: OpenAlex):

> ROVs are essential for marine exploration and underwater operations, yet conventional teleoperation relies heavily on skilled human operators, and many autonomous methods stop at high-level planning rather than low-level actuation, limiting robustness in disturbed and cluttered environments. This paper proposes ODARRL, an obstacle- and disturbance-aware sensor-to-thruster (ST) end-to-end residual reinforcement learning framework for safe trajectory execution of underwater robots. Using a three-stage curriculum, ODARRL first acquires a basic policy from MPC demonstrations in a static obstacle-free environment, then improves disturbance-robust tracking under random currents, and finally extends to scenarios involving both currents and obstacles. A Dual-Horizon Attention Disturbance Encoder is further designed to capture current-related features from long- and short-term histories, which are fused with robot states and reference information as the input to the ST end-to-end policy. Experiments in Marine Gym with BlueROV2 Heavy demonstrate that ODARRL achieves more stable and robust trajectory tracking under random currents, reducing the mean total tracking error by 69.3%, 31.9%, 45.8%, 73.0% and 25.8% relative to the MPC-imitation policy, PPO, SAC, A2C and VNRS-SAC, respectively. With obstacles introduced, curriculum-initialized policies also exhibit higher path progress and more stable task completion during obstacle-avoidance training.

- **In plain words:** Meng and colleagues propose ODARRL, residual reinforcement learning for an underwater robot (a BlueROV2) that must follow a trajectory and avoid obstacles in currents. A three-stage curriculum starts from model-predictive-control demonstrations, then learns disturbance-robust tracking under random currents, and finally adds obstacles; an attention-based encoder reads short and long histories of the current. It reduces mean tracking error by 25.8 to 73.0 percent relative to the baselines listed in the abstract. It is a marine example of residual RL, but for low-level thruster control, not long-range routing.
- **Relevance to this project:** Another example of residual RL in the marine field, with a curriculum from demonstrations; supports the hybrid idea; its low-level thruster setting differs from ours. *Limitation:* Thruster-driven ROV, low-level tracking.

#### 22. Residual Reinforcement Learning for Robot Control (Johannink 2019)  
*Status: IMPLEMENTED*

- **Citation:** Tobias Johannink, Shikhar Bahl, Ashvin Nair, Jianlan Luo, Avinash Kumar, Matthias Loskyll, Juan Aparicio Ojea, Eugen Solowjow, Sergey Levine (2019). Residual Reinforcement Learning for Robot Control. ICRA 2019, pp. 6023-6029 (IEEE); preprint arXiv:1812.03201. DOI: 10.1109/ICRA.2019.8794127.
- **Link:** <https://ieeexplore.ieee.org/document/8794127/> (free copy: <https://arxiv.org/pdf/1812.03201>)
- **Access:** Free: arXiv preprint v2 (same title and authors; PDF checked by me, 8 pages)
- **How I read it:** **Read as an idea** (arXiv PDF checked: Algorithm 1 on p. 3). Implemented as residual RL (hybrid).
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: arXiv page (preprint of the same paper):

> Conventional feedback control methods can solve various types of robot control problems very efficiently by capturing the structure with explicit models, such as rigid body equations of motion. However, many control problems in modern manufacturing deal with contacts and friction, which are difficult to capture with first-order physical modeling. Hence, applying control design methodologies to these kinds of problems often results in brittle and inaccurate controllers, which have to be manually tuned for deployment. Reinforcement learning (RL) methods have been demonstrated to be capable of learning continuous robot controllers from interactions with the environment, even for problems that include friction and contacts. In this paper, we study how we can solve difficult control problems in the real world by decomposing them into a part that is solved efficiently by conventional feedback control methods, and the residual which is solved with RL. The final control policy is a superposition of both control signals. We demonstrate our approach by training an agent to successfully perform a real-world block assembly task involving contacts and unstable objects.

- **In plain words:** Johannink and colleagues split a control problem into a part a conventional controller solves well and a residual part solved by reinforcement learning. The final action is the superposition of the two. They demonstrate it on a real-world block-assembly task with contacts and unstable objects. The method lets the learner start from a decent controller instead of from scratch. This is the origin of our residual RL (hybrid): the compensated rule is the controller and PPO learns a small bounded correction.
- **Relevance to this project:** Source of the residual RL idea; implemented as `env.action_mode: residual`. *Limitation:* Manipulation task, not navigation.

#### 23. Energy-Optimal Trajectory Planning for Autonomous Underwater Vehicles Using Pontryagin's Maximum Principle (Young 2026)  
*Status: read as abstract / record only*

- **Citation:** Raymond Young, F. Hunter Akins, Sophia T. Merrifield (2026). Energy-Optimal Trajectory Planning for Autonomous Underwater Vehicles Using Pontryagin's Maximum Principle. IEEE Journal of Oceanic Engineering 51(3): 1747-1766. DOI: 10.1109/JOE.2026.3692006.
- **Link:** <https://ieeexplore.ieee.org/document/11556408/> (free copy: <https://ieeexplore.ieee.org/document/11556408/>)
- **Access:** free
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: OpenAlex):

> Pontryagin’s Maximum Principle, a classical tool from optimal control theory, is used to compute energy-optimal trajectories for an autonomous underwater vehicle (AUV) navigating in deterministic, complex flows. This approach reformulates the optimal control problem as a two-point boundary value problem (TPBVP) for ordinary differential equations (ODEs) and offers computational benefits compared to alternative solutions which require the solution of partial differential equations (PDEs). This study introduces a numerical framework using pure shooting to solve the associated TPBVP and demonstrates its efficacy for trajectory optimization through analytic flows and current fields from high-resolution ocean simulations. The method is tested on two case studies: first, a multiday transit through the Southern California Bight, where ocean currents are dominated by mesoscale eddies and tidal variability, and energy-optimal planning predicts over 20% of savings relative to a straight-line transit, and second, a multihour transit off the coast of Ram Head, St. John, U.S. Virgin Islands, where the flow is dominated by energetic tidal vortices and energy consumption varies by up to 50% within a 6 h launch window. In both cases, the tradeoff between time and energy is analyzed for a wide range of AUVs that are parameterized by their nominal speed through water, between 0.25 and 2.0 m/s.

- **In plain words:** Young, Akins and Merrifield use Pontryagin's Maximum Principle to compute energy-optimal paths for an autonomous underwater vehicle in known, deterministic flows, by solving a two-point boundary-value problem with a shooting method. They test it on analytic flows and on high-resolution ocean-simulation currents. In a multiday Southern California Bight transit it predicts over 20 percent savings relative to a straight line, and they analyse the time-energy trade-off for speeds from 0.25 to 2.0 m/s (abstract). It shows that the straight-line versus energy-optimal comparison is already published for vehicles and gives an optimal-control reference.
- **Relevance to this project:** Provides an optimal-control reference for the time-energy trade-off and the published precedent that energy-optimal routes beat the straight line (over 20 percent on one transit); assumes known flows, like our planner. *Limitation:* Assumes deterministic, known flows.

#### 24. Going with the flow: a graph based approach to optimal path planning in general flows (Kularatne 2018)  
*Status: read as abstract / record only*

- **Citation:** Dhanushka Kularatne, Subhrajit Bhattacharya, M. Ani Hsieh (2018). Going with the flow: a graph based approach to optimal path planning in general flows. Autonomous Robots 42(7): 1369-1387. DOI: 10.1007/s10514-018-9741-6.
- **Link:** <https://link.springer.com/article/10.1007/s10514-018-9741-6> (free copy: <https://scalar.seas.upenn.edu/wp-content/uploads/2019/04/Kularatne_AURO2018.pdf>)
- **Access:** Free: author-site copy at UPenn, publisher layout (PDF checked by me, 19 pages)
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: Semantic Scholar / publisher page):

> Autonomous surface and underwater vehicles (ASVs and AUVs) used for ocean monitoring are typically deployed for long periods of time and must operate with limited energy budgets. Coupled with the increased accessibility to ocean flow data, there has been a significant interest in developing energy efficient motion plans for these vehicles that leverage the dynamics of the surrounding flow. In this paper, we present a graph search based method to plan time and energy optimal paths in static and time-varying flow fields. We also use tools from topological path planning to generate optimal paths in different homotopy classes to facilitate simultaneous exploration of the environment by multi-robot teams. The proposed strategy is validated using analytical flow models, actual ocean data, and in experiments using an indoor laboratory testbed capable of creating flows with ocean-like features. We also present an alternative approach using a Riemannian metric based approximation for the cost functions in the static flow case for computing time and energy optimal paths. The Riemannian approximation results in smoother trajectories in contrast to the graph based strategy while requiring less computational time.

- **In plain words:** Kularatne, Bhattacharya and Hsieh plan time-optimal and energy-optimal paths for ocean vehicles in static and time-varying flows by graph search. They also use topological tools to find optimal paths in different homotopy classes, so several robots can explore different routes. They validate with analytic flows, ocean data and a laboratory tank, and they give a Riemannian-metric alternative that gives smoother paths in static flows. It is the classical graph-search baseline that our Dijkstra planner follows, and it needs the flow to be known.
- **Relevance to this project:** Reference for graph-search planning with time and energy costs; our Dijkstra planner with (cell, direction) nodes and glide choice per edge is in this tradition. *Limitation:* Needs the flow field to be known.

#### 25. Regularizing Action Policies for Smooth Control with Reinforcement Learning (Mysore 2021)  
*Status: read as abstract / record only*

- **Citation:** Siddharth Mysore, Bassel Mabsout, Renato Mancuso, Kate Saenko (2021). Regularizing Action Policies for Smooth Control with Reinforcement Learning. ICRA 2021, pp. 1810-1816. DOI: 10.1109/ICRA48506.2021.9561138.
- **Link:** <https://ieeexplore.ieee.org/document/9561138/> (free copy: <https://arxiv.org/pdf/2012.06644>)
- **Access:** Free: arXiv preprint v2, marked accepted to ICRA 2021 (PDF checked by me, 7 pages)
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: OpenAlex):

> A critical problem with the practical utility of controllers trained with deep Reinforcement Learning (RL) is the notable lack of smoothness in the actions learned by the RL policies. This trend often presents itself in the form of control signal oscillation and can result in poor control, high power consumption, and undue system wear. We introduce Conditioning for Action Policy Smoothness (CAPS), an effective yet intuitive regularization on action policies, which offers consistent improvement in the smoothness of the learned state-to-action mappings of neural network controllers, reflected in the elimination of high-frequency components in the control signal. Tested on a real system, improvements in controller smoothness on a quadrotor drone resulted in an almost 80% reduction in power consumption while consistently training flight-worthy controllers. Project website: http://ai.bu.edu/caps

- **In plain words:** Mysore and colleagues observe that policies learned by deep RL often give jittery control signals, which waste power and wear the system. They propose CAPS, a regularisation that rewards smooth actions over time and across similar states. On a real quadrotor it cut power consumption by almost 80 percent while still giving flight-worthy controllers (abstract). For this project it suggests a cure for the jittery steering we saw under noisy observations, such as a penalty on changes of the heading action. It was not applied.
- **Relevance to this project:** Idea for a smoothness penalty on heading actions to reduce the noise-induced extra turning; not implemented. *Limitation:* The power saving is for quadrotor motors and will not transfer in size to a glider.

#### 26. A practical guide to multi-objective reinforcement learning and planning (Hayes 2022)  
*Status: CONSIDERED, NOT APPLIED*

- **Citation:** Conor F. Hayes, Roxana Rădulescu, Eugenio Bargiacchi, Johan Källström, Matthew Macfarlane, Mathieu Reymond, Timothy Verstraeten, Luisa M. Zintgraf, Richard Dazeley, Fredrik Heintz, Enda Howley, Athirai A. Irissappane, Patrick Mannion, Ann Nowé, Gabriel Ramos, Marcello Restelli, Peter Vamplew, Diederik M. Roijers (2022). A practical guide to multi-objective reinforcement learning and planning. Autonomous Agents and Multi-Agent Systems 36(1). DOI: 10.1007/s10458-022-09552-y.
- **Link:** <https://link.springer.com/article/10.1007/s10458-022-09552-y> (free copy: <https://link.springer.com/content/pdf/10.1007/s10458-022-09552-y.pdf>)
- **Access:** Free: Springer open access (opened in a browser, 59 pages; my fetch returned an HTML page)
- **How I read it:** **Abstract and record only.** Considered but not applied (gate test failed).
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: OpenAlex):

> Real-world sequential decision-making tasks are generally complex, requiring trade-offs between multiple, often conflicting, objectives. Despite this, the majority of research in reinforcement learning and decision-theoretic planning either assumes only a single objective, or that multiple objectives can be adequately handled via a simple linear combination. Such approaches may oversimplify the underlying problem and hence produce suboptimal results. This paper serves as a guide to the application of multi-objective methods to difficult problems, and is aimed at researchers who are already familiar with single-objective reinforcement learning and planning methods who wish to adopt a multi-objective perspective on their research, as well as practitioners who encounter multi-objective decision problems in practice. It identifies the factors that may influence the nature of the desired solution, and illustrates by example how these influence the design of multi-objective decision-making systems for complex problems.

- **In plain words:** Hayes and colleagues give a practical guide to multi-objective decision making. They argue that many real problems trade off several goals and that a single linear weighting can oversimplify the problem and give poor results. The paper explains what factors influence the desired solution and shows by examples how that affects the design of a multi-objective system. For us it says the time-energy result should be reported as a Pareto set, and it motivates a preference-conditioned policy (not applied because the glide gate failed).
- **Relevance to this project:** Justification for reporting a time-energy Pareto set and the idea of a preference-conditioned policy; considered, not applied (gate failed). *Limitation:* General guide, not marine.

#### 27. What Matters for On-Policy Deep Actor-Critic Methods? A Large-Scale Study (Andrychowicz 2021)  
*Status: read as abstract / record only*

- **Citation:** Marcin Andrychowicz, Anton Raichuk, Piotr Stanczyk, Manu Orsini, Sertan Girgin, Raphael Marinier, Leonard Hussenot, Matthieu Geist, Olivier Pietquin, Marcin Michalski, Sylvain Gelly, Olivier Bachem (2021). What Matters for On-Policy Deep Actor-Critic Methods? A Large-Scale Study. ICLR 2021 (preprint titled 'What Matters In On-Policy Reinforcement Learning? A Large-Scale Empirical Study', arXiv:2006.05990).
- **Link:** <https://openreview.net/forum?id=nIAxjsniDzg> (free copy: <https://arxiv.org/pdf/2006.05990>)
- **Access:** Free
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: arXiv page (earlier version of the same work):

> In recent years, on-policy reinforcement learning (RL) has been successfully applied to many different continuous control tasks. While RL algorithms are often conceptually simple, their state-of-the-art implementations take numerous low- and high-level design decisions that strongly affect the performance of the resulting agents. Those choices are usually not extensively discussed in the literature, leading to discrepancy between published descriptions of algorithms and their implementations. This makes it hard to attribute progress in RL and slows down overall progress [Engstrom'20]. As a step towards filling that gap, we implement >50 such ``choices'' in a unified on-policy RL framework, allowing us to investigate their impact in a large-scale empirical study. We train over 250'000 agents in five continuous control environments of different complexity and provide insights and practical recommendations for on-policy training of RL agents.

- **In plain words:** Andrychowicz and colleagues ran a large empirical study of more than 50 implementation choices in on-policy reinforcement learning, training over 250,000 agents on continuous-control tasks. They give practical recommendations for things such as observation normalisation, initial action standard deviation and GAE settings. The message is that these 'small' choices strongly affect results. It supports tuning the PPO settings one at a time, as we did in the six-configuration tuning study, but its tasks are robot locomotion, not navigation.
- **Relevance to this project:** Supports the practice of changing PPO settings one at a time (normalisation, initial std); our tuning study follows its spirit on a small scale. *Limitation:* Locomotion benchmarks, not navigation.

#### 28. Deep Reinforcement Learning at the Edge of the Statistical Precipice (Agarwal 2021)  
*Status: read as abstract / record only*

- **Citation:** Rishabh Agarwal, Max Schwarzer, Pablo Samuel Castro, Aaron Courville, Marc G. Bellemare (2021). Deep Reinforcement Learning at the Edge of the Statistical Precipice. NeurIPS 2021 (Advances in Neural Information Processing Systems 34); arXiv:2108.13264.
- **Link:** <https://proceedings.neurips.cc/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html> (free copy: <https://arxiv.org/pdf/2108.13264>)
- **Access:** Free
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: arXiv page):

> Deep reinforcement learning (RL) algorithms are predominantly evaluated by comparing their relative performance on a large suite of tasks. Most published results on deep RL benchmarks compare point estimates of aggregate performance such as mean and median scores across tasks, ignoring the statistical uncertainty implied by the use of a finite number of training runs. Beginning with the Arcade Learning Environment (ALE), the shift towards computationally-demanding benchmarks has led to the practice of evaluating only a small number of runs per task, exacerbating the statistical uncertainty in point estimates. In this paper, we argue that reliable evaluation in the few run deep RL regime cannot ignore the uncertainty in results without running the risk of slowing down progress in the field. We illustrate this point using a case study on the Atari 100k benchmark, where we find substantial discrepancies between conclusions drawn from point estimates alone versus a more thorough statistical analysis. With the aim of increasing the field's confidence in reported results with a handful of runs, we advocate for reporting interval estimates of aggregate performance and propose performance profiles to account for the variability in results, as well as present more robust and efficient aggregate metrics, such as interquartile mean scores, to achieve small uncertainty in results. Using such statistical tools, we scrutinize performance evaluations of existing algorithms on other widely used RL benchmarks including the ALE, Procgen, and the DeepMind Control Suite, again revealing discrepancies in prior comparisons. Our findings call for a change in how we evaluate performance in deep RL, for which we present a more rigorous evaluation methodology, accompanied with an open-source library rliable, to prevent unreliable results from stagnating the field.

- **In plain words:** Agarwal and colleagues argue that comparing reinforcement-learning methods by a point estimate from a few runs is risky. Using the Atari 100k benchmark, they show that conclusions drawn from point estimates differ from a more careful statistical analysis. They recommend interval estimates, performance profiles and robust aggregates such as the interquartile mean, and they release the library rliable. It supports our habit of reporting several seeds and bootstrap confidence intervals, and it explains why the one-seed residual result was optimistic.
- **Relevance to this project:** Justification for several seeds, bootstrap CIs and not trusting point estimates; relevant to the optimistic one-seed residual result. *Limitation:* Written for multi-task benchmarks.

### 5. RL tools

#### 29. Proximal Policy Optimization Algorithms (Schulman 2017)  
*Status: read as abstract / record only*

- **Citation:** John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford, Oleg Klimov (2017). Proximal Policy Optimization Algorithms. arXiv:1707.06347.
- **Link:** <https://arxiv.org/abs/1707.06347> (free copy: <https://arxiv.org/pdf/1707.06347>)
- **Access:** Free
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: arXiv page):

> We propose a new family of policy gradient methods for reinforcement learning, which alternate between sampling data through interaction with the environment, and optimizing a "surrogate" objective function using stochastic gradient ascent. Whereas standard policy gradient methods perform one gradient update per data sample, we propose a novel objective function that enables multiple epochs of minibatch updates. The new methods, which we call proximal policy optimization (PPO), have some of the benefits of trust region policy optimization (TRPO), but they are much simpler to implement, more general, and have better sample complexity (empirically). Our experiments test PPO on a collection of benchmark tasks, including simulated robotic locomotion and Atari game playing, and we show that PPO outperforms other online policy gradient methods, and overall strikes a favorable balance between sample complexity, simplicity, and wall-time.

- **In plain words:** Schulman and colleagues introduce PPO, a family of policy-gradient methods that alternate between collecting experience and optimising a clipped surrogate objective with several epochs of minibatch updates. It keeps some benefits of trust-region methods but is much simpler to implement. On locomotion and Atari tasks it outperformed other online policy-gradient methods and struck a good balance between sample efficiency, simplicity and run time (abstract). It is the algorithm used in this project; its clipping explains the clip-fraction and KL numbers we watched when training became unstable.
- **Relevance to this project:** The algorithm. Explains the clipped objective, clip fraction and KL used to diagnose the unstable 6M-step run. *Limitation:* Benchmarks are not navigation tasks.

#### 30. Stable-Baselines3: Reliable Reinforcement Learning Implementations (Raffin 2021)  
*Status: read as abstract / record only*

- **Citation:** Antonin Raffin, Ashley Hill, Adam Gleave, Anssi Kanervisto, Maximilian Ernestus, Noah Dormann (2021). Stable-Baselines3: Reliable Reinforcement Learning Implementations. Journal of Machine Learning Research 22(268):1-8.
- **Link:** <https://jmlr.org/papers/v22/20-1364.html> (free copy: <https://www.jmlr.org/papers/volume22/20-1364/20-1364.pdf>)
- **Access:** Free
- **How I read it:** abstract / page record only
- **Abstract** (verbatim from `literature/literature_abstracts.docx`; original source: JMLR page):

> Stable-Baselines3 provides open-source implementations of deep reinforcement learning (RL) algorithms in Python. The implementations have been benchmarked against reference codebases, and automated unit tests cover 95% of the code. The algorithms follow a consistent interface and are accompanied by extensive documentation, making it simple to train and compare different RL algorithms. Our documentation, examples, and source-code are available at https://github.com/DLR-RM/stable-baselines3.

- **In plain words:** Raffin and colleagues describe Stable-Baselines3, an open-source PyTorch library of tested implementations of deep-RL algorithms with a common interface and documentation. The implementations have been benchmarked against reference code and its unit tests cover 95 percent of the code (abstract). It is the implementation of PPO used here, with its default settings as the starting point. The paper is a software description and its defaults are not tuned for navigation, which is why we tuned and normalised.
- **Relevance to this project:** The software used to run PPO; its defaults were the starting point, and we added normalisation, LR decay, target KL and checkpoint selection. *Limitation:* Software paper; defaults are not tuned for navigation.

---

# Part B. The four implemented papers in detail

"Implemented" means: an idea from the paper became code in `src/glider_rl/` and was tested in an experiment with a result file in `results/`. The technical cross-reference (code location, result file per paper) is `docs/WHAT_EACH_PAPER_DID.md`.

**Page numbers.** I give page pointers for the free versions:

- **Leonard & Graver:** the Princeton author PDF, 13 PDF pages = journal pages 633-645 (PDF page n = journal page 632 + n).
- **Gunnarson:** the arXiv Letter 2102.10536v1 (6 pages). The Nature Communications version in the list is longer and its page and figure numbers differ; the percentages I quote (1.3, 39.4, 47.2, 99.9) are from the arXiv Letter. In the journal version, find the same results by name (naive, flow-blind, vorticity, velocity swimmer).
- **Mecanna:** arXiv 2505.05525, 23 pages, printed page = PDF page. The EPJ E version may paginate differently.
- **Johannink:** arXiv 1812.03201, 8 pages plus a title page (the ICRA version is the same paper).

## B1. Leonard & Graver 2001: "Model-based feedback control of autonomous underwater gliders"

IEEE Journal of Oceanic Engineering 26(4), 633-645. <https://doi.org/10.1109/48.972106>. Free PDF: <https://naomi.princeton.edu/wp-content/uploads/sites/744/2021/03/LeoGraJOE01.pdf>

**What the paper did.**

- Built a physics model of a glider that dives and climbs with a buoyancy pump and tilts itself by moving a small mass inside the hull.
- Worked in the vertical plane only (depth and forward distance), with lift and drag on the body and wings.
- Found the steady glides (constant angle and speed) the vehicle can hold, checked they can be controlled, and designed a linear feedback controller. The example vehicle is the Princeton lab glider ROGUE.

**Key idea for me.** In a steady glide the net buoyancy force is balanced by lift and drag. So for each glide angle there is exactly one angle of attack and one speed. The glide angle therefore sets how fast the glider moves forward: this speed-versus-glide-angle curve (the "glide polar") is the heart of my energy model.

**What I implemented and how.**

- `GlideModel` in `src/glider_rl/energy.py` solves their quadratic for the angle of attack α, `K_D α² − K_L tan(γ) α + K_D0 = 0` (smaller root, their eqs. 39-42), then the speed from `B = C_R V²` and the horizontal speed `v_h = V cos γ`.
- ROGUE coefficients K_D0 = 18, K_D = 109, K_L = 306 N s²/m², multiplied by one drag scale (0.834) so the horizontal speed at the reference glide (20.67°) is 0.26 m/s, the Spray value from Rudnick & Cole 2011.
- The glide angle became a second action, limited to 18.9-27.2° (pitch limits from Yang 2022 mapped through the polar). The glide polar is combined with a dive-cycle energy model (structure from Yang 2022) so a steeper glide is faster but costs more energy per kilometre.
- Check: `tests/test_energy.py` reproduces their Table II within 1.6% (α 6.26° vs 6.3° and V 0.302 vs 0.30 m/s at 30°; α 3.44° vs 3.5° and V 0.368 vs 0.37 m/s at 45°). Result files: `results/buoyancy_sanity.csv`, `results/buoyancy_sensitivity.csv`.
- Outcome: the planner shows a real time-energy trade-off through the glide (energy weight 0 → 4: 21.0 h / 206.9 kJ → 25.3 h / 157.8 kJ on 82 common maps).

**What to read.**

| Read | Where | Why |
|---|---|---|
| Abstract and Introduction | PDF p. 1-2 (633-634) | what a glider is and why a model is needed |
| Fig. 1 (ROGUE) and the frames figures | PDF p. 2-4 | see the vehicle |
| II-B "Equations of motion in the vertical plane", Fig. 5 | PDF p. 6 (638) | lift and drag: D = (K_D0 + K_D α²) V², L = K_L α V² |
| **III-A "Gliding equilibria", eqs. (33)-(42)** | PDF p. 7-8 (639-640) | the quadratic for α, the feasibility condition, the smaller root: the core of `energy.py` |
| III-C ROGUE parameters and **Table II** | PDF p. 9-10 (641-642) | the numbers my test reproduces |
| Conclusions | PDF p. 12 (644) | path planning is named as future work |

**Skip:** the movable-mass algebra (eqs. 19-32 and 43-50), linearisation and the controllability/observability proofs, the controlled-gliding simulations of Section IV, the references. Say plainly: "I used the steady-glide equations, not the controller."

**Limits.** Coefficients belong to a lab vehicle, so only the shape of the curve is used; vertical plane only (no turning, no currents); net buoyancy drops out of the speed after calibration and only enters pump energy; no battery source, so no mission range in km.

**Sentences I can say in a viva.**

1. Leonard and Graver wrote a physics model of a buoyancy-driven glider in the vertical plane, with lift and drag on the body and wings.
2. A glider has no propeller: it changes its buoyancy to sink or rise, and its wings turn that vertical motion into forward motion.
3. In a steady glide the buoyancy force is balanced by lift and drag, so the glide angle fixes the angle of attack and the speed.
4. They give a quadratic for the angle of attack and a minimum glide angle below which no steady glide exists; with their coefficients that minimum is about 16 degrees.
5. I used that glide polar for speed versus glide angle, and scaled the drag so the speed at the reference glide is 0.26 m/s, the Spray value.
6. My code reproduces their Table II within 1.6 percent; that checks my implementation, not the real ocean.
7. Their vehicle is a laboratory-scale glider, so I use only the shape of the curve, and I say that is an assumption.
8. Combined with a dive-cycle energy model, a steeper glide becomes faster but more expensive per kilometre, which gives a real time-energy trade-off.
9. I did not use their feedback controller, because my simulator works at ten-minute steps with a fixed heading.
10. Their model is vertical-plane only, so currents, routing and turning cost are outside it; that is why I call my energy model physics-informed, not validated.

## B2. Gunnarson et al. 2021: "Learning efficient navigation in vortical flow fields"

Nature Communications 12, 7143 (2021); arXiv 2102.10536. <https://doi.org/10.1038/s41467-021-27015-y>. Free.

**What the paper did.**

- A swimmer with fixed speed (0.8 of the free stream) must cross an unsteady vortex street behind a cylinder to a random target.
- It trains neural-network policies with deep RL (V-RACER with Remember-and-Forget replay).
- The main experiment changes only what the swimmer senses: position relative to the target ("flow-blind"), plus local vorticity, plus local velocity.
- It compares the best learner with an optimal-control route computed with full knowledge of the flow.

**Key idea for me.**

- What the agent observes decides whether it can learn to use the flow: naive 1.3%, flow-blind 39.4%, vorticity 47.2%, local velocity 99.9% success.
- Give position relative to the target, not absolute, so the agent cannot memorise where flow features are.
- Reward = minus time + 10 × progress + a big goal bonus.
- A learner that senses locally stays behind an optimal-control route with full knowledge (15-23% slower on three examples).

**What I implemented and how.**

- `env.obs_variant` in `src/glider_rl/env.py`, three variants:
  - (a) `goal`, flow-blind: distance and heading relative to the goal, goal bearing, time, energy, last glide (9 numbers, no absolute position);
  - (b) `goal_current`: (a) + the local current (11 numbers);
  - (c) `full`: (b) + a 5 × 5 patch of currents, absolute position and an 11 × 11 coarse current map of the whole area (305 numbers). Note: (c) adds three things to (b), so it is not a one-factor test.
- Their ×10 reward scale was tried as the tuning configuration `shape10` (`env.reward.dense_scale`).
- 3 seeds × 2M steps each, chosen on validation maps, tested once on fresh maps 500000-500199. The comparison with a global planner is my Dijkstra planner given the same coarse map (`src/glider_rl/planner.py`).
- Results (`results/e_summary.csv`, `e_paired.csv`): success (a) 56.3 ± 2.8%, (b) 60.8 ± 4.6%, (c) 64.8 ± 2.3%. (b) beats (a) on success (+4.5 points, CI 2.0 to 7.0) but is slightly worse on the weighted cost J (ratio 1.020, CI 1.004 to 1.035). (c) vs (a) and (c) vs (b): no significant J difference. `shape10`: no effect (validation return 2.927 vs 2.886, seed spread 0.255).

**What to read (arXiv Letter).**

| Read | Where | Why |
|---|---|---|
| Abstract | p. 1 | the whole message |
| Problem set-up, Fig. 1 | p. 2 | swimmer speed, start and target regions, success radius |
| "Navigation Using Deep RL" | p. 2-3 | flow-blind / vorticity / velocity swimmers; relative position |
| **Reward, eqs. (3)-(4), Fig. 2** | p. 3 | −dt + 10 × progress + bonus |
| **Success rates, Figs. 3-4** | p. 4 | 1.3 / 39.4 / 47.2 / 99.9% |
| **Comparison with optimal control, Figs. 5-6** | p. 5 | RL 15-23% slower on three examples |
| Conclusion | p. 6 | limits: 3-D flow, sensor errors |

**Skip:** the reference list. The Letter is short; all of it reads in 20 minutes.

**Limits / not done.** My effect is far smaller than theirs (56 → 65% vs 39 → 100%), probably because my straight line already reaches 57.5% and my currents beat the glider only in parts of the map. Vorticity and history variants were not run. Different algorithm (PPO), different flow, and an energy term they do not have. No variant learned to use the glide.

**Sentences I can say in a viva.**

1. Gunnarson and colleagues trained a fixed-speed swimmer with deep reinforcement learning to cross an unsteady vortex street to a target.
2. Their main experiment changes only what the swimmer senses: relative position, plus local vorticity, plus local velocity.
3. Success was 1.3 percent for the naive policy, 39.4 flow-blind, 47.2 with vorticity and 99.9 with local velocity.
4. Their explanation: with simple dynamics, the local velocity almost determines where the swimmer will be next.
5. They give relative, not absolute, position so the agent cannot memorise the flow.
6. Their reward is minus time plus ten times progress plus a goal bonus, so maximising return means minimising travel time.
7. Against an optimal-control route that knows the whole flow, their learner was 15 to 23 percent slower on three examples, which is three examples, not a distribution.
8. I repeated the observation study on my maps: flow-blind, plus local current, and full, three seeds each.
9. I got the same order, 56.3, 60.8 and 64.8 percent, but with much smaller steps.
10. So I confirm the direction of their result, not its size, and like them I find the local learner stays behind a planner that knows the flow.

## B3. Mecanna, Loisy & Eloy 2025: "A critical assessment of reinforcement learning methods for microswimmer navigation in complex flows"

Eur. Phys. J. E 48, 58 (2025); arXiv 2505.05525. <https://doi.org/10.1140/epje/s10189-025-00522-2>. Free. Code: github.com/C0PEP0D/RLflow.

**What the paper did.**

- Defined a clean test: an agent swimming at fixed speed in a partly observed flow must travel as far as possible in one direction.
- A near-optimal analytic policy that uses only local information is known ("surfing"), so there is a strong baseline.
- Trained Q-learning, A2C and PPO in three flows (Taylor-Green vortices, ABC flow, 2-D turbulence), ten seeds each.
- Found Q-learning and A2C poor or unreliable; PPO matches surfing, but only with a careful recipe and tuned settings.

**Key idea for me.**

- Compare the learner with a strong baseline that has the **same information**. That is where my compensated rule comes from.
- PPO needs a careful recipe: parallel environments, advantage estimation (GAE), observation normalisation, learning-rate annealing, a KL limit, a small clip, small separate networks, keep the best agent, many seeds.
- "Performance is highly sensitive" to some settings (learning rates, GAE).

**What I implemented and how.**

- Always on from the buoyancy model onwards: observation normalisation (VecNormalize), linear learning-rate decay, target KL 0.02, checkpoint selection on validation maps every 200k steps, 3-5 seeds (`src/glider_rl/train.py`), and the `compensated` local rule as the fair baseline (`src/glider_rl/baselines.py`).
- Six tuning configurations, judged on validation maps only (`E_TUNE` in `src/glider_rl/experiments.py`): `clip01` (clip 0.1), `ent` (entropy 0.005), `std` (initial action std 0.37, the best), `mecanna` (clip 0.1 + separate actor 2 × 40 and critic 2 × 100), `shape10` (reward ×10), `gain3` (glide-action gain ×3).
- Not copied: separate learning rates (1e-4 actor, 1e-3 critic), GAE λ = 1.0, their von Mises-Fisher actor, the 10-seed protocol.
- Results (`results/e_val_configs.csv`, `e_paired.csv`): validation return std 3.063, shape10 2.927, clip01 2.773, mecanna 2.744, ent 2.716, gain3 2.591, reference 2.886 ± 0.255. The best gain (+0.18) is smaller than the seed spread. Mean glide 22.8-23.3° in every configuration (midpoint 23.0°). Best configuration on test: 67.5 ± 2.9% (5 seeds) vs planner 87.5%; J vs the untuned reference 0.967 (CI 0.952 to 0.986).

**What to read.**

| Read | Where | Why |
|---|---|---|
| Abstract, Introduction | p. 1-2 | the message |
| 2.1 Problem, **2.2 Analytical baselines (naive, surfing)** | p. 3-4 | the strong local baseline |
| 3 RL methods, esp. the PPO paragraph | p. 6-8 | the list of PPO techniques; "tuning is essential" |
| **Table 3** (best policies) | p. 8 | PPO 1.62 / 2.35 / 1.51 vs surfing 1.48 / 2.08 / 1.51 |
| 4.1 Robustness over training trials, Fig. 4 | p. 8-12 | seed variance; Q-learning depends on a lucky seed |
| 5 Conclusions | p. 13-14 | PPO matches near-optimal behaviour |
| **Appendix A, Tables A1-A2** | p. 16-17 | the actual hyper-parameters (actor 2 × 40, critic 2 × 100; clip 0.1; entropy 0; target KL 0.02) |

**Skip:** flow definitions and trajectory figures beyond a glance, the surfing derivation, the references.

**Limits / not done.** No configuration moved the glide; the best gain is within seed noise. The `split` diagnostic (PPO sets only the glide, the rule steers) was worse than the rule itself (success −4.5 points, J 1.055). Separate actor/critic learning rates were not tried.

**Sentences I can say in a viva.**

1. Mecanna and colleagues test RL methods on a microswimmer task where a near-optimal local policy is known analytically.
2. They compare Q-learning, A2C and PPO in three flows with ten seeds each.
3. Q-learning and A2C do poorly or depend on a lucky seed; PPO matches the analytic "surfing" policy.
4. The point is that PPO reaches that level only with a careful recipe: normalisation, annealing, a small clip and tuned settings.
5. I took three lessons: compare with a strong baseline that has the same information, use several seeds, and train PPO carefully.
6. So I built the compensated rule, which uses only the local current like the learner.
7. I added observation normalisation, learning-rate decay, a target KL of 0.02 and checkpoint selection on validation maps.
8. I tried six documented tuning configurations; the best improved validation return by 0.18, less than the 0.25 spread between seeds.
9. None of them moved the glide angle away from the 23-degree midpoint.
10. So the recipe made PPO behave, but it did not close the gap to the planner or teach the glide.

## B4. Johannink et al. 2019: "Residual Reinforcement Learning for Robot Control"

ICRA 2019, pp. 6023-6029; arXiv 1812.03201. <https://ieeexplore.ieee.org/document/8794127/>. Free on arXiv.

**What the paper did.**

- Many control problems have a part a hand-written controller solves well (move the arm to the right place) and a part that is hard to model (contact, friction).
- Keep the hand-written controller and train RL only for the **residual**: the executed action is the controller's action plus a learned correction, `u = π_H(s) + π_θ(s)` (Algorithm 1).
- Shown on a real block-assembly task with a robot arm (and in simulation): far fewer samples than learning from scratch. They use TD3 and say the idea works with any RL algorithm.

**Key idea for me.** The learner starts from a decent controller and only has to learn an improvement. Exploration is safer, and a weak, noisy learning signal starts at a good point instead of at random.

**What I implemented and how.**

- `env.action_mode: residual` (`src/glider_rl/env.py`): the environment computes the compensated rule's action, then adds the learned correction: heading change + a₀ × 15° (clipped to the 30° per step limit), glide + a₁ × 4° (clipped to 18.9-27.2°).
- The policy's last layer is zero-initialised (`ppo.zero_init_action` in `train.py`), so the untrained agent **is** the rule. A test checks this (`tests/test_residual.py`).
- Discount 0.999 and γ-correct potential shaping (`env.reward.potential_gamma`), fixing a discount mismatch found in the glide diagnosis.
- I always call it **Residual RL (hybrid)**: a rule plus a learned correction, not RL from scratch. Johannink used TD3 on a real robot; I used PPO in simulation.
- Final run: 11 runs × 2M steps (energy weights 0 / 1 / 4 with 3 / 5 / 3 seeds), evaluated once on fresh maps 800000-800199 (`results/i2_summary.csv`, `i2_criteria.csv`, `i2_per_run.csv`, per-run notes in `docs/RESIDUAL_RUNS.md`).

| Energy weight | J ratio vs rule [95% CI] | Success vs rule | J ratio vs planner | Success vs planner |
|---|---|---|---|---|
| 0 (time only) | 0.981 [0.962, 1.002] | +3.3 points | 1.142 | −35.7 points |
| 1 (main) | 0.987 [0.972, 1.001] | +2.3 points | 1.177 | −33.2 points |
| 4 (energy ×4) | 0.993 [0.979, 1.004] | +2.3 points | 1.233 | −32.2 points |

- Over the 11 runs the J ratio vs the rule is 0.971 to 1.002 (9 below 1). Success at the main weight: hybrid 56.8%, rule 54.5%, Plain RL 70.8%, planner 90.0%.
- "Glide learned": **NO**. The glide gap between weights 0 and 4 is 3.6°, but the rule alone moves 4.1°; the learned part changed it by −0.5°. The main-weight J (0.987) also misses the pre-registered 0.98 bar.
- An earlier one-seed, 1M-step run gave J 0.970 on maps 700000-700199; with five seeds that turned out to be the lucky end of the spread.

**What to read.**

| Read | Where | Why |
|---|---|---|
| Abstract, Introduction | p. 1 | the idea in a paragraph |
| II-B "Interpretation as an RL problem" | p. 2 | how the problem is cast |
| **III-A "Residual RL" and Algorithm 1** | p. 3 | u = π_H(s) + π_θ(s); "independent of the RL algorithm" |
| IV-A, V, VI-A to VI-C, Figs. 3-5 | p. 3-6 | sample efficiency, environment changes, control noise |
| VIII Discussion | p. 7 | limits |

**Skip:** the robot and block-assembly set-up details, related work, references.

**Limits / not done.** Not significant at the main weight (CI reaches 1.001). Never beats the planner. A ±15° correction per step cannot change the rule's route, and route choice is where the planner wins. A residual on the planner itself was not tried. Weights 0 and 4 have only 3 seeds.

**Sentences I can say in a viva.**

1. Johannink and colleagues split a control problem into a part a conventional controller solves and a residual that RL learns.
2. The robot executes the sum of the controller's action and the learned residual.
3. On a real block-assembly task it needs far fewer samples than learning from scratch.
4. They use TD3 and say the idea does not depend on the RL algorithm; I used PPO.
5. On my glider the compensated rule is the hand-written controller, and PPO learns a bounded correction: at most 15 degrees of heading and 4 degrees of glide per step.
6. The last layer starts at zero, so before training the agent is exactly the rule.
7. I call it residual RL, a hybrid, because it is a rule plus a learned correction, not RL from scratch.
8. With five seeds at the main weight it is about 1.3 percent cheaper than the rule on the weighted cost, which misses my pre-registered 2 percent bar, with 2.3 points more success.
9. It stays far behind the planner and 14 points below plain RL on success, because it inherits the rule's route.
10. The glide changes with the energy weight only because the rule does, so I do not claim that it learned the glide.

---

# Part C. Supporting and related papers that were not implemented: what to say if asked

| Paper | Honest status | What to say |
|---|---|---|
| **Yang et al. 2022** (#2) | **Supporting source**, read in the parts used: cycle-energy structure (hotel × time + fixed + pump), pitch limits 6-20°, hotel range 0.5-3.5 W, Petrel-L cycle numbers (the only independent check: 4-9% off), Fig. 10a range-per-energy points used to fit one constant. | "I used Yang's structure and numbers to build and check the energy model; I did not implement their segmented control strategy." |
| **Rudnick & Cole 2011** (#12) | **Abstract only** (paywalled). 0.26 m/s, 1000 m dive, 5.6 h, 5.3 km per cycle, used to calibrate speed. Equal by construction, so not evidence. | "I calibrated my glide speed to the Spray numbers in the abstract." |
| **Hayes et al. 2022** (#26) | **Not applied.** Gated on a pre-registered "glide learned" test (glide must change by at least 3° between energy weights 0 and 4). The two diagnostics moved it 0.24° and 0.30° (`results/e_glide_criterion.csv`); the residual rerun also failed. | "A preference-conditioned policy can only trace a time-energy front if it changes behaviour with the weight. Mine did not, so I did not run it. It is a next step." |
| **Zhang et al. 2025** (#17) | **Found, not implemented in the final work.** Paywalled, not read. I found its public code (no licence, so nothing copied), wrote my own look-ahead observation on the side branch `zhang-lass`, pre-registered it and started 9 runs; the cloud machine stopped before any run finished, so nothing was evaluated. | "It is the closest method to my gap. I started a trial but did not complete it, so I report no result." |
| **Braghin et al. 2026** (arXiv 2607.13553, not in the 30) | Read in full; not implemented. TD3 in a double gyre with five observation sets; velocity history best (~71%); giving global gyre parameters hurt. | "It supports the observation-design idea and is context for using a double gyre as my held-out field." |
| **Jing et al. 2025** (#6) | Abstract only. Energy-optimised glider paths comparing A*, MPC and RL; >51% better than a non-optimised path. | "The closest published match to my design; their gain is against a non-optimised path, not against a strong planner." |
| **Zhou et al. 2026** (#8) | Abstract not retrieved; page record only: SAC with current forecasts, simulation and sea trials. | "It shows RL glider planning with forecasts exists and has been tried at sea; I know only the page record." |
