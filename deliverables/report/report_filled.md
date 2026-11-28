# Introduction and Literature Review

## Project objective

An underwater glider crosses tens of kilometres of ocean at about 0.25 to 0.3 m/s. Ocean currents in the same region can be as fast as the glider itself, so *where* the glider is steered matters as much as how fast it flies. This report describes a simulation study of one question:

> Can a learned policy that controls both the heading and the glide setting of an underwater glider, under a physics-informed buoyancy-pump energy model, reach a goal faster and with less energy than straight-line steering and than energy-aware classical planners that may choose the same glide setting, in simulated eddying currents?

The problem is a Zermelo navigation problem (shortest-time travel of a vehicle through a flow) with a second objective, energy. The work compares four families of controllers on identical, held-out, randomly generated current maps: a straight-line heading, a local current-compensated heuristic, a Dijkstra grid planner, and a reinforcement-learning (RL) policy trained with Proximal Policy Optimization (PPO) [1]. Everything is reproducible on a CPU laptop from the repository. **This is a simulation study. Nothing in it is validated against a real glider.**

The work was done in tracks. Track A built the simulator, the baselines and the RL pipeline with a simple "legacy" energy model. Track D replaced the energy model by a buoyancy-pump model and added a glide-angle action, with a pre-registered evaluation on a fresh map split. Track E (observation study and glide-focused tuning) was still running when this document was generated; its results appear in Section 5.7 as TBD until the report is regenerated.

## Literature review

### How the papers were read

The repository's literature folder lists 30 papers (`literature/papers_table.md`). Only some were read in full. I say plainly which, because the claims below depend on it.

* **Read in full (text):** Leonard and Graver 2001 [2]; Gunnarson et al. 2021 [3]; Mecanna et al. 2025 [4]; Braghin et al. 2026 [5]. Yang et al. 2022 [6] was read in the parts used to build the energy model (pitch limits, cycle energy structure, Fig. 10a).
* **Abstract or record page only (not read in full):** every other paper cited below, including Rudnick and Cole 2011 [7] (only the numbers quoted from its abstract are used), Jing et al. 2025 [8], Zhang et al. 2025 [9], Darvariu et al. 2026 [10], Parfenyev 2026 [11] and the RL tool papers. Statements about these papers repeat what the repository's literature notes record from their abstracts and nothing more.

### What each paper contributed

| Paper | What it did | What this project took from it | How it was read |
| :--- | :--- | :--- | :--- |
| Leonard & Graver 2001 [2] | Model-based feedback control of gliders; steady-glide force balance, glide polar, feasibility condition. | Glide polar shape, $v_h(\gamma)$, constant-speed 2-D justification (code check against its Table II). | Full text |
| Yang et al. 2022 [6] | Net buoyancy and pitch matching; cycle energy with hotel load, pump and fixed parts; range per energy. | Pitch limits (glide range), cycle-energy structure, Fig. 10a calibration, hotel load range. | Parts used (not all sections) |
| Gunnarson et al. 2021 [3] | RL (V-RACER) for a fixed-speed swimmer in a cylinder wake; observation study: flow-blind 39.4%, vorticity 47.2%, velocity 99.9%; compared with an optimal-control planner. | Observation-study design; relative-position idea; x10 reward-shaping scale (tested in Track E); RL vs global planner expectation. | Full text |
| Mecanna et al. 2025 [4] | Critical assessment of RL for microswimmers: tuned PPO matches an analytic local "surfing" heuristic; Q-learning and A2C do not. | PPO recipe (obs normalisation, LR decay, target KL 0.02); compare with a local-information baseline; best checkpoint on validation; multiple seeds. | Full text |
| Braghin et al. 2026 [5] | TD3 in a chaotic double gyre with five observation sets; velocity history best (about 71%), naive about 49%. | Same observation-study ordering; do not give global field parameters; double gyre as held-out field. | Full text |
| Jing et al. 2025 [8] | Energy-optimised glider path planning comparing A*, MPC and RL; range-to-energy metric. | Motivation for an explicit glider energy metric and planner baselines. | Abstract only |
| Zhang et al. 2025 [9] | PPO with a look-ahead state for Zermelo navigation when the agent is slower than the flow (code public). | Closest method match; context for what RL can do with extra information. | Abstract only |
| Darvariu et al. 2026 [10] | Online MCTS navigation planner on real gliders, compared with straight-to-goal. | Real-world straight-line baseline context. | Abstract only |
| Rudnick & Cole 2011 [7] | Glider sampling statistics; reference dive: 1000 m and back in 5.6 h over 5.3 km at 0.26 m/s. | Calibration of the drag scale and the reference glide angle. | Abstract numbers only |
| Parfenyev 2026 [11] | Optimal navigation in 2-D flows: control theory against RL. | Expectation that local-sensing RL approaches but does not beat optimal control. | Abstract only |
| Schulman et al. 2017 [1] | Proximal Policy Optimization algorithm. | The learning algorithm. | Known method |
| Raffin et al. 2021 [12] | Stable-Baselines3 implementations. | PPO implementation. | Known tool |
| Agarwal et al. 2021 [13] | Statistical practice for RL evaluation (bootstrap CIs, many seeds). | Evaluation design (bootstrap over maps and seeds). | Abstract only |

Table: Table 1. What each paper contributed to this project

### Gap and what can be claimed

Gliders are the natural vehicle for the problem (slow, long missions, energy-limited), and glider path planning with energy models and with RL has been published [8, 9, 10]. The Zermelo problem has been attacked with RL for microswimmers and point agents [3, 4, 5, 11]. The repository's novelty check (`literature/novelty_check.md`) finds several published glider RL and energy-planning papers, so **"first RL glider planner" is not a defensible claim and I do not make it**. What the check allows is a claim about the combination and the evaluation rigour: an open, CPU-reproducible benchmark with glider-scale parameters, an explicit vehicle energy model with a time-energy sweep, energy-aware classical planner baselines on paired maps, and multi-seed confidence intervals. The new knowledge is mostly negative and diagnostic, as Section 5 shows.

### Limitations that apply to everything below

