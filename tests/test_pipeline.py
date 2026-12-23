import copy
import json
import sys
from pathlib import Path

import pytest
import yaml

from mafia_tom import analysis, intervene, play, prompts
from mafia_tom.engine import MAFIA, Game
from mafia_tom.llm import MockClient, ask_json, parse_json, v_choice, v_roles

CFG = yaml.safe_load((Path(__file__).parents[1] / "configs/pilot.yaml").read_text())


def games(n=8, **game):
    cfg = copy.deepcopy(CFG)
    cfg["game"].update(game)
    return [play.play_game(cfg, i, MockClient()) for i in range(n)]


def fixed_game(roles, **over):
    g = Game({**CFG["game"], **over}, 0)
    for p, r in zip(g.players.values(), roles):
        p.role, p.known = r, {}
    return g


class Spy(MockClient):
    """Tags every probe answer and records every prompt."""

    def __init__(self):
        self.prompts = []

    def chat(self, messages, seed, max_tokens):
        self.prompts.append(messages[-1]["content"])
        out = super().chat(messages, seed, max_tokens)
        return out + " PROBE_LEAK" if prompts.PRIVATE.strip() in messages[-1]["content"] else out


def test_probe_never_enters_an_acting_context():
    spy = Spy()
    play.play_game(CFG, 0, spy)
    assert any(prompts.PRIVATE.strip() in p for p in spy.prompts)
    assert not any("PROBE_LEAK" in p for p in spy.prompts)
    # The question appears only as the final question of a probe request, never in the log.
    assert all(p.count(prompts.PRIVATE.strip()) <= 1 for p in spy.prompts)


def test_probing_does_not_change_the_game():
    cfg = copy.deepcopy(CFG)
    cfg["probe"]["enabled"] = False
    for i in range(5):
        a, b = play.play_game(CFG, i, MockClient()), play.play_game(cfg, i, MockClient())
        for d in a["days"]:
            for v in d["votes"].values():
                v.pop("probe")
        assert a == b


def test_private_information_stays_private():
    for g in games(10):
        roles = {n: p["role"] for n, p in g["players"].items()}
        for d in g["days"]:
            for n, v in d["votes"].items():
                text = json.dumps(v["context"])
                assert ("You investigated" in text) == (roles[n] == "police")
                assert ("Your mafia partner" in text) == (roles[n] == MAFIA)


def test_votes_and_tie():
    g = fixed_game(["mafia", "mafia", "police", "citizen", "citizen", "citizen"])
    assert g.resolve_votes({"P1": "P3", "P3": "P1"}) is None and len(g.living()) == 6
    assert g.resolve_votes({"P1": "P3", "P3": "P1", "P4": "P1"}) == "P1"
    assert "P1's role was mafia" in g.players["P2"].log[-1]


@pytest.mark.parametrize("rule,expected", [("parity", "mafia"), ("majority", None)])
def test_win_rule_at_two_versus_two(rule, expected):
    g = fixed_game(["mafia", "mafia", "police", "citizen", "citizen", "citizen"], mafia_win_rule=rule)
    g.players["P5"].alive = g.players["P6"].alive = False
    assert g.winner() == expected


def test_role_prior_uses_only_certain_knowledge():
    g = fixed_game(["mafia", "mafia", "police", "citizen", "citizen", "citizen"])
    assert g.role_prior("P4", "P1") == {"mafia": 2 / 5, "police": 1 / 5, "citizen": 2 / 5}
    g.investigate("P3", "P1")
    assert g.role_prior("P3", "P1")["mafia"] == 1
    assert g.role_prior("P3", "P2") == {"mafia": 1 / 4, "police": 0, "citizen": 3 / 4}


def test_parsing_and_retry():
    assert parse_json('<think>{"vote": "P9"}</think>ok {"vote": "P2"} bye') == {"vote": "P2"}
    with pytest.raises(ValueError):
        v_roles(["P1"])({"P1": {"mafia": 1, "police": 1, "citizen": 0}})

    class Bad:
        def chat(self, *a, **k):
            return '{"vote": "P9"}'
    value, raws = ask_json(Bad(), [], ("x",), v_choice("vote", ["P1"]), retries=2)
    assert value is None and len(raws) == 3


def test_stage2_points_and_conditions():
    pts = intervene.sample_points(intervene.extract_points(games(20)), 30, 3, 0)
    assert len(pts) == 30 and len({p["point_id"] for p in pts}) == 30
    assert all(p["role"] != MAFIA for p in pts)
    spy = Spy()
    p = pts[0]
    act, gt = (intervene.run_point(spy, p, c, 0, 0) for c in ("act_only", "gt_inject"))
    assert "moderator" not in spy.prompts[0] and "moderator" in spy.prompts[1]
    # Removing the injected block gives back exactly the act_only prompt.
    block = "\n\n" + prompts.inject("gt_inject", gt["beliefs"])
    assert spy.prompts[1].replace(block, "") == spy.prompts[0]


def test_stage2_decomposition(tmp_path):
    base = {"point_id": "a", "game_id": "g", "day": 1, "role": "citizen", "knows_mafia": False,
            "true_roles": {"P1": "mafia", "P2": "citizen"}}
    right = {"P1": {"mafia": .9, "police": 0, "citizen": .1}, "P2": {"mafia": .1, "police": 0, "citizen": .9}}
    wrong = {"P1": right["P2"], "P2": right["P1"]}
    rows = [("act_only", None, "P2"), ("predict_act", right, "P2"), ("predict_act", right, "P1"),
            ("predict_act", wrong, "P2"), ("gt_inject", None, "P1"), ("gt_inject", None, "P2")]
    f = tmp_path / "s.jsonl"
    f.write_text("\n".join(json.dumps({**base, "condition": c, "sample": i, "beliefs": b, "vote": v})
                           for i, (c, b, v) in enumerate(rows)))
    rep = analysis.stage2_report(analysis.stage2_table(f))
    t = rep["failure_decomposition"].set_index("measure")["mean"]
    assert t["prediction_wrong"] == pytest.approx(1 / 3)
    assert t["knows_but_votes_wrong"] == pytest.approx(1 / 3)
    assert t["gap_given_correct_prediction"] == t["strategy_failure_given_truth"] == .5
    assert t["follows_belief"] == pytest.approx(2 / 3)


def test_cli_end_to_end(tmp_path, monkeypatch, capsys):
    for mod, args in ((play, ["--out", str(tmp_path), "--n-games", "30", "--mock",
                              "--config", str(Path(__file__).parents[1] / "configs/pilot.yaml")]),
                      (intervene, ["--run", str(tmp_path), "--mock"]), (analysis, ["--run", str(tmp_path)])):
        monkeypatch.setattr(sys, "argv", ["x", *args])
        mod.main()
    assert "wrote 1500 rows, invalid votes: 0" in capsys.readouterr().out
    # Random agents must sit at chance on every measure.
    votes, pairs = analysis.stage1_tables(intervene.load_games(tmp_path))
    assert abs(votes.consistent.mean() - votes.chance.mean()) < .1
    assert abs(pairs.vote_correct.mean() - pairs.chance.mean()) < .06
