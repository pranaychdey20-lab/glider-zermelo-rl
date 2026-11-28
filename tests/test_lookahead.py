"""Track G: look-ahead observation (Zhang 2025 LASS idea, re-implemented in lookahead.py)."""
import numpy as np
import pytest
from gymnasium.utils.env_checker import check_env

from glider_rl.env import GliderEnv
from glider_rl.fields import CoarseSnapshot
from glider_rl.lookahead import N_PER, bilinear, lookahead_dim, rollout_features
from glider_rl.utils import REPO_ROOT, load_config

BC = REPO_ROOT / "configs" / "buoyancy.yaml"


def cfg(mode):
    return load_config(BC, [f"env.lookahead.mode={mode}"])


def test_off_by_default_and_base_obs_unchanged():
    base = load_config(BC)
    assert base["env"]["lookahead"]["mode"] == "none" and lookahead_dim(base) == 0
    e0, e1 = GliderEnv(base, "val"), GliderEnv(cfg("pred"), "val")
    o0, _ = e0.reset(seed=1, options={"map_seed": 10003})
    o1, _ = e1.reset(seed=1, options={"map_seed": 10003})
    assert o1.shape[0] == o0.shape[0] + 6 * 8 * 2 == e1.observation_space.shape[0]
    np.testing.assert_array_equal(o0, o1[: o0.shape[0]])   # look-ahead is appended last


@pytest.mark.parametrize("mode", ["true_field", "pred"])
def test_check_env(mode):
    check_env(GliderEnv(cfg(mode), "val"), skip_render_check=True)


def test_bilinear_matches_coarse_snapshot():
    env = GliderEnv(cfg("pred"), "val")
    env.reset(seed=0, options={"map_seed": 10007})
    gu, gv = env.coarse_grid()
    cs = CoarseSnapshot(env.task.field, 0.0, env.size, env.map_n)
    rng = np.random.default_rng(0)
    x, y = rng.uniform(0, env.size, 40), rng.uniform(0, env.size, 40)
    np.testing.assert_allclose(np.array(bilinear(gu, gv, env.size, x, y)), np.array(cs.velocity(x, y)), atol=1e-12)


def test_rollout_still_water_is_straight_lines():
    """No current: endpoint = V * H along each heading; heading 0 points at the goal."""
    vel = lambda x, y, t: (np.zeros_like(x), np.zeros_like(x))
    pos, goal, V = np.array([10e3, 10e3]), np.array([40e3, 10e3]), 0.25
    f = rollout_features(vel, pos, goal, 0.0, V, 50e3, 1e3, 8, [3 * 3600.0], 5400.0).reshape(8, N_PER)
    np.testing.assert_allclose(f[0], [1, 0, 1, 0, 0, 0], atol=1e-9)        # towards goal
    np.testing.assert_allclose(f[2, :2], [0, 1], atol=1e-9)                # 90 deg left
    np.testing.assert_allclose(f[4, :3], [-1, 0, -1], atol=1e-9)           # away from goal
    np.testing.assert_allclose(np.hypot(f[:, 0], f[:, 1]), 1.0, atol=1e-9)


def test_rollout_uniform_current_and_edge_flag():
    u0 = 0.5
    vel = lambda x, y, t: (np.full_like(x, u0), np.zeros_like(x))
    pos, goal, V = np.array([45e3, 25e3]), np.array([10e3, 25e3]), 0.25    # goal to the west
    f = rollout_features(vel, pos, goal, 0.0, V, 50e3, 1e3, 4, [3600.0], 1800.0).reshape(4, N_PER)
    # heading 0 (west, into the current): net drift east 0.25 m/s -> along = -1 (V*H units)
    np.testing.assert_allclose(f[0, 0], -1.0, atol=1e-9)
    np.testing.assert_allclose(f[0, 3], -u0 / V, atol=1e-9)                # current along goal dir
    assert f[0, 5] == 0.0
    f2 = rollout_features(vel, pos, goal, 0.0, V, 50e3, 1e3, 4, [6 * 3600.0], 1800.0).reshape(4, N_PER)
    assert f2[0, 5] == 1.0 and f2[2, 5] == 1.0                             # drifted out of the east edge


def test_rollout_stops_at_goal():
    vel = lambda x, y, t: (np.zeros_like(x), np.zeros_like(x))
    pos, goal = np.array([10e3, 10e3]), np.array([12e3, 10e3])
    f = rollout_features(vel, pos, goal, 0.0, 0.25, 50e3, 1e3, 8, [9 * 3600.0], 1800.0).reshape(8, N_PER)
    L = 0.25 * 9 * 3600.0
    assert f[0, 0] * L < 1.5e3 and f[0, 2] * L == pytest.approx(2e3 - np.linalg.norm(goal - pos - [f[0, 0] * L, 0]))


def test_true_uses_future_time_and_pred_uses_no_true_field():
    """Double gyre (time-varying): true look-ahead depends on future field; pred equals a
    rollout on the coarse map plus the local residual (no extra information)."""
    c = cfg("true_field")
    env = GliderEnv(c, "val", kind="double_gyre")
    env.reset(seed=0, options={"map_seed": 10001})
    f_true = env.lookahead.features(env)
    frozen = lambda x, y, t: env.task.field.velocity(x, y, env.state.t)
    s = env.state
    la = c["env"]["lookahead"]
    f_frozen = rollout_features(frozen, s.pos, env.task.goal, s.t, env.V, env.size, c["domain"]["goal_radius_m"],
                                8, [h * 3600 for h in la["horizons_h"]], la["substep_s"])
    assert not np.allclose(f_true, f_frozen)
    ep = GliderEnv(cfg("pred"), "val", kind="double_gyre")
    ep.reset(seed=0, options={"map_seed": 10001})
    f_pred = ep.lookahead.features(ep)
    assert f_pred.shape == f_true.shape and not np.allclose(f_pred, f_true)
    assert np.isfinite(f_pred).all()


def test_pred_reads_only_coarse_map_and_local_reading():
    """pred must not query the true field beyond what the observation already holds."""
    env = GliderEnv(cfg("pred"), "val")
    env.reset(seed=0, options={"map_seed": 10002})
    ref = env.lookahead.features(env)
    def forbidden(*a, **k):
        raise AssertionError("pred look-ahead queried the true field")
    env.task.field.velocity = forbidden
    np.testing.assert_array_equal(env.lookahead.features(env), ref)
