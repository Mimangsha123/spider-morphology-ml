"""Export the interactive identification key data to docs/key-data.json.

Questions and answer options come from sheet `Sheet1` of
`data/raw/website_questions_v2.xlsx` (45 plain-language questions). For each question, the
species that can show each answer are taken from the sheet the question's "Data column"
lives in, in the canonical workbook:

  - `Species_Profiles`: one row per species, states separated by " | ", measurements as
    "min–max" ranges
  - `Sheet1`: per-specimen values, aggregated to the set of states / the min–max range
    observed in each species

`src/question_mapping.py` translates the v2 sheet onto those columns: renamed columns,
option labels that cover several data states, two options answered from a second column,
one question the v2 sheet asks as "Choose one" over a numeric column, and a "None of these"
option that a species leaves once it matches any other option.

"Calculated automatically" questions (ratios) are not asked in the app. Options without a
label (blank cells), "Not sure / skip" and the "Range in data: ..." hint rows are dropped;
the app always offers its own skip.

Usage:
    python src/build_key.py
"""
from __future__ import annotations

import json
import re

import pandas as pd

import question_mapping as qmap
from prepare_data import RAW_DEFAULT, ROOT

QUESTIONS_PATH = ROOT / "data" / "raw" / "website_questions_v2.xlsx"
QUESTIONS_SHEET = "Sheet1"
OUT = ROOT / "docs" / "key-data.json"
SKIP = "Not sure / skip"
RANGE_HINT = "Range in data"


def parse_range(v):
    if pd.isna(v):
        return None
    nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", str(v))]
    if not nums:
        return None
    return [min(nums), max(nums)]


def unit_of(answer_type: str) -> str:
    m = re.search(r"\(([^)]+)\)", str(answer_type))
    return m.group(1) if m else ""


def state_sets(col: str, prof: pd.DataFrame, spec: pd.DataFrame, species: list[str]):
    """species -> set of states recorded for `col`, or None if the column is unknown."""
    if col in prof.columns:
        return {sp: {s.strip() for s in str(v).split("|")} if pd.notna(v) else set()
                for sp, v in prof[col].items()}
    if col in spec.columns:
        sets = spec.dropna(subset=[col]).groupby("Species")[col].apply(
            lambda s: {str(v).strip() for v in s}).to_dict()
        return {sp: sets.get(sp, set()) for sp in species}
    return None


