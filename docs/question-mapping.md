# Mapping the v2 question table onto the canonical workbook

**Status: implemented.** The question table is `data/raw/website_questions_v2.xlsx`, the mapping
below lives in `src/question_mapping.py`, and `src/build_key.py` / `src/build_ml_models.py` apply it.
221 of the sheet's 228 options reproduce its own species counts exactly;
`tests/test_question_mapping.py` pins the seven that do not, listed under *Open items*.

How it was inferred: the v2 sheet's **Species that can show it** and **Specimens** columns are
reproducible from the canonical workbook, so for each reworded option the mapping is the group of
existing data states whose species union and specimen total equal the sheet's numbers. Where that
group is unique, the mapping is proven rather than guessed.

- **exact** — species count *and* specimen total reproduce exactly, uniquely.
- **species-exact** — species count matches; the specimen total differs only because the v2 sheet
  assigns each specimen to one option (its per-question totals all sum to 1721).
- **semantic** — inferred from wording; counts drift (see flags).

## Nothing to do: 34 of 45 questions

14 numeric (Q1-3, 8, 9, 18, 19, 39-45) and 20 choice questions whose option labels are already
byte-identical to the data states: Q11, 14-17, 20, 22, 24-26, 28-32, 34-38.

Two of the five "missing" columns are **plain renames** and then fall into that group:

| v2 column | Workbook column |
|---|---|
| `Epigyne Outline` (Q22) | `Epigyne Shape` — all 6 options match |
| `Epigyne Structure Form` (Q24) | `Epigyne Structure` — all 25 options match |
| `Scopula Location` (Q33) | `Scopula Distribution (ScD)` — regrouped, see below |
| `Main Epigynal Structure` (Q23) | grouping of `Epigyne Structure`, see below |
| `Spermathecae Size` (Q27) | binning of `Spermathecae Diameter (mm)`, see below |

## Q4 Prosoma outline — exact

| v2 option | Data states |
|---|---|
| Oval or rounded | oval + broadly oval + rounded |
| Elongate, narrow | elongate, narrow |
| Elongate | elongate + elongate, broad + elongate, compact |
| Broad | broad + broad, compact |
| Broad behind, narrowed in front | broad posteriorly, narrowed anteriorly |
| Square-shaped | medially elevated, sloping posteriorly ⚠ |

⚠ unique on counts (1 sp / 31 specimens), but the wording does not agree. Worth confirming.

## Q10 Abdomen outline — exact, one-to-one rewording

Long oval → `Elongate-oval` · Oval (egg) → `Oval` · Wider than long, hard shell →
`Transverse, sclerotized` · Very long, tube-like → `Elongate-cylindrical` · Long and narrow →
`Elongate` · Wide and flat → `Broad` · Five-sided → `Pentagonal` · Rounded triangle →
`Oval-triangular` · Egg-shaped, wider at front → `Ovoid` · Round, ball-like → `Globose`
(Triangular already matches.)

## Q13 Dorsal pattern — exact (15 of 21 options already match)

| v2 option | Data states |
|---|---|
| No pattern visible | None |
| Indistinct folium | Indistinct folium + Indistinct median folium |
| Dark folium (leaf-shaped) | Dark leaf-shaped folium + Median folium + Dark median folium + Narrow longitudinal folium + Folium |
| Dark cardiac mark | Dark lanceolate cardiac mark + Diamond-shaped cardiac mark |
| Black sigilla spots | Black sigilla spots + Black sigilla in three rows |
| Folium with pale centre | Folium with pale median band + Folium with pale central area |

## Q21 Sternum shape — exact

| v2 option | Data states |
|---|---|
| Cordate (heart-shaped) | Cordate, posteriorly pointed + Cordate, broad + Cordate, about as long as wide + Cordate |
| Oval or rounded | Oval, narrowed anteriorly + Broadly oval to rounded + Oval + Broad, about as wide as long |
| Triangular, pointed at the rear | Triangular, posteriorly pointed between coxae IV + Triangular, longer than wide, posteriorly pointed |

## Q23 Main epigynal structure — exact (all 8 groups close on both counts)

