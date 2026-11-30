"""glide diagnosis static diagnostics (no rollouts): action->glide map, still-water economics, policy log-std."""
import csv, glob, zipfile, io
import numpy as np, torch
from glider_rl.utils import load_config, RESULTS_DIR
from glider_rl.energy import glide_model

cfg = load_config("configs/buoyancy.yaml")
m = glide_model(cfg)
# (A) action path: policy action a -> clip -> gamma -> v_h, P, J/m
rows = []
for a in np.linspace(-1, 1, 21):
    g = m.action_to_gamma(a); vh, p = m.speed_power(g)
    rows.append({"action": round(a, 2), "gamma_deg": np.rad2deg(g), "v_h_mps": vh, "power_W": p,
                 "P_over_Pnom": p / m.nom.power, "kJ_per_km": p / vh})
with open(RESULTS_DIR / "h_action_map.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print("nominal glide", np.rad2deg(m.gamma_nom), "-> action", m.gamma_to_action(m.gamma_nom))
print("levels", np.rad2deg(m.levels))
# (B) still water: cost per metre relative to nominal, for each energy weight; optimal glide
gs = np.linspace(m.gamma_lo, m.gamma_hi, 401)
vh = np.array([m.speed_power(g)[0] for g in gs]); P = np.array([m.speed_power(g)[1] for g in gs])
rows = []
for we in (0, 0.25, 1, 4, 16):
    cost = (1 + we * P / m.nom.power) / vh               # weighted (time+energy) per metre, x T-scale units
    c_nom = (1 + we) / m.nom.v_h
    c_mid = np.interp(m.action_to_gamma(0.0), gs, cost)
    i = int(np.argmin(cost))
    rows.append({"w_energy": we, "best_glide_deg": np.rad2deg(gs[i]),
                 "J_best_over_nom": cost[i] / c_nom, "J_mid23_over_nom": c_mid / c_nom,
                 "J_lo_over_nom": cost[0] / c_nom, "J_hi_over_nom": cost[-1] / c_nom,
                 "J_mid_over_best": c_mid / cost[i]})
with open(RESULTS_DIR / "h_stillwater.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print({k: round(v, 4) for k, v in r.items()})
# (C) per-dimension log_std of saved policies
rows = []
for z in sorted(glob.glob(str(RESULTS_DIR / "runs/*/val_model.zip")) + glob.glob(str(RESULTS_DIR / "runs/*/model.zip"))
                + glob.glob(str(RESULTS_DIR / "models/*.zip"))):
    try:
        with zipfile.ZipFile(z) as zf:
            sd = torch.load(io.BytesIO(zf.read("policy.pth")), map_location="cpu")
    except Exception as e:
        continue
    if "log_std" not in sd: continue
    ls = sd["log_std"].numpy()
    rows.append({"model": z.split("results/")[1], **{f"std_dim{i}": float(np.exp(v)) for i, v in enumerate(ls)}})
with open(RESULTS_DIR / "h_policy_std.csv", "w", newline="") as fh:
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k != "model", k))
    w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)
for r in rows: print(r)
