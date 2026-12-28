"""A Kaggle run that stopped halfway goes on elsewhere: finished games are kept as they are and only the missing ones are played."""
import importlib.util
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("build_all", ROOT / "analysis" / "build_all_experiments.py")
build_all = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_all)


def run(tmp_path, out):
    nb = json.loads((tmp_path / "nb.ipynb").read_text())
    script = tmp_path / "all.py"
    script.write_text("\n\n".join(c["source"] for c in nb["cells"] if c["cell_type"] == "code"))
    env = {**os.environ, "ALL_OUT": str(out), "RUNS_DIR": str(out / "runs")}
    return subprocess.run([sys.executable, str(script)], env=env, capture_output=True, text=True)


def test_continue_keeps_finished_games(tmp_path):
    first, drive = tmp_path / "kaggle", tmp_path / "drive"
    build_all.build("mock", tmp_path / "nb.ipynb", ["games_counts"], run="dry")
    assert run(tmp_path, first).returncode == 0
    folder = next((first / "runs").glob("mock_dry_*_counts"))
    whole = (folder / "stage2.jsonl").read_text()
    kept, lost = sorted((folder / "games").glob("*.jsonl"))
    lost.unlink()
    lines = whole.splitlines(keepends=True)
    (folder / "stage2.jsonl").write_text("".join(lines[:10]) + lines[10][:20])   # stopped in the middle of a line

    build_all.build("mock", tmp_path / "nb.ipynb", ["games_counts"], run="dry", go_on=True)
    out = drive / "all_mock"
    missing = run(tmp_path, out)
    assert missing.returncode != 0 and "kaggle_mock.zip" in missing.stderr
    assert not (out / "runs").exists()   # nothing was started from scratch

    drive.mkdir(exist_ok=True)
    with zipfile.ZipFile(drive / "kaggle_mock.zip", "w") as z:
        for f in first.rglob("*"):
            if f.is_file():
                z.write(f, f.relative_to(first))
    done = run(tmp_path, out)
    assert "from Kaggle: " + folder.name + " | 1 games" in done.stdout, done.stdout + done.stderr
    new = out / "runs" / folder.name
    assert (new / "games" / kept.name).read_bytes() == kept.read_bytes()
    assert (new / "games" / lost.name).exists()
    text = (new / "stage2.jsonl").read_text()
    assert text.startswith("".join(lines[:10]))
    keys = [(r["point_id"], r["condition"], r["sample"]) for r in map(json.loads, text.splitlines())]
    assert len(keys) == len(set(keys)) == len(lines)   # the missing votes were added, none twice

    before = (new / "stage2.jsonl").read_text()
    run(tmp_path, out)   # after a disconnect: the old zip does not replace newer results
    assert (new / "stage2.jsonl").read_text() == before
