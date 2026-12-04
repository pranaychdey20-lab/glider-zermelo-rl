# MATLAB / Octave companion: viva notes

Short, honest answers. Code: `glider_params.m`, `eddy_field.m`, `crab_heading.m`,
`simulate_glider.m`, `glider_sim.m`. Run with GNU Octave 8.4.0; **not run in MATLAB**.

**1. Why a MATLAB/Octave version at all, when the project is in Python?**
As an independent, small re-implementation of the same equations in a second language. If two
separate codes give the same numbers, a typing/logic error in either is unlikely. It is a
check and an illustration, not the project's main simulator.

**2. Why Octave?** It is free, runs `.m` files, and I could run and verify the code. I used only
core functions (no toolboxes), so it should also run in MATLAB, but I did not test that.

**3. What does each file do?** `glider_params` holds the numbers; `eddy_field` gives the current
from the stream function; `crab_heading` computes the compensating heading; `simulate_glider`
flies one trajectory; `glider_sim` runs the checks, both flights, the table and the plots.

**4. How is the current field built, and why?** From a stream function `psi` (sum of Gaussian
eddies plus a weak drift), `u = dpsi/dy`, `v = -dpsi/dx`. Any field made this way is
incompressible (divergence-free), like the 2-D ocean flow assumed in the project.

**5. Why is it divergence-free, and how did you verify it?** `du/dx + dv/dy = d2psi/dxdy - d2psi/dydx = 0`.
Numerically (`glider_sim.m`): central differences of `psi` reproduce `u` and `v` to ~3e-9 m/s,
and the divergence is ~2e-13 1/s (3.6e-10 relative to speed/1 km; the Python test needs 1e-6).

**6. What is the crab heading?** The heading that makes ground velocity point at the goal:
solve `V(cos h, sin h) + c = s d`, giving `s = c.d + sqrt(V^2 - (c x d)^2)`. If the cross-current
exceeds V no solution exists, and the code steers against the cross-current (as the Python code does).

**7. Why RK2 and why a turn limit?** The current varies in space; RK2 (midpoint) uses the current
at the half-step position and is second-order accurate; it is what `configs/default.yaml` uses
(`integrator: rk2`, 2 sub-steps). The 30 deg/step turn limit is the config's `max_turn_deg`.

**8. What is the energy number?** The project's assumed legacy proxy,
`(0.5 W + 5 W * |dh|/pi) * dt`. Mostly hotel load times time. It is *not* the buoyancy-pump
model, so it is not a physical glider energy.

**9. Where does every parameter come from?** `glider_params.m` names the Python file/line or
config key for each; the table is in `README.md`. The eddy layout, drift, start and goal are
hand-chosen inside the Python ranges (marked as such).

**10. How do you know the MATLAB code is right?** The same case run through the real Python
code (`compare_with_python.py`) gives identical time/path/energy (36.67 h / 41.31 km / 67.62 kJ
and 23.17 h / 33.43 km / 43.79 kJ), and trajectories agree to 0.0005 m (CSV rounding).

**11. How does it differ from the Python model?** Same equations, but: fixed hand-set eddies
instead of seeded random maps, only two heading laws, only the legacy energy proxy, no jet or
double-gyre, no RL, no planner, no buoyancy model, no 200-map evaluation.

**12. The compensated law wins in your figure. Does that prove it is better?** No. The field was
hand-picked (random search for a layout where both succeed and the effect is visible). The
compensated law uses only the local current and got stuck in other layouts I tried. The valid
comparison is the Python 200-map evaluation with confidence intervals.

**13. Limitations of this code?** One map, one trajectory; time-invariant field; constant
through-water speed; idealised current; the energy proxy is assumed; the success rule is checked
once per 10-minute step; not tested in MATLAB itself.

**14. If it matches Python, why is it worth showing?** It is cheap evidence that the field, the
integrator and the crab-heading formula are implemented as described, from a different codebase
and language. It adds no new scientific result, and I do not claim it does.
