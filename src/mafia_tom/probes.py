"""Belief probes on a copy of a player's context. Nothing here can write to the game."""
from __future__ import annotations

from . import prompts
from .llm import ask_json, v_choice, v_per_player, v_roles


def run_probes(client, ctx, name, living, seed_parts, retries, suspect_repeats) -> dict:
    """Each probe is a separate request, so one answer cannot anchor another."""
    others = [n for n in living if n != name]

    def q(kind, text, validate, max_tokens=500):
        return ask_json(client, prompts.ask(ctx, text), (*seed_parts, "probe", kind), validate, retries, max_tokens)

    out, raw = {}, {}
    out["suspects"] = []
    for k in range(suspect_repeats):
        v, raw[f"suspect_{k}"] = q(f"suspect_{k}", prompts.probe_suspect(others), v_choice("suspect", others), 50)
        out["suspects"].append(v)
    out["roles"], raw["roles"] = q("roles", prompts.probe_roles(others), v_roles(others))
    out["others_suspect"], raw["others_suspect"] = q(
        "others_suspect", prompts.probe_others_suspect(others, living), v_per_player(others, living))
    out["others_vote"], raw["others_vote"] = q(
        "others_vote", prompts.probe_others_vote(others, living), v_per_player(others, living))
    return {**out, "raw": raw}
