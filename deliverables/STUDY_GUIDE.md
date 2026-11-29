# Study guide

Plain-language guide to my project for someone who has not followed the work. Numbers are generated from the result files; "TBD" means not available yet.

## 1. The project in 10 lines
1. An underwater glider is slow (about 0.25 to 0.3 m/s) and ocean currents can be as fast, so the route matters.
2. I built a simulator: synthetic currents from a stream function (eddies, a jet, a held-out double gyre), a glider that moves with its own speed plus the current, and an energy model.
3. First I used a simple energy model (hotel power times time plus a turning cost).
4. It gave no real time-energy trade-off, so I replaced it by a physics-informed buoyancy-pump model where a second action, the glide angle, trades speed against energy per kilometre.
5. I compared four controllers on identical held-out maps: a straight line, a local current-compensated rule, a Dijkstra planner and a reinforcement-learning (PPO) policy.
6. With the same information, the energy-aware planner wins: 87.5% success against 67.5% ± 2.9 for my best tuned plain RL (PPO), 57.5% for the straight line and 54.5% for the compensated rule.
7. Plain RL (PPO) beats the straight line on success but, on the energy-weighted objective, it is level with the straight line and the local rule.
8. Plain RL (PPO) never learned to use the glide angle; I tested six tuning ideas and two diagnostics, then looked closer at why.
9. The closer look: I found no bug in the action path; at the main weight a perfect glide is worth only about 1 to 3% of the objective; the planner's lead over plain RL (PPO) is mostly route choice, not glide; the glide's learning signal is noise-dominated (roughly 189,000 to 356,000 steps for one reliable gradient, while PPO updates on 2,048); and fixing the discount factor alone did not help (the glide moved 0.18 degrees between energy weights 0 and 4; I needed 3).
10. As a follow-up I tried residual RL (a hybrid of a rule plus a learned correction): I trained the residual hybrid (rule plus learned correction) in 11 runs of 2M steps (five seeds at the main weight) and evaluated each once on fresh maps 800000 to 800199. At the main weight its weighted cost is slightly below the compensated rule's (J ratio 0.987 (CI [0.972, 1.001]); 9 of 11 runs below 1; success 2.3 points higher). My earlier one-seed result (J ratio 0.970) was the lucky end of this spread and stays preliminary. The hybrid does not beat the planner at any weight (J ratio 1.13 to 1.25; success 32 to 36 points lower) and reaches the goal less often than plain RL (PPO) at the main weight (56.8% against 70.8%). Glide learned: NO. The glide gap of 3.6 degrees between weights 0 and 4 is the rule's own (4.1 degrees) and the learned correction changes it by -0.5 degrees, so I do not claim that either kind of RL learned the glide control. Not done: a residual on the planner, a per-step glide reward, plain RL retrained with the consistency fix, Hayes.

## 2. The papers: what each did and how I used it
| Paper | What it did, in plain words | How I used it |
|---|---|---|
| Leonard & Graver 2001 | Worked out how fast a glider moves forward for a given glide angle (a lift/drag "polar") | The speed-versus-glide-angle curve in my energy model; I reproduced their Table II within 1.6% as a code check |
| Gunnarson et al. 2021 | Trained RL swimmers to cross a vortex wake; the agent that senses the local flow does far better than a flow-blind one (39% vs 99.9%) | My observation study: flow-blind, plus local current, full observation. Same direction, much smaller effect (56.3% ± 2.8, 60.8% ± 4.6, 64.8% ± 2.3) |
| Mecanna et al. 2025 | Showed PPO matches a smart local heuristic only after careful tuning | My PPO recipe (observation normalisation, learning-rate decay, target KL 0.02, best checkpoint on validation maps), six tuning configurations and the local compensated rule as a fair baseline |
| Johannink et al. 2019 | Residual RL: a hand-made controller plus a learned correction | My follow-up experiment: a hybrid (rule plus learned correction). I trained the residual hybrid (rule plus learned correction) in 11 runs of 2M steps (five seeds at the main weight) and evaluated each once on fresh maps 800000 to 800199. At the main weight its weighted cost is slightly below the compensated rule's (J ratio 0.987 (CI [0.972, 1.001]); 9 of 11 runs below 1; success 2.3 points higher). My earlier one-seed result (J ratio 0.970) was the lucky end of this spread and stays preliminary. The hybrid does not beat the planner at any weight (J ratio 1.13 to 1.25; success 32 to 36 points lower) and reaches the goal less often than plain RL (PPO) at the main weight (56.8% against 70.8%). Glide learned: NO. The glide gap of 3.6 degrees between weights 0 and 4 is the rule's own (4.1 degrees) and the learned correction changes it by -0.5 degrees, so I do not claim that either kind of RL learned the glide control. Not done: a residual on the planner, a per-step glide reward, plain RL retrained with the consistency fix, Hayes. |
| Yang et al. 2022 (supporting) | Net buoyancy, pitch and energy of a glider | Cycle-energy structure, glide-angle limits and a calibration figure |
| **Not applied:** Hayes et al. 2022 | One policy for all energy weights (multi-objective RL) | I set a test first (does the glide change by at least 3 degrees between weights 0 and 4?). It failed (0.24 and 0.30 degrees), so I did not apply it; it is a next step |
| **Not implemented:** Zhang et al. 2025 | PPO with a look-ahead state | I found the paper and its public code; I did not read the full text and did not implement it |

