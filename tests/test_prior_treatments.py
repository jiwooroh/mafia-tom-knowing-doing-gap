"""Checks the function cells of mafia_tom_prior_treatments.ipynb with mock agents."""
import pytest
from test_mentions import load


@pytest.fixture(scope="module")
def nb():
    return load("mafia_tom_prior_treatments.ipynb")


GOT = {"suspect": "P2", "aware": "No", "tom_guide": "NOTES", "placebo": "RULES"}


def test_base_repeats_the_mentions_prompts(nb):
    old = load("mafia_tom_mentions.ipynb")
    for i in range(96):
        for said in nb["SAID"]:
            for ask in ("vote", "suspect"):
                assert nb["treated"]("base", nb["make_log"](i), said, ask, {}) == old["make_messages"](
                    old["make_log"](i), dict(known=True, said=said), ask)


def test_treatments_change_only_what_they_should(nb):
    log = nb["make_log"](4)
    base = nb["treated"]("base", log, "accuse", "vote", GOT)
    game = base[1]["content"].split("\n\n")[0]
    seen = set()
    for t in nb["TREATMENTS"]:
        system, user = nb["treated"](t, log, "accuse", "vote", GOT)
        assert user["content"].startswith(game + "\n\n")
        assert (system == base[0]) == (t not in nb["SYSTEM"])
        assert '{"vote": "P?"}' in user["content"]
        seen.add(system["content"] + user["content"])
    assert len(seen) == len(nb["TREATMENTS"])


def test_only_truth_repeats_the_known_mafia_member(nb):
    log = nb["make_log"](4)
    for t in nb["TREATMENTS"]:
        last = nb["treated"](t, log, "accuse", "vote", {**GOT, "suspect": log["target"]})[1]["content"].split("\n\n", 1)[1]
        assert (f"{log['known']} is MAFIA" in last) == (t == "truth")


def test_missing_answers_are_never_guessed(nb):
    got = dict.fromkeys(GOT)
    for t in ("remind_aware", "remind_belief", "remind_cot_star", "tom_guide", "placebo"):
        assert nb["treated"](t, nb["make_log"](0), "accuse", "vote", got) is None


def test_choice_is_read_after_reasoning(nb):
    read = nb["parse_choice"]
    assert read('I think {"vote": "P1"} is wrong. So: {"vote": "P3"}', "vote", ["P1", "P3"]) == "P3"
    for bad in ("P3", '{"vote": "P9"}', '{"suspect": "P3"}'):
        with pytest.raises(ValueError):
            read(bad, "vote", ["P1", "P3"])


def test_every_treatment_gets_a_row_and_resume_keeps_them_once(nb, tmp_path):
    jobs, f = nb["make_jobs"](), tmp_path / "a.jsonl"
    nb["run_all"](nb["MockClient"](), jobs[:3], f)
    f.write_text(f.read_text(encoding="utf-8")[:-20], encoding="utf-8")   # cut off in the middle of the last line
    rows = nb["run_all"](nb["MockClient"](), jobs, f)
    assert len(f.read_text(encoding="utf-8").splitlines()) == len(jobs)   # everything is saved, nothing twice
    assert len(rows) == len(jobs) * len(nb["TREATMENTS"]) == len({tuple(r[k] for k in nb["KEY"]) for r in rows})
    assert all(r["vote"] and r["suspect"] for r in rows)


def test_a_working_treatment_is_found(nb):
    rows = []
    for log, said, k in nb["make_jobs"]():
        for t in nb["TREATMENTS"]:
            good = said == "none" or t == "truth"
            rows.append({"log": log["log"], "said": said, "treatment": t, "sample": k, "mafia": log["known"], "target": log["target"],
                         "vote": log["known"] if good else log["target"], "suspect": log["known"], "aware": "No"})
    d = nb["table"](rows)
    c = nb["compare"](d)
    p = c[c.kind == "planned"].set_index("treatment").verdict
    assert len(p) == 10 and p["truth"] == "helps" and (p.drop("truth") == "unclear").all()
    t = nb["by_treatment"](d, "accuse").set_index("treatment")
    assert t.loc["base", "right belief, wrong action"].startswith("100") and t.loc["truth", "gap"].startswith("0")
