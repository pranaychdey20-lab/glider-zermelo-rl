# Introduction and Literature Review

## Project objectives

**Problem statement.** An underwater glider moves at about 0.25 to 0.3 m/s. Ocean currents in the same region can be as fast as the glider itself, so where the glider is steered matters as much as how fast it flies, and its battery is limited, so the energy spent on the way matters too. This is a Zermelo-type navigation problem (shortest-time travel of a vehicle through a flow) with energy as a second objective.

**Research question.**

> Can a learned policy that controls both the heading and the glide setting of an underwater glider, under a physics-informed buoyancy-pump energy model, reach a goal faster and with less energy than straight-line steering and than energy-aware classical planners that may choose the same glide setting, in simulated eddying currents?

**Project objectives.**

1. Build a reproducible two-dimensional simulator of an underwater glider crossing divergence-free synthetic currents, with an energy model that I can check against published numbers.
2. Replace my first, simple energy model by a physics-informed buoyancy-pump model in which the glide angle is a second action, so that a real time-energy trade-off exists.
3. Implement four families of controllers in one environment: a straight line, a local current-compensated rule, an energy-aware Dijkstra planner with the same glide options, and learning controllers, plain RL (PPO) and residual RL (hybrid).
4. Compare them on identical, held-out, paired maps with a pre-registered protocol, bootstrap confidence intervals and several training seeds, and report the results honestly, including negative ones.
5. Apply published ideas (Leonard and Graver 2001, Gunnarson et al. 2021, Mecanna et al. 2025, Johannink et al. 2019) and test what each one changes.
6. Diagnose why the learned policy does not use the glide control, and test a follow-up (residual RL, a hybrid of a rule and a learned correction).

**In scope.**

* A 2-D reduced model on a 50 km square, with synthetic currents (eddies, a meandering jet, and a held-out double gyre).
* A cycle-averaged buoyancy-pump energy model with a glide-angle action, with sourced and assumed parameters labelled.
* Comparison of controllers on paired held-out maps; everything reproducible on a CPU.

**Out of scope.**

* Validation against a real glider or sea-trial data.
* Dive-by-dive 3-D simulation, ocean-model or forecast currents, and mission range in kilometres (no battery source was read).
* Methods I looked at but did not apply or implement: Hayes et al. 2022 (my own pre-registered test failed) and Zhang et al. 2025.

**Evaluation questions.**

1. Does the learned policy beat the energy-aware planner when both have the same information?
2. Does it beat the straight line and the local compensated rule on the weighted time-energy objective?
3. Is there a genuine time-energy trade-off for each controller as the energy weight changes?
4. Does observing more flow information help the learned policy (the observation study)?
5. Do the published tuning ideas make the policy use the glide control?
6. Does a hybrid (residual RL: a rule plus a learned correction) help?

**What I compare.** The work compares four families of controllers on identical, held-out, randomly generated current maps: a straight-line heading, a local current-compensated heuristic, a Dijkstra grid planner, and two kinds of reinforcement learning (RL) trained with Proximal Policy Optimization (PPO) [1]: **plain RL (PPO)**, where the network outputs the heading change and the glide angle itself and learns everything from scratch, and **residual RL (hybrid)**, where the compensated rule proposes the action and a small learned correction is added. Everything is reproducible on a CPU laptop from the repository. **This is a simulation study. Nothing in it is validated against a real glider.**

I did the work in stages, and the report follows them in order. (1) I first built the simulator, the baseline controllers and the RL pipeline with a simple energy model (hotel power times time plus a turning cost, which I call the "legacy" model). (2) Because that model gave no real time-energy trade-off, I replaced it by a physics-informed buoyancy-pump model with the glide angle as a second action, and evaluated everything again on a fresh map split. (3) I then ran an observation study and tuned the learning method. (4) Finally I diagnosed why the learned policy does not use the glide control and ran a follow-up experiment, residual RL (a hybrid of a rule plus a learned correction, Sections 5.10 and 5.11). The observation study and tuning is reported in Section 5.7.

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
| Gunnarson et al. 2021 [3] | RL (V-RACER) for a fixed-speed swimmer in a cylinder wake; observation study: flow-blind 39.4%, vorticity 47.2%, velocity 99.9%; compared with an optimal-control planner. | Observation-study design; relative-position idea; x10 reward-shaping scale (tested in my tuning study); RL vs global planner expectation. | Full text |
| Mecanna et al. 2025 [4] | Critical assessment of RL for microswimmers: tuned PPO matches an analytic local "surfing" heuristic; Q-learning and A2C do not. | PPO recipe (obs normalisation, LR decay, target KL 0.02); compare with a local-information baseline; best checkpoint on validation; multiple seeds. | Full text |
| Braghin et al. 2026 [5] | TD3 in a chaotic double gyre with five observation sets; velocity history best (about 71%), naive about 49%. | Same observation-study ordering; do not give global field parameters; double gyre as held-out field. | Full text |
| Jing et al. 2025 [8] | Energy-optimised glider path planning comparing A*, MPC and RL; range-to-energy metric. | Motivation for an explicit glider energy metric and planner baselines. | Abstract only |
| Zhang et al. 2025 [9] | PPO with a look-ahead state for Zermelo navigation when the agent is slower than the flow (code public). | Related work only: I found the paper and its public code; not read in full and not implemented. | Abstract only |
| Darvariu et al. 2026 [10] | Online MCTS navigation planner on real gliders, compared with straight-to-goal. | Real-world straight-line baseline context. | Abstract only |
| Rudnick & Cole 2011 [7] | Glider sampling statistics; reference dive: 1000 m and back in 5.6 h over 5.3 km at 0.26 m/s. | Calibration of the drag scale and the reference glide angle. | Abstract numbers only |
| Parfenyev 2026 [11] | Optimal navigation in 2-D flows: control theory against RL. | Expectation that local-sensing RL approaches but does not beat optimal control. | Abstract only |
| Schulman et al. 2017 [1] | Proximal Policy Optimization algorithm. | The learning algorithm. | Known method |
| Raffin et al. 2021 [12] | Stable-Baselines3 implementations. | PPO implementation. | Known tool |
| Agarwal et al. 2021 [13] | Statistical practice for RL evaluation (bootstrap CIs, many seeds). | Evaluation design (bootstrap over maps and seeds). | Abstract only |

Table: Table 1. What each paper contributed to this project

Four of these papers were not only cited but *implemented*: Leonard and Graver [2] (glide physics, Section 2.4), Gunnarson et al. [3] (observation study, Section 3.6), Mecanna et al. [4] (PPO recipe, Section 3.4) and Johannink et al. [14] (residual RL, Sections 3.5 and 5.10 to 5.11). Table 3 says, in plain words, what each does, what was implemented and what did not work or was not done. Yang et al. [6] and Rudnick and Cole [7] are supporting sources for the energy model, and Hayes et al. [15], Zhang et al. [9] and Braghin et al. [5] were read or considered but not applied; they are listed separately in the table below. Hayes et al. was considered and deliberately **not applied**, for the reason given in Section 5.7.

| Paper | How I used it | Why it is not in the implemented table |
| :--- | :--- | :--- |
| Yang et al. 2022 [6] | Supporting source for the energy model: pitch limits, hotel load range, the calibration curve (parts read) | I used numbers from it, not its method |
| Rudnick and Cole 2011 [7] | Reference dive for the calibration (abstract only) | Only a number from the abstract was used |
| Hayes et al. 2022 [15] | Considered: one policy conditioned on the energy weight | Not applied: my own test showed that the policy ignores the glide control |
| Zhang et al. 2025 [9] | Related work: PPO with a look-ahead state | I found the paper and its public code; I did not read the full text and did not implement it |
| Braghin et al. 2026 [5] | Related work: TD3 navigation in a double gyre | Read, but not applied to my study |

Table: Table 2. Papers used as supporting sources or looked at but not applied

| Paper | What the paper does (plain words) | What I implemented | What did NOT work / was not done |
| :--- | :--- | :--- | :--- |
| **Leonard & Graver 2001** (glide physics) [2] | Derives how fast an underwater glider moves forward for a given glide angle from a lift/drag "polar". Steeper glide = faster but more pump strokes per km. | The steady-glide polar (ROGUE coefficients; their Table II reproduced within 1.6%), combined with a buoyancy-pump cycle-energy model whose structure and parameter ranges come from the supporting sources Yang 2022 and Rudnick & Cole 2011 (calibration). The glide angle becomes a second action, 18.9-27.2 deg. | Coefficients are for an 11 kg lab vehicle; only the shape is used. Turning cost is 0. No battery capacity, so no mission range in km. |
| **Gunnarson et al. 2021** (what the swimmer should sense; RL vs a global planner) [3] | Trains RL swimmers that see (a) only the target's relative position, or that position plus (b) local flow velocity or (c) vorticity. Local velocity lifts success from 39% to 100%. RL with velocity sensing approaches, but does not beat, an optimal-control planner that knows the whole flow. Also: reward shaping scaled x10, relative (not absolute) position. | Their central observation study on my maps: (a) `goal` flow-blind, (b) `goal_current` + local current, (c) `full` (+ 5x5 patch, absolute position, coarse global map). 3 seeds each, 2M steps. Comparison with a global grid planner (Dijkstra) given the same coarse map. The x10 shaping scale was tried as tuning config `shape10`. | Same order as the paper but small steps: success 56.3% (a), 60.8% (b), 64.8% (c). (b) beats (a) on success (+4.5 points, CI 2.0-7.0) but has a worse objective (J ratio 1.020, CI 1.004-1.035). (c) vs (b) and (c) vs (a): no significant J difference. x10 shaping: no effect (validation return 2.93 vs 2.89, within seed spread). Vorticity variant not run. As in the paper, RL does not beat the planner. |
| **Mecanna et al. 2025** (fair local baseline; how to make PPO work in flows) [4] | Benchmarks RL against a strong local heuristic ("surfing"). Shows PPO only matches it after careful tuning: obs normalisation, LR annealing, target KL 0.02, clip 0.1, entropy 0, separate small actor/critic, best agent kept, many seeds. | Buoyancy study: VecNormalize, LR decay, target KL 0.02, validation checkpoint selection, and the `compensated` local heuristic as the fair baseline. Observation and tuning study: six documented tuning configs, chosen on validation only: clip 0.1, entropy 0.005, initial std 0.37, Mecanna nets (2x40 / 2x100) + clip 0.1, shaping x10, glide gain x3. The best (`tune_std`) got 5 seeds. | No config moved the glide off the action midpoint (22.8-23.3 deg vs 23.0). The best gain (+0.18 validation return) is below the reference's seed std (0.25). On the test maps the tuned Plain RL reaches 67.5% vs the planner's 87.5% and does not beat straight-line or compensated on the objective. Separate actor/critic learning rates (paper: 1e-4 / 1e-3) were not tried. |
| **Johannink et al. 2019** (residual RL) [14] | Keep a hand-written controller and let RL learn only a small correction added to its action; the learner starts from the controller's behaviour instead of from scratch. | **Residual RL (hybrid), not RL from scratch.** `env.action_mode: residual`: action = the unchanged `compensated` rule's (heading change, glide) + a learned residual (heading +/-15 deg per step, glide +/-4 deg), policy mean zero-initialised so the untrained agent IS the rule. With gamma 0.999 and gamma-correct potential shaping. Final: 2M steps, weights 0 / 1 / 4 with 3 / 5 / 3 seeds. | Fresh maps 800000-800199, once. **Applied, small effect, glide NOT learned.** Main weight: J ratio vs rule 0.987 (CI 0.972-1.001), success +2.3 points (CI +0.2 to +4.6); fails the pre-registered 0.98 bar. Glide gap weight 0 vs 4 = 3.6 deg, but the rule alone moves 4.1 deg (learned correction -0.5 deg). Far below the planner (J 1.18, success -33 points) and 14 points below Plain RL on success. The preliminary 1-seed 1M result (J 0.970, maps 700000-700199) was at the lucky end. |

Table: Table 3. The four papers I implemented: what they do, what I did, what did not work or was not done

### Gap and what can be claimed

Gliders are the natural vehicle for the problem (slow, long missions, energy-limited), and glider path planning with energy models and with reinforcement learning has been published [8, 9, 10]. The Zermelo problem has been attacked with RL for microswimmers and point agents [3, 4, 5, 11]. The repository's novelty check (`literature/novelty_check.md`) finds several published glider RL and energy-planning papers, so **"first RL glider planner" is not a defensible claim and I do not make it**. What the check allows is a claim about the combination and the evaluation rigour: an open, CPU-reproducible benchmark with glider-scale parameters, an explicit vehicle energy model with a time-energy sweep, energy-aware classical planner baselines on paired maps, and multi-seed confidence intervals. The new knowledge is mostly negative and diagnostic, as Section 5 shows.

### Limitations that apply to everything below

1. The model is a 2-D reduction: no dive-by-dive simulation, depth-averaged currents, constant-in-time glide speed within a step.
2. All currents are synthetic (eddies, jet, double gyre), not ocean-model data.
3. The energy model is partly assumed (Section 2.5 lists which parameters are sourced and which are assumed).
4. There is no validation against a real glider.

## Theoretical background

**Zermelo's problem.** A vehicle moves with speed $V$ relative to the water along a heading $h$ in a current $\mathbf{c}(\mathbf{x},t)$; its ground velocity is $\dot{\mathbf{x}}=V(\cos h,\sin h)+\mathbf{c}$. The classical problem asks for the heading function $h(t)$ that reaches a target in minimum time. If the current is faster than $V$ somewhere, the vehicle cannot hold a course there and the optimal route may go a long way around an eddy. I add a second cost, the energy used, which depends on how the glider is flown (Section 2.4).

**Sequential decision making.** I treat the navigation as a Markov decision process: at each 10-minute step the controller observes $o_n$, chooses an action $a_n$, the simulator returns the next state and a reward $r_n$, and the controller maximises the expected discounted return $\mathbb{E}\big[\sum_n \gamma^n r_n\big]$. With the reward of Section 2.6 the undiscounted return is minus a weighted time-and-energy cost plus constants, so maximising the return is minimising the objective $J$.

**Policy gradients and PPO.** A stochastic policy $\pi_\theta(a\mid o)$ (here a Gaussian whose mean is a neural network) is improved by following the gradient of the expected return, $\nabla_\theta \mathbb{E}[R]=\mathbb{E}\big[\nabla_\theta\log\pi_\theta(a\mid o)\,\hat A\big]$, where the advantage $\hat A$ says how much better an action was than average. PPO [1] keeps each update small by clipping the probability ratio (Section 3.4). Its practical success depends on details (normalisation, learning-rate schedule, KL limit), which is the lesson of Mecanna et al. [4].

