"""Mapping from the v2 website question table onto the canonical workbook's data columns.

`data/raw/website_questions_v2.xlsx` (sheet "Sheet1") replaces the 62-question
`Website_Questions` sheet of the canonical workbook with 45 plain-language questions. Its
"Data column" values and option labels do not all match the canonical workbook, so this
module holds the translation:

  COLUMN_ALIASES   - renamed "Data column" values -> canonical columns.
  OPTION_STATES    - option label -> the data states it covers (several states per option,
                     and a state may feed more than one option).
  EXTRA_STATES     - option label -> a state of a *different* column (Q12 draws two of its
                     options from `Abdomen Posterior End`).
  NUMERIC_BINS     - questions the v2 sheet asks as "Choose one" over a numeric column.

Every grouping below was derived from the v2 sheet's own "Species that can show it" and
"Specimens" columns: a grouping is accepted when the species union and specimen total it
implies reproduce the sheet's numbers. `OPEN_QUESTIONS` lists the places where they do not
and the mapping rests on wording alone; see `docs/question-mapping.md`.
"""
from __future__ import annotations

# "Data column" values in the v2 sheet that name a column the workbook calls something else.
COLUMN_ALIASES = {
    "Epigyne Outline": "Epigyne Shape",
    "Epigyne Structure Form": "Epigyne Structure",
    "Main Epigynal Structure": "Epigyne Structure",
    "Scopula Location": "Scopula Distribution (ScD)",
    "Spermathecae Size": "Spermathecae Diameter (mm)",
}

# question id -> option label -> data states of that question's own column.
# Options not listed map to the state of the same name.
OPTION_STATES: dict[int, dict[str, list[str]]] = {
    4: {
        "Oval or rounded": ["oval", "broadly oval", "rounded"],
        "Elongate, narrow": ["elongate, narrow"],
        "Elongate": ["elongate", "elongate, broad", "elongate, compact"],
        "Broad": ["broad", "broad, compact"],
        "Broad behind, narrowed in front": ["broad posteriorly, narrowed anteriorly"],
        # Unique on both counts (1 species / 31 specimens); wording does not agree. See OPEN_QUESTIONS.
        "Square-shaped": ["medially elevated, sloping posteriorly"],
    },
    5: {
        # `Dark brown to black` is not an option of its own in v2; it feeds both of these.
        "Brown": ["Brown", "Dark brown to black"],
        "Black / blackish": ["Black / blackish", "Dark brown to black"],
    },
    6: {
        "No median marking": ["None / not visible"],
        "Pale median band": ["Pale median band", "Broad pale median band"],
        "Dark median mark or area": ["Dark median area", "Dark median mark"],
        "Pale spots or patches": ["Pale spots", "Pale median patch", "Yellowish patches"],
        # Only unused state of the column; counts disagree (36 vs 51 specimens). See OPEN_QUESTIONS.
        "Paired dark paramedian stripes": ["Median markings"],
    },
    7: {
        "No lateral marking": ["None / not visible"],
        "Dark lateral bands": ["Dark lateral bands", "Dark longitudinal stripes"],
        # `Wide tan band behind eyes` (1 species) has no destination option. See OPEN_QUESTIONS.
    },
    10: {
        "Long oval (clearly longer than wide)": ["Elongate-oval"],
        "Oval (like an egg seen from above)": ["Oval"],
        "Wider than long, with a hard shell": ["Transverse, sclerotized"],
        "Very long, tube-like": ["Elongate-cylindrical"],
        "Long and narrow": ["Elongate"],
        "Wide and flat": ["Broad"],
        "Five-sided": ["Pentagonal"],
        "Rounded triangle": ["Oval-triangular"],
        "Egg-shaped, wider at the front": ["Ovoid"],
        "Round, ball-like": ["Globose"],
    },
    12: {
        "None of these": ["None / not visible"],
        "6 short spines of similar length": ["6 marginal spines"],
        "2 very long curved spines (plus 4 short)": [
            "Two very long curved median spines + 4 short spines",
        ],
    },
    13: {
        "No pattern visible": ["None"],
        "Indistinct folium": ["Indistinct folium", "Indistinct median folium"],
        "Dark folium (leaf-shaped pattern)": [
            "Dark leaf-shaped folium", "Median folium", "Dark median folium",
            "Narrow longitudinal folium", "Folium",
        ],
        "Dark cardiac mark (lanceolate or diamond-shaped)": [
            "Dark lanceolate cardiac mark", "Diamond-shaped cardiac mark",
        ],
        "Black sigilla spots": ["Black sigilla spots", "Black sigilla in three rows"],
        "Folium with pale centre": [
            "Folium with pale median band", "Folium with pale central area",
        ],
    },
    21: {
        "Cordate (heart-shaped)": [
            "Cordate, posteriorly pointed", "Cordate, broad",
            "Cordate, about as long as wide", "Cordate",
        ],
        "Oval or rounded": [
            "Oval, narrowed anteriorly", "Broadly oval to rounded", "Oval",
            "Broad, about as wide as long",
        ],
        "Triangular, pointed at the rear": [
            "Triangular, posteriorly pointed between coxae IV",
            "Triangular, longer than wide, posteriorly pointed",
        ],
    },
    23: {
        # Groups of `Epigyne Structure`. Note `Plate with median septum and posterior lip`
        # belongs to the plate group, not the septum group: that is what makes both the
        # species counts (12 / 10 / 11 / 5 / 2 / 2 / 2 / 1) and the specimen totals close.
        "Simple plate (no scape, septum or atria)": [
            "Plate with median septum and posterior lip", "Bulging plate without scape",
            "Large median plate with anterior hood", "Plate with anterior knob-like process",
            "Flat plate without scape", "Small plate with median hood",
            "Small plate with posterior median lip", "Bulging plate with posterior pocket",
            "Plate with central depression and anterior hood",
        ],
        "Scape (tongue-like projection)": [
            "Short conical scape-like protrusion", "Short scape", "Short scape, rounded",
            "Short scape, triangular", "Short scape, tongue-shaped",
            "Long scape, bent anteriorly then posteriorly", "Long scape, transversely wrinkled",
        ],
        "Atria (paired openings or chambers)": ["Paired anterior atria"],
        "Median septum (central ridge between two depressions)": [
            "Median septum, inverted T-shaped", "Median septum with anterior pocket",
            "Median septum between lateral depressions",
        ],
        "Lateral lobes (two side lobes)": ["Large lateral lobes with median field"],
        "Single central depression": [
            "Single median depression", "Paired depressions with posterior plate",
        ],
        "Genital slit only (no plate)": ["No epigynal plate; simple genital slit"],
        "Small openings only": ["Weakly sclerotized, paired small openings"],
    },
    33: {
        # The "tarsal extent not reliably established" species feeds two options.
        "On the feet (tips of the legs)": [
            "Distal tarsi",
            "Distal segments of maxillae/labium; tarsal extent not reliably established",
        ],
        "Mouthparts: both maxillae and labium": [
            "Distal segments of maxillae/labium",
            "Distal segments of maxillae/labium; tarsal extent not reliably established",
        ],
        "Mouthparts: only maxillae or only labium": [
            "Distal segments of labium", "Distal segments of maxillae",
        ],
    },
}

