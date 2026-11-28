"""Buoyancy-pump energy model, averaged over a dive cycle (``energy_model: buoyancy``).

A real glider moves in a saw-tooth: it dives to ``d`` metres and climbs back, one cycle
taking hours. Our control step (10 min) is much shorter than a cycle, so instead of
simulating each dive we use CYCLE-AVERAGED quantities as functions of the glide angle
gamma (angle of the glide path below/above the horizontal; same magnitude down and up):

1. Steady glide (Leonard & Graver 2001, eq. 39, with K_L0 = 0, read from the PDF):
       D = (K_D0 + K_D a^2) V^2,  L = K_L a V^2,  D = L tan(gamma)     (force balance)
       -> K_D a^2 - K_L tan(gamma) a + K_D0 = 0, smaller root = angle of attack a
       net buoyancy B = sqrt(D^2 + L^2) = C_R(gamma) V^2,  C_R = sqrt((K_D0+K_D a^2)^2 + (K_L a)^2)
       feasible only for tan(gamma) >= 2 sqrt(K_D K_D0) / K_L          (L&G eq. 41)
   We use the ROGUE coefficients of L&G (K_D0=18, K_D=109, K_L=306 N s^2/m^2) for the
   SHAPE of the glide polar only, multiplied by one drag scale k that is calibrated so
   that the horizontal speed at the reference glide matches Rudnick & Cole 2011 (abstract:
   1000 m dive and back, 5.3 km, 5.6 h, 0.26 m/s). Then V(gamma) = V_c sqrt(C_R(g_c)/C_R(gamma))
   and B drops out of the speed (it only enters the pump energy).
       horizontal speed  v_h = V cos(gamma),  vertical speed  w = V sin(gamma)
2. Dive cycle: t_cycle = 2 d / w, horizontal range per cycle R_cycle = 2 d / tan(gamma).
3. Energy per cycle (structure of Yang et al. 2022 eq. 14):
       E_cycle = P_hotel t_cycle + E_fixed + E_pump,
       E_pump  = p(d) dV / eta = (rho g d)(2 B / (rho g)) / eta = 2 B d / eta
   (pump work against the hydrostatic pressure at depth to swing the net buoyancy from
   -B to +B; drawing oil back in at the surface is taken as free, cf. Yang 2022 sec. 4:
   the diving-preparation pump energy is "much" smaller.) E_fixed = communication and
   attitude-control energy per cycle (Yang's W_ca).
4. Cycle-averaged power P(gamma) = P_hotel + (E_fixed + E_pump) / t_cycle.
   One control step of dt seconds at glide angle gamma: through-water horizontal speed
   v_h(gamma), energy P(gamma) dt (+ an optional turn term, 0 by default).

Calibration of E_fixed + E_pump: read from Yang 2022 Fig. 10a (Petrel-L curve, range per
energy at hotel loads 0.5-3.5 W). If E_cycle = P_hotel t + E0 then 1/(R/E) is linear in
P_hotel; a least-squares line through the four read points gives E0 per metre of range,
and E0 = (E0 per metre) * 5463 m (Petrel-L cycle range, Yang 2022 sec. 7). The split of
E0 into pump and fixed parts (``pump_fraction``) and the net buoyancy B are ASSUMED
(see docs/ASSUMPTIONS.md); eta is then implied.

Consequence: steeper glide -> faster horizontally (within the allowed range) but more pump
strokes per km -> more energy per km. This is the time-energy trade-off the old model lacked.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import numpy as np

G = 9.81


@dataclass(frozen=True)
class GlidePoint:
    """Cycle-averaged quantities at one glide angle."""

    gamma: float      # glide angle [rad]
    alpha: float      # angle of attack [rad]
    pitch: float      # pitch = gamma - alpha [rad] (magnitude)
    V: float          # speed through water along the glide path [m/s]
    v_h: float        # horizontal speed [m/s]
    w: float          # vertical speed [m/s]
    t_cycle: float    # dive cycle time [s]
    r_cycle: float    # horizontal range per cycle [m]
    e_cycle: float    # energy per cycle [J]
    power: float      # cycle-averaged power [W]

    @property
    def j_per_m(self) -> float:
        """Energy per metre of horizontal (through-water) travel [J/m]."""
        return self.e_cycle / self.r_cycle


def fit_range_per_energy(p_hotel: np.ndarray, r_per_e: np.ndarray) -> tuple[float, float]:
    """Fit 1/(R/E) = P_hotel * (t/R) + E0/R; returns (t/R [s/m], E0/R [J/m])."""
    A = np.vstack([p_hotel, np.ones_like(p_hotel)]).T
    (s, e0), *_ = np.linalg.lstsq(A, 1.0 / np.asarray(r_per_e, float), rcond=None)
    return float(s), float(e0)


class GlideModel:
    """Steady-glide + dive-cycle energy model built from ``cfg['buoyancy']``."""

    def __init__(self, b: dict[str, Any]) -> None:
        self.b = b
        p = b["polar"]
        self.KD0, self.KD, self.KL = float(p["K_D0"]), float(p["K_D"]), float(p["K_L"])
        self.gamma_feasible = float(np.arctan(2 * np.sqrt(self.KD * self.KD0) / self.KL))
        c = b["calibration"]
        self.depth = float(b["dive_depth_m"])
        self.p_hotel = float(b["hotel_w"])
        # reference glide (Rudnick & Cole abstract): 2 * depth down and up over range_m
        self.gamma_c = float(np.arctan(2 * c["depth_m"] / c["range_m"]))
        self.V_c = float(c["v_h_mps"]) / np.cos(self.gamma_c)
        self.CR_c = self._polar(self.gamma_c)[1]
        # non-hotel energy per cycle from the Fig. 10a fit, scaled to the reference cycle
        s, e0_per_m = fit_range_per_energy(np.array(c["fig10a_hotel_w"], float),
                                           np.array(c["fig10a_range_per_energy_m_per_J"], float))
        self.fit_t_per_m, self.fit_e0_per_m = s, e0_per_m
        self.e0_ref = e0_per_m * float(c["petrel_cycle_range_m"])
        self.depth_ref = float(c["petrel_depth_m"])
        self.B = float(b["net_buoyancy_n"])
        e_pump_ref = float(b["pump_fraction"]) * self.e0_ref
        self.eta = 2 * self.B * self.depth_ref / e_pump_ref          # implied pump efficiency
        self.e_fixed = self.e0_ref - e_pump_ref
        # allowed glide-angle range from the pitch limits (Yang 2022 eqs. 25-26)
        self.gamma_lo = self._gamma_for_pitch(np.deg2rad(b["pitch_min_deg"]))
        self.gamma_hi = self._gamma_for_pitch(np.deg2rad(b["pitch_max_deg"]))
        nom = b.get("nominal_glide_deg")
        self.gamma_nom = float(np.deg2rad(nom)) if nom is not None else self.gamma_c
        self.gamma_nom = float(np.clip(self.gamma_nom, self.gamma_lo, self.gamma_hi))
        self.nom = self.point(self.gamma_nom)
        self.e_turn_w = float(b.get("e_turn_w", 0.0))
        n = int(b["planner_glide_levels"])
        self.levels = np.linspace(self.gamma_lo, self.gamma_hi, n)

    # ------------------------------------------------------------ steady glide
    def _polar(self, gamma: float) -> tuple[float, float]:
        """(angle of attack [rad], resultant coefficient C_R [N s^2/m^2]) at glide angle gamma."""
        t = np.tan(gamma)
        disc = (self.KL * t) ** 2 - 4 * self.KD * self.KD0
        if disc < 0:
            raise ValueError(f"glide angle {np.rad2deg(gamma):.2f} deg below the feasible minimum")
        a = (self.KL * t - np.sqrt(disc)) / (2 * self.KD)
        return float(a), float(np.hypot(self.KD0 + self.KD * a * a, self.KL * a))

    def _gamma_for_pitch(self, pitch: float) -> float:
        """Glide angle whose equilibrium pitch (gamma - alpha) equals ``pitch`` (bisection)."""
        lo, hi = self.gamma_feasible + 1e-9, np.deg2rad(85.0)
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            if mid - self._polar(mid)[0] < pitch:
                lo = mid
            else:
                hi = mid
        return float(0.5 * (lo + hi))

    def point(self, gamma: float, depth: float | None = None) -> GlidePoint:
        """All cycle-averaged quantities at glide angle ``gamma`` [rad]."""
        d = self.depth if depth is None else float(depth)
        a, CR = self._polar(float(gamma))
        V = self.V_c * np.sqrt(self.CR_c / CR)
        v_h, w = V * np.cos(gamma), V * np.sin(gamma)
        t_cycle = 2 * d / w
        e_pump = 2 * self.B * d / self.eta
        e_cycle = self.p_hotel * t_cycle + self.e_fixed + e_pump
        return GlidePoint(float(gamma), a, float(gamma) - a, float(V), float(v_h), float(w), float(t_cycle),
                          float(2 * d / np.tan(gamma)), float(e_cycle), float(e_cycle / t_cycle))

    @lru_cache(maxsize=4096)
    def _cached(self, gamma_key: float) -> tuple[float, float]:
        p = self.point(gamma_key)
        return p.v_h, p.power

    def speed_power(self, gamma: float) -> tuple[float, float]:
        """(horizontal through-water speed [m/s], cycle-averaged power [W]) at ``gamma``."""
        return self._cached(round(float(gamma), 10))

    # ------------------------------------------------------------- action map
    def action_to_gamma(self, a: float) -> float:
        """Map an action in [-1, 1] linearly onto [gamma_lo, gamma_hi]."""
        a = float(np.clip(a, -1.0, 1.0))
        return self.gamma_lo + 0.5 * (a + 1.0) * (self.gamma_hi - self.gamma_lo)

    def gamma_to_action(self, gamma: float) -> float:
        """Inverse of :meth:`action_to_gamma`."""
        return float(np.clip(2 * (gamma - self.gamma_lo) / (self.gamma_hi - self.gamma_lo) - 1, -1, 1))

    def summary(self) -> dict[str, float]:
        """Numbers used by the sanity check and the docs."""
        lo, hi, nom = self.point(self.gamma_lo), self.point(self.gamma_hi), self.nom
        return {
            "gamma_feasible_deg": np.rad2deg(self.gamma_feasible), "gamma_lo_deg": np.rad2deg(self.gamma_lo),
            "gamma_hi_deg": np.rad2deg(self.gamma_hi), "gamma_nom_deg": np.rad2deg(self.gamma_nom),
            "drag_scale_k": self.B / (self.CR_c * self.V_c**2), "eta_implied": self.eta,
            "e0_ref_J": self.e0_ref, "e_fixed_J": self.e_fixed, "e_pump_J": 2 * self.B * self.depth / self.eta,
            "v_h_lo": lo.v_h, "v_h_nom": nom.v_h, "v_h_hi": hi.v_h,
            "power_lo": lo.power, "power_nom": nom.power, "power_hi": hi.power,
            "j_per_m_lo": lo.j_per_m, "j_per_m_nom": nom.j_per_m, "j_per_m_hi": hi.j_per_m,
        }


@lru_cache(maxsize=32)
def _model_from_json(key: str) -> GlideModel:
    return GlideModel(json.loads(key))


def glide_model(cfg: dict[str, Any]) -> GlideModel:
    """Cached :class:`GlideModel` for a config (keyed by its ``buoyancy`` section)."""
    return _model_from_json(json.dumps(cfg["buoyancy"], sort_keys=True))


def is_buoyancy(cfg: dict[str, Any]) -> bool:
    """True when the config selects the buoyancy-pump energy model."""
    mode = cfg.get("energy_model", "legacy")
    if mode not in ("legacy", "buoyancy"):
        raise ValueError(f"unknown energy_model {mode}")
    return mode == "buoyancy"
