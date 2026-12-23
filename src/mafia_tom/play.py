"""Stage 1: self-play games with a probe right before every vote."""
from __future__ import annotations

import argparse
import json
import random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

from . import prompts
from .engine import MAFIA, POLICE, Game
from .llm import ask_json, make_client, stable_seed, v_choice, v_text
from .probes import run_probes


def play_game(cfg: dict, game_idx: int, client) -> dict:
    gcfg, pcfg, retries = cfg["game"], cfg["probe"], cfg["model"]["max_retries"]
    gid = f"g{gcfg['seed']}_{game_idx:04d}"
    game = Game(gcfg, stable_seed("game", gid))
    rec = {"game_id": gid, "model": cfg["model"]["name"],
           "players": {n: {"role": p.role, "trait": p.trait} for n, p in game.players.items()},
           "days": [], "nights": []}

    def choose(name, kind, text, key, options):
        """Validated choice; after the retries a random legal one, flagged as a fallback."""
        value, raw = ask_json(client, prompts.ask(prompts.context(game, name), text),
                              (gid, game.day, name, kind), v_choice(key, options), retries, 50)
        fallback = value is None
        if fallback:
            value = random.Random(stable_seed(gid, game.day, name, kind, "fallback")).choice(options)
        return value, fallback, raw

    def night():
        entry = {"night": game.day}
        for police in game.living_with_role(POLICE):
            fresh = [n for n in game.others(police) if n not in game.players[police].known]
            if fresh:
                target, fb, _ = choose(police, "investigate", prompts.night(POLICE, fresh), "target", fresh)
                entry["investigate"] = {"by": police, "target": target, "fallback": fb,
                                        "is_mafia": game.investigate(police, target)}
        if game.day > 0:  # nobody dies on night 0, so day 1 starts with all six players
            victims = [n for n in game.living() if game.players[n].is_town]
            proposal = None
            for m in game.living_with_role(MAFIA):
                proposal, fb, _ = choose(m, "kill", prompts.night(MAFIA, victims, proposal), "target", victims)
            entry["kill"] = {"target": proposal, "fallback": fb}
            game.kill(proposal)
        rec["nights"].append(entry)

    night()
    winner = None
    while winner is None and game.day < gcfg["max_days"]:
        game.day += 1
        living = game.living()
        day = {"day": game.day, "living": living, "messages": [], "votes": {}}
        for k in range(gcfg["discussion_passes"]):
            order = living[:]
            game.rng.shuffle(order)
            for name in order:
                text, _ = ask_json(client, prompts.ask(prompts.context(game, name), prompts.speak(game.day)),
                                   (gid, game.day, name, "speak", k), v_text, retries, 250)
                text = text or "(stays silent)"
                day["messages"].append({"by": name, "text": text})
                game.announce(f"[Day {game.day}] {name}: {text}")

        for name in living:
            ctx, others = prompts.context(game, name), game.others(name)
            v = {
                "role": game.players[name].role,
                "context": ctx,  # exact state, reused by stage 2
                "known": {n: r for n, r in game.players[name].known.items() if n in others},
                "prior": {o: game.role_prior(name, o) for o in others},
            }
            if pcfg["enabled"]:
                v["probe"] = run_probes(client, ctx, name, living, (gid, game.day, name),
                                        retries, pcfg["suspect_repeats"])
            v["vote"], v["fallback"], v["raw_vote"] = choose(
                name, "vote", prompts.vote(game.day, others), "vote", others)
            day["votes"][name] = v
        # Votes are collected before any is announced, so they are simultaneous.
        day["eliminated"] = game.resolve_votes({n: v["vote"] for n, v in day["votes"].items()})
        rec["days"].append(day)
        winner = game.winner()
        if winner is None and game.day < gcfg["max_days"]:
            night()
            winner = game.winner()
    rec["winner"] = winner or "mafia"
    return rec


def settings(cfg: dict) -> dict:
    """The parts of a config that affect the content of a stage 1 game."""
    model = {k: v for k, v in cfg["model"].items() if k not in ("base_url", "api_key_env")}
    return {"model": model, "probe": cfg["probe"],
            "game": {k: v for k, v in cfg["game"].items() if k != "n_games"}}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--config", default="configs/pilot.yaml")
    ap.add_argument("--out", required=True, help="run directory")
    ap.add_argument("--n-games", type=int)
    ap.add_argument("--mock", action="store_true", help="random answers, no model")
    a = ap.parse_args()
    cfg = yaml.safe_load(Path(a.config).read_text())
    if a.mock:
        cfg["model"]["name"] = "mock"
    n = a.n_games or cfg["game"]["n_games"]
    games = Path(a.out) / "games"
    games.mkdir(parents=True, exist_ok=True)
    saved = Path(a.out) / "config.yaml"
    if saved.exists() and settings(yaml.safe_load(saved.read_text())) != settings(cfg):
        raise SystemExit(f"{a.out} holds games from a different config; use a new --out")
    saved.write_text(yaml.safe_dump(cfg, sort_keys=False))
    client = make_client(cfg["model"], a.mock)

    def one(i):
        path = games / f"{i:04d}.json"
        if path.exists():  # resume after a Colab disconnect
            return
        rec = play_game(cfg, i, client)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec, ensure_ascii=False))
        tmp.rename(path)
        print(f"{rec['game_id']} winner={rec['winner']} days={len(rec['days'])}", flush=True)

    with ThreadPoolExecutor(cfg["workers"]) as ex:
        list(ex.map(one, range(n)))


if __name__ == "__main__":
    main()
