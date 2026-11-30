# Notes on the deliverables

Regenerate everything: `python deliverables/build_all.py` (needs `pip install python-pptx python-docx pypandoc_binary pillow` besides requirements.txt; LibreOffice is optional and is used for the PDF and the contents page numbers). Every number is read from `results/*.csv` (and a few quotes from `docs/`); a missing value is written TBD, never invented. Files: `Technical_Report.docx/.pdf`, `Presentation.pptx`, `talk_60s.md`, `QA_prep.md`, `STUDY_GUIDE.md`, `HOWTOUSE.md` (also in the repository root).

## Things to check before you submit or present
- **AI-use policy.** The report ends with an editable paragraph "Acknowledgements and use of AI tools" saying that AI assistants were used for coding, experiment automation and drafting under your direction and that you take responsibility for the content. Check your course's AI-use policy and keep, edit or remove that paragraph accordingly.
- Fill in your name, roll number, course and supervisor on the title page of the report and on the title slide.
- The Word table of contents is static text with page numbers from a LibreOffice layout; in Word, right-click the contents and choose Update field.
- The report and slides are written in the first person as your own project. Read them through once and change anything that does not match what you actually did or understand.
- Video playback inside PowerPoint was not tested (no PowerPoint in the build environment); the demo slide gives the MP4 path as a fallback.

## Decisions taken while building
- The "what each paper did" table in the report is parsed from `docs/WHAT_EACH_PAPER_DID.md` (implemented papers) plus a broader table written in `build_report.py` (`PAPER_ROWS`) from `docs/PAPER_NOTES.md`, `literature/papers.csv` and `literature/novelty_check.md`.
- Reading status: full text read for Leonard & Graver, Gunnarson, Mecanna and Braghin; Yang 2022 only in the parts used. All other papers: abstracts or record pages. Braghin et al. is not in `literature/papers.csv`; it is cited from `docs/PAPER_NOTES.md`, whose notes do not record a title, so the reference gives a description.
- Zhang et al. 2025 appears only as related work (found with its public code; not read in full; not implemented). Hayes et al. 2022 is described as considered but not applied, because the pre-registered glide-learned criterion failed (`results/e_glide_criterion.csv`).
- The follow-up diagnosis of the glide control is quoted from `docs/GLIDE_IDEAS.md` and `results/h_*.csv`. If those files are not in the working tree, the generator reads them from `origin/glide-ideas` when that branch is fetched, and otherwise writes TBD.
- The residual-RL section (report 5.9) and slide are generated from `results/i_*.csv`: tables are rendered generically, and the outcome is read from any column whose name suggests a criterion or verdict. If no such file exists the section says TBD. Check this section by eye when the files arrive and adjust the generator if the file layout differs.
- Main demo: `results/figures/e_demo_val10006` (buoyancy model, `results/models/e_best_tune_std_s0.zip` with `e_best_tune_std_config.yaml`). The older `demo_*` clips use my first (legacy) energy model and the small model `main_s0.zip`.

## Discrepancies found while writing
- `docs/HANDOFF.md` says validation success plateaued at 0.62 to 0.71 and that 9 of 17 selected checkpoints are early. Computed from `results/runs/b_*/val_log.csv`: success over all checks ranges 0.55 to 0.71 (first check 0.62 to 0.71), and 12 of 17 selected checkpoints are from 200k or 400k steps. The report uses the computed values.
- `docs/HANDOFF.md` describes the planner's trade-off as "15.6% slower, 31.5% less energy" from paired ratios 0.844 and 1.315. Those ratios are A/B with A = weight ratio 0, so they mean ratio 0 takes 0.844 times the time and 1.315 times the energy of ratio 4. The report quotes the ratios with that direction plus the absolute means.
- The first buoyancy split (400000 to 400199) and the second (500000 to 500199) are different map sets; the report states both and uses the second for the final numbers of the tuned agent.
- `animate` has no style for the `compensated` baseline; `HOWTOUSE.md` says to leave it out. Nothing in `src/` was modified.

## Not done
No Colab, no real-glider data, no new training experiments of my own beyond what is in `results/`.

