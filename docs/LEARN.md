# LEARN: teaching notes, one section per stage

**Papers behind the build.** Four papers are implemented: Leonard & Graver 2001 (glide physics), Gunnarson et al. 2021 (observation study, comparison with a global planner), Mecanna et al. 2025 (fair local baseline, PPO recipe) and Johannink et al. 2019 (residual RL). Yang 2022 and Rudnick & Cole 2011 only supply parameters and calibration numbers. Hayes 2022, Zhang 2025, Braghin 2026 and the rest of `literature/` are read or related only. Details: `docs/WHAT_EACH_PAPER_DID.md`.

## Stage 0: setup

**What was built.** A Python package `glider_rl` (in `src/`), a config file `configs/default.yaml` that holds every number the code uses, a test folder, and a virtual environment with numpy/scipy/gymnasium/stable-baselines3/torch. Nothing is hard-coded: change the YAML (or pass `key=value` overrides) and the whole pipeline follows.

**Key idea.** Reproducibility = same code + same config + same seed => same numbers. Every random map is generated from an integer seed with `numpy.random.default_rng([seed, stream])`.

**Change this and watch.** `python -c "from glider_rl.fields import make_task; from glider_rl.utils import load_config; print(make_task(5, load_config()).start)"` twice: identical output. Change 5 to 6: different start.

**Explain it back.**
1. Why put all numbers in a YAML file rather than in the code?
2. What would break if map generation used the global `np.random` state?
3. Why is the venv not committed to git?

## Stage 1: currents, glider motion, straight-line baseline

**What was built.** Three kinds of synthetic ocean currents (Gaussian eddies + weak drift, a meandering jet, and a time-varying double gyre kept for testing only), the glider motion model, the energy model, and the naive "point at the goal" baseline, plus the first animation (`results/figures/stage1_straight_line.gif`, the glider gets captured by an eddy and times out).

**Key equations.**
- Stream function -> current: `u = dpsi/dy, v = -dpsi/dx`. Any such field has zero divergence (`du/dx + dv/dy = psi_yx - psi_xy = 0`), i.e. water is not created or destroyed.
- Glider: `ground velocity = V (cos h, sin h) + current`.
- Worked example: V = 0.3 m/s heading east (h = 0), current (0, 0.2) m/s north. Ground velocity = (0.3, 0.2), speed 0.36 m/s, track 33.7 deg north of east. In one 600 s step the glider moves (180 m, 120 m). Energy that step with no turn: 0.5 W * 600 s = 300 J.
- Eddy: `psi = A exp(-r^2/2R^2)`; swirl speed peaks at r = R with value A/(R sqrt(e)). Positive A spins counter-clockwise with this sign convention.

**Change this and watch.** In `configs/default.yaml` set `fields.eddies.peak_max_mps: 0.15` (weak eddies) and rerun `python -m glider_rl.animate --map 10006 --methods straight --out results/figures/try`. The straight-line glider now reaches the goal: the baseline only fails when currents are comparable to the glider speed.

**Explain it back.**
1. Why does a stream function guarantee a divergence-free field?
2. A current of 0.4 m/s blows exactly sideways to the glider's desired track. Can the glider hold that track? Why?
3. Why does "point at the goal" fail in a strong eddy even though it always aims correctly?

## Stage 2: classical planner (Dijkstra on a grid)

**What was built.** A grid of points 1 km apart; each point connects to 16 neighbours. For each connection we ask "if the glider points its nose so the current does not push it off this line, how fast does it move along the line?" That gives a travel time per edge. Dijkstra's algorithm then finds the cheapest chain of edges from start to goal. A path-following controller steers along the result.

**Key equation (crabbing).** Want ground velocity along unit vector d. Split the current c into along-track `c.d` and cross-track `c x d`. The glider must cancel the cross part, so the ground speed is
`s = c.d + sqrt(V^2 - (c x d)^2)` (only possible if |c x d| <= V).
Worked example: V = 0.3, current 0.2 m/s straight across the track: s = 0 + sqrt(0.09 - 0.04) = 0.224 m/s, so a 1 km edge takes 4472 s instead of 3333 s. With 0.2 m/s along the track instead: s = 0.5 m/s, 2000 s.

