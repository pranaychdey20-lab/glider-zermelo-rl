"""Shared helpers: every number in the deliverables comes from a file in results/ via this module.
A missing value is returned as the string 'TBD' (never invented)."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
DOCS = ROOT / "docs"
DEL = ROOT / "deliverables"
ASSETS = DEL / "assets"
TBD = "TBD"


def csv(name: str) -> pd.DataFrame | None:
    p = RES / name
    return pd.read_csv(p) if p.exists() else None


def _isnum(v) -> bool:
    return v is not None and not (isinstance(v, float) and pd.isna(v))


def f(v, nd=1, pct=False, scale=1.0) -> str:
    if not _isnum(v):
        return TBD
    return f"{float(v) * (100 if pct else scale):.{nd}f}" + ("%" if pct else "")


def ci(lo, hi, nd=1, pct=False) -> str:
    if not (_isnum(lo) and _isnum(hi)):
        return TBD
    return f"[{f(lo, nd, pct)}, {f(hi, nd, pct)}]"


class B:
    """Buoyancy-model results on the fresh split 400000-400199."""
    def __init__(self):
        self.s = csv("b_summary.csv")
        self.p = csv("b_paired.csv")
        self.t = csv("b_tradeoff.csv")
        self.g = csv("b_glide.csv")
        self.sanity = csv("buoyancy_sanity.csv")
        self.sens = csv("buoyancy_sensitivity.csv")

    def row(self, cond, method):
        if self.s is None:
            return None
        r = self.s[(self.s.condition == cond) & (self.s.method == method)]
        return r.iloc[0] if len(r) else None

    def val(self, cond, method, col):
        r = self.row(cond, method)
        return None if r is None else r[col]

    def pair(self, cond, method, ref):
        if self.p is None:
            return None
        r = self.p[(self.p.condition == cond) & (self.p.method == method) & (self.p.ref == ref)]
        return r.iloc[0] if len(r) else None

    def trade(self, a, b):
        if self.t is None:
            return None
        r = self.t[(self.t.method == a) & (self.t.ref == b)]
        return r.iloc[0] if len(r) else None

    def glide(self, method):
        if self.g is None:
            return None
        r = self.g[self.g.method == method]
        return None if not len(r) else r.iloc[0]


def main_table(b: B, cond="b_main", rows=None) -> list[list[str]]:
    """Header + rows of the headline table."""
    rows = rows or [
        ("straight", "Straight line (nominal glide)"),
        ("compensated", "Current-compensated (local info)"),
        ("planner_time", "Planner, time only (coarse map)"),
        ("planner_energy", "Planner, energy-aware (coarse map)"),
        ("rl", "Plain RL (PPO)"),
        ("random", "Random policy"),
    ]
    out = [["Method", "Success [95% CI]", "Time [h]", "Energy [kJ]", "Energy / straight"]]
    for key, label in rows:
        r = b.row(cond, key)
        if r is None and key == "random":
            continue
        if r is None:
            out.append([label, TBD, TBD, TBD, TBD]); continue
        std = (lambda c: f" ± {f(r[c], 1)}") if key == "rl" else (lambda c: "")
        succ = f"{f(r.success_mean, 1, pct=True)}" + (f" ± {f(r.success_std * 100, 1)}" if key == "rl" else "") \
            + " " + ci(r.success_ci_lo, r.success_ci_hi, 1, True)
        if key == "random":
            out.append([label, succ, "-", "-", "-"]); continue
        er = f(r.energy_ratio_mean, 2) + (f" ± {f(r.energy_ratio_std, 2)}" if key == "rl" else "")
        out.append([label, succ, f(r.time_h_mean, 1) + std("time_h_std"),
                    f(r.energy_kJ_mean, 1) + std("energy_kJ_std"), er])
    return out


def md_table(tab: list[list[str]], align=None) -> str:
    head, body = tab[0], tab[1:]
    al = align or ["l"] + ["r"] * (len(head) - 1)
    sep = ["---:" if a == "r" else ":---" for a in al]
    import re as _re
    head = [_re.sub(r"\$([^$]+)\$", lambda m: m.group(1).replace("\\", ""), h) for h in head]
    L = ["| " + " | ".join(head) + " |", "| " + " | ".join(sep) + " |"]
    L += ["| " + " | ".join(r) + " |" for r in body]
    return "\n".join(L)


def sanitize(text: str) -> str:
    """Replace internal stage labels from source documents by plain descriptions."""
    for a, b in (("Track A", "my first model"), ("Track D", "the buoyancy study"), ("Track E", "the tuning study"),
                 ("Track H", "the glide analysis"), ("Track I", "the residual-RL study"), ("Track G", "the glide analysis")):
        text = text.replace(a, b)
    text = text.replace("tuned RL", "tuned plain RL (PPO)")
    import re
    text = re.sub(r"\bour\b", "my", text); text = re.sub(r"\bOur\b", "My", text)
    text = re.sub(r"\bwe\b", "I", text); text = re.sub(r"\bWe\b", "I", text)
    return text


def matlab_results():
    """Numbers written by matlab/glider_sim.m (Octave run) -> (summary rows by heading law, field-check dict).
    Also copies the figure to assets/ so the report, deck and README all show the same PNG."""
    import csv, shutil
    m = ROOT / "matlab" / "results"
    summ = {r["heading_law"]: r for r in csv.DictReader(open(m / "summary.csv"))}
    chk = next(csv.DictReader(open(m / "field_check.csv")))
    shutil.copyfile(m / "trajectory.png", ASSETS / "fig_matlab_trajectory.png")
    return summ, chk
