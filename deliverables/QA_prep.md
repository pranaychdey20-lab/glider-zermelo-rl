# Q&A preparation: 15 likely questions

Answers are short and grounded in the results files; numbers are generated.

**1. What is the project in one sentence?**

A simulation study of whether a learned (PPO) policy can steer an underwater glider through synthetic ocean currents faster and with less energy than straight-line steering and classical planners. It is not validated against a real glider.

**2. Why a glider and why currents?**

A glider is slow (about 0.25 to 0.3 m/s) and energy-limited, and currents can be as fast as the glider, so routing through or around them changes both time and energy.

**3. How do you make the currents?**

From a stream function psi, with u = dpsi/dy and v = -dpsi/dx, so the flow is divergence-free. I checked this numerically (largest divergence about 1e-9 per second, which is finite-difference round-off). Families: Gaussian eddies, a meandering jet, and a double gyre used only for testing.

**4. What is the energy model, and is it real?**

Cycle-averaged buoyancy-pump model: steady-glide speed from Leonard and Graver, cycle energy as hotel power times time plus fixed plus pump energy (structure from Yang et al.). Parts are sourced, parts are assumed (pump share, net buoyancy, turning cost). It is checked against numbers in two papers, not against a real glider.

**5. Why did you replace the first energy model?**

The legacy model had energy about equal to hotel power times time, so energy tracked time and there was no real trade-off. The buoyancy model makes a steeper glide faster but costlier per kilometre.

**6. Did RL beat the planner?**

No. On the final fresh maps (500000 to 500199) with the same information (the 11x11 coarse map), the energy-aware planner had 87.5% success vs 67.5% ± 2.9 for the best tuned RL (5 seeds); success difference -20.0 (CI -26.4 to -13.7) points; objective ratio RL/planner 1.171 (CI 1.164 to 1.240). On the earlier Track D split: planner 90.0% vs RL 69.4%.

**7. Did RL beat anything?**

Tuned RL beat straight-line (57.5%) and the compensated heuristic (54.5%) on success (67.5% ± 2.9), but it uses more energy, so on the weighted objective it is not significantly different from either (see report Table 14). On the earlier Track D split straight-line was better on the objective (ratio 1.04 (CI 1.02 to 1.06)).

**8. Is the comparison fair?**

RL and the planner see the same 11x11 coarse map and local current, the planner chooses glide from the same five levels with the same energy model, all on the same maps with the same dynamics. A separate, labelled experiment lets the planner use the true field.

**9. Why did RL fail?**

RL's mean glide stayed 22.9 to 23.4 degrees at every weight (the action-range midpoint is 23.0) and validation success plateaued at once. Track E tested three hypotheses with six tuning configurations (weak glide signal, action scaling, untuned PPO): none moved the glide (mean glide 22.7 to 23.3 degrees) and none was supported. Two diagnostics also failed the glide-learned criterion (glide changed 0.24 and 0.30 degrees between weights 0 and 4, needs 3). The deeper cause is not known; larger-scale training or other algorithms were not tried.

**10. Is more training the answer?**

Not by itself: in the earlier legacy model a 6M-step run did worse than 2M steps because PPO became unstable; learning-rate decay and a KL limit helped modestly. Longer training in the buoyancy model was not tried.

**11. How do you know the results are not luck?**

Test maps were pre-registered and used once; methods run on identical (paired) maps; 95% bootstrap confidence intervals over maps; RL has 5 training seeds at the main weight (3 elsewhere). Decisions follow a pre-registered rule.

**12. What did you take from Gunnarson and Mecanna?**

From Gunnarson: the reward form with progress shaping, the observation study (flow-blind 56.3% ± 2.8, plus local current 60.8% ± 4.6, full 64.8% ± 2.3; same direction as the paper, much smaller effect) and the expectation that RL stays behind a planner that knows the flow. From Mecanna: the PPO recipe (observation normalisation, learning-rate decay, target KL 0.02, best checkpoint on validation maps), six tuning configurations (none moved the glide) and a strong local-information baseline.

**13. Which papers did you read in full, and which did you implement?**

Read in full: Leonard and Graver, Gunnarson et al., Mecanna et al., Braghin et al.; Yang et al. only in the parts used. Every other paper only through its abstract or record page. Implemented: Leonard and Graver (glide physics), Gunnarson (observation study) and Mecanna (PPO recipe), with Yang supporting the energy model.

**14. What is novel?**

Not the idea of RL for gliders (several papers exist). What I can claim is an open, CPU-reproducible benchmark combining glider-scale energy, classical planner baselines on paired maps and confidence intervals, with an honest negative result. I did not find a repository that does exactly that, but my search was limited.

**15. What would you do next, and what are the limits?**

Longer training or a CNN on the map, residual RL on the planner, a forecast-error test, and the multi-objective method of Hayes et al., which I deliberately did not apply because the pre-registered glide-learned criterion failed. Calibrate against sea-trial data. Limits: 2-D reduced model, synthetic currents, partly assumed energy model, no real-glider validation, no mission range in km.

Held-out double gyre (extra): RL 91.9% vs planner 98.0%; the double gyre is easier for every method.
