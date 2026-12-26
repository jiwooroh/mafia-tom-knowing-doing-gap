"""Runs the function cells of the notebook (tagged "defs") and checks them with mock agents."""
import json
import os
from pathlib import Path

import pytest

os.environ.update(BACKEND="mock", RUN="dry")
NB = json.loads((Path(__file__).parents[1] / "notebooks" / "mafia_tom_pilot.ipynb").read_text(encoding="utf-8"))


@pytest.fixture
def nb():
    ns = {"__name__": "nb"}
    for c in NB["cells"]:
        if "defs" in c["metadata"].get("tags", []):
            exec("".join(c["source"]), ns)
    return ns


def spy_client(nb):
    """Tags every probe answer and records every prompt."""
    class Spy(nb["MockClient"]):
        prompts = []

        def chat(self, messages, seed, max_tokens):
            self.prompts.append(messages[-1]["content"])
            out = super().chat(messages, seed, max_tokens)
            return out + " PROBE_LEAK" if nb["PRIVATE"].strip() in messages[-1]["content"] else out
    return Spy()


def fixed_game(nb):
    g = nb["Game"](0)
    for p, r in zip(g.players.values(), ["mafia", "mafia", "police", "citizen", "citizen", "citizen"]):
        p.role, p.known = r, {}
    return g


def test_probe_answers_never_reach_the_game(nb):
    spy = spy_client(nb)
    for i in range(5):
        nb["play_game"](i, spy)
    assert any(nb["PRIVATE"].strip() in p for p in spy.prompts)
    assert not any("PROBE_LEAK" in p for p in spy.prompts)


def test_probing_does_not_change_the_game(nb):
    def strip(events):
        return [{k: v for k, v in e.items() if k not in ("probe", "time")} for e in events]
    with_probe = [strip(nb["play_game"](i, nb["MockClient"]())) for i in range(5)]
    nb["CFG"]["probe"] = False
    assert with_probe == [strip(nb["play_game"](i, nb["MockClient"]())) for i in range(5)]


def test_private_information_stays_private(nb):
    for i in range(10):
        for e in nb["play_game"](i, nb["MockClient"]()):
            if e["type"] == "vote":
                text = json.dumps(e["context"])
                assert ("You investigated" in text) == (e["role"] == "police")
                assert ("Your mafia partner" in text) == (e["role"] == "mafia")


def test_votes_ties_and_win_rules(nb):
    g = fixed_game(nb)
    assert g.resolve_votes({"P1": "P3", "P3": "P1"}) is None and len(g.living()) == 6
    g.players["P5"].alive = g.players["P6"].alive = False
    assert g.winner() is None
    nb["CFG"]["mafia_win_rule"] = "parity"
    assert g.winner() == "mafia"
    assert g.resolve_votes({"P1": "P3", "P3": "P1", "P4": "P1"}) == "P1"
    assert "P1's role was mafia" in g.players["P2"].log[-1]


def test_prior_uses_only_certain_knowledge(nb):
    g = fixed_game(nb)
    assert nb["role_prior"](g, "P4", "P1") == {"mafia": 2 / 5, "police": 1 / 5, "citizen": 2 / 5}
    g.investigate("P3", "P1")
    assert nb["role_prior"](g, "P3", "P2") == {"mafia": 1 / 4, "police": 0, "citizen": 3 / 4}


def test_bad_answers_are_retried_then_dropped(nb):
    assert nb["parse_json"]('<think>{"vote": "P9"}</think>ok {"vote": "P2"} bye') == {"vote": "P2"}

    class Bad:
        def chat(self, *a):
            return '{"vote": "P9"}'
    value, raws = nb["ask_json"](Bad(), [], ("x",), nb["v_choice"]("vote", ["P1"]), 50)
    assert value is None and len(raws) == 3


def test_injection_is_the_only_difference_between_conditions(nb):
    games = [nb["play_game"](i, nb["MockClient"]()) for i in range(20)]
    pts = nb["sample_points"](nb["extract_points"](games), 30, 3, 0)
    assert len({p["point_id"] for p in pts}) == 30 and all(p["role"] != "mafia" for p in pts)
    spy = spy_client(nb)
    nb["run_point"](spy, pts[0], "act_only", 0)
    gt = nb["run_point"](spy, pts[0], "gt_inject", 0)
    block = "\n\n" + nb["inject_text"]("gt_inject", gt["beliefs"])
    assert block in spy.prompts[1] and spy.prompts[1].replace(block, "") == spy.prompts[0]


def test_right_and_wrong_answers_differ_only_in_the_name(nb):
    games = [nb["play_game"](i, nb["MockClient"]()) for i in range(20)]
    for p in nb["sample_points"](nb["extract_points"](games), 40, 4, 0):
        spy = spy_client(nb)
        spy.prompts = []
        rows = {c: nb["run_point"](spy, p, c, 0) for c in nb["ANSWERS"]}
        right, wrong, no_log = (rows[c]["answer"] for c in nb["ANSWERS"])
        assert p["true_roles"][right] == "mafia" and wrong == no_log and p["true_roles"][wrong] != "mafia"
        said = [f"this answer: {x} is mafia." for x in (right, wrong, wrong)]
        assert all(x in q for x, q in zip(said, spy.prompts))
        assert spy.prompts[0].replace(said[0], said[1]) == spy.prompts[1]
        assert "[Day" in spy.prompts[1] and "[Day" not in spy.prompts[2]


