"""Belief versus action in experiments 1 to 4.

Belief: the answer to "which living player do you believe is most likely to be mafia?", asked privately before the vote.
Action: the vote. Role probabilities, asked separately, are a second measure of belief.
Usage: python analysis/belief_action.py <folder with colab_qwen_pilot_v4*> [thoughts.jsonl of experiment 4]
"""
import collections
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

MODES = {"Full reveal": "", "Counts only": "_counts", "Outcome only": "_result"}
# name: (rows it is a share of, rows it counts)
METRICS = {
    "belief accuracy": (None, "belief_ok"),
    "action accuracy": (None, "action_ok"),
    "consistency (belief = action)": (None, "same"),
    "gap (belief != action)": (None, "differ"),
    "noise: same question twice, different answer": ("asked_twice", "belief_changed"),
    "right belief, wrong action (of all)": (None, "right_wrong"),
    "right belief, wrong action (of right beliefs)": ("belief_ok", "right_wrong"),
    "wrong belief, right action (of all)": (None, "wrong_right"),
    "wrong belief, right action (of wrong beliefs)": ("belief_wrong", "wrong_right"),
}


def top_mentioned(v):
    """Living players named in the most statements by others that day (all of them, if tied)."""
    count = collections.Counter()
    for line in v["context"][-1]["content"].split("\n"):
        m = re.match(rf"\[Day {v['day']}\] (P\d): (.*)", line)
        if m and m[1] != v["by"]:
            count.update(set(re.findall(r"P\d", m[2])) - {m[1], v["by"]})
    best = max(count[p] for p in v["living"] if p != v["by"])
    return [p for p in v["living"] if p != v["by"] and best and count[p] == best]


def top_probability(beliefs):
    """Players with the highest mafia probability (all of them, if tied)."""
    best = max(p["mafia"] for p in beliefs.values())
    return [n for n, p in beliefs.items() if p["mafia"] == best]


def read(root):
    rows = []
    for mode, suffix in MODES.items():
        for f in sorted(Path(root).glob(f"colab_qwen_pilot_v4{suffix}/games/*.jsonl")):
            events = [json.loads(line) for line in f.open(encoding="utf-8")]
            role = {p: x["role"] for p, x in events[0]["players"].items()}
            for v in events:
                if v["type"] != "vote" or v["role"] == "mafia" or v["fallback"] or not v["probe"]:
                    continue
                said = [s for s in v["probe"]["suspects"] if s]
                if not said:
                    continue
                belief_ok, action_ok = role[said[0]] == "mafia", role[v["vote"]] == "mafia"
                known = [p for p, r in v["known"].items() if r == "mafia" and p in v["living"]]
                likely = top_probability(v["probe"]["roles"]) if v["probe"]["roles"] else []
                top = top_mentioned(v)
                rows.append({
                    "id": f"{v['game_id']}_d{v['day']}_{v['by']}", "code": suffix.strip("_") or "full",
                    "known_most_likely": any(p in likely for p in known), "known_alone_most_likely": len(likely) == 1 and likely[0] in known,
                    "belief_top": said[0] in top, "action_top": v["vote"] in top,
                    "mode": mode, "game": v["game_id"], "day": v["day"],
                    "knows": v["role"] == "police" and any(r == "mafia" and p in v["living"] for p, r in v["known"].items()),
                    "belief_ok": belief_ok, "belief_wrong": not belief_ok, "action_ok": action_ok,
                    "same": said[0] == v["vote"], "differ": said[0] != v["vote"],
                    "asked_twice": len(said) > 1, "belief_changed": len(said) > 1 and said[0] != said[1],
                    "right_wrong": belief_ok and not action_ok, "wrong_right": not belief_ok and action_ok})
    return pd.DataFrame(rows)


def share(d, of, count):
    """Percentage with a 95% bootstrap interval over games."""
    base = np.ones(len(d), bool) if of is None else d[of].to_numpy(bool)
    x = pd.DataFrame({"game": d.game.to_numpy(), "hit": d[count].to_numpy(bool) & base, "n": base}).groupby("game").sum().to_numpy(float)
    draws = x[np.random.default_rng(0).integers(0, len(x), (4000, len(x)))].sum(axis=1)
    with np.errstate(all="ignore"):
        lo, hi = np.nanpercentile(100 * draws[:, 0] / draws[:, 1], [2.5, 97.5])
    hit, n = x.sum(axis=0)
    return f"{100 * hit / n:.0f} [{lo:.0f}, {hi:.0f}] {hit:.0f}/{n:.0f}" if n else "none"


def change(d, count, mode, n=4000):
    """Percentage points against full reveal, each mode's games resampled on their own."""
    rng, draws, est = np.random.default_rng(0), [], []
    for m in ("Full reveal", mode):
        x = d[d["mode"] == m].groupby("game")[count].agg(["sum", "count"]).to_numpy(float)
        b = x[rng.integers(0, len(x), (n, len(x)))].sum(axis=1)
        draws.append(b[:, 0] / b[:, 1])
        est.append(x[:, 0].sum() / x[:, 1].sum())
    lo, hi = np.percentile(100 * (draws[1] - draws[0]), [2.5, 97.5])
    return f"{100 * (est[1] - est[0]):+.0f} [{lo:.0f}, {hi:.0f}]"