**Classical planning.** On a grid whose edge costs are known, Dijkstra's algorithm finds the cheapest path. For a glider the cost of an edge is the time (or weighted time and energy) to cross it with the best heading and glide, which depends on the current on that edge (Section 3.3). The planner needs the current field; the learner has to infer a good route from what it observes.

**Statistics.** Because maps differ a lot in difficulty, I compare methods on the same maps (paired comparison) and obtain confidence intervals by bootstrapping over maps (Section 4.3).

# Mathematical Modelling

![Figure 1. Block diagram of the whole system: from the map seed to the results.](assets/diag_system.png){width=95%}

Figure 1 shows how the parts of this report fit together: Section 2 describes the map generator, the simulator and the environment; Section 3 the controllers and their training; Section 4 the evaluation; Section 5 the results.

## Domain and task

The domain is a square of side $L = 50$ km. A task ("map") is fixed by an integer seed: a current field, a start point and a goal at 20 to 35 km distance, both at least 3 km from the walls. The goal is reached when the glider ends a control step within $r_g = 1$ km of it. Leaving the domain or exceeding 400 steps of $\Delta t = 600$ s is a failure.

## Stream-function currents and the divergence-free check

Currents are generated from a scalar stream function $\psi(x,y,t)$ so that they are incompressible by construction:
$$
u = \frac{\partial \psi}{\partial y}, \qquad v = -\frac{\partial \psi}{\partial x}, \qquad
\nabla\!\cdot\!\mathbf{u} = \frac{\partial^2 \psi}{\partial x\,\partial y}-\frac{\partial^2 \psi}{\partial y\,\partial x} = 0 .
$$
Three field families are used (Figure 2):

* **Gaussian eddies** with a weak uniform drift: $\psi=\sum_i s_i A_i \exp\!\big(-r_i^2/2R_i^2\big)$, $A_i = p_i R_i\sqrt{e}$, so each eddy has a peak swirl speed $p_i$ at $r_i=R_i$; $R_i\in[5,12]$ km, $p_i\in[0.1,0.5]$ m/s, $s_i=\pm1$ sets the spin, 3 to 6 eddies per map.
* **Meandering jet**: $\psi = U W \tanh\!\big((\eta-\eta_c(\xi))/W\big)$ with $\eta_c=\eta_0+a\sin(k\xi+\phi)$, core speed $U\in[0.2,0.5]$ m/s, width $W\in[3,6]$ km.
* **Double gyre** (Shadden-type, 2-day period), used only as a held-out test field: $\psi = \pm A\sin(\pi f(X,t))\sin(\pi Y)$ with $f=\epsilon\sin(\omega t)X^2+(1-2\epsilon\sin\omega t)X$.

**Step-by-step velocities.** For one eddy, with $r^2=(x-x_c)^2+(y-y_c)^2$ and $g=sA\exp(-r^2/2R^2)$,
$$
u=\frac{\partial\psi}{\partial y}=-\frac{g\,(y-y_c)}{R^2},\qquad v=-\frac{\partial\psi}{\partial x}=\frac{g\,(x-x_c)}{R^2},\qquad |\mathbf{u}|=\frac{|sA|\,r}{R^2}e^{-r^2/2R^2}.
$$
The swirl speed grows linearly near the centre, peaks where $\mathrm{d}|\mathbf{u}|/\mathrm{d}r=0$, i.e. at $r=R$, with value $|sA|e^{-1/2}/R$. Setting this equal to the chosen peak speed $p$ gives $A=pR\sqrt{e}$, which is the amplitude used in the code. For the jet, with $z=(\eta-\eta_c(\xi))/W$,
$$
u_\xi=\frac{\partial\psi}{\partial\eta}=U\,\mathrm{sech}^2 z,\qquad u_\eta=-\frac{\partial\psi}{\partial\xi}=U\,\mathrm{sech}^2 z\;\eta_c'(\xi),\qquad \eta_c'(\xi)=a k\cos(k\xi+\phi),
$$
so the core speed is $U$ and the stream follows the meander. The uniform drift is the stream function $\psi=u_0y-v_0x$ (constant velocity $(u_0,v_0)$, magnitude uniform in $[0,0.05]$ m/s). Because the stream functions are analytic, they are evaluated exactly everywhere, including outside the domain, which the observation patch needs near the walls. A sum of stream functions is again a stream function, so the total field is divergence-free; the double gyre is time-dependent through $f(X,t)$ but still derived from a single $\psi$ at each instant.

Train, validation and test maps mix eddies (70%) and jets (30%); the double gyre is never seen in training.

![Figure 2. Example currents: eddies, jet, double gyre. Figure source: `deliverables/diagrams/make_diagrams.py`.](assets/fig_fields.png){width=100%}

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

**Why the midpoint rule.** Writing $\dot{\mathbf p}=\mathbf g(\mathbf p,t)$, the Taylor expansion of the exact solution over a step $\tau$ is $\mathbf p(t+\tau)=\mathbf p+\tau\mathbf g+\tfrac{\tau^2}{2}\dot{\mathbf g}+O(\tau^3)$. Explicit Euler keeps only the first term (local error $O(\tau^2)$); the midpoint rule evaluates $\mathbf g$ at the half-step point, which reproduces the $\tau^2$ term, so its local error is $O(\tau^3)$ and its global error $O(\tau^2)$. A 300-second sub-step is short compared with the time a glider needs to cross an eddy (hours), so this is accurate enough, as the unit test shows.

**Zermelo "crab" heading.** To move over the ground in a chosen unit direction $\mathbf d$ with speed $s$, the glider needs $V\mathbf h=s\mathbf d-\mathbf c$ with $|\mathbf h|=1$. Taking the squared norm, $s^2-2s(\mathbf c\!\cdot\!\mathbf d)+|\mathbf c|^2-V^2=0$. Using $|\mathbf c|^2-(\mathbf c\!\cdot\!\mathbf d)^2=(\mathbf c\times\mathbf d)^2$, the positive root is
$$
s=\mathbf c\!\cdot\!\mathbf d+\sqrt{V^2-(\mathbf c\times\mathbf d)^2},\qquad \mathbf h=\frac{s\mathbf d-\mathbf c}{V}.
$$
It exists only if the cross-current satisfies $|\mathbf c\times\mathbf d|\le V$ and $s>0$; otherwise the direction is blocked. Both the compensated rule and the planner use this formula (Section 3).

## Steady-glide and buoyancy-pump energy model

A real glider does not "fly" at a chosen speed; it changes its buoyancy and glides along a saw-tooth path. My buoyancy model follows Leonard and Graver [2] for the glide physics and Yang et al. [6] for the structure of the cycle energy.

**Steady glide [2].** With drag $D=(K_{D0}+K_D\alpha^2)V^2$ and lift $L=K_L\alpha V^2$ at angle of attack $\alpha$, a steady glide at glide angle $\gamma$ satisfies $D=L\tan\gamma$, i.e.
$$
K_D\alpha^2-K_L\tan\gamma\;\alpha+K_{D0}=0,
$$
with the smaller root taken as $\alpha$, and net buoyancy $B=\sqrt{D^2+L^2}=C_R(\gamma)V^2$. Horizontal and vertical speeds are $v_h=V\cos\gamma$ and $w=V\sin\gamma$. A steady glide exists only if $\tan\gamma\ge 2\sqrt{K_DK_{D0}}/K_L$. The ROGUE coefficients of [2] ($K_{D0}=18$, $K_D=109$, $K_L=306$ N s²/m²) fix the *shape* of the speed-versus-angle curve; one drag scale $k=0.83$ is calibrated so that $v_h=0.26$ m/s at the reference glide $\gamma_c=\arctan(2\,\text{km}/5.3\,\text{km})=20.7^\circ$ (1000 m dive and back over 5.3 km, from the abstract of [7]). Then $V(\gamma)=V_c\sqrt{C_R(\gamma_c)/C_R(\gamma)}$, and $B$ drops out of the speed.

**Derivation of the glide polar.** In a steady glide the net buoyancy $B$ is balanced by the resultant of lift and drag, and the glide path is inclined at $\gamma$ to the horizontal, so $\tan\gamma=D/L$. Substituting the drag and lift laws gives $K_{D0}+K_D\alpha^2=K_L\alpha\tan\gamma$, the quadratic above, with roots
$$
\alpha=\frac{K_L\tan\gamma\pm\sqrt{K_L^2\tan^2\gamma-4K_DK_{D0}}}{2K_D}.
$$
The smaller root (small angle of attack, high lift-to-drag) is the physical one. The discriminant is non-negative only for $\tan\gamma\ge2\sqrt{K_DK_{D0}}/K_L$; with the ROGUE coefficients this is $\tan\gamma\ge0.290$, i.e. $\gamma\ge16.1^\circ$, so the allowed range starts above this minimum glide angle. Then $B=C_R(\gamma)V^2$ with $C_R=\sqrt{(K_{D0}+K_D\alpha^2)^2+(K_L\alpha)^2}$, so for fixed $B$ the speed along the path is $V(\gamma)=\sqrt{B/C_R(\gamma)}$. Scaling all drag coefficients by one factor $k$ scales $C_R$ by $k$ and $V$ by $k^{-1/2}$; I choose $k=0.83$ so that $v_h=V\cos\gamma=0.26$ m/s at the reference glide $\gamma_c=20.7^\circ$, which gives $V(\gamma)=V_c\sqrt{C_R(\gamma_c)/C_R(\gamma)}$ and removes $B$ from the speed.

**Dive cycle.** For dive depth $d=1000$ m: $t_{cyc}=2d/w$, range per cycle $R_{cyc}=2d/\tan\gamma$.

**Energy per cycle (structure of [6]).**
$$
E_{cyc}=P_{h}\,t_{cyc}+E_{fix}+E_{pump},\qquad E_{pump}=\frac{2Bd}{\eta},
$$
with hotel power $P_h=0.5$ W, pump work against the hydrostatic pressure at depth, and a fixed cost per cycle for communications and attitude control. The non-hotel energy $E_0=E_{fix}+E_{pump}=29.4$ kJ per 1000 m cycle is derived from the range-per-energy curve read off Fig. 10a of [6]. The cycle-averaged power is $P(\gamma)=P_h+(E_{fix}+E_{pump})/t_{cyc}$ and one control step of $\Delta t$ at glide angle $\gamma$ moves the glider through the water at $v_h(\gamma)$ and spends $P(\gamma)\,\Delta t$.

**Energy per metre and why a trade-off appears.** Dividing the cycle energy by the horizontal range $R_{cyc}=2d/\tan\gamma$ and using $t_{cyc}=2d/(V\sin\gamma)$ gives
$$
\frac{E_{cyc}}{R_{cyc}}=\frac{P_h}{V\cos\gamma}+\frac{E_0\tan\gamma}{2d}=\frac{P_h}{v_h(\gamma)}+\frac{E_0}{2d}\tan\gamma .
$$
The first term (hotel energy per metre) falls when the horizontal speed rises; the second (pump and fixed energy per metre) grows with $\tan\gamma$ because a steeper glide needs more dive cycles per kilometre. A steeper glide is faster over the ground, but beyond some angle its energy per kilometre rises, so time and energy pull in opposite directions. With $P_h=0.5$ W and $E_0=29.4$ kJ the second term dominates at the steep end, which is why the model shows the trade-off that my first model lacked. The pump work is $E_{pump}=p\,\Delta\mathcal V/\eta$ with pressure $p=\rho g d$ at depth and volume swing $\Delta\mathcal V=2B/(\rho g)$ (from $-B$ to $+B$), so $E_{pump}=2Bd/\eta$ and the density cancels.

**Consequence.** Over the allowed range $\gamma\in[18.9^\circ,27.2^\circ]$ (from the pitch limits $6^\circ<|\text{pitch}|<20^\circ$ of [6]) the horizontal speed is 0.243 to 0.297 m/s and the energy is 7.1 to 9.2 kJ/km (Figure 3). A steeper glide is faster over the ground but needs more pump strokes per kilometre. This is the time-energy trade-off the legacy model lacked.

![Figure 3. Cycle-averaged horizontal speed and energy per kilometre versus glide angle.](assets/fig_glide_polar.png){width=85%}

![Figure 4. Block diagram of the energy model and how it enters each control step.](assets/diag_energy_model.png){width=100%}

**Legacy energy model and why it was replaced.** My first model used $e_{step}=(P_h+P_{turn}|\Delta h|/\pi)\,\Delta t$ with $P_h=0.5$ W, $P_{turn}=5$ W and constant speed 0.3 m/s. It is an assumption with no source. Energy then equals hotel power times time plus a turning term, so energy is almost perfectly correlated with time: any positive energy weight just discourages turning, and the Pareto sweep I ran with it showed no real time-energy trade-off (planner 44.4 to 44.5 kJ at every weight). It was replaced because a trade-off study needs an energy model in which flying differently costs energy differently. The legacy model remains in the code as `energy_model: legacy` (the default), pinned by a parity test, so all results from my first model are reproducible.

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

Table: Table 4. Parameters of the buoyancy-pump energy model: sourced versus assumed

## Reward function

Every term of the per-step reward is logged. With $d_n$ the distance to the goal after step $n$ and $d_0$ the initial distance,
$$
r_n=-w_t\frac{\Delta t}{T_s}-w_e\frac{e_n}{E_s}+k_p\frac{d_{n-1}-d_n}{d_0}
+b_{goal}\,\mathbb{1}_{goal}-b_{fail}\,\mathbb{1}_{out}-b_{to}\,\mathbb{1}_{timeout}.
$$
Here $T_s=d_0/V$ is the still-water straight-line time and $E_s=P_{nom}T_s$ the energy of flying it at the nominal glide, so both cost terms are $O(1)$. The progress term is a potential difference and telescopes in the undiscounted return, so it speeds learning without changing which policy is optimal. Constants: $k_p=5$, $b_{goal}=b_{fail}=b_{to}=5$, $w_t=w_e=1$ in the main configuration. The Pareto study sweeps $w_e/w_t\in\{0,0.25,1,4,16\}$ with $w_t+w_e=2$. The same weighted objective $J=w_t\,T/T_s+w_e\,E/E_s$ is computed for all methods, so they can be ranked on one number.

