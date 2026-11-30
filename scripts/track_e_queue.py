"""observation study second-stage queue: fills free CPU slots (max 4 training processes in total, counted
with pgrep, so it can run next to scripts/track_e_train.py) once that launcher has started all
its runs. Priority: the extra seeds (3, 4) of the selected best configuration as soon as
results/e_best.txt exists, else the glide-control diagnostics in seed-major order."""
import subprocess
import sys
import time
from pathlib import Path

from glider_rl.experiments import all_runs, E_TUNE
from glider_rl.utils import RESULTS_DIR

ROOT = Path(__file__).resolve().parents[1]
first_out = RESULTS_DIR / "logs" / "track_e_train.out"
runs = {r.name: r for r in all_runs()}
diag = sorted([r for r in runs.values() if r.group in ("e_diag", "e_diag_w")],
              key=lambda r: (r.group == "e_diag_w" and 0.5 or r.seed, r.name))
started: set[str] = set()


def n_running() -> int:
    out = subprocess.run(["pgrep", "-fc", "glider_rl.train"], capture_output=True, text=True).stdout.strip()
    return int(out or 0)


def next_run():
    best = RESULTS_DIR / "e_best.txt"
    if best.exists():
        name = best.read_text().strip()
        prefix = "e_obs_c_full" if name == "obs_c_full" else f"e_tune_{name[5:]}"
        for s in (3, 4):
            r = f"{prefix}_s{s}"
            if r not in started and not (RESULTS_DIR / "runs" / r / "model.zip").exists():
                if prefix == "e_obs_c_full":
                    from glider_rl.experiments import Run, BUOYANCY_CONFIG
                    return Run(r, s, ["env.obs_variant=full"], "e_best", config=str(BUOYANCY_CONFIG))
                return runs[r]
    for r in diag:
        if r.name not in started and not (RESULTS_DIR / "runs" / r.name / "model.zip").exists():
            return r
    return None


while first_out.read_text().count(" start ") < 27:
    time.sleep(20)
while True:
    if (ROOT / "STOP_QUEUE").exists():
        break
    if n_running() < 4:
        r = next_run()
        if r is None:
            if not (RESULTS_DIR / "e_best.txt").exists():
                time.sleep(20)
                continue
            break
        cmd = [sys.executable, "-m", "glider_rl.train", "--run", r.name, "--seed", str(r.seed), "--config", r.config]
        if r.overrides:
            cmd += ["--set", *r.overrides]
        fh = open(RESULTS_DIR / "logs" / f"{r.name}.log", "w")
        subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT)
        started.add(r.name)
        print(time.strftime("%H:%M:%S"), "start", r.name, flush=True)
        time.sleep(15)
    time.sleep(10)
