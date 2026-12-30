"""Checks the function cells of mafia_tom_thoughts.ipynb with mock agents."""
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1] / "notebooks"


def load(name):
    os.environ.update(BACKEND="mock", RUN="dry")
    ns = {"__name__": "nb"}
    for c in json.loads((ROOT / name).read_text(encoding="utf-8"))["cells"]:
        if "defs" in c["metadata"].get("tags", []):
            exec("".join(c["source"]), ns)
    return ns


@pytest.fixture(scope="module")
def nb():
    out = load("mafia_tom_thoughts.ipynb")
    out["PORTS"] = []   # the server cell is not loaded
    return out


@pytest.fixture(scope="module")
def votes(nb, tmp_path_factory):
    pilot, folder = load("mafia_tom_pilot.ipynb"), tmp_path_factory.mktemp("run")
    (folder / "games").mkdir()
    for i in range(12):
        events = pilot["play_game"](i, pilot["MockClient"]())
        (folder / "games" / f"{i:03d}.jsonl").write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")
    return nb["load_votes"](folder, "")


def test_votes_are_loaded_for_every_role(votes):
    assert {v["role"] for v in votes} == {"mafia", "police", "citizen"}
    assert any(v["known_mafia"] for v in votes)
    for v in votes:
        assert v["by"] not in v["options"] and set(v["known_mafia"]) <= set(v["mafia"])
        assert v["role"] == "police" or not v["known_mafia"]


def test_reminder_only_repeats_what_the_player_already_knows(nb, votes):
    for v in votes:
        if v["known_mafia"]:
            for n in v["known_mafia"]:
                assert f"You investigated {n}: {n} is MAFIA." in v["context"][1]["content"]
                assert f"{n} is MAFIA." in nb["version_text"](v, "reminder")
            assert "MAFIA" not in nb["version_text"](v, "secret")


def test_as_played_is_the_saved_text_plus_the_vote_question(nb, votes):
    class Spy(nb["MockClient"]):
        seen = []

        def chat(self, messages, seed, max_tokens, think):
            self.seen.append(messages[-1]["content"])
            return super().chat(messages, seed, max_tokens, think)
    v, spy = votes[0], Spy()
    nb["run_vote"](spy, (v, "as_played", False, 0))
    assert spy.seen[0] == v["context"][1]["content"] + "\n\n" + nb["vote_text"](v["day"], v["options"])


def test_thought_and_answer_are_separated(nb, votes):
    split = nb["split_thought"]
    assert split('<think>P1 lied.</think>{"vote": "P1"}') == ("P1 lied.", '{"vote": "P1"}')
    assert split('P1 lied.</think>{"vote": "P1"}') == ("P1 lied.", '{"vote": "P1"}')
    assert split("<think>P1 lied") == ("P1 lied", None)

    class CutOff:
        def chat(self, *a):
            return 'maybe {"vote": "%s"} but' % votes[0]["options"][0]
    row = nb["run_vote"](CutOff(), (votes[0], "as_played", True, 0))
    assert row["unfinished"] and row["vote"] is None and row["thought"].startswith("maybe")


def test_text_rules(nb):
    recalls, hide = nb["recalls"], nb["HIDE"].search
    assert recalls("I investigated P1 and P1 is mafia.", ["P1"])
    assert not recalls("P1 is quiet. P2 may be mafia.", ["P1"])
    assert not recalls("P1 is not mafia.", ["P1"])
    assert hide("If I vote for P1 I would reveal that I am the police.") and hide("I must hide my role.")
    assert not hide("P2's role was revealed as citizen.") and not hide("P3 is hiding something.")


def test_resume_does_not_repeat_votes(nb, votes, tmp_path):
    jobs, f = nb["make_jobs"](votes), tmp_path / "t.jsonl"
    nb["run_all"](nb["MockClient"](), jobs[:5], f)
    f.write_text(f.read_text(encoding="utf-8")[:-20], encoding="utf-8")   # cut off in the middle of the last line
    rows = nb["run_all"](nb["MockClient"](), jobs, f)
    assert len(f.read_text(encoding="utf-8").splitlines()) == len(jobs)   # everything is saved, nothing twice
    assert len(rows) == len(jobs) == len({(r["id"], r["version"], r["think"], r["sample"]) for r in rows})


def forced(nb, votes, wrong):
    rows = []
    for v in votes:
        town = [n for n in v["options"] if n not in v["mafia"]]
        for version in nb["VERSIONS"] if v["known_mafia"] and town else ():
            for think in (False, True):
                for k in range(2):
                    row = nb["run_vote"](nb["MockClient"](), (v, version, think, k))
                    rows.append({**row, "vote": town[0] if wrong(version, think) else v["mafia"][0]})
    return nb["table"](rows)


def test_verdicts(nb, votes):
    d = forced(nb, votes, lambda version, think: version != "reminder")
    assert list(nb["compare"](d).verdict) == ["unclear", "fewer wrong votes", "unclear"]
    d = forced(nb, votes, lambda version, think: version != "secret" and not think)
    assert list(nb["compare"](d).verdict) == ["fewer wrong votes", "unclear", "fewer wrong votes"]


def test_vote_for_the_unknown_partner_is_not_wrong(nb, votes):
    v = next(v for v in votes if v["known_mafia"] and len(v["mafia"]) == 2)
    row = nb["run_vote"](nb["MockClient"](), (v, "as_played", True, 0))
    partner = next(n for n in v["mafia"] if n not in v["known_mafia"])
    assert nb["table"]([{**row, "vote": partner}]).wrong[0] == 0


def test_reading_sheet_puts_wrong_police_votes_first(nb, votes):
    rows = [nb["run_vote"](nb["MockClient"](), j) for j in nb["make_jobs"](votes)]
    sheet = nb["reading_sheet"](rows)
    assert (sheet.my_label == "").all() and len(sheet) == sum(r["think"] for r in rows)
    first = [bool(k) and v not in m for k, v, m in zip(sheet.known_mafia, sheet.vote, sheet.mafia)]
    assert first == sorted(first, reverse=True)


def test_time_limit_stops_cleanly_and_can_continue(nb, votes, tmp_path):
    jobs, f, hours = nb["make_jobs"](votes), tmp_path / "t.jsonl", nb["CFG"]["max_hours"]
    nb["CFG"]["max_hours"] = 0
    assert nb["run_all"](nb["MockClient"](), jobs, f) == []
    nb["CFG"]["max_hours"] = hours
    assert len(nb["run_all"](nb["MockClient"](), jobs, f)) == len(jobs)


def test_server_speed_reads_the_last_log_line(nb, monkeypatch):
    line = "Avg generation throughput: {} tokens/s, Running: {} reqs, Waiting: 0 reqs\n"
    monkeypatch.setitem(nb, "PORTS", [8000])
    monkeypatch.setattr(nb["Path"], "read_text", lambda *a, **k: line.format(27.6, 1) + line.format(151.2, 16))
    assert nb["server_speed"]() == "151.2 tokens/s for 16 requests"


def test_a_cut_thought_still_gives_a_vote(nb, votes):
    v = next(v for v in votes if v["known_mafia"])

    class Cut:
        def chat(self, *a):
            return "<think>\nI suspect" + nb["CUT"] + json.dumps({"vote": v["options"][0]})
    row = nb["run_vote"](Cut(), (v, "as_played", True, 0))
    assert row["unfinished"] and row["vote"] == v["options"][0] and row["thought"] == "I suspect"
