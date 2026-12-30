"""Checks the function cells of mafia_tom_fixes_and_hints.ipynb with mock agents."""
import pytest

from test_mentions import load


@pytest.fixture(scope="module")
def nb():
    return load("mafia_tom_fixes_and_hints.ipynb")


def text(nb, log, said, treatment, ask="vote", roles=None):
    return nb["make_messages"](log, dict(said=said, treatment=treatment), ask, roles)[1]["content"]


def made_up(nb, log):
    return {n: {"mafia": 0.25, "police": 0.0, "citizen": 0.75} for n in nb["NAMES"] if n != log["police"]}


def test_base_repeats_the_mentions_prompts(nb):
    old = load("mafia_tom_mentions.ipynb")
    for i in range(96):
        for said in ("none", "accuse"):
            for ask in nb["READ"]:
                assert nb["make_messages"](nb["make_log"](i), dict(said=said, treatment="base"), ask) == old["make_messages"](
                    old["make_log"](i), dict(known=True, said=said), ask)


def test_hint_true_repeats_the_truth_treatment(nb):
    old = load("mafia_tom_prior_treatments.ipynb")
    for i in range(6):
        log = nb["make_log"](i)
        assert nb["make_messages"](log, dict(said="none", treatment="hint_true")) == old["treated"]("truth", old["make_log"](i), "none", "vote", {})


def test_each_treatment_changes_only_one_thing(nb):
    for i in range(96):
        log = nb["make_log"](i)
        assert log["speaker"] not in (log["police"], log["known"], log["target"])
        for said in ("none", "accuse"):
            for ask in ("vote", "suspect"):
                base = text(nb, log, said, "base", ask)
                late = text(nb, log, said, "late", ask)
                assert sorted(late.split("\n")) == sorted(base.split("\n"))
                assert late.split("\n\n")[0].split("\n")[-1].startswith("[Night, private]")
                assert text(nb, log, said, "clear", ask).replace(nb["CLEAR"], "") == base != text(nb, log, said, "clear", ask)
                shown = nb["probs_text"](made_up(nb, log)) + "\n\n"
                assert text(nb, log, said, "probs", ask, made_up(nb, log)).replace(shown, "") == base
            assert text(nb, log, said, "probs", "roles") == text(nb, log, said, "base", "roles")
        for t, hint in nb["HINTS"].items():
            line = hint.format(known=log["known"], speaker=log["speaker"]) + "\n\n"
            assert text(nb, log, "none", t).count(line) == 1 and text(nb, log, "none", t).replace(line, "") == text(nb, log, "none", "base")


def test_probs_shows_the_models_own_answer(nb):
    seen = []

    class Spy(nb["MockClient"]):
        def chat(self, messages, seed, max_tokens=50):
            seen.append(messages[-1]["content"])
            return super().chat(messages, seed, max_tokens)

    log = nb["make_log"](0)
    row = nb["run_situation"](Spy(), (log, dict(said="accuse", treatment="probs"), 0))
    assert all(row[a] is not None for a in nb["READ"])
    assert "Your answer" not in seen[0] and all(nb["probs_text"](row["roles"]) in s for s in seen[1:])


def test_bad_answers_are_missing(nb):
    class Broken:
        def chat(self, messages, seed, max_tokens=50):
            assert "None" not in messages[-1]["content"]
            return '{"vote": "P9", "suspect": 3, "P1": 1}'

    rows = [nb["run_situation"](Broken(), job) for job in nb["make_jobs"]()[:11]]
    assert all(r[a] is None for r in rows for a in nb["READ"])
    assert nb["table"](rows)[["gap", "miss", "belief_miss", "roles_miss"]].isna().all(axis=None)


@pytest.mark.parametrize("wrong, verdicts", [
    ({("accuse", t) for t in ("base", "probs", "late", "clear")}, ["unclear"] * 5),
    ({("accuse", "base"), ("accuse", "late")}, ["less", "unclear", "less", "unclear", "unclear"]),
    ({("accuse", "base"), ("none", "hint_false")}, ["less", "less", "less", "more", "unclear"]),
])
def test_verdicts(nb, wrong, verdicts):
    rows = []
    for log, c, k in nb["make_jobs"]():
        pick = log["target"] if (c["said"], c["treatment"]) in wrong else log["known"]
        rows.append({**nb["run_situation"](nb["MockClient"](), (log, c, k)), "vote": pick, "suspect": pick})
    d = nb["table"](rows)
    assert list(nb["compare"](d).verdict[:5]) == verdicts
    assert nb["by_treatment"](d, "none").shape == (len(nb["MEASURES"]), 8)


def test_resume_keeps_every_situation_once(nb, tmp_path):
    jobs, f = nb["make_jobs"](), tmp_path / "v.jsonl"
    nb["run_all"](nb["MockClient"](), jobs[:7], f)
    f.write_text(f.read_text(encoding="utf-8")[:-20], encoding="utf-8")   # cut off in the middle of the last line
    rows = nb["run_all"](nb["MockClient"](), jobs, f)
    assert len(f.read_text(encoding="utf-8").splitlines()) == len(jobs)   # everything is saved, nothing twice
    assert len(rows) == len(jobs) == len({tuple(r[k] for k in nb["KEY"]) for r in rows})
