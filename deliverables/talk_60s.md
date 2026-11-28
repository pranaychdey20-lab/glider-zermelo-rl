# 60-second version

(About 150 words, roughly 60 seconds at a calm pace.)

An underwater glider moves at about a quarter of a metre per second, and ocean currents can be just as fast, so the route matters. I built a simulator with synthetic currents and a physics-based energy model, and compared four controllers on 200 fresh maps: a straight line, a local current-compensated heuristic, a classical Dijkstra planner, and a reinforcement-learning policy trained with PPO.

The planner, with the same information as the learner, reached 90.0% success. RL reached 69.4%, better than the straight line at 63.0%, but it used more energy and lost to the planner on the weighted objective. The reason: RL never learned to control the glide angle; it stayed at the middle of the range.

So this is an honest negative result in a 2-D simulation with synthetic currents and a partly assumed energy model, with no real-glider validation. Next I would test the diagnosis and try residual RL on top of the planner.
