# Question-and-answer bank for the viva

About 90 likely questions, grouped by topic, each with a short honest answer you can say in your own words. Numbers come from the files named in brackets (all under `results/` unless stated). Questions marked **(tricky)** are the ones examiners use to test understanding or honesty. Group 18 covers the MATLAB/Octave addendum, including "why Octave and not MATLAB".

The background for every answer is in `LEARN_THE_PROJECT.md`; paper details are in `PAPERS.md`.

**Three rules.**

- If a number is not here, say you would check the results file rather than guess.
- Admit limits first; "I did not test that" is a good answer.
- It is a simulation. Never say the glider "would" do something in the real ocean.

**Labels used.** *Plain RL (PPO)* = the network outputs heading change and glide angle itself and learns from scratch. *Residual RL (hybrid)* = the compensated rule proposes the action and a small learned correction is added. *J* = weighted time + energy cost (lower is better); a *J ratio* above 1 means worse than the reference. *CI* = 95% bootstrap confidence interval over maps.

**Contents.** 1 Objective and motivation (Q1-5) · 2 Glider physics (Q6-10) · 3 Mathematics (Q11-17) · 4 Energy model (Q18-23) · 5 RL and PPO (Q24-29) · 6 Reward design (Q30-33) · 7 Planner (Q34-38) · 8 Evaluation and statistics (Q39-44) · 9 Results (Q45-50) · 10 Glide diagnosis (Q51-54) · 11 Residual RL (Q55-58) · 12 Papers (Q59-63) · 13 Novelty (Q64-65) · 14 Limitations (Q66-68) · 15 Reproducibility (Q69-72) · 16 AI use (Q73-75) · 17 Next steps (Q76-78) · 18 MATLAB/Octave addendum (M1-M14)

## 1. Objective and motivation

### Q1. What is your project in one sentence?

- I studied, in simulation, whether a learned policy (PPO) can steer an underwater glider through synthetic ocean currents faster and with less energy than a straight-line heading, a local rule and a classical Dijkstra planner.
- The answer is mostly no: with the same information the planner wins (87.5% vs 67.5% success on the final fresh maps), and the learned policy never learned to use the glide angle.
- The contribution is an open, CPU-reproducible benchmark with pre-registered tests and an honest negative result.
- Limits: 2-D simulation, synthetic currents, partly assumed energy model, no real-glider validation.

### Q2. Why gliders and why ocean currents?

- A glider has no propeller; it moves at about 0.25 to 0.3 m/s, which is the same order as typical currents (our eddies peak at 0.1 to 0.5 m/s). So the route matters a lot.
- Gliders run for months on a battery, so energy is a hard constraint; two real North Sea deployments in the literature totalled about 3 months and 1000 km (Darvariu et al. 2026, abstract).
- Planning with currents already beats straight-to-goal on real gliders (9.55% significant path-length reduction in a field deployment, same paper), so there is a real problem to study.
- RL is attractive because a learned policy reacts to what it senses; planners need the current field in advance.

### Q3. What exactly was your research question and what did you expect?

- Question: under a glider-scale energy model, can a learned policy that controls heading and glide reach the goal faster and with less energy than straight line and energy-aware planners that get the same information? (`literature/revised_objective.md`)
- Expectation, written before the buoyancy study: not guaranteed; the revised objective says "a better energy model creates a trade-off but does not guarantee that RL wins. We report whichever happens."
- Outcome: the planner wins; RL beats the straight line on success but not on the weighted objective.

### Q4. What is the Zermelo problem, and why not just use a planner?

- Zermelo's problem: the fastest route for a vehicle that moves at a fixed speed relative to a flow (an airship in wind; a glider in currents).
- A planner is excellent when the whole flow is known in advance and fixed. Real gliders have forecasts that are wrong and currents that change, so a policy that reacts to local measurements is attractive (Gunnarson et al. abstract).
- Here the planner is the strong baseline to beat; the project tests whether RL can match or beat it, and it cannot (yet).

### Q5. Why simulation and why synthetic currents?

- No hardware, no field data, no budget; the assignment is a 2-day laptop project (`docs/PROJECT_CONTEXT.md`).
- Synthetic fields come from stream functions, so they are exactly divergence-free and fully reproducible from an integer seed; thousands of different maps can be generated for training and for fresh test sets.
- The price: synthetic eddies and jets are not real ocean data. Real currents have 3-D structure, tides and forecast error.

## 2. Glider physics

### Q6. How does an underwater glider work?

- It changes its buoyancy with an oil pump to become slightly lighter or heavier than the water, so it rises or sinks.
- Its wings turn this vertical motion into forward motion along a slanted path (the glide angle). It tilts by moving an internal mass or by adjusting the buoyancy.
- A typical dive cycle (Spray, Rudnick & Cole): 1000 m down and back in 5.6 h, covering 5.3 km, so about 0.26 m/s horizontally (abstract).
- Energy goes to the pump (mostly), and to the electronics ("hotel load").

### Q7. What is the glide angle and why does it matter for energy?

- The glide angle is the angle of the glide path below the horizontal. Our model allows 18.9 to 27.2 degrees (pitch limits 6 to 20 deg through the glide polar).
- Steeper glide: faster horizontally (0.243 to 0.297 m/s, +22%) but each kilometre needs more dive cycles, so more pump work (7.08 to 9.23 kJ per km, +30%) (computed from `energy.py`).
- That is the time-energy trade-off the legacy model lacked.
- Song et al. 2020 (abstract only) report the glide angle as the most influential parameter on energy, which supports this design.

### Q8. What is a dive cycle and why do you average over it?

- A dive cycle is one dive to depth and climb back, hours long (5.66 h at the nominal glide).
- Our control step is 10 minutes, far shorter. So each step uses the cycle-averaged speed and power at the current glide angle.
- This is an idealisation: in reality the glide angle changes mostly at the turning points and the heading changes at the surface, so a 10-minute control is optimistic. Say so.

### Q9. What is the hotel load and why does it matter?

- The constant power of electronics, sensors and the controller, drawn regardless of motion. We use 0.5 W (Yang et al. 2022 range 0.5 to 3.5 W).
- A large hotel load favours fast glides (time costs energy). At 3.5 W the advantage of shallow glides disappears (`results/buoyancy_sensitivity.csv`).
- So our trade-off depends on a low hotel load; that is a real limit.

### Q10. Why do you say the glider speed is "nearly constant"?