**Finding.** On 100 validation maps the planner reaches the goal far more often (96% vs 65%) and is faster on average, but it is not uniformly better: it is slower on 15 of 65 shared maps and spends more energy on 44 of 65 because its controller makes many small heading corrections, which the (assumed) energy model charges for.

**Change this and watch.** Set `planner.grid_spacing_m: 2500` and rerun `python -m glider_rl.evaluate --split val --methods planner_time --out results/eval/try.csv`: planning is faster but paths get coarser.

**Explain it back.**
1. Why is an edge removed from the graph when the cross-current exceeds 0.3 m/s?
2. Why does the graph node include the arrival direction, not just the grid cell?
3. Why can a time-optimal plan still lose to straight-line on some maps?

## Stage 3: Gym environment and PPO

**What was built.** A Gymnasium environment (`GliderEnv`) that passes `check_env`: each step the agent picks a heading change in [-30, +30] degrees, the simulator moves the glider 10 minutes, and returns an observation (62 numbers) and a reward. PPO from stable-baselines3 learns a neural-network policy from millions of such steps on randomly drawn training maps. Logs: `results/runs/<run>/episodes.csv` (every episode), `progress.csv` and TensorBoard events.

**Key equation (reward).** Per step
`r = -w_t dt/T - w_e e_step/E + k (d_prev - d_now)/d0 (+ bonus / - penalty at the end)`.
Worked example (d0 = 27 km, T = d0/V = 90000 s, E = 0.5 W * T = 45 kJ, w_t = w_e = 1, k = 5): one 600 s step that turns 10 deg and closes 200 m costs time 600/90000 = 0.0067, energy (0.5 + 5*10/180)*600 / 45000 = 0.0104, earns progress 5*200/27000 = 0.037, so r = +0.020. The progress terms telescope: over the whole episode they add up to k*(1 - d_final/d0), so circling can never farm reward.

**Lesson learned here.** The first observation used world-frame vectors; PPO reached only ~5% training success in 300k steps. Re-expressing the same information relative to the goal direction ("is the goal left or right of my nose?", "is the current pushing me along or across my track?") gave ~75% in 200k steps. Representation often matters more than the algorithm.

**Change this and watch.** `python -m glider_rl.train --run try --quick --set env.reward.k_progress=0`: without progress shaping the agent only sees the sparse goal bonus; predict whether it learns slower, then check (not run in this build; watch `episode/success` in TensorBoard: `tensorboard --logdir results/runs`).

**Explain it back.**
1. Why does the progress-shaping term not change which policy is optimal (in the undiscounted return)?
2. Why does the agent need its position in the observation?
3. Why run 8 environments in parallel inside PPO?

## Stage 4: evaluation protocol

**What was built.** A fixed recipe for measuring methods fairly (`docs/EVAL_PROTOCOL.md`, written before any test result existed): separate map sets for training (0-9999), decisions (validation 10000-10099) and final numbers (test 100000-100199); every method runs on the same 200 test maps; RL is trained 5 times with different seeds; numbers come with spreads and confidence intervals; every single episode is saved to `results/eval/*.csv`.

**Key idea: paired comparison + bootstrap.** Compare methods on the *same* maps (map difficulty varies a lot, so unpaired averages are noisy). Bootstrap CI: resample the 200 maps with replacement 2000 times, recompute the mean each time, take the 2.5% and 97.5% quantiles.
Worked example: per-map times (h) 20, 22, 30 -> mean 24. One resample might pick maps (1, 1, 3): mean (20+20+30)/3 = 23.3; another (3, 3, 2): 27.3. The spread of thousands of such means is the uncertainty due to *which maps* we happened to test on. The std over training seeds is a different uncertainty: *which training run* we got.

**Change this and watch.** `python -m glider_rl.evaluate --summarize results/eval/test_main_baselines.csv results/eval/test_main_rl.csv --out /tmp/s.csv`, then rerun with only 20 maps' rows (filter the CSV with pandas): the CIs widen by roughly sqrt(200/20) = 3.2x.

**Explain it back.**
1. Why must test maps never be used to choose hyper-parameters or checkpoints?
2. Why compute arrival time only on maps where every method succeeds?
3. What is the difference between "std over seeds" and "bootstrap CI over maps"?