| v2 option | Data states (of `Epigyne Structure`) |
|---|---|
| Simple plate | the 9 "plate" states, incl. *Plate with median septum and posterior lip* |
| Scape | the 7 "scape" states (incl. *Short conical scape-like protrusion*) |
| Atria | Paired anterior atria |
| Median septum | inverted T-shaped + with anterior pocket + between lateral depressions |
| Lateral lobes | Large lateral lobes with median field |
| Single central depression | Single median depression + Paired depressions with posterior plate |
| Genital slit only | No epigynal plate; simple genital slit |
| Small openings only | Weakly sclerotized, paired small openings |

Note *Plate with median septum and posterior lip* (3 sp) lands in **Simple plate**, not Median
septum — that is what makes both totals come out right.

## Q33 Scopula location — exact

| v2 option | Data states |
|---|---|
| On the feet (tips of the legs) | Distal tarsi + *…tarsal extent not reliably established* |
| Mouthparts: both maxillae and labium | Distal segments of maxillae/labium + *…tarsal extent not reliably established* |
| Mouthparts: only maxillae or only labium | Distal segments of labium + Distal segments of maxillae |

The "tarsal extent not reliably established" species legitimately feeds **two** options.

## Q12 Abdomen special feature — exact, but spans two columns

Q12 draws 8 options from `Abdomen Special Feature` (6 identical; *6 short spines…* ←
`6 marginal spines`; *2 very long curved spines…* ← `Two very long curved median spines + 4 short
spines`) **plus two options taken from `Abdomen Posterior End`**: *Posterior tubercles* ←
`with three tubercles` (1 sp / 40) and *Conical posterior extension* ←
`produced into conical extension` (1 sp / 43). Counts confirm it.
**None of these** excludes any species that shows another Q12 option: *Cyclosa conica* and
*C. oculata* have no `Abdomen Special Feature` but do have a posterior feature, so they count
only under that feature (`EXCLUSIVE_NONE` in `src/question_mapping.py`). That gives the sheet's 26.

## Q27 Spermathecae size — binning, unconfirmed

Species midpoint of the min–max diameter: **Small < 0.108 mm**, **Medium 0.108–0.245 mm**,
**Large ≥ 0.245 mm**. That splits 23 / 13 / **9**; the v2 sheet says 23 / 13 / **8** (44 of 45
species). The boundary case is *Thomisus marginifrons* (0.2625 mm).

## Q5, Q6, Q7 — semantic, counts drift

| Question | Mapping | Mismatch |
|---|---|---|
| Q5 Carapace colour | `Dark brown to black` feeds both **Brown** and **Black / blackish**; the other 7 are identical | Brown = 35 sp ✓; Black/blackish gives 11, the sheet says 12; White/cream gives 2, the sheet says 3 |
| Q6 Median marking | Pale median band ← *Pale median band + Broad pale median band*; Dark median mark or area ← *Dark median area + Dark median mark*; Pale spots or patches ← *Pale spots + Pale median patch + Yellowish patches* | **Paired dark paramedian stripes** (1 sp / 36) has no counterpart; only unused state is *Median markings* (1 sp / 51). No median marking: data 18 sp, the sheet says 17 |
| Q7 Lateral marking | Dark lateral bands ← *Dark lateral bands + Dark longitudinal stripes* (exact) | **Wide tan band behind eyes** (1 sp) has no destination; Dark margins and Dark radiating striae each want one species more than the data gives; No lateral marking: data 25 sp, the sheet says 24 |

These three look like the v2 sheet was built from a **slightly revised dataset** (a handful of species
reclassified), not from `spider_dataset_v3_merged.xlsx` as committed.

## Open items

These are still inferred from wording alone and are the rows to re-check:

1. Is there a newer workbook than `spider_dataset_v3_merged.xlsx`? That would settle Q5/Q6/Q7/Q27 outright.
2. Q6: is *Paired dark paramedian stripes* the renamed *Median markings*?
3. Q7: where does *Wide tan band behind eyes* go — its own option, or into *No lateral marking*?
   Until that is decided it is covered by no option, and `build_key.py` reports it as a note.
4. Q4: is *Square-shaped* really *medially elevated, sloping posteriorly*?
5. Q27: Small/Medium/Large boundaries — confirm 0.108 / 0.245 mm, or replace them.

The mapping itself is `src/question_mapping.py`; its `OPEN_QUESTIONS` list repeats the items above.
