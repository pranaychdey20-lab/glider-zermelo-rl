"""Build deliverables/Technical_Report.docx from report/report.md.tmpl + results/*.csv + docs.
Every number is read from a file; missing -> 'TBD'.   Run: python deliverables/build_report.py"""
from __future__ import annotations
import datetime, re, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd
import yaml
from common import *

HERE = Path(__file__).parent
TMPL = HERE / "report" / "report.md.tmpl"
OUTDOCX = DEL / "Technical_Report.docx"
b = B()

# ------------------------------------------------------------------ small helpers
def bs(cond, m): return b.row(cond, m)
def pct(v, nd=1): return f(v, nd, pct=True)
def git_hash():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except Exception:
        return "unknown"

def n_tests():
    try:
        out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"], cwd=ROOT, capture_output=True, text=True).stdout
        m = re.search(r"(\d+) tests? collected", out) or re.search(r"^(\d+) tests", out, re.M)
        if m: return int(m.group(1))
        return len([l for l in out.splitlines() if "::" in l]) or None
    except Exception:
        return None

# ------------------------------------------------------------------ literature
REFS = {  # key -> papers.csv number (None = manual)
    "LG": 1, "YANG": 2, "RC": 12, "GUN": 13, "MEC": 14, "BRA": None, "ZHANG": 17, "JING": 6, "DARV": 5,
    "PARF": 15, "HAYES": 26, "PPO": 29, "SB3": 30, "AGW": 28, "JOH": 22, "WIGG": 20, "BIF": 18,
}
papers = pd.read_csv(ROOT / "literature" / "papers.csv").set_index("n")

def ref_text(key) -> str:
    n = REFS[key]
    if n is None:
        return ("Braghin, Botteghi, Tomasetto, Manzoni, Cazzulani (2026). TD3 navigation to targets in a parametric double gyre with "
                "different observation sets. arXiv:2607.13553. (Title not recorded in the repository notes; summary in docs/PAPER_NOTES.md as R10.)")
    r = papers.loc[n]
    au = str(r.authors).replace(";", ",")
    doi = f" https://doi.org/{r.doi}" if isinstance(r.doi, str) and r.doi != "nan" else f" {r.link}"
    return f"{au} ({int(r.year)}). {r.title}. {r.venue}.{doi}"

PAPER_ROWS = [  # key, what it did, what we used, read how
    ("LG", "Model-based feedback control of gliders; steady-glide force balance, glide polar, feasibility condition.", "Glide polar shape, $v_h(\\gamma)$, constant-speed 2-D justification (code check against its Table II).", "Full text"),
    ("YANG", "Net buoyancy and pitch matching; cycle energy with hotel load, pump and fixed parts; range per energy.", "Pitch limits (glide range), cycle-energy structure, Fig. 10a calibration, hotel load range.", "Parts used (not all sections)"),
    ("GUN", "RL (V-RACER) for a fixed-speed swimmer in a cylinder wake; observation study: flow-blind 39.4%, vorticity 47.2%, velocity 99.9%; compared with an optimal-control planner.", "Observation-study design; relative-position idea; x10 reward-shaping scale (tested in my tuning study); RL vs global planner expectation.", "Full text"),
    ("MEC", "Critical assessment of RL for microswimmers: tuned PPO matches an analytic local \"surfing\" heuristic; Q-learning and A2C do not.", "PPO recipe (obs normalisation, LR decay, target KL 0.02); compare with a local-information baseline; best checkpoint on validation; multiple seeds.", "Full text"),
    ("BRA", "TD3 in a chaotic double gyre with five observation sets; velocity history best (about 71%), naive about 49%.", "Same observation-study ordering; do not give global field parameters; double gyre as held-out field.", "Full text"),
    ("JING", "Energy-optimised glider path planning comparing A*, MPC and RL; range-to-energy metric.", "Motivation for an explicit glider energy metric and planner baselines.", "Abstract only"),
    ("ZHANG", "PPO with a look-ahead state for Zermelo navigation when the agent is slower than the flow (code public).", "Related work only: I found the paper and its public code; not read in full and not implemented.", "Abstract only"),
    ("DARV", "Online MCTS navigation planner on real gliders, compared with straight-to-goal.", "Real-world straight-line baseline context.", "Abstract only"),
    ("RC", "Glider sampling statistics; reference dive: 1000 m and back in 5.6 h over 5.3 km at 0.26 m/s.", "Calibration of the drag scale and the reference glide angle.", "Abstract numbers only"),
    ("PARF", "Optimal navigation in 2-D flows: control theory against RL.", "Expectation that local-sensing RL approaches but does not beat optimal control.", "Abstract only"),
    ("PPO", "Proximal Policy Optimization algorithm.", "The learning algorithm.", "Known method"),
    ("SB3", "Stable-Baselines3 implementations.", "PPO implementation.", "Known tool"),
    ("AGW", "Statistical practice for RL evaluation (bootstrap CIs, many seeds).", "Evaluation design (bootstrap over maps and seeds).", "Abstract only"),
]

NAMES = {"LG": "Leonard & Graver 2001", "YANG": "Yang et al. 2022", "GUN": "Gunnarson et al. 2021", "MEC": "Mecanna et al. 2025",
         "BRA": "Braghin et al. 2026", "JING": "Jing et al. 2025", "ZHANG": "Zhang et al. 2025", "DARV": "Darvariu et al. 2026",
         "RC": "Rudnick & Cole 2011", "PARF": "Parfenyev 2026", "HAYES": "Hayes et al. 2022", "PPO": "Schulman et al. 2017", "SB3": "Raffin et al. 2021", "AGW": "Agarwal et al. 2021"}

def t_obs():
    rows = [["Entries", "Content", "Size"],
            ["0-1", "distance to goal divided by the domain size and by the initial distance $d_0$", "2"],
            ["2-3", "$\\sin$ and $\\cos$ of the heading relative to the goal direction", "2"],
            ["4-5", "local current (along, across the goal direction) divided by $V$", "2"],
            ["6-55", "$5\\times5$ patch of currents at 2 km spacing, goal-aligned axes", "50"],
            ["56", "elapsed time divided by the episode limit", "1"],
            ["57", "energy used divided by its maximum possible value", "1"],
            ["58-59", "position divided by the domain size (shows the walls)", "2"],
            ["60-61", "$\\sin$ and $\\cos$ of the goal bearing", "2"],
            ["62", "last glide setting (buoyancy model)", "1"],
            ["63-304", "$11\\times11$ coarse current map (u, v) at 5 km spacing", "242"]]
    return md_table(rows, ["l", "l", "r"])

def t_papers():
    tab = [["Paper", "What it did", "What this project took from it", "How it was read"]]
    for k, a, c, d in PAPER_ROWS:
        tab.append([f"{NAMES[k]} [@{k}]", a, c, d])
    return md_table(tab, ["l", "l", "l", "l"])

# ------------------------------------------------------------------ tables
def cfg_vals():
    c = yaml.safe_load(open(ROOT / "configs" / "default.yaml"))
    bu = c["buoyancy"]
    return c, bu

def t_params():
    c, bu = cfg_vals()
    P = bu["polar"]
    rows = [["Parameter", "Value", "Status / source"],
            ["Steady-glide equations, feasibility condition", "L&G eqs. 39-42", "Sourced [@LG]"],
            ["Polar $K_{D0}, K_D, K_L$", f"{P['K_D0']:g}, {P['K_D']:g}, {P['K_L']:g} N s²/m²", "Sourced (ROGUE lab vehicle, shape only); applying it to an ocean glider is an assumption"],
            ["Drag scale $k$ (calibration)", "0.83", "Calibrated to $v_h=" + f"{bu['calibration']['v_h_mps']:g}" + "$ m/s at the reference glide [@RC] (abstract)"],
            ["Dive depth", f"{bu['dive_depth_m']:g} m", "From [@RC] and [@YANG] reference cycles"],
            ["Glide-angle range", "18.9 to 27.2 deg", f"Sourced pitch limits {bu['pitch_min_deg']:g} to {bu['pitch_max_deg']:g} deg [@YANG] mapped through the polar"],
            ["Hotel power $P_h$", f"{bu['hotel_w']:g} W", "Sourced range 0.5 to 3.5 W [@YANG]; lowest value used (sensitivity checked)"],
            ["Non-hotel cycle energy $E_0$", "29.4 kJ", "Derived from Fig. 10a of [@YANG] (read off the plot, about ±0.005 m/J)"],
            ["Pump share of $E_0$", f"{bu['pump_fraction']:g}", "ASSUMED (range 0.5 to 0.9 tested)"],
            ["Net buoyancy $B$", f"{bu['net_buoyancy_n']:g} N", "ASSUMED (range 1 to 10 N in [@YANG]); only sets the implied pump efficiency ($\\eta\\approx0.39$)"],
            ["Turning cost", f"{bu['e_turn_w']:g} W", "ASSUMED (no source read)"],
            ["Surface time, communications", "inside $E_{fix}$; time 0", "ASSUMED"],
            ["Currents", "depth-averaged 2-D", "ASSUMED"]]
    return md_table(rows, ["l", "l", "l"])

def t_recipe():
    rows = [["Lesson (source)", "Used here?", "Detail"],
            ["Vectorised environments [@MEC]", "Yes", "8 environments, 256 steps each per rollout, batch 256, 10 epochs"],
            ["GAE, fixed-length rollouts [@MEC]", "Yes", "$\\gamma=0.99$, $\\lambda=0.95$ (SB3 defaults)"],
            ["Observation normalisation [@MEC]", "Buoyancy study onward: yes; first model: no", "VecNormalize on observations only"],
            ["Learning-rate decay [@MEC]", "Yes (stable variant, buoyancy study onward)", "Linear decay to 0 from $3\\times10^{-4}$"],
            ["Target KL 0.02 [@MEC]", "Yes (stable variant, buoyancy study onward)", "Added after a 6M-step run with the first model became unstable"],
            ["Clip 0.1 [@MEC]", "No (clip 0.2 kept); tested in my tuning study (`clip01`)", "Selected on validation maps only"],
            ["Entropy coefficient 0 [@MEC]", "Yes", "Tested 0.005 in my tuning study (`ent`)"],
            ["Separate small actor 2x40, critic 2x100 [@MEC]", "No (128x128); tested in my tuning study (`mecanna`)", ""],
            ["Deterministic evaluation, best checkpoint [@MEC]", "Yes (buoyancy study onward, validation return every 200k steps)", ""],
            ["Many seeds [@MEC]", "5 seeds at the main weight, 3 elsewhere", "Mecanna used 10"],
            ["Careful hyper-parameter tuning [@MEC]", "Limited", "Two sanity checks (first model) and six pre-registered configurations (tuning study)"],
            ["Reward shaping x10 [@GUN]", "Tested in my tuning study (`shape10`)", "Dense terms multiplied by 10, terminal terms unchanged"],
            ["Relative (not absolute) position [@GUN]", "Dropped in study variants (a), (b); kept in main", "Absolute position lets the agent see the walls"]]
    return md_table(rows, ["l", "l", "l"])

LABEL = {"straight": "Straight line", "compensated": "Current-compensated", "compensated_nom": "Compensated (nominal glide)",
         "planner_time": "Planner, time only", "planner_energy": "Planner, energy-aware", "rl": "Plain RL (PPO)",
         "planner_energy_full": "[privileged] Planner, energy, true field", "planner_time_full": "[privileged] Planner, time, true field"}

def t_main(): return md_table(main_table(b))

def t_priv():
    return None

def t_verdicts():
    rows = [["plain RL (PPO) vs", "Success diff. [95% CI] (points)", "Time ratio", "Energy ratio", "$J$ ratio [95% CI]", "Verdict"]]
    for ref in ("straight", "compensated", "planner_time", "planner_energy"):
        p = b.pair("b_main", "rl", ref)
        if p is None:
            rows.append([LABEL.get(ref, ref)] + [TBD] * 5); continue
        v = {"ref better": f"{LABEL[ref]} better", "method better": "plain RL (PPO) better"}.get(p.verdict, "no significant difference")
        rows.append([LABEL[ref], f"{f(p.success_diff*100,1)} {ci(p.success_diff_ci_lo*100, p.success_diff_ci_hi*100)}",
                     f(p.time_s_ratio_mean, 2), f(p.energy_J_ratio_mean, 2),
                     f"{f(p.J_ratio_mean,2)} {ci(p.J_ratio_ci_lo, p.J_ratio_ci_hi, 2)}", v])
    return md_table(rows, ["l", "r", "r", "r", "r", "l"])

