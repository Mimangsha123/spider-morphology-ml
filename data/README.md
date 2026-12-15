# Data

Morphological data measured by Mimangsha Darshan Chakraborty (Mizoram University). Licensed CC BY 4.0 (see `LICENSE`).

## Master sheet

`raw/master_sheet.xlsx` is the single source for all analyses and for the web app. It is a
byte-identical copy of the collaborator's `MASTER SHEET.xlsx` (December 2026), which replaced the
earlier `spider_dataset 3 merged.xlsx`.

| Sheet | Rows × cols | Content |
|---|---|---|
| `Sheet1` | 1721 × 52 | Specimen × character matrix (input to `src/prepare_data.py`) |
| `Website_Questions` | 269 × 9 | The collaborator's copy of the question table |
| `Species_Profiles` | 45 × 37 | Per-species ranges and character states |
| `Split_Characters` | 1721 × 25 | Compound characters split into atomic states per specimen |
| `*_Key` sheets | 14–61 rows | Per-character species summaries (prosoma, carapace, abdomen, folium, chelicera, eyes, legs, scopula, sternum, epigyne) |
| `Measurement_Sources` | 45 × 7 | Per-species mean/SD of body and prosoma size |

## Question table for the web app

`raw/website_questions.xlsx` (sheet `Sheet1`, 269 rows × 10 columns) is the question table the web
app uses: 44 plain-language questions with their options (`Q#`, `Group`, `Question`, `Data column`,
`Answer type`, `Level`, `Option`, `Species that can show it`, `Specimens`, `Range / rule`). It is a
copy of the collaborator's `WEBSITE Q Mim.xlsx`. Every `Data column` is a master-sheet column and
every option is one of its states, so the app reads it without any translation;
`tests/test_question_sheet.py` checks that every option's species count matches the sheet.

## Derived files

- `processed/spiders.csv`: `Sheet1` with snake_case column names, whitespace-normalised text, "NR"/blank → missing.
  `specimen_id` is an identifier, never a predictor.
- `data_dictionary.csv`: one row per column. `share_species_constant` is the fraction of the 45 species in which
  the column takes a single value. 1.0 means it is a species-level trait in this table.

Rebuild with `python src/prepare_data.py`.

## Legacy

- `raw/legacy/spider_dataset_for_ml_v1.xlsx`: the 1721 × 38 table used by the original notebook.
- `raw/legacy/spider_species_descriptions_v0.xlsx`: 45 × 38 species-level summary table with the same columns as v1 (comparison in `results/data_diagnostics.json`).
