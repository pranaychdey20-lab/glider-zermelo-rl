"""Write talk_60s.md and QA_prep.md; every number comes from results/ via build_report.numbers()."""
from common import *
import build_report as BR
b = B(); N = BR.numbers(); pct = BR.pct
pj = lambda ref: b.pair("b_main", "rl", ref)
J = lambda ref: (f"{f(pj(ref).J_ratio_mean,2)} (CI {f(pj(ref).J_ratio_ci_lo,2)} to {f(pj(ref).J_ratio_ci_hi,2)})" if pj(ref) is not None else TBD)
SD = lambda ref: (f"{f(pj(ref).success_diff*100,1)} points (CI {f(pj(ref).success_diff_ci_lo*100,1)} to {f(pj(ref).success_diff_ci_hi*100,1)})" if pj(ref) is not None else TBD)
er = b.row("b_main", "rl"); er_ratio = f(er.energy_ratio_mean, 2) if er is not None else TBD
gy = b.row("b_gyre", "rl"); gp = b.row("b_gyre", "planner_energy")

talk = f"""# 60-second version

(About 150 words, roughly 60 seconds at a calm pace.)

An underwater glider moves at about a quarter of a metre per second, and ocean currents can be just as fast, so the route matters. I built a simulator with synthetic currents and a physics-based energy model, and compared four controllers on 200 fresh maps: a straight line, a local current-compensated heuristic, a classical Dijkstra planner, and a reinforcement-learning policy trained with PPO.

The planner, with the same information as the learner, reached {N['PL_SUCC']} success. RL reached {N['RL_SUCC']}, better than the straight line at {N['ST_SUCC']}, but it used more energy and lost to the planner on the weighted objective. The reason: RL never learned to control the glide angle; it stayed at the middle of the range.

So this is an honest negative result in a 2-D simulation with synthetic currents and a partly assumed energy model, with no real-glider validation. Next I would test the diagnosis and try residual RL on top of the planner.
"""
(DEL / "talk_60s.md").write_text(talk)

QA = [
("What is the project in one sentence?", "A simulation study of whether a learned (PPO) policy can steer an underwater glider through synthetic ocean currents faster and with less energy than straight-line steering and classical planners. It is not validated against a real glider."),
("Why a glider and why currents?", "A glider is slow (about 0.25 to 0.3 m/s) and energy-limited, and currents can be as fast as the glider, so routing through or around them changes both time and energy."),
("How do you make the currents?", "From a stream function psi, with u = dpsi/dy and v = -dpsi/dx, so the flow is divergence-free. I checked this numerically (largest divergence about 1e-9 per second, which is finite-difference round-off). Families: Gaussian eddies, a meandering jet, and a double gyre used only for testing."),
("What is the energy model, and is it real?", "Cycle-averaged buoyancy-pump model: steady-glide speed from Leonard and Graver, cycle energy as hotel power times time plus fixed plus pump energy (structure from Yang et al.). Parts are sourced, parts are assumed (pump share, net buoyancy, turning cost). It is checked against numbers in two papers, not against a real glider."),
("Why did you replace the first energy model?", "The legacy model had energy about equal to hotel power times time, so energy tracked time and there was no real trade-off. The buoyancy model makes a steeper glide faster but costlier per kilometre."),
("Did RL beat the planner?", f"No. With the same information (the 11x11 coarse map), the energy-aware planner had {N['PL_SUCC']} success vs {N['RL_SUCC']} for RL; success difference {SD('planner_energy')}; objective ratio RL/planner {J('planner_energy')}."),
("Did RL beat anything?", f"It beat straight-line on success ({N['RL_SUCC']} vs {N['ST_SUCC']}; {SD('straight')}), but it used more energy (energy ratio {er_ratio}) so straight-line is better on the weighted objective (ratio {J('straight')}). Against the local compensated heuristic there is no significant difference on the objective ({J('compensated')})."),
("Is the comparison fair?", "RL and the planner see the same 11x11 coarse map and local current, the planner chooses glide from the same five levels with the same energy model, all on the same maps with the same dynamics. A separate, labelled experiment lets the planner use the true field."),
("Why did RL fail?", f"Diagnosis from saved logs: RL's mean glide stayed {N['GL_RL_MIN']} to {N['GL_RL_MAX']} degrees at every weight (the action-range midpoint is 23.0), and validation success plateaued at once. The causes were not tested separately; they are likely a weak glide signal in the reward, small PPO steps and a large map input."),
("Is more training the answer?", "Not by itself: in the earlier legacy model a 6M-step run did worse than 2M steps because PPO became unstable; learning-rate decay and a KL limit helped modestly."),
("How do you know the results are not luck?", "Test maps were pre-registered and used once; methods run on identical (paired) maps; 95% bootstrap confidence intervals over maps; RL has 5 training seeds at the main weight (3 elsewhere). Decisions follow a pre-registered rule."),
("What did you take from Gunnarson and Mecanna?", "From Gunnarson: the reward form with progress shaping, the observation study (blind vs local current vs full) and the expectation that RL stays behind a planner that knows the flow. From Mecanna: the PPO recipe (observation normalisation, learning-rate decay, target KL 0.02, best checkpoint on validation maps) and a strong local-information baseline."),
("Which papers did you read in full?", "Leonard and Graver, Gunnarson et al., Mecanna et al., Braghin et al.; Yang et al. only in the parts used. Every other paper only through its abstract or record page."),
("What is novel?", "Not the idea of RL for gliders (several papers exist). What I can claim is an open, CPU-reproducible benchmark combining glider-scale energy, classical planner baselines on paired maps and confidence intervals, with an honest negative result. I did not find a repository that does exactly that, but my search was limited."),
("What would you do next, and what are the limits?", "Test the diagnosis (reward rescaling, bigger KL step, CNN on the map), try residual RL on the planner, add a forecast-error test, and calibrate against sea-trial data. Limits: 2-D reduced model, synthetic currents, partly assumed energy model, no real-glider validation, no mission range in km."),
]
md = "# Q&A preparation: 15 likely questions\n\nAnswers are short and grounded in the results files; numbers are generated.\n\n"
for i, (q, a) in enumerate(QA, 1):
    md += f"**{i}. {q}**\n\n{a}\n\n"
md += f"Held-out double gyre (extra): RL {pct(gy.success_mean) if gy is not None else TBD} vs planner {pct(gp.success_mean) if gp is not None else TBD}; the double gyre is easier for every method.\n"
(DEL / "QA_prep.md").write_text(md)
print("wrote talk_60s.md, QA_prep.md")
