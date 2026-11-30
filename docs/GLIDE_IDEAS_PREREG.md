# Glide diagnosis proof-of-concept: pre-registration (written 2026-11-29 07:41 UTC, before the runs were trained)

Hypothesis (from the glide diagnosis diagnosis, scripts/diagnostics/h_discount.py): PPO's discount gamma = 0.99 makes the
objective PPO maximises differ from the undiscounted return / J we evaluate (episodes are 150-400 steps,
horizon 1/(1-gamma) = 100 steps), and it shrinks the glide-dependent part of the return at high energy weight.

Runs: `env.action_mode=split` (RL controls only the glide; heading = compensated crab heading),
energy weights w_energy/w_time = 0 and 4, train seed 0, 1M PPO steps each (half the observation study budget),
otherwise the Energy-model redesign and observation study buoyancy config. Two arms: gamma = 0.99 (control) and gamma = 0.999 (treatment);
4 runs. Checkpoint selection on validation maps 10000-10099 as usual. No test seed is touched.

Success criterion (same as observation study criterion (i), on validation maps 10000-10099, val_model.zip):
treatment |mean glide(w=0) - mean glide(w=4)| >= 3 deg. Reported alongside: the same for the control arm, success,
return. If the treatment passes and the control does not, the discount mismatch is supported as a cause; if
both fail, the discount is not sufficient (signal-to-noise / optimisation remains the bottleneck).
One seed only: a pass is a proof of concept, not a result.
