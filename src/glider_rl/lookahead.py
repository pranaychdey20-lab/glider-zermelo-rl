"""Look-ahead observation channels (Track G trial; idea from Zhang et al. 2025, "LASS").

Idea (re-implemented from our reading of the public README and source of
github.com/piao233/FieldNav-LASS, which has NO licence file, so no code was copied):
before each decision, simulate the glider forward for a few hours along a fan of FIXED
headings (no turning, nominal glide speed V) through the flow, and give the agent, for
every heading and horizon, where it would end up and which current it would meet there.
Our design choices (not taken from the paper, which nobody here has read):
    - headings: ``n_headings`` evenly spaced directions in the GOAL frame (0 = towards goal)
    - horizons: ``horizons_h`` hours (e.g. 3 h and 9 h), RK2 midpoint sub-steps of ``substep_s``
    - per heading and horizon, 6 numbers:
        endpoint displacement (along, across the goal direction) / (V * horizon)
        progress towards the goal (d_now - d_end) / (V * horizon)
        current at the endpoint (along, across) / V
        1 if the rollout left the domain (it is frozen at the edge), else 0
      A rollout that reaches the goal circle stops there.
Two flow sources:
    ``true_field``  the TRUE field, including its future time evolution (for time-varying fields,
              the velocity at t + tau). PRIVILEGED: the coarse-map planner does NOT get it.
    ``pred``  a PREDICTION from information the agent and the coarse planner already share:
              the 11 x 11 coarse map at the current time (frozen in time = persistence) plus
              the latest local current reading's residual (measured - coarse at the glider),
              added with weight exp(-r / residual_length_m) at distance r from the glider.
"""
from __future__ import annotations

from typing import Any, Callable

import numpy as np

N_PER = 6   # numbers per (heading, horizon)


def lookahead_dim(cfg: dict[str, Any]) -> int:
    """Number of observation entries the look-ahead adds (0 when off)."""
    la = cfg["env"].get("lookahead", {}) or {}
    if la.get("mode", "none") == "none":
        return 0
    return N_PER * int(la["n_headings"]) * len(la["horizons_h"])


def bilinear(grid_u: np.ndarray, grid_v: np.ndarray, size: float, x: np.ndarray, y: np.ndarray):
    """Bilinear interpolation of n x n grids (index [i, j] = (x_i, y_j), linspace(0, size, n)).

    Outside the domain the edge value is used (positions are clamped). Same values as
    fields.CoarseSnapshot inside the domain.
    """
    g = np.stack([grid_u, grid_v], -1)
    out = _bilinear_stacked(g, size, np.asarray(x, float), np.asarray(y, float))
    return out[..., 0], out[..., 1]


def _bilinear_stacked(g: np.ndarray, size: float, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """``g`` of shape (n, n, 2) -> interpolated (..., 2)."""
    n = g.shape[0]
    fx = np.clip(x * ((n - 1) / size), 0.0, n - 1 - 1e-9)
    fy = np.clip(y * ((n - 1) / size), 0.0, n - 1 - 1e-9)
    i, j = fx.astype(int), fy.astype(int)
    ax, ay = (fx - i)[..., None], (fy - j)[..., None]
    return ((1 - ax) * ((1 - ay) * g[i, j] + ay * g[i, j + 1])
            + ax * ((1 - ay) * g[i + 1, j] + ay * g[i + 1, j + 1]))


def rollout_features(vel: Callable, pos: np.ndarray, goal: np.ndarray, t0: float, V: float,
                     size: float, goal_r: float, n_headings: int, horizons_s: list[float],
                     substep_s: float) -> np.ndarray:
    """Look-ahead features for one state. ``vel(x, y, t) -> (u, v)`` arrays [m/s]."""
    d = goal - pos
    d0 = float(np.linalg.norm(d))
    b = float(np.arctan2(d[1], d[0]))
    hd = b + 2 * np.pi * np.arange(n_headings) / n_headings          # world-frame headings
    sw = V * np.stack([np.cos(hd), np.sin(hd)], 1)                    # swim velocity (K, 2)
    p = np.repeat(pos[None, :].astype(float), n_headings, 0)
    active = np.ones(n_headings, bool)
    out_flag = np.zeros(n_headings)
    c, s = np.cos(b), np.sin(b)
    feats = []
    t, k = 0.0, 0
    for H in horizons_s:
        while t < H - 1e-6:
            dt = min(substep_s, H - t)
            u1, v1 = vel(p[:, 0], p[:, 1], t0 + t)
            mid = p + 0.5 * dt * (sw + np.stack([u1, v1], 1))
            u2, v2 = vel(mid[:, 0], mid[:, 1], t0 + t + 0.5 * dt)
            new = p + dt * (sw + np.stack([u2, v2], 1))
            p = np.where(active[:, None], new, p)
            left = active & ~((p[:, 0] >= 0) & (p[:, 0] <= size) & (p[:, 1] >= 0) & (p[:, 1] <= size))
            out_flag[left] = 1.0
            p[left] = np.clip(p[left], 0.0, size)
            arrived = active & (np.linalg.norm(goal - p, axis=1) <= goal_r)
            active &= ~(left | arrived)
            t += dt
        u, v = vel(p[:, 0], p[:, 1], t0 + t)
        disp = p - pos
        L = V * H
        d_end = np.linalg.norm(goal - p, axis=1)
        feats.append(np.stack([(c * disp[:, 0] + s * disp[:, 1]) / L, (-s * disp[:, 0] + c * disp[:, 1]) / L,
                               (d0 - d_end) / L, (c * u + s * v) / V, (-s * u + c * v) / V, out_flag.copy()], 1))
        k += 1
    return np.concatenate([f.ravel() for f in feats])


class LookAhead:
    """Computes the look-ahead block for a GliderEnv (see module docstring)."""

    def __init__(self, cfg: dict[str, Any]) -> None:
        la = cfg["env"]["lookahead"]
        self.mode = la["mode"]
        if self.mode not in ("true_field", "pred"):
            raise ValueError(f"unknown env.lookahead.mode {self.mode}")
        self.n_headings = int(la["n_headings"])
        self.horizons_s = [float(h) * 3600.0 for h in la["horizons_h"]]
        self.substep_s = float(la["substep_s"])
        self.res_len = float(la["residual_length_m"])
        self.n = int(cfg["env"].get("global_map_n", 11))
        self.dim = lookahead_dim(cfg)

    def features(self, env) -> np.ndarray:
        s = env.state
        field = env.task.field
        size, V = env.size, env.V
        if self.mode == "true_field":
            vel = field.velocity
        else:
            g = np.stack(env.coarse_grid(), -1)                         # coarse map at time t (m/s)
            res = env.local_reading() - _bilinear_stacked(g, size, np.array(s.x), np.array(s.y))
            x0, y0, L = s.x, s.y, self.res_len
            def vel(x, y, t):
                w = np.exp(-np.hypot(x - x0, y - y0) / L)[:, None]
                out = _bilinear_stacked(g, size, x, y) + w * res
                return out[:, 0], out[:, 1]
        return rollout_features(vel, s.pos, env.task.goal, s.t, V, size,
                                env.cfg["domain"]["goal_radius_m"], self.n_headings,
                                self.horizons_s, self.substep_s)
