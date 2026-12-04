# Q&A preparation: 15 likely questions

Answers are short, written in my own voice, and grounded in the results files; numbers are generated.

**1. What is the project in one sentence?**

I studied, in simulation, whether a learned (PPO) policy can steer an underwater glider through synthetic ocean currents faster and with less energy than straight-line steering and classical planners. It is not validated against a real glider.

**2. Why a glider and why currents?**

A glider is slow (about 0.25 to 0.3 m/s) and energy-limited, and currents can be as fast as the glider, so routing through or around them changes both time and energy.

**3. How do you make the currents?**

From a stream function psi, with u = dpsi/dy and v = -dpsi/dx, so the flow is divergence-free. I checked this numerically (largest divergence about 1e-9 per second, which is finite-difference round-off). Families: Gaussian eddies, a meandering jet, and a double gyre used only for testing.

**4. What is the energy model, and is it real?**

A cycle-averaged buoyancy-pump model: steady-glide speed from Leonard and Graver, cycle energy as hotel power times time plus fixed plus pump energy (structure from Yang et al.). Parts are sourced, parts are assumed (pump share, net buoyancy, turning cost). I checked it against numbers in two papers, not against a real glider.

**5. Why did you replace your first energy model?**

My first (legacy) model had energy about equal to hotel power times time, so energy tracked time and there was no real trade-off. The buoyancy model makes a steeper glide faster but costlier per kilometre.

**6. Did plain RL (PPO) beat the planner?**

No. On the final fresh maps (500000 to 500199) with the same information (the 11x11 coarse map), the energy-aware planner had 87.5% success vs 67.5% ± 2.9 for my best tuned plain RL (PPO) (5 seeds); success difference -20.0 (CI -26.4 to -13.7) points; objective ratio plain RL (PPO)/planner 1.171 (CI 1.164 to 1.240). On my earlier split: planner 90.0% vs plain RL (PPO) 69.4%.

**7. Did plain RL (PPO) beat anything?**

My tuned plain RL (PPO) beat straight-line (57.5%) and the compensated heuristic (54.5%) on success (67.5% ± 2.9), but it uses more energy, so on the weighted objective it is not significantly different from either (see the report table of pre-registered comparisons). On my earlier split straight-line was better on the objective (ratio 1.04 (CI 1.02 to 1.06)).

**8. Is the comparison fair?**

plain RL (PPO) and the planner see the same 11x11 coarse map and local current, the planner chooses glide from the same five levels with the same energy model, all on the same maps with the same dynamics. A separate, labelled experiment lets the planner use the true field.

**9. Why did plain RL (PPO) fail?**

Its mean glide stayed 22.9 to 23.4 degrees at every weight (the action-range midpoint is 23.0) and validation success plateaued at once. Six tuning configurations (weak glide signal, action scaling, untuned PPO) did not move the glide (mean glide 22.7 to 23.3 degrees), and two diagnostics failed my glide-learned criterion (glide changed 0.24 and 0.30 degrees between weights 0 and 4, needs 3). A closer look: I found no bug in the action path; at the main weight a perfect glide is worth only about 1 to 3% of the objective; the planner's lead over plain RL (PPO) is mostly route choice, not glide; the glide's learning signal is noise-dominated (roughly 189,000 to 356,000 steps for one reliable gradient, while PPO updates on 2,048); and fixing the discount factor alone did not help (the glide moved 0.18 degrees between energy weights 0 and 4; I needed 3).

**10. Is more training the answer?**

Not by itself: with my first model a 6M-step run did worse than 2M steps because PPO became unstable; learning-rate decay and a KL limit helped modestly. Longer training in the buoyancy model was not tried.

**11. How do you know the results are not luck?**

Test maps were pre-registered and used once; methods run on identical (paired) maps; 95% bootstrap confidence intervals over maps; plain RL (PPO) has 5 training seeds at the main weight (3 elsewhere). Decisions follow a pre-registered rule.

**12. What did you take from Gunnarson and Mecanna?**

From Gunnarson: the reward form with progress shaping, the observation study (flow-blind 56.3% ± 2.8, plus local current 60.8% ± 4.6, full 64.8% ± 2.3; same direction as the paper, much smaller effect) and the expectation that RL stays behind a planner that knows the flow. From Mecanna: the PPO recipe (observation normalisation, learning-rate decay, target KL 0.02, best checkpoint on validation maps), six tuning configurations (none moved the glide) and a strong local-information baseline.

