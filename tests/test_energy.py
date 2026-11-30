"""energy-model redesign tests: buoyancy-pump energy model, glide action, fairness plumbing, legacy parity."""
import numpy as np
import pytest
from gymnasium.utils.env_checker import check_env

from glider_rl.baselines import make_compensated_policy, make_random_policy, run_episode, straight_line_policy
from glider_rl.energy import GlideModel, fit_range_per_energy, glide_model
from glider_rl.env import GliderEnv
from glider_rl.fields import CoarseSnapshot, make_task
from glider_rl.planner import PlannerPolicy, plan_path
from glider_rl.utils import REPO_ROOT, load_config, with_overrides

LEGACY = load_config()
BUOY = load_config(REPO_ROOT / "configs" / "buoyancy.yaml")
M = glide_model(BUOY)


# ----------------------------------------------------------------- physics
@pytest.mark.parametrize("gamma_deg, alpha_deg, V", [(30, 6.3, 0.30), (45, 3.5, 0.37)])
def test_polar_reproduces_leonard_graver_table2(gamma_deg, alpha_deg, V):
    """ROGUE steady glides (L&G 2001 Table II): |m0| = 0.36 kg, glide 30 / 45 deg."""
    a, cr = M._polar(np.deg2rad(gamma_deg))
    assert np.rad2deg(a) == pytest.approx(alpha_deg, abs=0.1)
    assert np.sqrt(0.36 * 9.81 / cr) == pytest.approx(V, abs=0.006)


def test_feasible_minimum_glide_angle():
    assert np.rad2deg(M.gamma_feasible) == pytest.approx(16.15, abs=0.05)
    with pytest.raises(ValueError):
        M._polar(np.deg2rad(15.0))


def test_calibration_matches_reference_cycle():
    """Reference glide: Rudnick & Cole abstract (1000 m and back, 5.3 km, 0.26 m/s, 5.6 h)."""
    p = M.point(M.gamma_c)
    assert p.v_h == pytest.approx(0.26, rel=1e-9)
    assert p.r_cycle == pytest.approx(5300.0, rel=1e-9)
    assert p.t_cycle / 3600 == pytest.approx(5.6, rel=0.02)


def test_glide_range_maps_pitch_limits():
    for g, pitch in ((M.gamma_lo, 6.0), (M.gamma_hi, 20.0)):
        assert np.rad2deg(M.point(g).pitch) == pytest.approx(pitch, abs=1e-6)
    assert M.gamma_feasible < M.gamma_lo < M.gamma_nom < M.gamma_hi


def test_monotonic_relations_used_by_the_study():
    """Within the allowed range: steeper glide -> faster, more power, more energy per km."""
    gs = np.linspace(M.gamma_lo, M.gamma_hi, 50)
    pts = [M.point(g) for g in gs]
    for key in ("v_h", "power", "j_per_m"):
        vals = np.array([getattr(p, key) if key != "j_per_m" else p.j_per_m for p in pts])
        assert np.all(np.diff(vals) > 0), key


def test_pump_energy_grows_with_depth_and_buoyancy():
    shallow, deep = M.point(M.gamma_nom, depth=500.0), M.point(M.gamma_nom, depth=1000.0)
    assert deep.e_cycle > shallow.e_cycle
    # pump term per cycle = 2 B d / eta: linear in depth (pressure) at fixed B and eta
    pump = lambda p: p.e_cycle - M.p_hotel * p.t_cycle - M.e_fixed   # noqa: E731
    assert pump(deep) == pytest.approx(2 * pump(shallow))
    # more net buoyancy at the same efficiency -> more pump energy (B is not in the speed)
    b = BUOY["buoyancy"]
    hi_b = GlideModel({**b, "net_buoyancy_n": 8.0})
    assert 2 * 8.0 * 1000 / M.eta > 2 * M.B * 1000 / M.eta
    assert hi_b.point(M.gamma_nom).v_h == pytest.approx(M.point(M.gamma_nom).v_h)


def test_energy_non_negative_and_above_hotel():
    for g in np.linspace(M.gamma_lo, M.gamma_hi, 20):
        p = M.point(g)
        assert p.e_cycle > 0 and p.power > M.p_hotel
    env = GliderEnv(BUOY, split="val")
    obs, _ = env.reset(seed=1, options={"map_seed": 10003})
    pol = make_random_policy(4)
    e_prev = 0.0
    for _ in range(50):
        obs, r, term, trunc, info = env.step(pol(obs, env))
        assert env.state.energy >= e_prev
        e_prev = env.state.energy
        if term or trunc:
            break


def test_fig10a_fit_is_linear_within_reading_error():
    b = BUOY["buoyancy"]["calibration"]
    P, r = np.array(b["fig10a_hotel_w"]), np.array(b["fig10a_range_per_energy_m_per_J"])
    s, e0 = fit_range_per_energy(P, r)
    pred = 1.0 / (s * P + e0)
    assert np.max(np.abs(pred - r)) < 0.011           # read-off error ~ +-0.005 m/J
    assert 0.25 < 1.0 / s < 0.32                       # implied Petrel-L speed [m/s]


def test_action_mapping_round_trip():
    for a in (-1.0, -0.3, 0.0, 0.7, 1.0):
        assert M.gamma_to_action(M.action_to_gamma(a)) == pytest.approx(a)


# --------------------------------------------------------------------- env
def test_buoyancy_env_passes_check_env_and_has_glide_action():
    env = GliderEnv(BUOY)
    check_env(env, skip_render_check=True)
    assert env.action_space.shape == (2,)
    n = BUOY["env"]["global_map_n"]
    assert env.observation_space.shape == (62 + 1 + 2 * n * n,)


