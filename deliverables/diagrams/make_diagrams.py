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
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})


def box(ax, x, y, w, h, text, fc=LIGHT, ec=NAVY, fs=10.5, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=NAVY,
            fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, p, q, text="", color=GREY, off=(0, 0.12), fs=9, rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14, lw=1.6, color=color,
                                 connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], text, ha="center", va="bottom",
                fontsize=fs, color=color)


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


def control_loop():
    fig, ax = canvas(11, 5.2)
    box(ax, 0.3, 3.4, 2.6, 1.2, "Current field\n$\\psi(x,y,t)$ → $(u,v)$\n(not known to the agent\nexcept through sensing)", fc="#FFF3E6", ec=ORANGE)
    box(ax, 4.0, 3.4, 2.8, 1.2, "Glider kinematics\nheading $h$, glide angle $\\gamma$\nRK2, 10-min step", bold=True)
    box(ax, 7.9, 3.4, 2.8, 1.2, "State\nposition $(x,y)$, time,\nenergy used")
    box(ax, 7.9, 1.5, 2.8, 1.2, "Observation builder\n(goal-frame, local current,\npatch, coarse map)")
    box(ax, 4.0, 1.5, 2.8, 1.2, "Controller\nstraight / compensated /\nplanner / PPO policy", fc="#E3F4F4", ec=TEAL, bold=True)
    box(ax, 0.3, 1.5, 2.6, 1.2, "Reward\n$-w_t\\,dt-w_e\\,E$\n+ shaping + terminal")
    arrow(ax, (2.9, 4.0), (4.0, 4.0), "$u,v$")
    arrow(ax, (6.8, 4.0), (7.9, 4.0))
    arrow(ax, (9.3, 3.4), (9.3, 2.7))
    arrow(ax, (7.9, 2.1), (6.8, 2.1), "obs")
    arrow(ax, (5.4, 2.7), (5.4, 3.4), "action: $\\Delta h$, $\\gamma$", off=(1.0, -0.1))
    arrow(ax, (4.2, 3.4), (2.0, 2.7), "step outcome", color=ORANGE, off=(-0.5, 0.1))
    arrow(ax, (2.9, 2.1), (4.0, 2.1), "PPO update", color=ORANGE)
    ax.text(0.3, 0.7, "PPO updates the policy from the reward; the baselines have no learning.\n"
            "plain RL (PPO) and the planner receive the same information (11×11 coarse map + local current).",
            fontsize=9.5, color=GREY)
    fig.savefig(OUT / "diag_control_loop.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def energy_flow():
    fig, ax = canvas(11, 4.2)
    box(ax, 0.2, 1.6, 2.0, 1.2, "Glide angle\n$\\gamma\\in[18.9^\\circ,27.2^\\circ]$\n(action 2)", fc="#E3F4F4", ec=TEAL)
    box(ax, 2.7, 1.6, 2.4, 1.2, "Steady-glide polar\n(Leonard & Graver)\n$V(\\gamma)$, $\\alpha(\\gamma)$")
    box(ax, 5.6, 2.5, 2.4, 1.1, "$v_h=V\\cos\\gamma$\n$t_{cyc}=2d/(V\\sin\\gamma)$")
    box(ax, 5.6, 0.8, 2.4, 1.1, "$E_{cyc}=P_h t_{cyc}+E_{fix}+\\frac{2Bd}{\\eta}$\n(Yang et al. structure)")
    box(ax, 8.5, 1.6, 2.3, 1.2, "Per step:\nmove at $v_h$, spend\n$P(\\gamma)\\,dt$", bold=True)
    arrow(ax, (2.2, 2.2), (2.7, 2.2)); arrow(ax, (5.1, 2.4), (5.6, 2.9)); arrow(ax, (5.1, 2.0), (5.6, 1.4))
    arrow(ax, (8.0, 3.0), (8.5, 2.5)); arrow(ax, (8.0, 1.4), (8.5, 1.9))
    ax.text(0.2, 0.15, "Steeper glide: faster over ground but more pump strokes per kilometre → a time-energy trade-off.",
            fontsize=9.5, color=GREY)
    fig.savefig(OUT / "diag_energy_model.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def rl_pipeline():
    fig, ax = canvas(11, 4.6)
    box(ax, 0.2, 2.9, 2.3, 1.1, "Map generator\nseed → eddies / jet\n+ start, goal")
    box(ax, 3.0, 2.9, 2.3, 1.1, "Vectorised env\n8 copies,\n10-min steps", bold=True)
    box(ax, 5.8, 2.9, 2.3, 1.1, "VecNormalize\n(obs only)")
    box(ax, 8.6, 2.9, 2.2, 1.1, "PPO actor-critic\nMLP 128×128", fc="#E3F4F4", ec=TEAL, bold=True)
    box(ax, 5.8, 0.9, 2.3, 1.1, "Validation maps\n10000–10099\nevery 200k steps")
    box(ax, 8.6, 0.9, 2.2, 1.1, "Keep best\ncheckpoint\n(val_model.zip)", bold=True)
    box(ax, 3.0, 0.9, 2.3, 1.1, "PPO settings:\nLR decay to 0,\ntarget KL 0.02")
    arrow(ax, (2.5, 3.45), (3.0, 3.45)); arrow(ax, (5.3, 3.45), (5.8, 3.45)); arrow(ax, (8.1, 3.45), (8.6, 3.45))
    arrow(ax, (9.7, 2.9), (9.7, 2.0)); arrow(ax, (8.6, 1.45), (8.1, 1.45))
    ax.text(0.2, 0.2, "2 M steps per run; 5 training seeds at the main weight, 3 at each other weight.", fontsize=9.5, color=GREY)
    fig.savefig(OUT / "diag_rl_training.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def eval_protocol():
    fig, ax = canvas(11, 3.6)
    items = [("train\nseeds 0–9999\n(sampled each reset)", "#E3F4F4"), ("validation\n10000–10099\nchoose checkpoint,\nconfiguration", "#FFF3E6"),
             ("fresh test 1 (buoyancy study)\n400000–400199\nevaluated once", LIGHT), ("fresh test 2 (observation study)\n500000–500199\nevaluated once", LIGHT),
             ("held-out field\ndouble gyre\n(never trained on)", "#F3E8F6")]
    for i, (t, c) in enumerate(items):
        box(ax, 0.2 + i * 2.15, 1.3, 2.0, 1.6, t, fc=c, fs=9.5)
    ax.text(0.2, 0.5, "Paired maps: every method and every plain RL (PPO) seed runs the same maps. Time and energy are compared only on maps all methods solve.\n"
            "Uncertainty: 95% percentile bootstrap over maps (2000 resamples); plain RL (PPO) also reported as mean ± std over training seeds.",
            fontsize=9.3, color=GREY)
    fig.savefig(OUT / "diag_eval_protocol.png", dpi=200, bbox_inches="tight"); plt.close(fig)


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


if __name__ == "__main__":
    control_loop(); energy_flow(); rl_pipeline(); eval_protocol(); fields_and_div(); glide_polar()
    print("diagrams written to", OUT)