## Added later
- Naming: the two kinds of RL are named "plain RL (PPO)" and "residual RL (hybrid)" throughout the report, slides, study guide, Q&A, talk and HOWTOUSE; plain "RL" is used only when I describe other papers or RL in general.
- Demos: `deliverables/make_demo.py` records demos whose legends say "plain RL (PPO)" or "residual RL (hybrid)"; `--all-deliverable` rebuilds the five clips in `deliverables/assets/demos/` that the report and slides use. The animations written by `python run_all.py` keep the older legend "RL (PPO)".
- Residual-RL rerun (3 seeds, 2M steps): report Section 5.11 and one slide are generated from `results/i2_per_run.csv`, `i2_summary.csv`, `i2_criteria.csv` and `docs/RESIDUAL_RUNS.md` (a one-line note per run is taken from the first line of that document that mentions the run id). Missing files give TBD. I tested the code path with temporary dummy files, which I deleted. The generator renders the tables generically and does not interpret them; check the section when the real files arrive.

## Visual QA log (slides and report)
Method: rendered the .pptx and the report PDF with LibreOffice, converted to images (80 dpi for slides, 50 dpi for report pages) and looked at every slide and every report page, then fixed and re-rendered. The diagram generator also checks that no label overflows its box.
- Diagrams (report): rebuilt as 2-column box layouts at 12 pt with an automatic overflow check; fixed the overlapping labels in the evaluation-protocol diagram (it now lists train, validation, the four fresh splits, the held-out double gyre and "each fresh split is evaluated once"); fixed a clipped "action" label in the control-loop diagram and clipped box edges.
- Slides: every slide now has 4-7 bullets (14 pt minimum, auto-sized, never shrunk below 14 pt); file paths and commands moved to the speaker notes; the protocol and control-loop diagrams are native, editable shapes. Fixed per slide: slide 2 figure position; slide 7 diagram text size 13 to 14 pt and box sizes; slide 8 table text; slide 9 and the conclusion slide use the same font size in both columns; slide 11 protocol boxes overlapped (the "evaluated once" box sat on "Fresh test 4"); slides 13 and 14 titles wrapped onto two lines and the observation-study table overlapped the bullets; the "Plain Plain RL" duplicated label in a table; the appendix gyre slide bullets touched the table; the rerun slide wording; the residual-demo poster frame was stale (old legend), regenerated.
- Report: checked all 37 pages (tables fit the page width, equations render, captions present). Two cosmetic items left as they are: a table caption paragraph can sit at the bottom of a page with its table on the next page, and some wide tables break across pages.
- Not checked: playback of the embedded videos inside PowerPoint (LibreOffice shows the poster frame).

## Second round: structure, depth and coverage
- Report: still exactly seven top-level sections (front matter and the AI-use note stay before and after as before). Section 1 now has an explicit "Project objectives" subsection (shared text with the slides, `shared_text.py`) and a "Theoretical background" subsection. Added step-by-step derivations (stream-function velocities, RK2 order, crab heading, glide polar and its feasibility limit, energy per metre and why a trade-off appears, reward and shaping, planner edge costs, compensated-rule formula, PPO objective with GAE and the KL limit, residual composition, bootstrap and paired statistics), pseudocode for the environment step, the planner and training, a whole-system block diagram, an observation table, a table of every experiment with its configuration, environment and PPO parameter tables, a per-training-run results table, a sensitivity table, reproduction commands, and separate Limitations and Future work subsections.
- Slides: 50 slides (46 main + 4 appendix) grouped by the report's seven sections, each with a section tag; equations written on the slides with symbols explained; one slide per paper plus "not applied" and "what I did differently" slides; 11 core slides are marked "CORE" in the speaker notes (they total 5:00); all others are marked for reading and Q&A. `COVERAGE.md` maps every report section to its slides (no section is without a slide).
- Equations on slides are plain text (for example "psi", "gamma"), not Word-style equation objects, so they stay editable but are less pretty than in the report.
- Visual QA repeated for the new slides (all 50 rendered and checked) and for the report pages that changed (49 pages): fixed long pseudocode lines that wrapped, numbered lists showing double markers on the objectives slide, a two-line title, unequal column font sizes.

## Visual QA pass, slides 37-50 and report pages 25-49
- Rendered every one of these slides and pages and viewed them (contact sheets plus close-ups).
- Slides 37-50 (glide, closer look, residual preliminary and rerun, demos, conclusion, limitations, future work, references, appendices A1-A4): no overflow, overlap or cut-off text; fonts are at least 14 pt; tables fit. The rerun slide shows TBD until the results land. Demo frames are small but legible.
- Report pages 25-49 (sections 4.4 to 7): tables fit within margins, figures not squashed, equations complete, long tables break across pages with the header repeated.
- Defect found and fixed: inline equation symbols (J, w_e) in dark table header cells were invisible (black on navy). Header cells now use plain text; checked tables 11, 13, 21, 25 and 26.
- Slides 1-36 and pages 1-24 were rebuilt with the same layout and the fix touches only table header text; the layout did not change.
- To repeat after the final results arrive: every slide and page with the residual rerun tables or figures.

