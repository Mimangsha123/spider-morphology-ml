"""Checks on the v2 question table and its mapping onto the workbook's data columns.

The v2 sheet carries its own "Species that can show it" counts, so every option's grouping
can be checked against them. Seven options are known not to reproduce - the sheet looks to
have been built from a slightly later revision of the data - and are pinned here so a new
divergence fails the test instead of passing unnoticed.
"""
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

import question_mapping as qmap  # noqa: E402
from build_key import QUESTIONS_PATH, QUESTIONS_SHEET, RANGE_HINT, SKIP, build  # noqa: E402

KEY_PATH = ROOT / "docs" / "key-data.json"
MODELS_PATH = ROOT / "docs" / "ml-models.json"

# (question id, option label): (count in the v2 sheet, count the data gives)
KNOWN_COUNT_DIFFS = {
    (5, "Black / blackish"): (12, 11),
    (5, "White / cream"): (3, 2),
    (6, "No median marking"): (17, 18),
    (7, "No lateral marking"): (24, 25),
    (7, "Dark margins"): (6, 5),
    (7, "Dark radiating striae"): (2, 1),
    (27, "Large"): (8, 9),
}


@pytest.fixture(scope="module")
def key():
    return build()


def sheet_species_counts() -> dict[tuple[int, str], int]:
    w = pd.read_excel(QUESTIONS_PATH, sheet_name=QUESTIONS_SHEET)
    w["Q#"] = w["Q#"].ffill()
    out = {}
    for _, r in w.iterrows():
        opt = str(r["Option"]).strip() if pd.notna(r["Option"]) else ""
        if not opt or opt == SKIP or opt.startswith(RANGE_HINT):
            continue
        n = r["Species that can show it"]
        if pd.notna(n):
            out[(int(r["Q#"]), opt)] = int(n)
    return out


def test_every_question_is_asked(key):
    assert len(key["questions"]) == 45
    assert key["problems"] == []
    ids = [q["id"] for q in key["questions"]]
    assert ids == sorted(ids) and len(set(ids)) == len(ids)


def test_option_species_counts_match_the_sheet(key):
    built = {(q["id"], opt): n
             for q in key["questions"] if q["kind"] == "choice"
             for opt, n in zip(q["options"], q["n_species"])}
    sheet = sheet_species_counts()
    checked = {k: v for k, v in sheet.items() if k in built}
    assert len(checked) == 228, "the v2 sheet's option set changed"
    diffs = {k: (v, built[k]) for k, v in checked.items() if built[k] != v}
    assert diffs == KNOWN_COUNT_DIFFS


def test_mapped_states_exist_in_the_data(key):
    """No typo in question_mapping.py: every mapped state is a state the column really has."""
    by_id = {q["id"]: q for q in key["questions"]}
    for qid, mapping in qmap.OPTION_STATES.items():
        assert qid in by_id, f"Q{qid} is not in the question table"
        for option in mapping:
            assert option in by_id[qid]["options"], f"Q{qid}: {option!r} is not an option"
    for qid, mapping in qmap.EXTRA_STATES.items():
        for option in mapping:
            assert option in by_id[qid]["options"], f"Q{qid}: {option!r} is not an option"
    for qid in qmap.NUMERIC_BINS:
        assert by_id[qid]["kind"] == "choice"
    # build() reports unknown states through problems, which test_every_question_is_asked pins.


def test_exported_models_line_up_with_the_key():
    k = json.loads(KEY_PATH.read_text())
    m = json.loads(MODELS_PATH.read_text())
    assert m["species"] == k["species"]
    assert [q["id"] for q in m["questions"]] == [q["id"] for q in k["questions"]]
    for a, b in zip(k["questions"], m["questions"]):
        assert a["kind"] == b["kind"], a["id"]
        if a["kind"] == "choice":
            assert b["n_options"] == len(a["options"]), a["id"]
        else:
            assert b["n_options"] == 0, a["id"]
    # Feature offsets must tile the encoded vector without gaps or overlap.
    offset = 0
    for qm in m["questions"]:
        assert qm["offset"] == offset, qm["id"]
        offset += 1 if qm["kind"] == "number" else qm["n_options"]
    assert len(m["models"]["logreg"]["W"][0]) == offset
    # KNN compares raw per-question answers, one value per question, not the encoded vector.
    assert len(m["models"]["knn"]["prototypes"][0]["x"]) == len(m["questions"])