def build() -> dict:
    w = pd.read_excel(QUESTIONS_PATH, sheet_name=QUESTIONS_SHEET)
    w["Q#"] = w["Q#"].ffill()
    prof = pd.read_excel(RAW_DEFAULT, sheet_name="Species_Profiles")
    prof["Species"] = prof["Species"].str.strip()
    prof = prof.set_index("Species")
    spec = pd.read_excel(RAW_DEFAULT, sheet_name="Sheet1")
    spec["Species"] = spec["Species"].str.strip()
    species = sorted(prof.index)
    if sorted(spec["Species"].unique()) != species:
        raise ValueError("species differ between Species_Profiles and Sheet1")

    questions, problems, uncovered = [], [], []
    for q, g in w.groupby("Q#", sort=False):
        qid = int(q)
        h = g.iloc[0]
        col, atype = qmap.canonical_column(str(h["Data column"])), str(h["Answer type"])
        if atype.startswith("Calculated"):
            continue
        if col in prof.columns:
            source = "Species_Profiles"
        elif col in spec.columns:
            source = "Sheet1"
        else:
            problems.append(f"Q{qid}: column {col!r} not found")
            continue
        item = {"id": qid, "group": str(h["Group"]), "text": str(h["Question"]),
                "level": str(h["Level"]), "source": source, "column": col}

        if atype == "Choose one":
            labels = [str(o).strip() for o in g["Option"]
                      if pd.notna(o) and str(o).strip() != SKIP
                      and not str(o).strip().startswith(RANGE_HINT)]
            if qid in qmap.NUMERIC_BINS:
                # v2 asks a numeric column as Small / Medium / Large.
                raw = prof[col].items() if col in prof.columns else spec.groupby("Species")[col].agg(
                    lambda s: f"{s.min()}–{s.max()}").items()
                binned = {}
                for sp, v in raw:
                    r = parse_range(v)
                    if r:
                        binned[sp] = qmap.bin_of(qid, r[0], r[1])
                states = {sp: [i for i, lab in enumerate(labels) if binned.get(sp) == lab]
                          for sp in species}
            else:
                sets = state_sets(col, prof, spec, species)
                states = {sp: [] for sp in species}
                covered = set()
                for i, lab in enumerate(labels):
                    allowed = set(qmap.option_states(qid, lab))
                    unknown = allowed - {s for v in sets.values() for s in v}
                    if unknown:
                        problems.append(f"Q{qid}: option {lab!r} maps to unknown state(s) "
                                        f"{sorted(unknown)} of {col!r}")
                    covered |= allowed
                    extra = qmap.extra_states(qid, lab)
                    extra_sets = None
                    if extra:
                        extra_col, extra_state = extra
                        extra_sets = state_sets(extra_col, prof, spec, species)
                        if extra_sets is None:
                            problems.append(f"Q{qid}: option {lab!r} refers to unknown column "
                                            f"{extra_col!r}")
                        elif extra_state not in {s for v in extra_sets.values() for s in v}:
                            problems.append(f"Q{qid}: option {lab!r} maps to unknown state "
                                            f"{extra_state!r} of {extra_col!r}")
                    for sp in species:
                        if allowed & sets.get(sp, set()):
                            states[sp].append(i)
                        elif extra_sets is not None and extra[1] in extra_sets.get(sp, set()):
                            states[sp].append(i)
                none_opt = qmap.EXCLUSIVE_NONE.get(qid)
                if none_opt is not None:
                    if none_opt not in labels:
                        problems.append(f"Q{qid}: exclusive option {none_opt!r} is not an option")
                    else:
                        ni = labels.index(none_opt)
                        for sp, v in states.items():
                            if ni in v and len(v) > 1:
                                v.remove(ni)
                left = sorted({s for v in sets.values() for s in v} - covered)
                if left:
                    uncovered.append({"question": qid, "column": col, "states": left})
            unmatched = [lab for i, lab in enumerate(labels)
                         if not any(i in v for v in states.values())]
            if unmatched:
                problems.append(f"Q{qid}: options with no species: {unmatched}")
            item.update(kind="choice", options=labels,
                        n_species=[sum(i in v for v in states.values()) for i in range(len(labels))],
                        states={sp: v for sp, v in states.items() if v})
        else:
            if source == "Species_Profiles":
                ranges = {sp: parse_range(v) for sp, v in prof[col].items()}
            else:
                agg = spec.groupby("Species")[col].agg(["min", "max"])
                ranges = {sp: [float(r["min"]), float(r["max"])] for sp, r in agg.iterrows()
                          if pd.notna(r["min"])}
            ranges = {sp: r for sp, r in ranges.items() if r is not None}
            lo = min(r[0] for r in ranges.values())
            hi = max(r[1] for r in ranges.values())
            item.update(kind="number", unit=unit_of(atype), min=lo, max=hi,
                        integer=atype == "Number" and all(float(v).is_integer()
                                                          for r in ranges.values() for v in r),
                        ranges=ranges)
        questions.append(item)

    return {
        "title": "Spider identification key",
        "credit": "Morphological data measured by Mimangsa Darshan Chakraborty, Shruti Smita Malik and Guruswami Gurusubramanian",
        "license": "Data CC BY 4.0",
        "species": species,
        "questions": questions,
        "problems": problems,
        "uncovered_states": uncovered,
    }


def main() -> None:
    data = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    n_choice = sum(q["kind"] == "choice" for q in data["questions"])
    print(f"{len(data['species'])} species, {len(data['questions'])} questions "
          f"({n_choice} choice, {len(data['questions']) - n_choice} numeric) -> {OUT}")
    for p in data["problems"]:
        print("WARN", p)
    for u in data["uncovered_states"]:
        print(f"NOTE Q{u['question']}: {u['column']} states with no option: {u['states']}")


if __name__ == "__main__":
    main()
