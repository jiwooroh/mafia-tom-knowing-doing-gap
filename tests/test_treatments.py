"""Checks the function cells of mafia_tom_treatments.ipynb with mock agents."""
import json
import os
from pathlib import Path

import pytest

NB = json.loads((Path(__file__).parents[1] / "notebooks" / "mafia_tom_treatments.ipynb").read_text(encoding="utf-8"))
PILOT = json.loads((Path(__file__).parents[1] / "notebooks" / "mafia_tom_pilot.ipynb").read_text(encoding="utf-8"))


def load(notebook):
    os.environ.update(BACKEND="mock", RUN="dry")
    ns = {"__name__": "nb"}
    for c in notebook["cells"]:
        if "defs" in c["metadata"].get("tags", []):
            exec("".join(c["source"]), ns)
    return ns


@pytest.fixture
def nb():
    return load(NB)


@pytest.fixture(scope="module")
def points():
    pilot = load(PILOT)
    games = [pilot["play_game"](i, pilot["MockClient"]()) for i in range(12)]
    return pilot["sample_points"](pilot["extract_points"](games), 40, 4, 0)


def spy(nb):
    class Spy(nb["MockClient"]):
        prompts = []

        def chat(self, messages, seed, max_tokens):
            self.prompts.append(messages[-1]["content"])
            return super().chat(messages, seed, max_tokens)
    return Spy()


def test_notes_are_written_before_any_answer_is_shown(nb, points):
    client = spy(nb)
    nb["run_point"](client, next(p for p in points if p["role"] == "citizen"))
    notes = [q for q in client.prompts if "time for the day" not in q]
    votes = [q for q in client.prompts if "time for the day" in q]
    assert notes and not any("You are given this answer" in q for q in notes)
    assert len(votes) >= 7 * 3 * nb["CFG"]["samples"]


def test_answer_conditions_share_the_same_notes(nb, points):
    rows = nb["run_point"](nb["MockClient"](), next(p for p in points if p["role"] == "citizen"))
    for t in nb["TREATMENTS"]:
        for k in range(nb["CFG"]["samples"]):
            assert len({r["added"] for r in rows if r["treatment"] == t and r["sample"] == k}) == 1


def test_act_only_prompt_is_the_pilot_prompt(nb, points):
    pilot, p = load(PILOT), points[0]
    a, b = spy(nb), spy(pilot)
    nb["run_point"](a, p)
    pilot["run_point"](b, p, "act_only", 0)
    assert b.prompts[0] in a.prompts


def test_presented_answers_match_the_pilot(nb, points):
    pilot = load(PILOT)
    for p in points:
        for right, c in ((True, "right_answer"), (False, "wrong_answer")):
            assert nb["pick_answer"](p, right) == pilot["pick_answer"](p, c)


def test_police_see_no_answers_and_true_roles_never_leak(nb, points):
    client, p = spy(nb), next(p for p in points if p["role"] == "police")
    rows = nb["run_point"](client, p)
    assert {r["answer"] for r in rows} == {"none"}
    assert not any("moderator" in q or "true role" in q for q in client.prompts)


def test_failed_step_is_dropped_not_guessed(nb, points):
    class Broken(nb["MockClient"]):
        def answer(self, q, rng):
            return "no json" if '"mafia": p' in q else super().answer(q, rng)
    rows = nb["run_point"](Broken(), points[0])
    assert all((r["vote"] is None) == (r["treatment"] in ("predict_act", "if_then")) for r in rows)


def test_resume_does_not_repeat_finished_points(nb, points, tmp_path):
    f = tmp_path / "votes.jsonl"
    nb["run_all"](nb["MockClient"](), points[:5], f)
    client = spy(nb)
    rows = nb["run_all"](client, points[:7], f)
    assert len({r["point_id"] for r in rows}) == 7
    assert {r["point_id"] for r in nb["run_all"](nb["MockClient"](), points[:7], f)} == {p["point_id"] for p in points[:7]}
    again = spy(nb)
    again.prompts.clear()
    nb["run_all"](again, points[:7], f)
    assert not again.prompts


def forced(nb, points, rule):
    """Rows where each vote is chosen by rule(treatment, answer, is the shown answer right, mafia, non-mafia)."""
    rows = []
    for p in points:
        good = [o for o in p["options"] if p["true_roles"][o] == "mafia"]
        bad = [o for o in p["options"] if p["true_roles"][o] != "mafia"]
        if not good or not bad or p["role"] != "citizen":
            continue
        for t in nb["TREATMENTS"]:
            for a in nb["ANSWERS"]:
                for k in range(2):
                    rows.append({**{x: p[x] for x in ("point_id", "game_id", "day", "role", "knows_mafia")}, "treatment": t,
                                 "answer": a, "sample": k, "shown": None if a == "none" else (good if a == "right" else bad)[0],
                                 "added": "", "beliefs": None, "vote": (good if rule(t, a, k) else bad)[0]})
    return nb["vote_table"](rows, points)


def test_random_votes_are_not_called_working(nb, points):
    rows = [r for p in points for r in nb["run_point"](nb["MockClient"](), p)]
    d = nb["vote_table"](rows, points)
    assert (nb["planned"](d).verdict == "works").sum() == 0


def test_verdicts(nb, points):
    d = forced(nb, points, lambda t, a, k: t in ("derive", "if_then") or (k == 0 and a != "none"))
    v = nb["planned"](d).set_index("treatment").verdict
    assert v["derive"] == v["if_then"] == "works" and v["opposite"] == "unclear"
    assert nb["answer_filter"](d).set_index("treatment").verdict["derive"] == "selective"
    ignore = forced(nb, points, lambda t, a, k: (k == 0) if t == "opposite" else a == "right")
    assert nb["answer_filter"](ignore).set_index("treatment").verdict["opposite"] == "trade-off"
