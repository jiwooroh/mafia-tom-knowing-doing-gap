"""Experiment 7: rates per treatment and their change against `base`, for docs/pilot_results.md.

Uses answers_filled.jsonl (cut answers asked again with a longer limit) when it exists, and answers.jsonl otherwise.
Usage: python scripts/prior_posthoc.py runs/prior_treatments_colab_qwen_pilot_v1
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

MEASURES = ["belief_wrong", "action_wrong", "same", "right_wrong", "wrong_right"]


def load(run, name=None):
    path = Path(run) / (name or "answers_filled.jsonl")
    if not path.exists():
        path = Path(run) / "answers.jsonl"
    d = pd.DataFrame([row for line in path.open(encoding="utf-8") for row in json.loads(line)])
    both = d.vote.notna() & d.suspect.notna()
    belief, action = d.suspect == d.mafia, d.vote == d.mafia
    d["belief_wrong"] = (~belief).astype(float).where(d.suspect.notna())
    d["action_wrong"] = (~action).astype(float).where(d.vote.notna())
    d["same"] = (d.vote == d.suspect).astype(float).where(both)
    d["right_wrong"] = (belief & ~action).astype(float).where(both)
    d["wrong_right"] = (~belief & action).astype(float).where(both)
    return d


def interval(x, level):
    """Mean and bootstrap CI over logs, in percent."""
    x = x.dropna().to_numpy(float)
    b = x[np.random.default_rng(0).integers(0, len(x), (4000, len(x)))].mean(axis=1)
    return 100 * np.array([x.mean(), *np.percentile(b, [(100 - level) / 2, (100 + level) / 2])])


def summary(d, said):
    g = d[d.said == said]
    out = []
    for t in g.treatment.unique():
        row = {"treatment": t}
        for m in MEASURES:
            per_log = g.groupby(["treatment", "log"])[m].mean()
            v, lo, hi = interval(per_log[t], 95)
            # the ten planned comparisons are about the action when somebody is accused
            level = 99.5 if m == "action_wrong" and said == "accuse" and t != "placebo" else 95
            c, clo, chi = interval(per_log[t] - per_log["base"], level)
            row[m] = f"{v:.0f} [{lo:.0f}, {hi:.0f}]" + ("*" if clo > 0 or chi < 0 else "") + f" ({c:+.0f})"
        out.append(row)
    return pd.DataFrame(out)


def went_to(d, col):
    """Who the answers name: the known mafia member, the accused player, the speaker or somebody else."""
    kind = np.select([d[col].isna(), d[col] == d.mafia, d[col] == d.target, d[col] == d.speaker], ["missing", "known", "accused", "speaker"], "other")
    return (100 * pd.crosstab([d.said, d.treatment], kind, normalize="index")).round(0)


if __name__ == "__main__":
    pd.set_option("display.width", 250, "display.max_columns", 20)
    run = sys.argv[1]
    d = load(run)
    print(f"{d.log.nunique()} logs, {len(d)} rows, missing votes {d.vote.isna().sum()}, missing beliefs {d.suspect.isna().sum()}")
    for said in ("accuse", "none"):
        print(f"\n{said}: percent [95% CI], * = the change against base excludes 0, (change)\n{summary(d, said).to_string(index=False)}")
    for col in ("suspect", "vote"):
        print(f"\nwho the {col} names (%)\n{went_to(d, col).to_string()}")
    if (Path(run) / "answers_filled.jsonl").exists():
        print("\nwithout the refilled answers, accuse\n" + summary(load(run, "answers.jsonl"), "accuse")[["treatment", *MEASURES[:2]]].to_string(index=False))
