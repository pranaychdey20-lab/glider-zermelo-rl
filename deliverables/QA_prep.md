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

No. With the same information (the 11x11 coarse map), the energy-aware planner had 90.0% success vs 69.4% for RL; success difference -20.6 points (CI -27.1 to -14.3); objective ratio RL/planner 1.15 (CI 1.15 to 1.26).

**7. Did RL beat anything?**

It beat straight-line on success (69.4% vs 63.0%; 6.4 points (CI 3.2 to 9.8)), but it used more energy (energy ratio 1.10) so straight-line is better on the weighted objective (ratio 1.04 (CI 1.02 to 1.06)). Against the local compensated heuristic there is no significant difference on the objective (1.02 (CI 0.98 to 1.04)).

**8. Is the comparison fair?**

RL and the planner see the same 11x11 coarse map and local current, the planner chooses glide from the same five levels with the same energy model, all on the same maps with the same dynamics. A separate, labelled experiment lets the planner use the true field.

**9. Why did RL fail?**

Diagnosis from saved logs: RL's mean glide stayed 22.9 to 23.4 degrees at every weight (the action-range midpoint is 23.0), and validation success plateaued at once. The causes were not tested separately; they are likely a weak glide signal in the reward, small PPO steps and a large map input.

**10. Is more training the answer?**

Not by itself: in the earlier legacy model a 6M-step run did worse than 2M steps because PPO became unstable; learning-rate decay and a KL limit helped modestly.

**11. How do you know the results are not luck?**

Test maps were pre-registered and used once; methods run on identical (paired) maps; 95% bootstrap confidence intervals over maps; RL has 5 training seeds at the main weight (3 elsewhere). Decisions follow a pre-registered rule.

**12. What did you take from Gunnarson and Mecanna?**

From Gunnarson: the reward form with progress shaping, the observation study (blind vs local current vs full) and the expectation that RL stays behind a planner that knows the flow. From Mecanna: the PPO recipe (observation normalisation, learning-rate decay, target KL 0.02, best checkpoint on validation maps) and a strong local-information baseline.

**13. Which papers did you read in full?**

Leonard and Graver, Gunnarson et al., Mecanna et al., Braghin et al.; Yang et al. only in the parts used. Every other paper only through its abstract or record page.

**14. What is novel?**

Not the idea of RL for gliders (several papers exist). What I can claim is an open, CPU-reproducible benchmark combining glider-scale energy, classical planner baselines on paired maps and confidence intervals, with an honest negative result. I did not find a repository that does exactly that, but my search was limited.

**15. What would you do next, and what are the limits?**

Test the diagnosis (reward rescaling, bigger KL step, CNN on the map), try residual RL on the planner, add a forecast-error test, and calibrate against sea-trial data. Limits: 2-D reduced model, synthetic currents, partly assumed energy model, no real-glider validation, no mission range in km.

Held-out double gyre (extra): RL 91.9% vs planner 98.0%; the double gyre is easier for every method.