**13. Which papers did you read in full, and which did you implement?**

Read in full: Leonard and Graver, Gunnarson et al., Mecanna et al., Braghin et al.; Yang et al. only in the parts used. Every other paper only through its abstract or record page. Implemented: Leonard and Graver (glide physics), Gunnarson (observation study), Mecanna (PPO recipe) and, as the follow-up, Johannink (residual RL, as a hybrid of a rule and a learned correction), with Yang supporting the energy model. I did not apply Hayes (my criterion failed) and did not implement Zhang (I only found the paper and its code).

**14. What is novel?**

Not the idea of RL for gliders (several papers exist). What I can claim is an open, CPU-reproducible benchmark combining glider-scale energy, classical planner baselines on paired maps and confidence intervals, with an honest negative result. I did not find a repository that does exactly that, but my search was limited.

**15. What would you do next, and what are the limits?**

A residual on the planner (where the gap is: route choice), plain RL retrained with the consistency fix, longer training or a CNN on the map, a per-step glide reward, a forecast-error test, and, only once a glide that depends on the weight is really learned, the multi-objective method of Hayes et al. Calibrate against sea-trial data. My residual-RL result so far: I trained the residual hybrid (rule plus learned correction) in 11 runs of 2M steps (five seeds at the main weight) and evaluated each once on fresh maps 800000 to 800199. At the main weight its weighted cost is slightly below the compensated rule's (J ratio 0.987 (CI [0.972, 1.001]); 9 of 11 runs below 1; success 2.3 points higher). My earlier one-seed result (J ratio 0.970) was the lucky end of this spread and stays preliminary. The hybrid does not beat the planner at any weight (J ratio 1.13 to 1.25; success 32 to 36 points lower) and reaches the goal less often than plain RL (PPO) at the main weight (56.8% against 70.8%). Glide learned: NO. The glide gap of 3.6 degrees between weights 0 and 4 is the rule's own (4.1 degrees) and the learned correction changes it by -0.5 degrees, so I do not claim that either kind of RL learned the glide control. Not done: a residual on the planner, a per-step glide reward, plain RL retrained with the consistency fix, Hayes. Limits: 2-D reduced model, synthetic currents, partly assumed energy model, no real-glider validation, no mission range in km.

Held-out double gyre (extra): Plain RL (PPO) 91.9% vs planner 98.0%; the double gyre is easier for every method.

## Supplementary MATLAB/Octave simulation: 4 extra questions

The small add-on in `matlab/` (see `matlab/README.md`; 14 more questions in `matlab/VIVA_NOTES.md`) is supplementary and not the project's core method.

**M1. Why is there a MATLAB/Octave version when the project is in Python?**

It is a small, independent re-implementation of the same field and kinematics equations in a second language (about 150 lines, folder `matlab/`). If two separate codes give the same numbers, a mistake in either is unlikely. It is a check and an illustration, not the project's main simulator, and it contains no RL, no planner and no buoyancy energy model.

**M2. How do you know the MATLAB code is right, and was it run in MATLAB?**

The same hand-set field, start and goal flown through the real Python code give identical results: straight line 36.67 h, 41.31 km, 67.62 kJ; current-compensated 23.17 h, 33.43 km, 43.79 kJ, and the trajectories agree to 0.0005 m. I ran it with GNU Octave 8.4.0. I did not run it in MATLAB (no licence); it uses only core functions, so it should work, but I have not tested that.

**M3. How did you check that the MATLAB current field is divergence-free?**

Central differences with a 1 m step: u and v match the derivatives of the stream function to about 3e-9 m/s and the divergence is about 2e-13 per second on a 51 x 51 grid (3.6e-10 relative to speed per kilometre; the Python test requires 1e-6). It is exact in theory because u = dpsi/dy and v = -dpsi/dx.

**M4. The compensated heading wins in your MATLAB figure. Does that show it is better?**

No. The eddy layout was hand-chosen so that both heading laws reach the goal and the effect is visible, and the compensated law uses only the local current and does not always reach the goal (in several other layouts I tried it did not). The valid comparison is the 200-map Python evaluation with confidence intervals.

