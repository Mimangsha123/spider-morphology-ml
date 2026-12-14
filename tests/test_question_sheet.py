"""The question sheet and the master sheet must agree exactly.

`data/raw/website_questions.xlsx` carries its own "Species that can show it" count for every
option. The key built from the master sheet must reproduce every one of them, so any later
edit to either file that breaks the match fails here.
"""
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from build_key import QUESTIONS_PATH, QUESTIONS_SHEET, build, is_option  # noqa: E402

KEY_PATH = ROOT / "docs" / "key-data.json"
MODELS_PATH = ROOT / "docs" / "ml-models.json"


@pytest.fixture(scope="module")
def key():
    return build()


def test_every_question_is_asked_without_problems(key):
    w = pd.read_excel(QUESTIONS_PATH, sheet_name=QUESTIONS_SHEET)
    assert len(key["questions"]) == w["Q#"].nunique()
    assert key["problems"] == []


def test_option_species_counts_match_the_sheet(key):
    w = pd.read_excel(QUESTIONS_PATH, sheet_name=QUESTIONS_SHEET)
    w["Q#"] = w["Q#"].ffill()
    sheet = {(int(r["Q#"]), str(r["Option"]).strip()): int(r["Species that can show it"])
             for _, r in w.iterrows()
             if is_option(r["Option"]) and pd.notna(r["Species that can show it"])}
    built = {(q["id"], opt): n
             for q in key["questions"] if q["kind"] == "choice"
             for opt, n in zip(q["options"], q["n_species"])}
    assert set(sheet) == set(built)
    assert {k: (v, built[k]) for k, v in sheet.items() if built[k] != v} == {}


def test_exported_models_line_up_with_the_key():
    k = json.loads(KEY_PATH.read_text())
    m = json.loads(MODELS_PATH.read_text())
    assert m["species"] == k["species"]
    assert [q["id"] for q in m["questions"]] == [q["id"] for q in k["questions"]]
    for a, b in zip(k["questions"], m["questions"]):
        assert a["kind"] == b["kind"], a["id"]
        assert b["n_options"] == (len(a["options"]) if a["kind"] == "choice" else 0), a["id"]
    offset = 0
    for qm in m["questions"]:
        assert qm["offset"] == offset, qm["id"]
        offset += 1 if qm["kind"] == "number" else qm["n_options"]
    assert len(m["models"]["logreg"]["W"][0]) == offset
    assert len(m["models"]["knn"]["prototypes"][0]["x"]) == len(m["questions"])