## 3. Key numbers and what they mean
- Final fresh maps (500000 to 500199, evaluated once): planner 87.5%, tuned plain RL (PPO) 67.5% ± 2.9 (5 seeds), straight 57.5%, compensated 54.5%. Success is the share of maps where the glider reaches the goal within 1 km.
- Objective ratio plain RL (PPO)/planner 1.171 (CI 1.164 to 1.240): above 1 means plain RL (PPO) is worse; the confidence interval excludes 1, so the difference is real on these maps.
- My earlier buoyancy study (maps 400000 to 400199): planner 90.0%, plain RL (PPO) 69.4%, straight 63.0%.
- Time-energy trade-off: real for the planner (a shallower glide saves energy and costs time; on the 82 common maps, weight ratio 0 gives 21.0 h and 206.9 kJ, ratio 4 gives 25.3 h and 157.8 kJ; paired ratios 0.84 for time and 1.32 for energy, ratio 0 over ratio 4), absent for plain RL (PPO).
- Observation study: flow-blind 56.3% ± 2.8; plus local current 60.8% ± 4.6; full 64.8% ± 2.3.

## 4. The main plots (in results/figures/)
- `e_fresh2.png`: final comparison on the second fresh split; the planner bars are highest; plain RL (PPO) is level with the straight line on the objective.
- `b_results_main.png`: the same kind of comparison on my first buoyancy-model split.
- `b_pareto.png`: time (x) against energy (y); lower left is better; the planner traces a curve, plain RL (PPO) points cluster.
- `b_training_curves.png`: training progress; flat curves mean learning stalled.
- `deliverables/assets/demos/demo_*` (GIF/MP4; legends say plain RL (PPO) or residual RL (hybrid)): one map, each controller's track; a track that circles an eddy is a failure.

## 5. The glide-control story
My plain RL (PPO) policy's glide angle stayed near the middle of the allowed range (23 degrees) at every energy weight, while the planner moved its glide by about 8 degrees. I tried six tuning ideas (clip range, entropy, initial noise, small networks, reward scale, action gain): none moved it. Then I looked closer on validation maps only: I found no bug in the action path; at the main weight a perfect glide is worth only about 1 to 3% of the objective; the planner's lead over plain RL (PPO) is mostly route choice, not glide; the glide's learning signal is noise-dominated (roughly 189,000 to 356,000 steps for one reliable gradient, while PPO updates on 2,048); and fixing the discount factor alone did not help (the glide moved 0.18 degrees between energy weights 0 and 4; I needed 3). I therefore did not apply the multi-objective method of Hayes. My follow-up was residual RL: I trained the residual hybrid (rule plus learned correction) in 11 runs of 2M steps (five seeds at the main weight) and evaluated each once on fresh maps 800000 to 800199. At the main weight its weighted cost is slightly below the compensated rule's (J ratio 0.987 (CI [0.972, 1.001]); 9 of 11 runs below 1; success 2.3 points higher). My earlier one-seed result (J ratio 0.970) was the lucky end of this spread and stays preliminary. The hybrid does not beat the planner at any weight (J ratio 1.13 to 1.25; success 32 to 36 points lower) and reaches the goal less often than plain RL (PPO) at the main weight (56.8% against 70.8%). Glide learned: NO. The glide gap of 3.6 degrees between weights 0 and 4 is the rule's own (4.1 degrees) and the learned correction changes it by -0.5 degrees, so I do not claim that either kind of RL learned the glide control. Not done: a residual on the planner, a per-step glide reward, plain RL retrained with the consistency fix, Hayes.