- In a steady glide the speed is fixed by the force balance for a given glide angle and buoyancy (Leonard & Graver 2001): each glide angle has one speed.
- Over our allowed glide range the horizontal speed varies only between 0.243 and 0.297 m/s.
- So a constant-speed kinematic model per glide setting is a reasonable abstraction, but it ignores the vehicle dynamics (the paper's vertical-plane equations) and acceleration.

## 3. Mathematics

### Q11. What is a stream function and why divergence-free?

- psi is a scalar field; the current is u = d(psi)/dy, v = -d(psi)/dx.
- Divergence du/dx + dv/dy = psi_yx - psi_xy = 0 because mixed partial derivatives are equal. Water is not created or destroyed.
- Checked numerically: finite-difference divergence about 1e-15 in my example (round-off), and tests check every field.
- Example: an eddy psi = s A exp(-r^2 / 2R^2) with A = peak R sqrt(e) has swirl speed that peaks at r = R equal to `peak`; for peak 0.4 m/s and R = 8 km the speed at 16 km is 0.179 m/s.

### Q12. Why RK2 and not Euler?

- RK2 (midpoint) evaluates the current at the midpoint of the step, which is second-order accurate. Euler is first-order and drifts in curving flow.
- In my check in an eddy (one 600 s step, one sub-step) Euler is off by 3.6 m and RK2 by 0.02 m; the repo uses 2 sub-steps per step.
- The test `tests/test_fields_dynamics.py` requires RK2 error < 10% of Euler's.

### Q13. Derive the crab heading.

- Let V be the speed through water, c the current, d the unit vector of the wanted ground track. We need V h = s d - c with |h| = 1.
- Split c into along-track c.d and cross-track c x d. The cross part must be cancelled: V sin(angle) = cross.
- Ground speed s = c.d + sqrt(V^2 - (c x d)^2); possible only if |c x d| <= V and s > 0.
- Example: V = 0.26, cross-current 0.2: s = 0.166 m/s, so a 1 km edge takes 6020 s instead of 3846 s; along-current 0.2: s = 0.46 m/s.
- This is the edge cost of the planner and the heading of the compensated rule.

### Q14. Explain the reward function.

- r = -w_time dt / T_scale - w_energy e_step / E_scale + k (d_prev - d_now) / d0, plus +5 at the goal, -5 for leaving the domain, -5 on timeout.
- T_scale = d0 / V (still-water time), E_scale = P_nominal T_scale, so with weight 1 the time and energy terms are of the same size.
- k = 5. Example: a 150 m closing step costs 0.0058 + 0.0058 and gains 5 x 150 / 27,000 = 0.0278, net +0.0162.
- Return = -(weighted time + energy) + shaping + terminal. Maximising it is minimising J, plus avoiding failure.

### Q15. What is potential-based shaping, and why does it not change the best policy?

- A shaping term F = g Phi(s') - Phi(s) with Phi = -d/d0 (negative distance). Ng, Harada and Russell (1999) showed such terms do not change the optimal policy.
- In the undiscounted case the terms telescope: the sum over an episode is k (1 - d_final/d0), so circling gains nothing.
- With discount gamma = 0.99 the term k(d_prev - d_now) is not exactly potential-based; the residual-RL runs corrected it to k (gamma Phi' - Phi) with gamma 0.999.
- In the corrected version the terminal state keeps its true potential so leaving the domain is never rewarded.

### Q16. What does PPO actually optimise?

- It collects a batch with the current policy, estimates advantages (GAE), then maximises the clipped surrogate objective: min(r A, clip(r, 1-eps, 1+eps) A), where r is the new/old action-probability ratio.
- Clipping (eps = 0.2) stops one update from changing the policy too much; target KL 0.02 stops an epoch early if the policy moved too far.
- In the 6M-step legacy run, clip fraction rose from 0.05 to 0.2 to 0.29 and KL spiked to 0.57: updates were large and unstable, and policy std collapsed 0.77 to 0.04.
- LR decay + target KL fixed that (std settled near 0.22, clip fraction about 0.02).

### Q17. What is J and why use it?

- J = w_time T / T_scale + w_energy E / E_scale per episode: the weighted, normalised time + energy cost, equal to minus the time and energy parts of the return. Lower is better.
- It puts time and energy on one scale so that methods can be compared by one number, with the weights chosen up front (1 and 1 at the main weight).
- It is compared as a per-map ratio on maps both methods solve, so a failed episode cannot make a method look cheap.
- Weakness: the weights are a modelling choice; the Pareto sweep shows other weights.

## 4. Energy model

### Q18. What was your first energy model and why did you replace it?

- Legacy: e_step = (0.5 W + 5 W x |heading change| / pi) x 600 s. Straight step 300 J; a 30 degree turn 800 J.
- Energy was about hotel x time, so saving time saved energy: no real trade-off. The Pareto sweep showed little; any positive energy weight only suppressed turning (RL energy 57.5 +/- 7.9 kJ at weight 0 vs 45.2 to 46.3 kJ at all positive ratios).
- Real glider energy is dominated by the buoyancy pump and the hotel load, not turning. So I replaced it with a buoyancy-pump model where the glide angle sets speed and energy per km.

### Q19. Explain the buoyancy-pump model.

- Steady glide (Leonard & Graver): quadratic K_D a^2 - K_L tan(g) a + K_D0 = 0 gives the angle of attack a; speed from B = C_R V^2; horizontal speed v_h = V cos g.
- Cycle: time = 2 d / (V sin g), range = 2 d / tan g, energy = hotel x time + fixed + pump (2 B d / eta).
- Calibrated so v_h = 0.26 m/s and range 5.3 km at 20.67 deg; non-hotel energy per cycle 29.4 kJ from Yang's Fig. 10a.
- Example (20.67 deg): cycle 5.66 h, 39.6 kJ per cycle, 7.47 kJ per km, 1.94 W.
- Steeper glide: faster, more kJ per km.

### Q20. Which parameters are sourced and which are assumed?

- Sourced: polar shape (L&G ROGUE), glide limits (Yang pitch limits), hotel range, 1000 m depth and 0.26 m/s / 5.3 km (Rudnick & Cole abstract), Fig. 10a points.
- Calibrated: drag scale 0.834, fixed energy 8.8 kJ, implied pump efficiency 0.39.
- **Assumed:** net buoyancy 4 N, pump share 0.7, surface time 0, turning cost 0, depth-averaged currents, free oil intake.
- Full table: `docs/ASSUMPTIONS.md`. Missing papers (Song 2019/2021, Asakawa 2016) are in `docs/NEEDS_FROM_USER.md`.

### Q21. How did you validate the energy model?

- Not against a real glider. Against published numbers in two papers.
- Code check: L&G Table II reproduced within 1.6%.
- Calibration (not independent): Spray speed and range exact by construction; cycle time +1.1%.
- Independent check: Petrel-L (a different glider): cycle time +9.1% vs Yang's model and -4.0% vs sea-trial average; speed -8.3% and +4.1%.
- Fitted (not independent): range per energy 10.7% below Yang's Fig. 10a at 0.5 W.
- Say: "It is a physics-informed, partly assumed model; I can say it is consistent with the published numbers I used, not that it is correct for a real glider."

### Q22. Is the time-energy trade-off robust?

- It survives changes in polar, calibration speed, depth and pump share, and shrinks as hotel load rises (+20% energy per km at 1 W, +8% at 2 W) and vanishes at 3.5 W (`results/buoyancy_sensitivity.csv`).
- For the planner it is real: weight 0 to 4 gives 21.0 h / 206.9 kJ vs 25.3 h / 157.8 kJ on 82 common maps.
- So the claim is "under a low hotel load".

### Q23. Why is the turning cost zero?

- No turning-cost source was read (Mahmoudian et al. 2010/2013 were not read).
- Turning in a real glider costs little energy but can cost time and needs a surfacing or a roll manoeuvre, which I do not model.
- A consequence: RL can steer jittery paths for free. In the legacy model (turning cost > 0) noisy observations raised the energy ratio to 1.64.

## 5. RL and PPO

### Q24. Why PPO and not SAC, TD3 or DQN?

- PPO is simple, stable and available in Stable-Baselines3; Mecanna et al. found PPO matched a strong analytic policy in flows while Q-learning and A2C did not.
- Actions are continuous (heading change and glide), which rules out plain DQN.
- I did not compare algorithms; SAC/TD3 were not tried, and that is a limit. (Johannink uses TD3, Gunnarson V-RACER, Zhou SAC.)

### Q25. What does the agent observe and why in the goal frame?

- Legacy 62 numbers (goal distance, heading relative to goal, local current, 5 x 5 patch of currents over 8 x 8 km, time, energy, position, goal bearing); buoyancy adds the last glide and an 11 x 11 coarse current map of the whole domain (5 km spacing): 305 entries.
- Goal frame because the first world-frame version learned only about 5% success in 300k steps; goal-frame gave about 75 to 77%.
- The coarse map is the same information the planner plans on (fairness).

### Q26. Which PPO settings did you use and why?

- 8 environments x 256 steps per update, batch 256, 10 epochs, learning rate 3e-4 decaying linearly, target KL 0.02, clip 0.2, gamma 0.99 (0.999 for residual), GAE 0.95, net 128 x 128, 2M steps (`configs/default.yaml`, `buoyancy.yaml`).
- Reasons: SB3 defaults as a start; LR decay and KL limit after the 6M-step instability; VecNormalize and validation checkpointing from Mecanna's recipe.
- Tuning was limited to six configurations on validation maps.

### Q27. Why 2M steps and why 5 seeds?

- 2M steps: about 20 to 30 minutes per run on one CPU core; the 300k quick check showed learning; 6M was worse in the legacy model.
- In the buoyancy model validation success plateaued at 0.62 to 0.71 from 200k steps and many selected checkpoints are early, so more steps were not obviously helpful (longer training in the buoyancy model was not tried).
- 5 seeds at the main weight, 3 elsewhere because of CPU time; Agarwal et al. recommend reporting uncertainty with few runs, which is what the bootstrap and seed std do.

### Q28. What is VecNormalize and validation checkpoint selection?

- VecNormalize rescales observations with running mean and std (statistics saved with the model).
- Every 200k steps the deterministic policy is run on 100 validation maps; the best-return checkpoint is kept. The test maps are never used for this.
- This avoids reporting the last model when an earlier one was better and avoids choosing on test.

### Q29. What are clip fraction and KL and what did they tell you?

- Clip fraction = share of samples where the ratio was clipped; KL = how far the new policy moved from the old.
- Healthy runs: clip fraction about 0.02, KL below 0.02. In the 6M-step run clip fraction 0.2 to 0.29 and KL up to 0.57 with policy std 0.04 (collapsed exploration): unstable updates, not lack of budget.
- This led to LR decay + target KL (85.0 +/- 2.6% vs 80.4 +/- 2.7%, exploratory; confirmed 85.6 vs 82.4 on fresh maps).

## 6. Reward design

### Q30. Why these reward scales and weights?

- Time and energy are divided by their still-water scales so both are of order 1; progress shaping k = 5 and bonuses of 5 keep the terminal terms comparable.
- Main weight w_time = w_energy = 1; Pareto weights normalised to w_time + w_energy = 2 so that large energy weights do not make leaving the domain attractive.
- These are choices; Gunnarson used a similar form (-dt + 10 x progress + bonus 200 s).

### Q31. How do you prevent the agent from circling or standing still?

- The glider always moves at speed V through the water, so it cannot stand still.
- Progress shaping telescopes, so circling gains nothing and costs time and energy every step.
- Leaving the domain or timeout costs 5.
- A unit test checks that circling gives a negative return (`tests/test_env.py`).

### Q32. Did you test other reward designs?

- Yes, once: `shape10` multiplied the time, energy and progress terms by 10 (Gunnarson's scale): validation return 2.927 vs 2.886 for the reference (seed std 0.255), glide still 22.8 deg: no effect.
- Gamma 0.999 and gamma-correct shaping (tested on Plain RL alongside the first residual run): glide moved 0.19 deg; the earlier proof of concept in the glide diagnosis gave 0.18 deg.
- A per-step glide reward (idea #2 in `docs/GLIDE_IDEAS.md`) was not tried.

### Q33. Why did Pareto weights 0, 0.25, 1, 4, 16 give the same point for 4 and 16?

- At weight ratios 4 and 16 the planner already flies almost the shallowest allowed glide (mean 19.4 and 19.3 deg, `results/b_glide.csv`; limit 18.9 deg), so the two ratios give the same point .
- It shows that the glide range limit bounds the trade-off.

## 7. Planner

### Q34. How does the planner work?

- Grid with 1 km spacing; each cell connects to 16 neighbours; a node is (cell, arrival direction), so turning can be charged.
- Edge cost: time from the crab-heading ground speed, weighted with energy for each of 5 glide levels; the cheapest glide per edge is kept.
- SciPy's Dijkstra finds the cheapest route; a path follower with a 2 km look-ahead flies it using the local current.
- It plans on the 11 x 11 coarse map (same information as RL) in the main comparison.

### Q35. Why Dijkstra and not A*?

- Same optimum; A* only explores fewer nodes. The graph is small enough for SciPy's sparse Dijkstra to run in a fraction of a second per plan (about 0.3 s per plan, `docs/GLIDE_IDEAS.md`).
- The spec said "Dijkstra / A*"; the code implements Dijkstra. Say so if asked.

### Q36. **(tricky)** Why does the planner win?

- It searches the whole map for the cheapest route; RL has to approximate that search with a network that reads 305 numbers.
- It chooses the glide per edge from the same energy model that scores it; it knows the model exactly. RL has to discover it by trial and error.
- Information is not the explanation: with the same coarse map the planner reaches 90.0% (400000 split) and with the true field 94.0%; RL with that map reaches 69.4%. The difference is the route and the glide, not the information.
- The glide diagnosis showed the planner's lead is route choice. On validation maps at weight 1, the planner flying RL's 23 degree glide is even better on the training objective (return 6.57 vs 6.03) than with a free glide (`docs/GLIDE_IDEAS.md`).
- Prior literature: Gunnarson found RL 15 to 23% slower than optimal control on three examples; Parfenyev found 3 to 10% in regular flows and 35 to 75% in turbulent ones. The ordering "planner better" matches.

### Q37. **(tricky)** Is the comparison fair?

- Information: yes by design. Both get the 11 x 11 coarse map and the local current; both use the same 5 glide levels (or action range), energy model, dynamics, turn limit, maps and objective. The privileged planner (true field) is a separate labelled experiment.
- Not equal: the planner is given the exact energy model and cost function to search; RL has to learn them from reward. Also the planner uses a global search with no training budget.
- Our fields are static (eddies, jet), so a snapshot plan is almost exact; in time-varying flows or forecast error the planner's advantage could shrink (Wiggert et al.; not tested).
- Say: "fair in information, not in prior knowledge of the model."

### Q38. Is the planner always better than the straight line?

- No. Legacy validation: planner slower than straight on 15 of 65 shared maps, using more energy on 44 of 65 because its follower turns about 5 times more.
- In the buoyancy study the planner (energy) is 87.5% to 90.0% vs straight 57.5% to 63.0% on success and has a lower J on maps both solve.
- Four of 100 validation maps defeat every method.

## 8. Evaluation and statistics

### Q39. Why separate splits and pre-registration?

- Training maps are used to learn, validation maps to choose design and checkpoints, fresh maps only once for the final number. A test used for tuning gives optimistic numbers.
- I wrote the decision rules in `docs/EVAL_PROTOCOL.md` before the evaluations, and each fresh split was used once; new questions got new splits (400000, 500000, 700000, 800000).
- Where I broke the order I said so: the `stable` variant was designed after seeing test results, so it is exploratory and was re-checked on 200000-200199.

### Q40. What is a bootstrap confidence interval and what does "CI excludes 1" mean?

- Resample the 200 maps with replacement 2000 times, recompute the statistic, take the 2.5% and 97.5% quantiles.
- It reflects uncertainty from which maps were drawn. Example: per-map times 20, 22, 30 give mean 24; resamples give 23.3 or 27.3.
- J ratio 1.171 (CI 1.164 to 1.240) means RL is worse than the planner, and the CI excludes 1, so the difference is unlikely to be map luck.
- CI does not include training-seed uncertainty; that is the seed std.

### Q41. Why are time and energy compared only on maps all methods solve?

- Otherwise a method that fails hard maps looks faster because it is averaged over easy maps (survivorship bias).
- The cost: fewer maps (64 to 120), and the ones left are easy; so success rate is reported separately.

### Q42. What is the difference between the std over seeds and the CI over maps?

- Std over seeds = how much the result depends on the random training run (5 trainings).
- CI over maps = how much it depends on the sample of 200 maps.
- Both matter. For Plain RL at the main weight: 67.5 +/- 2.9% (std over 5 seeds), CI 61.5 to 73.0 (map bootstrap).

### Q43. **(tricky)** Did you correct for multiple comparisons?

- No. I fixed the comparisons and decision rules in advance, but I did not adjust CIs for the many comparisons across the tables.
- The main conclusions (planner better than RL: -20.0 points, CI -26.4 to -13.7) are far from borderline, so correction would not change them.
- Borderline ones (hybrid vs rule, CI 0.972 to 1.001) should be called "small and not significant".

### Q44. Is 5 seeds enough? What about 3 seeds elsewhere?

- 5 seeds give a rough estimate of training variation (seed std 2.3 to 3.5 points). For headline claims I used 5; for weights 0 and 4 and ablations 3.
- Agarwal et al. say report uncertainty rather than hide it. The one-seed residual result shows the risk: 0.970 became 0.987 with 5 seeds.
- The big gaps (20 points) are well outside seed noise; the small ones (1 to 2%) are not.

## 9. Results and negative results

### Q45. What are your main results?

| Method (fresh2 500000-500199, `results/e_summary.csv`) | Success |
|---|---|
| Energy-aware planner (same info) | 87.5% |
| Time planner | 89.5% |
| Plain RL (PPO), best tuned, 5 seeds | 67.5 +/- 2.9% |
| Straight line | 57.5% |
| Compensated rule | 54.5% |

- Plain RL vs planner: success -20.0 points (CI -26.4 to -13.7), J ratio 1.171 (CI 1.164 to 1.240).
- Plain RL vs straight and vs compensated: no significant J difference (1.016 and 1.011), more success (+10.0 and +13.0 points), more energy (ratio 1.097 vs straight).
- Residual RL (hybrid): J 0.987 vs the rule (CI 0.972 to 1.001), planner far better.
- Plain RL never uses the glide (23 deg at every weight).

### Q46. Did RL beat anything?

- On success, yes: it beat straight line and the compensated rule by 10.0 and 13.0 points (fresh2), and in the legacy model it beat the straight line 80.4% vs 65.5%.
- On the weighted objective, no significant difference vs straight and compensated. On the first buoyancy split, straight line was better on J (1.04, CI 1.02 to 1.06).
- It beats the random policy trivially (random 3.0% on fresh2).
- RL clearly depends on seeing the currents: without current observation it is at straight-line level (66.8% vs 65.5%, legacy ablation).

### Q47. **(tricky)** How can RL succeed more often but have a worse objective than the straight line?

- J is computed only on maps both methods solve and combines time and energy. RL reaches the goal on more maps (+6.4 points, CI 3.2 to 9.8 on the first buoyancy split) and is 2.1% faster, but uses 10.3% more energy (steeper glide on average than the straight line's 20.7 deg).
- So the objective is worse (J 1.04) although success is better. Success and efficiency are different questions.
- Same pattern in the observation study: (b) beats (a) on success by +4.5 points but J ratio is 1.020.

### Q48. What are your negative results, and why report them?

- Plain RL loses to the planner everywhere; it never learned the glide; six tuning ideas did nothing; Hayes could not be applied; residual RL gives 1 to 2%; Zhang trial not completed; 6M steps worse in the legacy model.
- A negative result is informative here: it says where the learning problem is (credit assignment for the glide, route choice), not where the information is.
- The pre-registered design means I did not tune until RL won.

### Q49. What about the held-out double gyre?

- Buoyancy model (first split): straight 88.0%, compensated 87.0%, planner 98.0%, Plain RL 91.9 +/- 0.7%; RL beats compensated (J 0.94, CI 0.91 to 0.97) but loses to the planner (J 1.17, CI 1.15 to 1.22).
- Legacy: straight 96.0%, planner 99.5 to 100%, RL 98.8 +/- 0.6%.
- The gyre is easier for every method, and RL generalised to a field type it never saw.
- It is descriptive only (no decision rule).

### Q50. How robust is the policy to noisy observations?

- Legacy model, noise on the observed currents 0.05, 0.1, 0.2, 0.3 m/s: success 80.7, 81.0, 81.0, 80.6% (unchanged), energy ratio 1.15, 1.30, 1.51, 1.64.
- So the policy averages the 26 noisy samples well enough to find the goal but reacts to noise with extra turning.
- Asymmetric: baselines read the true current, so the test perturbs RL only. Not retested in the buoyancy model.

## 10. The glide diagnosis

### Q51. **(tricky)** Why does Plain RL (PPO) ignore the glide angle?

- Short answer: the glide gives it almost nothing to learn at the main weight, and the little signal there is, is buried in noise. It is not a bug and not missing information (`docs/GLIDE_IDEAS.md`, validation maps only).
- **Little to gain:** in still water at weight 1 the cost curve is flat: every glide from 18.9 to 23 deg is within 0.9% of the best; on real maps a perfect glide is worth about 2.5% of J.
- **Noise:** the policy-gradient signal for the glide needs about 189,000 to 356,000 steps for one reliable sign; PPO updates on 2,048 steps. Outcomes (+5 / -5) and later steps swamp a per-step energy difference of about 0.003.
- **Start point:** the Gaussian policy starts at mean action 0 = 23.0 deg, and it never moves; mean glide 22.8 to 23.3 deg in every configuration.
- **Discount mismatch:** gamma 0.99 vs 150 to 400 step episodes points PPO towards the fastest glide at weight 1 while the evaluation prefers about 20.7 deg; but fixing gamma alone did not help (0.18 deg change between weights 0 and 4; 3 needed).
- Say: "I found where the problem is, I did not fix it."

### Q52. What exactly did you test about the glide?

- Six tuning configurations on validation maps (3 seeds each): clip 0.1, entropy 0.005, initial std 0.37, Mecanna networks, shaping x10, glide gain x3. Mean glide stayed 22.8 to 23.3 deg; the best config's gain (+0.18) is below the 0.25 seed std.
- Two diagnostics I asked for: `split` (RL chooses only the glide, heading from the rule) and `discrete` (13 x 5 levels): glide changed 0.24 and 0.30 deg between weights 0 and 4; the threshold was 3.
- `split` is worse than the rule it borrows its heading from (success -4.5 points, J 1.055, CI 1.044 to 1.064): PPO's glide choices are worse than a one-line local rule.
- The glide diagnosis: action-path code reading (no bug), still-water cost curves, discount analysis, gradient SNR, a gamma 0.999 proof of concept (1 seed, 1M steps).
- Not tested: reward rescaling for the glide, a CNN on the map, a per-step glide reward, longer training, other algorithms.

### Q53. Could there be a bug in how the glide action is applied?

- I checked: the glide action goes through a linear map to the glide angle (no tanh squash, no stuck clipping); both speed and power depend smoothly on it over the whole range (`results/h_action_map.csv`).
- VecNormalize touches observations only, not actions or rewards.
- The policy keeps exploring the glide (the glide-dimension std is as large as the heading std in every saved model, 0.15 to 1.08 action units).
- The planner uses the same functions and moves its glide by 8 deg, and the compensated rule varies its glide with the local current, so the dynamics respond to the glide.
- A design issue, not a bug: action 0 is the range midpoint 23.03 deg, 2.4 deg steeper than nominal.

### Q54. Why do you say the glide is "worth little" at the main weight and what does that mean for your conclusion?

- With w_time = w_energy = 1 the normalisation makes the nominal glide the still-water optimum (E_scale = P_nominal T_scale), so there is little to gain by changing it (J ratio 1.009 at 23 deg vs the best).
- At weights 0 and 4 the midpoint costs 7 to 8% of still-water J, and the planner moves its glide a lot; that is where a learned glide should show up and it did not.
- Conclusion: the 20-point gap between planner and RL is a route problem, not a glide problem. The glide is a symptom of the learning difficulty.

## 11. Residual RL (hybrid)

### Q55. What is residual RL and how is it different from Plain RL?

- **Plain RL (PPO):** the network outputs the heading change and the glide angle itself and learns from scratch.
- **Residual RL (hybrid):** the compensated rule proposes the action; the network adds a correction (heading +/-15 deg per step, glide +/-4 deg). The last layer is zero-initialised, so the untrained agent is exactly the rule.
- It is a hybrid of a hand-written rule and a learned correction, not RL from scratch (Johannink et al. 2019).
- Motivation: the rule already has a state-dependent glide; the learner then only needs small corrections, so the noisy gradient starts at a good point.

### Q56. **What are the final residual RL results and why did the preliminary number change?**

- Final (11 runs, 2M steps, fresh maps 800000-800199, evaluated once): main weight J ratio vs rule 0.987 (CI 0.972 to 1.001), success +2.3 points (CI +0.2 to +4.6). At weight 0: 0.981; at weight 4: 0.993.
- Preliminary (1 seed, 1M steps, 700000-700199): J ratio 0.970 (CI 0.949 to 0.991). With 5 seeds single runs range from 0.971 to 1.002, so the first seed was at the lucky end.
- Pre-registered bar: J ratio <= 0.98 with the CI upper bound below 1. At the main weight 0.987 misses it.
- J ratios over the 11 runs: 0.971 to 1.002 (nine below 1, one at 1.000, one at 1.002); every run succeeds at least as often as the rule (+0.5 to +4.0 points), so the gain is small and mostly consistent, about 1 to 2%.
- Lesson: one seed is not a result.

### Q57. Why does the hybrid succeed less often than Plain RL (56.8% vs 70.8%)?

- The hybrid is tied to the rule's route. A correction of +/-15 deg per step lets it steer around slightly, but it learned only small corrections, so it inherits the rule's failures where a direct crab route is blocked by currents.
- Plain RL learned its own routes: 70.8 +/- 3.5% at the main weight on the same maps (fresh4), 14 points above the hybrid.
- On maps both solve the J ratio hybrid / Plain RL is 1.003 (no difference): Plain RL reaches more goals, but not at lower cost on the shared maps.
- The hybrid never reaches the planner's 90.0%: the gap is route choice.

### Q58. Did the residual learn the glide?

- No. The pre-registered "glide learned" test (glide gap between weights 0 and 4 at least 3 deg and the main-weight J part) failed. The gap was 3.6 deg, which passes the 3 deg threshold, but the J ratio 0.987 does not pass.
- And the gap is the rule's: the rule alone moves its glide 4.1 deg; the learned correction changed the gap by -0.5 deg (shifts -0.55, -0.20 and -0.05 deg at weights 0, 1, 4).
- So I do not claim the hybrid learned the glide, and Hayes 2022 is still not applied.

## 12. Papers and literature

### Q59. **(tricky)** Did you read all 30 papers fully?

- **No.** Say: "I read the abstracts of all 30 and read four papers in the parts I used: Leonard and Graver, Gunnarson, Mecanna, and Johannink; plus Braghin in full on 18 November, and Yang 2022 in the parts used for the energy model."
- The three papers for the deep read, per `docs/PAPER_NOTES.md`: Gunnarson, Mecanna and Braghin (the survey planned first was paywalled).
- Six papers are paywalled with no free legal version (#3, #4, #6, #7, #8, #17); the abstracts of #4, #8 and #17 could not be retrieved at all; #9 to #12 I did not read in full.
- The plain-language summaries in `PAPERS.md` are written from abstracts and page records and say so.

### Q60. What did you take from each of the four main papers?

- **Leonard and Graver 2001:** the steady-glide force balance and the speed-versus-glide-angle curve in `energy.py`; Table II reproduced within 1.6%.
- **Gunnarson 2021:** the observation study (flow-blind, plus local current, full): 56.3 / 60.8 / 64.8%; the reward form; the expectation that RL stays behind a planner with global knowledge.
- **Mecanna 2025:** the PPO recipe (normalisation, LR decay, target KL, checkpoint on validation), the six tuning configurations and the strong local baseline (the compensated rule).
- **Johannink 2019:** residual RL, implemented as a hybrid with PPO (the paper uses TD3 on a real robot).

### Q61. Why did you not apply Hayes et al. 2022?

- Hayes' guide motivates a preference-conditioned policy: one network for all time/energy weights, tracing a Pareto front.
- I wrote a gate in advance: the glide must change by at least 3 deg between weights 0 and 4 and J must not be worse than the rule. The two diagnostics failed (0.24 and 0.30 deg), and the residual rerun failed the same kind of test.
- A policy that does not change behaviour with the weight cannot trace a front, so applying it would have been wasted compute. It is a next step once a weight-dependent glide is learned.

### Q62. Why was the Zhang et al. 2025 trial not completed?

- Zhang's PPO with a look-ahead state is the closest method to my gap; the paper is paywalled and I did not read it.
- I read the public code README and key files (no licence file, so no code copied), implemented my own look-ahead observation on branch `zhang-lass` (9 tests), pre-registered it and started 9 runs on 28 Nov.
- The cloud machine stopped before any run finished, and nothing was evaluated. I report nothing from it. The handover note is `docs/ZHANG_TRIAL_HANDOVER.md` on that side branch.
- Say: "I would finish it first with more time; the look-ahead idea attacks the information-and-route problem."

### Q63. How do your results compare with the papers?

- **Gunnarson:** flow-blind 39% to velocity 99.9%; mine 56.3% to 64.8%. Same order, smaller steps; my straight-line baseline already gets 57.5%.
- **Gunnarson (RL vs optimal):** RL 15 to 23% slower on three examples; mine: RL J 1.17 times the planner's, success 20 points lower. Same direction.
- **Parfenyev:** within 3 to 10% in regular flows, 35 to 75% in turbulent flows; not directly comparable.
- **Mecanna:** PPO matches the local heuristic after tuning; mine does not beat the compensated rule on J (1.011, CI 0.980 to 1.044). Different task and objective.
- **Darvariu:** a planner beats straight-to-goal on real gliders; mine too (planner 87.5% vs 57.5%).
- Say that setups differ and the numbers are not directly comparable.

## 13. Novelty and what is new

### Q64. **What is new in your work?**

- Not the idea of RL for gliders, not RL for Zermelo, not a new algorithm.
- What I can claim (`literature/novelty_check.md`): an open, CPU-reproducible benchmark that combines glider-scale parameters, an explicit buoyancy-pump energy model with a time-energy sweep, energy-aware classical planner baselines on paired held-out maps with the same information, multiple training seeds and bootstrap CIs, plus a pre-registered negative result and a diagnosis of why PPO ignores the glide.
- Suggested wording: "I did not find a public repository that combines these ingredients."

### Q65. Isn't RL for glider path planning already done?

- Yes: Jing et al. 2025 (A*, MPC, RL for glider energy), Li et al. 2025 (Dijkstra + Q-learning), Zhou et al. 2026 (SAC with forecasts and sea trials), and several others listed in `literature/novelty_check.md`. I cannot say "first".
- My search was limited: GitHub searches were done on 17 and 18 Nov and not repeated; Elsevier and IEEE papers were seen through abstracts or records only; their code was not found, and their overlap may be larger than their abstracts show.
- My difference is the benchmark rigour and the honest negative result, not a better method.

## 14. Limitations

### Q66. What are the main limitations?

- 2-D depth-averaged model with a cycle-averaged speed; no 3-D structure, no tides, no forecast error; synthetic eddies and jets, static except the held-out double gyre.
- Energy model partly assumed (pump share, net buoyancy, turning cost 0, surface time 0); sanity-checked against published numbers, not a real glider; the trade-off vanishes at a hotel load of 3.5 W.
- 10-minute control step, whereas real gliders choose headings at the surface every few hours.
- No mission range in km (no battery source).
- Plain RL and the residual have few seeds (5 and 3 to 5); one algorithm (PPO); tuning limited to six configurations.
- Papers: only four read in the parts used; several energy papers paywalled.
- Some design decisions were taken by the AI assistant while I was not available (recorded in `docs/ASSUMPTIONS.md`); I take responsibility for them and must be able to explain them.

### Q67. **(tricky)** What real glider data would you use?

- For the energy model: sea-trial energy per profile, pump energy versus pressure, hotel load and battery capacity from the papers I could not read (Song et al. 2019 and 2021, Asakawa et al. 2016; list in `docs/NEEDS_FROM_USER.md`), or from a public glider dataset if one has battery or pump energy (none confirmed).
- For the currents: forecast and reanalysis products (for example a Copernicus Marine-type current product, which Li et al. 2025 use in a similar role) and measured depth-averaged currents from glider surfacing positions. This is a suggestion; I have not tried it.
- For validation: a real mission with logged time, position and energy against my model's prediction for the same route.
- Say clearly that I have not used any of it yet.

### Q68. **(tricky)** How would this transfer to a real glider?

- Not directly. First, the energy model would need the real vehicle's polar, pump and hotel numbers.
- Second, a real glider gets GPS and new commands only at the surface (once per dive cycle, about 5.6 h in the Spray numbers; Darvariu's planner replans at each surfacing), so the controller would act every few hours, not every 10 minutes.
- Third, the controller would see forecast currents (with errors) rather than the true field. Wiggert et al. show forecast error is the main difficulty; I did not test it.
- Fourth, safety: depth and collision limits, communications, low battery.
- The practical path: validate the energy model on logged data, then test a planner and a policy on hindcasts with forecast errors in simulation, before any at-sea trial.

## 15. Reproducibility and code

### Q69. Can I reproduce your results?

- Setup: `python -m venv .venv`, `pip install -r requirements.txt`, `pip install -e . --no-deps`. CPU only; tested versions in `requirements.txt`.
- `pytest -q` (about 10 s). `python run_all.py` regenerates all tables, figures and animations from the saved raw results in about 1 minute without any trained model.
- A trained model per headline result is committed in `results/models/` (the five best Plain RL seeds and three residual models) so the demo runs without retraining.
- Retraining is slow: one 2M-step run takes about 20 to 30 minutes; the 11-run residual rerun took about 85 minutes on 4 cores.
- Every per-episode result is in `results/eval/*.csv`; every number in the docs comes from there or from the summary CSVs.

### Q70. How do you know the numbers in your report are right?

- They are generated from the CSVs by scripts; missing values would be written TBD, never invented.
- A full master check traced every claim in the documents to a results file and re-ran the tests and `run_all.py` (`docs/MASTER_CHECK.md`: 72 tests pass; `run_all.py` reproduces every CSV byte for byte).
- Known discrepancies were listed rather than hidden (for example, an early note said 9 of 17 selected checkpoints were early; recomputing from the logs gives 12 of 17). When two files differ, I quote the CSV.

### Q71. What tests do you have?

- 72 pytest tests were reported passing at the last full count (`python -m pytest -q`): fields (divergence, spin sign, determinism), dynamics (zero current arrives at exactly d / V, vector sum, RK2 accuracy, energy never negative), planner, environment (`check_env`, reward bookkeeping, shaping telescopes, circling gives a negative return), energy (L&G Table II, **legacy parity test** pinning the first model's numbers) and residual mode (untrained agent equals the rule).
- Tests protect the physics and the old results from regressions; they do not validate the model against the real ocean.

### Q72. How is randomness controlled?

- Every map comes from an integer seed through `numpy.random.default_rng([seed, stream])` (separate streams for field kind, field, start and goal). The same seed gives the same map.
- Training seeds fix network initialisation and sampling; evaluation uses deterministic (mean) actions.
- Because maps are generated by seed, the splits are just seed ranges (`configs/default.yaml`).
- The TensorBoard event files of the first 5 main runs were incomplete (a git autostash replaced open files mid-run); the CSV logs were recovered in full and are what the figures use. The event files were later removed from the repository (duplicates of `progress.csv`, see `docs/MASTER_CHECK.md`).

## 16. AI-tool use and academic integrity

### Q73. **(tricky)** Who wrote the code?

- Say honestly: "AI coding assistants wrote much of the code and automated the experiments, under my direction. I chose the topic and the research question, asked for the specific extensions (the buoyancy-pump redesign, the glide diagnostics and the Hayes gate, residual RL and its larger rerun, the MATLAB/Octave check), and checked the results against the files."
- Be exact: claim only what is true for you. Some design decisions were taken by the assistant while I was not available; they are recorded in `docs/ASSUMPTIONS.md`.
- Then show understanding: explain the stream function, the crab heading, the glide polar, the reward, the planner and the protocol (`LEARN_THE_PROJECT.md`).

### Q74. Did AI write the report and slides? How did you verify them?

- AI tools helped draft the report, slides and notes. They are generated from the result files by scripts (`deliverables/build_final_report.py`, `build_final_deck.py`), so numbers are copied, not retyped.
- I read them through and changed anything that did not match what I did or understand.
- Verification: numbers traced to files (`docs/MASTER_CHECK.md`), tests and `run_all.py` re-run, every slide and page rendered and checked by eye.
- The report has a one-line AI-assistance acknowledgement; keep it unless the course says otherwise.

### Q75. **(tricky)** Is that not academic misconduct?

- It depends on the course policy; I checked it and follow it. The use of AI is disclosed openly in the report and here.
- The scientific content is checkable: every number traces to a file, every comparison was pre-registered, negative results are reported.
- What I can defend: I understand the model, the methods and the results, and I know their limits. Ask me about any file and I can walk through the equation and the test that checks it.

## 17. What would you do next

### Q76. What would you do next?

- Finish the Zhang-style look-ahead trial (information and route problem), and a residual on the planner (where the gap is).
- A CNN or other architecture to read the 11 x 11 map; longer training in the buoyancy model; other algorithms (SAC, TD3).
- A forecast-error test: planner and learner both see only a noisy forecast (Wiggert et al.).
- A per-step glide reward as a labelled ablation, and only if a weight-dependent glide is learned, Hayes 2022.
- Calibrate the energy model on real data (the papers in `docs/NEEDS_FROM_USER.md`), add a turning cost and a mission range.

### Q77. If you had one more week, what is the most valuable single thing?

- A planner-plus-learner hybrid: residual RL on the planner's heading, evaluated at 3 to 5 seeds on a new fresh split, with the pre-registered rule.
- Reason: the gap is route choice (glide diagnosis) and the planner already has the best routes; the residual starts at 87.5% to 90.0% success and can only improve.
- Expected risk: it may merely reproduce the planner (small gains), which is itself the lesson from the rule-residual result.

### Q78. What would convince you that RL can beat the planner here?

- A learned policy with the same information whose J ratio against the planner has a CI entirely below 1 and whose success is not lower, on a fresh split, with at least 5 seeds (the pre-registered rule).
- A setting where the planner's advantage is weakened: forecast error, time-varying currents, a replanning cost.
- So far the evidence is the opposite: the best hybrid is 1.14 to 1.23 times the planner's J, and plain RL 1.17 times.

## 18. MATLAB/Octave addendum (supplementary)

Code in `matlab/`: `glider_params.m`, `eddy_field.m`, `crab_heading.m`, `simulate_glider.m`, `glider_sim.m`. Run with GNU Octave 8.4.0; **not run in MATLAB**. Numbers from `matlab/results/summary.csv`, `field_check.csv` and `python_reference.csv`.

### M1. Why is there a MATLAB/Octave version when the project is in Python?

- It is a small (about 150 lines), independent re-implementation of the same current field and glider motion in a second language.
- If two separate codes give the same numbers, a typing or sign mistake in either is unlikely. It is a check and an illustration, not the main simulator.
- It contains no RL, no planner, no buoyancy energy model and no 200-map evaluation.

### M2. **(tricky)** Why Octave and not MATLAB?

- I had no MATLAB licence. GNU Octave is free, runs `.m` files and is largely MATLAB-compatible.
- I used only core functions (no toolboxes, no Simulink) and MATLAB-compatible syntax (`%` comments, `end`, no `+=`), so it should run unchanged in MATLAB.
- Say clearly: "I have not tested it in MATLAB itself. It is expected to work, not verified."

### M3. Would the results differ in MATLAB?

- They should not: the code is plain arithmetic (`exp`, `sqrt`, `atan2`, loops) with no toolbox or version-specific function, and both use IEEE double precision.
- Plot appearance could differ slightly (fonts, default colours); the printed table and CSVs should be identical. Untested.

### M4. What does each file do?

- `glider_params.m` holds every number, each with its Python source (file/line or config key).
- `eddy_field.m` returns the current and the stream function; `crab_heading.m` computes the compensating heading; `simulate_glider.m` flies one trajectory (turn limit, RK2, time/path/energy, stop rules); `glider_sim.m` runs the checks, both flights, the table, plots and CSVs.

### M5. How is the current field built?

- From a stream function ψ (sum of Gaussian eddies plus a weak uniform drift), with u = ∂ψ/∂y and v = −∂ψ/∂x. Any field built this way is divergence-free, like the 2-D ocean flow in the main project.

### M6. How did you check that it is divergence-free?

- In theory: ∂u/∂x + ∂v/∂y = ψ_yx − ψ_xy = 0.
- Numerically, on a 51 × 51 grid with central differences (1 m step): u and v match the stream-function derivatives to about 3e-9 m/s, and the divergence is about 2e-13 per second (3.6e-10 relative to speed per kilometre; the Python test requires below 1e-6).

### M7. What is the crab heading?

- The heading that makes the ground velocity point at the goal: solve V(cos h, sin h) + c = s d, which gives s = c·d + √(V² − (c × d)²).
- If the cross-current is stronger than V there is no solution, and the code steers straight against the cross-current, as the Python code does.

### M8. Why RK2 and a turn limit?

- The current changes in space; RK2 (midpoint) uses the current at the half-step position and is second-order accurate. It matches the Python config (`integrator: rk2`, 2 sub-steps per 10-minute step).
- The 30° per step turn limit is the Python config's `max_turn_deg`.

### M9. What is the energy number in the MATLAB output?

- The project's first, assumed (legacy) proxy: (0.5 W + 5 W × |Δh|/π) × Δt, mostly hotel power × time.
- It is not the buoyancy-pump model, so it is not a physical glider energy. It is there only to compare with the same number in Python.

### M10. How do you know the MATLAB code is right?

- The same hand-set field, start and goal, flown through the real Python code (`matlab/compare_with_python.py`), give identical results: straight line 36.67 h, 41.31 km, 67.62 kJ; compensated 23.17 h, 33.43 km, 43.79 kJ.
- The two trajectories agree to 0.0005 m (CSV rounding).

### M11. How does it differ from the Python model?

- Same equations, but one fixed hand-set map instead of seeded random maps, only two heading laws, only the legacy energy proxy, no jet or double gyre, no RL, no planner, no buoyancy model, no statistics.

### M12. **(tricky)** The compensated heading wins in your MATLAB figure. Does that prove it is better?

- No. The eddy layout was hand-picked (a small random search for a layout where both laws succeed and the effect is visible).
- The compensated law uses only the local current and got stuck in other layouts I tried. In the 200-map Python evaluation it is not better than the straight line on success (54.5% vs 57.5%). The valid comparison is that evaluation, with confidence intervals.

### M13. What are the limitations of this code?

- One map, one trajectory per law; a time-invariant field; constant through-water speed; the energy proxy is assumed; success is checked once per 10-minute step; not tested in MATLAB itself.

### M14. If it only matches Python, why show it?

- It is cheap evidence, from a different codebase and language, that the field, the integrator and the crab-heading formula are implemented as described. It adds no new scientific result, and I do not claim it does.
