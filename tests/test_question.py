"""Checks the question wording notebook: only the sentence changes, and the analysis finds a planted effect."""
import pytest

from test_mentions import load


@pytest.fixture(scope="module")
def nb():
    return load("mafia_tom_question.ipynb")


def test_old_question_is_the_one_of_the_pilot(nb):
    pilot = load("mafia_tom_pilot.ipynb")
    options = ["P1", "P2", "P4"]
    assert nb["question_text"]("old", options) == pilot["suspect_probe"](options)
    q = nb["QUESTIONS"]
    assert nb["question_text"]("new", options).replace(q["new"], q["old"]) == pilot["suspect_probe"](options)


def test_planted_effect(nb):
    points = [dict(point=f"g{g}_{i}", game_id=f"g{g}", mafia=["P1"], known=["P1"] if i == 0 else [], game_vote="P1")
              for g in range(30) for i in range(6)]
    rows = lambda wrong: [dict(point=p["point"], question=q, sample=k, suspect="P2" if (n + k) % 10 < wrong[q] else "P1")
                          for n, p in enumerate(points) for k in range(5) for q in ("old", "new")]
    big = nb["compare"](nb["table"](points, rows({"old": 6, "new": 2})), "wrong belief")
    assert big.est["old"] == pytest.approx(0.6) and big.est["new - old"] == pytest.approx(-0.4) and nb["passes"](big)
    none = nb["compare"](nb["table"](points, rows({"old": 4, "new": 4})), "wrong belief")
    assert none.est["new - old"] == 0 and not nb["passes"](none)


def test_unread_answers_are_left_out(nb):
    points = [dict(point="a", game_id="g", mafia=["P1"], known=[], game_vote=None)]
    d = nb["table"](points, [dict(point="a", question="old", sample=0, suspect=None), dict(point="a", question="new", sample=0, suspect="P1")])
    assert len(d) == 1 and d["differs from the vote"].isna().all()
