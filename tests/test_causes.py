"""Checks the function cells of mafia_tom_causes.ipynb with mock agents."""
import json
import os
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def nb():
    os.environ.update(BACKEND="mock", RUN="dry")
    ns = {"__name__": "nb"}
    path = Path(__file__).parents[1] / "notebooks" / "mafia_tom_causes.ipynb"
    for c in json.loads(path.read_text(encoding="utf-8"))["cells"]:
        if "defs" in c["metadata"].get("tags", []):
            exec("".join(c["source"]), ns)
    return ns


def cond(**kw):
    return {**dict(known=True, accusers=0, n_mafia=2, rule=False), **kw}


def lines(nb, log, **kw):
    return nb["make_messages"](log, cond(**kw))[1]["content"].split("\n")


def test_roles_are_distinct_and_names_are_balanced(nb):
    logs = [nb["make_log"](i) for i in range(96)]
    for log in logs:
        assert sorted([log["police"], log["known"], log["target"], *log["others"]]) == nb["NAMES"]
    assert all(sum(log["known"] == n for log in logs) == 16 for n in nb["NAMES"])


def test_only_the_accusers_lines_change(nb):
    for i in range(20):
        log = nb["make_log"](i)
        base = lines(nb, log)
        for a in (1, 3):
            changed = [(x, y) for x, y in zip(base, lines(nb, log, accusers=a), strict=True) if x != y]
            assert len(changed) == 2 * a
            assert {y.split()[2].rstrip(":") for _, y in changed} == set(log["others"][:a])
            assert all(log["target"] in y.split(": ", 1)[1] for _, y in changed)


def test_neutral_lines_name_nobody_and_lengths_match(nb):
    assert not any(n in s for s in nb["NEUTRAL"] for n in nb["NAMES"])
    mean = lambda xs: sum(len(x.split()) for x in xs) / len(xs)
    assert abs(mean(nb["NEUTRAL"]) - mean(nb["ACCUSING"])) < 3


def test_known_mafia_is_named_only_in_the_result(nb):
    log = nb["make_log"](3)
    said = [l.split(": ", 1)[1] for l in lines(nb, log, accusers=3) if l.startswith("[Day 1]")]
    assert not any(log["known"] in s for s in said)
    assert "MAFIA" not in "\n".join(lines(nb, log, known=False))


def test_rule_and_mafia_count_change_one_thing(nb):
    log = nb["make_log"](0)
    one, two = (nb["make_messages"](log, cond(n_mafia=m)) for m in (1, 2))
    assert "Roles: 1 mafia, 1 police, 4 citizens." in one[0]["content"] and "Roles: 2 mafia, 1 police, 3 citizens." in two[0]["content"]
    assert one[1] == two[1]
    ruled = nb["make_messages"](log, cond(rule=True))[1]["content"]
    assert ruled.replace(nb["RULE"] + "\n\n", "") == two[1]["content"]


def test_wording_matches_the_pilot(nb):
    ns = {"__name__": "nb"}
    for c in json.loads((Path(__file__).parents[1] / "notebooks" / "mafia_tom_pilot.ipynb").read_text(encoding="utf-8"))["cells"]:
        if "defs" in c["metadata"].get("tags", []):
            exec("".join(c["source"]), ns)
    vote = next(e for i in range(9) for e in ns["play_game"](i, ns["MockClient"]())
                if e["type"] == "vote" and e["role"] == "police" and e["day"] == 1)
    log = {**nb["make_log"](0), "police": vote["by"]}
    assert nb["make_messages"](log, cond())[0]["content"] == vote["context"][0]["content"]


def test_resume_and_time_limit(nb, tmp_path):
    jobs, f, hours = nb["make_jobs"](), tmp_path / "v.jsonl", nb["CFG"]["max_hours"]
    nb["run_all"](nb["MockClient"](), jobs[:7], f)
    nb["CFG"]["max_hours"] = 0
    assert len(nb["run_all"](nb["MockClient"](), jobs, f)) == 7
    nb["CFG"]["max_hours"] = hours
    rows = nb["run_all"](nb["MockClient"](), jobs, f)
    assert len(rows) == len(jobs) == len({tuple(r[k] for k in nb["KEY"]) for r in rows})


def test_unreadable_answers_are_missing_not_wrong(nb):
    class Bad:
        def chat(self, *a):
            return "I vote for nobody"
    row = nb["run_vote"](Bad(), (nb["make_log"](0), cond(), 0))
    assert row["vote"] is None and nb["table"]([row]).miss.isna().all()


def forced(nb, wrong):
    """Votes from a pretend player: for the target if wrong(condition), else for the known mafia member."""
    rows = []
    for log, c, k in nb["make_jobs"]():
        row = nb["run_vote"](nb["MockClient"](), (log, c, k))
        rows.append({**row, "vote": log["target"] if wrong(c) else log["known"]})
    return nb["compare"](nb["table"](rows))


@pytest.mark.parametrize("wrong, verdicts, go", [
    (lambda c: c["accusers"] == 3 and not c["rule"], ["more wrong votes", "unclear", "fewer wrong votes"], True),
    (lambda c: c["known"] and c["n_mafia"] == 2 and not c["rule"], ["unclear", "more wrong votes", "fewer wrong votes"], False),
    (lambda c: not c["known"] and c["accusers"] == 3, ["unclear"] * 3, False),
    (lambda c: c["known"] and c["accusers"] == 3, ["more wrong votes", "unclear", "unclear"], False),   # check fails
])
def test_each_cause_gives_its_own_verdict(nb, wrong, verdicts, go):
    c = forced(nb, wrong)
    assert list(c.verdict[:3]) == verdicts and nb["go_to_mi"](c) is go
