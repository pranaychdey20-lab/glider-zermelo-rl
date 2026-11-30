"""Gymnasium environment: glider navigation to a goal through a current field.

Action: one float in [-1, 1] -> heading change of action * max_turn_deg this step.

Observation (float32, 62 entries, all roughly O(1)). Vectors are expressed in the
GOAL FRAME: x-axis = direction from the glider to the goal (b = bearing to goal).
    [0:2]   distance to goal / domain size, distance to goal / initial distance d0
    [2:4]   sin(h - b), cos(h - b)           heading relative to the goal direction
    [4:6]   local current (along, across) / V                         (optionally noisy)
    [6:56]  5x5 patch of currents (along, across) / V, 2 km spacing, patch axes aligned
            with the goal frame, row-major                          (optionally noisy)
    [56]    elapsed time / (max_steps * dt)
    [57]    energy used / maximum possible episode energy
    [58:60] position / domain size (world frame; lets the agent see the walls)
    [60:62] sin(b), cos(b)                   goal-frame orientation in the world
See docs/ASSUMPTIONS.md for why this differs from a plain world-frame observation.

Buoyancy energy model (``energy_model: buoyancy``, energy.py): the action has a SECOND
entry in [-1, 1] mapped linearly onto the allowed glide-angle range [gamma_lo, gamma_hi];
V (used to normalise currents) is the horizontal speed at the nominal glide, and
E_scale = P(nominal glide) * T_scale. Extra observation entries, appended after [61]:
    [62]    last glide setting (action units, -1..1; 0 at reset = mid-range)       (buoyancy only)
    next    2*n*n coarse global current map (u, v world frame) / V on an n x n grid spanning
            the domain (``env.global_map``; the same samples the 'coarse' planner plans on)
The legacy observation (62 entries) is unchanged when both are off.

Observation variants (``env.obs_variant``, observation study, Gunnarson et al. 2021 observation study):
    full          everything above (default; energy-model redesign main)
    goal          flow-blind: goal-relative entries only = [0:4] distance/heading to goal,
                  [56:58] elapsed time / energy, [60:62] goal bearing, [62] last glide
    goal_current  goal + [4:6] local current at the glider (no patch, no position, no map)
Observation study options (defaults reproduce energy-model redesign exactly): ``env.reward.dense_scale`` multiplies
the time, energy and progress terms (Gunnarson's x10 shaping scale; terminal terms unchanged);
``buoyancy.glide_action_gain`` g maps the glide action as clip(g * a) before the linear map.
Glide-control diagnostics (``env.action_mode``, buoyancy only; default ``continuous``):
    split     the agent outputs ONLY the glide (Box(1)); the heading is the compensated rule's
              crab heading from the local current at the chosen glide's speed (baselines.py)
    discrete  MultiDiscrete([13, 5]): heading change in 13 levels (-30..30 deg, 5 deg apart)
              and the glide as one of the planner's 5 levels
    residual  residual RL follow-up (first run), residual RL (Johannink et al. 2019) = a HYBRID, not RL from scratch:
              Box(2); the env first computes the 'compensated' rule's action (baselines.py,
              unchanged, same reward weights), then adds the agent's residual: heading change
              rule + a[0] * residual_heading_deg (then clipped to +/- max_turn_deg), glide
              rule + a[1] * residual_glide_deg (clipped to the glide range). a = 0 -> the rule.
Residual RL follow-up (first run) objective-consistency option ``env.reward.potential_gamma`` (default null = Stage 1 to glide-diagnosis
progress term k (d_prev - d_now)/d0): with a value g the progress term is the gamma-correct
potential shaping k (g Phi(s') - Phi(s)), Phi = -d/d0, i.e. k (d_prev - g d_now)/d0. Use g =
ppo.gamma. Phi of the terminal state is its true -d/d0 (not 0), so leaving the domain is never
paid for by the shaping; the only deviation from exact policy invariance is the bounded
terminal term g^N Phi(s_N).

Reward per step (each term logged in ``info['reward_terms']``):
    - w_time * dt / T_scale                    T_scale = d0 / V   (still-water straight time)
    - w_energy * e_step / E_scale              E_scale = e_hotel * T_scale
    + k_progress * (d_prev - d_now) / d0       potential-based progress shaping
    + goal_bonus on arrival, - fail_penalty on leaving the domain,
    - timeout_penalty at the step limit.
The glider always moves at V through the water, so it cannot "stay still"; circling
gains nothing from shaping (it telescopes) and costs time/energy every step.
"""
from __future__ import annotations