**Step-by-step.** The five terms are: (i) $-w_t\Delta t/T_s$, one unit of time cost per still-water straight-line trip; (ii) $-w_e e_n/E_s$, the energy of the step in units of the energy of that trip at the nominal glide; (iii) the progress term; (iv) the goal bonus $b_{goal}=5$ when the glider ends a step within 1 km of the goal; (v) penalties $b_{fail}=b_{to}=5$ for leaving the domain or reaching the 400-step limit. Summing over an episode of $N$ steps without discounting,
$$
\sum_{n=1}^{N}k_p\frac{d_{n-1}-d_n}{d_0}=k_p\frac{d_0-d_N}{d_0},
$$
which depends only on where the episode ends, so the progress term gives the learner an immediate hint without changing which behaviour is best. The weighted objective that I report for every method is $J=w_t\,T/T_s+w_e\,E/E_s$ (the first two reward terms with the sign changed), so all controllers can be ranked on one number. The follow-up study uses a discount-consistent variant, $k_p(d_{n-1}-\gamma d_n)/d_0=k_p\big(\gamma\Phi(s_n)-\Phi(s_{n-1})\big)$ with $\Phi=-d/d_0$, which is the correct potential form when the return is discounted by $\gamma$.

## Observation vector

The legacy observation has 62 entries, expressed in a goal-aligned frame (x axis toward the goal): distance to goal (two normalisations), heading relative to the goal direction ($\sin,\cos$), local current (along, across) divided by $V$, a $5\times5$ patch of currents at 2 km spacing (an $8\times8$ km window aligned with the goal direction), elapsed time, energy used, normalised world position (so the walls are visible) and the goal bearing. The buoyancy model adds the last glide setting and an $11\times11$ coarse world-frame current map of the whole domain at 5 km spacing (242 entries), giving 305 entries. A world-frame version of the legacy observation learned only about 5% success in a 300k-step check; the goal-frame version reached about 75%, so the goal frame was adopted (`docs/ASSUMPTIONS.md`).

| Entries | Content | Size |
| :--- | :--- | ---: |
| 0-1 | distance to goal divided by the domain size and by the initial distance $d_0$ | 2 |
| 2-3 | $\sin$ and $\cos$ of the heading relative to the goal direction | 2 |
| 4-5 | local current (along, across the goal direction) divided by $V$ | 2 |
| 6-55 | $5\times5$ patch of currents at 2 km spacing, goal-aligned axes | 50 |
| 56 | elapsed time divided by the episode limit | 1 |
| 57 | energy used divided by its maximum possible value | 1 |
| 58-59 | position divided by the domain size (shows the walls) | 2 |
| 60-61 | $\sin$ and $\cos$ of the goal bearing | 2 |
| 62 | last glide setting (buoyancy model) | 1 |
| 63-304 | $11\times11$ coarse current map (u, v) at 5 km spacing | 242 |

Table: Table 5. Observation vector: 62 entries for my first model, 305 for the buoyancy model

## Action space

Legacy: one action in $[-1,1]$, the heading change $\Delta h=30^\circ a_1$. Buoyancy: a second action $a_2\in[-1,1]$ mapped linearly onto the glide angle range $[18.9^\circ,27.2^\circ]$. The midpoint of that range is $23.0^\circ$, which is where an untrained Gaussian policy starts; this matters for the diagnosis in Section 5.4.


## The environment step (algorithm)

```text
reset(map_seed):
    build field, start, goal from the seed
    heading = bearing to the goal; t = 0; E = 0
step(a):                          # a = (a1, a2) in [-1, 1]^2
    r = compensated(state)        # rule action, residual mode only
    dh = 30 deg * a1              # plain mode
         # residual: r.heading + 15 deg * a1, clipped to +-30 deg
    gamma = map(a2) in [18.9, 27.2] deg           # plain mode
         # residual: r.glide + 4 deg * a2, clipped to the range
    h = wrap(h + dh)
    (v_h, P) = glide_model(gamma)  # speed and cycle-averaged power
    p = RK2(p, h, v_h, field)      # 2 sub-steps of 300 s
    t += 600 s;  E += P * 600 s
    reward = -w_t*600/T_s - w_e*P*600/E_s + k_p*(d_prev - d_now)/d0
    if distance(p, goal) <= 1 km:  reward += 5; done
    elif p outside the domain:     reward -= 5; done
    elif steps == 400:             reward -= 5; done
    return observation(state), reward, done
```

# Control Strategy

![Figure 5. Control loop block diagram: the same environment is driven by four controllers.](assets/diag_control_loop.png){width=100%}

Four controllers act in the same environment with the same dynamics, turn limit, energy model and start heading (pointing at the goal). They differ in what they know and how they decide (Figure 5).

**Control approach in one paragraph.** Every controller is a feedback law: at each 10-minute step it maps what it knows to an action $(\Delta h,\gamma)$. The straight line uses only the goal direction; the compensated rule adds the local current and solves the Zermelo crab-heading equation of Section 2.3 in closed form; the planner solves a shortest-path problem on a map of the whole area and then follows the path with the same local-current correction; plain RL (PPO) learns a mapping from the observation of Section 2.7 to the action; residual RL (hybrid) adds a learned correction to the compensated rule. Only the learners improve from experience; the other three are fixed algorithms. This is why the comparison is informative: the learners start from no knowledge of the physics, the rule and the planner contain it.

## Straight-line

Point the nose at the goal at every step and fly the nominal glide ($20.7^\circ$). It uses no information about currents and is the naive reference, and the paired reference for energy ratios.

## Current-compensated heuristic

A local-information baseline in the spirit of the "surfing" policy of [4], which uses only local flow information. Each step it computes the Zermelo crab heading that cancels the cross-track current at the glider and heads toward the goal, and picks the glide angle (from five levels) that minimises $(w_t+w_eP/P_{nom})/\text{ground speed toward the goal}$. A variant `compensated_nom` keeps the nominal glide. It sees the same local current the plain RL (PPO) agent sees but not the map.

In formulas: with $\mathbf d$ the unit vector from the glider to the goal and $\mathbf c$ the local current, for every candidate glide angle $\gamma_j$ (five evenly spaced levels in $[18.9^\circ,27.2^\circ]$) the rule computes the horizontal speed $v_j=v_h(\gamma_j)$ and power $P_j=P(\gamma_j)$, the crab ground speed $s_j=\mathbf c\!\cdot\!\mathbf d+\sqrt{v_j^2-(\mathbf c\times\mathbf d)^2}$ and the cost per metre of progress toward the goal
$$
\kappa_j=\frac{w_t+w_e\,P_j/P_{nom}}{s_j}\quad(s_j>0),
$$
and it flies the glide $\gamma_j$ with the smallest $\kappa_j$ and the corresponding crab heading, subject to the 30-degree turn limit. If the cross-current is too strong at every glide, it fights it at the steepest glide. Its cost $\kappa_j$ is the local version of the planner's edge cost below.

## Dijkstra / A* planner with the same glide options

A grid planner (1 km nodes, 16-connected, state = cell plus arrival direction so turns can be charged). For each edge the ground speed uses the current at the edge midpoint and the crab heading that cancels the cross-current; edges with cross-current above the glider speed are removed. In the buoyancy model the planner chooses the glide level per edge from five evenly spaced angles in the same range with the same energy model, minimising $w_t\,T+w_e\,E$ (time-optimal version: $w_e=0$). A look-ahead (2 km) path follower tracks the path using the local current. **Fairness:** in the main comparison the planner plans on exactly the $11\times11$ coarse map that plain RL (PPO) observes (bilinear interpolation). A separately labelled *privileged* experiment lets the planner use the true 1 km field.

**Edge cost and path.** The planner discretises the area into 1 km cells and allows 16 moves $(\pm1,0),(\pm2,\pm1),\dots$ per node. For an edge of length $\ell$ with direction $\mathbf d$ and midpoint current $\mathbf c$, and for each of five glide levels $g$, the ground speed is $s_g=\mathbf c\!\cdot\!\mathbf d+\sqrt{v_g^2-(\mathbf c\times\mathbf d)^2}$ (the crab formula), the traversal time $T_g=\ell/s_g$, and the cost
$$
C_g=\Big(w_t+w_e\,\frac{P(g)}{P_{nom}}\Big)T_g\;\;\big[+\,\text{turn term if }P_{turn}>0\big],\qquad C=\min_g C_g .
$$
Because edges are independent, taking the cheapest glide per edge is exact on the graph. The node state is (cell, arrival direction) so that a turning cost could be charged; in the buoyancy model the turning cost is 0. Dijkstra's algorithm from the start node gives the cheapest path to the cell nearest the goal, and a path follower flies each segment at the glide chosen for it, with a 2 km look-ahead and the local crab heading. In the legacy model the cost is $w_tT+w_e\big(T+(P_{turn}/P_h)\,\Delta t\,|\Delta h|/\pi\big)$, the time-and-energy part of the RL reward. Setting $w_e=0$ gives the time-optimal planner. For the time-varying double gyre the plan is made on a frozen snapshot and recomputed periodically. In the main comparison the planner builds its edge currents from the 11 x 11 coarse map (bilinear interpolation), the same information that plain RL (PPO) observes; the privileged variant uses the true field.

```text
plan(field_info, start, goal, w_t, w_e):
    for every cell and each of the 16 moves:
        c = current at the edge midpoint (coarse map or true field)
        for each glide level g:
            s = crab speed(c, d, v_g); skip if infeasible
            C_g = (w_t + w_e*P(g)/P_nom) * length / s
        cost(edge) = min_g C_g; remember the argmin glide
    path = Dijkstra over (cell, arrival direction), start to goal
follow(path):  each step
    aim at the point 2 km ahead on the path
    steer with the local crab heading
    fly the glide chosen for that segment
```

## PPO policy and the recipe actually used

The policy is a PPO actor-critic (two hidden layers of 128 units, Gaussian actions, Stable-Baselines3 [12]) trained for 2 million steps with 8 vectorised environments on a CPU. The settings come from the lessons of Mecanna et al. [4] and Gunnarson et al. [3]. Table 6 states which of them were actually used.

| Lesson (source) | Used here? | Detail |
| :--- | :--- | :--- |
| Vectorised environments [4] | Yes | 8 environments, 256 steps each per rollout, batch 256, 10 epochs |
| GAE, fixed-length rollouts [4] | Yes | $\gamma=0.99$, $\lambda=0.95$ (SB3 defaults) |
| Observation normalisation [4] | Buoyancy study onward: yes; first model: no | VecNormalize on observations only |
| Learning-rate decay [4] | Yes (stable variant, buoyancy study onward) | Linear decay to 0 from $3\times10^{-4}$ |
| Target KL 0.02 [4] | Yes (stable variant, buoyancy study onward) | Added after a 6M-step run with the first model became unstable |
| Clip 0.1 [4] | No (clip 0.2 kept); tested in my tuning study (`clip01`) | Selected on validation maps only |
| Entropy coefficient 0 [4] | Yes | Tested 0.005 in my tuning study (`ent`) |
| Separate small actor 2x40, critic 2x100 [4] | No (128x128); tested in my tuning study (`mecanna`) |  |
| Deterministic evaluation, best checkpoint [4] | Yes (buoyancy study onward, validation return every 200k steps) |  |
| Many seeds [4] | 5 seeds at the main weight, 3 elsewhere | Mecanna used 10 |
| Careful hyper-parameter tuning [4] | Limited | Two sanity checks (first model) and six pre-registered configurations (tuning study) |
| Reward shaping x10 [3] | Tested in my tuning study (`shape10`) | Dense terms multiplied by 10, terminal terms unchanged |
| Relative (not absolute) position [3] | Dropped in study variants (a), (b); kept in main | Absolute position lets the agent see the walls |

Table: Table 6. Training recipe: lessons from Mecanna et al. and Gunnarson et al. and what was used

**PPO objective, step by step.** Let $r_t(\theta)=\pi_\theta(a_t\mid o_t)/\pi_{\theta_{old}}(a_t\mid o_t)$ be the probability ratio of the new and the old policy. PPO maximises the clipped surrogate
$$
L^{CLIP}(\theta)=\mathbb{E}_t\Big[\min\big(r_t\hat A_t,\;\mathrm{clip}(r_t,1-\epsilon,1+\epsilon)\,\hat A_t\big)\Big],
$$
with clip range $\epsilon=0.2$ in my main runs (0.1 in one tuning variant). The advantage uses generalised advantage estimation, $\hat A_t=\sum_{l\ge0}(\gamma\lambda)^l\delta_{t+l}$ with $\delta_t=r_t+\gamma V(o_{t+1})-V(o_t)$, discount $\gamma=0.99$ and $\lambda=0.95$; the value function $V$ is a second network of the same size, trained by squared error, and the entropy bonus is 0. The learning rate starts at $3\times10^{-4}$ and decays linearly to zero; each update uses 8 environments x 256 steps = 2048 samples in minibatches of 256 for up to 10 epochs. A target KL of 0.02 stops an update early when the approximate KL divergence between the old and new policy becomes too large (the stable-baselines3 implementation [12] stops when it exceeds 1.5 times the target); this is the limit that Mecanna et al. [4] recommend and that I added after a 6M-step run with my first model became unstable. Observations are normalised by a running mean and variance (VecNormalize), and every 200k steps the policy is evaluated on the 100 validation maps; the checkpoint with the best validation return is the one I report.

```text
train(config, seed):
    policy, value = MLP(128, 128), MLP(128, 128)
    envs = 8 copies of GliderEnv on the training maps
    repeat until 2M steps:
        collect 256 steps from each env          # 2048 samples
        GAE advantages (gamma 0.99, lambda 0.95), normalised
        for epoch in 1..10:
            for each minibatch of 256:
                gradient step on L_CLIP + value loss
            if approximate KL > 1.5 * 0.02: stop the epochs
        decay the learning rate linearly toward 0
        every 200k steps: evaluate on validation maps
                          10000-10099, keep the best checkpoint
```

![Figure 6. Training pipeline.](assets/diag_rl_training.png){width=100%}

## Two kinds of RL used in this work

I use two kinds of RL and I name them everywhere. **Plain RL (PPO)**: the network outputs the heading change and the glide angle itself and learns everything from scratch. **Residual RL (hybrid)** [14]: the current-compensated rule proposes the action and a small learned correction is added to it. Plain RL (PPO) has a glide action and is trained on it, but ignores it (its mean glide stays near 23 degrees, the middle of the allowed range). Table 7 compares them.

**Residual composition.** In residual mode the environment first computes the action of the unchanged compensated rule, $(\Delta h_{rule},\gamma_{rule})$, and then adds the scaled network output $\mathbf a=(a_1,a_2)\in[-1,1]^2$:
$$
\Delta h=\mathrm{clip}\big(\Delta h_{rule}+15^\circ a_1,\;\pm30^\circ\big),\qquad \gamma=\mathrm{clip}\big(\gamma_{rule}+4^\circ a_2,\;[18.9^\circ,27.2^\circ]\big).
$$
The mean of the policy output is initialised to zero, so the untrained agent *is* the rule ($\mathbf a=0$), and learning can only add a bounded correction. The reward, the observation and the energy model are unchanged, and I combine this with the discount-consistent reward of Section 2.6 ($\gamma=0.999$).

