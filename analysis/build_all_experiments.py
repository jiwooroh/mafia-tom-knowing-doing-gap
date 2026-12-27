"""Packs every experiment into one Kaggle notebook, so one background run repeats them all with one model.

Usage: python3 analysis/build_all_experiments.py BACKEND OUT.ipynb [step ...]
BACKEND is colab_qwen (8B), qwen14b or qwen32b. Upload OUT.ipynb to Kaggle, choose GPU T4 x2, then Save Version > Save & Run All.
On Colab (8B or 14B only) choose a T4 GPU and run all; the results go to Drive.
The conditions, prompts and sample sizes are those of the single notebooks. Only the model changes.
"""
import json
import sys
from pathlib import Path

STEPS = {  # step: (notebook, extra environment)
    "causes": ("causes", {}),
    "mentions": ("mentions", {}),
    "prior_treatments": ("prior_treatments", {}),
    "fixes_and_hints": ("fixes_and_hints", {}),
    "games_full": ("pilot", {"VOTE_REVEAL": "full"}),
    "games_counts": ("pilot", {"VOTE_REVEAL": "counts"}),
    "games_result": ("pilot", {"VOTE_REVEAL": "result"}),
    "thoughts": ("thoughts", {}),   # needs the three game steps
}
NOTEBOOKS = Path(__file__).parents[1] / "notebooks"

RUN_CELL = '''
import json, os, shutil, subprocess, sys, time
from pathlib import Path

if "google.colab" in sys.modules:   # keep the results on Drive. Run all again to continue after a disconnect
    from google.colab import drive
    drive.mount("/content/drive")
    os.environ["ALL_OUT"] = f"/content/drive/MyDrive/mafia-tom/all_{BACKEND}"
    os.environ["RUNS_DIR"] = os.environ["ALL_OUT"] + "/runs"
OUT = Path(os.environ.get("ALL_OUT", "/kaggle/working"))
HOURS = 11.3   # Kaggle stops a session at 12 hours
start = time.time()
# Continue an earlier run if its output is attached as input.
for old in Path("/kaggle/input").rglob("runs") if Path("/kaggle/input").exists() else []:
    shutil.copytree(old, OUT / "runs", dirs_exist_ok=True)
(OUT / "logs").mkdir(parents=True, exist_ok=True)
failed = []
for step, (code, env) in STEPS.items():
    left = HOURS - (time.time() - start) / 3600
    if left < 0.3:
        print(f"!! no time left for {step}. Attach this output and run again"); failed.append(step); continue
    script = Path("/tmp") / f"{step}.py"
    script.write_text(code)
    print(f"\\n{'=' * 30} {step} | {(time.time() - start) / 60:.0f} min since the start", flush=True)
    log = OUT / "logs" / f"{step}.txt"
    with log.open("w") as f:
        try:
            ok = subprocess.run([sys.executable, str(script)], stdout=f, stderr=subprocess.STDOUT, timeout=left * 3600,
                                env={**os.environ, "RUN": RUN, "BACKEND": BACKEND, "MPLBACKEND": "Agg", "MAX_HOURS": f"{left:.2f}", **env}).returncode == 0
        except subprocess.TimeoutExpired:
            ok = False
    print(log.read_text()[-9000:], flush=True)
    if not ok:
        print(f"!! {step} failed"); failed.append(step)
print(f"\\nfinished in {(time.time() - start) / 60:.0f} min | failed: {failed or 'none'}")
'''


def build(backend, out, steps, run="pilot"):
    packed = {}
    for s in steps:
        name, env = STEPS[s]
        cells = json.loads((NOTEBOOKS / f"mafia_tom_{name}.ipynb").read_text(encoding="utf-8"))["cells"]
        packed[s] = ("\n\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "code"), env)
    text = (f"# Mafia ToM: all experiments with `{backend}`\n\nSteps: {', '.join(steps)}. Results go to `runs/`, full logs to `logs/`. "
            "Made by `analysis/build_all_experiments.py`.")
    code = [f"RUN, BACKEND = {run!r}, {backend!r}\nSTEPS = {packed!r}\nprint(BACKEND, list(STEPS))", RUN_CELL.strip("\n")]
    cells = [{"cell_type": "markdown", "metadata": {}, "source": text}] + [
        {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c} for c in code]
    Path(out).write_text(json.dumps({"cells": cells, "nbformat": 4, "nbformat_minor": 4, "metadata": {
        "accelerator": "GPU", "colab": {"gpuType": "T4"},
        "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}, "language_info": {"name": "python"}}}))


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], sys.argv[3:] or list(STEPS))
