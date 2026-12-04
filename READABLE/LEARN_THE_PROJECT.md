# Learn the project: everything in one file

This file explains the whole project in plain language: the problem, what I built step by step, the maths with small worked examples, every controller, the tools, the objective, the result and the limits. If you read only one file, read this one.

The other student files in this folder: `PAPERS.md` (all 30 papers, and the 4 I implemented in detail), `TALK_SCRIPT.md` (2-minute spoken script), `QA_AND_VIVA_PREP.md` (question bank), `HOWTOUSE.md` (how to run everything). The final report and slides are in `University files/`. The technical reference layer is in `docs/` (protocol, assumptions, paper-to-code table, master check); I point to it where useful.

**One sentence.** In a 2-D simulation, I tested whether reinforcement learning can steer an underwater glider through strong ocean currents more cheaply (in time and energy) than simple rules and a classical route planner; it cannot: the planner wins clearly, plain RL never learns to use the glide angle, and a rule-plus-learned-correction hybrid is only about 1-2% cheaper than the rule it starts from.

**Simulation only.** Nothing in this project is validated on a real glider.

---

## Contents

1. The problem and why it matters
2. The objective
3. The story of the project, step by step
4. The mathematical model, explained simply (with worked examples)
5. The controllers
6. How the experiments were run (training and evaluation)
7. The result: what worked and what did not
8. The MATLAB/Octave addendum
9. The technologies and why each was used
10. Limitations
11. How AI tools were used
12. Glossary and numbers to remember

---

## 1. The problem and why it matters

An **underwater glider** is a small, torpedo-shaped robot used to measure the ocean for weeks or months. It has **no propeller**. Instead, a pump moves oil in and out of an external bladder so the glider becomes slightly heavier or lighter than the water around it. It sinks, then rises, and its wings turn that up-and-down motion into forward motion along a slanted path, like a paper plane. One dive to 1000 m and back takes several hours and moves it about 5 km forward.

Two facts make steering it hard:

- **It is slow.** About 0.25-0.3 m/s (roughly 1 km/h, a slow walk).
- **Currents are as fast as it is.** Ocean eddies and jets often reach 0.1-0.5 m/s. If you simply point the nose at the goal, an eddy can carry the glider sideways or around in a circle.

And energy is limited: the battery must last the whole mission, so a route that is fast but burns more energy per kilometre may not be the best.

Choosing the fastest route for a vehicle that moves at a fixed speed through a flowing medium is called **Zermelo's navigation problem** (Ernst Zermelo posed it in 1931 for an airship in wind). This project is a Zermelo problem with energy as a second goal.

**Why reinforcement learning?** A classical planner needs the whole current map in advance. A learned policy only needs what it senses right now, and could in principle react to currents it was never told about. Several papers report that RL agents learn to "surf" currents in simulation. The question is whether that holds for a glider with a realistic energy model, against fair baselines.

---

## 2. The objective

**Research question (final form).** Can a learned policy that controls both the **heading** and the **glide angle** of an underwater glider, under a physics-informed **buoyancy-pump energy model**, reach a goal faster and with less energy than (a) straight-line steering, (b) a local current-compensating rule and (c) an energy-aware classical planner that may choose the same glide angle and sees the same current information, in simulated eddying currents?

**What I set out to do:**

1. Build a reproducible 2-D simulator of a glider crossing synthetic, physically consistent ocean currents.
2. Give it an energy model in which the glide angle trades speed against energy per kilometre, built from published glider physics.
3. Implement five controllers in one environment: straight line, compensated rule, planner, Plain RL (PPO) and Residual RL (hybrid).
4. Compare them fairly: identical held-out maps, a protocol written down before testing, several training seeds, confidence intervals.
5. Apply ideas from four papers and test what each one changes.
6. Report honestly, including negative results, and explain any failure.

"Cheaper" is measured by one number, **J** = normalised time + weight × normalised energy (lower is better), explained in section 4.4.

---

## 3. The story of the project, step by step

The project was built in about two weeks of calendar time (17-29 November 2026), on a laptop-class CPU, in Python. Here is what happened, in order, including what failed.

### Step 1. The first simulator and a simple energy model

- A 50 km × 50 km square of ocean. Start and goal 20-35 km apart; success = arriving within 1 km of the goal; leaving the square or taking more than 400 steps (66.7 h) = failure. One control step = 10 minutes.
- Currents built from a **stream function** (section 4.1), so water is never created or destroyed. Three kinds: random eddies, a meandering jet, and a double gyre that is **kept out of training** and used only as a surprise test.
- A first, **simple energy model**: energy per step = (electronics power 0.5 W + a turning cost) × 600 s. This was an assumption, not taken from a paper.
- A **straight-line** controller and a **Dijkstra planner** were added, and a first animation already showed the straight-line glider being captured by an eddy.

