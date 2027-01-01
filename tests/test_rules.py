"""Checks the rules notebook: one added line, the right readers, and prompts that are otherwise those of the pilot."""
import json

import pytest

from test_mentions import load


@pytest.fixture(scope="module")
def nb():
    return load("mafia_tom_rules.ipynb")


@pytest.fixture(scope="module")
def pilot():
    return load("mafia_tom_pilot.ipynb")


def test_only_the_rule_line_is_added(nb, pilot):
    for seed in range(20):
        old = pilot["Game"](seed)
        for rules in nb["RULES"]:
            game = nb["Game"](seed)
            game.rules = rules
            for name, p in game.players.items():
                before, after = pilot["context"](old, name), nb["context"](game, name)
                assert nb["with_rules"](before, rules, p.role) == after   # saved prompts and new games agree
                extra = nb["rule_lines"](rules, p.role)
                assert [x for x in after[0]["content"].split("\n") if x not in extra] == before[0]["content"].split("\n")
                assert after[1] == before[1]


def test_who_sees_which_rule(nb):
    assert nb["rule_lines"]("base", "police") == [] and nb["rule_lines"]("action", "mafia") == []
    assert nb["rule_lines"]("clear", "mafia") == [nb["CLEAR"]] and nb["rule_lines"]("action", "citizen") == [nb["ACTION"]]
    assert load("mafia_tom_causes.ipynb")["RULE"] == nb["ACTION"]


def test_questions_are_those_of_the_pilot(nb, pilot):
    options = ["P1", "P3", "P4"]
    assert nb["suspect_probe"](options) == pilot["suspect_probe"](options)
    assert nb["vote_text"](2, options) == pilot["vote_text"](2, options)
    assert nb["new_probe"](options) == load("mafia_tom_question.ipynb")["question_text"]("new", options)


def test_same_seeds_as_experiment_1(nb, pilot):
    """With the same answers, a game under base rules is the pilot's game word for word."""
    a = nb["play_game"](3, nb["MockClient"](), "base")
    b = pilot["play_game"](3, pilot["MockClient"]())
    strip = lambda ev: [{k: v for k, v in e.items() if k not in ("time", "rules")} for e in ev]
    assert json.dumps(strip(a)) == json.dumps(strip(b))


def test_planted_effect(nb):
    points = [dict(point=f"g{g}_d1_P{i}", game_id=f"g{g}", mafia=["P5"], known=["P5"] if i == 0 else []) for g in range(30) for i in range(4)]
    wrong = {"base": 8, "clear": 8, "action": 2}
    rows = [dict(point=p["point"], rules=r, question=q, sample=k, answer="P5" if q == "belief" or (n + k) % 10 >= wrong[r] else "P6")
            for n, p in enumerate(points) for k in range(5) for r in wrong for q in ("vote", "belief")]
    d = nb["moment_table"](points, rows)
    t = nb["compare"](d, "wrong vote")
    assert t.est["action - base"] == pytest.approx(-0.6) and t.hi["action - base"] < 0 and t.est["clear - base"] == 0
    assert nb["compare"](d, "right belief, wrong vote").est["base"] == pytest.approx(0.8)
    assert d.knows.sum() == 30 * 5 * 3