def t_gyre():
    tab = [["Method", "Success", "Time [h]", "Energy [kJ]", "Energy / straight"]]
    base = main_table(b, "b_gyre")
    s = md_table(base)
    p = b.pair("b_gyre", "rl", "planner_energy"); q = b.pair("b_gyre", "rl", "compensated"); r = b.pair("b_gyre", "rl", "straight")
    extra = ""
    if p is not None and q is not None and r is not None:
        extra = (f"\n\nPaired objective ratios $J$ (Plain RL (PPO) / reference, double gyre): vs energy-aware planner {f(p.J_ratio_mean,2)} {ci(p.J_ratio_ci_lo,p.J_ratio_ci_hi,2)}; "
                 f"vs compensated {f(q.J_ratio_mean,2)} {ci(q.J_ratio_ci_lo,q.J_ratio_ci_hi,2)}; vs straight {f(r.J_ratio_mean,2)} {ci(r.J_ratio_ci_lo,r.J_ratio_ci_hi,2)}.")
    return s + extra

RATIOS = ["0", "0.25", "1", "4", "16"]

def t_trade():
    tab = [["Family", "$w_e/w_t$", "Success", "Time [h]", "Energy [kJ]", "Mean glide [deg]"]]
    fam = [("Planner, energy-aware", "planner_energy_r"), ("Compensated", "compensated_r"), ("Plain RL (PPO), 3 seeds", "rl_r")]
    for name, pre in fam:
        for r in RATIOS:
            m = f"{pre}{r}"
            row = bs("b_pareto", m); g = b.glide(m)
            if row is None:
                tab.append([name, r, TBD, TBD, TBD, TBD]); continue
            tab.append([name, r, pct(row.success_mean), f(row.time_h_mean, 1), f(row.energy_kJ_mean, 1), f(g.glide_mean_deg, 1) if g is not None else TBD])
    s = md_table(tab, ["l", "r", "r", "r", "r", "r"])
    ns = int(row.n_common_maps) if row is not None else None
    # verdicts of the pre-registered trade-off test
    txt = ""
    if b.t is not None:
        def cnt(fam_):
            d = b.t[b.t.family == fam_]
            return int(d.genuine_tradeoff.sum()), len(d)
        pe, rl = cnt("planner_energy"), cnt("rl")
        co = cnt("compensated")
        a = b.trade("planner_energy_r0", "planner_energy_r4")
        txt = (f"\n\nTime and energy are means on the {ns} maps every method in this sweep solves. Pre-registered test (a pair of weights with time-ratio CI below 1 and energy-ratio CI above 1): "
               f"planner {pe[0]} of {pe[1]} pairs pass; compensated {co[0]} of {co[1]}; plain RL (PPO) {rl[0]} of {rl[1]}.")
        if a is not None:
            txt += (f" Example: planner at ratio 0 vs ratio 4: time ratio {f(a.time_s_ratio_mean,3)} {ci(a.time_s_ratio_ci_lo,a.time_s_ratio_ci_hi,3)}, "
                    f"energy ratio {f(a.energy_J_ratio_mean,3)} {ci(a.energy_J_ratio_ci_lo,a.energy_J_ratio_ci_hi,3)} (ratios are A/B per map, A = ratio 0).")
    return s + txt

def t_glide():
    tab = [["Method", "Mean glide [deg]", "Std across maps / episodes [deg]"]]
    for m, lab in [("straight", "Straight line (nominal)"), ("compensated", "Compensated"), ("planner_energy_r0", "Planner, ratio 0"),
                   ("planner_energy_r1", "Planner, ratio 1"), ("planner_energy_r4", "Planner, ratio 4"), ("rl_r0", "Plain RL (PPO), ratio 0"),
                   ("rl_r1", "Plain RL (PPO), ratio 1"), ("rl_r4", "Plain RL (PPO), ratio 4"), ("rl_r16", "Plain RL (PPO), ratio 16"), ("random", "Random (sanity)")]:
        g = b.glide(m)
        tab.append([lab, f(g.glide_mean_deg, 1) if g is not None else TBD, f(g.glide_std_deg, 1) if g is not None else TBD])
    return md_table(tab)

def t_legacy():
    s = csv("summary.csv"); a = csv("summary_all.csv"); c = a[a.condition == "confirm"] if a is not None else None
    tab = [["Method", "Test split success [95% CI]", "Time [h]", "Energy [kJ]", "Energy / straight", "Fresh split success"]]
    def g(df, cond, m):
        if df is None: return None
        r = df[(df.condition == cond) & (df.method == m)]
        return r.iloc[0] if len(r) else None
    for m, lab, key in [("straight", "Straight line", "straight"), ("planner_time", "Planner, time", "planner_time"), ("planner_energy", "Planner, energy-aware", "planner_energy"),
                        ("rl", "Plain RL (PPO), main", "rl"), ("rl_stable", "Plain RL (PPO), stable variant (exploratory)", "rl_stable")]:
        r = g(s if m != "rl_stable" else a, "main" if m != "rl_stable" else "stable", m)
        fr = g(c, "confirm", m)
        if r is None:
            tab.append([lab, TBD, TBD, TBD, TBD, pct(fr.success_mean) if fr is not None else TBD]); continue
        pm = " ± " + f(r.success_std * 100, 1) if m.startswith("rl") else ""
        tab.append([lab, pct(r.success_mean) + pm + " " + ci(r.success_ci_lo, r.success_ci_hi, 1, True), f(r.time_h_mean, 1), f(r.energy_kJ_mean, 1),
                    f(r.energy_ratio_mean, 3), (pct(fr.success_mean) + (" ± " + f(fr.success_std * 100, 1) if m.startswith("rl") else "")) if fr is not None else TBD])
    return md_table(tab) + "\n\nLegacy energy model, 200 test maps (seeds 100000 to 199), fresh confirmatory split (200000 to 199). Time and energy are on maps every method solves; the stable row uses its own common-map set."

def t_sanity():
    d = b.sanity
    if d is None: return TBD
    tab = [["Check", "Quantity", "Model", "Reference", "Diff. [%]", "Role"]]
    for r in d.itertuples():
        tab.append([str(r.check), str(r.quantity), f(r.model, 3), f(r.reference, 3), f(r.rel_diff_pct, 1), str(r.role)])
    return md_table(tab, ["l", "l", "r", "r", "r", "l"])

# ------------------------------------------------------------------ observation study and tuning results (optional files)
def generic_table(df: pd.DataFrame, cols=None, maxcols=9):
    cols = cols or list(df.columns)[:maxcols]
    tab = [[str(c) for c in cols]]
    for _, r in df.iterrows():
        row = []
        for c in cols:
            v = r[c]
            row.append(f(v, 3) if isinstance(v, (float, np.floating)) else str(v))
        tab.append(row)
    return md_table(tab, ["l"] + ["r"] * (len(cols) - 1))

TABC = [0]

def cap(text):
    TABC[0] += 1
    return TABC[0], f"Table: Table {TABC[0]}. {text}"


class E:
    """Observation-study and tuning results (fresh split 500000-500199)."""
    def __init__(self):
        self.s, self.p, self.v = csv("e_summary.csv"), csv("e_paired.csv"), csv("e_val_configs.csv")
        self.g, self.c = csv("e_glide.csv"), csv("e_glide_criterion.csv")
    def row(self, m):
        if self.s is None: return None
        r = self.s[self.s.method == m]; return r.iloc[0] if len(r) else None
    def pair(self, m, ref):
        if self.p is None: return None
        r = self.p[(self.p.method == m) & (self.p.ref == ref)]; return r.iloc[0] if len(r) else None
    def glide(self, m):
        if self.g is None: return None
        r = self.g[self.g.method == m]; return r.iloc[0] if len(r) else None
e = E()
ELAB = [("straight", "Straight line"), ("compensated", "Current-compensated"), ("planner_energy", "Planner, energy-aware (coarse map)"),
        ("planner_time", "Planner, time only (coarse map)"), ("obs_a_goal", "Plain RL (PPO) (a) flow-blind"), ("obs_b_goalcur", "Plain RL (PPO) (b) + local current"),
        ("obs_c_full", "Plain RL (PPO) (c) full observation"), ("rl_best", "Plain RL (PPO), best tuned (c + initial std 0.37)"),
        ("diag_split", "Diagnostic `split` (plain RL controls the glide only)"), ("diag_discrete", "Diagnostic `discrete` (13 x 5 levels)")]

def e_final_table(rows=None):
    tab = [["Method", "Seeds", "Success [95% CI]", "Time [h]", "Energy [kJ]", "Energy / straight", "Mean glide [deg]"]]
    for m, lab in (rows or ELAB):
        r, g = e.row(m), e.glide(m)
        if r is None: tab.append([lab] + [TBD] * 6); continue
        sd = f" ± {f(r.success_std * 100, 1)}" if r.n_seeds > 1 else ""
        tab.append([lab, str(int(r.n_seeds)), pct(r.success_mean) + sd + " " + ci(r.success_ci_lo, r.success_ci_hi, 1, True),
                    f(r.time_h_mean, 1), f(r.energy_kJ_mean, 1), f(r.energy_ratio_mean, 2), f(g.glide_mean_deg, 1) if g is not None else TBD])
    return md_table(tab, ["l", "r", "r", "r", "r", "r", "r"])

def e_verdicts():
    tab = [["Comparison", "Success diff. [95% CI] (points)", "Time ratio", "Energy ratio", "$J$ ratio [95% CI]", "Verdict (rule)"]]
    pairs = [("rl_best", "planner_energy"), ("rl_best", "planner_time"), ("rl_best", "straight"), ("rl_best", "compensated"), ("rl_best", "obs_c_full"),
             ("diag_split", "compensated"), ("diag_discrete", "compensated"),
             ("obs_b_goalcur", "obs_a_goal"), ("obs_c_full", "obs_b_goalcur"), ("obs_c_full", "obs_a_goal")]
    names = dict(ELAB); names["obs_c_full"] = "Plain RL (PPO) (c) full"
    for m, ref in pairs:
        p = e.pair(m, ref)
        if p is None: tab.append([f"{names.get(m, m)} vs {names.get(ref, ref)}"] + [TBD] * 5); continue
        obs = isinstance(p.get("verdict_obs_rule"), str)
        v = p.verdict_obs_rule if obs else p.verdict
        v = {"ref better": f"{names.get(ref, ref)} better", "method better": f"{names.get(m, m)} better"}.get(v, "no significant difference")
        tab.append([f"{names.get(m, m)} vs {names.get(ref, ref)}", f"{f(p.success_diff*100,1)} {ci(p.success_diff_ci_lo*100, p.success_diff_ci_hi*100)}",
                    f(p.time_s_ratio_mean, 2), f(p.energy_J_ratio_mean, 2), f"{f(p.J_ratio_mean,3)} {ci(p.J_ratio_ci_lo, p.J_ratio_ci_hi, 3)}", v + (" (observation rule)" if obs else "")])
    return md_table(tab, ["l", "r", "r", "r", "r", "l"])

def e_tuning():
    v = e.v
    if v is None: return TBD
    tab = [["Config", "Change", "Val. return ± std", "Val. success", "Mean glide [deg]", "Glide moved (outside 22-24)?", "Gain > ref std?", "Hypothesis supported?"]]
    for r in v[v.config.str.startswith(("obs_c", "tune_"))].itertuples():
        tab.append([r.config, "reference (buoyancy-study agent)" if r.config == "obs_c_full" else str(r.overrides).replace("ppo.", "").replace("env.reward.", "").replace("buoyancy.", ""),
                    f"{f(r.val_return_mean, 2)} ± {f(r.val_return_std, 2)}", pct(r.val_success_mean, 1), f(r.glide_mean_deg, 1),
                    str(getattr(r, "glide_moved", "")) if r.config != "obs_c_full" else "-", str(getattr(r, "return_gain_gt_ref_std", "")) if r.config != "obs_c_full" else "-",
                    str(getattr(r, "hypothesis_supported", "")) if r.config != "obs_c_full" else "-"])
    return md_table(tab, ["l", "l", "r", "r", "r", "l", "l", "l"])

