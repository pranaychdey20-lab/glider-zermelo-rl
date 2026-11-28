"""Non-learning baselines and a generic episode runner.

A policy here is a callable ``policy(obs, env) -> action`` (action in [-1, 1]; with the
buoyancy energy model a second entry sets the glide angle).
Baselines may read the true simulator state via ``env`` (privileged access);
the RL agent only sees ``obs``.

``compensated_policy`` (docs/PAPER_TO_BUILD.md row 6) uses LOCAL information only: the
current at the glider's position (which the RL agent also observes). It steers the
Zermelo crab heading that makes the ground track point at the goal and, in the buoyancy
model, picks the glide angle from the planner's discrete set that minimises the local
weighted cost (w_time + w_energy P/P_nom) / ground speed towards the goal.
"""
from __future__ import annotations

from typing import Any, Callable

import numpy as np

from .env import GliderEnv
from .utils import wrap_angle

Policy = Callable[[np.ndarray, GliderEnv], np.ndarray]


def heading_to_action(desired: float, env: GliderEnv, gamma: float | None = None) -> np.ndarray:
    """Action that turns towards ``desired`` heading as far as the turn limit allows.

    Buoyancy model: a second entry selects glide angle ``gamma`` (None -> nominal glide).
    """
    err = float(wrap_angle(desired - env.state.heading))
    turn = float(np.clip(err / env.max_turn, -1.0, 1.0))
    if not env.buoy:
        return np.array([turn], np.float32)
    g = env.glide.gamma_nom if gamma is None else gamma
    return np.array([turn, env.glide.gamma_to_action(g)], np.float32)


def straight_line_policy(obs: np.ndarray, env: GliderEnv) -> np.ndarray:
    """Naive baseline: point the nose at the goal every step (no current compensation, nominal glide)."""
    d = env.task.goal - env.state.pos
    return heading_to_action(float(np.arctan2(d[1], d[0])), env)


def make_random_policy(seed: int) -> Policy:
    """Uniform random heading changes (and glide settings)."""
    rng = np.random.default_rng(seed)
    return lambda obs, env: rng.uniform(-1, 1, env.action_space.shape[0]).astype(np.float32)


def make_compensated_policy(w_time: float = 1.0, w_energy: float = 1.0, choose_glide: bool = True) -> Policy:
    """Local-information baseline: crab heading towards the goal from the local current only."""
    from .planner import crab_heading   # local import: planner imports this module

    def policy(obs: np.ndarray, env: GliderEnv) -> np.ndarray:
        s = env.state
        d = env.task.goal - s.pos
        d = d / max(np.linalg.norm(d), 1e-9)
        u, v = env.task.field.velocity(s.x, s.y, s.t)
        c = np.array([float(u), float(v)])
        if not env.buoy:
            return heading_to_action(float(crab_heading(c, d, env.V)[0]), env)
        m = env.glide
        gammas = m.levels if choose_glide else np.array([m.gamma_nom])
        best, best_cost = None, np.inf
        for g in gammas:
            vh, p = m.speed_power(g)
            h, sp = crab_heading(c, d, vh)
            cost = (w_time + w_energy * p / m.nom.power) / sp if sp > 0 else np.inf
            if cost < best_cost:
                best, best_cost = (float(h), g), cost
        if best is None:   # cross-current too strong at every glide: fight it at the fastest glide
            g = m.gamma_hi
            best = (float(crab_heading(c, d, m.speed_power(g)[0])[0]), g)
        return heading_to_action(best[0], env, best[1])

    return policy


def run_episode(env: GliderEnv, policy: Policy, map_seed: int, seed: int = 0) -> dict[str, Any]:
    """Run one episode on ``map_seed``; returns metrics plus trajectory (if recording)."""
    obs, _ = env.reset(seed=seed, options={"map_seed": int(map_seed)})
    if hasattr(policy, "reset"):
        policy.reset(env)
    while True:
        obs, _, term, trunc, info = env.step(policy(obs, env))
        if term or trunc:
            out = dict(info["episode_metrics"])
            if env.record:
                out["traj"] = np.array(env.traj)
                out["energy_trace"] = np.array(env.energies)
            return out
