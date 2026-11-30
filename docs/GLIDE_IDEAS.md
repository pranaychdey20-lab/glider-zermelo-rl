# Why PPO ignores the glide control, and what to try next (glide diagnosis, 2026-11-29)

**Plain-language summary (for the student)**
1. No bug: the glide action reaches the physics correctly (linear map, no tanh, no stuck clipping), and the policy keeps exploring the glide (its noise never collapses).
2. At the main weight (time = energy), there is almost nothing to learn from the glide. Picking the glide perfectly is worth only about 1-3% of the objective, and the planner's lead over RL comes from its ROUTE, not its glide.
3. The learning signal for the glide is far too noisy: one reliable gradient sign needs about 200,000-500,000 steps, and PPO updates on 2,048.
4. PPO also optimises a discounted return (gamma = 0.99, horizon ~100 steps, episodes 150-400 steps). With that discount, the best glide at weight 1 is the fastest glide (27 deg), not the nominal (20.7 deg), so training and evaluation point in different directions.
5. Proof-of-concept: fixing the discount alone (gamma 0.999) did NOT make RL use the glide (glide moved 0.18 deg between weights 0 and 4; it needed 3). Recommendation: give the glide a low-noise signal (residual RL on the compensated rule first, a per-step glide cost from the energy model as a labelled ablation). Then judge glide learning at weights 0 and 4, where it matters.

Evidence = numbers from files produced in this track (`results/h_*.csv`, scripts `scripts/diagnostics/h_*.py`), all on validation maps 10000-10099 or analytic. No test seed was used. **Hypothesis** marks claims not tested here.

---

## 1. Diagnosis

### 1.1 Action path: no bug found (evidence: code reading + `results/h_action_map.csv`)
- Policy output: SB3 `MlpPolicy` gives a diagonal Gaussian with no tanh squashing. PPO clips the SAMPLED action to [-1, 1] before `env.step`. The log-probability (and so the gradient) uses the unclipped sample, so clipping does not zero the gradient.
- `env.step`: `last_glide_action = clip(gain * a[1], -1, 1)`, then `GlideModel.action_to_gamma` maps it linearly onto [18.87, 27.19] deg. `dynamics.step` uses `speed_power(gamma)` for both the horizontal speed (0.243-0.297 m/s) and the power (P/P_nom 0.83-1.31). Both are monotone and smooth across the whole range (`h_action_map.csv`).
- VecNormalize normalises observations only (`norm_reward=False`). It does not touch actions or rewards.
- **One design issue (not a bug).** Action 0 is the range midpoint, 23.03 deg. The nominal glide (20.67 deg) is at action -0.567. An untrained policy therefore starts 2.4 deg steeper than nominal. "Stuck at 23 deg" is exactly "never moved from initialisation".
- Minor, baselines only: the compensated rule falls back to the steepest glide when the cross-current is too strong at the chosen glide. So "compensated at fixed 18.87 deg" actually averages 21.7 deg (`h_fixed_glide_summary.csv`).

### 1.2 Is there anything to learn? (evidence: `results/h_stillwater.csv`, `results/h_fixed_glide_summary.csv`)
Still water, cost per km J(glide) relative to the nominal glide (undiscounted):

| w_energy | best glide | J at 23.0 deg (RL) / J at best |
|---|---|---|
| 0 | 27.2 deg | 1.073 |
| 0.25 | 27.2 deg | 1.020 |
| **1 (main)** | **20.7 deg (= nominal)** | **1.009** |
| 4 | 18.9 deg | 1.081 |
| 16 | 18.9 deg | 1.121 |

At weight 1 the J curve is flat: every glide from 18.9 to 23 deg is within 0.9% of the best. At weights 0 and 4 the midpoint costs 7-8%.

On real maps (100 validation maps), with heading fixed by the rule and the glide fixed:

| method, w=1 | success | return | J vs same method with free glide (maps both solve) |
|---|---|---|---|
| compensated, free glide choice | 0.60 | 0.90 | 1 |
| compensated, fixed 23.03 deg | 0.57 | 0.51 | 1.025 |
| compensated, fixed 27.19 deg | 0.60 | 0.82 | 1.044 |
| compensated, best fixed glide per map (oracle) | 0.60 | 0.98 | - |
| planner (coarse map), free glide | 0.88 | 6.03 | 1 |
| planner, fixed 23.03 deg | **0.92** | **6.57** | 1.025 |
| planner, fixed 20.67 deg | 0.87 | 5.88 | 1.019 |

- At w = 1, the glide choice is worth about 2.5% of J on maps both solve. The return spread across fixed glides (0.2-0.8) comes mainly from success: steeper means faster, which means fewer timeouts.
- **The planner's lead over RL is route choice, not glide.** The planner flying RL's 23-deg glide is BETTER on the training objective (return 6.57 vs 6.03, success 92% vs 88%) than the planner with free glide. RL's validation return is about 2.9-3.1 (`e_val_configs.csv`). So a perfect glide would close at most a few percent of a gap that is mostly 20 points of success.
- At w = 4: planner free glide uses 19.5 deg. Planner fixed at 23 deg: J ratio 1.083, but return 3.17 vs 2.51 because success is higher. So even at w = 4, with the coarse map, a fast glide buys robustness that the return values above the energy saving.
- **Answer to "is there anything to learn at weight 1?"** Very little for J (1-3%). A little for success (steeper glide in strong currents; this is what the compensated rule's free choice exploits). That is a learnable but state-dependent and rare signal.

### 1.3 The objective PPO optimises is not the one we evaluate (evidence: `results/h_discount.csv`)
- PPO maximises the discounted return with gamma = 0.99: effective horizon 100 steps (16.7 h).
- Episodes are 150-400 steps: about 37 h for the compensated rule (`h_fixed_glide_summary.csv`) and 250 steps in the `split` training runs.
- The progress shaping is k (d_prev - d_now)/d0 without the gamma factor, so it is not potential-based under discounting. It pays for early progress.
- The goal bonus is discounted to 5 x 0.99^N (0.08-1.1).
- Straight still-water trip (d0 = 27.5 km), analytic:

| w_energy | best glide, undiscounted (J, val selection) | best glide, gamma = 0.99 (what PPO climbs) | return range over glides, undiscounted / discounted |
|---|---|---|---|
| 0 | 27.2 | 27.2 | 0.19 / 0.64 |
| **1** | **20.7** | **27.2** | 0.11 / 0.43 |
| 4 | 18.9 | 20.9 | 0.96 / 0.21 |

- At w = 1 the PPO gradient points toward the fastest glide. Checkpoint selection (undiscounted validation return) prefers the nominal glide. 23 deg sits between the two.
- At w = 4 the discount shrinks the glide signal by a factor of 4.6 (0.96 → 0.21). The trade-off the planner shows (27 → 19.4 deg) becomes 27 → 21 deg in PPO's objective.
- On the maps, the discounted return of compensated-fixed-27.19 (1.025) beats free choice (0.910) at w = 1, while the undiscounted return reverses that (0.82 vs 0.90). Same mismatch.
- Hypothesis: the mismatch is a cause, but cannot be the whole story. At w = 0 both objectives agree on 27.2 deg, and `split` at w = 0 still stayed at 24.0 deg (`e_glide_criterion.csv`).

### 1.4 The glide gradient is noise-dominated (evidence: `results/h_glide_snr.csv`)
- Setup: split mode (heading = compensated rule), glide action = 0 + 0.5 ε per step (like PPO's Gaussian), 50 maps x 8 episodes.
- Baseline: mean return-to-go over the 8 episodes on the same map at the same step. This is stronger than a learned critic.
- Policy-gradient samples for the glide mean (86,600 steps per row):

| w_energy | gamma | t-statistic | steps for one 2-sigma sign-correct gradient |
|---|---|---|---|
| 1 | 0.99 | 0.99 | 356,000 |
| 1 | 1.0 | 1.35 | 189,000 |
| 4 | 0.99 | -0.03 | ~4 x 10^8 (no signal) |
| 4 | 1.0 | 0.84 | 497,000 |

- PPO estimates each update from 2,048 steps (8 envs x 256), so per update the t-statistic is about 0.1-0.2. With target_kl 0.02 and LR decay, the many noisy updates average to roughly no movement.
- The noise comes from the return-to-go: the outcome (+5 goal / -5 timeout or wall) and the future steps' noise swamp the per-step glide effect (energy term difference about 0.003 per step). The glide's credit is not lost to the heading term specifically. It is lost to everything that happens later in a 150-400-step episode.
- This also explains `discrete` (13 x 5): a categorical head faces the same credit-assignment noise. Discretising changes the parametrisation, not the signal. Its 5 glide levels start uniform, with mean 23.0 deg, exactly the reported value.
- It also explains `split` doing worse than the compensated rule. The rule picks the glide from an exact local cost. PPO starts at a constant 23 deg and its noisy gradient does not find the state-dependent choice within 2M steps.

### 1.5 Exploration is not the bottleneck (evidence: `results/h_policy_std.csv`, `results/h_train_std.csv`)
- The glide-dimension std stays at or above the heading-dimension std in every saved model. Final std on the glide dimension: 0.15-1.08 action units, which is 0.6-4.5 deg. In the reference runs, the mean std over both dimensions decays 1.0 → 0.81 (200k) → 0.47 (1M) → 0.34 (2M).
- The policy explores the glide. It just gets no usable gradient. Entropy bonuses or a larger glide std would add noise, not signal (the `ent` and `std` configs in observation study agree).

### 1.6 Observation (evidence: code reading)
- The local rule's glide choice needs: the local current (along/across the goal direction, divided by V), the direction to the goal, and the glide model. The first two are in every observation variant except `goal`. Remaining distance, elapsed time, energy used and last glide are also observed.
- Missing: the energy weight (constant per run, so harmless now; needed for Hayes-style conditioning) and the speed ratio |c|/v_h(glide). The network can compute that ratio from the current.
- Hypothesis: the observation is not the bottleneck for the glide. Gunnarson-style variants (`e_glide.csv`) all sit at 21.5-24.5 deg.

### 1.7 Summary of causes, ranked by strength of evidence
1. **There is little to gain at w = 1** (1-3% J). Evidence 1.2. Partly a property of the model: the nominal glide happens to be the still-water optimum at w = 1, because E_scale = P_nom x T_scale.
2. **Signal-to-noise:** a few hundred thousand steps per reliable glide gradient. Evidence 1.4.
3. **Discount mismatch** (gamma = 0.99 vs 150-400-step episodes, undiscounted shaping): it moves PPO's optimum and shrinks the w = 4 signal by 4.6x. Evidence 1.3 (analytic + rollouts). Its causal role was tested by the PoC (section 3): fixing gamma alone did not help, so it is NOT sufficient.
4. Not supported: an action-path bug, exploration collapse, missing observations.

---

## 2. Ranked ways to make RL learn the glide

Costs are wall-clock on this 4-core container (2M PPO steps ≈ 17-25 min per run, 4 runs in parallel). Criteria are written so they can be pre-registered on validation maps 10000-10099 and then tested once on a fresh split.

| # | Change | Why it should work (from the diagnosis) | Cost | Risk | Pre-registrable success criterion |
|---|---|---|---|---|---|
| 1 | **Residual RL on the compensated rule** (Johannink 2019). Action = rule's (heading, glide) + a learned residual; residual output initialised at 0; glide residual allowed ±4 deg. Optional: BC warm start of the full policy on the rule/planner instead. | Starts at the rule's state-dependent glide (already better than PPO, `e_paired.csv`). The policy only has to learn corrections, so the gradient problem (1.4) starts from a good point instead of a constant 23 deg. The planner-residual version also targets the real gap, route choice (1.2). | 2-3 h code + 1 h training (3 seeds x 2M) | Medium: may just reproduce the rule (residual stays at 0). Residual on the planner needs the planner inside the env (0.3 s per plan, fine). | Validation: (i) J ratio vs compensated ≤ 0.98 (paired, maps both solve, 3 seeds) and success not lower; (ii) glide(w=0) - glide(w=4) ≥ 3 deg (seed 0 at each weight). |
| 2 | **Low-variance glide credit: per-step glide-only reward term.** Add r_glide = -c x [cost-per-metre-of-ground-progress at the chosen glide - the minimum over glides], from the local current and the energy model (the compensated rule's local cost), using the same weights. Alternative: a separate glide critic / reward decomposition (time+energy vs progress+terminal heads). | Makes the glide's consequence immediate, so the return-to-go noise (outcome ±5, future steps) no longer hides it. SNR rises from ~0.1 per update to roughly the per-step effect. | 1-2 h code + 1 h training | Medium-high: biases the policy toward the local rule's (myopic) glide, so it cannot learn route-dependent glide choices. It is reward engineering, so report with and without it. Not potential-based, so it changes the optimum. | Same as #1, plus: the glide within an episode correlates with the local cross-current (Spearman ρ > 0.3 on validation steps). |
| 3 | **Fix the objective mismatch (PoC: gamma alone NOT sufficient, section 3): gamma = 0.999 (horizon 1000 > 400 steps) and gamma-correct potential shaping** r = k (gamma Φ(s') − Φ(s)), with Φ = −d/d0. | Removes the gamma = 0.99 pull toward 27 deg at w = 1 and the 4.6x shrinkage at w = 4 (1.3). PPO then optimises the quantity checkpoint selection and evaluation use. | 0.5 h code (shaping) + 1 h training. PoC below (gamma only) | Medium: gamma = 0.999 raises return variance, so the SNR in 1.4 gets worse (t = 1.35 at gamma = 1 needs 189k steps). Probably only useful together with #1/#2. | PoC criterion (section 3); then the same as #1 (ii). |
| 4 | **Train and report at a weight where the glide matters + curriculum.** Start at w = 4 (and w = 0), then anneal to w = 1, or train a weight-conditioned policy with w in the observation (gateway to Hayes 2022). | At w = 1 the glide is worth ≤ 3% J (1.2): an honest, nearly flat objective. At w = 0/4 it is worth 7-8% still-water and the planner moves 8 deg. | 0.5 h code + 1-2 h training | Low technically. The scientific risk is that the headline weight 1 stays flat; that is a result, not a failure. | Glide(w=0) − glide(w=4) ≥ 3 deg AND monotone in w over {0, 1, 4}. |
| 5 | **Centre the glide action on the nominal glide** (action 0 → 20.67 deg, e.g. asymmetric or piecewise-linear map), or start the policy bias at the per-weight still-water optimum. | The policy never moves from its initialisation (1.1). If it starts at the right still-water glide, a policy that ignores the state is already close to optimal at w = 1. | 0.5 h + 1 h training | Low. It is a prior, not learning: report it as such. Does not create the trade-off by itself. | Validation J ratio vs reference ≤ 0.99 with the glide within 1 deg of the still-water optimum at w ∈ {0, 1, 4}. |
| 6 | **Lower-dimensional glide parametrisation:** one glide per episode (or per 36 steps) chosen by a separate head, i.e. a bandit-style glide schedule. | Aggregates ~150 steps of effect into one decision. The noise per decision is the episode's outcome, but there are only a few decisions to learn. | 2 h code + 1 h training | Medium: loses state dependence (strong-current boosts); SNR is still limited by the ±5 outcome noise. | As #4. |
| 7 | Larger glide range (pitch limits beyond 6-20 deg). | Bigger J differences make a bigger signal. | 0.2 h + 1 h | High realism risk: the range is SOURCED (Yang 2022); above ~35 deg v_h falls again anyway. Not recommended except as a sensitivity check. | As #4. |
| 8 | Entropy bonus / std on the glide dimension. | Not supported: exploration did not collapse (1.5), and the `ent` and `std` configs did not move the glide. | 0.2 h | Adds noise. | - |
| 9 | Observation additions (|c|/v_h at each glide, w_energy). | Mostly not supported (1.6). w_energy is needed for #4/Hayes. | 0.5 h | Low | - |
| 10 | More discrete levels / discrete glide only. | Explained failure (1.4): same credit-assignment noise, uniform start = 23 deg. Not recommended alone. | - | - | - |

**What to do (recommendation).**
- Do #1 first (residual on the compensated rule; it is the cheapest way to get both a sensible glide and a route-learning signal). Add #3 (gamma 0.999 + gamma-correct shaping) because it is free and aligns training with evaluation, even though the PoC shows it is not enough on its own. Evaluate at w ∈ {0, 1, 4} (#4).
- Use #2 only as a labelled ablation.
- State in the report that at w = 1 the glide is worth only 1-3% of J under this energy model. The RL-vs-planner gap (20 success points) is a route problem, which residual-on-planner or a map-reading architecture (CNN on the 11 x 11 map) addresses, not a glide problem.

---

## 3. Proof-of-concept (pre-registered in `docs/GLIDE_IDEAS_PREREG.md`, 07:41 UTC, before training)
Runs: `split` mode (RL sets only the glide; heading = compensated rule), seed 0, 1M steps, w_energy 0 and 4, gamma 0.99 (control) vs 0.999 (treatment). Each run took 14 min. Evaluation: validation maps 10000-10099, deterministic, `val_model.zip` (`results/h_poc_val.csv`).

| arm | glide w=0 | glide w=4 | difference | criterion (>= 3 deg) | success w=0 / w=4 |
|---|---|---|---|---|---|
| gamma 0.99 (control) | 22.97 | 23.38 | 0.41 deg | fail | 0.53 / 0.55 |
| gamma 0.999 (treatment) | 23.19 | 23.38 | 0.18 deg | **fail** | 0.53 / 0.54 |

- **Result:** both arms fail. Fixing the discount alone does NOT make PPO use the glide (1 seed, 1M steps). The discount mismatch (1.3) is real for the objective but not sufficient to explain the failure.
- The strongest single number: at w = 0 a CONSTANT 27.19-deg glide with the same heading rule reaches validation return 2.75 (`h_fixed_glide_summary.csv`), while PPO reaches 1.60 (gamma 0.99) and 1.60 (gamma 0.999). PPO does not even find a constant offset worth +1.1 return.
- That points to the gradient noise of 1.4 as the main bottleneck. The return-to-go noise means the glide-mean gradient never resolves its sign.
- This moves ideas #1 and #2 (which attack the noise directly) further ahead of #3. It also suggests a cheaper first check of #6: a single learned glide bias per episode.

---

## What I did NOT do
- No test seeds touched (100000-, 200000-, 400000-, 500000-, 600000- ranges): everything is on validation maps 10000-10099 or analytic.
- Ideas #1, #2 and #4-#7 were not implemented. Only #3 (gamma alone, without the shaping fix) was tested, with 1 seed at 1M steps.
- The SNR estimate uses split mode, at the 23-deg starting point only, with a Monte-Carlo baseline rather than PPO's learned critic (GAE with lambda = 0.95 would lower the variance somewhat).
- No re-evaluation of the Energy-model redesign and observation study models. No changes to src/ (all new code is in `scripts/diagnostics/h_*.py`).
- Files: `results/h_action_map.csv`, `h_stillwater.csv`, `h_discount.csv`, `h_policy_std.csv`, `h_train_std.csv`, `h_fixed_glide_episodes.csv`, `h_fixed_glide_summary.csv`, `h_glide_snr.csv`, `h_poc_val.csv`. Training runs `results/runs/h_poc_split_*` (model zips git-ignored).