1. The model is a 2-D reduction: no dive-by-dive simulation, depth-averaged currents, constant-in-time glide speed within a step.
2. All currents are synthetic (eddies, jet, double gyre), not ocean-model data.
3. The energy model is partly assumed (Section 2.5 lists which parameters are sourced and which are assumed).
4. There is no validation against a real glider.

# Mathematical Modelling

## Domain and task

The domain is a square of side $L = 50$ km. A task ("map") is fixed by an integer seed: a current field, a start point and a goal at 20 to 35 km distance, both at least 3 km from the walls. The goal is reached when the glider ends a control step within $r_g = 1$ km of it. Leaving the domain or exceeding 400 steps of $\Delta t = 600$ s is a failure.

## Stream-function currents and the divergence-free check

Currents are generated from a scalar stream function $\psi(x,y,t)$ so that they are incompressible by construction:
$$
u = \frac{\partial \psi}{\partial y}, \qquad v = -\frac{\partial \psi}{\partial x}, \qquad
\nabla\!\cdot\!\mathbf{u} = \frac{\partial^2 \psi}{\partial x\,\partial y}-\frac{\partial^2 \psi}{\partial y\,\partial x} = 0 .
$$
Three field families are used (Figure 1):

* **Gaussian eddies** with a weak uniform drift: $\psi=\sum_i s_i A_i \exp\!\big(-r_i^2/2R_i^2\big)$, $A_i = p_i R_i\sqrt{e}$, so each eddy has a peak swirl speed $p_i$ at $r_i=R_i$; $R_i\in[5,12]$ km, $p_i\in[0.1,0.5]$ m/s, $s_i=\pm1$ sets the spin, 3 to 6 eddies per map.
* **Meandering jet**: $\psi = U W \tanh\!\big((\eta-\eta_c(\xi))/W\big)$ with $\eta_c=\eta_0+a\sin(k\xi+\phi)$, core speed $U\in[0.2,0.5]$ m/s, width $W\in[3,6]$ km.
* **Double gyre** (Shadden-type, 2-day period), used only as a held-out test field: $\psi = \pm A\sin(\pi f(X,t))\sin(\pi Y)$ with $f=\epsilon\sin(\omega t)X^2+(1-2\epsilon\sin\omega t)X$.

Train, validation and test maps mix eddies (70%) and jets (30%); the double gyre is never seen in training.

![Figure 1. Example currents: eddies, jet, double gyre. Figure source: `deliverables/diagrams/make_diagrams.py`.](assets/fig_fields.png){width=100%}

**Divergence check.** I verified incompressibility numerically on 400 random interior points per field with central differences (step 50 m): the largest $|\nabla\!\cdot\!\mathbf{u}|$ is 7.0e-10 s⁻¹ (eddies), 1.3e-09 s⁻¹ (jet) and 9.2e-11 s⁻¹ (double gyre), against typical velocity-gradient scales of order $10^{-5}$ s⁻¹. That is finite-difference round-off, i.e. zero to numerical precision. The unit tests additionally pin the sign convention (positive $\psi$ bump rotates counter-clockwise).

## Glider kinematics and RK2 integration

The glider moves through the water at speed $V$ along heading $h$; its ground velocity is the sum of its own motion and the current:
$$
\dot{x} = V\cos h + u(x,y,t),\qquad \dot{y} = V\sin h + v(x,y,t).
$$
At each control step the heading is changed by $\Delta h\in[-30^\circ,30^\circ]$ (applied instantaneously) and held for $\Delta t=600$ s. The position is advanced with the explicit midpoint (RK2) rule using two sub-steps of $\Delta t/2$ each:
$$
\mathbf{k}_1=\mathbf{g}(\mathbf{p}_n,t_n),\quad
\mathbf{p}_{n+1}=\mathbf{p}_n+\tau\,\mathbf{g}\big(\mathbf{p}_n+\tfrac{\tau}{2}\mathbf{k}_1,\;t_n+\tfrac{\tau}{2}\big),\qquad \tau=\Delta t/2,
$$
where $\mathbf g$ is the ground velocity. A unit test shows the RK2 error in a strong eddy is below 10% of the explicit Euler error against a fine reference. In the legacy model $V=0.3$ m/s is constant; in the buoyancy model $V$ is replaced by the horizontal speed $v_h(\gamma)$ chosen by the glide angle (below).

## Steady-glide and buoyancy-pump energy model

A real glider does not "fly" at a chosen speed; it changes its buoyancy and glides along a saw-tooth path. The model used in Track D follows Leonard and Graver [2] for the glide physics and Yang et al. [6] for the structure of the cycle energy.

**Steady glide [2].** With drag $D=(K_{D0}+K_D\alpha^2)V^2$ and lift $L=K_L\alpha V^2$ at angle of attack $\alpha$, a steady glide at glide angle $\gamma$ satisfies $D=L\tan\gamma$, i.e.
$$
K_D\alpha^2-K_L\tan\gamma\;\alpha+K_{D0}=0,
$$
with the smaller root taken as $\alpha$, and net buoyancy $B=\sqrt{D^2+L^2}=C_R(\gamma)V^2$. Horizontal and vertical speeds are $v_h=V\cos\gamma$ and $w=V\sin\gamma$. A steady glide exists only if $\tan\gamma\ge 2\sqrt{K_DK_{D0}}/K_L$. The ROGUE coefficients of [2] ($K_{D0}=18$, $K_D=109$, $K_L=306$ N s²/m²) fix the *shape* of the speed-versus-angle curve; one drag scale $k=0.83$ is calibrated so that $v_h=0.26$ m/s at the reference glide $\gamma_c=\arctan(2\,\text{km}/5.3\,\text{km})=20.7^\circ$ (1000 m dive and back over 5.3 km, from the abstract of [7]). Then $V(\gamma)=V_c\sqrt{C_R(\gamma_c)/C_R(\gamma)}$, and $B$ drops out of the speed.

**Dive cycle.** For dive depth $d=1000$ m: $t_{cyc}=2d/w$, range per cycle $R_{cyc}=2d/\tan\gamma$.