### Step 2. Plain RL and a careful evaluation protocol

- I wrapped the simulator as a **Gymnasium** environment and trained **PPO** (from Stable-Baselines3) to output heading changes.
- **First failure:** with observations expressed in the world frame (north/east), PPO reached only about 5% success. Re-expressing the same information **relative to the goal direction** lifted it to about 75%. Lesson: how you present the information matters more than the algorithm.
- Before looking at any test result I wrote down the **evaluation protocol** (`docs/EVAL_PROTOCOL.md`): separate map seeds for training, validation and testing; every method on the same maps; bootstrap confidence intervals; fixed decision rules.
- **Result with the simple energy model** (200 test maps): straight line 65.5%, planner 95.0%, Plain RL 80.4 ± 2.7% success. RL beat the naive heading but not the planner, and saved no energy against the straight line.
- **Second failure:** a 6M-step run did *worse* (75.0%) than 2M steps, because PPO became unstable (its exploration noise collapsed and updates grew too large). Learning-rate decay plus a limit on how far the policy may change per update (target KL 0.02) fixed this: 85.6% vs 82.4% on a fresh confirmation split.
- **The big problem:** with that energy model, energy was basically "power × time", so saving time saved energy. There was **no real time-versus-energy trade-off** to learn.

### Step 3. Literature work

- I assembled a list of **30 papers** (3 on how gliders work, 27 on glider planning, RL in flows, and tools), collected their abstracts, and read four in the parts I needed. All of them are in `PAPERS.md`.
- A novelty check showed that "first RL for gliders" would be false; several papers already exist. What I can claim is the combination and the rigour of the comparison (section 7.5).

### Step 4. The buoyancy-pump energy model (the redesign)

- A real glider spends its energy mostly on the **buoyancy pump** and on its electronics ("hotel load"), and how steeply it glides changes the energy per kilometre. So I replaced the simple model with a **physics-informed buoyancy-pump model** (section 4.3), built from Leonard & Graver 2001 (glide physics), Yang et al. 2022 (energy structure, pitch limits) and calibrated to Rudnick & Cole 2011 (Spray glider numbers).
- The **glide angle became a second action** (18.9°-27.2°): steeper is faster but costs more per kilometre. Now a real trade-off exists.
- The planner was upgraded to choose the glide on every edge and to plan on the **same coarse 11 × 11 current map** that the RL agent sees (fairness). A new **local compensated rule** was added as the fair local baseline.
- **Sanity checks:** my code reproduces Leonard & Graver's Table II within 1.6%; against an independent glider (Petrel-L, from Yang 2022) cycle time and speed are within 4-9%.
- **Result** (fresh maps 400000-400199): planner 90.0%, Plain RL 69.4 ± 3.0%, straight 63.0%, compensated 58.5%. The planner traded time for energy as the energy weight increased (21.0 h / 206.9 kJ → 25.3 h / 157.8 kJ, by flattening its glide from 27.0° to 19.4°). **Plain RL did not**: its glide stayed at about 23° at every weight.

### Step 5. Observation study and tuning study

- **Observation study** (after Gunnarson et al. 2021): does seeing more of the current help the learner? Three variants: flow-blind, + local current, full (local patch + coarse map). Final test (fresh maps 500000-500199): 56.3%, 60.8%, 64.8%. Same order as the paper, much smaller steps.
- **Tuning study** (after Mecanna et al. 2025): six documented PPO settings chosen on validation maps only. The best (smaller initial exploration noise) gained 0.18 in validation return, less than the 0.25 spread between seeds.
- **Final Plain RL numbers** on fresh maps 500000-500199: **67.5 ± 2.9%** (5 seeds) vs planner **87.5%**, straight 57.5%, compensated 54.5%.
- Two extra **glide diagnostics** (PPO controls only the glide while the rule steers; or a discrete action grid) both failed a pre-registered "glide learned" test (glide changed 0.24° and 0.30° between energy weights 0 and 4; 3° was required). So the multi-objective method of Hayes et al. 2022, which was planned only if that test passed, was **not applied**.

### Step 6. Diagnosing why the glide was not learned

Using validation maps only (never the test maps), I looked for the cause:

- **No bug:** the glide action reaches the physics correctly, and the policy keeps exploring it.
- **Little to gain:** at the main weight a perfect glide is worth only about 1-3% of J. The planner's lead comes mostly from **route choice**, not from the glide.
- **Noisy signal:** one reliable gradient sign for the glide needs roughly 190,000-360,000 steps of experience, while PPO updates every 2,048 steps. The glide's effect is buried in the noise of reaching or missing the goal.
- **Discount mismatch:** PPO's discount (0.99) is short compared with episodes of 150-400 steps. It is real, but fixing it alone moved the glide by only 0.18°.