## Stage 5: experiments (Pareto, ablations, robustness)

**What was built.** Twenty-one more PPO runs answering "what if?" questions, all scored on the same 200 test maps: different time-vs-energy weights (Pareto sweep), agents missing one ingredient (ablations), and the main agent under noisy sensing or in a current pattern it never saw (robustness).

**Key idea: an ablation isolates a cause.** Remove one ingredient, keep everything else identical, retrain with several seeds, and compare. Measured here:
- no current observation: success 66.8% (straight-line 65.5%, full agent 80.8% with the same 3 seeds) -> the whole RL advantage comes from seeing the currents.
- no energy term: success 78.5% but energy 1.72x straight-line (full agent 0.99x) -> without a price on turning, the policy wiggles constantly.
- Worked example of that energy: wiggling +-15 deg every step costs e_turn*|dh|/pi = 5 W * (30/180) = 0.83 W extra on top of 0.5 W hotel, i.e. 2.7x the power in those steps.
- noise on observed currents (std up to 0.3 m/s): success unchanged (~81%) but energy ratio rises to 1.64: the policy averages 26 noisy samples well enough to find the goal, but reacts to the noise with extra turning.

**Change this and watch.** Evaluate the main model with noise on only the patch but not the local current (edit `env._currents`), and see whether the extra turning disappears: that tells you which input the policy reacts to most.

**Explain it back.**
1. Why is "no current observation" the most informative ablation here?
2. Why can success stay flat while energy rises under observation noise?
3. Why does the Pareto sweep show almost no trade-off in this model?

## Stage 6: demos and figures

**What was built.** `python run_all.py` rebuilds every table, figure and animation from saved raw data only (episode CSVs, training logs, recorded trajectories), in ~50 s, with no trained model. Demo maps were chosen by a rule written in `scripts/record_demos.py` *before* looking at them (first validation map where straight-line fails and planner and RL succeed; first validation map where RL fails), so the demo is illustrative, not cherry-picked.

**Key idea: separate "compute" from "present".** Expensive steps (training, evaluation) write raw data once; cheap steps (summaries, plots) read it. Anyone can re-check a number by opening the CSV it came from.
Worked example: `results/summary.csv` row "rl", column `success_mean` = 0.804 is the mean over 5 seeds of the per-seed success rates in `results/eval/test_main_rl.csv` (0.840, 0.810, 0.775, 0.815, 0.780 -> 0.804).

**Change this and watch.** Delete `results/figures/pareto.png` and run `python run_all.py`: it reappears identical. Then edit `COLORS` in `src/glider_rl/plots.py` and rerun: every figure changes consistently.

**Explain it back.**
1. Why save trajectories (.npz) instead of re-running the model each time the GIF is drawn?
2. Why was the demo map chosen on validation maps by a fixed rule?
3. Why does the GIF use only a few shades for the background?

## Stage 7: handoff

**What was built.** `docs/HANDOFF.md` (what exists, how to run, the honest reading, deviations, known issues, unfinished work), plus this file, `STATUS.md` and `ASSUMPTIONS.md`.

**Key idea: say what the numbers do NOT show.** RL beat the naive baseline but lost to the planner; the energy model makes energy track time; one improvement (LR decay + KL limit) was found after seeing test results, so it is exploratory.
Worked example of reading a CI: RL energy / straight-line energy = 0.994, CI [0.975, 1.013]. The interval contains 1.0, so "RL saves energy" is not supported. For the `stable` variant, 0.973 [0.955, 0.992] excludes 1.0: a small (about 3%) but real saving on these maps.

**Change this and watch.** Re-run `python run_all.py` after deleting `results/summary.csv`: every number in HANDOFF.md should be reproducible from the regenerated tables.

**Explain it back.**
1. Why is "RL loses to the planner" not a failure of the project?
2. Why must the `stable` result be confirmed on a fresh map set?
3. Name two assumptions that most limit how far these results transfer to a real glider.

---
### Answers
Stage 0: (1) one place to change, experiments are recorded, no hidden constants. (2) results would depend on call order, so the same seed would not give the same map. (3) it is large, machine-specific and rebuilt from requirements.txt.