**Energy per cycle (structure of [6]).**
$$
E_{cyc}=P_{h}\,t_{cyc}+E_{fix}+E_{pump},\qquad E_{pump}=\frac{2Bd}{\eta},
$$
with hotel power $P_h=0.5$ W, pump work against the hydrostatic pressure at depth, and a fixed cost per cycle for communications and attitude control. The non-hotel energy $E_0=E_{fix}+E_{pump}=29.4$ kJ per 1000 m cycle is derived from the range-per-energy curve read off Fig. 10a of [6]. The cycle-averaged power is $P(\gamma)=P_h+(E_{fix}+E_{pump})/t_{cyc}$ and one control step of $\Delta t$ at glide angle $\gamma$ moves the glider through the water at $v_h(\gamma)$ and spends $P(\gamma)\,\Delta t$.

**Consequence.** Over the allowed range $\gamma\in[18.9^\circ,27.2^\circ]$ (from the pitch limits $6^\circ<|\text{pitch}|<20^\circ$ of [6]) the horizontal speed is 0.243 to 0.297 m/s and the energy is 7.1 to 9.2 kJ/km (Figure 2). A steeper glide is faster over the ground but needs more pump strokes per kilometre. This is the time-energy trade-off the legacy model lacked.

![Figure 2. Cycle-averaged horizontal speed and energy per kilometre versus glide angle.](assets/fig_glide_polar.png){width=85%}

![Figure 3. Block diagram of the energy model and how it enters each control step.](assets/diag_energy_model.png){width=100%}

**Legacy energy model and why it was replaced.** Track A used $e_{step}=(P_h+P_{turn}|\Delta h|/\pi)\,\Delta t$ with $P_h=0.5$ W, $P_{turn}=5$ W and constant speed 0.3 m/s. It is an assumption with no source. Energy then equals hotel power times time plus a turning term, so energy is almost perfectly correlated with time: any positive energy weight just discourages turning, and the Track A Pareto sweep showed no real time-energy trade-off (planner 44.4 to 44.5 kJ at every weight). It was replaced because a trade-off study needs an energy model in which flying differently costs energy differently. The legacy model remains in the code as `energy_model: legacy` (the default), pinned by a parity test, so all Track A results are reproducible.

## Sourced and assumed parameters

| Parameter | Value | Status / source |
| :--- | :--- | :--- |
| Steady-glide equations, feasibility condition | L&G eqs. 39-42 | Sourced [2] |
| Polar $K_{D0}, K_D, K_L$ | 18, 109, 306 N s²/m² | Sourced (ROGUE lab vehicle, shape only); applying it to an ocean glider is an assumption |
| Drag scale $k$ (calibration) | 0.83 | Calibrated to $v_h=0.26$ m/s at the reference glide [7] (abstract) |
| Dive depth | 1000 m | From [7] and [6] reference cycles |
| Glide-angle range | 18.9 to 27.2 deg | Sourced pitch limits 6 to 20 deg [6] mapped through the polar |
| Hotel power $P_h$ | 0.5 W | Sourced range 0.5 to 3.5 W [6]; lowest value used (sensitivity checked) |
| Non-hotel cycle energy $E_0$ | 29.4 kJ | Derived from Fig. 10a of [6] (read off the plot, about ±0.005 m/J) |
| Pump share of $E_0$ | 0.7 | ASSUMED (range 0.5 to 0.9 tested) |
| Net buoyancy $B$ | 4 N | ASSUMED (range 1 to 10 N in [6]); only sets the implied pump efficiency ($\eta\approx0.39$) |
| Turning cost | 0 W | ASSUMED (no source read) |
| Surface time, communications | inside $E_{fix}$; time 0 | ASSUMED |
| Currents | depth-averaged 2-D | ASSUMED |

Table: Table 2. Parameters of the buoyancy-pump energy model: sourced versus assumed

## Reward function

Every term of the per-step reward is logged. With $d_n$ the distance to the goal after step $n$ and $d_0$ the initial distance,
$$
r_n=-w_t\frac{\Delta t}{T_s}-w_e\frac{e_n}{E_s}+k_p\frac{d_{n-1}-d_n}{d_0}
+b_{goal}\,\mathbb{1}_{goal}-b_{fail}\,\mathbb{1}_{out}-b_{to}\,\mathbb{1}_{timeout}.
$$
Here $T_s=d_0/V$ is the still-water straight-line time and $E_s=P_{nom}T_s$ the energy of flying it at the nominal glide, so both cost terms are $O(1)$. The progress term is a potential difference and telescopes in the undiscounted return, so it speeds learning without changing which policy is optimal. Constants: $k_p=5$, $b_{goal}=b_{fail}=b_{to}=5$, $w_t=w_e=1$ in the main configuration. The Pareto study sweeps $w_e/w_t\in\{0,0.25,1,4,16\}$ with $w_t+w_e=2$. The same weighted objective $J=w_t\,T/T_s+w_e\,E/E_s$ is computed for all methods, so they can be ranked on one number.

## Observation vector

The legacy observation has 62 entries, expressed in a goal-aligned frame (x axis toward the goal): distance to goal (two normalisations), heading relative to the goal direction ($\sin,\cos$), local current (along, across) divided by $V$, a $5\times5$ patch of currents at 2 km spacing (an $8\times8$ km window aligned with the goal direction), elapsed time, energy used, normalised world position (so the walls are visible) and the goal bearing. The buoyancy model adds the last glide setting and an $11\times11$ coarse world-frame current map of the whole domain at 5 km spacing (242 entries), giving 305 entries. A world-frame version of the legacy observation learned only about 5% success in a 300k-step check; the goal-frame version reached about 75%, so the goal frame was adopted (`docs/ASSUMPTIONS.md`).

## Action space

Legacy: one action in $[-1,1]$, the heading change $\Delta h=30^\circ a_1$. Buoyancy: a second action $a_2\in[-1,1]$ mapped linearly onto the glide angle range $[18.9^\circ,27.2^\circ]$. The midpoint of that range is $23.0^\circ$, which is where an untrained Gaussian policy starts; this matters for the diagnosis in Section 5.4.