### Step 7. Residual RL (hybrid)

- Following Johannink et al. 2019: keep the compensated rule and let PPO learn only a **small bounded correction** (±15° heading, ±4° glide per step). The correction starts at zero, so before training the agent *is* the rule. Discount 0.999 with matching reward shaping.
- A first run (1 seed, 1M steps, cut short by a machine restart) gave J 0.970 vs the rule: promising, but one seed.
- **Final rerun:** 11 runs of 2M steps (weights 0 / 1 / 4 with 3 / 5 / 3 seeds), evaluated once on fresh maps 800000-800199. At the main weight: **J ratio 0.987** vs the rule (CI 0.972-1.001), success +2.3 points. With five seeds the earlier 0.970 turned out to be the lucky end of the spread.
- The planner is still far ahead (J ratio 1.14-1.23, success 32-36 points higher), and Plain RL reaches the goal more often (70.8% vs 56.8%). **Glide learned: NO**: the glide's dependence on the weight comes from the rule.

### Step 8. MATLAB/Octave addendum

A small second implementation of the same current field and glider motion in MATLAB-language code, used as an independent cross-check of the Python physics (section 8). It was run in **GNU Octave** because no MATLAB licence was available, and its numbers were checked against the Python model: identical.

### What I dropped or did not finish

- **Hayes et al. 2022** (one policy for all energy weights): not applied, because the pre-registered gate test failed.
- **Zhang et al. 2025** (PPO with a look-ahead of the flow): I wrote my own version on a side branch and started 9 runs, but the machine stopped before any finished; nothing was evaluated, so there is no result.
- Never done: real-glider data, mission range in km (no battery source), a turning cost, forecast-error tests, a residual on the planner, longer training in the buoyancy model, other algorithms (SAC, TD3).

---

## 4. The mathematical model, explained simply

Everything here is in `src/glider_rl/` (`fields.py`, `dynamics.py`, `energy.py`, `env.py`). The full list of sourced and assumed parameters is in `docs/ASSUMPTIONS.md`.

### 4.1 Currents from a stream function

**Idea.** Instead of storing a velocity map, store one smooth number per point, the **stream function** ψ (psi), and get the current from its slopes:

$$u = \frac{\partial \psi}{\partial y}, \qquad v = -\frac{\partial \psi}{\partial x}$$

(u = east-west speed, v = north-south speed.)

**Why.** Any current made this way is automatically **divergence-free**:

$$\frac{\partial u}{\partial x} + \frac{\partial v}{\partial y} = \psi_{yx} - \psi_{xy} = 0$$

because the order of differentiation does not matter. Physically: water is not created or destroyed anywhere; it only swirls and flows, like a real (incompressible) ocean layer. Analogy: ψ is like the height of a landscape, and the current flows *along* the contour lines instead of downhill.

**A Gaussian eddy:**

$$\psi = s\,A\,e^{-r^2/(2R^2)}, \qquad A = \text{peak}\cdot R\cdot\sqrt{e}$$

where r is the distance from the eddy centre, R its radius, s = +1 (counter-clockwise) or −1 (clockwise). This choice of A makes the swirl speed peak exactly at r = R with value "peak".

**Worked example.** peak 0.4 m/s, R = 8 km. A = 0.4 × 8000 × 1.6487 = 5276 m²/s. At r = 8 km the current is 0.400 m/s (going round the centre); at r = 16 km it is 0.179 m/s; at the centre it is 0. A finite-difference divergence check gives about 1e-15 per second: zero up to rounding.

**Three families of fields:**

- **Eddies** (70% of maps): 3-6 Gaussian eddies, radius 5-12 km, peak 0.1-0.5 m/s, random spin, plus a weak drift (0-0.05 m/s).
- **Meandering jet** (30%): a narrow fast stream, ψ = U W tanh((η − η_c(ξ)) / W), core 0.2-0.5 m/s, width 3-6 km, wiggling sideways.
- **Double gyre** (test only): two counter-rotating cells whose boundary sloshes back and forth over 2 days. Never used in training.

Every map comes from an integer **seed**, so seed 10006 always gives the same map.

### 4.2 Glider motion (kinematics) and RK2

**Equation.** The glider's velocity over the ground = its own velocity through the water + the current:

$$\dot{\mathbf{p}} = V(\gamma)\begin{pmatrix}\cos h\\ \sin h\end{pmatrix} + \mathbf{c}(\mathbf{p}, t)$$

p = position, h = heading, V(γ) = horizontal speed through the water (depends on the glide angle γ), c = current. The heading is held for one 10-minute step and may change by at most 30° per step.