|  | Plain RL (PPO) | Residual RL (hybrid) |
| :--- | :--- | :--- |
| What the network outputs | The heading change and the glide angle themselves | A small correction (heading up to 15 degrees, glide up to 4 degrees) added to the action of the compensated rule |
| Starting point | A random initial policy; its glide starts at the middle of the range (23 degrees) | The untrained agent *is* the rule (the correction starts at zero) |
| Seeds and steps | 5 seeds, 2M steps at the main weight (Section 5.7) | Preliminary: 1 seed, 1M steps (Section 5.10). Rerun: 11 runs, 2M steps (5 seeds at weight 1) (Section 5.11; files present) |
| Glide | Has a glide action and is trained on it, but ignores it (mean glide about 23 degrees, the action midpoint) | The glide is the rule's glide plus a bounded correction; the weight dependence comes from the rule |
| Strengths | Learns everything from scratch; reaches the goal more often (67.5% ± 2.9) than the straight line (57.5%) and the compensated rule (54.5%) | Starts from a sensible behaviour; slightly better weighted cost than the rule (J ratio 0.987 at the main weight, five seeds) |
| Weaknesses | Ignores the glide; level with the straight line and the rule on the weighted objective; clearly worse than the planner | Limited by the rule; success only 2.3 points above the rule's and 14 points below plain RL; still far below the planner; the glide is the rule's |

Table: Table 7. The two kinds of RL used in this work

## The observation study (Gunnarson et al.)

Gunnarson et al. [3] found that a swimmer that senses only its position relative to the target reaches the target far less often than one that also senses the local velocity (flow-blind 39.4%, vorticity 47.2%, velocity 99.9% in their wake problem). Braghin et al. [5] report the same ordering in a double gyre (naive about 49% to velocity-history about 71%). I repeated the *design* of that study in my setting with three observation levels: (a) flow-blind (goal-relative entries plus time, energy and last glide), (b) (a) plus the local current, (c) the full observation of the buoyancy study (local current, patch, position, coarse global map). Note that (c) adds three things to (b), so the study measures "blind vs local current vs everything", as in the source papers, not a one-factor ablation. Results are in Section 5.7.

# Methodology

## Implementation

The code is a Python package (`src/glider_rl`): `fields.py` (stream-function maps), `dynamics.py` (RK2 kinematics), `energy.py` (buoyancy model), `env.py` (Gymnasium environment), `baselines.py` and `planner.py`, `train.py` and `experiments.py` (PPO), `evaluate.py` (paired summaries, bootstrap CIs), `plots.py` and `animate.py`. The repository has 72 unit tests (`pytest -q`) and a configuration file `configs/default.yaml` holding every number; `configs/buoyancy.yaml` switches the energy model. A single command, `python run_all.py`, regenerates every table, figure and animation from the saved raw results, without a model.

## Evaluation protocol

![Figure 7. Map splits and the evaluation protocol.](assets/diag_eval_protocol.png){width=100%}

The protocol was written before any test result existed (`docs/EVAL_PROTOCOL.md`) and each new study was pre-registered with a fresh map split before its evaluation:

* **Splits.** Train seeds 0 to 9999 (sampled at every reset). Validation seeds 10000 to 10099 for all design decisions and checkpoint selection. Test splits that were used once each: 100000 to 100199 and 200000 to 200199 (first model), 400000 to 400199 (buoyancy model, fresh) and 500000 to 500199 (observation study and tuning, fresh). A held-out double gyre test uses the same seeds with the field forced to a double gyre.
* **Paired maps.** All methods run the same maps. Time and energy are compared only on maps that all compared methods (and all plain RL (PPO) seeds) solve, so averages are not biased by which maps each method fails.
* **Seeds and statistics.** Plain RL (PPO): 5 training seeds at the main weight, 3 at each other weight. Success: mean $\pm$ std over training seeds; 95% percentile bootstrap CI over maps (2000 resamples) of the seed-averaged per-map success [13]. Paired per-map ratios (time, energy, $J$) give CIs for method comparisons.
* **Decision rule (pre-registered for the buoyancy study).** "plain RL (PPO) beats X" only if the success-difference CI does not lie below 0 *and* the paired $J$-ratio CI lies entirely below 1; "X beats plain RL (PPO)" if the success CI lies entirely below 0 or the $J$-ratio CI lies entirely above 1; otherwise "no significant difference". A genuine time-energy trade-off needs two weights A, B with the paired time ratio CI below 1 and the energy ratio CI above 1.
* **Checkpoints.** The plain RL (PPO) model evaluated is the checkpoint with the best validation return (checked every 200k steps and at the end); each final model is evaluated once on the fresh split.

## Statistical methods

**Success.** For one method the success rate is the fraction of the 200 maps on which the glider reaches the goal. For plain RL (PPO) and residual RL (hybrid) it is first computed per training seed; I report the mean and the standard deviation over seeds, and a confidence interval from the seed-averaged per-map success.

**Percentile bootstrap over maps.** Let $x_m$ be the (seed-averaged) outcome on map $m$, $m=1,\dots,M$. I draw $B=2000$ resamples of the map indices with replacement, compute the statistic (mean success, mean time, mean ratio, ...) on each, and take the 2.5th and 97.5th percentiles as the 95% interval. Resampling maps, not episodes, respects that the same maps are shared by all methods.

**Paired comparison and strict pairing.** Because every method runs the same maps, the difference or ratio of two methods can be formed map by map. For success I use the per-map difference $\Delta_m=\mathbb 1_A(m)-\mathbb 1_B(m)$ and its bootstrap interval. For time, energy and the objective I use the per-map ratio $\rho_m=X_A(m)/X_B(m)$ on the maps that both methods solve (a failed episode has no meaningful time), and report its mean with a bootstrap interval. Absolute times and energies in the tables use only the maps that *every* compared method solves, so that no method looks better only because it fails on the hard maps.

**Decision rule (pre-registered).** With $J=w_tT/T_s+w_eE/E_s$, "A beats B" requires that the success-difference interval is not entirely below 0 and that the paired $J$ ratio $J_A/J_B$ has an interval entirely below 1; "B beats A" if the success interval is entirely below 0 or the $J$ ratio interval is entirely above 1; otherwise "no significant difference". A genuine time-energy trade-off between weights $A$ and $B$ needs a paired time ratio interval below 1 and an energy ratio interval above 1. For the observation study I used a variant (success interval entirely above 0, or $J$ interval below 1 with success not entirely below 0). With seeds treated this way, the intervals describe variation between maps, not between training runs; where I have only one training seed (the residual studies) this is a limitation that I state each time.

## Experiments and configurations

| Study | Variants | Seeds, steps, weights | Maps and selection rule | Criteria |
| :--- | :--- | :--- | :--- | :--- |
| 1. First model: baselines | straight, planner (time, energy-aware), plain RL (PPO), random | plain RL: 5 seeds, 2M steps, weight 1 (legacy energy model) | test 100000-100199; final model | success, time, energy; bootstrap CI |
| 2. First model: Pareto, ablations, robustness | energy-weight sweep; no current observation; no energy term; one fixed training map; observation noise 0.05-0.3 m/s | 3 seeds each, 2M steps; ratios 0, 0.25, 1, 4, 16 | test 100000-100199 | trade-off in time and energy; effect of each ablation |
| 3. First model: extra runs | 6M steps; stable variant (learning-rate decay, target KL 0.02) | 5 seeds each | test and confirmatory 200000-200199 (pre-registered) | success, energy ratio vs straight line and planner |
| 4. Buoyancy study | straight, compensated, planners (time, energy-aware, privileged), plain RL (PPO) at weights 0, 0.25, 1, 4, 16 | 17 runs: 5 seeds at weight 1, 3 seeds at each other weight; 2M steps | fresh 400000-400199 and double gyre; best validation checkpoint | pre-registered: J ratio and success difference; trade-off test |
| 5. Observation study | plain RL (PPO) with (a) goal only, (b) + local current, (c) full observation | 3 seeds each, 2M steps, weight 1 | fresh 500000-500199; best validation checkpoint | success difference and J ratio per pair |
| 6. Tuning study | six PPO variants (clip 0.1, entropy 0.005, initial std 0.37, small separate networks, shaping x10, glide gain x3); diagnostics split and discrete | 3 seeds each, 2M steps; best variant 5 seeds | variant chosen on validation 10000-10099; fresh 500000-500199 once | glide outside 22-24 degrees and return gain above the reference seed std; glide-learned criterion |
| 7. Glide analysis | action-path check; still-water cost; signal-to-noise; discount proof of concept (0.99 vs 0.999) | proof of concept: 1 seed, 1M steps, weights 0 and 4 | validation maps only | glide change of at least 3 degrees between weights 0 and 4 |
| 8. Residual RL, preliminary | residual RL (hybrid) at weights 0, 1, 4; plain RL with the consistency fix at weights 0 and 4 | 1 seed each, 1M steps (weight 4 ablation: 400k checkpoint) | fresh 700000-700199 once | glide-learned test; J ratio vs the rule at weight 1; beats the planner? |
| 9. Residual RL, rerun | residual RL (hybrid) at weights 0, 1, 4 | 11 runs (5 seeds at weight 1), 2M steps | fresh 800000-800199 once (files present) | as in study 8 |

Table: Table 8. Every experiment with its configuration

## Parameters and how to reproduce

| Parameter | Value | Meaning |
| :--- | :--- | :--- |
| Domain side $L$ | 50 km | square domain |
| Start-goal distance | 20 to 35 km | drawn from the map seed |
| Goal radius | 1 km | success if a step ends inside |
| Control step $\Delta t$ | 600 s | 10 minutes |
| Maximum steps | 400 | timeout |
| Maximum heading change | 30 deg per step | turn limit |
| Legacy speed $V$ | 0.3 m/s | first model only |
| Integrator | rk2, 2 sub-steps | midpoint rule |
| $w_t$, $w_e$ | 1, 1 | main weights |
| Progress scale $k_p$ | 5 | shaping |
| Goal bonus, fail and timeout penalty | 5, 5, 5 | terminal terms |
| Patch | 5x5, 2 km spacing | local current samples |
| Coarse map | 11x11 (5 km spacing) | buoyancy model |

Table: Table 9. Environment and reward parameters

| Setting | Value | Note |
| :--- | :--- | :--- |
| Network | 2 hidden layers of 128 units, Gaussian actions | actor and critic |
| Total steps | 2,000,000 | per run |
| Environments x steps | 8 x 256 | per update |
| Batch size, epochs | 256, 10 |  |
| Learning rate | 0.0003 | linear decay to 0 in the stable variant |
| Discount, GAE $\lambda$ | 0.99, 0.95 | 0.999 in the residual study |
| Clip range | 0.2 | 0.1 in one tuning variant |
| Entropy coefficient | 0 | 0.005 in one tuning variant |
| Target KL | 0.02 (stable variant) | limit on policy change |
| Observation normalisation | VecNormalize (observations only) | buoyancy study onward |

Table: Table 10. PPO settings

Reproduction (from the repository root, with the virtual environment active; the tested versions are in `requirements.txt`):

```text
pip install -r requirements.txt && pip install -e . --no-deps
pytest -q                                   # unit tests
python run_all.py                           # tables, figures, animations (about 1 min)
python deliverables/build_all.py            # this report, slides, companion texts
python deliverables/make_demo.py --kind plain --map 10006
python deliverables/make_demo.py --kind residual --map 10006
```

The training and evaluation commands for each study are listed in `docs/HANDOFF.md`, and every pre-registration is in `docs/EVAL_PROTOCOL.md`. `HOWTOUSE.md` explains how to run a live demo.

## Supplementary verification: a minimal MATLAB/Octave simulation

This subsection is a small supplementary check. It is not part of the method behind any result in this report: all results come from the Python code. To confirm that the current field and the kinematics are implemented as described, I re-implemented them independently in about 150 lines of MATLAB/Octave (folder `matlab/`, with a table mapping every parameter to its Python source in `matlab/README.md`). It flies one glider under a hand-set field of four Gaussian eddies and a weak drift, with parameters taken from `configs/default.yaml` and `src/glider_rl/fields.py`. The two equations it implements are the divergence-free current and the ground-velocity law,

$$u=\frac{\partial\psi}{\partial y},\quad v=-\frac{\partial\psi}{\partial x},\qquad \dot{\mathbf p}=V(\cos h,\sin h)+(u,v)(\mathbf p),$$

and the current-compensated heading, $V(\cos h,\sin h)=s\,\mathbf d-\mathbf c$ with $s=\mathbf c\cdot\mathbf d+\sqrt{V^2-(\mathbf c\times\mathbf d)^2}$ ($\mathbf d$ the unit vector to the goal, $\mathbf c$ the local current).

![Figure 8. Supplementary MATLAB/Octave check: straight-line (red) and current-compensated (blue) paths over one hand-set eddy field. Figure source: `matlab/glider_sim.m`.](assets/fig_matlab_trajectory.png){width=60%}

**What it confirms.** (i) The field is divergence-free to numerical precision: the largest $|\partial_x u+\partial_y v|$ on a $51\times51$ grid is $2\times10^{-13}$ per second (relative to speed per kilometre: $4\times10^{-10}$; the Python test requires $10^{-6}$). (ii) For the same field, start and goal, the Python code (`dynamics.py`, `planner.py`, `configs/default.yaml`) and the MATLAB/Octave code give identical results, and the two trajectories agree to 0.0005 m (the rounding of the saved files): straight line 36.67 h, 41.31 km, 67.62 kJ; current-compensated 23.17 h, 33.43 km, 43.79 kJ (energy is the assumed legacy proxy of Section 3).

**What it does not cover.** It has no reinforcement learning, no grid planner, no buoyancy-pump energy model, no jet or double-gyre field and no evaluation protocol. The eddy layout was hand-chosen (picked so that both heading laws reach the goal), and the compensated law, which uses only the local current, does not always succeed, so the figure illustrates the physics and is not a statistic; the comparisons that count are the 200-map Python evaluations. The scripts were run with GNU Octave 8.4.0 and were not run in MATLAB (no licence was available), although they use only core functions.

# Results and Discussion

All numbers in this section are produced from the CSV files in `results/` by `deliverables/build_report.py`. Sections 5.1 to 5.4 use my first fresh split (seeds 400000 to 400199, 200 maps); Section 5.7 reports the observation study and tuning on a second fresh split (seeds 500000 to 500199), which holds the final numbers for the tuned plain RL (PPO) agent. Both use the main weight $w_t=w_e=1$. Figures are from `results/figures/`. A value shown as TBD was not available when this document was generated.

