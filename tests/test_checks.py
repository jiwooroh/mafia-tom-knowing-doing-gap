"""Checks the function cells of mafia_tom_checks.ipynb with mock agents."""
import pytest

from test_mentions import load


@pytest.fixture(scope="module")
def nb():
    return load("mafia_tom_checks.ipynb")


def text(nb, log, said, treatment, ask="vote"):
    return nb["make_messages"](log, dict(said=said, treatment=treatment), ask)[1]["content"]


def test_base_repeats_the_earlier_prompts(nb):
    old = load("mafia_tom_fixes_and_hints.ipynb")
    for i in range(96):
        for said in ("none", "accuse"):
            for ask in ("vote", "suspect"):
                cond = dict(said=said, treatment="base")
                assert nb["make_messages"](nb["make_log"](i), cond, ask) == old["make_messages"](old["make_log"](i), cond, ask)


def test_every_player_is_named_once_per_round(nb):
    for i in range(96):
        log = nb["make_log"](i)
        rounds, _, _ = nb["naming"](log)
        for pick in rounds:
            assert sorted(pick.values()) == nb["NAMES"] and all(a != b for a, b in pick.items())
            assert pick[log["speaker"]] == log["target"]


def test_each_condition_changes_only_what_it_should(nb):
    for i in range(96):
        log = nb["make_log"](i)
        base = text(nb, log, "accuse", "base")
        assert text(nb, log, "accuse", "secret").replace(nb["SECRET"] + "\n\n", "") == base
        assert text(nb, log, "accuse", "private").replace(nb["PRIVATE"], "") == base
        fact = f"[Night, private] You investigated {log['known']}: {log['known']} is MAFIA."
        both = text(nb, log, "accuse", "both_ends")
        assert both.count(fact) == 2 and both.replace("\n" + fact + "\n\n", "\n\n", 1) == base
        soft = [(a, b) for a, b in zip(base.split("\n"), text(nb, log, "accuse", "soft").split("\n")) if a != b]
        assert len(soft) == 2 and all(f"[Day 1] {log['speaker']}: " in a and log["target"] in b for a, b in soft)


def test_analysis_finds_a_planted_effect(nb):
    rows = []
    for i in range(12):
        log = nb["make_log"](i)
        for (said, t), asks in nb["CONDITIONS"].items():
            wrong = said == "accuse" and t != "secret"
            rows.append({"log": i, "said": said, "treatment": t, "sample": 0, "mafia": log["known"], "target": log["target"],
                         **{a: (log["target"] if wrong else log["known"]) if a in asks else None for a in nb["ASKS"]}})
    rows[0]["vote"] = None
    assert nb["unread"](rows)["vote"] == 1
    d = nb["table"](rows)
    found = nb["compare"](d).set_index("comparison")
    assert found.verdict["vote: secret - base"] == "lower" and found.verdict["vote: private - base"] == "unclear"
    assert nb["rates"](d).set_index(["said", "treatment"]).loc[("accuse", "secret"), "wrong_suspect"] == "-"
