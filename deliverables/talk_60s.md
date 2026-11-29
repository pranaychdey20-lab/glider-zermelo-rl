# 60-second version

(About 150 words, roughly 60 seconds at a calm pace.)

An underwater glider moves at about a quarter of a metre per second, and ocean currents can be just as fast, so the route matters. I built a simulator with synthetic currents and a physics-based energy model, and compared four controllers on 200 fresh maps: a straight line, a local current-compensated heuristic, a classical Dijkstra planner, and a reinforcement-learning policy trained with PPO.

On the final fresh maps the planner, with the same information as the learner, reached 87.5% success. Tuned RL reached 67.5% ± 2.9, better than the straight line at 57.5%, but it used more energy and is level with the straight line on the weighted objective, while the planner is clearly better. RL never learned to control the glide angle, and the tuning ideas from Gunnarson and Mecanna did not change that, so I did not apply a multi-objective method.

So this is an honest negative result in a 2-D simulation with synthetic currents and a partly assumed energy model, with no real-glider validation. Next I would try longer training, residual RL on the planner, and only then the multi-objective method.