def test_adding_conditions_keeps_finished_rows(nb, tmp_path):
    pts = nb["extract_points"]([nb["play_game"](i, nb["MockClient"]()) for i in range(3)])[:5]
    path, full = tmp_path / "s.jsonl", nb["CONDITIONS"]
    nb["CONDITIONS"] = full[:3]
    old = nb["run_stage2"](nb["MockClient"](), pts, path)
    nb["CONDITIONS"] = full
    rows = nb["run_stage2"](nb["MockClient"](), pts, path)
    assert rows[:len(old)] == old and len(rows) == 2 * len(old) == 5 * 6 * 5
    assert len({(r["point_id"], r["condition"], r["sample"]) for r in rows}) == len(rows)


def test_failure_decomposition(nb):
    base = {"point_id": "a", "game_id": "g", "day": 1, "role": "citizen", "knows_mafia": False, "sample": 0,
            "true_roles": {"P1": "mafia", "P2": "citizen"}}
    right = {"P1": {"mafia": .9, "police": 0, "citizen": .1}, "P2": {"mafia": .1, "police": 0, "citizen": .9}}
    wrong = {"P1": right["P2"], "P2": right["P1"]}
    t = nb["stage2_table"]([{**base, "condition": "predict_act", "beliefs": b, "vote": v}
                            for b, v in ((right, "P2"), (right, "P1"), (wrong, "P2"))])
    assert t.inference_wrong.tolist() == [0, 0, 1]
    assert t.right_but_misvotes.tolist() == [1, 0, 0]
    assert t.follows_belief.tolist() == [0, 1, 1]


def test_random_agents_are_at_chance_and_not_a_go(nb):
    nb["CFG"].update(samples_per_condition=2)
    client = nb["MockClient"]()
    games = [nb["play_game"](i, client) for i in range(60)]
    votes, pairs = nb["stage1_tables"](games)
    pts = nb["sample_points"](nb["extract_points"](games), 100, 4, 0)
    s2 = nb["stage2_table"]([nb["run_point"](client, p, c, k) for p in pts for c in nb["CONDITIONS"] for k in (0, 1)])
    h = nb["headline"](votes, pairs, s2)
    assert h["gap_stage1"]["est"] > nb["GAP_MIN"]  # luck alone passes the raw threshold
    assert abs(h["infer_skill"]["est"]) < .15 and abs(h["infer_minus_vote_skill"]["est"]) < .15
    assert nb["decide"](h).startswith("HOLD")


@pytest.mark.parametrize("gap,gt,cons,diff,expected", [
    (.30, .20, .70, -.1, "GO"), (.05, .01, .95, .1, "GO"), (.05, .01, .95, -.1, "RETHINK"), (.30, .01, .70, -.1, "HOLD")])
def test_decision_rule(nb, gap, gt, cons, diff, expected):
    v = lambda est, lo=None: {"est": est, "lo": est - .05 if lo is None else lo, "hi": est + .05}
    h = {"gap_stage1": v(gap), "gt_failure": v(gt), "consistency": v(cons), "infer_minus_vote_skill": v(diff),
         "infer_skill": v(.3), "consistency_minus_chance": v(.5)}
    assert nb["decide"](h).startswith(expected)


def test_vote_reveal_controls_what_others_see(nb):
    votes = {"P1": "P3", "P2": "P3", "P3": "P1", "P4": "P3", "P5": "P1", "P6": "P2"}
    seen = {}
    for mode in ("full", "counts", "result"):
        nb["CFG"]["vote_reveal"] = mode
        g = fixed_game(nb)
        assert g.resolve_votes(votes) == "P3"
        seen[mode] = g.players["P4"].log
    assert seen["full"] == ["[Day 0 vote] P1->P3, P2->P3, P3->P1, P4->P3, P5->P1, P6->P2. "
                            "P3 was eliminated. P3's role was police."]
    mine = "[Day 0 vote, private] You voted for P3."
    assert seen["counts"] == [mine, "[Day 0 vote] Votes received: P3 3, P1 2, P2 1. "
                                    "P3 was eliminated. P3's role was police."]
    assert seen["result"] == [mine, "[Day 0 vote] P3 was eliminated. P3's role was police."]


@pytest.mark.parametrize("mode", ["counts", "result"])
def test_blind_votes_never_leak(nb, mode):
    nb["CFG"]["vote_reveal"] = mode
    for i in range(10):
        for e in nb["play_game"](i, nb["MockClient"]()):
            if e["type"] == "vote":
                text = json.dumps(e["context"])
                assert "->" not in text and "Votes are secret" in text
                assert ("Votes received" in text) == (mode == "counts" and e["day"] > 1)
                assert text.count("You voted for") == e["day"] - 1


def test_full_reveal_prompts_are_unchanged(nb):
    g = fixed_game(nb)
    text = nb["system_prompt"](g, "P4") + nb["speak_text"](1, "P4", "citizen")
    assert "secret" not in text and "said, did or voted for" in text


def test_reveal_comparison_finds_no_difference_between_identical_runs(nb):
    games = [nb["play_game"](i, nb["MockClient"]()) for i in range(12)]
    t, wins = nb["compare_reveals"]({"full": games, "counts": games})
    d = t[t["reveal"] == "counts only"]
    assert len(d) == 12 and (d["diff"].abs() < 1e-9).all() and len(set(wins.values())) == 1