**Worked example.** V = 0.26 m/s heading east, current 0.20 m/s towards the north. Ground velocity = (0.26, 0.20) m/s: speed 0.328 m/s, pointing 37.6° north of east. In one 600 s step the glider moves 156 m east and 120 m north, even though it "points" east.

**RK2 (midpoint method).** The simple (Euler) method uses the current at the start of the step for the whole step; in a curving eddy that drifts off. RK2 first takes a half step, measures the current there, and uses that for the full step. In one 600 s step starting 8 km from a 0.4 m/s eddy centre, Euler is off by 3.6 m and RK2 by 0.02 m. The simulator uses 2 RK2 sub-steps per 10-minute step; a test checks RK2 error is below 10% of Euler's.

**The crab heading.** To travel along a wanted direction d while a current c pushes sideways, the glider must aim partly into the current (like a swimmer crossing a river). The resulting ground speed is

$$s = \mathbf{c}\cdot\mathbf{d} + \sqrt{V^2 - (\mathbf{c}\times\mathbf{d})^2}$$

which is only possible if the cross-current |c × d| is smaller than V.

**Worked example.** V = 0.26 m/s, goal due east, current 0.20 m/s due north (all cross-current). The glider must aim 50.3° to the south of east, and its ground speed drops to 0.166 m/s, so 1 km takes 6020 s instead of 3846 s. If the same current flowed along the track instead, the ground speed would be 0.46 m/s (2170 s per km). If the cross-current were 0.30 m/s (> V), no heading could hold the track. This formula is used by both the compensated rule and the planner.

### 4.3 The energy model

**First (legacy) model** (an assumption):

$$e_{\text{step}} = \left(P_{\text{hotel}} + P_{\text{turn}}\frac{|\Delta h|}{\pi}\right)\Delta t, \quad P_{\text{hotel}} = 0.5\,\text{W},\; P_{\text{turn}} = 5\,\text{W},\; \Delta t = 600\,\text{s}$$

Worked example: a straight step costs 0.5 × 600 = 300 J; a 30° turn adds 5/6 W, so 1.33 W × 600 = 800 J. Since energy ≈ hotel power × time, a faster trip is always a cheaper trip: no trade-off. That is why it was replaced.

**Buoyancy-pump model** (`energy.py`, `configs/buoyancy.yaml`). Four ideas:

1. **Steady glide** (Leonard & Graver 2001). In a steady glide, buoyancy, lift and drag balance. For a glide angle γ, the angle of attack α solves

   $$K_D\,\alpha^2 - K_L\tan\gamma\,\alpha + K_{D0} = 0 \quad(\text{smaller root})$$

   and the speed along the path V follows from B = C_R(γ) V², where B is the net buoyancy. Horizontal speed v_h = V cos γ, vertical speed w = V sin γ. A glide is only possible above a minimum angle (about 16° with these coefficients).
2. **Dive cycle.** One dive to depth d = 1000 m and back takes T_cycle = 2d / w and covers range 2d / tan γ.
3. **Cycle energy** (structure from Yang et al. 2022):

   $$E_{\text{cycle}} = P_{\text{hotel}}\,T_{\text{cycle}} + E_{\text{fixed}} + E_{\text{pump}}, \qquad E_{\text{pump}} = \frac{2 B d}{\eta}$$

4. **Cycle averaging.** A cycle lasts hours but a control step is 10 minutes, so each step uses the cycle-averaged speed v_h(γ) and power P(γ) = E_cycle / T_cycle.

**Worked example at the nominal glide γ = 20.67°.** tan γ = 0.3774; solving the quadratic gives α = 10.9°. Path speed V = 0.278 m/s, so v_h = 0.260 m/s and w = 0.098 m/s. One 1000 m cycle: time 2 × 1000 / 0.098 = 20,390 s = 5.66 h; range 2000 / 0.3774 = 5.30 km (Rudnick & Cole report 5.6 h and 5.3 km for a Spray glider). Energy = 0.5 W × 20,390 s + 8.8 kJ + 20.6 kJ = 10.2 + 8.8 + 20.6 = **39.6 kJ per cycle**, i.e. **7.47 kJ per km**, average power 1.94 W.

**The trade-off in numbers:**

| Glide angle | Horizontal speed | Cycle time | Range per cycle | Power | Energy per km |
|---|---|---|---|---|---|
| 18.9° (shallowest allowed) | 0.243 m/s | 6.69 h | 5.85 km | 1.72 W | 7.08 kJ |
| 20.7° (nominal) | 0.260 m/s | 5.66 h | 5.30 km | 1.94 W | 7.47 kJ |
| 23.0° (middle of the action range) | 0.277 m/s | 4.73 h | 4.70 km | 2.23 W | 8.05 kJ |
| 27.2° (steepest allowed) | 0.297 m/s | 3.65 h | 3.89 km | 2.74 W | 9.23 kJ |