Stage 1: (1) divergence = d/dx(dpsi/dy) + d/dy(-dpsi/dx) = 0 because mixed partial derivatives are equal. (2) No: to cancel a 0.4 m/s cross-current it needs a cross component of 0.4 m/s but its total speed is only 0.3 m/s. (3) Aiming is not the same as moving: the current adds a velocity the glider never compensates for, so it is swept around the eddy and its heading keeps chasing a goal it cannot approach.

Stage 2: (1) the glider cannot cancel that cross-current, so it cannot hold that track at all. (2) the turning cost depends on the previous direction; without it Dijkstra could not charge for heading changes. (3) the plan is optimal only on the grid with frozen midpoint currents; the controller then follows it imperfectly (look-ahead, turn limit), and grid paths are slightly longer than a straight line in calm water.

Stage 3: (1) it is a difference of a potential (distance), so its sum depends only on the start and end distance, not on the path taken. (2) leaving the domain is a failure; without position the agent cannot know where the walls are. (3) more varied experience per update (different maps at once) and lower-variance gradient estimates for the same wall-clock time.

Stage 4: (1) the choice would be fitted to those maps, so the reported number would be optimistic and no longer an unbiased estimate. (2) a method that fails hard maps would otherwise look faster just because it is averaged over easier maps (survivorship bias). (3) seed std = how much the result depends on the random training run; bootstrap CI = how much it depends on the particular sample of test maps.

Stage 5: (1) it shows the RL advantage over straight-line disappears without current information, so the agent is genuinely exploiting the flow rather than just steering better. (2) success only needs the average direction to be right; energy counts every small heading change, and noise makes the policy's commanded heading jitter. (3) energy is mostly hotel load x time, so saving time also saves energy; the only independent part is turning, which any positive energy weight already suppresses.

Stage 6: (1) figures become reproducible without the model files (which are not in git) and without re-simulating. (2) choosing the prettiest test map would mislead viewers about typical behaviour and would touch the test set. (3) GIFs have at most 256 colours per frame; a smooth colour map uses them up and the method colours get quantised (orange turned red in an early version).

Stage 7: (1) the planner has global knowledge of the currents; quantifying the gap between local-sensing RL and a full-knowledge planner (and showing RL clearly beats the naive heading) is itself the result. (2) it was designed after the test results were known, so its test numbers may be optimistic by selection; fresh maps give an unbiased check. (3) the assumed energy model (no buoyancy pump, energy ~ time) and the 2D, perfectly known, synthetic current fields (no forecast error, no vertical structure).

---
## Energy-model redesign (buoyancy-pump energy model), 2026-11-28

### D1. The buoyancy model
**What was built.** `src/glider_rl/energy.py`: a glider does not have a propeller; it pumps oil to become slightly lighter or heavier than water (net buoyancy B) and its wings turn the sinking or rising into forward motion. In a steady glide three forces balance: net buoyancy (vertical), lift (perpendicular to the path) and drag (along the path). Leonard & Graver's eq. 39 turns that into: for a glide angle gamma, the angle of attack solves K_D a^2 - K_L tan(gamma) a + K_D0 = 0, and the speed follows from B = C_R(gamma) V^2. Energy per dive cycle = hotel power x cycle time + a fixed part + pump work (pressure x pumped volume / efficiency).
**Key idea.** A steeper glide goes faster horizontally (up to about 35 deg) but goes down and up more often per km, and every cycle costs a pump stroke at 1000 m. So "fast" and "frugal" now pull in different directions; in the legacy model they did not.
**Change this and watch.** `python -c "from glider_rl.utils import load_config; from glider_rl.energy import glide_model; m=glide_model(load_config('configs/buoyancy.yaml')); print(m.summary())"`, then change `buoyancy.hotel_w` to 2.0 in configs/buoyancy.yaml: the gap in energy per km between shallow and steep glides shrinks because time now costs more.
**Explain it back.**
1. Why does B not change the speed in our model, although physically more buoyancy means faster gliding?
2. Why is the shallowest glide not always the most energy-efficient choice when the hotel load is large?
3. What does reproducing L&G Table II in a test prove, and what does it not prove?

