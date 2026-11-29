"""Single source for the project objectives: used word for word by the report (Section 1.1) and by the slides."""

PROBLEM = ("An underwater glider moves at about 0.25 to 0.3 m/s. Ocean currents in the same region can be as fast as the glider itself, so where the glider is steered matters "
           "as much as how fast it flies, and its battery is limited, so the energy spent on the way matters too. This is a Zermelo-type navigation problem (shortest-time travel of a "
           "vehicle through a flow) with energy as a second objective.")

QUESTION = ("Can a learned policy that controls both the heading and the glide setting of an underwater glider, under a physics-informed buoyancy-pump energy model, reach a goal faster "
            "and with less energy than straight-line steering and than energy-aware classical planners that may choose the same glide setting, in simulated eddying currents?")

OBJECTIVES = [
    "Build a reproducible two-dimensional simulator of an underwater glider crossing divergence-free synthetic currents, with an energy model that I can check against published numbers.",
    "Replace my first, simple energy model by a physics-informed buoyancy-pump model in which the glide angle is a second action, so that a real time-energy trade-off exists.",
    "Implement four families of controllers in one environment: a straight line, a local current-compensated rule, an energy-aware Dijkstra planner with the same glide options, and learning controllers, plain RL (PPO) and residual RL (hybrid).",
    "Compare them on identical, held-out, paired maps with a pre-registered protocol, bootstrap confidence intervals and several training seeds, and report the results honestly, including negative ones.",
    "Apply published ideas (Leonard and Graver 2001, Gunnarson et al. 2021, Mecanna et al. 2025, Johannink et al. 2019) and test what each one changes.",
    "Diagnose why the learned policy does not use the glide control, and test a follow-up (residual RL, a hybrid of a rule and a learned correction).",
]

IN_SCOPE = ["A 2-D reduced model on a 50 km square, with synthetic currents (eddies, a meandering jet, and a held-out double gyre).",
            "A cycle-averaged buoyancy-pump energy model with a glide-angle action, with sourced and assumed parameters labelled.",
            "Comparison of controllers on paired held-out maps; everything reproducible on a CPU."]
OUT_SCOPE = ["Validation against a real glider or sea-trial data.", "Dive-by-dive 3-D simulation, ocean-model or forecast currents, and mission range in kilometres (no battery source was read).",
             "Methods I looked at but did not apply or implement: Hayes et al. 2022 (my own pre-registered test failed) and Zhang et al. 2025."]

EVAL_QUESTIONS = [
    "Does the learned policy beat the energy-aware planner when both have the same information?",
    "Does it beat the straight line and the local compensated rule on the weighted time-energy objective?",
    "Is there a genuine time-energy trade-off for each controller as the energy weight changes?",
    "Does observing more flow information help the learned policy (the observation study)?",
    "Do the published tuning ideas make the policy use the glide control?",
    "Does a hybrid (residual RL: a rule plus a learned correction) help?",
]


def objectives_md() -> str:
    L = ["**Problem statement.** " + PROBLEM, "", "**Research question.**", "", "> " + QUESTION, "", "**Project objectives.**", ""]
    L += [f"{i}. {t}" for i, t in enumerate(OBJECTIVES, 1)]
    L += ["", "**In scope.**", ""] + [f"* {t}" for t in IN_SCOPE]
    L += ["", "**Out of scope.**", ""] + [f"* {t}" for t in OUT_SCOPE]
    L += ["", "**Evaluation questions.**", ""] + [f"{i}. {t}" for i, t in enumerate(EVAL_QUESTIONS, 1)]
    return "\n".join(L)