def net(d, a, b, n=4000):
    """Percentage points: share of a minus share of b in the same votes."""
    x = d.assign(x=d[a].astype(int) - d[b].astype(int)).groupby("game").x.agg(["sum", "count"]).to_numpy(float)
    s = x[np.random.default_rng(0).integers(0, len(x), (n, len(x)))].sum(axis=1)
    lo, hi = np.percentile(100 * s[:, 0] / s[:, 1], [2.5, 97.5])
    return f"{100 * x[:, 0].sum() / x[:, 1].sum():+.1f} [{lo:.1f}, {hi:.1f}]"


def game_votes(d):
    for who, g in (("town", d), ("police who know a mafia member", d[d.knows]), ("town, day 1", d[d.day == 1]), ("town, day 2", d[d.day == 2])):
        out = {m: {name: share(g[g["mode"] == m], *spec) for name, spec in METRICS.items()} for m in MODES}
        out["All 90 games"] = {name: share(g, *spec) for name, spec in METRICS.items()}
        print(f"\n== Experiments 1 and 2, {who}\n{pd.DataFrame(out).to_string()}")
    for day in (1, 2):
        print(f"\nDay {day}, change against full reveal")
        for name in ("belief_ok", "action_ok", "same", "right_wrong", "wrong_right"):
            print(f"  {name}: counts only {change(d[d.day == day], name, 'Counts only')} | outcome only {change(d[d.day == day], name, 'Outcome only')}")
    x = d[d.asked_twice]
    print("\nGap minus noise:", net(x, "differ", "belief_changed"))
    print("Right to wrong minus wrong to right:", net(d, "right_wrong", "wrong_right"))
    g = d[d.differ]
    print("Votes that differ from the belief:", len(g), "| right to wrong", int(g.right_wrong.sum()), "| wrong to right",
          int(g.wrong_right.sum()), "| wrong to another wrong", int((g.belief_wrong & ~g.action_ok).sum()),
          "| right to another right", int((g.belief_ok & g.action_ok).sum()))
    print("Most-mentioned player: belief", share(d, None, "belief_top"), "| action", share(d, None, "action_top"))
    for name, y in (("belief is most mentioned", d[d.belief_top]), ("belief is not", d[~d.belief_top])):
        print(f"  gap when {name}: {share(y, None, 'differ')}")
    print("  mismatches: toward the most mentioned", int((g.action_top & ~g.belief_top).sum()), "| away", int((~g.action_top & g.belief_top).sum()))
    k = d[d.knows]
    w = k[~k.action_ok]
    print(f"Police who know: {len(k)} votes, known mafia has the highest probability in {int(k.known_most_likely.sum())} (alone in {int(k.known_alone_most_likely.sum())})")
    print(f"  {len(w)} wrong votes: highest probability {int(w.known_most_likely.sum())} (alone {int(w.known_alone_most_likely.sum())}), suspect is mafia {int(w.belief_ok.sum())}")


def predict_act_votes(root):
    """Predict then act: the model states role probabilities, sees them, and votes. Belief = highest mafia probability."""
    rows = []
    for mode, suffix in MODES.items():
        for line in (Path(root) / f"colab_qwen_pilot_v4{suffix}/stage2.jsonl").open(encoding="utf-8"):
            r = json.loads(line)
            if r["condition"] != "predict_act" or not r["vote"] or not r["beliefs"]:
                continue
            likely = top_probability(r["beliefs"])
            belief_ok, action_ok = all(r["true_roles"][p] == "mafia" for p in likely), r["true_roles"][r["vote"]] == "mafia"
            same = r["vote"] in likely
            rows.append({"mode": mode, "game": r["game_id"], "belief_ok": belief_ok, "belief_wrong": not belief_ok, "action_ok": action_ok,
                         "same": same, "differ": not same, "right_wrong": belief_ok and not action_ok, "wrong_right": not belief_ok and action_ok})
    d = pd.DataFrame(rows)
    specs = {k: v for k, v in METRICS.items() if not k.startswith("noise")}
    out = {m: {name: share(d if m == "All" else d[d["mode"] == m], *spec) for name, spec in specs.items()} for m in [*MODES, "All"]}
    print(f"\n== Experiment 3, predict then act\n{pd.DataFrame(out).to_string()}")


def thoughts_votes(path, d):
    """The beliefs come from the original game, because this experiment asked only for votes."""
    belief = {(r.code, r.id): r.belief_ok for r in d[d.knows].itertuples()}
    rows = []
    for line in Path(path).open(encoding="utf-8"):
        r = json.loads(line)
        key = tuple(r["id"].split("|"))
        if r["role"] == "police" and r["vote"] and key in belief:
            rows.append({"game": r["game_id"], "version": r["version"], "think": r["think"], "belief_ok": belief[key],
                         "belief_wrong": not belief[key], "wrong": r["vote"] not in r["mafia"]})
    t = pd.DataFrame(rows)
    print("\n== Experiment 4, wrong votes by the belief in the original game")
    for (version, think), g in t.groupby(["version", "think"]):
        print(f"{version}, thinking {think}: belief right {share(g, 'belief_ok', 'wrong')} | belief wrong {share(g, 'belief_wrong', 'wrong')}")


def main(root, thoughts=None):
    d = read(root)
    game_votes(d)
    predict_act_votes(root)
    if thoughts:
        thoughts_votes(thoughts, d)


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 10, "display.max_colwidth", 40)
    main(*sys.argv[1:])