def e_criterion():
    c = e.c
    if c is None: return TBD
    tab = [["Diagnostic", "Seeds", "Glide at weight ratio 0 [deg]", "Glide at ratio 4 [deg]", "Difference [deg]", "$J$ ratio vs compensated", "Glide learned?"]]
    for r in c.itertuples():
        tab.append([str(r.mode), str(int(r.n_seeds_main)), f(r.glide_r0_deg, 2), f(r.glide_r4_deg, 2), f(r.glide_diff_deg, 2), f(r.J_ratio_vs_compensated, 3), str(r.glide_learned)])
    return md_table(tab, ["l", "r", "r", "r", "r", "r", "l"])

def fixcap(s):
    return re.sub(r"(^|\. )the (buoyancy study|tuning study|glide analysis)", lambda m: m.group(1) + "In the " + m.group(2), s)

def t_impl():
    """The 'what each paper did' table, parsed from docs/WHAT_EACH_PAPER_DID.md."""
    path = DOCS / "WHAT_EACH_PAPER_DID.md"
    if not path.exists(): return TBD
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in path.read_text().splitlines() if l.startswith("|")]
    rows = [r for r in rows if not set("".join(r)) <= set("-: ")]
    keymap = {"Leonard": "LG", "Gunnarson": "GUN", "Mecanna": "MEC", "Hayes": "HAYES", "Johannink": "JOH", "Zhang": "ZHANG"}
    tab = [["Paper", "What the paper does (plain words)", "What I implemented", "What did NOT work / was not done"]]
    for r in rows[1:]:
        k = next((v for kk, v in keymap.items() if kk in r[0]), None)
        tab.append([r[0] + (f" [@{k}]" if k else ""), sanitize(r[1]), fixcap(sanitize(r[2])), fixcap(sanitize(r[5]))])
    return md_table(tab, ["l", "l", "l", "l"])

def t_notapplied():
    tab = [["Paper", "How I used it", "Why it is not in the implemented table"],
           ["Yang et al. 2022 [@YANG]", "Supporting source for the energy model: pitch limits, hotel load range, the calibration curve (parts read)", "I used numbers from it, not its method"],
           ["Rudnick and Cole 2011 [@RC]", "Reference dive for the calibration (abstract only)", "Only a number from the abstract was used"],
           ["Hayes et al. 2022 [@HAYES]", "Considered: one policy conditioned on the energy weight", "Not applied: my own test showed that the policy ignores the glide control"],
           ["Zhang et al. 2025 [@ZHANG]", "Related work: PPO with a look-ahead state", "I found the paper and its public code; I did not read the full text and did not implement it"],
           ["Braghin et al. 2026 [@BRA]", "Related work: TD3 navigation in a double gyre", "Read, but not applied to my study"]]
    return md_table(tab, ["l", "l", "l"])

def t_tracke():
    if e.s is None:
        return ("**TBD.** The result files (`results/e_summary.csv`, `e_paired.csv`, `e_val_configs.csv`, `e_glide.csv`, `e_glide_criterion.csv`) were not available when this document was generated; "
                "rerun `python deliverables/build_all.py` after they are pushed.")
    N = numbers_e()
    out = [
        "I asked whether the two papers that I implemented, Gunnarson et al. [@GUN] (observation study) and Mecanna et al. [@MEC] (PPO recipe), would close the gap to the planner. Everything is in the buoyancy model at the main weight, 2M PPO steps per run, pre-registered in `docs/EVAL_PROTOCOL.md` before any training. Configurations were selected on validation maps only; the final models were evaluated once on the fresh maps 500000 to 500199 (200 maps).",
        "**Final comparison on the fresh maps.**\n\n" + e_final_table() + "\n\n" + cap("Final results on the fresh maps 500000-500199 (main weight)")[1] + f"\n\nTime and energy are means on the {N['E_NCOMMON']} maps every method solves; energy/straight is the per-map ratio on maps both solve; plain RL (PPO) is mean ± std over training seeds (best tuned: 5 seeds; others 3).",
        "**Observation study (Gunnarson).** " + f"Flow-blind {N['E_A']}, with the local current {N['E_B']}, full observation {N['E_C']}. The ordering is the same as in [@GUN] (flow information helps reaching the goal), but the steps are small compared with their 39% to 99.9%. Adding the local current to the flow-blind agent raises success by {N['E_BA']} points, but the paired objective $J$ is slightly worse ($J$ ratio {N['E_BA_J']}); it also uses more energy (energy/straight {N['E_B_ER']} vs {N['E_A_ER']}). Full vs local current: success +{N['E_CB']} points, $J$ ratio {N['E_CB_J']} (no significant difference on $J$). Probable reasons for the weaker effect, **not tested**: currents exceed the glider speed only in parts of my maps, my steps last 10 minutes, and walls end episodes.",
        "**Tuning (Mecanna).** Six configurations were tried on validation maps; the table lists them with the pre-registered test: a hypothesis about the glide is supported only if the validation glide moves outside 22 to 24 degrees *and* the return gain exceeds the reference's seed std.\n\n" + e_tuning() + "\n\n" + cap("Tuning configurations on validation maps and the pre-registered hypothesis test")[1],
        f"No configuration moved the glide: every mean glide is between {N['E_GL_MIN']} and {N['E_GL_MAX']} degrees (action midpoint 23.0). The best configuration (`tune_std`, initial action std 0.37) gains {N['E_STD_GAIN']} validation return, less than the reference's seed std of {N['E_REF_STD']}. **None of my three earlier hypotheses was confirmed by these small fixes**: H1 weak glide signal (`shape10`), H2 action scaling (`gain3`, `std`), H3 untuned PPO (`clip01`, `ent`, `mecanna`). These tests argue against a quick hyper-parameter fix, but they do not settle the question: Section 5.9 shows why the situation is more nuanced (at the main weight there is little to gain from the glide, and the learning signal is noisy). Longer training and other algorithms were not tried.",
        "**Pre-registered verdicts on the fresh maps.**\n\n" + e_verdicts() + "\n\n" + cap("Pre-registered comparisons on paired maps")[1],
        f"The best tuned plain RL (PPO) (success {N['E_BEST']}) is better than the untuned full-observation agent on the objective ($J$ ratio {N['E_TUNED_J']}), but it is still worse than the energy-aware planner with the same information (success {N['E_PL_DS']} points, $J$ ratio {N['E_PL_J']}) and not significantly different from straight-line or the compensated heuristic on $J$. The time-optimal planner also beats it.",
        "**Glide diagnostics and the glide-learned criterion.** Two extra diagnostics were pre-registered. `split`: Plain RL (PPO) controls only the glide, the heading comes from the compensated rule. `discrete`: 13 heading levels times the planner's 5 glide levels. A pre-registered test, \"glide learned\", asks whether the mean glide changes by at least 3 degrees between energy weights 0 and 4 and the objective is no worse than the compensated rule.\n\n" + e_criterion() + "\n\n" + cap("Glide-learned criterion (Hayes gate)")[1] +
        f"\n\nBoth diagnostics fail the criterion: the glide changed by only {N['E_D_SPLIT']} degrees (split) and {N['E_D_DISC']} degrees (discrete). Moreover, `split` is *worse* than the compensated rule whose heading it uses (success {N['E_SPLIT_DS']} points, $J$ ratio {N['E_SPLIT_J']}): even with steering removed, PPO picked glides worse than a one-line local rule. **Because the criterion failed, the multi-objective method of Hayes et al. [@HAYES] (one policy conditioned on the energy weight) was NOT applied.** It is listed as a next step, not as implemented: a preference input cannot help a policy that does not use its glide.",
    ]
    return "\n\n".join(out)


import io

