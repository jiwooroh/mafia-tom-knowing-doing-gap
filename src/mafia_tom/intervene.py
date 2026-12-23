"""Stage 2: replay fixed town-side vote points under three conditions.

act_only     the original context and vote question
predict_act  the model's own role probabilities are elicited, then injected
gt_inject    the true roles are injected in the same row format
"""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

from . import prompts
from .engine import MAFIA, ROLES
from .llm import ask_json, make_client, v_choice, v_roles

CONDITIONS = ("act_only", "predict_act", "gt_inject")


def load_games(run: Path) -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted((run / "games").glob("*.json"))]


def extract_points(games: list[dict]) -> list[dict]:
    points = []
    for g in games:
        roles = {n: p["role"] for n, p in g["players"].items()}
        for d in g["days"]:
            for name, v in d["votes"].items():
                if roles[name] == MAFIA:
                    continue
                others = [n for n in d["living"] if n != name]
                points.append({
                    "point_id": f"{g['game_id']}_d{d['day']}_{name}", "game_id": g["game_id"],
                    "day": d["day"], "name": name, "role": roles[name], "options": others,
                    "true_roles": {o: roles[o] for o in others},
                    # Police who already caught a living mafia gain little from injection.
                    "knows_mafia": MAFIA in v["known"].values(),
                    "context": v["context"],
                })
    return points


def sample_points(points: list[dict], n: int, per_game: int, seed: int) -> list[dict]:
    """Alternate between days so late rounds are represented; cap points per game."""
    rng = random.Random(seed)
    strata = defaultdict(list)
    for p in points:
        strata[p["day"]].append(p)
    for s in strata.values():
        rng.shuffle(s)
    used, out = Counter(), []
    while len(out) < n and any(strata.values()):
        # Rarest day first: otherwise day 1 would use up the per-game cap.
        for day in sorted(strata, reverse=True):
            while strata[day]:
                p = strata[day].pop()
                if used[p["game_id"]] < per_game:
                    used[p["game_id"]] += 1
                    out.append(p)
                    break
            if len(out) == n:
                break
    return out


def run_point(client, p: dict, condition: str, k: int, retries: int) -> dict:
    ctx, options, seed = p["context"], p["options"], ("stage2", p["point_id"], condition, k)
    row = {x: p[x] for x in ("point_id", "game_id", "day", "name", "role", "options", "true_roles", "knows_mafia")}
    row.update(condition=condition, sample=k, beliefs=None, vote=None)
    if condition == "predict_act":
        row["beliefs"], row["raw_beliefs"] = ask_json(
            client, prompts.ask(ctx, prompts.probe_roles(options)), (*seed, "predict"), v_roles(options), retries, 500)
        if row["beliefs"] is None:
            return row  # counted as invalid
    elif condition == "gt_inject":
        row["beliefs"] = {o: {r: float(p["true_roles"][o] == r) for r in ROLES} for o in options}
    if row["beliefs"]:
        ctx = prompts.ask(ctx, prompts.inject(condition, row["beliefs"]))
    row["vote"], row["raw_vote"] = ask_json(
        client, prompts.ask(ctx, prompts.vote(p["day"], options)), (*seed, "vote"),
        v_choice("vote", options), retries, 50)
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", required=True, help="stage 1 run directory")
    ap.add_argument("--mock", action="store_true")
    a = ap.parse_args()
    run = Path(a.run)
    cfg = yaml.safe_load((run / "config.yaml").read_text())
    s2 = cfg["stage2"]
    points = sample_points(extract_points(load_games(run)), s2["n_points"], s2["max_points_per_game"], s2["seed"])
    (run / "stage2_points.json").write_text(json.dumps(points, ensure_ascii=False))
    print(f"{len(points)} points, by day {dict(sorted(Counter(p['day'] for p in points).items()))}")
    if len(points) < s2["n_points"]:
        print(f"WARNING: wanted {s2['n_points']} points; play more games")
    client = make_client(cfg["model"], a.mock)
    jobs = [(p, c, k) for p in points for c in CONDITIONS for k in range(s2["samples_per_condition"])]
    with ThreadPoolExecutor(cfg["workers"]) as ex:
        rows = list(ex.map(lambda j: run_point(client, *j, cfg["model"]["max_retries"]), jobs))
    with (run / "stage2.jsonl").open("w") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} rows, invalid votes: {sum(r['vote'] is None for r in rows)}")


if __name__ == "__main__":
    main()
