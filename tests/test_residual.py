"""residual RL follow-up (first run) tests: residual RL mode on the compensated rule, zero-initialised policy, gamma-correct shaping."""
import numpy as np
import pytest
from gymnasium.utils.env_checker import check_env

from glider_rl.baselines import make_compensated_policy, run_episode
from glider_rl.env import GliderEnv
from glider_rl.utils import REPO_ROOT, load_config, with_overrides

BUOY = load_config(REPO_ROOT / "configs" / "buoyancy.yaml")
RES = with_overrides(BUOY, env__action_mode="residual")


def test_residual_env_passes_check_env():
    env = GliderEnv(RES)
    assert env.action_space.shape == (2,)
    check_env(env, skip_render_check=True)


@pytest.mark.parametrize("weights", [(1.0, 1.0), (2.0, 0.0), (0.4, 1.6)])
def test_zero_residual_reproduces_compensated_rule(weights):
    wt, we = weights
    cfg_r = with_overrides(RES, env__reward__w_time=wt, env__reward__w_energy=we)
    cfg_c = with_overrides(BUOY, env__reward__w_time=wt, env__reward__w_energy=we)
    for m in (10000, 10003):
        a = run_episode(GliderEnv(cfg_r), lambda o, env: np.zeros(2, np.float32), m, seed=m)
        b = run_episode(GliderEnv(cfg_c), make_compensated_policy(wt, we, True), m, seed=m)
        for k in ("time_s", "energy_J", "steps", "glide_mean_deg", "reason"):
            assert a[k] == pytest.approx(b[k], rel=1e-5) if not isinstance(a[k], str) else a[k] == b[k]


def test_residual_is_bounded():
    env = GliderEnv(with_overrides(RES, env__residual_heading_deg=15.0, env__residual_glide_deg=4.0))
    env.reset(seed=0, options={"map_seed": 10001})
    m = env.glide
    for a in ([1.0, 1.0], [-1.0, -1.0], [5.0, -7.0]):
        base = env.rule_action()
        c = env._to_continuous(np.array(a, np.float32))
        dturn_deg = np.rad2deg((c[0] - base[0]) * env.max_turn)
        assert abs(dturn_deg) <= 15.0 + 1e-6
        dg = np.rad2deg(m.action_to_gamma(c[1]) - m.action_to_gamma(base[1]))
        assert abs(dg) <= 4.0 + 1e-6
        assert m.gamma_lo - 1e-9 <= m.action_to_gamma(c[1]) <= m.gamma_hi + 1e-9
    # a full positive glide residual from mid-range moves the glide by exactly +4 deg
    env.base_rule = lambda o, e: np.array([0.0, 0.0], np.float32)
    c = env._to_continuous(np.array([0.0, 1.0], np.float32))
    assert np.rad2deg(m.action_to_gamma(c[1]) - m.action_to_gamma(0.0)) == pytest.approx(4.0, abs=1e-6)


def test_residual_needs_buoyancy():
    with pytest.raises(ValueError):
        GliderEnv(with_overrides(load_config(), env__action_mode="residual"))


def test_potential_shaping_is_gamma_correct():
    g = 0.999
    env = GliderEnv(with_overrides(BUOY, env__reward__potential_gamma=g))
    env.reset(seed=0, options={"map_seed": 10000})
    k = env.cfg["env"]["reward"]["k_progress"]
    disc, phis = 0.0, [-env.dist() / env.d0]
    for t in range(40):
        _, _, term, trunc, info = env.step(np.array([0.3, 0.0], np.float32))
        phis.append(-env.dist() / env.d0)
        r = info["reward_terms"]["progress"]
        assert r == pytest.approx(k * (g * phis[-1] - phis[-2]), abs=1e-12)
        disc += g**t * r
        if term or trunc:
            break
    # discounted sum telescopes to k (g^N Phi_N - Phi_0)
    assert disc == pytest.approx(k * (g ** len(phis[1:]) * phis[-1] - phis[0]), abs=1e-9)
    # default (null) keeps the old undiscounted progress term
    env0 = GliderEnv(BUOY)
    env0.reset(seed=0, options={"map_seed": 10000})
    d0 = env0.dist()
    _, _, _, _, info = env0.step(np.array([0.3, 0.0], np.float32))
    assert info["reward_terms"]["progress"] == pytest.approx(k * (d0 - env0.dist()) / env0.d0)


def test_zero_init_action_gives_zero_mean(tmp_path, monkeypatch):
    import torch
    from glider_rl import train as T
    monkeypatch.setattr(T, "RESULTS_DIR", tmp_path)
    cfg = with_overrides(RES, ppo__zero_init_action=True, ppo__n_envs=1, ppo__n_steps=64, ppo__batch_size=64,
                         ppo__val_every=0, ppo__learning_rate=0.0)
    out = T.train(cfg, 0, "zi", 64)
    from stable_baselines3 import PPO
    model = PPO.load(out / "model.zip", device="cpu")
    obs = np.random.default_rng(0).normal(size=(5, model.observation_space.shape[0])).astype(np.float32)
    act, _ = model.predict(obs, deterministic=True)
    assert np.allclose(act, 0.0)
    assert torch.all(model.policy.action_net.weight == 0)