# Control Strategy

![Figure 4. Control loop block diagram: the same environment is driven by four controllers.](assets/diag_control_loop.png){width=100%}

Four controllers act in the same environment with the same dynamics, turn limit, energy model and start heading (pointing at the goal). They differ in what they know and how they decide (Figure 4).

## Straight-line

Point the nose at the goal at every step and fly the nominal glide ($20.7^\circ$). It uses no information about currents and is the naive reference, and the paired reference for energy ratios.

## Current-compensated heuristic

A local-information baseline in the spirit of the "surfing" policy of [4], which uses only local flow information. Each step it computes the Zermelo crab heading that cancels the cross-track current at the glider and heads toward the goal, and picks the glide angle (from five levels) that minimises $(w_t+w_eP/P_{nom})/\text{ground speed toward the goal}$. A variant `compensated_nom` keeps the nominal glide. It sees the same local current the RL agent sees but not the map.

## Dijkstra / A* planner with the same glide options

A grid planner (1 km nodes, 16-connected, state = cell plus arrival direction so turns can be charged). For each edge the ground speed uses the current at the edge midpoint and the crab heading that cancels the cross-current; edges with cross-current above the glider speed are removed. In the buoyancy model the planner chooses the glide level per edge from five evenly spaced angles in the same range with the same energy model, minimising $w_t\,T+w_e\,E$ (time-optimal version: $w_e=0$). A look-ahead (2 km) path follower tracks the path using the local current. **Fairness:** in the main comparison the planner plans on exactly the $11\times11$ coarse map that RL observes (bilinear interpolation). A separately labelled *privileged* experiment lets the planner use the true 1 km field.

## PPO policy and the recipe actually used

The policy is a PPO actor-critic (two hidden layers of 128 units, Gaussian actions, Stable-Baselines3 [12]) trained for 2 million steps with 8 vectorised environments on a CPU. The settings come from the lessons of Mecanna et al. [4] and Gunnarson et al. [3]. Table 3 states which of them were actually used.

| Lesson (source) | Used here? | Detail |
| :--- | :--- | :--- |
| Vectorised environments [4] | Yes | 8 environments, 256 steps each per rollout, batch 256, 10 epochs |
| GAE, fixed-length rollouts [4] | Yes | $\gamma=0.99$, $\lambda=0.95$ (SB3 defaults) |
| Observation normalisation [4] | Track D/E: yes; Track A: no | VecNormalize on observations only |
| Learning-rate decay [4] | Yes (stable variant, Track D/E) | Linear decay to 0 from $3\times10^{-4}$ |
| Target KL 0.02 [4] | Yes (stable variant, Track D/E) | Added after a 6M-step Track A run became unstable |
| Clip 0.1 [4] | No (clip 0.2 kept); tested in Track E (`clip01`) | Selected on validation maps only |
| Entropy coefficient 0 [4] | Yes | Tested 0.005 in Track E (`ent`) |
| Separate small actor 2x40, critic 2x100 [4] | No (128x128); tested in Track E (`mecanna`) |  |
| Deterministic evaluation, best checkpoint [4] | Yes (Track D/E, validation return every 200k steps) |  |
| Many seeds [4] | 5 seeds at the main weight, 3 elsewhere | Mecanna used 10 |
| Careful hyper-parameter tuning [4] | Limited | Two sanity checks (Track A) and six pre-registered configurations (Track E) |
| Reward shaping x10 [3] | Tested in Track E (`shape10`) | Dense terms multiplied by 10, terminal terms unchanged |
| Relative (not absolute) position [3] | Dropped in study variants (a), (b); kept in main | Absolute position lets the agent see the walls |

Table: Table 3. Training recipe: lessons from Mecanna et al. and Gunnarson et al. and what was used

![Figure 5. Training pipeline.](assets/diag_rl_training.png){width=100%}

## The observation study (Gunnarson et al.)

Gunnarson et al. [3] found that a swimmer that senses only its position relative to the target reaches the target far less often than one that also senses the local velocity (flow-blind 39.4%, vorticity 47.2%, velocity 99.9% in their wake problem). Braghin et al. [5] report the same ordering in a double gyre (naive about 49% to velocity-history about 71%). Track E repeats the *design* of that study in our setting with three observation levels: (a) flow-blind (goal-relative entries plus time, energy and last glide), (b) (a) plus the local current, (c) the full Track D observation (local current, patch, position, coarse global map). Note that (c) adds three things to (b), so the study measures "blind vs local current vs everything", as in the source papers, not a one-factor ablation. Results are in Section 5.7.

# Methodology

## Implementation

The code is a Python package (`src/glider_rl`): `fields.py` (stream-function maps), `dynamics.py` (RK2 kinematics), `energy.py` (buoyancy model), `env.py` (Gymnasium environment), `baselines.py` and `planner.py`, `train.py` and `experiments.py` (PPO), `evaluate.py` (paired summaries, bootstrap CIs), `plots.py` and `animate.py`. The repository has 63 unit tests (`pytest -q`) and a configuration file `configs/default.yaml` holding every number; `configs/buoyancy.yaml` switches the energy model. A single command, `python run_all.py`, regenerates every table, figure and animation from the saved raw results, without a model.

## Evaluation protocol

![Figure 6. Map splits and the evaluation protocol.](assets/diag_eval_protocol.png){width=100%}

The protocol was written before any test result existed (`docs/EVAL_PROTOCOL.md`) and each new study was pre-registered with a fresh map split before its evaluation:

* **Splits.** Train seeds 0 to 9999 (sampled at every reset). Validation seeds 10000 to 10099 for all design decisions and checkpoint selection. Test splits that were used once each: 100000 to 100199 and 200000 to 200199 (Track A), 400000 to 400199 (Track D, fresh), 500000 to 500199 (Track E, fresh). A held-out double gyre test uses the same seeds with the field forced to a double gyre.
* **Paired maps.** All methods run the same maps. Time and energy are compared only on maps that all compared methods (and all RL seeds) solve, so averages are not biased by which maps each method fails.
* **Seeds and statistics.** RL: 5 training seeds at the main weight, 3 at each other weight. Success: mean $\pm$ std over training seeds; 95% percentile bootstrap CI over maps (2000 resamples) of the seed-averaged per-map success [13]. Paired per-map ratios (time, energy, $J$) give CIs for method comparisons.
* **Decision rule (Track D, pre-registered).** "RL beats X" only if the success-difference CI does not lie below 0 *and* the paired $J$-ratio CI lies entirely below 1; "X beats RL" if the success CI lies entirely below 0 or the $J$-ratio CI lies entirely above 1; otherwise "no significant difference". A genuine time-energy trade-off needs two weights A, B with the paired time ratio CI below 1 and the energy ratio CI above 1.
* **Checkpoints.** The RL model evaluated is the checkpoint with the best validation return (checked every 200k steps and at the end); each final model is evaluated once on the fresh split.

# Results and Discussion

All numbers in this section are produced from the CSV files in `results/` by `deliverables/build_report.py`; the Track D numbers are on the fresh split (seeds 400000 to 400199, 200 maps) with the main weight $w_t=w_e=1$. Figures are from `results/figures/`. A value shown as TBD was not available when this document was generated.

## Headline comparison (buoyancy model)

| Method | Success [95% CI] | Time [h] | Energy [kJ] | Energy / straight |
| :--- | ---: | ---: | ---: | ---: |
| Straight line (nominal glide) | 63.0% [56.0%, 70.0%] | 25.3 | 176.9 | 1.00 |
| Current-compensated (local info) | 58.5% [52.0%, 65.5%] | 24.9 | 182.4 | 1.08 |
| Planner, time only (coarse map) | 91.5% [87.5%, 95.0%] | 20.7 | 204.2 | 1.17 |
| Planner, energy-aware (coarse map) | 90.0% [85.5%, 94.0%] | 23.5 | 162.2 | 0.93 |
| RL (PPO) | 69.4% ± 3.0 [63.4%, 75.2%] | 24.6 ± 0.7 | 193.2 ± 5.5 | 1.10 ± 0.03 |
| Random policy | 5.0% [2.0%, 8.0%] | - | - | - |

Table: Table 4. Headline results, buoyancy model, fresh test split (main weight)

Table notes: time and energy are means over the 91 maps every method solves; energy/straight is the per-map ratio on maps both solve; RL is mean $\pm$ std over 5 training seeds, CI is the map bootstrap. The planner and RL rows use the same coarse $11\times11$ map. The privileged planner on the true field reaches 94.0% success with energy/straight 0.92 (a separate, labelled experiment).

![Figure 7. Headline results on the fresh split (Track D). Figure from `results/figures/b_results_main.png`.](../results/figures/b_results_main.png){width=100%}

**Pre-registered verdicts.**

| RL vs | Success diff. [95% CI] (points) | Time ratio | Energy ratio | $J$ ratio [95% CI] | Verdict |
| :--- | ---: | ---: | ---: | ---: | :--- |
| Straight line | 6.4 [3.2, 9.8] | 0.98 | 1.10 | 1.04 [1.02, 1.06] | Straight line better |
| Current-compensated | 10.9 [6.0, 15.8] | 0.97 | 1.06 | 1.02 [0.98, 1.04] | no significant difference |
| Planner, time only | -22.1 [-28.4, -16.1] | 1.21 | 0.97 | 1.07 [1.07, 1.18] | Planner, time only better |
| Planner, energy-aware | -20.6 [-27.1, -14.3] | 1.07 | 1.24 | 1.15 [1.15, 1.26] | Planner, energy-aware better |

Table: Table 5. Pre-registered comparisons of RL with each baseline (paired maps)

In words: the energy-aware planner, with the same information, is better than RL on success (20.6 points, CI -27.1 to -14.3) and on the objective ($J$ ratio 1.15 (CI 1.15 to 1.26)). RL beats straight-line on success but loses on the energy-weighted objective. RL cannot be separated from the local compensated heuristic on $J$, although it succeeds more often. These are the results; they are not the ones I hoped for.

## Held-out double gyre

| Method | Success [95% CI] | Time [h] | Energy [kJ] | Energy / straight |
| :--- | ---: | ---: | ---: | ---: |
| Straight line (nominal glide) | 88.0% [83.5%, 92.0%] | 29.5 | 205.9 | 1.00 |
| Current-compensated (local info) | 87.0% [82.0%, 91.5%] | 28.9 | 234.9 | 1.16 |
| Planner, time only (coarse map) | 98.5% [96.5%, 100.0%] | 22.5 | 221.8 | 1.10 |
| Planner, energy-aware (coarse map) | 98.0% [96.0%, 99.5%] | 25.7 | 176.8 | 0.87 |
| RL (PPO) | 91.9% ± 0.7 [88.6%, 94.7%] | 27.4 ± 1.2 | 215.5 ± 3.8 | 1.05 ± 0.03 |

Table: Table 6. Held-out double gyre (descriptive)

Paired objective ratios $J$ (RL / reference, double gyre): vs energy-aware planner 1.17 [1.15, 1.22]; vs compensated 0.94 [0.91, 0.97]; vs straight 0.99 [0.98, 1.01].

The double gyre is an easier field for every method. The ordering matches the main split: the planner is best, RL is in between, and RL is better than the compensated heuristic.

## Time-energy trade-off

![Figure 8. Time-energy plane on common maps (Track D). Figure from `results/figures/b_pareto.png`.](../results/figures/b_pareto.png){width=95%}

