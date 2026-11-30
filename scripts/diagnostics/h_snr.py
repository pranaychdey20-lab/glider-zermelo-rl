"""glide diagnosis: signal-to-noise of the glide policy gradient (validation maps 10000-10049).
Split mode (heading = compensated crab heading, agent sets glide). Glide action a_t = mu + sigma*eps_t, eps ~ N(0,1),
i.i.d. per step (what a Gaussian PPO policy does). Per step: return-to-go G_t (gamma=0.99 and 1.0).
Advantage proxy A_t = G_t - mean_k G_t over the K episodes on the same map at the same step (a strong baseline).
Policy-gradient sample for the glide mean: g_t = A_t * eps_t / sigma. We report mean, std and the number of steps
needed for a 2-sigma sign-correct estimate: n2 = (2*std/mean)^2."""
import copy, csv
from multiprocessing import Pool
import numpy as np
from glider_rl.utils import load_config, RESULTS_DIR, split_seeds
from glider_rl.env import GliderEnv

BASE = load_config("configs/buoyancy.yaml")
MAPS = split_seeds(BASE, "val")[:50]
K, SIG = 8, 0.5

def job(args):
    mp, we, mu = args
    cfg = copy.deepcopy(BASE); cfg["env"]["reward"]["w_energy"] = we; cfg["env"]["action_mode"] = "split"
    env = GliderEnv(cfg, map_seeds=MAPS)
    rng = np.random.default_rng(int(mp) * 7 + int(we * 10))
    eps_l, rew_l = [], []
    for k in range(K):
        env.reset(seed=int(mp), options={"map_seed": int(mp)})
        e, rs = [], []
        while True:
            x = rng.normal(); e.append(x)
            _, r, term, trunc, _ = env.step(np.array([mu + SIG * x]))
            rs.append(r)
            if term or trunc: break
        eps_l.append(np.array(e)); rew_l.append(np.array(rs))
    out = {}
    for gam in (0.99, 1.0):
        Gs = []
        for rs in rew_l:
            G = np.zeros(len(rs)); acc = 0.0
            for t in range(len(rs) - 1, -1, -1):
                acc = rs[t] + gam * acc; G[t] = acc
            Gs.append(G)
        T = max(len(g) for g in Gs)
        pad = np.full((K, T), np.nan)
        for i, g in enumerate(Gs): pad[i, :len(g)] = g
        base = np.nanmean(pad, 0)
        out[gam] = np.concatenate([(Gs[i] - base[:len(Gs[i])]) * eps_l[i] / SIG for i in range(K)])
    return we, mu, out

if __name__ == "__main__":
    jobs = [(int(m), we, mu) for we in (1.0, 4.0) for mu in (0.0,) for m in MAPS]
    with Pool(2) as p:
        res = p.map(job, jobs, chunksize=2)
    rows = []
    for we in (1.0, 4.0):
        for gam in (0.99, 1.0):
            g = np.concatenate([o[gam] for w, mu, o in res if w == we])
            mean, sd = float(g.mean()), float(g.std())
            rows.append({"w_energy": we, "gamma": gam, "mu_action": 0.0, "sigma": SIG, "n_steps": g.size,
                         "grad_mean": mean, "grad_std": sd, "grad_se": sd / np.sqrt(g.size), "t_stat": mean / (sd / np.sqrt(g.size)),
                         "steps_for_2sigma": (2 * sd / mean) ** 2 if mean != 0 else np.inf})
    with open(RESULTS_DIR / "h_glide_snr.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows: print(r)