## Headline comparison (buoyancy model)

| Method | Success [95% CI] | Time [h] | Energy [kJ] | Energy / straight |
| :--- | ---: | ---: | ---: | ---: |
| Straight line (nominal glide) | 63.0% [56.0%, 70.0%] | 25.3 | 176.9 | 1.00 |
| Current-compensated (local info) | 58.5% [52.0%, 65.5%] | 24.9 | 182.4 | 1.08 |
| Planner, time only (coarse map) | 91.5% [87.5%, 95.0%] | 20.7 | 204.2 | 1.17 |
| Planner, energy-aware (coarse map) | 90.0% [85.5%, 94.0%] | 23.5 | 162.2 | 0.93 |
| Plain RL (PPO) | 69.4% ± 3.0 [63.4%, 75.2%] | 24.6 ± 0.7 | 193.2 ± 5.5 | 1.10 ± 0.03 |
| Random policy | 5.0% [2.0%, 8.0%] | - | - | - |

Table: Table 11. Headline results, buoyancy model, fresh test split (main weight)

Table notes: time and energy are means over the 91 maps every method solves; energy/straight is the per-map ratio on maps both solve; plain RL (PPO) is mean $\pm$ std over 5 training seeds, CI is the map bootstrap. The planner and plain RL (PPO) rows use the same coarse $11\times11$ map. The privileged planner on the true field reaches 94.0% success with energy/straight 0.92 (a separate, labelled experiment).

![Figure 9. Headline results on the fresh split (buoyancy study). Figure from `results/figures/b_results_main.png`.](../results/figures/b_results_main.png){width=100%}

**Pre-registered verdicts.**

| plain RL (PPO) vs | Success diff. [95% CI] (points) | Time ratio | Energy ratio | J ratio [95% CI] | Verdict |
| :--- | ---: | ---: | ---: | ---: | :--- |
| Straight line | 6.4 [3.2, 9.8] | 0.98 | 1.10 | 1.04 [1.02, 1.06] | Straight line better |
| Current-compensated | 10.9 [6.0, 15.8] | 0.97 | 1.06 | 1.02 [0.98, 1.04] | no significant difference |
| Planner, time only | -22.1 [-28.4, -16.1] | 1.21 | 0.97 | 1.07 [1.07, 1.18] | Planner, time only better |
| Planner, energy-aware | -20.6 [-27.1, -14.3] | 1.07 | 1.24 | 1.15 [1.15, 1.26] | Planner, energy-aware better |

Table: Table 12. Pre-registered comparisons of plain RL (PPO) with each baseline (paired maps)

In words: the energy-aware planner, with the same information, is better than plain RL (PPO) on success (20.6 points, CI -27.1 to -14.3) and on the objective ($J$ ratio 1.15 (CI 1.15 to 1.26)). Plain RL (PPO) beats straight-line on success but loses on the energy-weighted objective. Plain RL (PPO) cannot be separated from the local compensated heuristic on $J$, although it succeeds more often. These are the results; they are not the ones I hoped for.

## Held-out double gyre

| Method | Success [95% CI] | Time [h] | Energy [kJ] | Energy / straight |
| :--- | ---: | ---: | ---: | ---: |
| Straight line (nominal glide) | 88.0% [83.5%, 92.0%] | 29.5 | 205.9 | 1.00 |
| Current-compensated (local info) | 87.0% [82.0%, 91.5%] | 28.9 | 234.9 | 1.16 |
| Planner, time only (coarse map) | 98.5% [96.5%, 100.0%] | 22.5 | 221.8 | 1.10 |
| Planner, energy-aware (coarse map) | 98.0% [96.0%, 99.5%] | 25.7 | 176.8 | 0.87 |
| Plain RL (PPO) | 91.9% ± 0.7 [88.6%, 94.7%] | 27.4 ± 1.2 | 215.5 ± 3.8 | 1.05 ± 0.03 |

Table: Table 13. Held-out double gyre (descriptive)

Paired objective ratios $J$ (Plain RL (PPO) / reference, double gyre): vs energy-aware planner 1.17 [1.15, 1.22]; vs compensated 0.94 [0.91, 0.97]; vs straight 0.99 [0.98, 1.01].

The double gyre is an easier field for every method. The ordering matches the main split: the planner is best, plain RL (PPO) is in between, and plain RL (PPO) is better than the compensated heuristic.

## Time-energy trade-off

![Figure 10. Time-energy plane on common maps (buoyancy study). Figure from `results/figures/b_pareto.png`.](../results/figures/b_pareto.png){width=95%}

| Family | w_e/w_t | Success | Time [h] | Energy [kJ] | Mean glide [deg] |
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
| Plain RL (PPO), 3 seeds | 0 | 69.5% | 23.8 | 193.9 | 23.3 |
| Plain RL (PPO), 3 seeds | 0.25 | 66.5% | 24.2 | 202.7 | 23.4 |
| Plain RL (PPO), 3 seeds | 1 | 67.5% | 24.9 | 195.4 | 22.9 |
| Plain RL (PPO), 3 seeds | 4 | 70.2% | 24.7 | 196.5 | 22.9 |
| Plain RL (PPO), 3 seeds | 16 | 68.7% | 24.6 | 197.1 | 23.2 |

Table: Table 14. Time-energy sweep: success, time, energy and mean glide by energy weight

Time and energy are means on the 82 maps every method in this sweep solves. Pre-registered test (a pair of weights with time-ratio CI below 1 and energy-ratio CI above 1): planner 9 of 10 pairs pass; compensated 10 of 10; plain RL (PPO) 0 of 10. Example: planner at ratio 0 vs ratio 4: time ratio 0.844 [0.839, 0.849], energy ratio 1.315 [1.304, 1.327] (ratios are A/B per map, A = ratio 0).

The planner and the compensated heuristic show a genuine trade-off, produced by flying a shallower glide when energy is weighted: the planner's mean glide moves from 27.0 degrees (weight ratio 0) to 19.4 degrees (ratio 4). Plain RL (PPO) does not: no pair of plain RL (PPO) weights meets the pre-registered test, and every plain RL (PPO) point is dominated by the planner.

## The glide-control diagnosis

| Method | Mean glide [deg] | Std across maps / episodes [deg] |
| :--- | ---: | ---: |
| Straight line (nominal) | 20.7 | 0.0 |
| Compensated | 23.8 | 3.0 |
| Planner, ratio 0 | 27.0 | 1.0 |
| Planner, ratio 1 | 20.8 | 1.8 |
| Planner, ratio 4 | 19.4 | 1.1 |
| Plain RL (PPO), ratio 0 | 23.3 | 2.3 |
| Plain RL (PPO), ratio 1 | 22.9 | 2.3 |
| Plain RL (PPO), ratio 4 | 22.9 | 2.8 |
| Plain RL (PPO), ratio 16 | 23.2 | 2.0 |
| Random (sanity) | 23.0 | 0.2 |

Table: Table 15. Glide angle used by each method

The evidence (from saved logs; the causes were **not** tested by a new experiment) points to four findings:

1. **Plain RL (PPO) did not learn to use the glide setting.** Its mean glide is 22.9 to 23.4 degrees at every weight, the midpoint of the action range (23.0 degrees), while the planner moves its glide by about 8 degrees with the weight. Plain RL (PPO) therefore pays for a steeper-than-nominal glide in energy without getting the planner's speed.
2. **Learning stalled early.** Validation success stayed between 0.55 and 0.71 at every check (first check at 200k steps: 0.62 to 0.71), i.e. it plateaued immediately; 12 of the 17 selected checkpoints come from 200k or 400k steps; training success rose only from about 0.64 to 0.68 over 2M steps; the approximate KL sat near the 0.02 limit, so updates were often cut short.
3. **Information is not the bottleneck.** With the same coarse map the planner reaches 90.0% success and with the true field 94.0%; plain RL (PPO) with the coarse map reaches 69.4%, only about 11 points above the local heuristic.
4. **Likely causes (untested).** The glide's effect on one 10-minute step's reward is small next to the progress shaping; the KL limit and learning-rate decay keep updates small; a plain MLP has to read 242 coarse-map entries; and compared with the legacy model (80 to 85% success) the larger observation and the 2-D action made learning harder.

In Section 5.7 I tested these hypotheses with six tuning configurations and two diagnostics; none of those small fixes moved the glide. Section 5.9 gives a closer look at why.

## First model: results with the legacy energy model

| Method | Test split success [95% CI] | Time [h] | Energy [kJ] | Energy / straight | Fresh split success |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Straight line | 65.5% [59.0%, 71.5%] | 26.1 | 47.7 | 1.000 | 67.5% |
| Planner, time | 95.0% [92.0%, 98.0%] | 23.5 | 45.7 | 0.987 | 96.0% |
| Planner, energy-aware | 94.5% [91.0%, 97.5%] | 23.6 | 45.7 | 0.985 | 95.5% |
| Plain RL (PPO), main | 80.4% ± 2.7 [75.5%, 84.9%] | 24.9 | 46.5 | 0.994 | 82.4% ± 1.8 |
| Plain RL (PPO), stable variant (exploratory) | 85.0% ± 2.6 [80.4%, 89.0%] | 24.4 | 45.3 | 0.973 | 85.6% ± 2.4 |

Table: Table 16. Results with my first (legacy) energy model

Legacy energy model, 200 test maps (seeds 100000 to 199), fresh confirmatory split (200000 to 199). Time and energy are on maps every method solves; the stable row uses its own common-map set.

In the legacy model, plain RL (PPO) beat the naive straight line (80.4% vs 65.5%) but not the full-knowledge planner (95.0%). The planner sees the entire field while plain RL (PPO) sees an $8\times8$ km patch, so this is the expected ordering for a local-sensing policy against a full-knowledge planner and should not be read as "plain RL (PPO) beats classical planning". Ablations (3 seeds): removing the current observation gives 66.8% (straight-line level is 65.5%), so the plain RL (PPO) advantage comes from using the flow; removing the energy term raises energy to 1.72 times straight-line because of constant turning; training on one fixed map gives 50.3% on unseen maps. A 6M-step run was worse than the 2M-step runs (75.0% vs 80.4%) because PPO became unstable; adding learning-rate decay and a KL limit raised success to 85.0%, confirmed on a fresh split at 85.6% vs 82.4% (a modest, consistent gain; the variant was designed after the test result was known, so the first number is exploratory).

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
| Petrel-L Fig. 10a | range per energy at 0.5 W, my nominal glide [m/J] | 0.134 | 0.150 | -10.7 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 1 W, Petrel-L glide [m/J] | 0.108 | 0.110 | -2.2 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 1 W, my nominal glide [m/J] | 0.106 | 0.110 | -3.2 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 2 W, Petrel-L glide [m/J] | 0.076 | 0.078 | -3.0 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 2 W, my nominal glide [m/J] | 0.076 | 0.078 | -3.1 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 3.5 W, Petrel-L glide [m/J] | 0.052 | 0.058 | -9.7 | E0 fitted to these points (not independent) |
| Petrel-L Fig. 10a | range per energy at 3.5 W, my nominal glide [m/J] | 0.053 | 0.058 | -9.3 | E0 fitted to these points (not independent) |

Table: Table 17. Sanity checks of the buoyancy model against numbers in two papers

The model reproduces the Leonard and Graver Table II values within 1.6% (a code check), matches the Rudnick and Cole reference cycle by construction, agrees with the independent Petrel-L cycle of Yang et al. within about 4 to 9%, and sits 10.7% below Fig. 10a energy per kilometre at the nominal glide (this one is not independent, because $E_0$ was fitted to that figure). The trade-off between a steep and a shallow glide (about +22% speed for about +30% kJ/km) survives changes of the polar, the calibration speed, the depth and the pump share. It shrinks with hotel load (about +20% at 1 W, +8% at 2 W) and vanishes at 3.5 W (`results/buoyancy_sensitivity.csv`). This is a check against numbers in two papers, **not** a validation against a real glider.

| Case | Glide range [deg] | Speed range [m/s] | kJ/km at low / nominal / high | Speed gain, steep vs shallow [%] | Energy gain [%] | Trade-off holds? |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| baseline | 18.9 to 27.2 | 0.243 to 0.297 | 7.1 / 7.5 / 9.2 | 22 | 30 | True |
| hotel_w=1 | 18.9 to 27.2 | 0.243 to 0.297 | 9.1 / 9.4 / 10.9 | 22 | 20 | True |
| hotel_w=2 | 18.9 to 27.2 | 0.243 to 0.297 | 13.2 / 13.2 / 14.3 | 22 | 8 | True |
| hotel_w=3.5 | 18.9 to 27.2 | 0.243 to 0.297 | 19.4 / 19.0 / 19.3 | 22 | -0 | False |
| pump_fraction=0.5, depth=500 m | 18.9 to 27.2 | 0.243 to 0.297 | 9.6 / 10.2 / 13.0 | 22 | 36 | True |
| pump_fraction=0.9, depth=500 m | 18.9 to 27.2 | 0.243 to 0.297 | 7.6 / 8.0 / 10.0 | 22 | 32 | True |
| depth=500 m (pump_fraction 0.7) | 18.9 to 27.2 | 0.243 to 0.297 | 8.6 / 9.1 / 11.5 | 22 | 34 | True |
| polar K_D0 x0.5 | 14.3 to 24.0 | 0.210 to 0.276 | 6.1 / 7.5 / 8.4 | 32 | 36 | True |
| polar K_D0 x2 | - | - | - | - | - | nan |
| polar K_L x0.8 | 21.4 to 28.8 | 0.274 to 0.332 | 7.6 / 7.6 / 9.6 | 21 | 26 | True |
| polar K_L x1.25 | 16.8 to 25.9 | 0.231 to 0.285 | 6.6 / 7.5 / 8.9 | 23 | 34 | True |
| calibration speed 0.234 m/s (+-10%) | 18.9 to 27.2 | 0.219 to 0.267 | 7.3 / 7.7 / 9.4 | 22 | 29 | True |
| calibration speed 0.286 m/s (+-10%) | 18.9 to 27.2 | 0.267 to 0.326 | 6.9 / 7.3 / 9.1 | 22 | 32 | True |
| Fig. 10a reads -0.005 m/J | 18.9 to 27.2 | 0.243 to 0.297 | 7.1 / 7.4 / 9.2 | 22 | 30 | True |
| Fig. 10a reads +0.005 m/J | 18.9 to 27.2 | 0.243 to 0.297 | 7.1 / 7.5 / 9.2 | 22 | 30 | True |

Table: Table 18. Sensitivity of the glide-angle trade-off to the assumed parameters

The table shows that the steep-versus-shallow trade-off survives changes of the polar shape, the calibration speed, the dive depth and the pump share, and that it weakens as the hotel load grows, which is why I report the hotel load of 0.5 W as an assumption that matters.