### D2. Fairness: same choices, same information
**What was built.** The planner chooses a glide angle per graph edge from 5 levels with the same energy model and weights as RL; it plans on the same 11 x 11 coarse current map that is now part of the RL observation (`fields.CoarseSnapshot`); its path follower and the new `compensated` baseline use only the local current, which RL also sees. The old full-knowledge planner is kept as a labelled "privileged" experiment.
**Key idea.** A comparison only says something about the *method* if the competitors get the same information and the same control options. In Stage 1 build the planner saw the whole 1 km field while RL saw an 8 km patch, so "planner wins" partly measured information, not skill.
**Change this and watch.** `python -m glider_rl.evaluate --config configs/buoyancy.yaml --split val --methods planner_energy planner_energy_full --max-maps 30 --out /tmp/x.csv`: the gap between coarse and true-field planning is the value of fine-scale information.
**Explain it back.**
1. Why is choosing the glide per edge by a simple minimum exact here, while turning cost needed (cell, direction) nodes?
2. What information does RL still have that the coarse planner lacks, and vice versa?
3. Why is the `compensated` baseline the fair "local" counterpart to RL?

### D3. Sanity check against published figures
**What was built.** `scripts/buoyancy_sanity.py` compares model numbers with figures from the papers and labels each comparison as a code check, a calibration target (equal by construction), a fitted quantity, or an independent check; it also varies the assumed parameters.
**Key idea.** Matching a number you calibrated to is not evidence. Only the Petrel-L cycle (a different glider) is an independent check here, and it agrees within about 4-9%.
**Change this and watch.** Set `buoyancy.hotel_w: 3.5` and rerun the script: the energy-per-km advantage of shallow glides disappears, so the trade-off depends on a low hotel load.
**Explain it back.**
1. Which of the sanity-check rows could not have failed, and why?
2. Why does a higher hotel load favour steeper (faster) glides?
3. What would you need to turn "range per energy" into a mission range in km?

### D4. The experiment: does RL beat the planner, and is there a trade-off?
**What was done.**
- 17 PPO runs: 5 seeds at the main weight, plus 3 seeds at each of 4 other energy weights.
- Every final model and baseline was evaluated once on 200 fresh maps, using decision rules written down before looking.
- `results/b_glide.csv` records which glide each method flew.

**Key idea.** A trade-off only exists if some method *uses* it.
- The planner does: ask it for speed and it glides steeply (27 deg, 21 h, 207 kJ); ask it for thrift and it glides shallowly (19 deg, 25 h, 158 kJ).
- RL flew about 23 deg at every weight. That is the middle of its action range, where an untrained policy starts. So it never learned the second action, and it lost to the planner on both time and energy.
- Same information (the coarse map) did not close the gap. The bottleneck is learning, not information.

**Change this and watch.** `python -c "import pandas as pd; print(pd.read_csv('results/b_glide.csv'))"`. Compare planner_energy_r0 ... r16 with rl_r0 ... rl_r16. Then open `results/figures/b_pareto.png`: the planner traces a curve, RL is a cloud.

**Explain it back.**
1. RL succeeds more often than straight-line but "loses" to it under the pre-registered rule. How can both be true?
2. Why is a mean glide equal to the action-range midpoint a warning sign for a learned policy?
3. The planner with the true field is only about 4 points better than with the coarse map. What does that say about why RL loses?

### Answers (energy-model redesign)
D1: (1) the drag scale k is calibrated so the speed at the reference glide is 0.26 m/s for whatever B we assume; B and k only appear as B/k in the speed, so B only matters through the pump energy. (2) shallow glides are slow, and the hotel load is paid per hour; with a big hotel load the time saved by a steeper glide can outweigh the extra pump strokes (Yang 2022 Fig. 4a: the optimal pitch rises with hotel load). (3) it proves the code implements L&G's equations correctly with their coefficients; it does not prove the coefficients describe an ocean glider (ROGUE is an 11 kg lab vehicle).

