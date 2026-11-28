# Follow-up prompt for Claude in Chrome: papers that help the project reach its goal

Paste everything inside the block.

```
ROLE
You are a literature researcher with access to my browser. Use my logged-in sessions (IEEE Xplore, Google Scholar, ScienceDirect, SpringerLink, Wiley, Taylor & Francis, ACM, MDPI, IOP, AIP/APS, Nature, ResearchGate, university library proxy if available). Open every paper page yourself before listing it and copy metadata and abstracts from the page. Never invent a title, author, DOI, year, number or result. Anything you cannot open goes in a separate UNVERIFIED section and does not count.

GOAL OF THE PROJECT
A glider moves at about 0.3 m/s and ocean currents are of similar speed, so heading straight at the target wastes energy and time. The question is whether a learned policy (reinforcement learning, PPO) can steer to a goal using little time and energy by riding the currents. This is a Zermelo-type navigation problem: 2-D, 50x50 km domain, synthetic stream-function currents (random eddies, a jet, and a held-out double gyre), goal radius 1 km, max 400 steps of 600 s. We compare the RL policy with a straight-line controller and with time-optimal and energy-aware A*/Dijkstra planners, and report a time-versus-energy trade-off over several training seeds.

WHAT WE FOUND (so you know what to search for)
1. RL beats straight-line (success 80% vs 65%) but LOSES to the planner (95% success; RL needs about 10% more time and 5% more energy). The planner sees the whole current field; the RL policy sees only a local 8x8 km patch plus goal direction, so it cannot plan around eddies it has not reached.
2. RL shows no significant energy advantage. Our energy model is hotel load x time plus a turning cost, so energy mostly tracks time and the time-energy Pareto sweep shows no real trade-off.
3. PPO training was unstable at long budgets (6M steps worse than 2M; policy std collapsed, KL spikes). Learning-rate decay plus a target-KL limit helped (85% success) but did not change the ordering.
4. Noisy current observations made RL steering jittery (energy ratio up to 1.64).
5. Training on one fixed map generalised badly to unseen maps.

WHAT WE NEED FROM THE LITERATURE
Find papers, journal articles and conference papers (IEEE and others) that show how to close these gaps. Search these themes, glider-specific work first wherever it exists:

A. GIVING THE POLICY MORE INFORMATION (close the global-vs-local gap)
   - RL with flow forecasts, look-ahead or predicted flow fields as part of the state; coarse global maps as input; learned flow prediction used by an RL navigator (e.g. "look-ahead state space"); forecast-driven glider planning.
   - Memory and partial observability: recurrent (LSTM/GRU) or transformer policies, frame stacking, belief states for navigation in flows.
B. HYBRID PLANNER + RL
   - Residual RL on top of a planner, planner-guided or imitation-pretrained RL (behaviour cloning from A*/Dijkstra, DAgger), RL as local tracker/controller following a global planned path, MCTS/MDP planners with learned value functions, model-based RL or planning with a learned or approximate current model.
   - Classical baselines that are hard to beat: time- and energy-optimal graph search, level-set methods, Hamilton-Jacobi reachability, dynamic programming under forecast uncertainty and replanning.
C. REALISTIC GLIDER ENERGY AND KINEMATICS
   - Glider energy consumption models (buoyancy pump energy, hotel load, sensor and communication load, dive/climb cycle, glide polar, speed versus pitch and buoyancy), energy per profile, range-to-energy ratio, energy-optimal glide strategies in currents, turning cost of a glider (steady turning, heading changes at surfacing).
   - How published glider planners define the energy objective and what values they use.
D. ENERGY-AWARE / MULTI-OBJECTIVE RL
   - Reward design for time-versus-energy trade-offs, multi-objective RL and Pareto fronts, constrained RL (energy budget), potential-based reward shaping, energy-penalty design that avoids jittery actions (action smoothness, action-rate penalties, filtering).
E. PPO STABILITY, TUNING AND TRAINING PRACTICE
   - PPO implementation details that matter (observation and reward normalisation, GAE, learning-rate schedules, target KL, entropy and std control, clip fraction), large-scale PPO studies, curriculum learning, domain randomisation, training on many procedurally generated maps for generalisation, robustness to observation noise (noise-augmented training, domain randomisation).
F. EVALUATION OF RL VERSUS PLANNERS
   - Papers that benchmark RL navigation against classical planners fairly (same information, paired maps, statistical tests), RL evaluation methodology (multiple seeds, bootstrap confidence intervals, performance profiles), and honest negative results.
G. REVIEWS
   - Reviews of glider path planning, AUV path planning with RL, and RL for navigation in flows. Mine their reference lists for more.

HOW MANY AND HOW RECENT
- 40 papers maximum, ranked by usefulness to the goal above.
- At least 28 from 2022 to 2026 (most 2024 to 2026). Older papers only when they are the standard foundation for a technique we would use.
- At least 15 glider-specific or glider-related (gliders, buoyancy-driven vehicles, long-endurance AUVs in currents).
- At least 8 from IEEE venues; the rest from other journals and conference proceedings (Elsevier Ocean Engineering, Applied Ocean Research, Springer, Wiley JFR, Nature/Science family, AIP/APS, MDPI, Frontiers, ICRA, IROS, CDC, OCEANS, NeurIPS/ICLR/ICML for RL practice).
- Include at least 3 papers per theme A to F where they exist; say so if a theme has no good papers.

ALREADY HAVE (do not repeat; you may cite them as related)
Darvariu 2026 glider MCTS planner; Jing 2025 energy-optimised glider planning (A*, MPC, RL); Li 2025 Dijkstra+Q-learning transoceanic glider; Jiang 2024 DRL glider 3-D planning; Lai 2025 AUV path-planning review; Hong 2025 marine-robot control review; Liao 2024 ND3QN; Chu 2023 DDQN AUV; Gunnarson 2021; Buzzicotti 2021; Jiao 2025; Mecanna 2025; Parfenyev 2026; Braghin 2026; Khalasi 2025; Krishna 2023; Reddy 2016; Biferale 2019; Lolla 2014; Leonard & Graver 2001; Zhang et al. 2025 (RL + flow prediction, Ocean Engineering 327:120937); Zhang et al. 2024 glider path-planning review (Ocean Engineering 299:117166).
(For the last two, DO open them and give me their abstracts and what we can reuse.)

FOR EACH PAPER, RECORD
rank | theme (A to G) | title | all authors | year | venue + volume/issue/pages | DOI | direct link you opened | link to a free PDF if one exists | host where you opened it | access (free / my-login / paywalled) | glider_specific (yes/no) | abstract copied VERBATIM from the page ("abstract not shown" if not) | 2-4 sentences on the main results (numbers only if on the page) | HOW IT HELPS US: one concrete change we could make to the project (observation, reward, algorithm setting, energy model, baseline or evaluation) | one-line limitation | Google Scholar citation count (date checked).

OUTPUT (in this order)
1. Save as downloadable files if you can: papers2.csv (all fields, one row per paper, UTF-8, links included), papers2.md (one section per paper with clickable links), unverified2.md. A zip is a bonus, not required.
2. If you cannot create files, paste the full CSV in one code block, then the Markdown in a second code block. Do not shorten or summarise.
3. A ranked "Top 8 to read first": which 3 should be deep-read, with one line each on the single most useful change to try in the project.
4. A short table mapping each project problem (1 to 5 above) to the 2-3 best papers that address it.
5. The exact search queries used per host, any host that blocked you, and which papers you could only partly verify.

RULES
- Open each page before listing; copy metadata and abstract from the page itself.
- Skip predatory sources, patents, theses, blog posts, and unrefereed preprints unless they are clearly important and recent (mark those "preprint").
- No duplicates (preprint and journal version of the same work = one entry with both links).
- If fewer than 40 fit well, return fewer and say so. Do not pad.
- Do not log in to anything new, buy anything or change settings.
```