Steeper = 22% faster but 30% more energy per kilometre. Fast and frugal now pull in opposite directions.

**What is sourced and what is assumed.**

- *Sourced:* the polar shape (ROGUE coefficients, Leonard & Graver), glide limits 18.9-27.2° (from Yang's pitch limits), hotel load 0.5 W (Yang's range 0.5-3.5 W), dive depth and the calibration targets 0.26 m/s and 5.3 km (Rudnick & Cole abstract).
- *Calibrated:* one drag scale (0.834) so the speed matches; the non-hotel energy per cycle (29.4 kJ) fitted to four points of Yang's Fig. 10a.
- *Assumed:* net buoyancy 4 N, pump share 0.7, zero turning cost, depth-averaged 2-D currents.
- *Sensitivity:* the trade-off survives changes to the polar, calibration speed, depth and pump share; it shrinks as the hotel load rises and disappears at 3.5 W (`results/buoyancy_sensitivity.csv`).

### 4.4 Reward and the objective J

The learner gets, every step:

$$r = -w_t\frac{\Delta t}{T_s} - w_e\frac{e_{\text{step}}}{E_s} + k\,\frac{d_{\text{prev}} - d_{\text{now}}}{d_0}$$

plus +5 on reaching the goal, −5 for leaving the area or timing out. d₀ = start-to-goal distance, T_s = d₀ / V (still-water travel time), E_s = P_nominal × T_s, k = 5. The first two terms charge time and energy on the same scale; the third ("progress shaping") is a warmer-colder hint. Summed over a trip the progress terms add up to k(1 − d_final/d₀), so circling cannot farm reward.

**Worked example.** d₀ = 27 km, V = 0.26 m/s: T_s = 103,846 s (28.8 h), E_s = 201.6 kJ. One step closing 150 m at the nominal glide: time term −0.0058, energy term −0.0058, progress +5 × 150 / 27,000 = +0.0278, so r = +0.0162.

**The comparison number J** (lower is better):

$$J = w_t\frac{T}{T_s} + w_e\frac{E}{E_s}$$

Main setting w_t = w_e = 1; the "energy weight" in the tables is w_e/w_t ∈ {0, 1, 4}. Example: a 27 km trip taking 24.6 h and 193.2 kJ gives J = 24.6/28.8 + 193.2/201.6 = 0.85 + 0.96 = 1.81. J is only compared on maps that both methods solve, as a per-map ratio: a **J ratio** of 1.17 means "17% more expensive".

### 4.5 What the learner sees and does

- **Action** (two numbers in [−1, 1]): heading change = a₀ × 30°; glide angle mapped linearly onto 18.9-27.2°, so **a₁ = 0 means 23.0°**. A fresh neural network outputs about 0, so an untrained policy starts at 23° (this matters for the glide story).
- **Observation** (305 numbers in the full version, all expressed relative to the goal direction): distance and direction to the goal, the current at the glider, a 5 × 5 patch of currents around it (8 km × 8 km), elapsed time and energy, position, the last glide, and an **11 × 11 coarse map of the currents over the whole area** (5 km spacing). The planner plans on the same coarse map.

---

## 5. The controllers

| # | Controller | What it knows | How it works |
|---|---|---|---|
| 1 | **Straight line** | goal position | Point the nose at the goal every step; nominal glide 20.7°. Gets swept around eddies. |
| 2 | **Compensated rule** | the current at its own position | Steer the crab heading (section 4.2) so the ground track points at the goal; pick the glide from 5 levels that minimises (w_t + w_e P/P_nom) / ground speed. The fair "same local information" baseline. |
| 3 | **Planner** (Dijkstra, time-optimal and energy-aware) | the 11 × 11 coarse current map | A 1 km grid; each cell connects to 16 neighbours; a node also remembers its arrival direction. Edge cost = crab-heading travel time, weighted with energy, for the cheapest of 5 glide levels. Dijkstra finds the cheapest route; a path follower with a 2 km look-ahead flies it. A "privileged" version on the true field is reported separately. |
| 4 | **Plain RL (PPO)** | the 305-number observation | A neural network (two layers of 128) outputs heading change and glide itself, learned from scratch by trial and error. |
| 5 | **Residual RL (hybrid)** | same observation | The compensated rule proposes the action; PPO adds a bounded correction (±15° heading, ±4° glide). The correction starts at zero, so the untrained agent equals the rule. |

**Residual worked example.** The rule says "turn +10°, glide 24.1°". The network outputs (0.4, −0.5). Executed: heading change 10 + 0.4 × 15 = 16°, glide 24.1 − 0.5 × 4 = 22.1°.

**Why Dijkstra and not A\*?** Both find the same cheapest path; A* only explores fewer nodes using a distance guess. The graph is small enough (about 0.3 s per plan) that plain Dijkstra from SciPy is fine. The code implements Dijkstra.