| Family | $w_e/w_t$ | Success | Time [h] | Energy [kJ] | Mean glide [deg] |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Planner, energy-aware | 0 | 91.5% | 21.0 | 206.9 | 27.0 |
| Planner, energy-aware | 0.25 | 91.5% | 21.1 | 201.9 | 25.7 |
| Planner, energy-aware | 1 | 90.0% | 23.8 | 165.0 | 20.8 |
| Planner, energy-aware | 4 | 89.0% | 25.3 | 157.8 | 19.4 |
| Planner, energy-aware | 16 | 87.0% | 25.4 | 157.8 | 19.3 |
| Compensated | 0 | 58.5% | 22.6 | 222.9 | 27.2 |
| Compensated | 0.25 | 58.5% | 22.7 | 219.5 | 26.8 |
| Compensated | 1 | 58.5% | 25.2 | 184.6 | 23.8 |
| Compensated | 4 | 58.0% | 26.9 | 176.7 | 22.8 |
| Compensated | 16 | 57.5% | 27.1 | 176.5 | 22.7 |
| RL (3 seeds) | 0 | 69.5% | 23.8 | 193.9 | 23.3 |
| RL (3 seeds) | 0.25 | 66.5% | 24.2 | 202.7 | 23.4 |
| RL (3 seeds) | 1 | 67.5% | 24.9 | 195.4 | 22.9 |
| RL (3 seeds) | 4 | 70.2% | 24.7 | 196.5 | 22.9 |
| RL (3 seeds) | 16 | 68.7% | 24.6 | 197.1 | 23.2 |

Table: Table 7. Time-energy sweep: success, time, energy and mean glide by energy weight

Time and energy are means on the 82 maps every method in this sweep solves. Pre-registered test (a pair of weights with time-ratio CI below 1 and energy-ratio CI above 1): planner 9 of 10 pairs pass; compensated 10 of 10; RL 0 of 10. Example: planner at ratio 0 vs ratio 4: time ratio 0.844 [0.839, 0.849], energy ratio 1.315 [1.304, 1.327] (ratios are A/B per map, A = ratio 0).

The planner and the compensated heuristic show a genuine trade-off, produced by flying a shallower glide when energy is weighted: the planner's mean glide moves from 27.0 degrees (weight ratio 0) to 19.4 degrees (ratio 4). RL does not: no pair of RL weights meets the pre-registered test, and every RL point is dominated by the planner.

## The glide-control diagnosis

| Method | Mean glide [deg] | Std across maps / episodes [deg] |
| :--- | ---: | ---: |
| Straight line (nominal) | 20.7 | 0.0 |
| Compensated | 23.8 | 3.0 |
| Planner, ratio 0 | 27.0 | 1.0 |
| Planner, ratio 1 | 20.8 | 1.8 |
| Planner, ratio 4 | 19.4 | 1.1 |
| RL, ratio 0 | 23.3 | 2.3 |
| RL, ratio 1 | 22.9 | 2.3 |
| RL, ratio 4 | 22.9 | 2.8 |
| RL, ratio 16 | 23.2 | 2.0 |
| Random (sanity) | 23.0 | 0.2 |

Table: Table 8. Glide angle used by each method

The evidence (from saved logs; the causes were **not** tested by a new experiment) points to four findings:

1. **RL did not learn to use the glide setting.** Its mean glide is 22.9 to 23.4 degrees at every weight, the midpoint of the action range (23.0 degrees), while the planner moves its glide by about 8 degrees with the weight. RL therefore pays for a steeper-than-nominal glide in energy without getting the planner's speed.
2. **Learning stalled early.** Validation success stayed between 0.55 and 0.71 at every check (first check at 200k steps: 0.62 to 0.71), i.e. it plateaued immediately; 12 of the 17 selected checkpoints come from 200k or 400k steps; training success rose only from about 0.64 to 0.68 over 2M steps; the approximate KL sat near the 0.02 limit, so updates were often cut short.
3. **Information is not the bottleneck.** With the same coarse map the planner reaches 90.0% success and with the true field 94.0%; RL with the coarse map reaches 69.4%, only about 11 points above the local heuristic.
4. **Likely causes (untested).** The glide's effect on one 10-minute step's reward is small next to the progress shaping; the KL limit and learning-rate decay keep updates small; a plain MLP has to read 242 coarse-map entries; and compared with the legacy model (80 to 85% success) the larger observation and the 2-D action made learning harder.

Track E (Section 5.7) tests some of these hypotheses.

## Legacy-model results (Track A)

| Method | Test split success [95% CI] | Time [h] | Energy [kJ] | Energy / straight | Fresh split success |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Straight line | 65.5% [59.0%, 71.5%] | 26.1 | 47.7 | 1.000 | 67.5% |
| Planner, time | 95.0% [92.0%, 98.0%] | 23.5 | 45.7 | 0.987 | 96.0% |
| Planner, energy-aware | 94.5% [91.0%, 97.5%] | 23.6 | 45.7 | 0.985 | 95.5% |
| RL (PPO, main) | 80.4% ± 2.7 [75.5%, 84.9%] | 24.9 | 46.5 | 0.994 | 82.4% ± 1.8 |
| RL stable (exploratory) | 85.0% ± 2.6 [80.4%, 89.0%] | 24.4 | 45.3 | 0.973 | 85.6% ± 2.4 |

Table: Table 9. Legacy energy model (Track A) results

Legacy energy model, 200 test maps (seeds 100000 to 199), fresh confirmatory split (200000 to 199). Time and energy are on maps every method solves; the stable row uses its own common-map set.

In the legacy model, RL beat the naive straight line (80.4% vs 65.5%) but not the full-knowledge planner (95.0%). The planner sees the entire field while RL sees an $8\times8$ km patch, so this is the expected ordering for a local-sensing policy against a full-knowledge planner and should not be read as "RL beats classical planning". Ablations (3 seeds): removing the current observation gives 66.8% (straight-line level is 65.5%), so the RL advantage comes from using the flow; removing the energy term raises energy to 1.72 times straight-line because of constant turning; training on one fixed map gives 50.3% on unseen maps. A 6M-step run was worse than the 2M-step runs (75.0% vs 80.4%) because PPO became unstable; adding learning-rate decay and a KL limit raised success to 85.0%, confirmed on a fresh split at 85.6% vs 82.4% (a modest, consistent gain; the variant was designed after the test result was known, so the first number is exploratory).

## Sanity checks of the buoyancy model

