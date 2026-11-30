# Revised objective: buoyancy-pump energy model (draft for your review, 2026-11-28)

Status: a proposal. The simulator code belongs to the Stage 1 build, and the build spec says model changes need a note in `docs/ASSUMPTIONS.md`. I have changed no code.

## Why revise
The build found two problems (see `docs/HANDOFF.md`):
- The RL policy loses to the full-knowledge planner (80% vs 95% success), because it only sees a local patch of the current.
- There is no real time-versus-energy trade-off. Energy is hotel load times time plus a turn cost, so saving time saves energy and the Pareto curve is almost flat.

A real glider spends energy on the buoyancy pump and on hotel load, and the energy per kilometre depends on how it is flown (glide angle and speed). Adding that makes a genuine trade-off possible.

## New objective
Can a learned policy that controls both heading and glide setting (glide angle or buoyancy), under a physics-informed buoyancy-pump energy model, reach a goal faster and with less energy than straight-line steering and than energy-aware A*/Dijkstra planners that are allowed to optimise the same glide setting, in simulated eddying currents?

## What we measure
- Time-energy Pareto curve over several energy weights.
- Success rate, travel time, energy, on identical test maps, with several training seeds and bootstrap confidence intervals.
- Held-out double gyre; noisy or forecast-error currents; look-ahead or forecast information given to the policy and to the planner equally.

## What can and cannot be claimed
- Can say: "physics-informed buoyancy-pump energy model using parameters and relations from published glider papers, checked against figures those papers report."
- Cannot say: "validated against a real glider" or that the energy numbers are real. We have no sea-trial data of our own, and I have not confirmed any public dataset with battery or pump energy.

## Questions to answer from the papers (and where to look)
Paper numbers refer to `papers_table.md`.

| Question | Where to look | What to record |
|---|---|---|
| How is glider energy per profile built up (pump, hotel, sensors, communications)? | #9 Song et al. 2020 (energy consumption model); #6 Jing 2025 (single-profile gliding power model) | The equations, symbols, and parameter values |
| Which parameters matter most? | #9 | Its sensitivity ranking (glide angle, velocity, diving depth, drag coefficient, per the abstract) |
| How much energy does the pump need as depth (pressure) changes, and is energy regenerated when drawing oil? | #11 Asakawa et al. 2016 | Pump power versus pressure, efficiency, regeneration |
| What is the measured hotel power and battery capacity of a real glider? | #10 Song et al. 2021; #9 field trial; #2 net buoyancy and pitch | Watts, battery type and capacity, hours |
| How does forward speed depend on glide angle, buoyancy, and drag? | #1 Leonard & Graver; #2; #9; #12 Rudnick & Cole for the real 0.26 m/s | The speed-versus-angle relation and its limits |
| What do real dive cycles look like (time, distance per dive)? | #12 | Dive of 1000 m and back: 5.6 h, 5.3 km (from the abstract); check shallower dives |
| What turning cost applies? | Mahmoudian et al. 2010 and 2013 (in `glider_list_review.md`) | Steady-turn rate and cost |
| How do published planners define the energy objective and compare methods? | #6 Jing 2025; #23 Young 2026 | The metric (range-to-energy ratio) and baselines |

## Modelling choices to decide before coding
1. **Dive cycle:** a real dive takes hours, longer than our 10-minute step. Use average horizontal speed and average energy per dive cycle, as functions of glide angle and depth, instead of simulating each dive.
2. **Action space:** heading change plus a glide setting (glide angle or buoyancy). Define the allowed range from #9 and #1.
3. **Planner fairness:** give the energy-aware planner the same glide-setting choice and the same energy model.
4. **Sanity check:** compare the model's energy per kilometre and range against the numbers in #9 and #10, and say how close they are.
5. **Documentation:** record all assumptions and parameter sources in `docs/ASSUMPTIONS.md`.

## Risks
- The abstracts do not give equations or energy tables, so the first step is reading the full texts.
- The model describes particular prototype gliders; parameters differ between vehicles.
- A better energy model creates a trade-off but does not guarantee that RL wins. We report whichever happens.