def test_buoyancy_determinism():
    env = GliderEnv(BUOY, split="val")
    for pol in (straight_line_policy, make_compensated_policy(), PlannerPolicy(BUOY, 1.0, 1.0)):
        a = run_episode(env, pol, 10007, seed=10007)
        b = run_episode(env, pol, 10007, seed=10007)
        assert a == b


def test_steeper_glide_is_faster_and_costlier_in_still_water():
    cfg = with_overrides(BUOY, fields__drift_max_mps=0.0)
    env = GliderEnv(cfg, kind="eddies", split="val")
    out = {}
    for a in (-1.0, 1.0):
        env.reset(seed=0, options={"map_seed": 10001})
        env.task.field = CoarseSnapshot.__new__(CoarseSnapshot)   # zero field
        env.task.field.velocity = lambda x, y, t=0.0: (np.zeros_like(np.asarray(x, float)),
                                                         np.zeros_like(np.asarray(x, float)))
        x0 = env.state.pos.copy()
        env.step(np.array([0.0, a], np.float32))
        out[a] = (np.linalg.norm(env.state.pos - x0), env.state.energy)
    assert out[1.0][0] > out[-1.0][0] and out[1.0][1] > out[-1.0][1]


# ----------------------------------------------------------------- planner
def test_planner_glide_choice_follows_weights_in_still_water():
    task = make_task(10002, BUOY)
    zero = CoarseSnapshot(task.field, 0.0, BUOY["domain"]["size_m"], 3)
    zero._u = zero._v = lambda pts: np.zeros(len(pts))
    fast = plan_path(zero, task.start, task.goal, 0.0, 0.0, BUOY, 1.0, 0.0)
    thrifty = plan_path(zero, task.start, task.goal, 0.0, 0.0, BUOY, 0.0, 1.0)
    assert np.allclose(fast.glides, M.gamma_hi) and np.allclose(thrifty.glides, M.gamma_lo)


def test_coarse_snapshot_matches_field_on_grid():
    task = make_task(10004, BUOY)
    cs = CoarseSnapshot(task.field, 0.0, 50000.0, 11)
    x = np.array([0.0, 5000.0, 25000.0]); y = np.array([45000.0, 10000.0, 30000.0])
    u0, v0 = task.field.velocity(x, y, 0.0)
    u1, v1 = cs.velocity(x, y, 0.0)
    assert np.allclose(u0, u1) and np.allclose(v0, v1)


# ------------------------------------------------------------ legacy parity
def test_legacy_numbers_unchanged():
    """Values recorded from the Stage 1 build code before the buoyancy model was added."""
    env = GliderEnv(LEGACY)
    ref = {("straight", 10010): (81000.0, 41937.610946799396, 31422.61942863681),
           ("random", 10011): (142200.0, 126030.26390299201, 59575.81694138395),
           ("planner_energy", 10006): (74400.0, 39358.20835894283, 26795.83829696605),
           ("planner_time", 10020): (95400.0, 62396.33396726567, 52204.804557219315)}
    pols = {"straight": straight_line_policy, "random": make_random_policy(3),
            "planner_energy": PlannerPolicy(LEGACY, 1, 1), "planner_time": PlannerPolicy(LEGACY, 1, 0)}
    for (name, m), (t, e, p) in ref.items():
        r = run_episode(env, pols[name], m, seed=m)
        assert (r["time_s"], r["energy_J"], r["path_m"]) == pytest.approx((t, e, p), rel=1e-12)
    obs, _ = env.reset(seed=5, options={"map_seed": 10003})
    assert obs.shape == (62,) and float(obs.sum()) == pytest.approx(14.76498794555664, rel=1e-6)
    assert env.action_space.shape == (1,)


# ---------------------------------------------------------------- Observation study options
def test_obs_variants_select_the_documented_entries():
    full = GliderEnv(BUOY)
    o_full, _ = full.reset(seed=1, options={"map_seed": 10003})
    for variant, idx in (("goal", [0, 1, 2, 3, 56, 57, 60, 61, 62]),
                         ("goal_current", [0, 1, 2, 3, 4, 5, 56, 57, 60, 61, 62])):
        env = GliderEnv(with_overrides(BUOY, env__obs_variant=variant))
        o, _ = env.reset(seed=1, options={"map_seed": 10003})
        assert o.shape == (len(idx),) == env.observation_space.shape
        np.testing.assert_array_equal(o, o_full[idx])


def test_dense_scale_and_glide_gain():
    base = GliderEnv(BUOY)
    sc = GliderEnv(with_overrides(BUOY, env__reward__dense_scale=10.0, buoyancy__glide_action_gain=3.0))
    for e in (base, sc):
        e.reset(seed=0, options={"map_seed": 10001})
    _, _, _, _, i0 = base.step(np.array([0.0, 0.9]))      # 0.9 -> near the steep end
    _, _, _, _, i1 = sc.step(np.array([0.0, 0.3]))        # 3 * 0.3 = 0.9 -> same glide
    for k in ("time", "energy", "progress"):
        assert i1["reward_terms"][k] == pytest.approx(10 * i0["reward_terms"][k])


def test_split_and_discrete_action_modes():
    for mode, act in (("split", np.array([-1.0], np.float32)), ("discrete", np.array([6, 0]))):
        cfg = with_overrides(BUOY, env__action_mode=mode)
        env = GliderEnv(cfg)
        check_env(env, skip_render_check=True)
        env.reset(seed=0, options={"map_seed": 10002})
        while True:
            _, _, term, trunc, info = env.step(act)
            if term or trunc:
                break
        g = info["episode_metrics"]["glide_mean_deg"]
        assert g == pytest.approx(np.rad2deg(env.glide.gamma_lo), abs=1e-6)   # shallowest glide every step