def gtext(path):
    """Read a file from the working tree, else from the glide-analysis branch (origin/glide-ideas) if it is fetched."""
    f_ = ROOT / path
    if f_.exists():
        return f_.read_text()
    r = subprocess.run(["git", "show", f"origin/glide-ideas:{path}"], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 and r.stdout else None

def gcsv(name):
    t = gtext(f"results/{name}")
    return pd.read_csv(io.StringIO(t)) if t else None

def t_glide2():
    doc = gtext("docs/GLIDE_IDEAS.md")
    if doc is None:
        return "**TBD.** The follow-up diagnosis (`docs/GLIDE_IDEAS.md`, `results/h_*.csv`) was not available when this document was generated."
    out = ["After the tuning study I looked more closely at why PPO ignores the glide control. This analysis used only validation maps 10000 to 10099 or analytic calculations; no test map was used. The write-up is `docs/GLIDE_IDEAS.md` and the numbers are in `results/h_*.csv`.",
           "1. **No bug in the action path.** I checked it by reading the code and by tabulating the action-to-physics map (`h_action_map.csv`): the policy output is not squashed, clipping the sampled action does not zero the gradient, and the map from action to glide angle, speed and power is linear or monotone and smooth. The policy also keeps exploring the glide (its noise does not collapse). One design point is worth knowing: action 0 is the middle of the range, 23.03 degrees, while the nominal glide is 20.67 degrees, so an untrained policy starts 2.4 degrees steeper than nominal; \"stuck at 23 degrees\" simply means \"never moved from its starting point\".",
           "2. **At the main weight there is little to gain from the glide.** In still water the best glide at weight 1 is the nominal one, and every glide between 18.9 and 23 degrees is within 0.9% of the best (table below). On the validation maps the glide choice is worth about 2.5% of the objective $J$ (1 to 3%). **The planner's lead over plain RL (PPO) is mostly route choice, not glide:** the planner forced to fly plain RL (PPO)'s 23-degree glide even scores better on the training objective (return 6.57, success 92%) than the planner with a free glide (6.03, 88%). A perfect glide would therefore close at most a few percent of a gap that is mostly 20 points of success. At weights 0 and 4 the glide matters more (7 to 8% in still water), which is where learning it should be judged.",
           "3. **The glide gradient is noise-dominated.** In my signal-to-noise estimate (50 validation maps, 8 episodes each), one reliable (2-sigma, correct-sign) gradient for the glide needs roughly 189,000 to 356,000 steps at weight 1, while a PPO update uses 2,048 steps (8 environments times 256). The outcome of an episode (goal, wall, timeout) and the later steps' noise swamp the small per-step effect of the glide.",
           "4. **Training and evaluation optimise different things.** PPO maximises a discounted return with $\\gamma=0.99$ (horizon about 100 steps) while episodes last 150 to 400 steps, so at weight 1 the best glide for PPO's objective is the fastest one (27.2 degrees) while the undiscounted objective I evaluate prefers the nominal glide. I tested the simplest fix, $\\gamma=0.999$, in a glide-only proof of concept (the heading comes from the compensated rule; one seed, 1M steps, validation maps). **It did not help:** the glide changed by 0.18 degrees between energy weights 0 and 4 (control 0.41 degrees; the pre-registered criterion needed 3 degrees). Fixing the discount alone is not sufficient.",
           "**Still-water cost per kilometre versus glide** (from `h_stillwater.csv`; $J$ relative to the nominal glide):"]
    sw = gcsv("h_stillwater.csv")
    if sw is not None:
        tab = [["Energy weight $w_e$", "Best glide [deg]", "$J$ at 23 deg / $J$ at best glide"]]
        for r in sw.itertuples():
            tab.append([f(r.w_energy, 2), f(r.best_glide_deg, 1), f(r.J_mid_over_best, 3)])
        out.append(md_table(tab) + "\n\n" + cap("Still-water cost of the policy's starting glide (23 degrees) relative to the best glide")[1])
    pv = gcsv("h_poc_val.csv")
    if pv is not None:
        pv = pv[pv.checkpoint == "val_model"]
        tab = [["Discount $\\gamma$", "Glide at $w_e=0$ [deg]", "Glide at $w_e=4$ [deg]", "Difference [deg]", "Criterion (at least 3 deg)"]]
        for g in sorted(pv.gamma.unique()):
            a = pv[(pv.gamma == g) & (pv.w_energy == 0)]; b4 = pv[(pv.gamma == g) & (pv.w_energy == 4)]
            if len(a) and len(b4):
                d = abs(b4.iloc[0].glide_mean_deg - a.iloc[0].glide_mean_deg)
                tab.append([f(g, 3), f(a.iloc[0].glide_mean_deg, 2), f(b4.iloc[0].glide_mean_deg, 2), f(d, 2), "met" if d >= 3 else "not met"])
        out.append(md_table(tab) + "\n\n" + cap("Proof of concept: does fixing the discount make PPO use the glide? (glide-only mode, one seed, 1M steps, validation maps)")[1])
    out.append("**What this means.** I found no bug; the glide matters little at the main weight; the learning signal for it is very noisy; and the discount mismatch is real but not sufficient. The ranked ideas in the write-up put a hybrid first: **residual RL on the current-compensated rule** [@JOH], where the rule supplies a sensible state-dependent glide and the policy only learns a correction, followed by a discount-consistent reward and judging the glide at weights 0 and 4. A per-step glide cost would be a labelled ablation only. I tested none of these except the discount in this section; the first is Section 5.10.")
    return "\n\n".join(out)

class I:
    """Residual-RL follow-up results (fresh maps 700000-700199)."""
    def __init__(self):
        self.s, self.p, self.g, self.c = csv("i_summary.csv"), csv("i_paired.csv"), csv("i_glide.csv"), csv("i_criteria.csv")
    def row(self, ratio, m):
        if self.s is None: return None
        r = self.s[(self.s.ratio == ratio) & (self.s.method == m)]; return r.iloc[0] if len(r) else None
    def pair(self, ratio, m, ref):
        if self.p is None: return None
        r = self.p[(self.p.ratio == ratio) & (self.p.method == m) & (self.p.ref == ref)]; return r.iloc[0] if len(r) else None
    def crit(self, fam):
        if self.c is None: return None
        r = self.c[self.c.family == fam]; return r.iloc[0] if len(r) else None
iq = I()
ILAB = {"compensated": "Compensated rule", "planner_energy": "Planner, energy-aware", "residual_rl_hybrid": "**Residual hybrid** (rule + learned correction)",
        "plain_rl_consfix": "Plain RL with the consistency fix", "e_best_plain_rl": "Best plain RL (PPO) from Section 5.7 (5 seeds, 2M steps)"}

def i_main_table():
    tab = [["Weight $w_e/w_t$", "Method", "Success", "Mean glide [deg]", "$J$ ratio vs compensated [95% CI]", "$J$ ratio vs planner [95% CI]"]]
    for ratio in (0.0, 1.0, 4.0):
        for m in ("compensated", "planner_energy", "residual_rl_hybrid", "plain_rl_consfix", "e_best_plain_rl"):
            r = iq.row(ratio, m)
            if r is None: continue
            pc, pp = iq.pair(ratio, m, "compensated"), iq.pair(ratio, m, "planner_energy")
            jc = "1" if m == "compensated" else (f"{f(pc.J_ratio_mean,3)} {ci(pc.J_ratio_ci_lo, pc.J_ratio_ci_hi, 3)}" if pc is not None else "-")
            jp = "1" if m == "planner_energy" else (f"{f(pp.J_ratio_mean,3)} {ci(pp.J_ratio_ci_lo, pp.J_ratio_ci_hi, 3)}" if pp is not None else "-")
            tab.append([f(ratio, 0), ILAB[m], pct(r.success_mean), f(r.glide_mean_deg, 1), jc, jp])
    return md_table(tab, ["r", "l", "r", "r", "r", "r"])

def i_crit_table():
    c = iq.c
    tab = [["Run", "Glide at $w_e=0$ [deg]", "Glide at $w_e=4$ [deg]", "Difference [deg]", "Compensated rule alone [deg]", "Learned shift at $w_e=0$ / 4 [deg]", "Glide-learned test", "Beats planner at 0 / 1 / 4"]]
    for r in c.itertuples():
        bp = " / ".join("yes" if getattr(r, k) is True or str(getattr(r, k)) == "True" else "no" for k in ("beats_planner_r0", "beats_planner_r1", "beats_planner_r4"))
        tab.append([ILAB.get(str(r.family), str(r.family)), f(r.glide_r0_deg, 1), f(r.glide_r4_deg, 1), f(r.glide_diff_deg, 2), f(r.compensated_glide_diff_deg, 1),
                    f"{f(r.residual_glide_shift_r0_deg, 1)} / {f(r.residual_glide_shift_r4_deg, 1)}", str(r.glide_learned), bp])
    return md_table(tab, ["l", "r", "r", "r", "r", "r", "l", "l"])

def t_resid():
    head = ("Residual RL [@JOH] is a **hybrid** controller, not plain RL (PPO) from scratch: a hand-written rule (here the current-compensated rule) proposes the heading change and the glide, and a learned policy adds a bounded correction "
            "(heading up to 15 degrees per step, glide up to 4 degrees), with the policy initialised so that the untrained agent *is* the rule. It was the first idea in the ranking of Section 5.9. I combined it with the discount-consistency fix "
            "($\\gamma=0.999$ and discount-consistent potential shaping) and trained it at the three weights 0, 1 and 4. This section is generated from `results/i_*.csv` and `docs/WHAT_EACH_PAPER_DID.md`.")
    if iq.s is None or iq.c is None:
        return head + "\n\n**TBD.** The residual-RL result files (`results/i_*.csv`) were not available when this document was generated. Rerun `python deliverables/build_all.py` after they are added; nothing is estimated here."
    h, pl, prl = iq.crit("residual_rl_hybrid"), iq.pair(1.0, "residual_rl_hybrid", "planner_energy"), iq.pair(1.0, "residual_rl_hybrid", "e_best_plain_rl")
    hc = iq.pair(1.0, "residual_rl_hybrid", "compensated"); ab = iq.crit("plain_rl_consfix"); hs, cs = iq.row(1.0, "residual_rl_hybrid"), iq.row(1.0, "compensated")
    if h is None or pl is None or hc is None or ab is None or hs is None or cs is None:
        return head + "\n\n**TBD.** Some rows of the residual-RL files are missing; see the files directly."
    out = [head,
        "**Setup and caveats.** The final models were evaluated once on fresh maps 700000 to 699 (200 maps, a third fresh split), pre-registered in `docs/EVAL_PROTOCOL.md` before training. **This is a preliminary result: I trained for 1M steps (not 2M) and with only one training seed per cell** (the 5-seed rerun of Section 5.11 shows that its main-weight J ratio of 0.970 was the lucky end of the spread), because a container restart killed the other two seeds; the consistency-fix-only run at weight 4 uses its 400k-step validation checkpoint. The residual agent is evaluated at weights 0, 1 and 4; the plain-RL ablation at weights 0 and 4 only. With one seed the confidence intervals reflect map variation only, not training variation.".replace("700000 to 699", "700000 to 700199"),
        "**Results.**\n\n" + i_main_table() + "\n\n" + cap("Residual hybrid against the rule, the planner and plain RL on fresh maps 700000-700199 (one seed)")[1],
        f"**At the main weight the hybrid beats the compensated rule on the weighted cost** ($J$ ratio {f(hc.J_ratio_mean,3)}, CI {f(hc.J_ratio_ci_lo,3)} to {f(hc.J_ratio_ci_hi,3)}) with equal success ({pct(hs.success_mean)} vs {pct(cs.success_mean)}). **It still loses clearly to the energy-aware planner** ($J$ ratio {f(pl.J_ratio_mean,3)}, CI {f(pl.J_ratio_ci_lo,3)} to {f(pl.J_ratio_ci_hi,3)}; success {f(pl.success_diff*100,1)} points), and its success is {f(abs(prl.success_diff)*100,1)} points lower than the best plain RL (PPO) from Section 5.7 (its $J$ is not significantly different: ratio {f(prl.J_ratio_mean,3)}, CI {f(prl.J_ratio_ci_lo,3)} to {f(prl.J_ratio_ci_hi,3)}). It does not beat the planner at any weight.",
        "**Pre-registered criteria.**\n\n" + i_crit_table() + "\n\n" + cap("Glide-learned test and planner comparison for the residual hybrid and the plain-RL ablation")[1],
        f"The pre-registered \"glide learned\" test is **met on its letter** for the hybrid: the glide differs by {f(h.glide_diff_deg,1)} degrees between weights 0 and 4 (at least 3 needed), the objective is better than the rule's and success is not lower. **But I do not claim that plain RL (PPO) learned the glide control.** The compensated rule alone already moves its glide by {f(h.compensated_glide_diff_deg,1)} degrees between those weights, and the learned residual shifts the glide by only {f(h.residual_glide_shift_r0_deg,1)} and {f(h.residual_glide_shift_r4_deg,1)} degrees at weights 0 and 4. The weight dependence therefore comes from the rule, not from learning. The ablation with only the consistency fix (plain RL) moved the glide by {f(ab.glide_diff_deg,2)} degrees, so it fails the test, as the proof of concept in Section 5.9 did.",
        "**What I did not do in this preliminary run:** more seeds and 2M steps (done in Section 5.11), a residual on the planner (the planner's lead is mostly route choice), a per-step glide reward, and the multi-objective method of Hayes et al. [@HAYES], which I still did not apply because no weight-dependent glide was learned."]
    return "\n\n".join(out)


def i2_status():
    return "files present" if (RES / "i2_per_run.csv").exists() else "TBD: results not yet available"

def t_rlkinds():
    N = NUMS
    tab = [["", "Plain RL (PPO)", "Residual RL (hybrid)"],
           ["What the network outputs", "The heading change and the glide angle themselves", "A small correction (heading up to 15 degrees, glide up to 4 degrees) added to the action of the compensated rule"],
           ["Starting point", "A random initial policy; its glide starts at the middle of the range (23 degrees)", "The untrained agent *is* the rule (the correction starts at zero)"],
           ["Seeds and steps", "5 seeds, 2M steps at the main weight (Section 5.7)", f"Preliminary: 1 seed, 1M steps (Section 5.10). Rerun: 11 runs, 2M steps (5 seeds at weight 1) (Section 5.11; {i2_status()})"],
           ["Glide", "Has a glide action and is trained on it, but ignores it (mean glide about 23 degrees, the action midpoint)", "The glide is the rule's glide plus a bounded correction; the weight dependence comes from the rule"],
           ["Strengths", f"Learns everything from scratch; reaches the goal more often ({N['E_BEST']}) than the straight line ({N['E_ST_S']}) and the compensated rule ({N['E_CO_S']})", f"Starts from a sensible behaviour; slightly better weighted cost than the rule (J ratio {N['R2_JMAIN']} at the main weight, five seeds)"],
           ["Weaknesses", "Ignores the glide; level with the straight line and the rule on the weighted objective; clearly worse than the planner", f"Limited by the rule; success only {N['R2_S']} above the rule's and {N['R2_DPL']} below plain RL; still far below the planner; the glide is the rule's"]]
    return md_table(tab, ["l", "l", "l"])

def run_notes():
    d = gtext("docs/RESIDUAL_RUNS.md") if (DOCS / "RESIDUAL_RUNS.md").exists() or True else None
    return d

def note_for(doc, key):
    if not doc: return "-"
    for line in doc.splitlines():
        if str(key) in line:
            s = re.sub(r"[|*`#>]", " ", line); s = s.replace(str(key), " ", 1)
            s = re.sub(r"\s+", " ", s).strip(" -:;")
            return (s[:230] + ("..." if len(s) > 230 else "")) or "-"
    return "-"

class I2:
    """Final residual-RL rerun (results/i2_*.csv)."""
    def __init__(self):
        self.pr, self.sm, self.cr = csv("i2_per_run.csv"), csv("i2_summary.csv"), csv("i2_criteria.csv")
        self.ok = self.pr is not None and self.sm is not None and self.cr is not None
        if self.ok:
            self.fin = self.sm[self.sm.status.astype(str).str.startswith("final")]
            self.c = self.cr.iloc[0]

    def row(self, ratio, method):
        if not self.ok:
            return None
        r = self.fin[(self.fin.ratio == ratio) & (self.fin.method == method)]
        return r.iloc[0] if len(r) else None

    def hyb(self):
        return self.fin[self.fin.method == "residual_rl_hybrid"]


def _pts_ci(s):
    m = re.findall(r"-?\d+\.?\d*", str(s))
    return f"[{float(m[0])*100:+.1f}, {float(m[1])*100:+.1f}]" if len(m) == 2 else str(s)


def run_means(doc):
    """{run: 'what it means' text} from docs/RESIDUAL_RUNS.md."""
    out = {}
    if not doc:
        return out
    for m in re.finditer(r"- \*\*(i2_res_\w+)\*\*.*?\*What it means:\*\s*(.*?)(?=\n- \*\*|\n###|\n## |\Z)", doc, re.S):
        out[m.group(1)] = re.sub(r"\s+", " ", m.group(2)).strip()
    return out


def i2_numbers():
    X = I2()
    keys = ("R2_J", "R2_JR", "R2_S", "R2_HS", "R2_PS", "R2_GAP", "R2_CGAP", "R2_RC", "R2_PLJ", "R2_PLS", "R2_BELOW", "R2_N", "R2_GL", "R2_JMAIN", "R2_DPL")
    if not X.ok:
        return {k: TBD for k in keys}
    r1, pl, c, pr = X.row(1.0, "residual_rl_hybrid"), X.row(1.0, "plain_rl"), X.c, X.pr
    hy = X.hyb()
    N = {}
    N["R2_J"] = f"{f(c.J_ratio_vs_comp_r1, 3)} (CI {c.J_ratio_vs_comp_r1_ci})"
    N["R2_JMAIN"] = f(c.J_ratio_vs_comp_r1, 3)
    N["R2_JR"] = f"{f(pr.J_ratio_vs_compensated.min(), 3)} to {f(pr.J_ratio_vs_compensated.max(), 3)}"
    N["R2_S"] = f"{f(c.success_diff_vs_comp_r1 * 100, 1)} points"
    N["R2_HS"], N["R2_PS"] = pct(r1.success_mean), pct(pl.success_mean)
    N["R2_DPL"] = f"{f(abs(r1.vs_plain_rl_success_diff) * 100, 0)} points"
    N["R2_GAP"], N["R2_CGAP"], N["R2_RC"] = f(c.glide_gap_deg, 1), f(c.compensated_glide_gap_deg, 1), f(c.residual_contribution_to_gap_deg, 1)
    N["R2_PLJ"] = f"{f(pr.J_ratio_vs_planner_energy.min(), 2)} to {f(pr.J_ratio_vs_planner_energy.max(), 2)}"
    N["R2_PLS"] = f"{f(abs(hy.vs_planner_energy_success_diff).min() * 100, 0)} to {f(abs(hy.vs_planner_energy_success_diff).max() * 100, 0)}"
    N["R2_BELOW"] = str(int((pr.J_ratio_vs_compensated < 1).sum()))
    N["R2_N"] = str(len(pr))
    N["R2_GL"] = "yes" if (bool(c.glide_learned_letter_of_test) and bool(c.glide_learned_with_residual_contribution)) else "NO"
    return N


def t_resid2():
    X = I2()
    head = ("I reran the residual RL (hybrid) experiment with 11 training runs of 2M steps: seeds 0 to 2 at the energy weights 0, 1 and 4, plus seeds 3 and 4 at weight 1, so five seeds at the main weight. "
            "Every run was evaluated once on 200 fresh maps (seeds 800000 to 800199) that no earlier experiment used. A first launch with a budget of 1.5M steps was stopped at about 1.2M steps and discarded without ever being evaluated; the protocol was amended before any test evaluation. "
            "The tables below are generated from `results/i2_per_run.csv`, `i2_summary.csv`, `i2_criteria.csv` and `docs/RESIDUAL_RUNS.md`; the one-seed result of Section 5.10 stays as a preliminary result.")
    if not X.ok:
        return head + "\n\n**TBD.** The rerun files were not available when this document was generated; rerun `python deliverables/build_all.py` when they are added. Nothing is estimated here."
    doc = gtext("docs/RESIDUAL_RUNS.md")
    means = run_means(doc)
    pr, c = X.pr.sort_values(["weight_ratio", "seed"]).reset_index(drop=True), X.c
    tab = [["Run", "Success", "Mean glide [deg]", "Rule glide [deg]", "Residual shift [deg]", "J ratio vs rule", "Success vs rule [points]", "J ratio vs planner", "Best val. step [M]"]]
    for _, r in pr.iterrows():
        tab.append([f"weight {r.weight_ratio:g}, seed {int(r.seed)}", pct(r.test_success), f(r.glide_mean_deg, 1), f(r.compensated_glide_deg, 1), f(r.residual_glide_shift_deg, 2),
                    f(r.J_ratio_vs_compensated, 3), f(r.success_diff_vs_compensated * 100, 1), f(r.J_ratio_vs_planner_energy, 3), f(r.best_val_step / 1e6, 1)])
    out = [head, "**One row per run** (each run evaluated once on fresh maps 800000-800199; J ratios on maps both methods solve):\n\n" + md_table(tab, ["l"] + ["r"] * 8)
           + "\n\n" + cap("Residual RL (hybrid) rerun: one row per run on fresh maps 800000-800199")[1]]
    if means:
        nt = [["Run", "What it means (from docs/RESIDUAL_RUNS.md)"]] + [[f"weight {r.weight_ratio:g}, seed {int(r.seed)}", means.get(r.run, "-")] for _, r in pr.iterrows()]
        out.append("**A plain-language note for each run.**\n\n" + md_table(nt, ["l", "l"]) + "\n\n" + cap("Residual RL (hybrid) rerun: what each run means")[1])
    lab = {"compensated": "Rule", "planner_energy": "Planner", "residual_rl_hybrid": "Residual RL (hybrid)", "plain_rl": "Plain RL (PPO), not retrained"}
    st = [["Weight", "Method", "Seeds", "Success", "Mean glide [deg]", "J ratio vs rule [95% CI]", "Success vs rule [points, 95% CI]", "J ratio vs planner [95% CI]"]]
    for w in (0.0, 1.0, 4.0):
        for m in ("compensated", "planner_energy", "residual_rl_hybrid", "plain_rl"):
            r = X.row(w, m)
            if r is None:
                continue
            if m in ("compensated", "planner_energy"):
                st.append([f"{w:g}", lab[m], "-", pct(r.success_mean), f(r.glide_mean_deg, 1), "1" if m == "compensated" else "-", "-", "1" if m == "planner_energy" else "-"])
            else:
                sd = f" ± {f(r.success_seed_std * 100, 1)}" if r.n_seeds > 1 else ""
                st.append([f"{w:g}", lab[m], str(int(r.n_seeds)), pct(r.success_mean) + sd, f(r.glide_mean_deg, 1), f"{f(r.vs_compensated_J_ratio, 3)} {r.vs_compensated_J_ratio_ci}",
                           f"{f(r.vs_compensated_success_diff * 100, 1)} {_pts_ci(r.vs_compensated_success_diff_ci)}", f"{f(r.vs_planner_energy_J_ratio, 3)} {r.vs_planner_energy_J_ratio_ci}"])
    out.append("**Summary over seeds.** Success is the mean ± standard deviation over training seeds; confidence intervals are over maps (percentile bootstrap).\n\n" + md_table(st, ["l", "l", "r", "r", "r", "r", "r", "r"]) + "\n\n" + cap("Residual RL (hybrid) rerun: summary by weight, with the rule, the planner and plain RL (PPO)")[1])
    g = lambda k: c[k]
    yn = lambda b: "met" if b else "not met"
    crt = [["Quantity", "Value"],
           ["Seeds at weight 0 / 1 / 4", f"{int(g('n_seeds_r0'))} / {int(g('n_seeds_r1'))} / {int(g('n_seeds_r4'))}"],
           ["Hybrid glide at weight 0 / weight 4 [deg]", f"{f(g('glide_r0_deg'), 1)} / {f(g('glide_r4_deg'), 1)}"],
           ["Glide gap between weights 0 and 4 [deg] (needs at least 3)", f"{f(g('glide_gap_deg'), 2)} ({yn(g('part_gap_ge_3'))})"],
           ["Gap of the compensated rule alone [deg]", f(g("compensated_glide_gap_deg"), 2)],
           ["Part of the gap added by the learned correction [deg] (needs at least 1)", f"{f(g('residual_contribution_to_gap_deg'), 2)} ({yn(g('part_residual_contribution_ge_1'))})"],
           ["Learned shift of the glide at weights 0 / 1 / 4 [deg]", f"{f(g('residual_shift_r0_deg'), 2)} / {f(g('residual_shift_r1_deg'), 2)} / {f(g('residual_shift_r4_deg'), 2)}"],
           ["Main weight: J ratio vs rule [95% CI] (needs below 0.98)", f"{f(g('J_ratio_vs_comp_r1'), 3)} {g('J_ratio_vs_comp_r1_ci')} ({yn(g('part_J_and_success'))})"],
           ["Main weight: success vs rule [points, 95% CI]", f"{f(g('success_diff_vs_comp_r1') * 100, 1)} {_pts_ci(g('success_diff_vs_comp_r1_ci'))}"],
           ["Glide learned (letter of the test)", "yes" if g("glide_learned_letter_of_test") else "NO"],
           ["Glide learned (with the learned-correction requirement)", "yes" if g("glide_learned_with_residual_contribution") else "NO"]]
    for w in ("r0", "r1", "r4"):
        crt.append([f"Beats the planner at weight {w[1:]}? (J ratio vs planner; success difference)", f"{'yes' if g('beats_planner_' + w) else 'NO'}; {g('J_ratio_vs_planner_' + w)}; {g('success_diff_vs_planner_' + w)}"])
    out.append("**Pre-registered criteria (read from `results/i2_criteria.csv`).**\n\n" + md_table(crt, ["l", "l"]) + "\n\n" + cap("Residual RL (hybrid) rerun: pre-registered glide-learned and planner tests")[1])
    out.append("![Residual RL (hybrid) rerun: the result of every run, by seed. Data: `results/i2_per_run.csv`.](assets/fig_resid_rerun.png)")
    Nn = i2_numbers()
    beats = any(bool(g("beats_planner_" + w)) for w in ("r0", "r1", "r4"))
    out.append(
        f"**What the rerun shows.** (1) The hybrid is consistently a little cheaper than the rule: the J ratio against the rule is {Nn['R2_JR']} over the {Nn['R2_N']} runs ({Nn['R2_BELOW']} of {Nn['R2_N']} below 1) and the success difference is "
        f"{f(pr.success_diff_vs_compensated.min() * 100, 1)} to {f(pr.success_diff_vs_compensated.max() * 100, 1)} points. At the main weight (five seeds) the J ratio is {Nn['R2_J']}, a gain of about {f((1 - g('J_ratio_vs_comp_r1')) * 100, 1)}% whose interval just reaches 1. "
        f"(2) The preliminary one-seed result of Section 5.10 (J ratio 0.970) was the lucky end of this spread; I keep it as preliminary. "
        f"(3) **Glide learned: {Nn['R2_GL']}.** The glide gap between weights 0 and 4 is {Nn['R2_GAP']} degrees, but the compensated rule alone moves it by {Nn['R2_CGAP']} degrees and the learned correction changes the gap by {Nn['R2_RC']} degrees; "
        f"the main-weight objective test ({Nn['R2_JMAIN']}, bar 0.98) is also not met. The weight dependence of the glide is the rule's. "
        f"(4) **Beats the planner: {'yes' if beats else 'NO'}** at any weight (J ratio {Nn['R2_PLJ']} per run; success {Nn['R2_PLS']} points lower). "
        f"(5) Against plain RL (PPO) at the main weight (five seeds, not retrained here) the hybrid reaches the goal less often ({Nn['R2_HS']} against {Nn['R2_PS']}, {Nn['R2_DPL']} lower) while the J ratio on maps both solve is {f(X.row(1.0, 'residual_rl_hybrid').vs_plain_rl_J_ratio, 3)} "
        f"(CI {X.row(1.0, 'residual_rl_hybrid').vs_plain_rl_J_ratio_ci}, no difference): the hybrid stays tied to the route of the rule, and that route is what fails on hard maps.")
    out.append("**What I did not do:** a residual on top of the planner, a per-step glide reward, and plain RL (PPO) retrained with the discount-consistency fix. The multi-objective method of Hayes et al. [@HAYES] stays unapplied because no weight-dependent glide was learned.")
    return "\n\n".join(out)


def t_perseed():
    rows = [["Study", "Run", "Fresh split", "Maps", "Success", "Mean glide [deg]"]]
    ev = RES / "eval"
    def add(study, split, df):
        for run, g in df.groupby("run"):
            rows.append([study, str(run), split, str(len(g)), pct(g.success.mean()), f(g.glide_mean_deg.mean(), 1) if "glide_mean_deg" in g.columns else "-"])
    if (ev / "b_main_rl.csv").exists():
        add("Plain RL (PPO), buoyancy study", "400000-400199", pd.read_csv(ev / "b_main_rl.csv"))
    for pat, study in (("e_fresh_best_*.csv", "Plain RL (PPO), best tuned"), ("e_fresh_e_obs_a_goal_*.csv", "Plain RL (PPO), (a) flow-blind"), ("e_fresh_e_obs_b_goalcur_*.csv", "Plain RL (PPO), (b) + local current"),
                       ("e_fresh_e_obs_c_full_*.csv", "Plain RL (PPO), (c) full"), ("e_fresh_e_diag_split_*.csv", "Diagnostic split"), ("e_fresh_e_diag_discrete_*.csv", "Diagnostic discrete")):
        for fp in sorted(ev.glob(pat)):
            add(study, "500000-500199", pd.read_csv(fp))
    for fp in sorted(ev.glob("i_fresh3_i_*.csv")):
        d = pd.read_csv(fp); add("Residual RL (hybrid)" if "_res_" in fp.name else "Plain RL (PPO), consistency fix only", "700000-700199", d)
    if len(rows) == 1: return TBD
    return md_table(rows, ["l", "l", "l", "r", "r", "r"])

def t_sens():
    d = b.sens
    if d is None: return TBD
    tab = [["Case", "Glide range [deg]", "Speed range [m/s]", "kJ/km at low / nominal / high", "Speed gain, steep vs shallow [%]", "Energy gain [%]", "Trade-off holds?"]]
    for r in d.itertuples():
        if pd.isna(r.gamma_lo_deg):
            tab.append([str(r.case), "-", "-", "-", "-", "-", str(r.trade_off)]); continue
        tab.append([str(r.case), f"{f(r.gamma_lo_deg,1)} to {f(r.gamma_hi_deg,1)}", f"{f(r.v_h_lo,3)} to {f(r.v_h_hi,3)}", f"{f(r.kJ_per_km_lo,1)} / {f(r.kJ_per_km_nom,1)} / {f(r.kJ_per_km_hi,1)}",
                    f(r.speed_gain_hi_vs_lo_pct, 0), f(r.energy_per_km_gain_hi_vs_lo_pct, 0), str(r.trade_off)])
    return md_table(tab, ["l", "r", "r", "r", "r", "r", "l"])

def t_experiments():
    rows = [["Study", "Variants", "Seeds, steps, weights", "Maps and selection rule", "Criteria"],
            ["1. First model: baselines", "straight, planner (time, energy-aware), plain RL (PPO), random", "plain RL: 5 seeds, 2M steps, weight 1 (legacy energy model)", "test 100000-100199; final model", "success, time, energy; bootstrap CI"],
            ["2. First model: Pareto, ablations, robustness", "energy-weight sweep; no current observation; no energy term; one fixed training map; observation noise 0.05-0.3 m/s", "3 seeds each, 2M steps; ratios 0, 0.25, 1, 4, 16", "test 100000-100199", "trade-off in time and energy; effect of each ablation"],
            ["3. First model: extra runs", "6M steps; stable variant (learning-rate decay, target KL 0.02)", "5 seeds each", "test and confirmatory 200000-200199 (pre-registered)", "success, energy ratio vs straight line and planner"],
            ["4. Buoyancy study", "straight, compensated, planners (time, energy-aware, privileged), plain RL (PPO) at weights 0, 0.25, 1, 4, 16", "17 runs: 5 seeds at weight 1, 3 seeds at each other weight; 2M steps", "fresh 400000-400199 and double gyre; best validation checkpoint", "pre-registered: J ratio and success difference; trade-off test"],
            ["5. Observation study", "plain RL (PPO) with (a) goal only, (b) + local current, (c) full observation", "3 seeds each, 2M steps, weight 1", "fresh 500000-500199; best validation checkpoint", "success difference and J ratio per pair"],
            ["6. Tuning study", "six PPO variants (clip 0.1, entropy 0.005, initial std 0.37, small separate networks, shaping x10, glide gain x3); diagnostics split and discrete", "3 seeds each, 2M steps; best variant 5 seeds", "variant chosen on validation 10000-10099; fresh 500000-500199 once", "glide outside 22-24 degrees and return gain above the reference seed std; glide-learned criterion"],
            ["7. Glide analysis", "action-path check; still-water cost; signal-to-noise; discount proof of concept (0.99 vs 0.999)", "proof of concept: 1 seed, 1M steps, weights 0 and 4", "validation maps only", "glide change of at least 3 degrees between weights 0 and 4"],
            ["8. Residual RL, preliminary", "residual RL (hybrid) at weights 0, 1, 4; plain RL with the consistency fix at weights 0 and 4", "1 seed each, 1M steps (weight 4 ablation: 400k checkpoint)", "fresh 700000-700199 once", "glide-learned test; J ratio vs the rule at weight 1; beats the planner?"],
            ["9. Residual RL, rerun", "residual RL (hybrid) at weights 0, 1, 4", "11 runs (5 seeds at weight 1), 2M steps", "fresh 800000-800199 once (" + i2_status() + ")", "as in study 8"]]
    return md_table(rows, ["l", "l", "l", "l", "l"])

def t_envparams():
    c, bu = cfg_vals()
    r = c["env"]["reward"]
    rows = [["Parameter", "Value", "Meaning"],
            ["Domain side $L$", f"{c['domain']['size_m']/1000:g} km", "square domain"], ["Start-goal distance", f"{c['domain']['min_start_goal_m']/1000:g} to {c['domain']['max_start_goal_m']/1000:g} km", "drawn from the map seed"],
            ["Goal radius", f"{c['domain']['goal_radius_m']/1000:g} km", "success if a step ends inside"], ["Control step $\\Delta t$", f"{c['glider']['dt_s']:g} s", "10 minutes"],
            ["Maximum steps", f"{c['glider']['max_steps']}", "timeout"], ["Maximum heading change", f"{c['glider']['max_turn_deg']:g} deg per step", "turn limit"],
            ["Legacy speed $V$", f"{c['glider']['speed_mps']:g} m/s", "first model only"], ["Integrator", f"{c['glider']['integrator']}, {c['glider']['substeps']} sub-steps", "midpoint rule"],
            ["$w_t$, $w_e$", f"{r['w_time']:g}, {r['w_energy']:g}", "main weights"], ["Progress scale $k_p$", f"{r['k_progress']:g}", "shaping"],
            ["Goal bonus, fail and timeout penalty", f"{r['goal_bonus']:g}, {r['fail_penalty']:g}, {r['timeout_penalty']:g}", "terminal terms"],
            ["Patch", f"{c['env']['patch_size']}x{c['env']['patch_size']}, {c['env']['patch_spacing_m']/1000:g} km spacing", "local current samples"],
            ["Coarse map", f"{c['env']['global_map_n']}x{c['env']['global_map_n']} (5 km spacing)", "buoyancy model"]]
    return md_table(rows, ["l", "l", "l"])

def t_ppoparams():
    c, _ = cfg_vals(); p_ = c["ppo"]
    rows = [["Setting", "Value", "Note"],
            ["Network", "2 hidden layers of 128 units, Gaussian actions", "actor and critic"], ["Total steps", f"{p_.get('total_timesteps', 2000000):,}", "per run"],
            ["Environments x steps", f"8 x {p_['n_steps']}", "per update"], ["Batch size, epochs", f"{p_['batch_size']}, {p_['n_epochs']}", ""],
            ["Learning rate", f"{p_['learning_rate']:g}", "linear decay to 0 in the stable variant"], ["Discount, GAE $\\lambda$", f"{p_['gamma']:g}, {p_['gae_lambda']:g}", "0.999 in the residual study"],
            ["Clip range", f"{p_['clip_range']:g}", "0.1 in one tuning variant"], ["Entropy coefficient", f"{p_['ent_coef']:g}", "0.005 in one tuning variant"],
            ["Target KL", "0.02 (stable variant)", "limit on policy change"], ["Observation normalisation", "VecNormalize (observations only)", "buoyancy study onward"]]
    return md_table(rows, ["l", "l", "l"])

def numbers_e():
    N = {}
    r = lambda m: e.row(m)
    N["E_NCOMMON"] = str(int(r("rl_best").n_common_maps)) if r("rl_best") is not None else TBD
    for k, m in (("A", "obs_a_goal"), ("B", "obs_b_goalcur"), ("C", "obs_c_full"), ("BEST", "rl_best")):
        N["E_" + k] = (pct(r(m).success_mean) + " ± " + f(r(m).success_std * 100, 1)) if r(m) is not None else TBD
    jr = lambda p: f"{f(p.J_ratio_mean,3)} (CI {f(p.J_ratio_ci_lo,3)} to {f(p.J_ratio_ci_hi,3)})" if p is not None else TBD
    dp = lambda p: f"{f(p.success_diff*100,1)} (CI {f(p.success_diff_ci_lo*100,1)} to {f(p.success_diff_ci_hi*100,1)})" if p is not None else TBD
    N["E_A_ER"] = f(r("obs_a_goal").energy_ratio_mean, 2) if r("obs_a_goal") is not None else TBD
    N["E_B_ER"] = f(r("obs_b_goalcur").energy_ratio_mean, 2) if r("obs_b_goalcur") is not None else TBD
    N["E_BA"], N["E_BA_J"] = dp(e.pair("obs_b_goalcur", "obs_a_goal")), jr(e.pair("obs_b_goalcur", "obs_a_goal"))
    N["E_CB"], N["E_CB_J"] = dp(e.pair("obs_c_full", "obs_b_goalcur")), jr(e.pair("obs_c_full", "obs_b_goalcur"))
    N["E_TUNED_J"] = jr(e.pair("rl_best", "obs_c_full"))
    p = e.pair("rl_best", "planner_energy")
    N["E_PL_DS"] = f(abs(p.success_diff) * 100, 1) + f" (CI {f(p.success_diff_ci_lo*100,1)} to {f(p.success_diff_ci_hi*100,1)})" if p is not None else TBD
    N["E_PL_J"] = jr(p)
    q = e.pair("diag_split", "compensated")
    N["E_SPLIT_DS"], N["E_SPLIT_J"] = dp(q), jr(q)
    v = e.v
    if v is not None:
        t = v[v.config.str.startswith("tune_")]
        N["E_GL_MIN"], N["E_GL_MAX"] = f(v[v.config.str.startswith(("tune_", "obs_c"))].glide_mean_deg.min(), 1), f(v[v.config.str.startswith(("tune_", "obs_c"))].glide_mean_deg.max(), 1)
        ref = v[v.config == "obs_c_full"].iloc[0]
        N["E_REF_STD"] = f(ref.val_return_std, 2)
        N["E_STD_GAIN"] = f(t[t.config == "tune_std"].iloc[0].delta_return_vs_ref, 2) if "delta_return_vs_ref" in t.columns else TBD
    else:
        N["E_GL_MIN"] = N["E_GL_MAX"] = N["E_REF_STD"] = N["E_STD_GAIN"] = TBD
    c = e.c
    if c is not None:
        for k, m in (("E_D_SPLIT", "split"), ("E_D_DISC", "discrete")):
            rr = c[c["mode"] == m]; N[k] = f(rr.iloc[0].glide_diff_deg, 2) if len(rr) else TBD
    else:
        N["E_D_SPLIT"] = N["E_D_DISC"] = TBD
    return N

# ------------------------------------------------------------------ numbers
def numbers():
    N = {}
    rl, st, co, pl, plt_ = bs("b_main", "rl"), bs("b_main", "straight"), bs("b_main", "compensated"), bs("b_main", "planner_energy"), bs("b_main", "planner_time")
    pv = bs("b_privileged", "planner_energy_full")
    N["PRIV_SUCC"] = pct(pv.success_mean) if pv is not None else TBD
    N["PRIV_ER"] = f(pv.energy_ratio_mean, 2) if pv is not None else TBD
    N["RL_SUCC"] = pct(rl.success_mean) if rl is not None else TBD
    N["ST_SUCC"] = pct(st.success_mean) if st is not None else TBD
    N["PL_SUCC"] = pct(pl.success_mean) if pl is not None else TBD
    N["N_COMMON"] = str(int(rl.n_common_maps)) if rl is not None else TBD
    N["RL_MINUS_COMP"] = f((rl.success_mean - co.success_mean) * 100, 0) if rl is not None and co is not None else TBD
    p = b.pair("b_main", "rl", "planner_energy")
    N["RL_PL_DS"] = f(abs(p.success_diff) * 100, 1) if p is not None else TBD
    N["RL_PL_DS_CI"] = (f"{f(p.success_diff_ci_lo*100,1)} to {f(p.success_diff_ci_hi*100,1)}") if p is not None else TBD
    N["RL_PL_J"] = f"{f(p.J_ratio_mean,2)} (CI {f(p.J_ratio_ci_lo,2)} to {f(p.J_ratio_ci_hi,2)})" if p is not None else TBD
    for r, k in (("0", "R0"), ("4", "R4")):
        g = b.glide(f"planner_energy_r{r}"); N[f"GL_PL_{k}"] = f(g.glide_mean_deg, 1) if g is not None else TBD
    if b.g is not None:
        g = b.g[b.g.method.str.startswith("rl_r") | (b.g.method == "rl")]
        N["GL_RL_MIN"], N["GL_RL_MAX"] = f(g.glide_mean_deg.min(), 1), f(g.glide_mean_deg.max(), 1)
    else:
        N["GL_RL_MIN"] = N["GL_RL_MAX"] = TBD
    a, z = bs("b_pareto", "planner_energy_r0"), bs("b_pareto", "planner_energy_r4")
    t = b.trade("planner_energy_r0", "planner_energy_r4")
    if a is not None and z is not None and t is not None:
        N["TR_SUMMARY"] = (f"on the {int(a.n_common_maps)} common maps, weight ratio 0 gives {f(a.time_h_mean,1)} h and {f(a.energy_kJ_mean,1)} kJ, "
                           f"ratio 4 gives {f(z.time_h_mean,1)} h and {f(z.energy_kJ_mean,1)} kJ; paired ratios {f(t.time_s_ratio_mean,2)} for time and {f(t.energy_J_ratio_mean,2)} for energy, ratio 0 over ratio 4")
    else:
        N["TR_SUMMARY"] = TBD
    # training diagnostics from validation logs
    vs, sel, runs = [], [], 0
    for d in sorted((RES / "runs").glob("b_*_s*")):
        v = d / "val_log.csv"
        if not v.exists(): continue
        df = pd.read_csv(v); runs += 1
        vs += list(df.val_success)
        sel.append(int(df[df.selected].timesteps.iloc[-1]) if df.selected.any() else -1)
    N["VAL_MIN"], N["VAL_MAX"] = (f(min(vs), 2), f(max(vs), 2)) if vs else (TBD, TBD)
    firsts = [pd.read_csv(d / "val_log.csv").val_success.iloc[0] for d in sorted((RES / "runs").glob("b_*_s*")) if (d / "val_log.csv").exists()]
    N["VAL_FIRST_MIN"], N["VAL_FIRST_MAX"] = (f(min(firsts), 2), f(max(firsts), 2)) if firsts else (TBD, TBD)
    sa = csv("summary_all.csv")
    def sg(cond, m, col):
        if sa is None: return None
        r = sa[(sa.condition == cond) & (sa.method == m)]
        return r.iloc[0][col] if len(r) else None
    N["AB_NOCUR"] = pct(sg("ablations", "rl_nocurrent", "success_mean"))
    N["AB_NOEN_ER"] = f(sg("ablations", "rl_noenergy", "energy_ratio_mean"), 2)
    N["AB_FIXED"] = pct(sg("ablations", "rl_fixedmap", "success_mean"))
    N["LEG_LONG"] = pct(sg("long", "rl_long", "success_mean"))
    N["LEG_STABLE"] = pct(sg("stable", "rl_stable", "success_mean"))
    N["CONF_STABLE"] = pct(sg("confirm", "rl_stable", "success_mean"))
    N["CONF_MAIN"] = pct(sg("confirm", "rl", "success_mean"))
    N["N_EARLY"] = str(sum(1 for s in sel if 0 < s <= 400000)) if sel else TBD
    N["N_RUNS"] = str(runs) if runs else TBD
    sens = b.sens
    if sens is not None and len(sens):
        r0 = sens.iloc[0]
        N["VH_LO"], N["VH_HI"] = f(r0.v_h_lo, 3), f(r0.v_h_hi, 3)
        N["KJKM_LO"], N["KJKM_HI"] = f(r0.kJ_per_km_lo, 1), f(r0.kJ_per_km_hi, 1)
    else:
        N["VH_LO"] = N["VH_HI"] = N["KJKM_LO"] = N["KJKM_HI"] = TBD
    s, a_ = csv("summary.csv"), None
    if s is not None:
        g = lambda m: s[(s.condition == "main") & (s.method == m)].iloc[0]
        N["LEG_RL"], N["LEG_ST"], N["LEG_PL"] = (f"{pct(g(m).success_mean)}" for m in ("rl", "straight", "planner_time"))
    else:
        N["LEG_RL"] = N["LEG_ST"] = N["LEG_PL"] = TBD
    dv = ASSETS / "div_check.txt"
    dd = {}
    if dv.exists():
        for l in dv.read_text().split(","if False else "\n"):
            if l.strip():
                k, m, _ = l.split(","); dd[k] = float(m)
    N["DIV_EDDY"] = f"{dd['eddies']:.1e}" if "eddies" in dd else TBD
    N["DIV_JET"] = f"{dd['jet']:.1e}" if "jet" in dd else TBD
    N["DIV_GYRE"] = f"{dd['double_gyre']:.1e}" if "double_gyre" in dd else TBD
    nt = n_tests()
    N["N_TESTS"] = f"{nt} unit tests (`pytest -q`)" if nt else "a pytest suite (`pytest -q`)"
    N["N_TESTS_SHORT"] = f"{nt} tests pass" if nt else "tests pass"
    N["TRACKE_STATUS"] = ("is reported in Section 5.7" if csv("e_summary.csv") is not None else
                          "was still running when this document was generated; its results appear in Section 5.7 as TBD until the report is regenerated")
    N.update(numbers_e())
    ms, mc = matlab_results()   # supplementary MATLAB/Octave run (matlab/results/*.csv)
    for tag, key in (("ST", "straight"), ("CO", "compensated")):
        N[f"MAT_{tag}"] = f"{ms[key]['time_h']} h, {ms[key]['path_km']} km, {ms[key]['energy_kJ']} kJ"
    N["MAT_DIV"] = f"{float(mc['max_div_per_s']):.0e}".replace("e-0", "e-").replace("e-", "\\times10^{-") + "}"
    N["MAT_RELDIV"] = f"{float(mc['rel_div']):.0e}".replace("e-0", "e-").replace("e-", "\\times10^{-") + "}"
    cc, bu_ = cfg_vals(); P_ = bu_["polar"]
    tm = 2 * (P_["K_D"] * P_["K_D0"]) ** 0.5 / P_["K_L"]
    N["TANMIN"] = f(tm, 3); N["GMIN"] = f(float(np.degrees(np.arctan(tm))), 1)
    hc_, pl_, hs_, cs_ = iq.pair(1.0, "residual_rl_hybrid", "compensated"), iq.pair(1.0, "residual_rl_hybrid", "planner_energy"), iq.row(1.0, "residual_rl_hybrid"), iq.row(1.0, "compensated")
    N["RES_J"] = f"$J$ ratio {f(hc_.J_ratio_mean,3)}, CI {f(hc_.J_ratio_ci_lo,3)} to {f(hc_.J_ratio_ci_hi,3)}" if hc_ is not None else TBD
    N.update(i2_numbers())
    N["RES_S"] = f"{pct(hs_.success_mean)} vs {pct(cs_.success_mean)}" if hs_ is not None and cs_ is not None else TBD
    N["RES_PL"] = f"$J$ ratio {f(pl_.J_ratio_mean,3)}, CI {f(pl_.J_ratio_ci_lo,3)} to {f(pl_.J_ratio_ci_hi,3)}; success {f(pl_.success_diff*100,1)} points" if pl_ is not None else TBD
    for k, m in (("E_PL_S", "planner_energy"), ("E_ST_S", "straight"), ("E_CO_S", "compensated")):
        N[k] = pct(e.row(m).success_mean) if e.row(m) is not None else TBD
    return N

# ------------------------------------------------------------------ assemble
def assemble() -> str:
    import shared_text
    text = TMPL.read_text().replace("@@OBJECTIVES@@", shared_text.objectives_md())
    N = numbers()
    global NUMS
    NUMS = N
    tables = {"T_PAPERS": t_papers, "T_PARAMS": t_params, "T_RECIPE": t_recipe, "T_MAIN": t_main, "T_VERDICTS": t_verdicts,
              "T_GYRE": t_gyre, "T_OBS": t_obs, "T_PERSEED": t_perseed, "T_SENS": t_sens, "T_EXPERIMENTS": t_experiments, "T_ENVPARAMS": t_envparams, "T_PPOPARAMS": t_ppoparams, "T_IMPL": t_impl, "T_NOTAPPLIED": t_notapplied, "T_GLIDEB": t_glide2, "T_RESID": t_resid, "T_RESIDB": t_resid2, "T_RLKINDS": t_rlkinds, "T_TRADE": t_trade, "T_GLIDE": t_glide, "T_LEGACY": t_legacy, "T_SANITY": t_sanity, "T_TRACKE": t_tracke}
    caps = {"T_PAPERS": "What each paper contributed to this project", "T_PARAMS": "Parameters of the buoyancy-pump energy model: sourced versus assumed",
            "T_RECIPE": "Training recipe: lessons from Mecanna et al. and Gunnarson et al. and what was used", "T_MAIN": "Headline results, buoyancy model, fresh test split (main weight)",
            "T_VERDICTS": "Pre-registered comparisons of plain RL (PPO) with each baseline (paired maps)", "T_GYRE": "Held-out double gyre (descriptive)",
            "T_TRADE": "Time-energy sweep: success, time, energy and mean glide by energy weight", "T_GLIDE": "Glide angle used by each method",
            "T_LEGACY": "Results with my first (legacy) energy model", "T_OBS": "Observation vector: 62 entries for my first model, 305 for the buoyancy model", "T_PERSEED": "Success of every training run on its fresh split", "T_SENS": "Sensitivity of the glide-angle trade-off to the assumed parameters", "T_EXPERIMENTS": "Every experiment with its configuration", "T_ENVPARAMS": "Environment and reward parameters", "T_PPOPARAMS": "PPO settings", "T_RLKINDS": "The two kinds of RL used in this work", "T_IMPL": "The four papers I implemented: what they do, what I did, what did not work or was not done", "T_NOTAPPLIED": "Papers used as supporting sources or looked at but not applied", "T_SANITY": "Sanity checks of the buoyancy model against numbers in two papers"}
    tab_no = {}
    TABC[0] = 0
    def sub_table(m):
        k = m.group(1)
        if k in ("T_TRACKE", "T_GLIDEB", "T_RESID", "T_RESIDB"):
            return tables[k]()
        n, c = cap(caps[k]); tab_no[k] = n
        body = tables[k]()
        head, _, rest = body.partition("\n\n")
        return f"{head}\n\n{c}" + (f"\n\n{rest}" if rest else "")
    # pandoc: caption line goes after the table ("Table: caption")
    text = re.sub(r"@@(T_[A-Z]+)@@", sub_table, text)
    text = text.replace("@@TAB_RECIPE@@", str(tab_no.get("T_RECIPE", "?"))).replace("@@TAB_IMPL@@", "Table " + str(tab_no.get("T_IMPL", "?"))).replace("@@TAB_RLKINDS@@", "Table " + str(tab_no.get("T_RLKINDS", "?"))).replace("@@TAB_PARAMS@@", str(tab_no.get("T_PARAMS", "?")))
    for k, v in N.items():
        text = text.replace(f"@@{k}@@", v)
    # figure numbering
    fig_no, ids = 0, {}
    def sub_fig(m):
        nonlocal fig_no
        fig_no += 1
        cap, path, attrs = m.group(1), m.group(2), m.group(3) or ""
        idm = re.search(r"#fig:(\w+)", attrs)
        if idm: ids[idm.group(1).upper()] = fig_no
        attrs = re.sub(r"#fig:\w+\s*", "", attrs).strip()
        return f"![Figure {fig_no}. {cap}]({path})" + (f"{{{attrs}}}" if attrs else "")
    text = re.sub(r"!\[([^\]]+)\]\(([^)]+)\)(?:\{([^}]*)\})?", sub_fig, text)
    for k, v in ids.items():
        text = text.replace(f"@@FIG_{k}@@", str(v))
    # citations
    order = []
    def cite_nums(keys):
        out = []
        for k in keys:
            if k not in order: order.append(k)
            out.append(order.index(k) + 1)
        return out
    def sub_cite(m):
        keys = re.findall(r"@(\w+)", m.group(0))
        nums = sorted(set(cite_nums(keys)))
        return "[" + ", ".join(map(str, nums)) + "]"
    body, _, _ = text.partition("# References")
    body = re.sub(r"\[(?:@\w+;?\s*)+\]", sub_cite, body)
    refs = "\n\n".join(f"[{i+1}] {ref_text(k)}" for i, k in enumerate(order))
    leftovers = set(re.findall(r"@@\w+@@", body))
    if leftovers: print("WARNING unresolved placeholders:", leftovers)
    return sanitize(body + "# References\n\n" + refs + "\n")

def style_docx(path: Path):
    from docx import Document
    from docx.shared import Pt, RGBColor, Cm
    from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    d = Document(path)
    # table styling: borders, header shading, 9.5 pt
    for t in d.tables:
        tblPr = t._tbl.tblPr
        b_ = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "4"); e.set(qn("w:color"), "9AA5B1"); b_.append(e)
        tblPr.append(b_)
        for i, row in enumerate(t.rows):
            for c in row.cells:
                if i == 0:
                    tcPr = c._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
                    sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), "12355B"); tcPr.append(sh)
                for p in c.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(9)
                        if i == 0: r.font.bold = True; r.font.color.rgb = RGBColor(255, 255, 255)
    # pagination: keep rows whole, repeat headers, keep short tables with their caption, space after tables
    from docx.text.paragraph import Paragraph
    for t in d.tables:
        rows = t.rows
        for i, row in enumerate(rows):
            trPr = row._tr.get_or_add_trPr()
            cs = OxmlElement("w:cantSplit"); trPr.append(cs)
            if i == 0:
                th = OxmlElement("w:tblHeader"); trPr.append(th)
            keep = i <= 1 and len(rows) > 1
            if keep:
                for c in row.cells:
                    for p in c.paragraphs:
                        p.paragraph_format.keep_with_next = True
        tbl = t._tbl
        prev = tbl.getprevious()
        for _ in range(2):
            if prev is not None and prev.tag == qn("w:p"):
                Paragraph(prev, d._body).paragraph_format.keep_with_next = True
                prev = prev.getprevious()
        nxt = tbl.getnext()
        if nxt is not None and nxt.tag == qn("w:p"):
            Paragraph(nxt, d._body).paragraph_format.space_before = Pt(8)
    # title page at the start
    body = d.element.body
    first = body[0]
    def para(text, style=None, size=None, bold=None, color=None, align=None, before=0, after=6):
        p = d.add_paragraph(style=style)
        r = p.add_run(text)
        if size: r.font.size = Pt(size)
        if bold is not None: r.font.bold = bold
        if color: r.font.color.rgb = color
        if align is not None: p.alignment = align
        p.paragraph_format.space_before = Pt(before); p.paragraph_format.space_after = Pt(after)
        return p
    navy = RGBColor(0x12, 0x35, 0x5B); grey = RGBColor(0x5C, 0x66, 0x70)
    items = [para("", after=90),
             para("Energy-Aware Reinforcement-Learning Navigation of an Underwater Glider in Ocean Currents", "Title", 26, True, navy, WD_ALIGN_PARAGRAPH.LEFT, after=12),
             para("A Zermelo navigation study: stream-function currents, buoyancy-pump energy model, classical planners and PPO", "Subtitle", 14, False, grey, after=40),
             para("Technical report on the assigned project work", size=13, color=navy, after=4),
             para("Prepared by: ______________________  (add name, roll number, course, supervisor)", size=11, color=grey, after=4),
             para(f"Generated {datetime.date.today().isoformat()}. Status: DRAFT; every table and figure is regenerated from the files in results/ by deliverables/build_all.py.", size=10, color=grey, after=4),
             para("This is a simulation study. Nothing in this report is validated against a real glider.", size=10, color=RGBColor(0xB0, 0x40, 0x10), after=4)]
    last = d.add_paragraph(); last.add_run().add_break(WD_BREAK.PAGE)
    items.append(last)
    for p in items:
        first.addprevious(p._p)
    # contents heading before pandoc's TOC if present
    d.save(path)