D2: (1) without turning cost an edge's cost depends only on that edge, so the cheapest glide per edge gives the cheapest path; with turning cost the cost depended on the previous edge's heading, which needs the direction in the node. (2) RL sees a finer 5 x 5 local patch (2 km spacing) every step and the coarse map updated in time; the planner computes a global optimum on the coarse map with a search RL has to approximate. (3) it uses exactly the local current RL can observe and the same glide choices, so beating it shows RL learned more than local current compensation.
D3: (1) the Spray speed and range rows (calibrated / geometric) and the Fig. 10a rows (E0 fitted to them); only how close they are to the fitted line could differ. (2) the hotel load is paid per hour; a faster glide spends fewer hours per km, which offsets the extra pump strokes. (3) the usable battery energy (Yang eq. 12: battery mass x energy density x discharge efficiency), which none of the papers we read gives for a specific glider.
D4:
(1) The rule compares the weighted time + energy objective on maps both solve. RL reaches the goal on more maps and is slightly faster, but it spends 10% more energy, so its objective is worse. Success and efficiency are different questions.
(2) A Gaussian policy starts with mean action 0, which maps to the middle of the range. If the mean never moves, the policy is not using that action, and the glide cannot respond to the weights or to the currents.
(3) Fine-scale information is worth little here; the planner already does well with the same coarse map RL sees. The RL gap is therefore about learning (credit assignment for the glide, small PPO updates, reading the map with an MLP), not about missing information.

## Observation study (did the papers' recipes fix RL?), 2026-11-29

### E1. Gunnarson's observation study on our maps
**What was done.** We trained the same PPO agent with three observations, 3 seeds each, and tested each once on 200 fresh maps (500000-500199):
- (a) flow-blind: where the goal is, nothing about the current;
- (b) the same plus the current right under the glider;
- (c) everything (5x5 patch of currents, own position, coarse map of the whole domain).

**Key idea.** If sensing the flow matters, success should rise from (a) to (c). It does: 56.3% -> 60.8% -> 64.8% (`results/e_summary.csv`). But the steps are small. In Gunnarson's cylinder wake, local velocity took success from 39% to 100%. In our eddies a glider that just points at the goal already succeeds 57.5% of the time, so there is less to gain. A mean you cannot beat by much is a sign that the baseline is strong, not that the agent is clever.

**Change this and watch.** `python -c "import pandas as pd; d=pd.read_csv('results/e_paired.csv'); print(d[d.ref.str.startswith('obs')])"`. Compare the success difference with the J ratio for (b) vs (a). Then look at `results/figures/e_fresh2.png`.

### E2. Tuning PPO for the glide (Mecanna's lesson)
**What was done.** Six small, pre-declared changes, each with 3 seeds, judged only on the 100 validation maps: smaller clip, entropy bonus, smaller initial action noise, Mecanna's separate small networks, reward shaping x10, and a stretched glide action. The winner got 2 more seeds and one test run.

**Key idea.** Every configuration still flies the glide at the middle of its range (22.8-23.3 deg; `results/e_val_configs.csv`). The "best" one (initial std 0.37) wins by less than the spread between seeds, and it varies its glide LESS than the reference. It got a bit better at the task (J ratio 0.967 vs untuned on the test maps) without learning to use the glide. Even with heading taken away (`split`: RL chooses only the glide), PPO chose glides worse than a one-line local rule.

**Change this and watch.** In `results/e_val_configs.csv`, compare `glide_mean_deg` and `glide_within_ep_std_deg` across rows with the planner's 20.7 deg. Then open `results/e_glide_criterion.csv`: 0.24 and 0.30 deg of change between "time only" and "energy x4", where the planner moves 8 deg.

### E3. Why Hayes was not run
A preference-conditioned policy (Hayes 2022) learns one policy for all time/energy weights. It can only trace a Pareto front if the policy changes what it does when the weight changes. We wrote down a test first (glide moves by at least 3 deg between weights 0 and 4, and J is no worse than the local rule). Both diagnostics failed it, so the experiment was not run. Writing the gate down before looking is what makes "not run" an honest result rather than an excuse.

**Explain it back.**
1. Why can an agent be "better on success but worse on J" than another? Give the (b) vs (a) numbers.
2. What does a glide that stays at the action midpoint for every configuration and every weight tell you about where the learning problem is?
3. Why was the best configuration chosen on validation maps and tested once on new maps, instead of picking the best test score?