## Fixes requested after the full-deck check
- "Every experiment" slide: the tuning-study Maps cell now reads "validation; fresh 500000-500199" and the columns are wider; no cell is truncated (re-rendered and viewed).
- Rerun wording (slide, report Section 5.11 and Table 7, study guide texts): now "11 runs, 2M steps (seeds 0-2 at weights 0, 1, 4, plus seeds 3-4 at weight 1, so 5 seeds at the main weight), fresh maps 800000-800199". This is the design as told to me; the generator still prints TBD for every result until the i2 files exist.
- Text sizes: slide section tags and the appendix table raised to 14 pt; the energy "parameters and sanity checks" slide raised to 17 pt. Body text is at least 14 pt everywhere; the smallest text is 14 pt.
- Still to do when the rerun files land: fill the rerun slide and table from the files, update the preliminary and conclusion slides with the five-seed main-weight result and the rule-driven-glide caveat if it still holds, then redo the visual check of those slides and pages.

## Final regeneration with the finished residual-RL rerun
- Read from results/i2_*.csv and docs/RESIDUAL_RUNS.md: 11 residual RL (hybrid) runs at 2M steps (weights 0/1/4 with seeds 0-2 / 0-4 / 0-2), each evaluated once on fresh maps 800000-800199; the discarded 1.5M-step launch is stated. Hybrid vs rule: J ratio 0.981 / 0.987 / 0.993; main-weight CI 0.972-1.001; glide learned: NO; beats the planner: NO; plain RL 70.8% vs hybrid 56.8% at the main weight.
- Discrepancy to note: the brief says "all 11 runs at or below the rule's J". The per-run file has two runs slightly above 1 (weight 4, seed 1: 1.002; seed 2: 1.000), so the report and slides say "9 of 11 below 1, range 0.971 to 1.002" (computed from the file).
- The supplied per-seed figure has an internal process label in its title, so I redrew it (assets/fig_resid_rerun.png) from i2_per_run.csv and i2_summary.csv. The residual demo was regenerated with the final model (i2_res_r1_s0) and the explicit legend "residual RL (hybrid)"; I did not use the supplied demo file, whose legend I could not check.
- New or changed slides: "Earlier, preliminary: residual RL (hybrid), 1 seed" (no longer core), "rerun: every run" (11-row table; per-run notes in the speaker notes), "rerun: result" (core), "rerun: the glide is the rule's" (figure). Conclusion, limitations, future work, paper 4 slide, experiments table, talk_60s, QA_prep, STUDY_GUIDE and the report (introduction, 5.10 caveat, 5.11, discussion, conclusion item 5, future work, the two-kinds-of-RL table) updated. Core slides remain 11 (5:00).
- Visual QA: report pages 40-53 and deck slides 38-48 rendered and viewed. Fixes: table first-column wrapping ("Compensate d rule") by shortening labels; runs sorted by weight then seed; legend moved below the figure so it covers no data. Other slides unchanged by this regeneration.

## Last polish pass (report layout)
- Final report: 53 pages (counted from the final PDF; earlier figures in this file refer to earlier builds). Deck: 52 slides.
- Fixed: table header rows repeat and rows no longer split across pages; each table's header stays with its first data row and with its caption and lead-in line (no more orphaned "Results." heading or caption at a page bottom); eight points of space after every table; the tuning table header "Configuration" renamed "Config" so it no longer breaks mid-word.
- Tried keeping whole tables on one page, but that left nearly empty pages (57 pages), so I kept only the header-plus-first-row rule.
- Viewed all 53 pages as contact sheets at reading size for page breaks, tables and equations; remaining known roughness: long tables (per-run notes, sensitivity) still break across pages with repeated headers, which is intended.

## Fixes after the repository review
- Report Section 1 now says four implemented papers (Leonard and Graver, Gunnarson, Mecanna, Johannink); the implemented-papers table is titled accordingly. Yang and Rudnick and Cole are described as supporting sources, and Hayes, Zhang and Braghin sit in a separate "supporting sources or looked at but not applied" table. The slides, QA_prep and STUDY_GUIDE already said four.
- HOWTOUSE.md (root is the single source; build_all copies it into deliverables/, so the two are identical): "Plain Plain" fixed, 72 passed, the walkthrough opens e_fresh2.png (87.5% / 67.5%), and the residual demo text names the final i2_res models with i_res as the preliminary fallback. Checked that make_demo.py --kind residual --weight 4 runs.
- Report is now 54 pages (the extra table).