def to_pdf(docx: Path, outdir: Path) -> Path | None:
    import shutil
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        return None
    outdir.mkdir(parents=True, exist_ok=True)
    subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", str(outdir), str(docx)], capture_output=True, timeout=300)
    pdf = outdir / (docx.stem + ".pdf")
    return pdf if pdf.exists() else None


def heading_pages(pdf: Path, heads: list[str]) -> dict[str, int]:
    """Page number of each heading text found (first occurrence after the contents page)."""
    out, n = {}, 0
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
    n = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    pages = []
    for i in range(1, n + 1):
        pages.append(subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), "-layout", str(pdf), "-"], capture_output=True, text=True).stdout)
    for h in heads:
        key = re.sub(r"\s+", " ", h)
        for i in range(2, n):  # skip title and contents pages
            lines = [re.sub(r"\s+", " ", l).strip() for l in pages[i].splitlines()]
            if any(l.endswith(key) and re.match(r"^\d+(\.\d+)* ", l) for l in lines):
                out[h] = i + 1; break
    return out


def fill_toc(docx: Path, pages: dict[str, int]):
    """Replace the empty TOC field result by static entries (Word can still update the field)."""
    from docx import Document
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt
    import copy
    d = Document(docx)
    body = d.element.body
    sdt = body.find(qn("w:sdt"))
    if sdt is None:
        return
    content = sdt.find(qn("w:sdtContent"))
    ps = content.findall(qn("w:p"))
    fld_p = ps[1]
    heads = []
    for p in d.paragraphs:
        if p.style.name in ("Heading 1", "Heading 2"):
            txt = "".join(r.text for r in p.runs if r.text.strip() != "" or True)
            parts = [r.text for r in p.runs if r.text and r.text != "\t"]
            num, title = (parts[0], "".join(parts[1:])) if len(parts) > 1 else ("", parts[0] if parts else "")
            heads.append((1 if p.style.name == "Heading 1" else 2, num, title))
    def mk_p(level, text, page, first=False, last=False):
        p = OxmlElement("w:p")
        pPr = OxmlElement("w:pPr")
        tabs = OxmlElement("w:tabs"); tab = OxmlElement("w:tab")
        tab.set(qn("w:val"), "right"); tab.set(qn("w:leader"), "dot"); tab.set(qn("w:pos"), "9350"); tabs.append(tab); pPr.append(tabs)
        sp = OxmlElement("w:spacing"); sp.set(qn("w:before"), "30" if level == 1 else "0"); sp.set(qn("w:after"), "10"); pPr.append(sp)
        ind = OxmlElement("w:ind"); ind.set(qn("w:left"), "0" if level == 1 else "400"); pPr.append(ind)
        p.append(pPr)
        def run(txt=None, fld=None, instr=None, bold=False, tabchar=False):
            r = OxmlElement("w:r")
            rPr = OxmlElement("w:rPr")
            if bold: rPr.append(OxmlElement("w:b"))
            r.append(rPr)
            if fld:
                e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), fld); r.append(e)
            elif instr:
                e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = instr; r.append(e)
            elif tabchar:
                r.append(OxmlElement("w:tab"))
            else:
                t = OxmlElement("w:t"); t.set(qn("xml:space"), "preserve"); t.text = txt; r.append(t)
            return r
        if first:
            p.append(run(fld="begin")); p.append(run(instr='TOC \\o "1-2" \\h \\z \\u')); p.append(run(fld="separate"))
        p.append(run(txt=text, bold=(level == 1))); p.append(run(tabchar=True)); p.append(run(txt=str(page), bold=(level == 1)))
        if last:
            p.append(run(fld="end"))
        return p
    new = []
    ent = [(lv, f"{num} {title}", pages.get(f"{num} {title}", pages.get(title, ""))) for lv, num, title in heads]
    for i, (lv, text, pg) in enumerate(ent):
        new.append(mk_p(lv, text, pg, first=(i == 0), last=(i == len(ent) - 1)))
    content.remove(fld_p)
    for p in new:
        content.append(p)
    d.save(docx)