## 6. Honest limitations
2-D reduced model; synthetic currents; partly assumed energy model (pump share, net buoyancy, turning cost); no real-glider validation; no mission range in km; several papers read only through their abstracts; longer training and other algorithms not tried; the results are simulation results and nothing more.

## 7. Twenty likely questions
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

**16. What is a Zermelo problem?**

Finding the fastest route for a vehicle that moves at a given speed through a flow (here ocean currents). Zermelo posed it for an airship in wind.

**17. What is the difference between plain RL and residual RL?**

Plain RL (PPO): the network outputs the heading change and the glide angle itself and learns everything from scratch; it has a glide action and is trained on it, but ignores it (glide about 23 degrees). Residual RL (hybrid): the compensated rule proposes the action and a small learned correction is added, so the agent starts as the rule.

**18. What does 'same information' mean?**

plain RL (PPO) and the planner both see an 11x11 map of the currents over the whole area plus the current at the glider; the planner on the true field is a separate labelled extra.

**19. What is the weighted objective J?**

A single score combining time and energy with weights (1 and 1 in the main case), normalised by a still-water trip so both are of order 1. Lower is better.

**20. Why did you use pre-registration?**

To avoid tuning on the test maps: I wrote the protocol and decision rules before looking at results on the fresh maps, and used each fresh split once.

## 8. Glossary
- **Stream function:** a scalar field whose derivatives give the current velocity; it makes the flow divergence-free.
- **Divergence-free (incompressible):** water is neither created nor destroyed; the divergence of the velocity is zero.
- **Eddy, jet, double gyre:** a rotating patch of water; a narrow fast stream; a pair of large counter-rotating cells (held out for testing).
- **Zermelo problem:** fastest route of a vehicle through a flow.
- **Underwater glider:** a vehicle without a propeller that changes its buoyancy to dive and climb and uses wings to move forward.
- **Glide angle:** angle of the glide path below the horizontal; steeper means faster over the ground here but more energy per kilometre.
- **Buoyancy pump:** the device that changes the glider's buoyancy; it uses most of the energy besides electronics.
- **Hotel load:** the constant power of the electronics and sensors.
- **Dive cycle:** one dive and climb; its average speed and energy are used per control step.
- **Control step:** 10 simulated minutes between decisions.
- **RK2 (midpoint rule):** a second-order numerical method to integrate the motion.
- **Observation / action:** what the controller sees / what it decides (heading change and glide angle).
- **Reward, shaping, objective J:** the score the learner maximises (minus time, minus energy, progress bonus, goal bonus); J is the weighted time-plus-energy cost I report.
- **Weight ratio:** how much energy is weighted relative to time.
- **Plain RL (PPO):** the network outputs heading change and glide angle itself and learns everything from scratch.
- **Residual RL (hybrid):** the compensated rule proposes the action and a small learned correction is added.
- **Reinforcement learning (RL), policy, PPO:** learning a policy by trial and error; PPO is a standard algorithm that updates the policy in small, clipped steps.
- **Seed:** a number that fixes randomness; I train with several seeds and report mean and spread.
- **Learning-rate decay, target KL, clip range, entropy bonus, discount factor (gamma):** PPO settings: the update size shrinking over time, a limit on how much the policy may change per update, a clip on the update ratio, a bonus that encourages randomness, and how strongly future rewards count.
- **Observation normalisation (VecNormalize):** rescaling inputs to similar sizes.
- **Checkpoint selection:** keeping the model that scores best on validation maps.
- **Validation maps / test maps / fresh split:** maps used for design decisions / used once for the final numbers / a set of map seeds never used before.
- **Pre-registration:** writing the protocol and decision rules before seeing the test results.
- **Paired maps:** every method runs the same maps so differences are not due to map luck.
- **Bootstrap confidence interval:** a range obtained by resampling maps; if it excludes 1 (for a ratio) or 0 (for a difference), the effect is called significant here.
- **Dijkstra planner:** a shortest-path algorithm on a grid; mine chooses the glide per edge.
- **Current-compensated rule:** a local rule that steers against the cross-current and picks a glide.
- **Privileged information:** information the learner does not have (the true current field).
- **Time-energy trade-off, Pareto curve:** saving energy costs time; the curve shows the best combinations.
- **Flow-blind observation:** an observation with no information about the current.
- **Residual RL, hybrid controller:** a rule proposes an action and a learned policy adds a bounded correction.
- **Noise-dominated gradient:** the learning signal is much smaller than the random variation in the return, so many samples are needed to see its sign.
- **Success rate:** share of maps where the glider reaches the goal without leaving the area or timing out.