### Answers (observation study)
(1) J is computed only on maps both agents solve. (b) solves 4.5 points more maps, but on the shared maps it flies faster and spends much more energy (energy / straight 1.19 vs 1.07). Its objective there is 2% worse (J ratio 1.020).
(2) The policy's mean glide never depended on the state or on the weight. The problem is credit assignment for that action under PPO at this budget, not information. The planner, with the same map, moves its glide by 8 deg.
(3) Choosing among 7 configurations by test score would pick partly on luck and overstate the result. Validation picks; the untouched test split measures.

### I1. Residual RL: let the rule drive, learn only the correction (Johannink 2019; residual RL follow-up (first run))
**What was done.** Instead of learning steering and glide from nothing, the agent's action is ADDED to the compensated rule's action: up to 15 deg more or less turn per step, up to 4 deg steeper or shallower glide. The last layer of the policy starts at zero, so before training the agent is exactly the rule. We also made PPO optimise the quantity we score (discount 0.999 and a progress bonus k(0.999 Phi' - Phi) that cannot be farmed). One seed per setting, 1M steps, tested once on 200 new maps.

**Key idea.** A hybrid starts where the rule is, so even a noisy gradient can only make small changes around a decent controller. It worked a little: at the main weight it beats the rule on the objective by 3% (J ratio 0.970, CI 0.949-0.991) with the same success (`results/i_paired.csv`). It did not learn the glide trade-off: the rule already changes its glide by 4.2 deg between "time only" and "energy x4", and the residual reduced that to 3.3 deg. Passing a test "on the letter" while the effect belongs to the base controller is why you should always report what the base alone does.

**Change this and watch.** `python -c "import pandas as pd; print(pd.read_csv('results/i_glide.csv').round(2))"`: compare `residual_rl_hybrid` with `compensated` at each ratio. Then watch `results/figures/i_demo_val10006.gif`: the hybrid's path stays close to the rule's. On this one map (fixed in advance as in observation study, not chosen for the result) it is WORSE than the rule (25.0 h / 218 kJ vs 23.7 h / 178 kJ): a 3% average gain does not mean every map improves.

**Explain it back.**
1. Why does zero-initialising the last layer make the untrained hybrid identical to the rule, and why is that useful for a noisy gradient?
2. The glide criterion passed. Why is that NOT evidence that RL learned the glide here?
3. Why can the hybrid at weight 0 only make the glide shallower?

### Answers (residual RL follow-up (first run))
(1) The action mean is the last layer's output; with zero weights and bias it is 0 for every observation, and residual 0 = the rule's action. The learner then only needs gradient signs for small corrections near a good controller, instead of finding a whole policy from a constant 23-deg start.
(2) The test measures the TOTAL glide; the rule contributes 4.2 deg of weight-dependence by itself and the residual's own shifts were -1.0 and -0.0 deg.
(3) At weight 0 the rule already flies the steepest allowed glide (27.19 deg, the upper limit), so any residual is clipped on the steep side.

### I2. Why one seed is not enough (residual RL follow-up (rerun))
**What was done.** The residual (hybrid) experiment was repeated with 2M steps and 3-5 seeds per weight, on new maps (800000-800199).
**Key idea.** With one seed the hybrid looked 3% better than the rule (J 0.970). With five seeds the average is 1.3% better (J 0.987, CI 0.972-1.001), and it no longer passes the bar written down in advance (0.98). Single runs spread from 0.971 to 1.002 (`results/i2_per_run.csv`). The first seed happened to be near the good end. A pre-registered bar plus several seeds is what keeps a lucky run from becoming a claim.
**Change this and watch.** Open `results/figures/i2_per_seed.png`: one green dot per seed. Count how many dots are below the dashed 0.98 line at weight 1. Then read docs/RESIDUAL_RUNS.md for each run's story.
**Explain it back.** Why does the hybrid succeed less often than Plain RL even though it is never worse than the rule? (Answer: it is tied to the rule's route; a +/-15 deg correction per step lets it steer around a little, but it learned only small corrections, so it inherits the rule's failures on maps where the direct crab route is blocked by currents. Plain RL learned its own routes.)

