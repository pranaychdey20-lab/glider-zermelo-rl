"""Cross-check of the MATLAB/Octave companion against the project's own Python model.

Builds the SAME hand-set eddy field and start/goal as matlab/glider_params.m, flies the SAME two
heading laws with the real Python code (src/glider_rl/fields.py, dynamics.py, planner.py) using
configs/default.yaml, and writes matlab/results/python_reference.csv.
Does not train or evaluate anything and does not touch results/.
Run from the repo root:   python matlab/compare_with_python.py
Then compare with the numbers printed by glider_sim.m (README table).
"""
from pathlib import Path

import numpy as np

from glider_rl.dynamics import GliderState, step
from glider_rl.fields import GaussianEddies, SumField, UniformDrift
from glider_rl.planner import crab_heading
from glider_rl.utils import load_config, wrap_angle

cfg = load_config()
dom, g = cfg["domain"], cfg["glider"]
# --- keep in sync with matlab/glider_params.m ---
field = SumField((
    GaussianEddies(xc=np.array([22000., 13000., 43000., 37000.]), yc=np.array([10000., 29000., 27000., 48000.]),
                   radius=np.array([10000., 7000., 12000., 6000.]), peak=np.array([0.25, 0.40, 0.15, 0.30]),
                   spin=np.array([-1., 1., 1., 1.])),
    UniformDrift(0.02, -0.01)))
start, goal = np.array([8000., 10000.]), np.array([36000., 30000.])


def fly(mode: str) -> dict:
    d0 = goal - start
    s = GliderState(*start, float(np.arctan2(d0[1], d0[0])))
    path, reason = 0.0, "timeout"
    for _ in range(g["max_steps"]):
        d = goal - s.pos
        d = d / max(np.linalg.norm(d), 1e-9)
        if mode == "compensated":
            u, v = field.velocity(s.x, s.y, s.t)
            want = float(crab_heading(np.array([float(u), float(v)]), d, g["speed_mps"])[0])
        else:
            want = float(np.arctan2(d[1], d[0]))
        dh = float(np.clip(wrap_angle(want - s.heading), -np.deg2rad(g["max_turn_deg"]), np.deg2rad(g["max_turn_deg"])))
        new = step(s, dh, field, cfg)
        path += float(np.linalg.norm(new.pos - s.pos))
        s = new
        if np.linalg.norm(goal - s.pos) <= dom["goal_radius_m"]:
            reason = "success"
            break
        if not (0 <= s.x <= dom["size_m"] and 0 <= s.y <= dom["size_m"]):
            reason = "out_of_domain"
            break
    return dict(mode=mode, reason=reason, steps=int(round(s.t / g["dt_s"])), time_h=s.t / 3600,
                path_km=path / 1000, energy_kJ=s.energy / 1000)


rows = [fly("straight"), fly("compensated")]
out = Path(__file__).parent / "results" / "python_reference.csv"
out.parent.mkdir(exist_ok=True)
with open(out, "w") as fh:
    fh.write("heading_law,result,steps,time_h,path_km,energy_kJ\n")
    for r in rows:
        fh.write(f"{r['mode']},{r['reason']},{r['steps']},{r['time_h']:.2f},{r['path_km']:.2f},{r['energy_kJ']:.2f}\n")
        print(f"{r['mode']:12s} {r['reason']:9s} {r['steps']:6d} {r['time_h']:10.2f} {r['path_km']:10.2f} {r['energy_kJ']:11.2f}")
