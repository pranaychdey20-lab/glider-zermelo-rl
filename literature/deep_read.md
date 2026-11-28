# Deep-read kit (use for whichever 3 papers you choose)

Pick your 3 from `suggestion.md` after reading the 20 abstracts. This file is generic on purpose: it gives a reading routine, a question bank you can adapt to any paper, a slide-link template, and a glossary. I have not written paper-specific answers, because the point of the deep read is that you read the paper.

## Reading routine (about 2-3 hours per paper)
1. **Pass 1 (15 min):** title, abstract, figures and captions, conclusion. Write one sentence: "This paper shows that ...".
2. **Pass 2 (60 min):** read everything except proofs. Fill the table below as you go.
3. **Pass 3 (45 min):** pick one figure or table and check you can explain every axis and symbol. Note one thing you disagree with or find missing.
4. **Write-up (30 min):** half a page: problem, method, result, limitation, link to your project.

| Fill in while reading | Your notes |
|---|---|
| Vehicle/agent and speed relative to the flow | |
| Flow(s) used and whether time-varying | |
| What the agent observes | |
| Action space | |
| Objective / reward (is there energy?) | |
| Algorithm and training budget | |
| Baselines compared | |
| How results are measured (seeds, test set, statistics) | |
| Headline numbers (page/table where found) | |
| Stated limitations; limitations you see | |

## Question bank (choose 5 per paper)
- What exactly is the problem, and what is held fixed (speed, flow, start/target)?
- What does the agent or planner know that the other does not (full flow vs local flow)?
- How is "optimal" defined, and how is the optimal baseline computed?
- What is the evidence that the method works, and could a simpler baseline do as well?
- How many independent runs or maps, and are results on data not used for tuning?
- What would break if the flow were different from the training flow?
- Which assumption is most unrealistic for a real glider?
- What would you change to add an energy term or a held-out flow?
- Which figure would you reuse on your slide, and why?

## How a deep-read paper connects to a slide (template)
- **Slide title:** one claim, e.g. "Local current sensing is enough to approach planner performance".
- **Left:** the paper's key figure or table (cite it, redraw if possible).
- **Right:** how your project is the same or different (vehicle, flow, objective, evaluation).
- **Footer:** full citation with the link from `papers_table.md`.

## Glossary
| Term | Plain explanation |
|---|---|
| Underwater glider | Winged robot with no propeller; changes buoyancy to rise and sink, wings turn that into slow forward motion. Very energy-efficient and slow compared with ocean currents. |
| Ocean current field | A map of water velocity (u east-west, v north-south) over space and time. |
| Ground velocity | Velocity over the sea floor = vehicle velocity through the water + current. |
| Zermelo problem | Fixed speed relative to the fluid, known flow: choose the heading over time to arrive as fast as possible. |
| Stream function ψ | One scalar map from which the current is derived (u = ∂ψ/∂y, v = -∂ψ/∂x); automatically divergence-free; flow follows the contour lines. |
| Divergence-free | Water is neither created nor destroyed locally: ∂u/∂x + ∂v/∂y = 0. |
| Eddy | A rotating patch of water, clockwise or anticlockwise. |
| Double gyre | Textbook flow with two counter-rotating cells and a time-varying dividing line; a standard test field. |
| FTLE / LCS | Finite-time Lyapunov exponent measures how fast nearby particles separate; its ridges (Lagrangian coherent structures) mark transport barriers. |
| Hotel load | Power the vehicle draws just to stay operational, regardless of motion. |
| A*, Dijkstra | Graph searches that find the cheapest path over a grid of nodes; the cost can be time or energy computed from the current. |
| MDP | Mathematical model of sequential decisions: states, actions, transitions, rewards. |
| Policy | Rule that maps what the agent observes to an action. |
| Observation / partial observability | What the agent can see; here a local patch of the current, not the whole map. |
| Reward shaping | Extra reward hints to speed learning; potential-based shaping (Ng, Harada & Russell 1999) does not change the optimal policy. |
| PPO | Policy-gradient method that takes several small, clipped update steps on each batch of experience. |
| Actor-critic | Two networks: one picks actions, one estimates value. |
| Gymnasium / Stable-Baselines3 | Standard environment API / library of ready-made RL algorithms. |
| Training seed | Random seed of one training run; different seeds give different agents, so report several. |
| Paired comparison | All methods run on the same test maps, so differences come from the method, not the map. |
| Bootstrap confidence interval | Resample results many times to estimate the uncertainty of an average. |
| Pareto front | The set of results where improving time would worsen energy and vice versa. |
| Ablation | Remove one component and retrain to see how much it mattered. |
| Held-out test | Evaluate on flows or maps never seen in training or tuning. |