# question id -> option label -> (other column, state of that column)
EXTRA_STATES: dict[int, dict[str, tuple[str, str]]] = {
    12: {
        "Posterior tubercles": ("Abdomen Posterior End", "with three tubercles"),
        "Conical posterior extension": ("Abdomen Posterior End", "produced into conical extension"),
    },
}

# question id -> "none" option that cannot co-occur with the question's other options. A
# species matching any other option drops out of it. Q12 needs this because two of its options
# come from `Abdomen Posterior End`: Cyclosa conica and C. oculata have no `Abdomen Special
# Feature` ("None / not visible") but do have a posterior feature, so they are not "None of these".
EXCLUSIVE_NONE: dict[int, str] = {
    12: "None of these",
}

# question id -> (criterion, [(option label, lower bound, upper bound), ...])
# Bounds are [lower, upper); None is open. "midpoint" = midpoint of the species' min-max range.
NUMERIC_BINS: dict[int, tuple[str, list[tuple[str, float | None, float | None]]]] = {
    27: ("midpoint", [
        ("Small", None, 0.108),
        ("Medium", 0.108, 0.245),
        ("Large", 0.245, None),
    ]),
}

# Places where the v2 sheet's counts cannot be reproduced from the committed workbook, so the
# mapping above rests on wording. Most likely the sheet was built from a later revision of the
# data; these are the rows to re-check against it.
OPEN_QUESTIONS = [
    "Q4 'Square-shaped' -> 'medially elevated, sloping posteriorly': unique on counts, wording disagrees.",
    "Q5 'Black / blackish': mapping gives 11 species, sheet says 12. 'White / cream': data has 2, sheet says 3.",
    "Q6 'Paired dark paramedian stripes' -> 'Median markings': 1 species either way, 36 vs 51 specimens.",
    "Q6 'No median marking': 18 species in the data, 17 in the sheet.",
    "Q7 'Wide tan band behind eyes' (1 species) has no destination option; 'Dark margins' and "
    "'Dark radiating striae' each want one species more than the data gives.",
    "Q27 bins at 0.108 / 0.245 mm split 23 / 13 / 9 species; the sheet says 23 / 13 / 8.",
]


def canonical_column(name: str) -> str:
    """Translate a v2 "Data column" value to the canonical workbook's column name."""
    return COLUMN_ALIASES.get(name, name)


def option_states(qid: int, option: str) -> list[str]:
    """Data states of the question's own column that `option` covers.

    An option with no entry maps to the state of the same name, unless it is answered from
    another column entirely (see `extra_states`), in which case it covers none of its own.
    """
    explicit = OPTION_STATES.get(qid, {}).get(option)
    if explicit is not None:
        return explicit
    return [] if extra_states(qid, option) else [option]


def extra_states(qid: int, option: str) -> tuple[str, str] | None:
    """(column, state) when `option` is answered from a different column, else None."""
    return EXTRA_STATES.get(qid, {}).get(option)


def bin_of(qid: int, lo: float, hi: float) -> str | None:
    """Option label for a species whose numeric range is lo-hi, for a binned question."""
    spec = NUMERIC_BINS.get(qid)
    if spec is None:
        return None
    criterion, bins = spec
    value = (lo + hi) / 2 if criterion == "midpoint" else lo
    for label, low, high in bins:
        if (low is None or value >= low) and (high is None or value < high):
            return label
    return None
