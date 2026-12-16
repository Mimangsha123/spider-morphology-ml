<!-- BANNER PLACEHOLDER: replace with figures/banner.png (e.g. 1280x320, spider habitus + character icons) -->
<!-- ![Spider morphology ML](figures/banner.png) -->

# Spider species classification from morphological characters

[![tests](https://github.com/Mimangsha123/spider-morphology-ml/actions/workflows/tests.yml/badge.svg)](https://github.com/Mimangsha123/spider-morphology-ml/actions/workflows/tests.yml)
![Code: MIT](https://img.shields.io/badge/code-MIT-blue)
![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey)

**[Try the interactive identification key →](https://angsumi.online/spider-morphology-ml/)**
Answer what you can see, in any order, and the 45 species are ranked as you go.

## Question

Can standard machine-learning classifiers assign spider specimens to one of 45 species
(Araneidae, Lycosidae, Salticidae, Thomisidae and others) from a matrix of
morphological characters: size measurements, carapace and abdomen shape and colour, eyes,
chelicerae, legs, spinnerets and female genitalia? Which characters carry the signal?

**Short answer.** Yes, on this dataset almost perfectly. Logistic regression, random forest
and an RBF SVM reach a macro-F1 of 1.000 in 5-fold stratified cross-validation, KNN 0.999 and
a tuned decision tree 0.991. Categorical characters alone reach 0.988–1.000. Size and
ratio measurements alone reach 0.957–0.994. Specimens of a species are very similar to each
other in this table (see [Data structure](#data-structure-and-what-it-means-for-the-scores)),
so these scores are an upper bound. Identifying specimens from new localities or scored by
other observers needs an independent test set.

## Data

*Morphological data measured by Mimangsha Dorshon Chakravarty (Mizoram University)* from physically examined specimens.
Released under [CC BY 4.0](data/LICENSE) with his agreement. Please credit him when reusing the data.

| File | What it is |
|---|---|
| `data/raw/master_sheet.xlsx` | **Master sheet, the only data source.** `Sheet1` has 1,721 specimen rows × 52 columns. Other sheets hold the identification-key material: `Species_Profiles`, `Split_Characters`, per-character key sheets and `Measurement_Sources` |
| `data/raw/website_questions.xlsx` | **Question table used by the web app**: 44 plain-language questions. Each question names a master-sheet column and each option is one of that column's states |
| `data/processed/spiders.csv` | Tidy table built from `Sheet1` by `src/prepare_data.py`: snake_case columns, whitespace cleaned, `specimen_id` kept for joins |
| `data/data_dictionary.csv` | One row per column: original header, abbreviation, unit, type, role, levels, missing values, and the share of species in which the column is constant |
| `data/raw/legacy/` | The workbook the original notebook used (v1, 1,721 rows × 38 columns), and a 45-row species-level summary table (v0). See [data/README.md](data/README.md) |

The processed table has 1,721 specimens of 45 species (25 to 66 per species).
Predictors are 20 numeric and 30 categorical characters. `specimen_id` is **excluded from the
predictors**: IDs run in species order (`S0001…`), so including them would leak the label.

### Data structure and what it means for the scores

All rows are physical measurements and scorings of individual specimens by the data collector.
The numbers below are computed by `src/data_diagnostics.py` (`results/data_diagnostics.json`)
and describe how much specimens vary within each species:

- **Many characters are fixed within species.** 14 of 50 predictors take a single value in
  every species, e.g. teeth counts, sternum shape and spinneret type. Those 14 alone already
  separate 24 of the 45 species.
- **Size varies little within species.** The median within-species coefficient of variation
  is 0.041 for body length and 0.028 for prosoma length, against 0.73–0.75 between species means.
- **Legacy v1 text matches the species-level table closely.** In 12 of 30 text characters,
  every v1 row has the same wording as the 45-row species table (v0). Other characters use
  varied wording for similar states, e.g. "Broadly oval", "Broadly ovate", "Broad oval".
- **Some summary sheets mark derived values.** `Prosoma_Shape_Key` has an
  "L/W range (simulated)" column, and `Sternum_Key` gives genus/family-level expert estimates
  as the basis for its species summaries. These summary sheets are not used as model inputs.

With little within-species variation, random k-fold splits place very similar specimens in
both training and test folds. The cross-validated scores therefore measure separability
within this collection. They are optimistic for specimens from other sites or observers.

## Workflow

```mermaid
flowchart LR
    A["master_sheet.xlsx<br/>Sheet1 · 1,721 × 52"] -->|prepare_data.py| B["spiders.csv<br/>+ data_dictionary.csv"]
    B -->|train_evaluate.py| C["5-fold stratified CV<br/>LR · KNN · DT · RF · SVM<br/>× 3 feature sets"]
    C --> D["results/metrics_*.csv<br/>per_species_f1.csv<br/>confusion_*.csv"]
    B -->|explain_shap.py| E["SHAP: RF + LR<br/>aggregated per character"]
    B -->|data_diagnostics.py| G["data_diagnostics.json"]
    L["legacy v1 workbook"] -->|reproduce_notebook.py| F["notebook_reproduction.csv"]
```

**Preprocessing.** Numeric characters: median imputation, then standardisation. Categorical
characters: most-frequent imputation, then one-hot encoding. Both are fitted inside each
training fold. **Models** keep the original notebook's hyperparameters: logistic
regression (`max_iter=3000`), KNN (k = 5), random forest (300 trees), RBF SVM, and a decision
tree tuned by grid search over depth × leaf size. The grid search runs inside each outer
training fold, so there is no tuning on test folds. **Evaluation**:
`StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` with out-of-fold predictions.
Metrics are accuracy, balanced accuracy, macro-F1, per-species F1 and confusion matrices.

## Results

All numbers come from `results/metrics_summary.csv`: mean ± SD over the 5 folds of the master sheet.

**All characters (50 predictors)**

| Model | Accuracy | Balanced accuracy | Macro-F1 |
|---|---|---|---|
| Logistic regression | 1.0000 ± 0.0000 | 1.0000 ± 0.0000 | 1.0000 ± 0.0000 |
| Random forest | 1.0000 ± 0.0000 | 1.0000 ± 0.0000 | 1.0000 ± 0.0000 |
| SVM (RBF) | 1.0000 ± 0.0000 | 1.0000 ± 0.0000 | 1.0000 ± 0.0000 |
| KNN (k = 5) | 0.9988 ± 0.0026 | 0.9985 ± 0.0033 | 0.9986 ± 0.0031 |
| Decision tree (tuned) | 0.9919 ± 0.0024 | 0.9913 ± 0.0021 | 0.9911 ± 0.0024 |

**Feature-set ablation (macro-F1)**

| Model | All | Categorical only (30) | Numeric only (20) |
|---|---|---|---|
| Logistic regression | 1.0000 | 0.9996 | 0.9608 |
| Random forest | 1.0000 | 0.9989 | 0.9935 |
| SVM (RBF) | 1.0000 | 0.9989 | 0.9565 |
| KNN (k = 5) | 0.9986 | 0.9915 | 0.9595 |
| Decision tree (tuned) | 0.9911 | 0.9878 | 0.9727 |

Out-of-fold per-species F1 is 1.0 for every species with logistic regression, random forest
and SVM. The lowest per-species F1 is 0.9487 (*Neoscona triangula*, decision tree). See
`results/per_species_f1.csv`.

<p align="center">
  <img src="figures/per_species_f1.png" width="48%" alt="Per-species out-of-fold F1 for five models">
  <img src="figures/confusion_decision_tree.png" width="48%" alt="Decision-tree out-of-fold confusion matrix">
</p>

**Which characters matter (SHAP).** Mean |SHAP| was computed on a stratified subsample of
5 specimens per species, summed over each character's one-hot columns, and averaged over
the 45 classes. For the random forest, the top characters are prosoma shape, chelicera shape,
sternum shape, copulatory opening position and spinneret type, several of them constant within
species. Logistic regression spreads weight more evenly. Its top character is relative chelicera length.
Full table: `results/shap_importance.csv`.

<p align="center"><img src="figures/shap_importance.png" width="60%" alt="Top 20 characters by SHAP importance"></p>

### Reproducing the original notebook

`src/reproduce_notebook.py` re-runs the notebook's protocol on the legacy v1 workbook:
range midpoints, a stratified 80/20 split with seed 42, and 5-fold out-of-fold
predictions on the training part. All 15 numbers match the notebook's saved outputs exactly.

| Model | Hold-out accuracy | Notebook | OOF macro-F1 (train) | Notebook |
|---|---|---|---|---|
| Logistic regression | 0.9884 | 0.9884 | 0.9630 | 0.9630 |
| Random forest | 0.9884 | 0.9884 | 0.9835 | 0.9835 |
| Decision tree (tuned) | 0.9826 | 0.9826 | 0.9884 | 0.9884 |
| SVM (RBF) | 0.9536 | 0.9536 | 0.9281 | 0.9281 |
| KNN (k = 5) | 0.8145 | 0.8145 | 0.8207 | 0.8207 |

Differences between the notebook and this repository:

1. **Data version.** The notebook used legacy v1, with 38 columns, free-text paraphrases
   (up to 672 levels per character) and size given as range strings. The headline results here
   use the master sheet: 52 columns, numeric measurements, plus leg, sternum and
   ratio characters. Four species names differ in spelling or whitespace between the two
   versions, e.g. " Hasarius adonsoni" vs "Hasarius adansoni".
2. **Protocol.** The notebook reports a single 80/20 hold-out (345 test specimens). Here,
   5-fold CV covers all 1,721 specimens, and decision-tree tuning is nested inside each
   training fold.
3. **Leakage check on v1.** A random forest given only the three range-midpoint size columns
   reaches 0.8435 hold-out accuracy. Sub-ranges sit inside each species' literature range,
   so size alone already encodes much of the species label.

The notebook is stored as code only. Its figures came from legacy v1 and the hold-out protocol,
so they are not comparable with the tables above; re-run it in Colab to see them.

## Interactive identification key

`docs/` holds a static web app served by GitHub Pages, with no build step and no server.
It is a multi-entry key: you answer any of 44 questions, in any order, and species are
ranked by the share of your answers they match. There are 30 multiple-choice questions:
17 basic and 13 expert. There are also 14 measurement questions (9 basic, 5 expert).
A "Suggest a question" button picks the unanswered question that best splits the
species still in the running.
Every question except Q29 (leg order) has a picture guide: a labelled plate of the character and its
options, shown inside the question card and in a full-screen viewer with zoom.
`src/build_guides.py` (`make guides`) turns the source PNGs in `Pic web/` into the web-sized
WebP files in `docs/guide/` (86 MB down to 11 MB).

- Questions and answer options come from `data/raw/website_questions.xlsx` (sheet `Sheet1`).
  Every option is a state of the master-sheet column the question names, and the species
  count of every option reproduces the sheet's own "Species that can show it"
  (`tests/test_question_sheet.py`). An option's "Range / rule" (Q16, Q27) is shown under it.
- Each species' possible answers come from `Species_Profiles` where the question's data
  column lives there, otherwise from the per-specimen values in `Sheet1`. A species can
  show more than one state for a character.
- A measurement counts as a match inside the species' range, and as half a match within 15%
  outside it.
- `src/build_key.py` regenerates `docs/key-data.json`, and a test checks the committed copy is current.

To run locally: `python -m http.server --directory docs`, then open http://localhost:8000.

### As an Android app

`android/` wraps the same `docs/index.html` in a WebView: one Activity, one dependency
(`androidx.webkit`), **no permissions at all**, and the questions, species data and trained models
bundled in the APK, so the app is fully offline. `make apk` syncs `docs/` into the app's assets and
assembles a 12 MB debug APK (AGP 9.5.3, Gradle 9.9.3, JDK 17, platform 36, `minSdk 26`). The
Android SDK is not shipped here — see [android/README.md](android/README.md) for the toolchain and
for signing a release build.

## Reproduce

```bash
git clone https://github.com/Mimangsha123/spider-morphology-ml.git
cd spider-morphology-ml
micromamba create -f environment.yml      # or: conda env create -f environment.yml
micromamba activate spider-morphology-ml
make all     # prepare_data → train_evaluate → reproduce_notebook → explain_shap → data_diagnostics → build_key
make test    # unit tests + a small end-to-end smoke test
```

The full run takes about a minute on a laptop CPU. Seeds are fixed at 42. Results in
`results/` were produced with Python 3.11, scikit-learn 1.5.2, pandas 2.2.3, numpy 1.26.4 and
shap 0.46.0 on Linux x86_64. CI rebuilds `spiders.csv`, checks it is byte-identical to the
committed copy, runs the tests and runs the evaluation on a 6-per-species sample.

## Repository layout

```
data/        raw/ (master_sheet.xlsx, website_questions.xlsx, legacy/), processed/spiders.csv, data_dictionary.csv, LICENSE (CC BY 4.0)
src/         prepare_data.py, models.py, train_evaluate.py, explain_shap.py,
             reproduce_notebook.py, data_diagnostics.py, build_key.py,
             build_ml_models.py, build_guides.py, sync_android_assets.py
notebooks/   original Colab notebook, code only
results/     metrics CSV/JSON, confusion matrices, SHAP table, diagnostics
figures/     figures produced by src/
docs/        interactive identification key (GitHub Pages): index.html, key-data.json, ml-models.json
android/     the same key as an offline Android app (minimal WebView)
tests/       pytest unit tests and smoke test
```

## Limitations

- **Low within-species variation** (see above). Random k-fold splits put very similar
  specimens in train and test, so scores are an upper bound. A stronger test of
  generalisation needs independently collected specimens, e.g. other localities, other
  observers, or damaged and juvenile material.
- **Single observer.** All characters were scored by one person. Observer-to-observer
  differences in reading qualitative characters are not represented.
- **Mostly female characters.** Epigyne and spermatheca characters assume adult females.
  Males and juveniles cannot be scored for them.
- **Closed set.** Classifiers can only return one of the 45 trained species. They have
  no "unknown species" option.
- **High-cardinality text.** Some categorical columns are compound free-text descriptions
  (up to 995 distinct strings). One-hot encoding treats near-identical strings as unrelated
  levels. The `Split_Characters` sheet and the identification-key sheets break these into
  atomic states, which would be a better encoding for future work.
- **SHAP subsample.** SHAP was computed on 225 specimens and only for RF and LR. KNN and SVM
  need KernelExplainer, which was not rerun here.

## Citation

See [`CITATION.cff`](CITATION.cff). Please cite the data as collected by Mimangsha Dorshon Chakravarty (Mizoram University) and the code as below.

## License

Code: [MIT](LICENSE). Data in `data/`: [CC BY 4.0](data/LICENSE), credit Mimangsha Dorshon Chakravarty.
