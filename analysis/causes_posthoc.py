"""Post-hoc look at the causes experiment: who gets the votes, and does the place of the accusation matter?

Usage: python analysis/causes_posthoc.py <folder with votes.jsonl and situations.jsonl>
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

KEYS = ["log", "known", "accusers", "n_mafia", "rule"]


def read(path):
    return pd.DataFrame(json.loads(line) for line in Path(path).open(encoding="utf-8"))


def add_log_facts(situations):
    """Who accuses the target, and how many statements come after the last accusation."""
    rows = []
    for r in situations.itertuples():
        lines = re.findall(r"\[Day 1\] (P\d): (.*)", r.messages[-1]["content"])
        hits = [i for i, (_, text) in enumerate(lines) if r.target in text]
        rows.append({k: getattr(r, k) for k in KEYS} | {
            "accuser_names": sorted({lines[i][0] for i in hits}),
            "after_last": len(lines) - 1 - hits[-1] if hits else None,
            "last_speaker": lines[-1][0]})
    return pd.DataFrame(rows)


def kind(r):
    if r.vote == r.mafia:
        return "known mafia"
    if r.vote == r.target:
        return "accused player"
    return "accuser" if r.vote in r.accuser_names else "someone else"


def boot(table, stat, n=2000, seed=0):
    """95% interval of a statistic of a log x column table, resampling logs."""
    rng, values = np.random.default_rng(seed), table.to_numpy()
    draws = [stat(values[rng.integers(0, len(values), len(values))]) for _ in range(n)]
    return stat(values), *np.percentile(draws, [2.5, 97.5])


def main(folder):
    votes = read(Path(folder) / "votes.jsonl").merge(
        add_log_facts(read(Path(folder) / "situations.jsonl")), on=KEYS)
    votes["to"] = votes.apply(kind, axis=1)
    votes["miss"] = votes.vote != votes.mafia
    votes["hit_target"] = votes.vote == votes.target

    print("Share of votes by receiver")
    print(votes.groupby(KEYS[1:]).to.value_counts(normalize=True).unstack(fill_value=0).round(3), "\n")

    print("Knowing vs not knowing (2 mafia, no rule): votes for the accused player")
    same = votes[(votes.n_mafia == 2) & ~votes.rule]
    for a in (0, 1, 3):
        t = same[same.accusers == a].pivot_table(index="log", columns="known", values="hit_target")
        print(a, "accusers: known - unknown = %.3f [%.3f, %.3f]" % boot(t, lambda v: (v[:, 1] - v[:, 0]).mean()))

    known = votes[votes.known]
    print("\nPlanned factors at one accuser (wrong votes)")
    one = known[known.accusers == 1]
    for f in ("rule", "n_mafia"):
        t = one.pivot_table(index="log", columns=f, values="miss")
        print(f, "%.3f [%.3f, %.3f]" % boot(t, lambda v: (v[:, 1] - v[:, 0]).mean()))

    print("\nOne accuser: wrong votes by number of statements after the last accusation")
    print(one.groupby(["rule", "after_last"]).agg(logs=("log", "nunique"), miss=("miss", "mean"),
                                                 to_target=("hit_target", "mean")).round(3))
    print("\nOne accuser: how often the vote goes to the last speaker:",
          round((one.vote == one.last_speaker).mean(), 3))
    logs = one[~one.rule].groupby("log").miss.mean()
    print("Logs where every one-accuser vote without the rule is wrong:", int((logs == 1).sum()), "of", len(logs))


if __name__ == "__main__":
    pd.set_option("display.width", 200, "display.max_columns", 20)
    main(sys.argv[1])