| Check | Quantity | Model | Reference | Diff. [%] | Role |
| :--- | :--- | ---: | ---: | ---: | :--- |
| L&G Table II | alpha at 30 deg [deg] | 6.260 | 6.300 | -0.6 | code check |
| L&G Table II | V at 30 deg [m/s] | 0.302 | 0.300 | 0.8 | code check |
| L&G Table II | alpha at 45 deg [deg] | 3.444 | 3.500 | -1.6 | code check |
| L&G Table II | V at 45 deg [m/s] | 0.368 | 0.370 | -0.4 | code check |
| Spray cycle | horizontal speed [m/s] | 0.260 | 0.260 | 0.0 | calibrated (exact by construction) |
| Spray cycle | range per 1000 m cycle [km] | 5.300 | 5.300 | 0.0 | geometry (exact by construction) |
| Spray cycle | cycle time [h] | 5.662 | 5.600 | 1.1 | follows from speed+geometry (not independent) |
| Petrel-L model of Yang 2022 | cycle time at the same glide angle [min] | 356.782 | 327.000 | 9.1 | independent check (other glider) |
| Petrel-L model of Yang 2022 | horizontal speed [m/s] | 0.255 | 0.278 | -8.3 | independent check (other glider) |
| Petrel-L sea-trial average | cycle time at the same glide angle [min] | 326.512 | 340.000 | -4.0 | independent check (other glider) |
| Petrel-L sea-trial average | horizontal speed [m/s] | 0.264 | 0.253 | 4.1 | independent check (other glider) |
| Petrel-L Fig. 10a | range per energy at 0.5 W, Petrel-L glide [m/J] | 0.136 | 0.150 | -9.2 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 0.5 W, our nominal glide [m/J] | 0.134 | 0.150 | -10.7 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 1 W, Petrel-L glide [m/J] | 0.108 | 0.110 | -2.2 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 1 W, our nominal glide [m/J] | 0.106 | 0.110 | -3.2 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 2 W, Petrel-L glide [m/J] | 0.076 | 0.078 | -3.0 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 2 W, our nominal glide [m/J] | 0.076 | 0.078 | -3.1 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 3.5 W, Petrel-L glide [m/J] | 0.052 | 0.058 | -9.7 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 3.5 W, our nominal glide [m/J] | 0.053 | 0.058 | -9.3 | E0 fitted to these points (not independent) |

Table: Table 10. Sanity checks of the buoyancy model against numbers in two papers

The model reproduces the Leonard and Graver Table II values within 1.6% (a code check), matches the Rudnick and Cole reference cycle by construction, agrees with the independent Petrel-L cycle of Yang et al. within about 4 to 9%, and sits 10.7% below Fig. 10a energy per kilometre at the nominal glide (this one is not independent, because $E_0$ was fitted to that figure). The trade-off between a steep and a shallow glide (about +22% speed for about +30% kJ/km) survives changes of the polar, the calibration speed, the depth and the pump share. It shrinks with hotel load (about +20% at 1 W, +8% at 2 W) and vanishes at 3.5 W (`results/buoyancy_sensitivity.csv`). This is a check against numbers in two papers, **not** a validation against a real glider.

## Observation study and glide-focused tuning (Track E)

**TBD.** Track E (pre-registered observation study (a) flow-blind, (b) goal + local current, (c) full; and six glide-focused PPO configurations `clip01`, `ent`, `std`, `mecanna`, `shape10`, `gain3`, selected on validation maps only, then evaluated once on the fresh split 500000 to 500199) had not finished when this document was generated. The generator reads `results/e_val_configs.csv`, `e_summary.csv`, `e_paired.csv`, `e_glide.csv` and `e_best.txt` and fills this section automatically; rerun `python deliverables/build_all.py` after they are pushed. No number is given here because none exists yet.

## Demonstrations

Videos cannot play inside a Word document, so Figure 9 shows still frames from the animations. The animations themselves are in `results/figures/` and are regenerated by `python run_all.py`. **These demos were recorded with the legacy energy model and the committed small model** (`results/models/main_s0.zip`, training seed 0); the buoyancy-model RL models are not committed. To replay them or run a new one, see `HOWTOUSE.md`; for example `python -m glider_rl.animate --map 10006 --methods straight planner_time rl --rl-run results/models/main_s0.zip --out results/figures/my_demo`.

![Figure 9. Frames of `demo_3way_val10006` (start, middle, end). Red: straight line (captured by an eddy); orange: time-optimal planner; green: PPO.](assets/frames/demo_3way_val10006_montage.png)


![Figure 10. Frames of `demo_heldout_gyre_test100000` (start, middle, end), held-out double gyre.](assets/frames/demo_heldout_gyre_test100000_montage.png)


![Figure 11. Frames of `demo_rl_failure_val10000` (start, middle, end), a case where RL fails.](assets/frames/demo_rl_failure_val10000_montage.png)


## Discussion

