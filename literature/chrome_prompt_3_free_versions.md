# Prompt 3 for Claude in Chrome: find legal free versions of the paywalled papers

Paste everything inside the block. (Historical: the paper numbers in this prompt are from pack v4. In v5, papers #9 to #12 were replaced and #13 to #17 renumbered; see `papers_table.md`.)

```
ROLE
You are a research assistant with access to my browser. I need a free, legal PDF or full-text link for each paper below. Open each link yourself and check it; never guess a URL. Use only legitimate sources (publisher open access, author or institutional copies, preprints, repositories, ResearchGate author uploads). Do NOT use Sci-Hub, LibGen or any other shadow library or pirate site, and do not try to bypass logins or paywalls.

METHOD (for each paper, try in this order and fall back if one fails)
1. UNPAYWALL EXTENSION: open the paper's publisher page. If the Unpaywall tab/lock appears on the right edge of the page and is green, click it, open the free version it points to, and fetch the PDF or full-text page from there.
2. GOOGLE SCHOLAR: search the exact title in quotes. Check the [PDF] link on the right of the result and click "All N versions" for repository, preprint or author-site copies.
3. RESEARCHGATE (www.researchgate.net): search the exact title. If a full-text PDF is shown as available (uploaded by the authors), open it. Do NOT click "Request full text" or message anyone without asking me.
4. OTHER LEGAL SOURCES: arXiv, the authors' university or lab pages, institutional repositories (e.g. eScholarship, DSpace, HAL, CORE), Semantic Scholar's "PDF" link, the publisher's open-access or accepted-manuscript page, and Google Drive/Dropbox links that authors themselves posted.
5. If still nothing, mark "no free legal version found" and tell me which library access would be needed (publisher, DOI).

VERIFY EACH FOUND PDF
- The PDF's title, authors and year must match the paper below. If it is a different paper, a different version, or a similar title, say so clearly.
- Record the version: published version / accepted manuscript / preprint.

PAPERS TO FIND (number = number in my literature table)
1. Model-based feedback control of autonomous underwater gliders, Leonard & Graver, IEEE JOE 2001, doi 10.1109/48.972106 (candidate free copy: https://naomi.princeton.edu/wp-content/uploads/sites/744/2021/03/LeoGraJOE01.pdf, verify it)
2. Optimal Matching Analysis of Net Buoyancy and Pitching Angle for Underwater Gliders, Yang et al., China Ocean Engineering 2022, doi 10.1007/s13344-022-0062-3 (candidate: sciengine.com PDF, verify it)
3. Energy Optimization Methodologies for Underwater Gliding Robots: A Comprehensive Review, Jing et al., IEEE Trans. Systems, Man, and Cybernetics: Systems 2026, doi 10.1109/TSMC.2026.3712142, https://ieeexplore.ieee.org/document/11618570/
4. Recent advances in path planning for underwater gliders: A comprehensive review, Zhang et al., Ocean Engineering 299:117166, 2024, doi 10.1016/j.oceaneng.2024.117166
6. An Energy-Optimized Path Spatiotemporal Planning for Underwater Gliders, Jing et al., IEEE TCST 33(6), 2025, doi 10.1109/TCST.2025.3573585
7. Path Planning for Transoceanic Underwater Glider Based on Hybrid Reinforcement Learning Algorithm, Li et al., IEEE Internet of Things Journal 2025, doi 10.1109/JIOT.2025.3576911
8. Reinforcement learning-based path planning for underwater gliders using ocean current forecasts, Zhou et al., Ocean Engineering 353:124736, 2026, doi 10.1016/j.oceaneng.2026.124736
9. Energy-optimal motion planning of underwater gliders accounting for seabed topography and ocean currents, Hu et al., Ocean Engineering 288:116008, 2023, doi 10.1016/j.oceaneng.2023.116008
10. Three-dimensional path planning for underwater glider using safe reinforcement learning, Chen et al., Ocean Engineering 354:124997, 2026, doi 10.1016/j.oceaneng.2026.124997
11. Synthesis optimization of underwater glider motion parameters based on the total energy consumption model, Tian et al., Ocean Engineering 297:117103, 2024, doi 10.1016/j.oceaneng.2024.117103
16. Efficient navigation in vortical flows based on reinforcement learning and flow field prediction, Zhang et al., Ocean Engineering 327:120937, 2025, doi 10.1016/j.oceaneng.2025.120937 (the code is at github.com/piao233/FieldNav-LASS; look for a preprint or author copy too)
17. Observability-Based Energy Efficient Path Planning with Background Flow via Deep Reinforcement Learning, Mei, Kutz, Brunton, IEEE CDC 2023, doi 10.1109/CDC49753.2023.10383428 (candidate: a Google Drive link listed on Google Scholar; verify it)
22. Residual Reinforcement Learning for Robot Control, Johannink et al., ICRA 2019, doi 10.1109/ICRA.2019.8794127 (candidate: arXiv 1812.03201; confirm it is the same paper and say whether it is the preprint)
24. Going with the flow: a graph based approach to optimal path planning in general flows, Kularatne, Bhattacharya, Hsieh, Autonomous Robots 42(7):1369-1387, 2018, doi 10.1007/s10514-018-9741-6 (candidate: https://scalar.seas.upenn.edu/wp-content/uploads/2019/04/Kularatne_AURO2018.pdf, verify it)
25. Regularizing Action Policies for Smooth Control with Reinforcement Learning, Mysore et al., ICRA 2021, doi 10.1109/ICRA48506.2021.9561138 (look for an arXiv preprint)
26. A practical guide to multi-objective reinforcement learning and planning, Hayes et al., Autonomous Agents and Multi-Agent Systems 36(1), 2022, doi 10.1007/s10458-022-09552-y (check whether the Springer page is open access)

ALREADY HAVE (skip): #20 Navigating Underactuated Agents by Hitchhiking Forecast Flows (I have the eScholarship PDF).
NOTE ON #3: I was given a ResearchGate link for "Development and Control of Underwater Gliding Robots: A Review". That is a DIFFERENT paper from #3 (Energy Optimization Methodologies...). Treat it as a separate extra review: record its authors, year, venue and DOI if you can open it, and still search for the real #3.

OUTPUT
1. Files if you can: free_versions.csv and free_versions.md (UTF-8, clickable links), and optionally the PDFs you could download in one folder (a zip is a bonus).
2. If you cannot create files, paste the CSV in one code block and the Markdown table in a second.
Columns: number | title | free link (direct PDF if possible) | landing page | source type (publisher open access / Unpaywall / Google Scholar version / ResearchGate author upload / author or institutional repository / arXiv / other) | version (published / accepted manuscript / preprint) | title and authors match? (yes/no, with a note) | method that worked (1 to 4) | notes.
3. A list of papers with "no free legal version found", with their DOI links, and which methods you tried for each.
4. At the end, say which methods and hosts failed or blocked you.

RULES
- Open each link before reporting it; do not report a URL you did not open.
- Do not log in to anything new, buy anything, send any request to authors, or change settings.
- Do not use Sci-Hub or any other pirate site; if only such a source has the paper, mark it "no free legal version found".
```
