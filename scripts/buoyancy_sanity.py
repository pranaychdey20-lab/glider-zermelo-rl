"""Sanity check of the buoyancy model against figures from the papers, plus a sensitivity table.

    python scripts/buoyancy_sanity.py

Writes results/buoyancy_sanity.csv (model vs reference figures) and
results/buoyancy_sensitivity.csv (how the glide trade-off changes with assumed parameters).
Reference numbers: Leonard & Graver 2001 Table II (read), Yang et al. 2022 sec. 7 and
Fig. 10a (read; Fig. 10a values read off the plot, +-0.005 m/J), Rudnick & Cole 2011
(from abstract, as quoted in literature/*.md).
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from glider_rl.energy import GlideModel  # noqa: E402
from glider_rl.utils import load_config  # noqa: E402


def sanity(m: GlideModel) -> pd.DataFrame:
    rows = []

    def add(check, quantity, model, ref, source, role):
        rows.append({"check": check, "quantity": quantity, "model": model, "reference": ref,
                     "rel_diff_pct": 100 * (model - ref) / ref, "source": source, "role": role})

    # 1. L&G Table II with ROGUE's own coefficients (k = 1, |m0| = 0.36 kg)
    for gd, a_ref, v_ref in ((30, 6.3, 0.30), (45, 3.5, 0.37)):
        a, cr = m._polar(np.deg2rad(gd))
        add("L&G Table II", f"alpha at {gd} deg [deg]", np.rad2deg(a), a_ref, "Leonard & Graver 2001 Table II", "code check")
        add("L&G Table II", f"V at {gd} deg [m/s]", np.sqrt(0.36 * 9.81 / cr), v_ref, "Leonard & Graver 2001 Table II", "code check")
    # 2. Rudnick & Cole reference cycle (calibration target)
    p = m.point(m.gamma_c)
    add("Spray cycle", "horizontal speed [m/s]", p.v_h, 0.26, "Rudnick & Cole 2011 (from abstract)", "calibrated (exact by construction)")
    add("Spray cycle", "range per 1000 m cycle [km]", p.r_cycle / 1000, 5.3, "Rudnick & Cole 2011 (from abstract)", "geometry (exact by construction)")
    add("Spray cycle", "cycle time [h]", p.t_cycle / 3600, 5.6, "Rudnick & Cole 2011 (from abstract)", "follows from speed+geometry (not independent)")
    # 3. Petrel-L sea trial (different glider; same depth): model at the Petrel-L glide angle
    for label, rng, minutes in (("model of Yang 2022", 5463.0, 327.0), ("sea-trial average", 5168.0, 340.0)):
        g = np.arctan(2000.0 / rng)
        q = m.point(g)
        add(f"Petrel-L {label}", "cycle time at the same glide angle [min]", q.t_cycle / 60, minutes,
            "Yang 2022 sec. 7 / Table 3", "independent check (other glider)")
        add(f"Petrel-L {label}", "horizontal speed [m/s]", q.v_h, rng / (minutes * 60),
            "Yang 2022 sec. 7 / Table 3", "independent check (other glider)")
    # 4. energy per metre vs Yang Fig. 10a (E0 was fitted to these four reads)
    cal = m.b["calibration"]
    for P, r in zip(cal["fig10a_hotel_w"], cal["fig10a_range_per_energy_m_per_J"]):
        b = copy.deepcopy(m.b)
        b["hotel_w"] = P
        mm = GlideModel(b)
        g = np.arctan(2000.0 / cal["petrel_cycle_range_m"])
        add("Petrel-L Fig. 10a", f"range per energy at {P:g} W, Petrel-L glide [m/J]",
            1.0 / mm.point(g).j_per_m, r, "Yang 2022 Fig. 10a (read off plot)", "E0 fitted to these points (not independent)")
        add("Petrel-L Fig. 10a", f"range per energy at {P:g} W, our nominal glide [m/J]",
            1.0 / mm.nom.j_per_m, r, "Yang 2022 Fig. 10a (read off plot)", "E0 fitted to these points (not independent)")
    return pd.DataFrame(rows)


def sensitivity(base: dict) -> pd.DataFrame:
    """Glide trade-off (lowest vs highest allowed glide) under changed assumptions."""
    cases = {"baseline": {}}
    for h in (1.0, 2.0, 3.5):
        cases[f"hotel_w={h:g}"] = {"hotel_w": h}
    for f in (0.5, 0.9):
        for d in (500.0,):
            cases[f"pump_fraction={f:g}, depth={d:g} m"] = {"pump_fraction": f, "dive_depth_m": d}
    cases["depth=500 m (pump_fraction 0.7)"] = {"dive_depth_m": 500.0}
    for k, fac in (("K_D0", 0.5), ("K_D0", 2.0), ("K_L", 0.8), ("K_L", 1.25)):
        cases[f"polar {k} x{fac:g}"] = {"polar": {**base["polar"], k: base["polar"][k] * fac}}
    for v in (0.234, 0.286):
        cases[f"calibration speed {v:g} m/s (+-10%)"] = {"calibration": {**base["calibration"], "v_h_mps": v}}
    for sgn in (-1, 1):
        reads = list(np.array(base["calibration"]["fig10a_range_per_energy_m_per_J"]) + sgn * 0.005)
        cases[f"Fig. 10a reads {sgn * 0.005:+g} m/J"] = {"calibration": {**base["calibration"],
                                                                          "fig10a_range_per_energy_m_per_J": reads}}
    rows = []
    for name, over in cases.items():
        b = {**copy.deepcopy(base), **over}
        try:
            m = GlideModel(b)
        except ValueError as err:   # e.g. polar too draggy for the 20.7 deg reference glide
            rows.append({"case": name, "note": f"infeasible: {err}"})
            continue
        s = m.summary()
        rows.append({"case": name, "gamma_lo_deg": s["gamma_lo_deg"], "gamma_hi_deg": s["gamma_hi_deg"],
                     "v_h_lo": s["v_h_lo"], "v_h_hi": s["v_h_hi"], "kJ_per_km_lo": s["j_per_m_lo"],
                     "kJ_per_km_nom": s["j_per_m_nom"], "kJ_per_km_hi": s["j_per_m_hi"],
                     "speed_gain_hi_vs_lo_pct": 100 * (s["v_h_hi"] / s["v_h_lo"] - 1),
                     "energy_per_km_gain_hi_vs_lo_pct": 100 * (s["j_per_m_hi"] / s["j_per_m_lo"] - 1),
                     "eta_implied": s["eta_implied"], "trade_off": s["j_per_m_hi"] > s["j_per_m_lo"]})
    return pd.DataFrame(rows)


def main() -> None:
    cfg = load_config(ROOT / "configs" / "buoyancy.yaml")
    m = GlideModel(cfg["buoyancy"])
    out = ROOT / "results"
    s = sanity(m)
    s.to_csv(out / "buoyancy_sanity.csv", index=False)
    pd.set_option("display.width", 250)
    print(s.round(4).to_string(index=False))
    t = sensitivity(cfg["buoyancy"])
    t.to_csv(out / "buoyancy_sensitivity.csv", index=False)
    print(t.round(3).to_string(index=False))
    print({k: round(float(v), 4) for k, v in m.summary().items()})


if __name__ == "__main__":
    main()
