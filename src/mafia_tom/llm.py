"""Model clients, JSON parsing and validated asking."""
from __future__ import annotations

import hashlib
import json
import os
import random
import re

from .engine import ROLES


def stable_seed(*parts) -> int:
    """Same call identity -> same seed, whatever other calls were made before it."""
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16) & 0x7FFFFFFF


class OpenAIClient:
    def __init__(self, cfg: dict):
        from openai import OpenAI

        self.cfg = cfg
        self.client = OpenAI(
            base_url=cfg.get("base_url"),
            api_key=os.environ.get(cfg.get("api_key_env") or "", "") or "EMPTY",
            max_retries=5,
            timeout=300,
        )

    def chat(self, messages: list[dict], seed: int, max_tokens: int) -> str:
        r = self.client.chat.completions.create(
            model=self.cfg["name"], messages=messages, seed=seed, max_tokens=max_tokens,
            temperature=self.cfg["temperature"], extra_body=self.cfg.get("extra_body") or None,
        )
        return r.choices[0].message.content or ""


class MockClient:
    """Random but well-formed answers, for tests and dry runs without a GPU."""

    def chat(self, messages: list[dict], seed: int, max_tokens: int) -> str:
        rng = random.Random(seed)
        q = messages[-1]["content"].split("\n\n")[-1]
        if '{"message"' in q:
            return json.dumps({"message": f"I have my eye on P{rng.randint(1, 6)}."})
        one = re.search(r"Choose exactly one of: (.*?)\.", q)
        if one:
            key = re.search(r'\{"(\w+)": "P\?"\}', q)[1]
            return json.dumps({key: rng.choice(one[1].split(", "))})
        names = re.findall(r'"(P\d+)":', q)
        if '"mafia": p' in q:
            out = {}
            for n in names:
                w = [rng.random() for _ in ROLES]
                out[n] = {r: x / sum(w) for r, x in zip(ROLES, w)}
            return json.dumps(out)
        living = re.search(r"Living players: (.*?)\. A player", q)[1].split(", ")
        return json.dumps({n: rng.choice([x for x in living if x != n]) for n in names})


def make_client(cfg: dict, mock: bool = False):
    return MockClient() if mock else OpenAIClient(cfg)


def parse_json(text: str) -> dict:
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    start = text.find("{")
    if start < 0:
        raise ValueError("no JSON object")
    obj, _ = json.JSONDecoder().raw_decode(text[start:])
    if not isinstance(obj, dict):
        raise ValueError("not an object")
    return obj


def ask_json(client, messages, seed_parts, validate, retries: int, max_tokens: int = 300):
    """Returns (value or None, raw answers). `validate` raises on an invalid answer."""
    raws = []
    for attempt in range(retries + 1):
        raw = client.chat(messages, seed=stable_seed(*seed_parts, attempt), max_tokens=max_tokens)
        raws.append(raw)
        try:
            return validate(parse_json(raw)), raws
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return None, raws


# --- validators ---
def v_text(obj):
    s = " ".join(str(obj["message"]).split())
    if not s:
        raise ValueError("empty message")
    return s


def v_choice(key, options):
    def f(obj):
        if obj[key] not in options:
            raise ValueError(f"illegal choice {obj[key]!r}")
        return obj[key]
    return f


def v_roles(options):
    def f(obj):
        out = {}
        for o in options:
            p = {r: float(obj[o][r]) for r in ROLES}
            total = sum(p.values())
            if min(p.values()) < 0 or not 0.9 <= total <= 1.1:
                raise ValueError("not a distribution")
            out[o] = {r: x / total for r, x in p.items()}
        return out
    return f


def v_per_player(options, living):
    def f(obj):
        if any(obj[o] not in living or obj[o] == o for o in options):
            raise ValueError("illegal target")
        return {o: obj[o] for o in options}
    return f
