"""Generate block diagrams and model figures (PNG) into deliverables/assets/. Source of every figure is this script.
Run: python deliverables/diagrams/make_diagrams.py"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "deliverables" / "assets"
OUT.mkdir(exist_ok=True)
NAVY, TEAL, ORANGE, GREY, LIGHT = "#12355B", "#1B8A8F", "#E07A1F", "#5C6670", "#EAF1F7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})


_BOXES = []


def box(ax, x, y, w, h, text, fc=LIGHT, ec=NAVY, fs=12, bold=False):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.6)
    ax.add_patch(p)
    t = ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=NAVY, fontweight="bold" if bold else "normal", linespacing=1.15)
    _BOXES.append((t, p, text))


def arrow(ax, p, q, text="", color=GREY, off=(0, 0.1), fs=12, rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14, lw=1.6, color=color, connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], text, ha="center", va="bottom", fontsize=fs, color=color)


def canvas(w, h):
    _BOXES.clear()
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()
    for t, p, text in _BOXES:
        tb, pb = t.get_window_extent(rend), p.get_window_extent(rend)
        if tb.x0 < pb.x0 + 2 or tb.x1 > pb.x1 - 2 or tb.y0 < pb.y0 + 2 or tb.y1 > pb.y1 - 2:
            print("WARNING text overflows its box in", name, ":", text.replace("\n", " / "))
    fig.savefig(OUT / name, dpi=200, bbox_inches="tight", pad_inches=0.08); plt.close(fig)


W, H = 2.75, 1.3
C1, C2 = 0.0, 3.65


def control_loop():
    fig, ax = canvas(6.4, 6.2)
    box(ax, C1, 4.6, W, 1.5, "Controller\nstraight, compensated,\nplanner, plain RL (PPO),\nresidual RL (hybrid)", fc="#E3F4F4", ec=TEAL)
    box(ax, C2, 4.6, W, 1.5, "Glider motion\nheading, glide angle,\nRK2 10-min step,\nhidden current")
    box(ax, C1, 2.7, W, H, "Observation\ngoal frame, local current,\npatch, coarse map")
    box(ax, C2, 2.7, W, H, "State\nposition, time,\nenergy used")
    box(ax, C1, 0.7, W, H, "Reward (RL only)\n-time, -energy,\n+ progress, + goal bonus")
    arrow(ax, (C1 + W, 5.35), (C2, 5.35)); ax.text((C1 + W + C2) / 2, 5.0, "action", ha="center", fontsize=12, color=GREY)
    arrow(ax, (C2 + W / 2, 4.6), (C2 + W / 2, 4.0))
    arrow(ax, (C2, 3.35), (C1 + W, 3.35))
    arrow(ax, (C1 + W / 2, 4.0), (C1 + W / 2, 4.6))
    arrow(ax, (C2 + 0.6, 2.7), (C1 + W - 0.2, 1.55), color=ORANGE); ax.text(C2 + 0.2, 1.9, "outcome", fontsize=12, color=ORANGE)
    ax.text(C2, 0.95, "Only the two RL\ncontrollers learn.", fontsize=12, color=GREY, va="center")
    save(fig, "diag_control_loop.png")


def energy_flow():
    fig, ax = canvas(6.4, 6.0)
    box(ax, C1, 4.5, W, H, "Glide angle (action 2)\n18.9 to 27.2 degrees", fc="#E3F4F4", ec=TEAL)
    box(ax, C2, 4.5, W, H, "Steady-glide polar\n(Leonard & Graver)\nspeed V(glide angle)")
    box(ax, C2, 2.7, W, 1.5, "Horizontal speed\nv_h = V cos(angle)\ncycle time\n2d / (V sin(angle))")
    box(ax, C1, 2.7, W, 1.5, "Cycle energy\n(structure from\nYang et al.)\nhotel + fixed + pump")
    box(ax, C1, 0.5, 6.4, 1.2, "Each 10-minute step: move at v_h and\nspend the cycle-averaged power")
    arrow(ax, (C1 + W, 5.15), (C2, 5.15)); arrow(ax, (C2 + W / 2, 4.5), (C2 + W / 2, 4.2)); arrow(ax, (C2, 3.45), (C1 + W, 3.45))
    arrow(ax, (C1 + W / 2, 2.7), (C1 + W / 2, 1.7))
    ax.text(C1, 3.75, "", fontsize=12)
    save(fig, "diag_energy_model.png")


def rl_pipeline():
    fig, ax = canvas(6.4, 6.4)
    box(ax, C1, 5.0, W, H, "Map generator\nseed gives eddies or jet,\nstart and goal")
    box(ax, C2, 5.0, W, H, "8 parallel\nenvironments,\n10-minute steps")
    box(ax, C2, 3.4, W, H, "Observation\nnormalisation\n(VecNormalize)")
    box(ax, C1, 3.4, W, H, "PPO network\n128 x 128 units", fc="#E3F4F4", ec=TEAL)
    box(ax, C1, 1.8, W, H, "Validation maps\n10000-10099, checked\nevery 200k steps")
    box(ax, C2, 1.8, W, H, "Keep the best\ncheckpoint")
    box(ax, C1, 0.1, 6.4, 1.1, "PPO settings: learning rate decays to 0,\ntarget KL 0.02; 2M steps per run")
    arrow(ax, (C1 + W, 5.65), (C2, 5.65)); arrow(ax, (C2 + W / 2, 5.0), (C2 + W / 2, 4.7)); arrow(ax, (C2, 4.05), (C1 + W, 4.05))
    arrow(ax, (C1 + W / 2, 3.4), (C1 + W / 2, 3.1)); arrow(ax, (C1 + W, 2.45), (C2, 2.45))
    save(fig, "diag_rl_training.png")


SPLITS = [("Train", "map seeds 0-9999\nnew map at every reset", "#E3F4F4"),
          ("Validation", "seeds 10000-10099\ndesign, checkpoints", "#FFF3E6"),
          ("Fresh test 1", "seeds 400000-400199\nbuoyancy study", LIGHT),
          ("Fresh test 2", "seeds 500000-500199\nobservation study", LIGHT),
          ("Fresh test 3", "seeds 700000-700199\nfirst residual run", LIGHT),
          ("Fresh test 4", "seeds 800000-800199\nrepeated residual runs", LIGHT),
          ("Held-out field", "double gyre, same seeds\nnever trained on", "#F3E8F6")]


def eval_protocol():
    fig, ax = canvas(6.4, 6.6)
    pos = [(C1, 5.3), (C2, 5.3), (C1, 3.9), (C2, 3.9), (C1, 2.5), (C2, 2.5), (C1, 1.1)]
    for (t, d, c), (x, y) in zip(SPLITS, pos):
        box(ax, x, y, W, 1.2, f"{t}\n{d}", fc=c)
    box(ax, C2, 1.1, W, 1.2, "Each fresh split is\nevaluated once", fc="white")
    ax.text(C1, 0.45, "All methods run the same maps (paired);\n95% bootstrap over maps.", fontsize=12, color=GREY)
    save(fig, "diag_eval_protocol.png")


def system_overview():
    fig, ax = canvas(6.4, 6.4)
    box(ax, C1, 5.0, W, H, "Map generator\nseed gives currents,\nstart and goal", fc="#FFF3E6", ec=ORANGE)
    box(ax, C2, 5.0, W, H, "Simulator\nmotion (RK2) and\nbuoyancy energy model")
    box(ax, C2, 3.4, W, H, "Environment\nobservation, action,\nreward, termination")
    box(ax, C1, 3.4, W, H, "Controllers\nstraight, rule, planner,\nplain RL, residual RL", fc="#E3F4F4", ec=TEAL)
    box(ax, C1, 1.8, W, H, "Evaluation\npaired maps, fresh splits,\nbootstrap intervals")
    box(ax, C2, 1.8, W, H, "Results\ntables, figures,\nreport and slides")
    box(ax, C1, 0.1, 6.4, 1.1, "Training (RL only): PPO on training maps,\nbest checkpoint chosen on validation maps")
    arrow(ax, (C1 + W, 5.65), (C2, 5.65)); arrow(ax, (C2 + W / 2, 5.0), (C2 + W / 2, 4.7)); arrow(ax, (C2, 4.05), (C1 + W, 4.05))
    arrow(ax, (C1 + W / 2, 3.4), (C1 + W / 2, 3.1)); arrow(ax, (C1 + W, 2.45), (C2, 2.45)); arrow(ax, (C1 + W / 2, 1.2), (C1 + W / 2, 1.8), "", color=ORANGE)
    save(fig, "diag_system.png")


def fields_and_div():
    from glider_rl.fields import make_task
    from glider_rl.utils import load_config
    cfg = load_config()
    L = cfg["domain"]["size_m"]; KM = 1000.0
    n = 60; xs = np.linspace(0, L, n); X, Y = np.meshgrid(xs, xs)
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.9))
    divs = []
    h = 50.0
    for ax, (seed, kind, title) in zip(axs, [(10006, None, None), (10001, None, None), (100000, "double_gyre", None)]):
        t = make_task(seed, cfg, kind)
        u, v = t.field.velocity(X, Y, 0.0)
        ax.contourf(X / KM, Y / KM, np.hypot(u, v), levels=[0, .1, .2, .3, .4, 2], colors=["#fff", "#eef3f8", "#dce7f1", "#c6d8ea", "#adc7e1"])
        ax.streamplot(X / KM, Y / KM, u, v, color="0.4", density=1.0, linewidth=.6, arrowsize=.7)
        ax.plot(*t.start / KM, "ko"); ax.plot(*t.goal / KM, "*", color="gold", mec="k", ms=14)
        ax.set_title({"eddies": "Gaussian eddies + drift", "jet": "Meandering jet", "double_gyre": "Double gyre (held-out)"}[t.kind], fontsize=10)
        ax.set_xlim(0, 50); ax.set_ylim(0, 50); ax.set_aspect("equal"); ax.set_xlabel("x [km]")
        # numerical divergence check at random interior points
        rng = np.random.default_rng(1); px = rng.uniform(5e3, 45e3, 400); py = rng.uniform(5e3, 45e3, 400)
        ux1, _ = t.field.velocity(px + h, py, 0.0); ux0, _ = t.field.velocity(px - h, py, 0.0)
        _, vy1 = t.field.velocity(px, py + h, 0.0); _, vy0 = t.field.velocity(px, py - h, 0.0)
        div = (ux1 - ux0) / (2 * h) + (vy1 - vy0) / (2 * h)
        sp = np.hypot(*t.field.velocity(px, py, 0.0)) / 1e4  # speed / 10 km -> scale ~ 1/s per speed
        divs.append((t.kind, float(np.max(np.abs(div))), float(np.mean(np.hypot(*t.field.velocity(px, py, 0.0))) / 1e4)))
    axs[0].set_ylabel("y [km]")
    fig.suptitle("Example current fields (colour = speed, lines = streamlines; dot = start, star = goal)", fontsize=10)
    fig.savefig(OUT / "fig_fields.png", dpi=200, bbox_inches="tight"); plt.close(fig)
    with open(OUT / "div_check.txt", "w") as fh:
        for k, m, ref in divs:
            fh.write(f"{k},{m:.3e},{ref:.3e}\n")


def glide_polar():
    from glider_rl.energy import glide_model
    from glider_rl.utils import load_config
    cfg = load_config(ROOT / "configs" / "buoyancy.yaml")
    gm = glide_model(cfg)
    g = np.deg2rad(np.linspace(18.9, 27.2, 40))
    pts = [gm.point(x) for x in g]
    fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.4))
    ax[0].plot(np.rad2deg(g), [p.v_h for p in pts], color=NAVY, lw=2)
    ax[0].set_xlabel("glide angle γ [deg]"); ax[0].set_ylabel("horizontal speed v_h [m/s]"); ax[0].grid(alpha=.3)
    ax[1].plot(np.rad2deg(g), [p.j_per_m for p in pts], color=ORANGE, lw=2)
    ax[1].set_xlabel("glide angle γ [deg]"); ax[1].set_ylabel("energy per km [kJ/km]"); ax[1].grid(alpha=.3)
    nom = gm.nom
    for a, y in zip(ax, [nom.v_h, nom.j_per_m]):
        a.plot(np.rad2deg(nom.gamma), y, "o", color="k"); a.annotate("nominal", (np.rad2deg(nom.gamma), y), xytext=(6, -14), textcoords="offset points", fontsize=9)
    fig.tight_layout(); fig.savefig(OUT / "fig_glide_polar.png", dpi=200); plt.close(fig)


def resid_rerun():
    """Per-seed result of the final residual-RL rerun, redrawn with plain titles (data: results/i2_*.csv)."""
    import pandas as pd
    pr_p, sm_p = ROOT / "results" / "i2_per_run.csv", ROOT / "results" / "i2_summary.csv"
    if not pr_p.exists() or not sm_p.exists():
        return
    pr, sm = pd.read_csv(pr_p), pd.read_csv(sm_p)
    sm = sm[sm.status.astype(str).str.startswith("final")]
    ws = [0.0, 1.0, 4.0]; xs = {0.0: 0, 1.0: 1, 4.0: 2}
    fig, ax = plt.subplots(1, 3, figsize=(13.5, 4.6))
    def line(a, m, col, lab, mk, key):
        d = sm[sm.method == m].sort_values("ratio")
        a.plot([xs[r] for r in d.ratio], d[key], marker=mk, color=col, label=lab, lw=1.8, ms=8)
    for a, key, yl in ((ax[0], "glide_mean_deg", "mean glide [deg]"), (ax[1], "success_mean", "success rate")):
        line(a, "compensated", "#1f77b4", "compensated rule", "s", key)
        line(a, "planner_energy", "#8e44ad", "planner (energy-aware)", "^", key)
        line(a, "straight", "#c0392b", "straight line", "v", key)
        a.set_ylabel(yl, fontsize=13)
    jit = {0.0: -0.06, 1.0: 0.0, 4.0: 0.06}
    for a, col in ((ax[0], "glide_mean_deg"), (ax[1], "test_success"), (ax[2], "J_ratio_vs_compensated")):
        for _, r in pr.iterrows():
            a.plot(xs[r.weight_ratio] + jit[r.weight_ratio] + 0.02 * (r.seed - 1), r[col], "o", color="#2e8b3e", ms=7, label="residual RL (hybrid), one dot per seed" if (r.run == pr.run.iloc[0] and a is ax[0]) else None)
    pl = sm[(sm.method == "plain_rl") & (sm.ratio == 1.0)]
    if len(pl):
        ax[0].plot(1, pl.glide_mean_deg.iloc[0], "D", color="#e08a00", ms=9, label="plain RL (PPO), 5 seeds")
        ax[1].plot(1, pl.success_mean.iloc[0], "D", color="#e08a00", ms=9)
    ax[2].axhline(1.0, color="#1f77b4", lw=1.5); ax[2].axhline(0.98, color="grey", lw=1, ls="--")
    ax[2].set_ylabel("J ratio vs compensated rule (paired)", fontsize=13)
    ax[2].text(2.1, 0.9805, "0.98 bar", fontsize=11, color="grey", ha="right", va="bottom")
    for a, t in zip(ax, ("Mean glide", "Success on 200 fresh maps", "Weighted cost against the rule")):
        a.set_xticks([0, 1, 2]); a.set_xticklabels(["0", "1", "4"], fontsize=12); a.set_xlabel("energy weight / time weight", fontsize=13)
        a.set_title(t, fontsize=14); a.tick_params(labelsize=12); a.set_xlim(-0.35, 2.35)
    h, l = ax[0].get_legend_handles_labels()
    fig.legend(h, l, fontsize=12, loc="lower center", ncol=5, frameon=False)
    fig.suptitle("Residual RL (hybrid) rerun, fresh maps 800000-800199: every run", fontsize=15)
    fig.tight_layout(rect=(0, 0.07, 1, 1)); fig.savefig(OUT / "fig_resid_rerun.png", dpi=170); plt.close(fig)


if __name__ == "__main__":
    system_overview(); control_loop(); energy_flow(); rl_pipeline(); eval_protocol(); fields_and_div(); glide_polar(); resid_rerun()
    print("diagrams written to", OUT)