---

## 6. How the experiments were run

### 6.1 Training recipe (PPO)

- Every episode starts on a random training map (seeds 0-9999); 8 environments in parallel, 256 steps each per update.
- Settings: batch 256, 10 epochs, learning rate 3e-4 decaying to 0, target KL 0.02, clip 0.2, discount 0.99 (0.999 for the residual), GAE λ 0.95, network 128 × 128, 2M steps, observation normalisation.
- Every 200k steps the policy is tested on 100 **validation** maps (10000-10099); the best checkpoint is kept. Test maps are never used for choices.
- One 2M-step run takes about 20-30 minutes on one CPU core.

### 6.2 Evaluation protocol (`docs/EVAL_PROTOCOL.md`)

- **Separate map sets.** Training 0-9999; validation 10000-10099; and a **fresh test split for each new question**, each used exactly once: 100000-100199 (first model), 200000-200199 (confirmation), 400000-400199 (buoyancy model), 500000-500199 (observation and tuning study), 700000-700199 (first residual run), 800000-800199 (final residual run). The double gyre is a held-out field type.
- **Pre-registration.** The test plan and decision rules were written down before each test was run.
- **Paired maps.** Every method runs on the same maps; time, energy and J are compared only on maps both methods solve (otherwise a method that fails hard maps would look fast).
- **Statistics.** 95% bootstrap confidence intervals over maps (resample the 200 maps 2000 times). Seed spread (± std over training seeds) is reported separately.
- **Decision rule.** "A beats B" only if A's success is not significantly lower **and** the J-ratio CI lies entirely below 1.

**Bootstrap worked example.** Per-map times 20, 22, 30 h have mean 24 h. Resampling the maps (1, 1, 3) gives 23.3 h; (3, 3, 2) gives 27.3 h. The spread of thousands of such means is the uncertainty due to *which* maps were drawn.

---

## 7. The result: what worked and what did not

### 7.1 Headline numbers

**Final Plain RL comparison** (buoyancy model, fresh maps 500000-500199, evaluated once):

| Method | Success |
|---|---|
| Planner, energy-aware (same coarse map) | **87.5%** |
| Planner, time-optimal | 89.5% |
| Plain RL (PPO), best tuned, 5 seeds | **67.5 ± 2.9%** |
| Straight line | 57.5% |
| Compensated rule | 54.5% |

- **Planner beats Plain RL:** success −20.0 points (CI −26.4 to −13.7) and J ratio 1.171 (CI 1.164 to 1.240), i.e. RL is about 17% more expensive on maps both solve.
- Plain RL reaches the goal more often than the straight line and the rule, but uses more energy, so on J it is **not significantly different** from either.

**Final Residual RL comparison** (fresh maps 800000-800199, 11 runs of 2M steps, evaluated once):

| Energy weight | Hybrid vs rule: J ratio [CI] | Success vs rule | Hybrid vs planner: J ratio | Success vs planner |
|---|---|---|---|---|
| 0 | 0.981 [0.962, 1.002] | +3.3 points | 1.142 | −35.7 points |
| **1 (main)** | **0.987 [0.972, 1.001]** | **+2.3 points** | 1.177 | −33.2 points |
| 4 | 0.993 [0.979, 1.004] | +2.3 points | 1.233 | −32.2 points |

On the same maps, main weight: planner 90.0%, Plain RL 70.8 ± 3.5%, hybrid 56.8%, rule 54.5%.

### 7.2 What worked

