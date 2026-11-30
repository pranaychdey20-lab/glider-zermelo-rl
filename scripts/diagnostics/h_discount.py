"""glide diagnosis: still-water DISCOUNTED shaped return (what PPO optimises, gamma=0.99) vs glide angle.
Straight trip of length d0 at constant glide; per-step reward exactly as env.py; goal bonus at arrival."""
import csv
import numpy as np
from glider_rl.utils import load_config, RESULTS_DIR
from glider_rl.energy import glide_model
cfg = load_config("configs/buoyancy.yaml"); m = glide_model(cfg); r = cfg["env"]["reward"]
dt, gam = cfg["glider"]["dt_s"], cfg["ppo"]["gamma"]
gs = np.linspace(m.gamma_lo, m.gamma_hi, 401)
rows = []
for d0 in (20000.0, 27500.0, 35000.0):
    Ts = d0 / m.nom.v_h
    for we in (0, 1, 4):
        for disc in (1.0, gam):
            ret = []
            for g in gs:
                vh, P = m.speed_power(g)
                N = d0 / (vh * dt)
                rs = -r["w_time"] * dt / Ts - we * P / m.nom.power * dt / Ts + r["k_progress"] * vh * dt / d0
                G = rs * N + r["goal_bonus"] if disc == 1.0 else rs * (1 - disc**N) / (1 - disc) + r["goal_bonus"] * disc**N
                ret.append(G)
            ret = np.array(ret); i = int(np.argmax(ret))
            mid = np.interp(m.action_to_gamma(0), gs, ret)
            rows.append({"d0_km": d0 / 1000, "w_energy": we, "discount": disc, "best_glide_deg": np.rad2deg(gs[i]),
                         "ret_best": ret[i], "ret_at_23deg": mid, "ret_lo": ret[0], "ret_hi": ret[-1],
                         "ret_range_over_glides": ret.max() - ret.min()})
with open(RESULTS_DIR / "h_discount.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for x in rows: print({k: round(float(v), 4) for k, v in x.items()})
