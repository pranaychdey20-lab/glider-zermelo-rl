"""glide diagnosis: fixed-glide rollouts of the compensated rule and the coarse-map planner, VALIDATION maps 10000-10099 only.
Per (method, energy weight, map): undiscounted episode return (val selection metric), discounted return from the
start (gamma=0.99, what PPO maximises), success, J = time/T_scale + w_e * energy/E_scale (= -(R_time+R_energy)).
Glide fixing: a private GlideModel copy whose `levels` is replaced by the one fixed glide (compensated + planner
pick glides from `levels`)."""
import copy, csv, sys, json
from multiprocessing import Pool
import numpy as np
from glider_rl.utils import load_config, RESULTS_DIR, split_seeds
from glider_rl.energy import glide_model
from glider_rl.env import GliderEnv
from glider_rl.baselines import make_compensated_policy
from glider_rl.planner import PlannerPolicy

BASE = load_config("configs/buoyancy.yaml")
MAPS = split_seeds(BASE, "val")[:100]
assert MAPS.min() >= 10000 and MAPS.max() <= 10099
GAM = BASE["ppo"]["gamma"]

def job(args):
    method, glide_deg, we = args
    cfg = copy.deepcopy(BASE)
    cfg["env"]["reward"]["w_energy"] = we
    if glide_deg is not None:
        cfg["buoyancy"]["_h_tag"] = f"fixed{glide_deg}"       # separate cached model object
        glide_model(cfg).levels = np.array([np.deg2rad(glide_deg)])
    env = GliderEnv(cfg, map_seeds=MAPS)
    pol = make_compensated_policy(1.0, we, True) if method == "comp" else PlannerPolicy(cfg, 1.0, we)
    out = []
    for mp in MAPS:
        obs, _ = env.reset(seed=int(mp), options={"map_seed": int(mp)})
        if hasattr(pol, "reset"): pol.reset(env)
        G, Gd, k = 0.0, 0.0, 0
        while True:
            obs, r, term, trunc, info = env.step(pol(obs, env))
            G += r; Gd += GAM**k * r; k += 1
            if term or trunc: break
        em = info["episode_metrics"]
        out.append({"method": method, "glide": "free" if glide_deg is None else f"{glide_deg:.2f}", "w_energy": we,
                    "map_seed": int(mp), "success": int(em["success"]), "ret": G, "disc_ret": Gd,
                    "J": -(em["R_time"] + em["R_energy"]), "time_h": em["time_s"] / 3600, "energy_kJ": em["energy_J"] / 1000,
                    "glide_mean_deg": em["glide_mean_deg"]})
    return out

if __name__ == "__main__":
    m = glide_model(BASE)
    fixed = [float(np.rad2deg(g)) for g in m.levels] + [float(np.rad2deg(m.gamma_nom))]
    jobs = []
    for we in (0.0, 1.0, 4.0):
        jobs += [("comp", None, we)] + [("comp", g, we) for g in fixed]
        jobs += [("planner", None, we), ("planner", fixed[0], we), ("planner", fixed[-1], we), ("planner", fixed[2], we), ("planner", fixed[4], we)]
    with Pool(4) as p:
        res = p.map(job, jobs, chunksize=1)
    rows = [r for rr in res for r in rr]
    with open(RESULTS_DIR / "h_fixed_glide_episodes.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows))