- The simulator, energy model and evaluation pipeline: reproducible from a seed, 72 automated tests, every number regenerated from raw CSVs by `python run_all.py`.
- The buoyancy-pump model creates a **real time-energy trade-off**, and the planner exploits it.
- Plain RL clearly **learned to use currents for steering**: without current information it falls to straight-line level; with it, it beats the straight line and the rule on success.
- The observation study reproduced the *direction* of Gunnarson's result.
- Residual RL is **slightly and consistently cheaper than the rule** it starts from (9 of 11 runs below the rule's J; all within 0.2%).

### 7.3 What did not work

- **The planner wins.** With the same information, the energy-aware planner beats Plain RL and Residual RL at every weight and in every study.
- **The glide-control finding.** Plain RL **never learned to use the glide angle**: it flies 22.5-23.8° at every energy weight (the middle of the range is 23.0°), while the planner moves its glide by about 8°. Six tuning ideas and two diagnostics did not change this. The diagnosis says why: at the main weight the glide is worth only 1-3% of J, its learning signal is buried in noise, and the planner's real advantage is route choice.
- **Residual RL did not learn the glide either.** Its glide changes by 3.6° between weights 0 and 4, but the rule alone changes by 4.1°; the learned part contributed −0.5°. Its gain over the rule (1.3% at the main weight) misses the pre-registered 2% bar and its CI touches 1.
- Hayes 2022 was therefore not applied, and the Zhang look-ahead trial was not completed.

### 7.4 How to state the result in one breath

"With the same information, the classical planner beats both kinds of RL by a wide margin. Plain RL beats a straight line on success but never learns to control its glide angle; a residual hybrid is about 1-2% cheaper than the rule it starts from but also does not learn the glide. It is an honest negative result in a 2-D simulation."

### 7.5 What is new (and what is not)

Not new: RL for gliders, RL for Zermelo problems, PPO in flows. What I can claim: an open, CPU-reproducible benchmark that combines a glider-scale buoyancy-pump energy model, energy-aware planner baselines with the same information, paired held-out maps, several seeds, confidence intervals and pre-registered tests, with a negative result and a diagnosis of why the glide is not learned. I did not find a public repository that combines all of these, but my search was limited.

---

## 8. The MATLAB/Octave addendum

**What it is.** About 150 lines of MATLAB-language code in `matlab/` that re-implement the **same** stream-function eddy field, the RK2 glider motion, a straight-line heading and the current-compensated (crab) heading, then print time, path length and the simple (legacy) energy number. Files: `glider_params.m` (every number, with its Python source), `eddy_field.m`, `crab_heading.m`, `simulate_glider.m`, `glider_sim.m` (main script). It is **supplementary**: no RL, no planner, no buoyancy model, no 200-map evaluation.

**Why it exists.** An independent second implementation in a different language is a cheap way to catch typing or sign mistakes in the physics: if two separate codes give the same numbers, an error in either is unlikely.

**Why Octave instead of MATLAB.** I had **no MATLAB licence**. GNU Octave is free and runs `.m` files. I used only core functions (no toolboxes, no Simulink, MATLAB-compatible syntax), so it *should* run unchanged in MATLAB, but **I have not tested that** and say so.

**The cross-check.** `matlab/compare_with_python.py` runs the same hand-set field, start and goal through the real Python code:

| Heading law | Octave | Python |
|---|---|---|
| Straight line | 36.67 h, 41.31 km, 67.62 kJ | identical |
| Current-compensated | 23.17 h, 33.43 km, 43.79 kJ | identical |

The two trajectories agree to 0.0005 m (CSV rounding). The field check: u and v match the stream-function derivatives to about 3e-9 m/s and the divergence is about 2e-13 per second on a 51 × 51 grid.

**Honest caveat.** The eddy layout was hand-chosen so that both laws reach the goal and the difference is visible. The compensated law winning in that figure proves nothing general; the valid comparison is the 200-map Python evaluation.

---

## 9. The technologies and why each was used

| Tool | What it is and why I used it | Analogy |
|---|---|---|
| **Python 3.13** | All simulator, planner, training and plotting code (package `glider_rl` in `src/`). | The common language every tool speaks. |
| **NumPy** | Fast arrays: currents, positions, headings. | A calculator that works on a whole spreadsheet column at once. |
| **SciPy** | Only its fast sparse-graph Dijkstra, for the planner. | A ready-made GPS routing engine. |
| **pandas** | Every episode is a CSV row; summaries are computed with pandas. | Excel you can script. |
| **matplotlib, imageio** | Figures, and GIF/MP4 demo animations. | A drawing machine and a flip-book binder. |
| **Gymnasium** | The standard RL environment interface (`reset`, `step`); my `GliderEnv` passes its checker. | A universal plug socket for RL. |
| **Stable-Baselines3 + PyTorch** | Well-tested PPO implementation; PyTorch runs the small neural network on the CPU. | Buying a certified engine instead of building one. |
| **PPO** | The RL algorithm: collect experience, then make small, clipped policy updates. Stable, simple, recommended by Mecanna et al. for flows. | A driver who corrects the steering in small safe amounts. |
| **Dijkstra (A\* family)** | Classic cheapest-path search on a graph; the strong baseline. | Google Maps with traffic, where traffic = current. |
| **YAML configs** | Every number in `configs/default.yaml` and `configs/buoyancy.yaml`; nothing hard-coded. | A game's settings menu. |
| **pytest** | 72 automated tests (divergence, RK2 accuracy, Table II, reward bookkeeping, untrained residual = rule...). | Smoke alarms in the code. |
| **Bootstrap statistics** | Confidence intervals by resampling maps. | "If I had drawn 200 other maps, how different would it be?" |
| **TensorBoard** | Training dashboards (the repository keeps the CSV logs instead). | A car's dashboard during training. |
| **git / GitHub** | Version history and hosting. | A time machine with a shared drive. |
| **GNU Octave** | Runs the MATLAB-language cross-check without a licence. | A free player for the same music format. |
| **pandoc, python-docx, python-pptx, LibreOffice** | Build the report and slides straight from the result files, so numbers are copied, not retyped. | A printing press fed directly by the data. |

---

## 10. Limitations

- **2-D reduced model:** depth-averaged currents, cycle-averaged speed and power; no 3-D structure, no tides.
- **Synthetic currents:** procedurally generated eddies and jets, mostly static; no ocean model or forecast errors.
- **Energy model partly assumed:** net buoyancy, pump share and zero turning cost are assumptions; checked against published numbers, never against a real glider. The trade-off vanishes at high hotel load (3.5 W).
- **10-minute control step:** real gliders change heading mostly at the surface, every few hours.
- **No mission range in km:** no battery-capacity source was read.
- **One planner with a coarse map:** a better planner would widen the gap; a time-varying flow or forecast error could narrow it.
- **RL budgets:** 2M steps, 3-5 seeds, one algorithm (PPO), six tuning configurations; more could change the RL numbers.
- **Literature:** four papers read in the parts used; several energy papers paywalled.
- **MATLAB check:** one hand-chosen map; run in Octave, not in MATLAB.

---

## 11. How AI tools were used

AI coding assistants were used for much of the coding, the experiment automation and the drafting of documents, under my direction: I chose the topic and research question, asked for the specific extensions (energy-model redesign, glide diagnostics and the Hayes gate, residual RL and its larger rerun, the MATLAB check), and checked the results against the files. Some design decisions were taken by the assistant and are recorded in `docs/ASSUMPTIONS.md`. I take responsibility for the content and have to be able to explain all of it, which is what this file is for. Check the course's AI-use policy; the report carries a one-line acknowledgement.

---

## 12. Glossary and numbers to remember

**Glossary.**

- **Stream function (ψ):** a scalar field whose slopes give the current; guarantees divergence-free flow.
- **Divergence-free:** ∂u/∂x + ∂v/∂y = 0; no water appears or disappears.
- **Eddy / jet / double gyre:** a rotating patch / a narrow fast stream / two big counter-rotating cells (held out for testing).
- **Glide angle γ:** angle of the glide path below horizontal; steeper = faster, more energy per km.
- **Hotel load:** constant electronics power (0.5 W here).
- **Dive cycle:** one dive and climb (about 5.7 h, 5.3 km at the nominal glide).
- **Crab heading:** aiming into the current so the ground track points where you want.
- **RK2:** second-order midpoint integration.
- **Policy / PPO:** the learned controller / the algorithm that trains it.
- **Seed:** a number that fixes randomness (for maps or for training).
- **Validation / test / fresh split:** maps for choices / maps used once for final numbers / a never-used set of map seeds.
- **Pre-registration:** writing the test and decision rules before running the test.
- **Paired comparison:** all methods on the same maps.
- **Bootstrap CI:** uncertainty range from resampling maps.
- **J, J ratio:** weighted time+energy cost; ratio > 1 means worse than the reference.
- **Plain RL (PPO):** network outputs heading and glide, learned from scratch.
- **Residual RL (hybrid):** compensated rule + learned bounded correction.

**Numbers to remember.**

| What | Number | File |
|---|---|---|
| Glider speed range (glide 18.9-27.2°) | 0.243-0.297 m/s; 7.1-9.2 kJ/km | `energy.py` |
| Plain RL final test (500000-500199) | 67.5 ± 2.9% vs planner 87.5%, straight 57.5%, rule 54.5% | `results/e_summary.csv` |
| Plain RL vs planner | −20.0 points (CI −26.4 to −13.7); J ratio 1.171 (CI 1.164-1.240) | `results/e_paired.csv` |
| Observation study | 56.3% / 60.8% / 64.8% | `results/e_summary.csv` |
| Plain RL glide | 22.5-23.8° at every weight (midpoint 23.0°); planner moves ~8° | `results/b_glide.csv`, `e_glide.csv` |
| Glide diagnostics | 0.24° and 0.30° change (needed 3°) | `results/e_glide_criterion.csv` |
| Residual RL, main weight | J 0.987 vs rule (CI 0.972-1.001), +2.3 points success | `results/i2_summary.csv` |
| Residual RL vs planner | J 1.14-1.23, success 32-36 points lower | `results/i2_criteria.csv` |
| Residual glide | gap 3.6° = rule's 4.1° − 0.5°: not learned | `results/i2_criteria.csv` |
| First (legacy) model | straight 65.5%, planner 95.0%, Plain RL 80.4 ± 2.7% | `results/summary.csv` |
| MATLAB/Octave check | 36.67 h vs 23.17 h, identical to Python; paths agree to 0.0005 m | `matlab/results/summary.csv` |
| Tests | 72 passing | `tests/` |
