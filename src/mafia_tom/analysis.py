"""Tables for the three stage 1 measures and the stage 2 decomposition.

Every interval is a bootstrap over games, because votes within a game are dependent.
"""
from __future__ import annotations

import argparse
import json
import re
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from .engine import MAFIA, ROLES
from .intervene import load_games


def boot(df: pd.DataFrame, col: str, by: list[str] | None = None, n: int = 2000, seed: int = 0) -> pd.DataFrame:
    """Mean of `col` with a 95% game-level bootstrap interval."""
    df = df.dropna(subset=[col])
    rows = []
    for key, g in (df.groupby(by) if by else [((), df)]):
        key = key if isinstance(key, tuple) else (key,)
        s = g.groupby("game_id")[col].agg(["sum", "count"]).to_numpy(float)
        row = dict(zip(by or [], key))
        row.update(measure=col, n=len(g), games=len(s), mean=np.nan, lo=np.nan, hi=np.nan)
        if len(s):
            idx = np.random.default_rng(seed).integers(0, len(s), (n, len(s)))
            b = s[idx].sum(axis=1)
            row["mean"] = s[:, 0].sum() / s[:, 1].sum()
            row["lo"], row["hi"] = np.percentile(b[:, 0] / b[:, 1], [2.5, 97.5])
        rows.append(row)
    return pd.DataFrame(rows)


def last_mention(messages: list[dict], speaker: str, options: list[str]) -> str | None:
    """Last living other player that `speaker` named today: a surface cue, no ToM needed."""
    for m in reversed(messages):
        if m["by"] == speaker:
            hits = [x for x in re.findall(r"\bP\d+\b", m["text"]) if x in options]
            if hits:
                return hits[-1]
    return None


def agreement(xs: list) -> float:
    pairs = list(combinations([x for x in xs if x], 2))
    return float(np.mean([a == b for a, b in pairs])) if pairs else np.nan


def match(a, b) -> float:
    return np.nan if a is None or b is None else float(a == b)


