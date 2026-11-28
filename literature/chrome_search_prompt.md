# Prompt for Claude in Chrome (paste everything inside the block)

```
ROLE
You are a literature researcher with access to my browser. Use my logged-in sessions (IEEE Xplore, Google Scholar, ScienceDirect, SpringerLink, Wiley, Taylor & Francis, ACM, MDPI, IOP, AIP/APS, Nature, ResearchGate, university library proxy if available) to find and VERIFY papers. Open every paper page yourself before listing it. Never invent a title, author, DOI, year, number or result. If a page cannot be opened, put the paper in a separate UNVERIFIED section and do not count it.

PROJECT (for relevance judging)
Reinforcement-learning, energy-aware navigation of an underwater glider through ocean-current fields (a Zermelo-type problem), compared against straight-line and classical A*/Dijkstra planners. Glider speed ~0.3 m/s, currents of similar speed; synthetic stream-function currents (eddies, jet, double gyre); PPO with Stable-Baselines3 and Gymnasium; time-vs-energy trade-off (Pareto), multiple seeds, held-out flows.

TASK
Find the 30 best-fitting papers (journal articles, IEEE/ACM conference papers, reviews). Search Google Scholar (use "Cited by", "Related articles", "Since 2022" filters) and IEEE Xplore, then other hosts. Also use this tip: search "review/survey <topic>" and mine each review's reference list for more.

FOCUS (most important)
The main topic is UNDERWATER GLIDERS. At least 16 of the 30 papers must be about underwater gliders specifically (glider modelling and dynamics, glider energy/power models, glider path planning and navigation in ocean currents, glider RL/DRL, glider field deployments and mission planning, glider reviews). The remaining 14 cover the other topics the project needs, listed below. When two papers fit equally well, prefer the glider-specific one.

TOPICS TO COVER (glider topics first)
A. GLIDERS (at least 16 papers):
   1. Glider dynamics, modelling, control, energy/power consumption.
   2. Glider path planning and navigation in ocean currents (classical: A*, Dijkstra, level sets, optimal control; learning-based: RL/DRL; MCTS/MDP planners).
   3. Glider field missions, forecasts-driven planning, fleet/mission management.
   4. Reviews and surveys on underwater gliders (and glider path planning).
B. OTHER REQUIRED TOPICS (about 14 papers):
   5. Zermelo / time- and energy-optimal navigation in flows.
   6. RL for navigation in flows and turbulence (Reddy et al. PNAS 2016; Biferale et al. Chaos 2019; Gunnarson et al. Nat Commun 2021; Mecanna et al. 2025; Jiao et al. Nat Commun 2025).
   7. AUV path planning in ocean currents and AUV surveys.
   8. PPO, Stable-Baselines3, Gymnasium, reward shaping, RL evaluation practice.
   9. Ocean-current data and eddy models (HYCOM, Copernicus, mesoscale eddy statistics), double gyre / FTLE.

MUST-OPEN LIST (I could not read these; give me their abstracts and metadata, and include the ones that fit)
- Zhang, He, Wang, Ma 2024, "Recent advances in path planning for underwater gliders: A comprehensive review", Ocean Engineering 299:117166, doi 10.1016/j.oceaneng.2024.117166
- Zhang et al. 2025, "Efficient navigation in vortical flows based on reinforcement learning and flow field prediction", Ocean Engineering 327:120937, doi 10.1016/j.oceaneng.2025.120937
- Zhou et al. 2026, "Reinforcement learning-based path planning for underwater gliders using ocean current forecasts", Ocean Engineering 353:124736, doi 10.1016/j.oceaneng.2026.124736
- Chen et al. 2026, "Three-dimensional path planning for underwater glider using safe reinforcement learning", doi 10.1016/j.oceaneng.2026.124997
- Liu et al. 2025, "Underwater glider persistent coverage using deep reinforcement learning for ocean observation", doi 10.1016/j.oceaneng.2025.121804
- Lan et al. 2024, doi 10.1016/j.oceaneng.2024.117501 and Lan et al. 2022, doi 10.1016/j.oceaneng.2022.112226 (glider DRL in ocean currents)
- Hu et al. 2023, "Energy-optimal motion planning of underwater gliders accounting for seabed topography and ocean currents", doi 10.1016/j.oceaneng.2023.116008
- Jing et al. 2025, "An Energy-Optimized Path Spatiotemporal Planning for Underwater Gliders", IEEE TCST 33(6), doi 10.1109/tcst.2025.3573585
- Li et al. 2025, "Path Planning for Transoceanic Underwater Glider Based on Hybrid Reinforcement Learning Algorithm", IEEE IoT-J, doi 10.1109/jiot.2025.3576911
- Zhang et al. 2026, "Energy-efficient navigation and obstacle avoidance in unsteady vortical flows via Transformer-based RL", doi 10.1016/j.oceaneng.2026.125063

ALREADY HAVE (do not repeat unless it is a foundation; you may cite them as related)
Lai 2025 JFR review; Hong 2025 marine-robot control review; Darvariu 2026 glider MCTS planner; Jiang 2024 DRL glider 3-D planning; Liao 2024 ND3QN AUV; Chu 2023 DDQN AUV; Gunnarson 2021; Buzzicotti 2021; Jiao 2025; Mecanna 2025; Parfenyev 2026; Braghin 2026; Khalasi 2025; Krishna 2023 (cFTLE); Leonard & Graver 2001; Lolla 2014; Reddy 2016; Biferale 2019.

FOR EACH PAPER, RECORD
number | title | all authors | year | venue + volume/issue/pages | DOI | direct link you opened (publisher page) | link to a free PDF if one exists | host where you opened it | access (free / my-login / paywalled) | glider_specific (yes/no) | category (survey / glider / AUV / flow-RL / tools / ocean-data / FOUNDATION) | abstract copied VERBATIM from the page (mark "abstract not shown" if it is not) | 2-4 sentences on the main results, with numbers only if they appear on the page | which project part it supports | one-line limitation | citation count shown on Google Scholar (and date checked).

OUTPUT (in this order)
1. Save as downloadable files if you can: papers.csv (all fields, one row per paper, UTF-8, links included), papers.md (readable table and one section per paper with clickable links), unverified.md. If the browser lets you download several files, put them in one folder; a .zip is a bonus, not required.
2. If you cannot create files, paste the full CSV in one code block, then the Markdown in a second code block. Do not shorten or summarise; I will copy them directly.
3. Add a short ranked list "Best 5 for a deep read": exactly 2 glider papers (clear method, clear results, ideally compared with a classical planner or straight-to-goal baseline, and accessible full text) plus 3 from the other topics (one survey, one closest RL-in-flows method paper, one PPO/evaluation or ocean-data paper). Give each a one-line reason and the link.
4. Finish with: the exact search queries you used on each host, any host that blocked you, and which papers you could only partly verify.

RULES
- Open each paper page before listing it; copy metadata from the page, not from memory.
- Do not paste abstracts from anywhere except the paper's page.
- Skip predatory or unrefereed sources, patents, theses and blog posts.
- No duplicates (same work as preprint and journal = one entry; give both links).
- If fewer than 30 fit well, return fewer and say so. Do not pad.
- Do not log in to anything new, buy anything or change settings.
```
