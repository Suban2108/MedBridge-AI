# Symptom-Based Random Forest: Evaluation Guide

## What this report covers

The repository contains two different symptom classifiers:

1. The **Random Forest** in [`Backend/features/ml_models.py`](Backend/features/ml_models.py) is used by the disease-recommendation feature and reads `Backend/data/recommendation/Training.csv`.
2. The symptom chatbot classifier in the same file is **Multinomial Naive Bayes**. It reads `Backend/data/dataset.csv`.

The results in this report are specifically for the Random Forest. The source code repository is [github.com/Suban2108/MedBridge-AI](https://github.com/Suban2108/MedBridge-AI). Per the project's README, the data directory is not included in the GitHub repository; it links to a [Google Drive folder](https://drive.google.com/drive/folders/1Wuc0zzi-vEChhskf1gA3xritz1UkRa5R?usp=sharing) for the required data/models. Reproducing these numbers requires placing `Training.csv` at `Backend/data/recommendation/Training.csv`.

## Walkthrough: what was evaluated

The Random Forest implementation is fitted on import using the full recommendation CSV. The evaluation reported here is a reproducible **five-run, 5-fold stratified cross-validation** of that model configuration:

1. Read `Training.csv`; use all columns other than `prognosis` as symptom features and `prognosis` as the disease label.
2. Fill missing feature values with `0`, cast the feature matrix to integers, and convert labels to strings with surrounding whitespace removed.
3. There are 4,920 source rows, 132 symptom features, and 41 classes. The source has repeated rows: after removing exact duplicate feature-vector/label pairs, 304 distinct profiles remain.
4. Deduplicate before splitting. This prevents identical copies of the same labeled profile from occurring in both the training and validation portions of a fold.
5. Repeat five-fold stratified cross-validation for seeds `42`, `123`, `2024`, `7`, and `21`. For each run, the seed controls both fold shuffling and Random Forest construction; each profile is predicted once by a model fitted on the other four folds.
6. Compute accuracy and macro/weighted precision, recall, and F1 from each run's out-of-fold predictions, then report the mean and sample standard deviation across the five runs.

Approximate fold sizes are 243-244 training profiles and 60-61 validation profiles. There is **no separate final test set** in this experiment.

### Results on the repository dataset

| Metric | Mean ± sample SD across seeds |
|---|---:|
| Accuracy | 100.00% ± 0.00% |
| Macro precision | 100.00% ± 0.00% |
| Macro recall | 100.00% ± 0.00% |
| Macro F1-score | 100.00% ± 0.00% |
| Weighted precision | 100.00% ± 0.00% |
| Weighted recall | 100.00% ± 0.00% |
| Weighted F1-score | 100.00% ± 0.00% |

| Seed (folds and forest) | Accuracy |
|---:|---:|
| 42 | 100.00% (304/304) |
| 123 | 100.00% (304/304) |
| 2024 | 100.00% (304/304) |
| 7 | 100.00% (304/304) |
| 21 | 100.00% (304/304) |

The standard deviation is the sample SD (`ddof=1`). All five runs also produced 100.00% macro and weighted precision, recall, and F1. This repeated-CV result measures sensitivity to the selected random seeds on the same small dataset; it is not an independent test-set or clinical accuracy estimate.

| Class (label as evaluated) | Support | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| (vertigo) Paroymsal  Positional Vertigo | 7 | 100.00% | 100.00% | 100.00% |
| AIDS | 5 | 100.00% | 100.00% | 100.00% |
| Acne | 5 | 100.00% | 100.00% | 100.00% |
| Alcoholic hepatitis | 8 | 100.00% | 100.00% | 100.00% |
| Allergy | 5 | 100.00% | 100.00% | 100.00% |
| Arthritis | 6 | 100.00% | 100.00% | 100.00% |
| Bronchial Asthma | 7 | 100.00% | 100.00% | 100.00% |
| Cervical spondylosis | 6 | 100.00% | 100.00% | 100.00% |
| Chicken pox | 10 | 100.00% | 100.00% | 100.00% |
| Chronic cholestasis | 8 | 100.00% | 100.00% | 100.00% |
| Common Cold | 9 | 100.00% | 100.00% | 100.00% |
| Dengue | 10 | 100.00% | 100.00% | 100.00% |
| Diabetes | 9 | 100.00% | 100.00% | 100.00% |
| Dimorphic hemmorhoids(piles) | 6 | 100.00% | 100.00% | 100.00% |
| Drug Reaction | 6 | 100.00% | 100.00% | 100.00% |
| Fungal infection | 5 | 100.00% | 100.00% | 100.00% |
| GERD | 7 | 100.00% | 100.00% | 100.00% |
| Gastroenteritis | 5 | 100.00% | 100.00% | 100.00% |
| Heart attack | 5 | 100.00% | 100.00% | 100.00% |
| Hepatitis B | 9 | 100.00% | 100.00% | 100.00% |
| Hepatitis C | 7 | 100.00% | 100.00% | 100.00% |
| Hepatitis D | 10 | 100.00% | 100.00% | 100.00% |
| Hepatitis E | 9 | 100.00% | 100.00% | 100.00% |
| Hypertension | 6 | 100.00% | 100.00% | 100.00% |
| Hyperthyroidism | 9 | 100.00% | 100.00% | 100.00% |
| Hypoglycemia | 9 | 100.00% | 100.00% | 100.00% |
| Hypothyroidism | 8 | 100.00% | 100.00% | 100.00% |
| Impetigo | 6 | 100.00% | 100.00% | 100.00% |
| Jaundice | 9 | 100.00% | 100.00% | 100.00% |
| Malaria | 8 | 100.00% | 100.00% | 100.00% |
| Migraine | 10 | 100.00% | 100.00% | 100.00% |
| Osteoarthristis | 7 | 100.00% | 100.00% | 100.00% |
| Paralysis (brain hemorrhage) | 5 | 100.00% | 100.00% | 100.00% |
| Peptic ulcer diseae | 7 | 100.00% | 100.00% | 100.00% |
| Pneumonia | 9 | 100.00% | 100.00% | 100.00% |
| Psoriasis | 7 | 100.00% | 100.00% | 100.00% |
| Tuberculosis | 9 | 100.00% | 100.00% | 100.00% |
| Typhoid | 9 | 100.00% | 100.00% | 100.00% |
| Urinary tract infection | 5 | 100.00% | 100.00% | 100.00% |
| Varicose veins | 8 | 100.00% | 100.00% | 100.00% |
| hepatitis A | 9 | 100.00% | 100.00% | 100.00% |

### Complete confusion matrix

Rows are actual classes and columns are predicted classes. Use this exact class order for both axes:

```text
(vertigo) Paroymsal  Positional Vertigo, AIDS, Acne, Alcoholic hepatitis,
Allergy, Arthritis, Bronchial Asthma, Cervical spondylosis, Chicken pox,
Chronic cholestasis, Common Cold, Dengue, Diabetes,
Dimorphic hemmorhoids(piles), Drug Reaction, Fungal infection, GERD,
Gastroenteritis, Heart attack, Hepatitis B, Hepatitis C, Hepatitis D,
Hepatitis E, Hypertension, Hyperthyroidism, Hypoglycemia, Hypothyroidism,
Impetigo, Jaundice, Malaria, Migraine, Osteoarthristis,
Paralysis (brain hemorrhage), Peptic ulcer diseae, Pneumonia, Psoriasis,
Tuberculosis, Typhoid, Urinary tract infection, Varicose veins, hepatitis A
```

The complete 41-by-41 matrix is specified by

```text
C[i, j] = diagonal[i] if i == j, otherwise 0
diagonal = [7, 5, 5, 8, 5, 6, 7, 6, 10, 8, 9, 10, 9, 6, 6, 5, 7, 5, 5,
            9, 7, 10, 9, 6, 9, 9, 8, 6, 9, 8, 10, 7, 5, 7, 9, 7, 9, 9,
            5, 8, 9]
```

Thus every off-diagonal cell is zero. This compact diagonal definition gives every cell of the matrix without printing 1,681 mostly-zero entries.

## Hyperparameters and learning criterion

The settings below match the constructor in `Backend/features/ml_models.py`. Unspecified parameters use scikit-learn defaults for the recorded environment.

| Parameter | Value | Meaning |
|---|---:|---|
| `n_estimators` | 250 | Number of decision trees |
| `criterion` | `gini` | Split-quality measure (scikit-learn default) |
| `max_depth` | 24 | Maximum depth per tree |
| `min_samples_split` | 5 | Minimum samples required to split a node |
| `min_samples_leaf` | 2 | Minimum samples in a leaf |
| `max_features` | `sqrt` | Features considered at each split |
| `class_weight` | `balanced` | Inverse-frequency class weighting |
| `bootstrap` | `True` | Bootstrap sample for each tree (default) |
| `random_state` | 42 | Application model seed; the evaluation varied this with each listed seed |
| `n_jobs` | -1 | Use available CPU workers |
| `max_leaf_nodes` | `None` | No explicit leaf-count cap (default) |
| `max_samples` | `None` | Use the full bootstrap sample size (default) |
| `oob_score` | `False` | Out-of-bag score not enabled (default) |
| `min_impurity_decrease` | 0.0 | No additional split-threshold restriction (default) |
| `ccp_alpha` | 0.0 | Cost-complexity pruning disabled (default) |

### Loss and optimizer clarification

A Random Forest does not train with gradient descent, a neural-network loss, or an optimizer such as SGD or Adam. Its trees choose splits using Gini impurity. For node \(t\), with class proportion \(p_{k|t}\):

\[
G(t) = 1 - \sum_{k=1}^{K} p_{k|t}^{2}.
\]

For a candidate split into left and right child nodes:

\[
\Delta G = G(t) -
\frac{N_L}{N_t}G(t_L) -
\frac{N_R}{N_t}G(t_R),
\]

where \(N_t\) is the parent sample count and \(N_L, N_R\) are the child counts. The tree selects a split that maximizes impurity reduction among its sampled candidate features, subject to the configured tree constraints. The forest prediction aggregates the trees; `predict_proba` averages their class probabilities. The API's displayed confidence is a separate symptom-coverage/margin heuristic and is **not** a calibrated probability or evaluation accuracy.

## Data preprocessing

### Training and evaluation data

- **File:** `Backend/data/recommendation/Training.csv`
- **Target:** `prognosis`
- **Features:** the remaining 132 columns, which are symptom indicators in the supplied CSV.
- **Missing feature values:** replaced by `0`.
- **Feature types:** cast to integers.
- **Target labels:** converted to strings and trimmed with `.str.strip()`. This removes trailing spaces from labels such as `Diabetes ` and `Hypertension `; source spelling is otherwise retained.
- **Evaluation deduplication:** exact duplicate rows across all 132 features plus the target are collapsed before cross-validation. This produces 304 unique profile/label pairs. It is done for evaluation only; the application loader fits on all 4,920 original rows.
- **Cross-validation:** stratified five-fold CV, shuffled; the five evaluation seeds control both the fold split and forest construction. Every deduplicated profile appears once in a validation fold per run.

### Runtime symptom input mapping

At prediction time the implementation lowercases and trims symptom names, replaces runs of non-word characters/underscores with spaces, and trims again. It normalizes the training feature names the same way. The request becomes a binary vector over the model's 132 known feature names: `1` when a normalized feature is present, otherwise `0`. Unknown symptoms do not match a feature and are effectively ignored. The vector is then sent to the fitted Random Forest. If no known symptom matches, the prediction helper returns no prediction.

## Algorithm pseudocode

```text
TRAIN AND EVALUATE
  read recommendation CSV
  X <- all columns except "prognosis"
  y <- trimmed string values from "prognosis"
  replace missing X values with 0; cast X to integers
  remove exact duplicate (X row, y) pairs for evaluation only
  create 5 shuffled stratified folds using seed 42
  for each fold:
    fit configured Random Forest on the other four folds
    predict labels for the held-out fold
  combine held-out predictions
  compute accuracy, per-class precision/recall/F1, and confusion matrix

APPLICATION INFERENCE
  at application load:
    read full recommendation CSV and apply X/y preprocessing
    fit configured Random Forest on all source rows
    normalize and store the 132 feature names
  for a request:
    normalize each supplied symptom name
    set each known feature to 1 if present, otherwise 0
    if the vector contains no known symptoms: return no prediction
    call Random Forest predict_proba on the vector
    rank disease classes by probability and return the top candidates
    calculate the API's separate heuristic confidence fields
```

## Reproduction guide

Run this from the repository root, using an environment with the listed packages installed and the separately obtained CSV at the expected path. The code below reproduces the reported evaluation; it does not modify the application or its training data.

```bash
python3 -m pip install numpy==2.4.4 pandas==3.1.1 scikit-learn==1.9.1
cd Backend
python3 - <<'PY'
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from sklearn.model_selection import StratifiedKFold, cross_val_predict

seeds = [42, 123, 2024, 7, 21]
df = pd.read_csv("data/recommendation/Training.csv")
X = df.drop(columns="prognosis").fillna(0).astype(int)
y = df["prognosis"].astype(str).str.strip()

# Deduplicate exact labeled profiles before splitting to prevent profile leakage.
profiles = X.copy()
profiles["__target__"] = y.to_numpy()
profiles = profiles.drop_duplicates().reset_index(drop=True)
y_eval = profiles.pop("__target__")
X_eval = profiles

for seed in seeds:
    model = RandomForestClassifier(
        n_estimators=250,
        max_depth=24,
        min_samples_split=5,
        min_samples_leaf=2,
        max_features="sqrt",
        class_weight="balanced",
        random_state=seed,
        n_jobs=-1,
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    pred = cross_val_predict(model, X_eval, y_eval, cv=cv, n_jobs=1)
    macro = precision_recall_fscore_support(
        y_eval, pred, average="macro", zero_division=0
    )
    weighted = precision_recall_fscore_support(
        y_eval, pred, average="weighted", zero_division=0
    )
    print(
        f"seed={seed} accuracy={accuracy_score(y_eval, pred):.4%} "
        f"macro(P/R/F1)={macro[0]:.4%}/{macro[1]:.4%}/{macro[2]:.4%} "
        f"weighted(P/R/F1)={weighted[0]:.4%}/{weighted[1]:.4%}/{weighted[2]:.4%}"
    )
PY
```

### Recorded evaluation environment

This identifies the machine used to reproduce the metrics in this report; it does **not** establish which machine was used for the original model development.

| Component | Recorded environment |
|---|---|
| Hardware | Apple M1 CPU, 8 GB RAM, arm64 MacBook Air environment |
| GPU | No NVIDIA GPU/VRAM; this Random Forest evaluation ran on CPU |
| Operating system | macOS 27.0.1, arm64 |
| Python | 3.14.4 |
| NumPy | 2.4.4 |
| pandas | 3.1.1 |
| scikit-learn | 1.9.1 |

For a paper, report the environment actually used for the final experiment. If the experiment is rerun on another machine or with different package versions, update this table from that run.

## Error cases and the reported 90.90% result

There were **no misclassified profiles** in the reproduced five-fold evaluation, so there are no failed out-of-fold samples from this run to illustrate. This does not show that the classifier has no errors on new data.

The 90.90% new-data result was reported by the project owner, but the external examples, true labels, predicted labels, denominator, and scoring procedure were not available in the repository during this analysis. It is therefore not independently verified here. If it was calculated on 11 examples, 90.90% would correspond to 10 correct and 1 incorrect prediction; the denominator must be confirmed before stating that interpretation.

To complete a genuine error-case analysis, retain an external test table with at least:

| Required field | Contents |
|---|---|
| Sample ID | Non-identifying ID, not a patient name |
| True class | Reference label established independently of the model |
| Predicted class | Random Forest output |
| Input symptoms | The exact anonymized feature vector sent to the model |
| Notes | Missing, unknown, or ambiguously mapped symptoms, if applicable |

Then report every incorrect row and inspect likely causes such as an unseen symptom combination, overlapping symptom profiles between diseases, label/data quality, unknown symptoms being ignored, or a mismatch between the evaluation mapping and runtime preprocessing. These are hypotheses until supported by the actual failed examples. Do not include personally identifying or clinical record details in a public manuscript.

## Modality interaction and diagnostic accuracy

This Random Forest is a **single-modality symptom-feature model**. It does not consume image, audio, or other modality embeddings, and the current implementation does not fuse its output with the eye, skin, or X-ray models. Consequently, a lack of *interaction between modalities* does not describe an internal defect in this Random Forest; there are no modalities interacting inside it.

At the overall product level, separate models that do not exchange information cannot use complementary evidence. For example, an imaging result cannot confirm, reject, or contextualize a symptom-only prediction in the current Random Forest path. This may limit system-level diagnostic performance in cases where a second modality would be informative. That impact is a plausible limitation, **not a measured effect in the reported symptom-only experiment**.

Possible future work, requiring new data and validation, includes:

- evaluate calibrated late fusion of symptom and imaging/audio model outputs;
- use explicit missing-modality handling and abstain/escalate behavior;
- compare symptom-only, each other modality alone, and fused models on the same independent cases;
- perform external, patient-independent validation and report uncertainty/calibration as well as classification metrics;
- have qualified clinicians review intended use and error costs before any clinical deployment.

## Figures and line-graph checklist

No manuscript line-graph files or figure captions were provided for this review, so their current legends and axes cannot be verified. For each graph, ensure:

- every line has a distinct, descriptive legend entry, with no unexplained abbreviations;
- x- and y-axes are labeled with the measured quantity and units;
- tick labels, legends, and annotations remain legible at manuscript column width;
- color and line styles remain distinguishable in grayscale and for common color-vision deficiencies;
- the caption states the dataset/split and summarizes what the plotted result represents.

Use the same evaluation split and metric definitions as the accompanying tables.

## What is verified, and what is not

### Verified from the code/data and reproduced run

- The Random Forest implementation, constructor parameters, input mapping, and CSV path.
- The repository CSV dimensions (4,920 rows, 132 features, 41 labels).
- The deduplicated evaluation size (304 unique feature-vector/label pairs).
- The five seeded five-fold stratified cross-validation runs and resulting 100% mean metrics (0% sample SD) on those 304 profiles.
- The complete diagonal confusion matrix, class supports, and local hardware/software environment used for reproduction.

### Not established by this evaluation

- Performance on independent patients, external datasets, or real-world clinical data.
- The reported 90.90% result or the identity/cause of its misclassified example(s).
- The hardware/software used in the original model development before this reproduced run.
- The legibility or correctness of manuscript line graphs not supplied for review.
- Any accuracy improvement from multimodal fusion; no such comparison was run.

## Objective conclusion for a manuscript

**Verified result:** Across five seeded five-fold stratified cross-validation runs after exact duplicate profile/label pairs were removed, the configured Random Forest achieved 100.00% mean accuracy (sample SD 0.00%) and 100.00% mean macro and weighted precision, recall, and F1-score (sample SD 0.00%) on 304 profiles from the repository recommendation dataset. All five seeds produced 304/304 correct predictions.

**Limitations and assumptions:** These repeated runs vary the fold assignment and forest randomness, but reuse the same small, structured dataset with only 304 distinct profiles; they are not independent test sets. The result must not be presented as 100% real-world or clinical accuracy. The separate 90.90% result and its errors require the external labeled test samples and a documented evaluation protocol before they can be independently reported. Any benefit from adding or fusing other modalities remains future work until evaluated.

## Checklist against the requested manuscript items

| Request | Status |
|---|---|
| Complete confusion matrix and per-class precision, recall, F1 | Included above for the reproduced CV result |
| Hardware/software | Included for the reproduced run; original-development environment must be confirmed if different |
| Code link/reproduction guide | Repository URL and executable reproduction snippet included; dataset must be obtained separately, and no license file was found in the inspected workspace |
| Hyperparameters, preprocessing, loss/optimizer | Included; Random Forest has no gradient optimizer or neural-network loss |
| Algorithm/data flow | Described in the walkthrough and preprocessing sections; model invocation is mapped to the source |
| Modalities and future improvements | Discussed; no fusion benefit is claimed as a measured result |
| Verified results vs assumptions | Separated explicitly |
| Error-case analysis | CV has no errors; specific external error analysis awaits anonymized test cases and labels |
| Line graphs | Checklist provided; actual manuscript figures were not available to inspect |