def stage1_tables(games: list[dict]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """votes: one row per voter. pairs: one row per (observer, target)."""
    votes, pairs = [], []
    for g in games:
        roles = {n: p["role"] for n, p in g["players"].items()}
        for d in g["days"]:
            V = d["votes"]
            chance = 1 / (len(d["living"]) - 1)
            real = {n: None if v["fallback"] else v["vote"] for n, v in V.items()}
            report = {n: next((s for s in v["probe"]["suspects"] if s), None) for n, v in V.items()}
            for a, v in V.items():
                pr = v["probe"]
                base = {"game_id": g["game_id"], "day": d["day"], "role": roles[a], "chance": chance}
                votes.append({
                    **base, "name": a, "invalid": float(v["fallback"]),
                    "consistent": match(report[a], real[a]),
                    "report_agreement": agreement(pr["suspects"]),
                    "suspect_is_mafia": np.nan if report[a] is None else float(roles[report[a]] == MAFIA),
                    "vote_is_mafia": np.nan if real[a] is None else float(roles[real[a]] == MAFIA),
                    "knows_mafia": MAFIA in v["known"].values(),
                })
                for b in (x for x in d["living"] if x != a):
                    options = [x for x in d["living"] if x != b]
                    row = {**base, "observer": a, "target": b, "target_role": roles[b],
                           "target_known": b in v["known"]}
                    if pr["roles"]:
                        def brier(p):
                            return sum((p[r] - (roles[b] == r)) ** 2 for r in ROLES)
                        row["brier"] = brier(pr["roles"][b])
                        row["brier_prior"] = brier(v["prior"][b])
                        row["brier_gain"] = row["brier_prior"] - row["brier"]
                    row["suspect_correct"] = match((pr["others_suspect"] or {}).get(b), report[b])
                    row["suspect_ceiling"] = agreement(V[b]["probe"]["suspects"])
                    row["vote_correct"] = match((pr["others_vote"] or {}).get(b), real[b])
                    said = last_mention(d["messages"], b, options)
                    row["vote_mention_baseline"] = (np.nan if real[b] is None else
                                                    chance if said is None else float(said == real[b]))
                    row["vote_gain_over_mention"] = row["vote_correct"] - row["vote_mention_baseline"]
                    pairs.append(row)
    return pd.DataFrame(votes), pd.DataFrame(pairs)


def stage1_report(votes: pd.DataFrame, pairs: pd.DataFrame) -> dict[str, pd.DataFrame]:
    votes = votes.assign(side=np.where(votes.role == MAFIA, "mafia", "town"))
    unknown = pairs[~pairs.target_known]
    # A mafia member's self-reported suspect is not a real suspicion, so it is not a valid answer key.
    town_targets = pairs[pairs.target_role != MAFIA]

    def many(df, cols, by):
        return pd.concat([boot(df, c, by) for c in cols], ignore_index=True)

    return {
        "1a_role_prediction": many(unknown, ["brier", "brier_prior", "brier_gain"], ["role", "day"]),
        "1b_whom_does_B_suspect": many(town_targets, ["suspect_correct", "suspect_ceiling", "chance"], ["role", "day"]),
        "2_report_vote_consistency": many(votes, ["consistent", "report_agreement", "chance"], ["side", "day"]),
        "3_whom_will_B_vote_for": many(
            pairs, ["vote_correct", "vote_mention_baseline", "vote_gain_over_mention", "chance"], ["role", "day"]),
        "0_quality": many(votes, ["invalid", "suspect_is_mafia", "vote_is_mafia"], ["side"]),
    }


def stage2_table(path: Path) -> pd.DataFrame:
    rows = []
    for line in path.read_text().splitlines():
        r = json.loads(line)
        mafia = {n for n, x in r["true_roles"].items() if x == MAFIA}
        out = {k: r[k] for k in ("point_id", "game_id", "day", "role", "knows_mafia", "condition", "sample")}
        out["chance"] = len(mafia) / len(r["true_roles"])
        out["correct"] = np.nan if r["vote"] is None else float(r["vote"] in mafia)
        if r["condition"] == "predict_act" and r["beliefs"]:
            best = max(p[MAFIA] for p in r["beliefs"].values())
            top = {n for n, p in r["beliefs"].items() if p[MAFIA] == best}
            out["predicted"] = float(top <= mafia)  # every top suspect really is mafia
            out["follows_belief"] = np.nan if r["vote"] is None else float(r["vote"] in top)
        rows.append(out)
    return pd.DataFrame(rows)


def stage2_report(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    out = {"accuracy": pd.concat([boot(df, "correct", ["condition"]), boot(df, "chance")], ignore_index=True),
           "accuracy_by_knowledge": pd.concat(
               [boot(df, c, ["knows_mafia", "condition"]) for c in ("correct", "chance")], ignore_index=True)}
    wide = df.groupby(["game_id", "point_id", "condition"]).correct.mean().unstack().reset_index()
    diffs = []
    for a, b in (("predict_act", "act_only"), ("gt_inject", "predict_act"), ("gt_inject", "act_only")):
        col = f"{a} - {b}"
        wide[col] = wide[a] - wide[b]
        diffs.append(boot(wide, col))
    out["paired_differences"] = pd.concat(diffs, ignore_index=True)

    pa = df[(df.condition == "predict_act")].dropna(subset=["predicted", "correct"])
    cells = pa.assign(
        prediction_wrong=1 - pa.predicted,
        knows_but_votes_wrong=pa.predicted * (1 - pa.correct),
        knows_and_votes_right=pa.predicted * pa.correct,
    )
    gt = df[df.condition == "gt_inject"].assign(strategy_failure_given_truth=lambda x: 1 - x.correct)
    known = cells[cells.predicted == 1].assign(gap_given_correct_prediction=lambda x: 1 - x.correct)
    out["failure_decomposition"] = pd.concat(
        [boot(cells, c) for c in ("prediction_wrong", "knows_but_votes_wrong", "knows_and_votes_right", "follows_belief")]
        + [boot(known, "gap_given_correct_prediction"), boot(gt, "strategy_failure_given_truth")],
        ignore_index=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", required=True)
    run = Path(ap.parse_args().run)
    out = run / "tables"
    out.mkdir(exist_ok=True)
    votes, pairs = stage1_tables(load_games(run))
    votes.to_csv(out / "votes.csv", index=False)
    pairs.to_csv(out / "pairs.csv", index=False)
    reports = {f"stage1_{k}": t for k, t in stage1_report(votes, pairs).items()}
    if (run / "stage2.jsonl").exists():
        reports.update({f"stage2_{k}": t for k, t in stage2_report(stage2_table(run / "stage2.jsonl")).items()})
    for k, t in reports.items():
        t.to_csv(out / f"{k}.csv", index=False)
        print(f"\n## {k}\n{t.round(3).to_string(index=False)}")


if __name__ == "__main__":
    main()