## Observation study and tuning of the learning method

I asked whether the two papers that I implemented, Gunnarson et al. [3] (observation study) and Mecanna et al. [4] (PPO recipe), would close the gap to the planner. Everything is in the buoyancy model at the main weight, 2M PPO steps per run, pre-registered in `docs/EVAL_PROTOCOL.md` before any training. Configurations were selected on validation maps only; the final models were evaluated once on the fresh maps 500000 to 500199 (200 maps).

**Final comparison on the fresh maps.**

| Method | Seeds | Success [95% CI] | Time [h] | Energy [kJ] | Energy / straight | Mean glide [deg] |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Straight line | 1 | 57.5% [50.5%, 64.0%] | 25.5 | 178.2 | 1.00 | 20.7 |
| Current-compensated | 1 | 54.5% [47.5%, 61.5%] | 25.0 | 182.0 | 1.08 | 24.1 |
| Planner, energy-aware (coarse map) | 1 | 87.5% [83.0%, 92.0%] | 24.1 | 168.6 | 0.91 | 21.1 |
| Planner, time only (coarse map) | 1 | 89.5% [85.0%, 93.5%] | 21.3 | 209.7 | 1.13 | 27.1 |
| Plain RL (PPO) (a) flow-blind | 3 | 56.3% ± 2.8 [49.8%, 62.7%] | 25.7 | 193.1 | 1.07 | 21.5 |
| Plain RL (PPO) (b) + local current | 3 | 60.8% ± 4.6 [54.3%, 67.0%] | 23.8 | 211.7 | 1.19 | 24.5 |
| Plain RL (PPO) (c) full observation | 3 | 64.8% ± 2.3 [59.0%, 70.3%] | 25.6 | 199.8 | 1.10 | 23.0 |
| Plain RL (PPO), best tuned (c + initial std 0.37) | 5 | 67.5% ± 2.9 [61.5%, 73.0%] | 23.9 | 196.4 | 1.10 | 23.3 |
| Diagnostic `split` (plain RL controls the glide only) | 3 | 50.0% ± 0.0 [43.3%, 56.8%] | 25.2 | 198.7 | 1.14 | 23.1 |
| Diagnostic `discrete` (13 x 5 levels) | 3 | 65.5% ± 2.6 [59.2%, 71.5%] | 24.5 | 198.7 | 1.10 | 23.0 |

Table: Table 19. Final results on the fresh maps 500000-500199 (main weight)

Time and energy are means on the 64 maps every method solves; energy/straight is the per-map ratio on maps both solve; plain RL (PPO) is mean ± std over training seeds (best tuned: 5 seeds; others 3).

**Observation study (Gunnarson).** Flow-blind 56.3% ± 2.8, with the local current 60.8% ± 4.6, full observation 64.8% ± 2.3. The ordering is the same as in [3] (flow information helps reaching the goal), but the steps are small compared with their 39% to 99.9%. Adding the local current to the flow-blind agent raises success by 4.5 (CI 2.0 to 7.0) points, but the paired objective $J$ is slightly worse ($J$ ratio 1.020 (CI 1.004 to 1.035)); it also uses more energy (energy/straight 1.19 vs 1.07). Full vs local current: success +4.0 (CI 0.5 to 7.8) points, $J$ ratio 0.991 (CI 0.967 to 1.010) (no significant difference on $J$). Probable reasons for the weaker effect, **not tested**: currents exceed the glider speed only in parts of my maps, my steps last 10 minutes, and walls end episodes.

**Tuning (Mecanna).** Six configurations were tried on validation maps; the table lists them with the pre-registered test: a hypothesis about the glide is supported only if the validation glide moves outside 22 to 24 degrees *and* the return gain exceeds the reference's seed std.

| Config | Change | Val. return ± std | Val. success | Mean glide [deg] | Glide moved (outside 22-24)? | Gain > ref std? | Hypothesis supported? |
| :--- | :--- | ---: | ---: | ---: | :--- | :--- | :--- |
| obs_c_full | reference (buoyancy-study agent) | 2.89 ± 0.25 | 68.3% | 22.7 | - | - | - |
| tune_clip01 | clip_range=0.1 | 2.77 ± 0.25 | 68.0% | 23.1 | False | False | False |
| tune_ent | ent_coef=0.005 | 2.72 ± 0.18 | 66.7% | 23.0 | False | False | False |
| tune_std | log_std_init=-1.0 | 3.06 ± 0.43 | 68.7% | 23.2 | False | False | False |
| tune_mecanna | clip_range=0.1 net_arch={pi: [40, 40], vf: [100, 100]} | 2.74 ± 0.20 | 66.3% | 22.8 | False | False | False |
| tune_shape10 | dense_scale=10.0 | 2.93 ± 0.52 | 68.0% | 22.8 | False | False | False |
| tune_gain3 | glide_action_gain=3.0 | 2.59 ± 0.31 | 66.3% | 23.3 | False | False | False |

Table: Table 20. Tuning configurations on validation maps and the pre-registered hypothesis test

No configuration moved the glide: every mean glide is between 22.7 and 23.3 degrees (action midpoint 23.0). The best configuration (`tune_std`, initial action std 0.37) gains 0.18 validation return, less than the reference's seed std of 0.25. **None of my three earlier hypotheses was confirmed by these small fixes**: H1 weak glide signal (`shape10`), H2 action scaling (`gain3`, `std`), H3 untuned PPO (`clip01`, `ent`, `mecanna`). These tests argue against a quick hyper-parameter fix, but they do not settle the question: Section 5.9 shows why the situation is more nuanced (at the main weight there is little to gain from the glide, and the learning signal is noisy). Longer training and other algorithms were not tried.

**Pre-registered verdicts on the fresh maps.**

| Comparison | Success diff. [95% CI] (points) | Time ratio | Energy ratio | J ratio [95% CI] | Verdict (rule) |
| :--- | ---: | ---: | ---: | ---: | :--- |
| Plain RL (PPO), best tuned (c + initial std 0.37) vs Planner, energy-aware (coarse map) | -20.0 [-26.4, -13.7] | 1.08 | 1.27 | 1.171 [1.164, 1.240] | Planner, energy-aware (coarse map) better |
| Plain RL (PPO), best tuned (c + initial std 0.37) vs Planner, time only (coarse map) | -22.0 [-28.2, -16.1] | 1.22 | 1.01 | 1.097 [1.085, 1.155] | Planner, time only (coarse map) better |
| Plain RL (PPO), best tuned (c + initial std 0.37) vs Straight line | 10.0 [5.9, 14.5] | 0.93 | 1.10 | 1.016 [0.986, 1.048] | no significant difference |
| Plain RL (PPO), best tuned (c + initial std 0.37) vs Current-compensated | 13.0 [7.0, 18.8] | 0.96 | 1.06 | 1.011 [0.980, 1.044] | no significant difference |
| Plain RL (PPO), best tuned (c + initial std 0.37) vs Plain RL (PPO) (c) full | 2.7 [-0.3, 5.7] | 0.94 | 0.99 | 0.967 [0.952, 0.986] | Plain RL (PPO), best tuned (c + initial std 0.37) better |
| Diagnostic `split` (plain RL controls the glide only) vs Current-compensated | -4.5 [-7.0, -2.5] | 1.02 | 1.10 | 1.055 [1.044, 1.064] | Current-compensated better |
| Diagnostic `discrete` (13 x 5 levels) vs Current-compensated | 11.0 [5.0, 16.8] | 0.99 | 1.07 | 1.032 [0.998, 1.067] | no significant difference |
| Plain RL (PPO) (b) + local current vs Plain RL (PPO) (a) flow-blind | 4.5 [2.0, 7.0] | 0.93 | 1.10 | 1.020 [1.004, 1.035] | Plain RL (PPO) (b) + local current better (observation rule) |
| Plain RL (PPO) (c) full vs Plain RL (PPO) (b) + local current | 4.0 [0.5, 7.8] | 1.06 | 0.94 | 0.991 [0.967, 1.010] | Plain RL (PPO) (c) full better (observation rule) |
| Plain RL (PPO) (c) full vs Plain RL (PPO) (a) flow-blind | 8.5 [5.5, 11.8] | 0.98 | 1.02 | 1.000 [0.982, 1.018] | Plain RL (PPO) (c) full better (observation rule) |

Table: Table 21. Pre-registered comparisons on paired maps

The best tuned plain RL (PPO) (success 67.5% ± 2.9) is better than the untuned full-observation agent on the objective ($J$ ratio 0.967 (CI 0.952 to 0.986)), but it is still worse than the energy-aware planner with the same information (success 20.0 (CI -26.4 to -13.7) points, $J$ ratio 1.171 (CI 1.164 to 1.240)) and not significantly different from straight-line or the compensated heuristic on $J$. The time-optimal planner also beats it.

**Glide diagnostics and the glide-learned criterion.** Two extra diagnostics were pre-registered. `split`: Plain RL (PPO) controls only the glide, the heading comes from the compensated rule. `discrete`: 13 heading levels times the planner's 5 glide levels. A pre-registered test, "glide learned", asks whether the mean glide changes by at least 3 degrees between energy weights 0 and 4 and the objective is no worse than the compensated rule.

| Diagnostic | Seeds | Glide at weight ratio 0 [deg] | Glide at ratio 4 [deg] | Difference [deg] | J ratio vs compensated | Glide learned? |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| split | 3 | 23.96 | 24.20 | 0.24 | 1.048 | False |
| discrete | 3 | 23.46 | 23.76 | 0.30 | 1.032 | False |

Table: Table 22. Glide-learned criterion (Hayes gate)

Both diagnostics fail the criterion: the glide changed by only 0.24 degrees (split) and 0.30 degrees (discrete). Moreover, `split` is *worse* than the compensated rule whose heading it uses (success -4.5 (CI -7.0 to -2.5) points, $J$ ratio 1.055 (CI 1.044 to 1.064)): even with steering removed, PPO picked glides worse than a one-line local rule. **Because the criterion failed, the multi-objective method of Hayes et al. [15] (one policy conditioned on the energy weight) was NOT applied.** It is listed as a next step, not as implemented: a preference input cannot help a policy that does not use its glide.

## Results of every training run

| Study | Run | Fresh split | Maps | Success | Mean glide [deg] |
| :--- | :--- | :--- | ---: | ---: | ---: |
| Plain RL (PPO), buoyancy study | b_main_s0 | 400000-400199 | 200 | 68.5% | 23.3 |
| Plain RL (PPO), buoyancy study | b_main_s1 | 400000-400199 | 200 | 65.5% | 22.5 |
| Plain RL (PPO), buoyancy study | b_main_s2 | 400000-400199 | 200 | 68.5% | 22.9 |
| Plain RL (PPO), buoyancy study | b_main_s3 | 400000-400199 | 200 | 73.5% | 22.5 |
| Plain RL (PPO), buoyancy study | b_main_s4 | 400000-400199 | 200 | 71.0% | 23.2 |
| Plain RL (PPO), best tuned | e_tune_std_s0 | 500000-500199 | 200 | 64.0% | 23.2 |
| Plain RL (PPO), best tuned | e_tune_std_s1 | 500000-500199 | 200 | 67.5% | 23.0 |
| Plain RL (PPO), best tuned | e_tune_std_s2 | 500000-500199 | 200 | 71.5% | 22.9 |
| Plain RL (PPO), best tuned | e_tune_std_s3 | 500000-500199 | 200 | 65.5% | 23.3 |
| Plain RL (PPO), best tuned | e_tune_std_s4 | 500000-500199 | 200 | 69.0% | 23.9 |
| Plain RL (PPO), (a) flow-blind | e_obs_a_goal_s0 | 500000-500199 | 200 | 55.5% | 20.2 |
| Plain RL (PPO), (a) flow-blind | e_obs_a_goal_s1 | 500000-500199 | 200 | 59.5% | 23.6 |
| Plain RL (PPO), (a) flow-blind | e_obs_a_goal_s2 | 500000-500199 | 200 | 54.0% | 20.5 |
| Plain RL (PPO), (b) + local current | e_obs_b_goalcur_s0 | 500000-500199 | 200 | 63.0% | 25.2 |
| Plain RL (PPO), (b) + local current | e_obs_b_goalcur_s1 | 500000-500199 | 200 | 64.0% | 25.8 |
| Plain RL (PPO), (b) + local current | e_obs_b_goalcur_s2 | 500000-500199 | 200 | 55.5% | 22.6 |
| Plain RL (PPO), (c) full | e_obs_c_full_s0 | 500000-500199 | 200 | 67.0% | 23.2 |
| Plain RL (PPO), (c) full | e_obs_c_full_s1 | 500000-500199 | 200 | 62.5% | 23.0 |
| Plain RL (PPO), (c) full | e_obs_c_full_s2 | 500000-500199 | 200 | 65.0% | 22.9 |
| Diagnostic split | e_diag_split_s0 | 500000-500199 | 200 | 50.0% | 23.7 |
| Diagnostic split | e_diag_split_s1 | 500000-500199 | 200 | 50.0% | 22.9 |
| Diagnostic split | e_diag_split_s2 | 500000-500199 | 200 | 50.0% | 22.8 |
| Diagnostic discrete | e_diag_discrete_s0 | 500000-500199 | 200 | 64.5% | 22.8 |
| Diagnostic discrete | e_diag_discrete_s1 | 500000-500199 | 200 | 63.5% | 22.9 |
| Diagnostic discrete | e_diag_discrete_s2 | 500000-500199 | 200 | 68.5% | 23.2 |
| Plain RL (PPO), consistency fix only | i_cons_r0_s0 | 700000-700199 | 200 | 66.0% | 23.0 |
| Plain RL (PPO), consistency fix only | i_cons_r4_s0 | 700000-700199 | 200 | 69.5% | 22.8 |
| Residual RL (hybrid) | i_res_r0_s0 | 700000-700199 | 200 | 55.5% | 26.2 |
| Residual RL (hybrid) | i_res_r1_s0 | 700000-700199 | 200 | 57.5% | 23.9 |
| Residual RL (hybrid) | i_res_r4_s0 | 700000-700199 | 200 | 57.0% | 22.9 |

Table: Table 23. Success of every training run on its fresh split

Each row is one trained model evaluated once on the fresh split of its study. The spread between seeds of the same variant (a few points of success) is the training-to-training variation that the "mean ± std over seeds" entries summarise; the intervals in the other tables describe variation between maps.

## A closer look at why the glide is not learned

After the tuning study I looked more closely at why PPO ignores the glide control. This analysis used only validation maps 10000 to 10099 or analytic calculations; no test map was used. The write-up is `docs/GLIDE_IDEAS.md` and the numbers are in `results/h_*.csv`.

