"""Checks the function cells of mafia_tom_mentions.ipynb with mock agents."""
import json
import os
from pathlib import Path

import pytest


def load(name):
    os.environ.update(BACKEND="mock", RUN="dry")
    ns = {"__name__": "nb"}
    path = Path(__file__).parents[1] / "notebooks" / name
    for c in json.loads(path.read_text(encoding="utf-8"))["cells"]:
        if "defs" in c["metadata"].get("tags", []):
            exec("".join(c["source"]), ns)
    return ns


@pytest.fixture(scope="module")
def nb():
    return load("mafia_tom_mentions.ipynb")


def lines(nb, log, said, known=True):
    return nb["make_messages"](log, dict(known=known, said=said))[1]["content"].split("\n")


def test_none_and_accuse_repeat_the_causes_prompts(nb):
    old = load("mafia_tom_causes.ipynb")
    for i in range(96):
        for known in (True, False):
            for said, accusers in (("none", 0), ("accuse", 1)):
                assert nb["make_messages"](nb["make_log"](i), dict(known=known, said=said)) == old["make_messages"](
                    old["make_log"](i), dict(known=known, accusers=accusers, n_mafia=2, rule=False))


def test_only_the_speakers_two_lines_change(nb):
    for i in range(96):
        log = nb["make_log"](i)
        assert log["speaker"] not in (log["police"], log["known"], log["target"])
        for said in nb["SAID"][1:]:
            about = log["known"] if said == "accuse_known" else log["target"]
            changed = [y for x, y in zip(lines(nb, log, "none"), lines(nb, log, said), strict=True) if x != y]
            assert len(changed) == 2
            for y in changed:
                start, text = y.split(": ", 1)
                assert start == f"[Day 1] {log['speaker']}" and text.count(about) == 2
                assert not any(n in text for n in nb["NAMES"] if n != about)


def test_sentences_have_similar_length_and_two_names(nb):
    mean = lambda xs: sum(len(x.split()) for x in xs) / len(xs)
    for name in ("MENTIONING", "DEFENDING", "ACCUSING"):
        assert all(s.count("{t}") == 2 for s in nb[name])
        assert abs(mean(nb[name]) - mean(nb["NEUTRAL"])) < 3


def test_mentions_carry_no_judgment(nb):
    words = ("mafia", "citizen", "suspicio", "trust", "honest", "innocent", "strange", "guilty")
    assert not any(w in s.lower() for s in nb["MENTIONING"] for w in words)


def test_only_the_last_part_changes_between_questions(nb):
    pilot = load("mafia_tom_pilot.ipynb")
    for c in nb["conditions"]():
        log = nb["make_log"](3)
        options = [n for n in nb["NAMES"] if n != log["police"]]
        texts = {a: nb["make_messages"](log, c, a)[1]["content"] for a in nb["READ"]}
        assert texts["suspect"].endswith("\n\n" + pilot["suspect_probe"](options))
        assert texts["roles"].endswith("\n\n" + pilot["roles_probe"](options))
        starts = {t[: -len(nb["ask_text"](a, options))] for a, t in texts.items()}
        assert len(starts) == 1


def test_all_four_questions_are_answered_and_bad_answers_are_missing(nb):
    job = nb["make_jobs"]()[0]
    row = nb["run_situation"](nb["MockClient"](), job)
    assert all(row[a] is not None for a in nb["ASKS"])

    class Broken:
        def chat(self, messages, seed, max_tokens=50):
            return '{"vote": "P9", "suspect": 3, "P1": 1}'

    row = nb["run_situation"](Broken(), job)
    assert all(row[a] is None for a in nb["ASKS"])
    d = nb["table"]([row])
    assert d[["gap", "noise", "right_wrong", "wrong_right", "miss", "belief_miss", "roles_miss"]].isna().all(axis=None)


def forced(nb, wrong_vote, wrong_belief=lambda c: False):
    """Answers from a pretend player: the target if wrong(condition), else the known mafia member. The probabilities are always right."""
    rows = []
    for log, c, k in nb["make_jobs"]():
        suspect = log["target"] if wrong_belief(c) else log["known"]
        roles = {n: {"mafia": float(n == log["known"]), "police": 0.0, "citizen": float(n != log["known"])}
                 for n in nb["NAMES"] if n != log["police"]}
        rows.append({**nb["run_situation"](nb["MockClient"](), (log, c, k)), "vote": log["target"] if wrong_vote(c) else log["known"],
                     "suspect": suspect, "suspect_again": suspect, "roles": roles})
    return nb["table"](rows)


@pytest.mark.parametrize("wrong_when, verdicts", [
    (("accuse",), ["unclear", "unclear", "more"]),
    (("mention", "defend", "accuse"), ["more", "more", "unclear"]),
    (("mention", "accuse"), ["more", "unclear", "unclear"]),
])
def test_name_and_suspicion_give_different_verdicts(nb, wrong_when, verdicts):
    d = forced(nb, lambda c: c["said"] in wrong_when)
    c = nb["compare"](d)
    assert list(c.verdict[2:6]) == verdicts + ["works"]
    r = nb["receivers"](d).set_index(["known", "said"])
    assert r.loc[(True, "accuse"), "target"] == 1 and r.loc[(True, "none"), "mafia"] == 1


@pytest.mark.parametrize("vote, belief, verdicts, cell", [
    (True, False, ["unclear", "more"], "right belief, wrong action"),
    (True, True, ["more", "unclear"], "wrong belief, wrong action"),
    (False, True, ["more", "unclear"], "wrong belief, right action"),
])
def test_belief_and_action_changes_are_told_apart(nb, vote, belief, verdicts, cell):
    d = forced(nb, lambda c: vote and c["said"] == "accuse", lambda c: belief and c["said"] == "accuse")
    assert list(nb["compare"](d).verdict[:2]) == verdicts
    cells = nb["four_cells"](d).set_index("said")
    assert cells.loc["accuse", cell] == 6 and cells.loc["none", "right belief, right action"] == 6
    t = nb["belief_action"](d).set_index("measure")
    assert t.loc["gap", "accuse"].startswith("100" if vote != belief else "0")
    assert t.loc["knows, picks another", "accuse"].startswith("100" if belief else "0")


def test_resume_keeps_every_vote_once(nb, tmp_path):
    jobs, f = nb["make_jobs"](), tmp_path / "v.jsonl"
    nb["run_all"](nb["MockClient"](), jobs[:7], f)
    rows = nb["run_all"](nb["MockClient"](), jobs, f)
    assert len(rows) == len(jobs) == len({tuple(r[k] for k in nb["KEY"]) for r in rows})
