# Needs from the student (energy-model redesign, 2026-11-28)

The buoyancy model (`src/glider_rl/energy.py`) uses two papers I could read in full (Leonard & Graver 2001; Yang et al. 2022) plus numbers quoted from abstracts. Several parameters are ASSUMED (docs/ASSUMPTIONS.md, "energy-model redesign"). With college access, please copy the following and drop them into `literature/` (a photo of the table is fine). Each item replaces an assumption.

| # | Paper | What to copy | Replaces |
|---|---|---|---|
| 1 | Song et al. 2019, *Sensitivity analysis and parameter optimization of energy consumption for underwater gliders*, Energy 191:116506 | The energy consumption model (ECM) equations, the table of the 14 parameters with values (glide angle, velocity, depth, drag coefficient, pump power/flow, hotel power, battery), and the measured energy per profile from the South China Sea trial | `pump_fraction` (0.7), `net_buoyancy_n` (4 N), the polar shape (we use the ROGUE lab vehicle), an independent energy-per-km check |
| 2 | Asakawa et al. 2016, *Buoyancy engine developed for underwater gliders*, Adv. Robotics 30(1) | Pump power / energy versus pressure (the plot or table up to 21 MPa), pump efficiency, and the regenerated energy when drawing oil under pressure | implied pump efficiency (0.39) and "surface intake is free" |
| 3 | Rudnick & Cole 2011, *On sampling the ocean using underwater gliders*, JGR 116:C08010 | Table or text with Spray dive-cycle numbers for SHALLOWER dives (e.g. 500 m) and the glide angle / vertical speed used, plus surface time per cycle | the 1000-m-only calibration and "surface time = 0" |
| 4 | Song et al. 2021, *Energy consumption prediction ... LSSVM-PSO*, Ocean Eng. 230:108982 | The sea-trial data table (energy per profile, depth, duration) and the "conventional mathematical model" equations | an independent check of energy per profile |
| 5 | Yang et al. 2019, *Motion parameter optimization for gliding strategy analysis of underwater gliders*, Ocean Eng. 191:106502 (cited by Yang 2022 for the pump powers) | Petrel-L pump powers P_in, P_out and flows Q_in, Q_out vs depth (Yang 2022 eq. 18 says they are "in the reference"); a, b, c, d of eqs. 4-5 and the cross-sectional area | the ROGUE polar shape and the pump share |
| 6 | Mahmoudian et al. 2010 (JOE) / 2013 | Steady-turn rate and any turning energy | `e_turn_w = 0` |

Also useful: whether any public glider dataset includes battery or pump energy (none confirmed).