1. **No bug in the action path.** I checked it by reading the code and by tabulating the action-to-physics map (`h_action_map.csv`): the policy output is not squashed, clipping the sampled action does not zero the gradient, and the map from action to glide angle, speed and power is linear or monotone and smooth. The policy also keeps exploring the glide (its noise does not collapse). One design point is worth knowing: action 0 is the middle of the range, 23.03 degrees, while the nominal glide is 20.67 degrees, so an untrained policy starts 2.4 degrees steeper than nominal; "stuck at 23 degrees" simply means "never moved from its starting point".

2. **At the main weight there is little to gain from the glide.** In still water the best glide at weight 1 is the nominal one, and every glide between 18.9 and 23 degrees is within 0.9% of the best (table below). On the validation maps the glide choice is worth about 2.5% of the objective $J$ (1 to 3%). **The planner's lead over plain RL (PPO) is mostly route choice, not glide:** the planner forced to fly plain RL (PPO)'s 23-degree glide even scores better on the training objective (return 6.57, success 92%) than the planner with a free glide (6.03, 88%). A perfect glide would therefore close at most a few percent of a gap that is mostly 20 points of success. At weights 0 and 4 the glide matters more (7 to 8% in still water), which is where learning it should be judged.

3. **The glide gradient is noise-dominated.** In my signal-to-noise estimate (50 validation maps, 8 episodes each), one reliable (2-sigma, correct-sign) gradient for the glide needs roughly 189,000 to 356,000 steps at weight 1, while a PPO update uses 2,048 steps (8 environments times 256). The outcome of an episode (goal, wall, timeout) and the later steps' noise swamp the small per-step effect of the glide.

4. **Training and evaluation optimise different things.** PPO maximises a discounted return with $\gamma=0.99$ (horizon about 100 steps) while episodes last 150 to 400 steps, so at weight 1 the best glide for PPO's objective is the fastest one (27.2 degrees) while the undiscounted objective I evaluate prefers the nominal glide. I tested the simplest fix, $\gamma=0.999$, in a glide-only proof of concept (the heading comes from the compensated rule; one seed, 1M steps, validation maps). **It did not help:** the glide changed by 0.18 degrees between energy weights 0 and 4 (control 0.41 degrees; the pre-registered criterion needed 3 degrees). Fixing the discount alone is not sufficient.

**Still-water cost per kilometre versus glide** (from `h_stillwater.csv`; $J$ relative to the nominal glide):

| Energy weight w_e | Best glide [deg] | J at 23 deg / J at best glide |
| :--- | ---: | ---: |
| 0.00 | 27.2 | 1.072 |
| 0.25 | 27.2 | 1.020 |
| 1.00 | 20.7 | 1.009 |
| 4.00 | 18.9 | 1.081 |
| 16.00 | 18.9 | 1.121 |

Table: Table 24. Still-water cost of the policy's starting glide (23 degrees) relative to the best glide

| Discount gamma | Glide at w_e=0 [deg] | Glide at w_e=4 [deg] | Difference [deg] | Criterion (at least 3 deg) |
| :--- | ---: | ---: | ---: | ---: |
| 0.990 | 22.97 | 23.38 | 0.41 | not met |
| 0.999 | 23.19 | 23.38 | 0.18 | not met |

Table: Table 25. Proof of concept: does fixing the discount make PPO use the glide? (glide-only mode, one seed, 1M steps, validation maps)

**What this means.** I found no bug; the glide matters little at the main weight; the learning signal for it is very noisy; and the discount mismatch is real but not sufficient. The ranked ideas in the write-up put a hybrid first: **residual RL on the current-compensated rule** [14], where the rule supplies a sensible state-dependent glide and the policy only learns a correction, followed by a discount-consistent reward and judging the glide at weights 0 and 4. A per-step glide cost would be a labelled ablation only. I tested none of these except the discount in this section; the first is Section 5.10.

## Preliminary residual RL (hybrid) result: one seed, 1M steps

Residual RL [14] is a **hybrid** controller, not plain RL (PPO) from scratch: a hand-written rule (here the current-compensated rule) proposes the heading change and the glide, and a learned policy adds a bounded correction (heading up to 15 degrees per step, glide up to 4 degrees), with the policy initialised so that the untrained agent *is* the rule. It was the first idea in the ranking of Section 5.9. I combined it with the discount-consistency fix ($\gamma=0.999$ and discount-consistent potential shaping) and trained it at the three weights 0, 1 and 4. This section is generated from `results/i_*.csv` and `docs/WHAT_EACH_PAPER_DID.md`.

**Setup and caveats.** The final models were evaluated once on fresh maps 700000 to 700199 (200 maps, a third fresh split), pre-registered in `docs/EVAL_PROTOCOL.md` before training. **This is a preliminary result: I trained for 1M steps (not 2M) and with only one training seed per cell** (the 5-seed rerun of Section 5.11 shows that its main-weight J ratio of 0.970 was the lucky end of the spread), because a container restart killed the other two seeds; the consistency-fix-only run at weight 4 uses its 400k-step validation checkpoint. The residual agent is evaluated at weights 0, 1 and 4; the plain-RL ablation at weights 0 and 4 only. With one seed the confidence intervals reflect map variation only, not training variation.

**Results.**

| Weight w_e/w_t | Method | Success | Mean glide [deg] | J ratio vs compensated [95% CI] | J ratio vs planner [95% CI] |
| ---: | :--- | ---: | ---: | ---: | ---: |
| 0 | Compensated rule | 57.0% | 27.2 | 1 | - |
| 0 | Planner, energy-aware | 90.0% | 27.1 | - | 1 |
| 0 | **Residual hybrid** (rule + learned correction) | 55.5% | 26.2 | 0.985 [0.970, 1.000] | 1.149 [1.107, 1.199] |
| 0 | Plain RL with the consistency fix | 66.0% | 23.0 | 1.075 [1.034, 1.117] | 1.230 [1.182, 1.287] |
| 1 | Compensated rule | 57.0% | 24.0 | 1 | - |
| 1 | Planner, energy-aware | 88.5% | 21.0 | - | 1 |
| 1 | **Residual hybrid** (rule + learned correction) | 57.5% | 23.9 | 0.970 [0.949, 0.991] | 1.184 [1.130, 1.245] |
| 1 | Best plain RL (PPO) from Section 5.7 (5 seeds, 2M steps) | 66.2% | 23.2 | 1.000 [0.962, 1.033] | 1.171 [1.168, 1.254] |
| 4 | Compensated rule | 56.5% | 23.0 | 1 | - |
| 4 | Planner, energy-aware | 87.0% | 19.5 | - | 1 |
| 4 | **Residual hybrid** (rule + learned correction) | 57.0% | 22.9 | 0.999 [0.979, 1.017] | 1.235 [1.169, 1.306] |
| 4 | Plain RL with the consistency fix | 69.5% | 22.8 | 1.035 [0.979, 1.092] | 1.259 [1.191, 1.336] |

Table: Table 26. Residual hybrid against the rule, the planner and plain RL on fresh maps 700000-700199 (one seed)

**At the main weight the hybrid beats the compensated rule on the weighted cost** ($J$ ratio 0.970, CI 0.949 to 0.991) with equal success (57.5% vs 57.0%). **It still loses clearly to the energy-aware planner** ($J$ ratio 1.184, CI 1.130 to 1.245; success -31.0 points), and its success is 8.7 points lower than the best plain RL (PPO) from Section 5.7 (its $J$ is not significantly different: ratio 1.012, CI 0.976 to 1.053). It does not beat the planner at any weight.

**Pre-registered criteria.**

| Run | Glide at w_e=0 [deg] | Glide at w_e=4 [deg] | Difference [deg] | Compensated rule alone [deg] | Learned shift at w_e=0 / 4 [deg] | Glide-learned test | Beats planner at 0 / 1 / 4 |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- | :--- |
| **Residual hybrid** (rule + learned correction) | 26.2 | 22.9 | 3.28 | 4.2 | -1.0 / -0.0 | True | no / no / no |
| Plain RL with the consistency fix | 23.0 | 22.8 | 0.19 | 4.2 | -4.2 / -0.2 | not evaluable | no / no / no |

Table: Table 27. Glide-learned test and planner comparison for the residual hybrid and the plain-RL ablation

The pre-registered "glide learned" test is **met on its letter** for the hybrid: the glide differs by 3.3 degrees between weights 0 and 4 (at least 3 needed), the objective is better than the rule's and success is not lower. **But I do not claim that plain RL (PPO) learned the glide control.** The compensated rule alone already moves its glide by 4.2 degrees between those weights, and the learned residual shifts the glide by only -1.0 and -0.0 degrees at weights 0 and 4. The weight dependence therefore comes from the rule, not from learning. The ablation with only the consistency fix (plain RL) moved the glide by 0.19 degrees, so it fails the test, as the proof of concept in Section 5.9 did.