* **What is solid.** The simulator, the planner and the evaluation pipeline are tested (63 tests pass) and reproducible. A glide-angle trade-off exists in the buoyancy model and is exploited by the planner and by the local heuristic.
* **What the results say about RL.** With the same information as the planner, PPO as trained here does not beat the classical planner, in either energy model. This is consistent with the original swimmer study [3], where RL with velocity sensing was 15 to 23% slower than a full-knowledge optimal-control solution on three example pairs, but the setups differ and the numbers are not directly comparable.
* **What is not shown.** That RL cannot learn the glide control. The diagnosis lists likely causes that were not tested separately; Track E is the first attempt.
* **Why the null result is still useful.** It shows that giving the learner a global map and a richer action did not close the gap, that a strong local heuristic is a necessary baseline (RL's advantage over straight-line shrinks to nothing on the weighted objective against it), and that checkpoint selection on validation maps was not enough to rescue learning.

# Conclusion

I built a reproducible simulator of an underwater glider navigating synthetic currents, with a physics-informed buoyancy-pump energy model, four controllers and a pre-registered paired evaluation with bootstrap confidence intervals. The main findings on the fresh test split are:

1. A trade-off between time and energy exists for planned and heuristic controllers through the glide angle (planner: on the 82 common maps, weight ratio 0 gives 21.0 h and 206.9 kJ, ratio 4 gives 25.3 h and 157.8 kJ; paired ratios 0.84 for time and 1.32 for energy, ratio 0 over ratio 4).
2. PPO beats straight-line steering on success (69.4% vs 63.0%) but not on the energy-weighted objective, and it is worse than the energy-aware planner with the same information (success 20.6 points lower, $J$ ratio 1.15 (CI 1.15 to 1.26)).
3. RL did not learn the glide control: its glide stayed near the action midpoint at every weight.
4. The earlier legacy-model results, with a weaker energy model, give the same ordering (RL above straight-line, below the planner).

**Limitations.** 2-D reduced model; synthetic currents; energy model partly assumed (hotel load, pump share, buoyancy and turning cost are assumed or only range-checked); no real-glider validation; no mission range in km (no battery-capacity source was read); no forecast or look-ahead experiment; several relevant papers were read only through abstracts or not at all (those behind paywalls are listed in `docs/NEEDS_FROM_USER.md`). **Future work** (not done): reward rescaling for the glide, a CNN on the coarse map, residual RL on top of the planner [14], a forecast-error test [15], and calibration against sea-trial data.

# References

[1] John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford, Oleg Klimov (2017). Proximal Policy Optimization Algorithms. arXiv:1707.06347. https://arxiv.org/abs/1707.06347

[2] N.E. Leonard, J.G. Graver (2001). Model-based feedback control of autonomous underwater gliders. IEEE Journal of Oceanic Engineering 26(4), 633-645 (2001). https://doi.org/10.1109/48.972106

[3] Peter Gunnarson, Ioannis Mandralis, Guido Novati, Petros Koumoutsakos, John O. Dabiri (2021). Learning efficient navigation in vortical flow fields. Nature Communications 12(1), 7143 (2021). https://doi.org/10.1038/s41467-021-27015-y

[4] Selim Mecanna, Aurore Loisy, Christophe Eloy (2025). A critical assessment of reinforcement learning methods for microswimmer navigation in complex flows. The European Physical Journal E 48(10-12), 58 (2025). https://doi.org/10.1140/epje/s10189-025-00522-2

[5] Braghin, Botteghi, Tomasetto, Manzoni, Cazzulani (2026). TD3 navigation to targets in a parametric double gyre with different observation sets. arXiv:2607.13553. (Title not recorded in the repository notes; summary in docs/PAPER_NOTES.md as R10.)

[6] Ming Yang, Yan Liang, Yan-hui Wang, Shao-qiong Yang (2022). Optimal Matching Analysis of Net Buoyancy and Pitching Angle for Underwater Gliders. China Ocean Engineering 36(5): 697-706. https://doi.org/10.1007/s13344-022-0062-3

[7] Daniel L. Rudnick, Sylvia T. Cole (2011). On sampling the ocean using underwater gliders. Journal of Geophysical Research 116(C8), C08010 (2011). https://doi.org/10.1029/2010jc006849

[8] Anyan Jing, Jian Gao, Chengguo Liu, Longnan Li, Chenguang Yang (2025). An Energy-Optimized Path Spatiotemporal Planning for Underwater Gliders. IEEE Transactions on Control Systems Technology 33(6): 2121-2135. https://doi.org/10.1109/TCST.2025.3573585

[9] Yuanpeng Zhang, Shizhan Zheng, Chao Xu, Shengze Cai (2025). Efficient navigation in vortical flows based on reinforcement learning and flow field prediction. Ocean Engineering 327: 120937. https://doi.org/10.1016/j.oceaneng.2025.120937

[10] Victor-Alexandru Darvariu, Charlotte Z. Reed, Jan Stratmann, Bruno Lacerda, Benjamin Allsup, Stephen Woodward, Elizabeth Siddle, Trishna Saeharaseelan, Owain Jones, Dan Jones, Tobias Ferreira, Chloe Baker, Kevin Chaplin, James Kirk, Ashley Iceton-Morris, Ryan D. Patmore, Jeff Polton, Charlotte Williams, Christopher D. J. Auckland, Rob A. Hall, Alexandra Kokkinaki, Alvaro Lorenzo Lopez, Justin J. H. Buck, Nick Hawes (2026). Online Navigation Planning for Long-term Autonomous Operation of Underwater Gliders. arXiv preprint (v2, April 2026). https://arxiv.org/abs/2602.19315

[11] Vladimir Parfenyev (2026). Optimal navigation in two-dimensional flows: Control theory and reinforcement learning. Physical Review E 114(1), 015104 (2026). https://doi.org/10.1103/8gbr-vp2r

[12] Antonin Raffin, Ashley Hill, Adam Gleave, Anssi Kanervisto, Maximilian Ernestus, Noah Dormann (2021). Stable-Baselines3: Reliable Reinforcement Learning Implementations. Journal of Machine Learning Research 22(268):1-8. https://jmlr.org/papers/v22/20-1364.html

[13] Rishabh Agarwal, Max Schwarzer, Pablo Samuel Castro, Aaron Courville, Marc G. Bellemare (2021). Deep Reinforcement Learning at the Edge of the Statistical Precipice. NeurIPS 2021 (Advances in Neural Information Processing Systems 34); arXiv:2108.13264. https://proceedings.neurips.cc/paper/2021/hash/f514cec81cb148559cf475e7426eed5e-Abstract.html

[14] Tobias Johannink, Shikhar Bahl, Ashvin Nair, Jianlan Luo, Avinash Kumar, Matthias Loskyll, Juan Aparicio Ojea, Eugen Solowjow, Sergey Levine (2019). Residual Reinforcement Learning for Robot Control. ICRA 2019, pp. 6023-6029 (IEEE); preprint arXiv:1812.03201. https://doi.org/10.1109/ICRA.2019.8794127

[15] Marius Wiggert, Manan Doshi, Pierre F.J. Lermusiaux, Claire J. Tomlin (2022). Navigating Underactuated Agents by Hitchhiking Forecast Flows. IEEE CDC 2022, pp. 2417-2424. https://doi.org/10.1109/CDC51059.2022.9992375
