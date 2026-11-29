# 60-second version

(About 150 words, roughly 60 seconds at a calm pace.)

An underwater glider moves at about a quarter of a metre per second, and ocean currents can be just as fast, so the route matters. I built a simulator with synthetic currents and a physics-based energy model, and compared four controllers on 200 fresh maps: a straight line, a local current-compensated heuristic, a classical Dijkstra planner, and two kinds of reinforcement learning: plain RL (PPO), where the network outputs heading and glide itself and learns from scratch, and residual RL (hybrid), where the compensated rule proposes the action and a small learned correction is added.

On the final fresh maps the planner, with the same information as the learner, reached 87.5% success. My tuned plain RL (PPO) reached 67.5% ± 2.9, better than the straight line at 57.5%, but it uses more energy and is level with the straight line on the weighted objective. It never learned to control the glide angle; a closer look shows the glide is worth little at the main weight and the planner's lead is mostly route choice. I therefore did not apply a multi-objective method.

This is an honest negative result in a 2-D simulation with synthetic currents and a partly assumed energy model, with no real-glider validation. As a follow-up I tried residual RL, a hybrid of a rule and a learned correction: over 11 runs it beats the rule by about 1 to 2 percent on the weighted cost at the main weight, but still loses clearly to the planner and to plain RL on success, and the glide dependence on the energy weight comes from the rule, not from learning.
