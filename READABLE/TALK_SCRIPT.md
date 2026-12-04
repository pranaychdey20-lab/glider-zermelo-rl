# Talk script: about 2 minutes, in two parts

Spoken text, about 300 words in total (roughly 150 per part at a calm pace). Part 1 explains the **report**; Part 2 explains the **presentation and the live demo**. Both files are in `University files/`. Words in *[brackets]* are actions, not speech. Every number comes from `results/` (see `LEARN_THE_PROJECT.md`, section 12).

---

## Part 1: The report (about 1 minute)

*[Hold up or open `University files/Technical_Report.pdf`.]*

"My project is about steering an underwater glider through ocean currents. A glider moves at only about a quarter of a metre per second, and currents can be just as fast, so the route matters, and its battery is limited, so energy matters too.

The report follows the seven required sections. Section 1 states the objective and reviews the literature: four papers whose ideas I implemented, on glider physics, observation design, training PPO, and residual learning. Section 2 is the mathematical model: currents from a stream function, the glider's motion, and a buoyancy-pump energy model in which a steeper glide is faster but costs more energy per kilometre. Section 3 describes five controllers, from a straight line to a planner and two kinds of reinforcement learning. Section 4 is the method: fresh test maps used once, a protocol fixed in advance, and confidence intervals. Section 5 gives the results, Section 6 the conclusions and limits, Section 7 the references.

The headline: with the same information, the classical planner wins clearly, 87.5 percent success against 67.5 for plain RL, and neither kind of RL learned to control the glide angle."

---

## Part 2: The presentation and demo (about 1 minute)

*[Open `University files/Presentation.pptx`; go to the results slide, then play the demo.]*

"The slides walk through the same story in thirteen slides: the problem, the papers, the model, the controllers, the protocol, the results, and one slide on why the glide was not learned.

*[Play `deliverables/assets/demos/demo_plain_rl_val10006.mp4`, or run `python deliverables/make_demo.py --kind plain --map 10006`.]*

Here is one validation map. Blue shading is current speed. Red is the straight line: it is caught by an eddy. Purple is the energy-aware planner, which routes around it. Green is plain RL, which learned to use the currents for steering but not as well as the planner.

*[Back to the results slide.]*

The key figure: the planner beats plain RL by twenty points of success and is about seventeen percent cheaper. The residual hybrid, a rule plus a learned correction, is only about one percent cheaper than the rule it starts from. The last slides cover a small MATLAB cross-check, run in Octave, and the limits: this is a 2-D simulation, not validated on a real glider."

---

### If time is short (30-second fallback)

"I built a glider simulator with synthetic currents and a physics-based energy model, and compared a straight line, a local rule, a planner and two kinds of RL on fresh maps. The planner wins: 87.5 percent against 67.5 for plain RL. RL never learned to use the glide angle, and a rule-plus-RL hybrid gains only about one percent over the rule. It is an honest negative result in simulation."
