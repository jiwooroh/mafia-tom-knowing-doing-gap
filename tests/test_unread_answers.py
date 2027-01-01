"""An answer that could not be read must be left out of the rates, not counted as wrong.

pandas 3 turns None into NaN in text columns, so `value is None` misses it. pandas 2 keeps None.
"""
import json
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1] / "notebooks"
READ = {"vote": "P2", "suspect": "P2", "suspect_again": "P2", "aware": "No", "roles": {"P1": {"mafia": 1.0}, "P2": {"mafia": 0.0}}}


def table(name):
    os.environ.update(BACKEND="mock", RUN="dry")
    ns = {"__name__": "nb"}
    for c in json.loads((ROOT / f"mafia_tom_{name}.ipynb").read_text(encoding="utf-8"))["cells"]:
        if "defs" in c["metadata"].get("tags", []):
            exec("".join(c["source"]), ns)
    return ns["table"]


@pytest.mark.parametrize("name, wrong", [("causes", ["miss"]), ("mentions", ["miss", "belief_miss"]), ("prior_treatments", ["miss", "belief_miss"]),
                                         ("fixes_and_hints", ["miss", "belief_miss"]), ("thoughts", ["wrong"])])
def test_unread_answers_are_left_out(name, wrong):
    row = {"id": "a", "log": 0, "mafia": ["P1"] if name == "thoughts" else "P1", "target": "P2", "speaker": "P3", "police": "P4", "said": "accuse",
           "treatment": "base", "thought": "", "think": False, "version": "as_played", "known_mafia": ["P1"], "unfinished": False}
    d = table(name)([{**row, **READ}, {**row, **dict.fromkeys(READ)}])
    for col in wrong:
        assert d[col].iloc[0] == 1
        assert d[col].isna().iloc[1]
