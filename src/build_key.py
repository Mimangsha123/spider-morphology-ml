"""Export the interactive identification key data to docs/key-data.json.

Questions and answer options come from sheet `Sheet1` of `data/raw/website_questions.xlsx`.
Each question's "Data column" names a column of the master sheet
(`data/raw/master_sheet.xlsx`), and each answer option is one of that column's states. The
species that can show each option are read from the sheet that column lives in:

  - `Species_Profiles`: one row per species, states separated by " | ", measurements as
    "min–max" ranges
  - `Sheet1`: per-specimen values, aggregated to the set of states / the min–max range
    observed in each species

Options without a label, "Not sure / skip" and the "Range in data: ..." hint rows are
dropped. A "Range / rule" entry on an option (e.g. "gap ÷ d below 0.5") is kept as that
option's hint.

Usage:
    python src/build_key.py
"""
from __future__ import annotations

import json
import re

import pandas as pd

from prepare_data import RAW_DEFAULT, ROOT

QUESTIONS_PATH = ROOT / "data" / "raw" / "website_questions.xlsx"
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


def is_option(o) -> bool:
    return pd.notna(o) and str(o).strip() not in ("", SKIP) and not str(o).strip().startswith(RANGE_HINT)


def load_sources():
    """(Species_Profiles indexed by species, Sheet1, sorted species list)."""
    prof = pd.read_excel(RAW_DEFAULT, sheet_name="Species_Profiles")
    prof["Species"] = prof["Species"].str.strip()
    prof = prof.set_index("Species")
    spec = pd.read_excel(RAW_DEFAULT, sheet_name="Sheet1")
    spec["Species"] = spec["Species"].str.strip()
    species = sorted(prof.index)
    if sorted(spec["Species"].unique()) != species:
        raise ValueError("species differ between Species_Profiles and Sheet1")
    return prof, spec, species


def state_sets(col: str, prof: pd.DataFrame, spec: pd.DataFrame, species: list[str]):
    """species -> set of states recorded for `col`."""
    if col in prof.columns:
        return {sp: {s.strip() for s in str(v).split("|")} if pd.notna(v) else set()
                for sp, v in prof[col].items()}
    sets = spec.dropna(subset=[col]).groupby("Species")[col].apply(
        lambda s: {str(v).strip() for v in s}).to_dict()
    return {sp: sets.get(sp, set()) for sp in species}


def build() -> dict:
    w = pd.read_excel(QUESTIONS_PATH, sheet_name=QUESTIONS_SHEET)
    w["Q#"] = w["Q#"].ffill()
    prof, spec, species = load_sources()

    questions, problems = [], []
    for q, g in w.groupby("Q#", sort=False):
        qid = int(q)
        h = g.iloc[0]
        col, atype = str(h["Data column"]).strip(), str(h["Answer type"]).strip()
        if col in prof.columns:
            source = "Species_Profiles"
        elif col in spec.columns:
            source = "Sheet1"
        else:
            problems.append(f"Q{qid}: column {col!r} not found in the master sheet")
            continue
        item = {"id": qid, "group": str(h["Group"]).strip(), "text": str(h["Question"]).strip(),
                "level": str(h["Level"]).strip(), "source": source, "column": col}

        if atype.startswith("Choose"):
            rows = g[g["Option"].map(is_option)]
            labels = [str(o).strip() for o in rows["Option"]]
            rules = ["" if pd.isna(r) else str(r).strip()
                     for r in rows.get("Range / rule", pd.Series([None] * len(rows)))]
            sets = state_sets(col, prof, spec, species)
            known = set().union(*sets.values())
            for lab in labels:
                if lab not in known:
                    problems.append(f"Q{qid}: option {lab!r} is not a state of {col!r}")
            left = sorted(known - set(labels))
            if left:
                problems.append(f"Q{qid}: states of {col!r} with no option: {left}")
            states = {sp: [i for i, lab in enumerate(labels) if lab in sets[sp]] for sp in species}
            item.update(kind="choice", options=labels,
                        n_species=[sum(i in v for v in states.values()) for i in range(len(labels))],
                        states={sp: v for sp, v in states.items() if v})
            if any(rules):
                item["hints"] = rules
        else:
            if source == "Species_Profiles":
                ranges = {sp: parse_range(v) for sp, v in prof[col].items()}
            else:
                agg = spec.groupby("Species")[col].agg(["min", "max"])
                ranges = {sp: [float(r["min"]), float(r["max"])] for sp, r in agg.iterrows()
                          if pd.notna(r["min"])}
            ranges = {sp: r for sp, r in ranges.items() if r is not None}
            item.update(kind="number", unit=unit_of(atype),
                        min=min(r[0] for r in ranges.values()),
                        max=max(r[1] for r in ranges.values()),
                        integer=atype == "Number" and all(float(v).is_integer()
                                                          for r in ranges.values() for v in r),
                        ranges=ranges)
        questions.append(item)

    return {
        "title": "Spi Web",
        "credit": "Morphological data measured by Mimangsha Darshan Chakraborty, Shruti Smita Malik and Guruswami Gurusubramanian",
        "license": "Data CC BY 4.0",
        "species": species,
        "questions": questions,
        "problems": problems,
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


if __name__ == "__main__":
    main()