**What I did not do in this preliminary run:** more seeds and 2M steps (done in Section 5.11), a residual on the planner (the planner's lead is mostly route choice), a per-step glide reward, and the multi-objective method of Hayes et al. [15], which I still did not apply because no weight-dependent glide was learned.

## Residual RL (hybrid) rerun: 11 runs, 2M steps

I reran the residual RL (hybrid) experiment with 11 training runs of 2M steps: seeds 0 to 2 at the energy weights 0, 1 and 4, plus seeds 3 and 4 at weight 1, so five seeds at the main weight. Every run was evaluated once on 200 fresh maps (seeds 800000 to 800199) that no earlier experiment used. A first launch with a budget of 1.5M steps was stopped at about 1.2M steps and discarded without ever being evaluated; the protocol was amended before any test evaluation. The tables below are generated from `results/i2_per_run.csv`, `i2_summary.csv`, `i2_criteria.csv` and `docs/RESIDUAL_RUNS.md`; the one-seed result of Section 5.10 stays as a preliminary result.

**One row per run** (each run evaluated once on fresh maps 800000-800199; J ratios on maps both methods solve):

| Run | Success | Mean glide [deg] | Rule glide [deg] | Residual shift [deg] | J ratio vs rule | Success vs rule [points] | J ratio vs planner | Best val. step [M] |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| weight 0, seed 0 | 57.5% | 26.5 | 27.2 | -0.72 | 0.985 | 3.0 | 1.152 | 1.2 |
| weight 0, seed 1 | 57.5% | 26.7 | 27.2 | -0.51 | 0.986 | 3.0 | 1.132 | 1.0 |
| weight 0, seed 2 | 58.5% | 26.7 | 27.2 | -0.44 | 0.971 | 4.0 | 1.143 | 1.2 |
| weight 1, seed 0 | 56.0% | 24.0 | 24.1 | -0.09 | 0.984 | 1.5 | 1.167 | 0.6 |
| weight 1, seed 1 | 57.0% | 23.7 | 24.1 | -0.45 | 0.981 | 2.5 | 1.180 | 0.6 |
| weight 1, seed 2 | 57.0% | 24.0 | 24.1 | -0.08 | 0.987 | 2.5 | 1.176 | 1.4 |
| weight 1, seed 3 | 57.0% | 23.9 | 24.1 | -0.17 | 0.997 | 2.5 | 1.188 | 2.0 |
| weight 1, seed 4 | 57.0% | 23.9 | 24.1 | -0.19 | 0.984 | 2.5 | 1.175 | 1.8 |
| weight 4, seed 0 | 57.5% | 22.9 | 23.1 | -0.21 | 0.977 | 3.0 | 1.232 | 1.8 |
| weight 4, seed 1 | 55.0% | 23.2 | 23.1 | 0.05 | 1.002 | 0.5 | 1.221 | 0.4 |
| weight 4, seed 2 | 58.0% | 23.1 | 23.1 | 0.01 | 1.000 | 3.5 | 1.246 | 0.8 |

Table: Table 28. Residual RL (hybrid) rerun: one row per run on fresh maps 800000-800199

**A plain-language note for each run.**

| Run | What it means (from docs/RESIDUAL_RUNS.md) |
| :--- | :--- |
| weight 0, seed 0 | on J it is practically the rule (within 2%); it reaches the goal more often than the rule (+3.0 points); the residual made the glide shallower by 0.7 deg. |
| weight 0, seed 1 | on J it is practically the rule (within 2%); it reaches the goal more often than the rule (+3.0 points); the residual made the glide shallower by 0.5 deg. Its best validation checkpoint came early (1.0M of 2.0M steps): more training did not improve it on validation. |
| weight 0, seed 2 | the learned correction made the rule's flights 2.9% cheaper on J; it reaches the goal more often than the rule (+4.0 points); the glide is essentially the rule's (residual shift below 0.5 deg). |
| weight 1, seed 0 | on J it is practically the rule (within 2%); it reaches the goal about as often as the rule; the glide is essentially the rule's (residual shift below 0.5 deg). Its best validation checkpoint came early (0.6M of 2.0M steps): more training did not improve it on validation. |
| weight 1, seed 1 | on J it is practically the rule (within 2%); it reaches the goal about as often as the rule; the glide is essentially the rule's (residual shift below 0.5 deg). Its best validation checkpoint came early (0.6M of 2.0M steps): more training did not improve it on validation. |
| weight 1, seed 2 | on J it is practically the rule (within 2%); it reaches the goal about as often as the rule; the glide is essentially the rule's (residual shift below 0.5 deg). |
| weight 1, seed 3 | on J it is practically the rule (within 2%); it reaches the goal about as often as the rule; the glide is essentially the rule's (residual shift below 0.5 deg). |
| weight 1, seed 4 | on J it is practically the rule (within 2%); it reaches the goal about as often as the rule; the glide is essentially the rule's (residual shift below 0.5 deg). |
| weight 4, seed 0 | the learned correction made the rule's flights 2.3% cheaper on J; it reaches the goal more often than the rule (+3.0 points); the glide is essentially the rule's (residual shift below 0.5 deg). |
| weight 4, seed 1 | on J it is practically the rule (within 2%); it reaches the goal about as often as the rule; the glide is essentially the rule's (residual shift below 0.5 deg). Its best validation checkpoint came early (0.4M of 2.0M steps): more training did not improve it on validation. |
| weight 4, seed 2 | on J it is practically the rule (within 2%); it reaches the goal more often than the rule (+3.5 points); the glide is essentially the rule's (residual shift below 0.5 deg). Its best validation checkpoint came early (0.8M of 2.0M steps): more training did not improve it on validation. |

Table: Table 29. Residual RL (hybrid) rerun: what each run means

**Summary over seeds.** Success is the mean ± standard deviation over training seeds; confidence intervals are over maps (percentile bootstrap).

| Weight | Method | Seeds | Success | Mean glide [deg] | J ratio vs rule [95% CI] | Success vs rule [points, 95% CI] | J ratio vs planner [95% CI] |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | Rule | - | 54.5% | 27.2 | 1 | - | - |
| 0 | Planner | - | 93.5% | 27.2 | - | - | 1 |
| 0 | Residual RL (hybrid) | 3 | 57.8% ± 0.6 | 26.6 | 0.981 [0.962, 1.002] | 3.3 [+0.7, +6.2] | 1.142 [1.119, 1.221] |
| 1 | Rule | - | 54.5% | 24.1 | 1 | - | - |
| 1 | Planner | - | 90.0% | 20.9 | - | - | 1 |
| 1 | Residual RL (hybrid) | 5 | 56.8% ± 0.4 | 23.9 | 0.987 [0.972, 1.001] | 2.3 [+0.2, +4.6] | 1.177 [1.153, 1.256] |
| 1 | Plain RL (PPO), not retrained | 5 | 70.8% ± 3.5 | 23.2 | 1.022 [0.972, 1.060] | 16.3 [+10.7, +22.5] | 1.203 [1.187, 1.283] |
| 4 | Rule | - | 54.5% | 23.1 | 1 | - | - |
| 4 | Planner | - | 89.0% | 19.4 | - | - | 1 |
| 4 | Residual RL (hybrid) | 3 | 56.8% ± 1.6 | 23.1 | 0.993 [0.979, 1.004] | 2.3 [-0.2, +4.8] | 1.233 [1.199, 1.366] |

Table: Table 30. Residual RL (hybrid) rerun: summary by weight, with the rule, the planner and plain RL (PPO)

**Pre-registered criteria (read from `results/i2_criteria.csv`).**

| Quantity | Value |
| :--- | :--- |
| Seeds at weight 0 / 1 / 4 | 3 / 5 / 3 |
| Hybrid glide at weight 0 / weight 4 [deg] | 26.6 / 23.1 |
| Glide gap between weights 0 and 4 [deg] (needs at least 3) | 3.58 (met) |
| Gap of the compensated rule alone [deg] | 4.09 |
| Part of the gap added by the learned correction [deg] (needs at least 1) | -0.51 (not met) |
| Learned shift of the glide at weights 0 / 1 / 4 [deg] | -0.55 / -0.20 / -0.05 |
| Main weight: J ratio vs rule [95% CI] (needs below 0.98) | 0.987 [0.972, 1.001] (not met) |
| Main weight: success vs rule [points, 95% CI] | 2.3 [+0.2, +4.6] |
| Glide learned (letter of the test) | NO |
| Glide learned (with the learned-correction requirement) | NO |
| Beats the planner at weight 0? (J ratio vs planner; success difference) | NO; 1.142 [1.119, 1.221]; -0.357 [-0.423, -0.295] |
| Beats the planner at weight 1? (J ratio vs planner; success difference) | NO; 1.177 [1.153, 1.256]; -0.332 [-0.397, -0.273] |
| Beats the planner at weight 4? (J ratio vs planner; success difference) | NO; 1.233 [1.199, 1.366]; -0.322 [-0.385, -0.263] |

Table: Table 31. Residual RL (hybrid) rerun: pre-registered glide-learned and planner tests

![Figure 11. Residual RL (hybrid) rerun: the result of every run, by seed. Data: `results/i2_per_run.csv`.](assets/fig_resid_rerun.png)

**What the rerun shows.** (1) The hybrid is consistently a little cheaper than the rule: the J ratio against the rule is 0.971 to 1.002 over the 11 runs (9 of 11 below 1) and the success difference is 0.5 to 4.0 points. At the main weight (five seeds) the J ratio is 0.987 (CI [0.972, 1.001]), a gain of about 1.3% whose interval just reaches 1. (2) The preliminary one-seed result of Section 5.10 (J ratio 0.970) was the lucky end of this spread; I keep it as preliminary. (3) **Glide learned: NO.** The glide gap between weights 0 and 4 is 3.6 degrees, but the compensated rule alone moves it by 4.1 degrees and the learned correction changes the gap by -0.5 degrees; the main-weight objective test (0.987, bar 0.98) is also not met. The weight dependence of the glide is the rule's. (4) **Beats the planner: NO** at any weight (J ratio 1.13 to 1.25 per run; success 32 to 36 points lower). (5) Against plain RL (PPO) at the main weight (five seeds, not retrained here) the hybrid reaches the goal less often (56.8% against 70.8%, 14 points lower) while the J ratio on maps both solve is 1.003 (CI [0.978, 1.048], no difference): the hybrid stays tied to the route of the rule, and that route is what fails on hard maps.

**What I did not do:** a residual on top of the planner, a per-step glide reward, and plain RL (PPO) retrained with the discount-consistency fix. The multi-objective method of Hayes et al. [15] stays unapplied because no weight-dependent glide was learned.

## Demonstrations

Videos cannot play inside a Word document, so the figures below show still frames from the animations. The animation files are in `results/figures/` and `HOWTOUSE.md` gives the command for each.

* **`demo_plain_rl_val10006`** (`deliverables/assets/demos/demo_plain_rl_val10006.mp4` / `.gif`): the buoyancy model with my best tuned **plain RL (PPO)** agent (`results/models/e_best_tune_std_s0.zip`) against the straight line and the energy-aware planner. Live command: `python deliverables/make_demo.py --kind plain --map 10006`.
* **`demo_residual_rl_val10006`** (`deliverables/assets/demos/demo_residual_rl_val10006.mp4` / `.gif`): the **residual RL (hybrid)** agent (`results/models/i2_res_r1_s0.zip`) against the compensated rule and the energy-aware planner. Live command: `python deliverables/make_demo.py --kind residual --map 10006`.
* **`demo_3way_val10006`**, **`demo_heldout_gyre_test100000`**, **`demo_rl_failure_val10000`** (in `deliverables/assets/demos/`): recorded earlier with my first (legacy) energy model and the small committed plain RL (PPO) model `results/models/main_s0.zip`; `python run_all.py` regenerates the originals in `results/figures/`, whose legends read "RL (PPO)", and the copies here read "plain RL (PPO)".

![Figure 12. Frames of `demo_residual_rl_val10006` (start, middle, end), residual RL (hybrid).](assets/frames/demo_residual_rl_val10006_montage.png)

![Figure 13. Frames of `demo_3way_val10006` (start, middle, end), legacy model. Red: straight line (captured by an eddy); orange: time-optimal planner; green: PPO.](assets/frames/demo_3way_val10006_montage.png)

![Figure 14. Frames of `demo_heldout_gyre_test100000` (start, middle, end), legacy model, held-out double gyre.](assets/frames/demo_heldout_gyre_test100000_montage.png)

![Figure 15. Frames of `demo_rl_failure_val10000` (start, middle, end), legacy model, a case where plain RL (PPO) fails.](assets/frames/demo_rl_failure_val10000_montage.png)

## Discussion

* **What is solid.** The simulator, the planner and the evaluation pipeline are tested (72 tests pass) and reproducible. A glide-angle trade-off exists in the buoyancy model and is exploited by the planner and by the local heuristic.
* **What the results say about plain RL (PPO).** With the same information as the planner, PPO as trained here does not beat the classical planner, in either energy model, with or without the two implemented papers' recipes. This is consistent with the original swimmer study [3], where RL with velocity sensing was 15 to 23% slower than a full-knowledge optimal-control solution on three example pairs, but the setups differ and the numbers are not directly comparable.
* **What the implemented papers did and did not do.** The observation study reproduced the direction of [3] (more flow information, more success) with much smaller steps. The PPO recipe of [4] together with the six tuning configurations improved the objective slightly over the untuned agent but left plain RL (PPO) statistically level with the straight line and the local heuristic on the objective.
* **What is not shown.** That plain RL (PPO) *cannot* learn the glide control. My small fixes did not work, and the one-glide-only diagnostic was worse than a one-line rule, but the closer look in Section 5.9 shows that at the main weight there is little to gain from the glide, so the unlearned glide explains only part of the gap to the planner; the larger part is route choice. Longer training, other algorithms and a CNN on the map were not tried.
* **What the hybrid showed.** Starting from the rule helps a little on the weighted cost (J ratio 0.987 (CI [0.972, 1.001]) at the main weight over five seeds; the one-seed 0.970 was the lucky end), but the improvement is small and does not change the ranking: the planner is still clearly better, the hybrid reaches the goal less often than plain RL (PPO) (56.8% against 70.8% at the main weight), and the glide dependence on the energy weight is the rule's, not learned.
* **Why the null result is still useful.** It shows that a global map, a richer action and published tuning advice did not close the gap, that a strong local heuristic is a necessary baseline, and that a pre-registered gate (glide learned?) prevented applying a multi-objective method to a policy that ignores one of its controls.

# Conclusion

I built a reproducible simulator of an underwater glider navigating synthetic currents, with a physics-informed buoyancy-pump energy model, four controller families and a pre-registered paired evaluation with bootstrap confidence intervals. The honest end result on the final fresh maps (500000 to 500199) is:

1. **Plain RL (PPO) reaches 67.5% ± 2.9 success** (best tuned configuration, 5 seeds), against **87.5% for the energy-aware planner** with the same information, 57.5% for the straight line and 54.5% for the current-compensated heuristic. Plain RL (PPO) beats the naive heading on success but not on the energy-weighted objective, where it is level with straight-line and the local heuristic, and the planner is clearly better (success 20.0 (CI -26.4 to -13.7) points, $J$ ratio 1.171 (CI 1.164 to 1.240)).
2. **Observation study (Gunnarson).** Flow-blind 56.3% ± 2.8, plus local current 60.8% ± 4.6, full observation 64.8% ± 2.3: the same direction as the original paper, but a small effect.
3. **The glide control was never learned.** The mean glide stayed near the action midpoint in every configuration and at every energy weight. My small fixes (six tuning configurations) did not move it, and the glide-learned criterion failed in both diagnostics. **I therefore did not apply the multi-objective method of Hayes et al.**; it is a next step, not part of this work. The closer look (Section 5.9) found no bug in the action path and shows why the effect is small: at the main weight a perfect glide is worth only about 1 to 3% of the objective, the planner's lead is mostly route choice, the learning signal for the glide is noise-dominated, and fixing the discount factor alone did not help.
4. A real time-energy trade-off exists for the planner and for the heuristic through the glide angle (planner: on the 82 common maps, weight ratio 0 gives 21.0 h and 206.9 kJ, ratio 4 gives 25.3 h and 157.8 kJ; paired ratios 0.84 for time and 1.32 for energy, ratio 0 over ratio 4), but not for plain RL (PPO).
5. **Follow-up: residual RL, a hybrid of the compensated rule and a learned correction** (Sections 5.10 and 5.11; 11 runs of 2M steps, five seeds at the main weight, fresh maps 800000 to 800199, evaluated once). The hybrid is consistently a little cheaper than the rule: at the main weight the J ratio is 0.987 (CI [0.972, 1.001]), and over all runs it is 0.971 to 1.002 (9 of 11 below 1), with success 2.3 points higher at the main weight. My earlier one-seed result (J ratio 0.970) was the lucky end of this spread and stays preliminary. The pre-registered glide-learned test is **not** met (glide learned: NO): the glide gap of 3.6 degrees between weights 0 and 4 is the rule's (4.1 degrees), and the learned correction changes it by -0.5 degrees. The hybrid does not beat the planner at any weight (J ratio 1.13 to 1.25; success 32 to 36 points lower), and at the main weight it reaches the goal less often than plain RL (PPO) (56.8% against 70.8%). I therefore do not claim that either kind of RL learned the glide control.
6. The earlier legacy-model results, with a weaker energy model, give the same ordering (Plain RL (PPO) above straight-line, below the planner).

## Limitations

1. **Two-dimensional, cycle-averaged model.** There is no dive-by-dive simulation; each 10-minute step uses cycle-averaged speed and power, so changing the glide angle mid-cycle is idealised, and the currents are depth-averaged.
2. **Synthetic currents.** Eddies, a jet and a double gyre, not ocean-model or forecast data.
3. **Partly assumed energy model.** Hotel load, pump share, net buoyancy and turning cost are assumed or only range-checked (Table 4); the trade-off weakens at high hotel loads.
4. **No real-glider validation** and no mission range in kilometres (no battery-capacity source was read).
5. **Statistics.** Intervals describe variation between maps; the residual studies used one seed (preliminary) and the planner and baselines are deterministic. The ordering of methods could change with more training seeds or longer training, which I did not test.
6. **Literature.** Only four papers were read in full; the rest only through abstracts, and several relevant papers are behind paywalls (listed in `docs/NEEDS_FROM_USER.md`).
7. **Scope of the negative result.** It concerns PPO as I trained it, with the observation and reward I designed; it does not show that no learning method can learn the glide.

## Future work

1. A residual on top of the planner, where the gap is route choice, and plain RL (PPO) retrained with the discount-consistency fix (the residual rerun already used more seeds and 2M steps).
2. A low-noise glide signal (a per-step glide reward as a labelled ablation) and judging the glide at the weights where it matters (0 and 4).
3. Longer training, or a convolutional network on the coarse current map.
4. The multi-objective method of Hayes et al. [15], only after a weight-dependent glide is really learned.
5. A forecast-error test [16]; the look-ahead idea of Zhang et al. [9] (I found the paper and its public code but did not read the full text and did not implement it).
6. Calibration against sea-trial data and a mission range from battery data.

## Acknowledgements and use of AI tools

*(This paragraph is editable; check your course's policy on AI tools and keep, change or remove it accordingly.)* I used AI assistants for writing code, automating the experiments and drafting parts of this report and the slides, always under my direction. I checked the results against the saved result files, and I take responsibility for the content of this report.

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

[15] Conor F. Hayes, Roxana Rădulescu, Eugenio Bargiacchi, Johan Källström, Matthew Macfarlane, Mathieu Reymond, Timothy Verstraeten, Luisa M. Zintgraf, Richard Dazeley, Fredrik Heintz, Enda Howley, Athirai A. Irissappane, Patrick Mannion, Ann Nowé, Gabriel Ramos, Marcello Restelli, Peter Vamplew, Diederik M. Roijers (2022). A practical guide to multi-objective reinforcement learning and planning. Autonomous Agents and Multi-Agent Systems 36(1). https://doi.org/10.1007/s10458-022-09552-y

[16] Marius Wiggert, Manan Doshi, Pierre F.J. Lermusiaux, Claire J. Tomlin (2022). Navigating Underactuated Agents by Hitchhiking Forecast Flows. IEEE CDC 2022, pp. 2417-2424. https://doi.org/10.1109/CDC51059.2022.9992375