from typing import Any

import gymnasium as gym
import numpy as np

from .dynamics import GliderState, step, step_energy
from .energy import glide_model, is_buoyancy
from .fields import Task, make_task
from .utils import split_seeds


class GliderEnv(gym.Env):
    """Underwater-glider Zermelo navigation environment."""

    metadata = {"render_modes": []}
    OBS_DIM = 62

    def __init__(self, cfg: dict[str, Any], split: str = "train", kind: str | None = None,
                 map_seeds: np.ndarray | None = None, record: bool = False) -> None:
        super().__init__()
        self.cfg = cfg
        self.kind = kind
        fixed = cfg["env"].get("fixed_map_seed")
        if map_seeds is not None:
            self.map_seeds = np.asarray(map_seeds)
        elif fixed is not None:
            self.map_seeds = np.array([int(fixed)])
        else:
            self.map_seeds = split_seeds(cfg, split)
        self.record = record
        g, e = cfg["glider"], cfg["env"]
        self.size = cfg["domain"]["size_m"]
        self.V = g["speed_mps"]
        self.dt = g["dt_s"]
        self.max_steps = g["max_steps"]
        self.max_turn = np.deg2rad(g["max_turn_deg"])
        self.buoy = is_buoyancy(cfg)
        self.global_map = bool(e.get("global_map", False))
        self.map_n = int(e.get("global_map_n", 11))
        self.map_xy = np.linspace(0.0, self.size, self.map_n)
        if self.buoy:
            self.glide = glide_model(cfg)
            self.V = self.glide.nom.v_h
            self.p_nom = self.glide.nom.power
        self.obs_dim = self.OBS_DIM + int(self.buoy) + (2 * self.map_n**2 if self.global_map else 0)
        variant = e.get("obs_variant", "full")
        goal_idx = [0, 1, 2, 3, 56, 57, 60, 61] + ([62] if self.buoy else [])
        if variant == "full":
            self.obs_idx = None
        elif variant == "goal":
            self.obs_idx = np.array(goal_idx)
        elif variant == "goal_current":
            self.obs_idx = np.array(goal_idx[:4] + [4, 5] + goal_idx[4:])
        else:
            raise ValueError(f"unknown env.obs_variant {variant}")
        if self.obs_idx is not None:
            self.obs_dim = len(self.obs_idx)
        self.glide_gain = float(cfg.get("buoyancy", {}).get("glide_action_gain", 1.0))
        half = e["patch_size"] // 2
        offs = np.arange(-half, half + 1) * e["patch_spacing_m"]
        self.patch_dx, self.patch_dy = [a.ravel() for a in np.meshgrid(offs, offs, indexing="xy")]
        if self.buoy:
            p_max = self.glide.speed_power(self.glide.gamma_hi)[1] + self.glide.e_turn_w * self.max_turn / np.pi
            self.e_max = p_max * self.dt * self.max_steps
        else:
            self.e_max = step_energy(self.max_turn, self.dt, cfg) * self.max_steps
        self.action_mode = e.get("action_mode", "continuous")
        if self.action_mode == "continuous":
            self.action_space = gym.spaces.Box(-1.0, 1.0, (2 if self.buoy else 1,), np.float32)
        elif not self.buoy:
            raise ValueError("env.action_mode split/discrete needs energy_model: buoyancy")
        elif self.action_mode == "split":
            self.action_space = gym.spaces.Box(-1.0, 1.0, (1,), np.float32)
        elif self.action_mode == "discrete":
            self.action_space = gym.spaces.MultiDiscrete([13, len(self.glide.levels)])
        elif self.action_mode == "residual":
            self.action_space = gym.spaces.Box(-1.0, 1.0, (2,), np.float32)
            self.res_heading = np.deg2rad(float(e.get("residual_heading_deg", 15.0)))
            self.res_glide = np.deg2rad(float(e.get("residual_glide_deg", 4.0)))
            from .baselines import make_compensated_policy   # local import (baselines imports env)
            r = e["reward"]
            self.base_rule = make_compensated_policy(r["w_time"], r["w_energy"], True)
        else:
            raise ValueError(f"unknown env.action_mode {self.action_mode}")
        self.observation_space = gym.spaces.Box(-10.0, 10.0, (self.obs_dim,), np.float32)
        self.task: Task | None = None
        self.state: GliderState | None = None

    # ------------------------------------------------------------------ helpers
    def _bearing(self) -> float:
        d = self.task.goal - self.state.pos
        return float(np.arctan2(d[1], d[0]))

    def _currents(self, b: float) -> np.ndarray:
        """Observed local current and patch in the goal frame, divided by V."""
        s = self.state
        c, sn = np.cos(b), np.sin(b)
        px = c * self.patch_dx - sn * self.patch_dy          # patch axes rotated to goal frame
        py = sn * self.patch_dx + c * self.patch_dy
        u, v = self.task.field.velocity(np.concatenate([[s.x], s.x + px]),
                                        np.concatenate([[s.y], s.y + py]), s.t)
        std = self.cfg["env"]["obs_noise_std_mps"]
        if std > 0:
            u = u + self.np_random.normal(0.0, std, u.shape)
            v = v + self.np_random.normal(0.0, std, v.shape)
        cur = np.stack([c * u + sn * v, -sn * u + c * v], axis=1)   # (along, across)
        if not self.cfg["env"]["observe_current"]:
            cur = np.zeros_like(cur)
        return cur.ravel() / self.V

    def _obs(self) -> np.ndarray:
        s = self.state
        b = self._bearing()
        d = self.dist()
        rel = s.heading - b
        obs = np.concatenate([
            [d / self.size, d / self.d0, np.sin(rel), np.cos(rel)], self._currents(b),
            [s.t / (self.max_steps * self.dt), s.energy / self.e_max], s.pos / self.size,
            [np.sin(b), np.cos(b)],
        ])
        extra = []
        if self.buoy:
            extra.append([self.last_glide_action])
        if self.global_map:
            if self.task.field.time_varying or self._map_cache is None:
                X, Y = np.meshgrid(self.map_xy, self.map_xy, indexing="ij")
                u, v = self.task.field.velocity(X.ravel(), Y.ravel(), s.t)
                self._map_cache = np.concatenate([u, v]) / self.V
            extra.append(self._map_cache)
        if extra:
            obs = np.concatenate([obs, *extra])
        if self.obs_idx is not None:
            obs = obs[self.obs_idx]
        return np.clip(obs, -10, 10).astype(np.float32)

    def dist(self) -> float:
        """Distance from glider to goal [m]."""
        return float(np.linalg.norm(self.task.goal - self.state.pos))

    # ---------------------------------------------------------------- gym API
    def reset(self, *, seed: int | None = None, options: dict | None = None):
        super().reset(seed=seed)
        options = options or {}
        map_seed = options.get("map_seed")
        if map_seed is None:
            map_seed = int(self.np_random.choice(self.map_seeds))
        self.task = make_task(int(map_seed), self.cfg, self.kind)
        to_goal = self.task.goal - self.task.start
        self.state = GliderState(float(self.task.start[0]), float(self.task.start[1]),
                                 float(np.arctan2(to_goal[1], to_goal[0])))
        self.d0 = self.dist()
        self.t_scale = self.d0 / self.V
        self.e_scale = (self.p_nom if self.buoy else self.cfg["energy"]["e_hotel_w"]) * self.t_scale
        self.last_glide_action = 0.0
        self.glide_sum = 0.0
        self.glide_sq = 0.0
        self._map_cache = None
        self.steps = 0
        self.path_len = 0.0
        self.term_sums = {k: 0.0 for k in ("time", "energy", "progress", "terminal")}
        self.traj = [self.state.pos.copy()] if self.record else []
        self.energies = [0.0] if self.record else []
        return self._obs(), {"map_seed": int(map_seed), "kind": self.task.kind}

    def _to_continuous(self, action) -> np.ndarray:
        """Map a split / discrete action onto the continuous [turn, glide] action."""
        a = np.asarray(action).ravel()
        if self.action_mode == "residual":
            return self._residual_action(a)
        if self.action_mode == "discrete":
            g = float(self.glide.levels[int(a[1])])
            return np.array([(int(a[0]) - 6) / 6.0, self.glide.gamma_to_action(g) / self.glide_gain])
        from .planner import crab_heading   # local import (planner imports baselines -> env)
        from .utils import wrap_angle
        ga = float(np.clip(self.glide_gain * float(a[0]), -1, 1))
        vh = self.glide.speed_power(self.glide.action_to_gamma(ga))[0]
        s = self.state
        d = self.task.goal - s.pos
        d = d / max(np.linalg.norm(d), 1e-9)
        u, v = self.task.field.velocity(s.x, s.y, s.t)
        h = float(crab_heading(np.array([float(u), float(v)]), d, vh)[0])
        turn = float(np.clip(wrap_angle(h - s.heading) / self.max_turn, -1, 1))
        return np.array([turn, float(a[0])])

    def rule_action(self) -> np.ndarray:
        """The base 'compensated' rule's continuous action at the current state (residual mode)."""
        return np.asarray(self.base_rule(None, self), float)

    def _residual_action(self, a: np.ndarray) -> np.ndarray:
        """Residual mode: rule action + bounded residual -> continuous [turn, glide] action."""
        base = self.rule_action()
        res = np.clip(np.asarray(a, float), -1.0, 1.0)
        turn = float(np.clip(base[0] + res[0] * self.res_heading / self.max_turn, -1.0, 1.0))
        g_rule = self.glide.action_to_gamma(float(np.clip(self.glide_gain * base[1], -1, 1)))
        g = float(np.clip(g_rule + res[1] * self.res_glide, self.glide.gamma_lo, self.glide.gamma_hi))
        self.last_residual = res
        return np.array([turn, self.glide.gamma_to_action(g) / self.glide_gain])

    def step(self, action):
        r_cfg = self.cfg["env"]["reward"]
        a = np.asarray(action, float).ravel() if self.action_mode == "continuous" else self._to_continuous(action)
        dh = float(np.clip(a[0], -1, 1)) * self.max_turn
        gamma = None
        if self.buoy:
            self.last_glide_action = float(np.clip(self.glide_gain * a[1], -1, 1))
            gamma = self.glide.action_to_gamma(self.last_glide_action)
            self.glide_sum += gamma
            self.glide_sq += gamma * gamma
        d_prev = self.dist()
        prev_pos = self.state.pos
        e_before = self.state.energy
        self.state = step(self.state, dh, self.task.field, self.cfg, gamma)
        self.steps += 1
        self.path_len += float(np.linalg.norm(self.state.pos - prev_pos))
        d_now = self.dist()
        ds = float(r_cfg.get("dense_scale", 1.0))
        pg = 1.0 if r_cfg.get("potential_gamma") is None else float(r_cfg["potential_gamma"])
        terms = {
            "time": -ds * r_cfg["w_time"] * self.dt / self.t_scale,
            "energy": -ds * r_cfg["w_energy"] * (self.state.energy - e_before) / self.e_scale,
            "progress": ds * r_cfg["k_progress"] * (d_prev - pg * d_now) / self.d0,
            "terminal": 0.0,
        }
        x, y = self.state.x, self.state.y
        success = d_now <= self.cfg["domain"]["goal_radius_m"]
        out = not (0.0 <= x <= self.size and 0.0 <= y <= self.size)
        timeout = self.steps >= self.max_steps
        reason = "running"
        if success:
            terms["terminal"], reason = r_cfg["goal_bonus"], "success"
        elif out:
            terms["terminal"], reason = -r_cfg["fail_penalty"], "out_of_domain"
        elif timeout:
            terms["terminal"], reason = -r_cfg["timeout_penalty"], "timeout"
        for k, v in terms.items():
            self.term_sums[k] += v
        if self.record:
            self.traj.append(self.state.pos.copy())
            self.energies.append(self.state.energy)
        terminated = bool(success or out)
        truncated = bool(timeout and not terminated)
        info = {"reward_terms": terms, "reason": reason}
        if terminated or truncated:
            info["episode_metrics"] = self.metrics(reason)
        return self._obs(), float(sum(terms.values())), terminated, truncated, info

    def metrics(self, reason: str) -> dict[str, Any]:
        """Per-episode metrics (time [s], energy [J], path length [m])."""
        return {
            "map_seed": self.task.seed, "kind": self.task.kind, "success": reason == "success",
            "reason": reason, "time_s": self.state.t, "energy_J": self.state.energy,
            "path_m": self.path_len, "d0_m": self.d0, "final_dist_m": self.dist(),
            "steps": self.steps, **{f"R_{k}": v for k, v in self.term_sums.items()},
            **({"glide_mean_deg": float(np.rad2deg(self.glide_sum / max(self.steps, 1))),
                "glide_std_deg": float(np.rad2deg(np.sqrt(max(self.glide_sq / max(self.steps, 1)
                                                              - (self.glide_sum / max(self.steps, 1)) ** 2, 0.0))))}
               if self.buoy else {}),
        }