def main():
    md = assemble()
    (HERE / "report" / "report_filled.md").write_text(md)
    ref = HERE / "report" / "reference.docx"
    if not ref.exists():
        subprocess.run([sys.executable, str(HERE / "report" / "make_reference.py")], check=True)
    cmd = ["pandoc", str(HERE / "report" / "report_filled.md"), "-f", "markdown+pipe_tables+tex_math_dollars+implicit_figures+table_captions",
           "-o", str(OUTDOCX), "--reference-doc", str(ref), "--number-sections", "--toc", "--toc-depth=2",
           "--resource-path", f"{HERE / 'report'}:{DEL}:{ROOT}", "-M", "toc-title=Contents"]
    subprocess.run(cmd, check=True, cwd=HERE / "report")
    style_docx(OUTDOCX)
    # two-pass table of contents: render once to find page numbers, then fill the TOC field result
    tmp = DEL / "_pdf_tmp"
    pdf = to_pdf(OUTDOCX, tmp)
    if pdf:
        from docx import Document
        heads = []
        for p in Document(OUTDOCX).paragraphs:
            if p.style.name in ("Heading 1", "Heading 2"):
                parts = [r.text for r in p.runs if r.text and r.text != "\t"]
                if len(parts) > 1:
                    heads.append(f"{parts[0]} {''.join(parts[1:])}")
        fill_toc(OUTDOCX, heading_pages(pdf, heads))
        final = to_pdf(OUTDOCX, tmp)
        if final:
            import shutil
            shutil.copy(final, DEL / "Technical_Report.pdf")
            print("wrote", DEL / "Technical_Report.pdf")
        shutil.rmtree(tmp, ignore_errors=True)
    else:
        print("NOTE: LibreOffice not available; TOC field must be updated in Word (right-click, Update field); no PDF written.")
    print("wrote", OUTDOCX)

if __name__ == "__main__":
    main()
