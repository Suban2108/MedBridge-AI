## MedBridge AI (Frontend + Backend)

This project has a React frontend and a Flask backend (Python) that provides multiple medical/healthcare-related AI features.

## Prerequisites

- Windows with PowerShell
- Node.js (for the frontend)
- Python 3.10+ (for the backend)
- (Optional) GPU support is used automatically by PyTorch if available

## Folder Structure

### The Folders `(Models, data)` are not present in this github repo because of large size and it is important to have it in `Backend/` folder
#### Download those folder by clicking on this drive link : 
https://drive.google.com/drive/folders/1Wuc0zzi-vEChhskf1gA3xritz1UkRa5R?usp=sharing

```text
MedBridge_Ai_project/
  Backend/
    app.py
    try.py
    features/
      symptom_chatbot_api.py
      disease_recommendation_api.py
    data/
      dataset.csv
      symptom_Description.csv
      symptom_precaution.csv
      Symptom-severity.csv
      recommendation/
        Training.csv
        description.csv
        medications.csv
        diets.csv
        workout_df.csv
        precautions_df.csv
    models/
      class_labels.json
      (model weights loaded by app.py, see below)
    uploads/            (created automatically at runtime)
    requirements.txt

  medbridge-ai/
    src/
      components/      (UI + API calls)
      App.jsx
      main.jsx
      index.css
    package.json       (Vite + React dependencies)
    vite.config.js
```

## Start the Backend (Flask)

1. Open PowerShell in the `Backend/` folder:
   - `cd Backend`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Ensure the required model files exist in `Backend/models/` (see next section).
4. Run the server:
   - `python app.py`

The backend starts on: `http://localhost:8000`

Notes:
- `Backend/app.py` uses relative paths like `uploads/` and `data/`, so run it from inside the `Backend/` directory.

## Start the Frontend (React + Vite)

1. Open PowerShell in the `medbridge-ai/` folder:
   - `cd medbridge-ai`
2. Install dependencies:
   - `npm install`
3. Start the dev server:
   - `npm run dev`

The frontend calls the backend at `http://localhost:8000/api/v1/...` (hardcoded in components).

## Features, Models, and Tech Stack

### 1) Eye Disease Detection (Image Upload)
- Feature: Eye image classification (External vs Retinal mode)
- API: `POST /api/v1/eye-detection/predict`
- Input: `multipart/form-data`
  - `image` (required)
  - `mode` = `external` or `retinal` (required)
- Model files (expected in `Backend/models/`):
  - `eye_external_model.pth` (PyTorch + timm/efficientnet)
  - `eye_retinal_model.pth` (PyTorch + timm/efficientnet)
- Tech stack:
  - Flask + PyTorch + timm + torchvision (plus PIL for image handling)

### 2) Skin Disease Detection (Image Upload)
- Feature: Skin image classification
- API: `POST /api/v1/skin-detection/predict`
- Input: `multipart/form-data` with `image`
- Model files (expected in `Backend/models/`):
  - `skin_disease_model.keras` (TensorFlow/Keras)
  - `class_labels.json` (maps predicted index -> label)
- Tech stack:
  - Flask + TensorFlow/Keras (+ PIL)

### 3) Chest X-Ray Detection (Image Upload)
- Feature: Chest X-Ray classification (COVID-related classes)
- API: `POST /api/v1/xray-detection/predict`
- Input: `multipart/form-data` with `image`
- Model files (expected in `Backend/models/`):
  - `Best_COVID-19_Model.keras` (TensorFlow/Keras)
- Tech stack:
  - Flask + TensorFlow/Keras

### 4) Symptom Prediction Chatbot (Dataset-based)
- Feature: Predict likely disease based on user-provided symptoms (and a chat-like flow)
- APIs (dataset-based logic):
  - `POST /api/v1/symptom-chatbot/predict`
  - `POST /api/v1/symptom-chatbot/chat`
  - `POST /api/v1/symptom-chatbot/reset`
- Data used:
  - `Backend/data/dataset.csv`
  - `Backend/data/symptom_Description.csv`
  - `Backend/data/symptom_precaution.csv`
  - `Backend/data/Symptom-severity.csv`
- Tech stack:
  - Flask + pandas + Python heuristics (fuzzy matching utilities)

### 5) Disease Recommendation (Dataset-based)
- Feature: Recommends disease using symptoms (and returns extra fields like precautions/medications)
- API: `POST /api/v1/disease-recommendation/predict`
- Data used:
  - `Backend/data/recommendation/*.csv` (under `Backend/data/recommendation/`)
- Tech stack:
  - Flask + pandas + Python heuristics

#### Random Forest evaluation

The Random Forest in `Backend/features/ml_models.py` was evaluated on
`Backend/data/recommendation/Training.csv` using five 5-fold stratified
cross-validation runs. Each seed controls both fold shuffling and forest
construction. The CSV has 4,920 rows but only 304 distinct symptom profile/
label pairs. Exact duplicate pairs were reduced to one example before
splitting, preventing copies of the same profile from appearing in both
training and validation folds. Scores below are therefore for 304 distinct
profiles, not 4,920 independent cases.

| Seed | Accuracy |
|---:|---:|
| 42 | 100.00% (304/304) |
| 123 | 100.00% (304/304) |
| 2024 | 100.00% (304/304) |
| 7 | 100.00% (304/304) |
| 21 | 100.00% (304/304) |

| Metric | Mean ± sample SD |
|---|---:|
| Accuracy | 100.00% ± 0.00% |
| Macro precision | 100.00% ± 0.00% |
| Macro recall | 100.00% ± 0.00% |
| Macro F1-score | 100.00% ± 0.00% |
| Weighted precision | 100.00% ± 0.00% |
| Weighted recall | 100.00% ± 0.00% |
| Weighted F1-score | 100.00% ± 0.00% |

All metrics were 100.00% in each run. These repeated seeds assess variation
from random fold assignment and forest construction on this dataset; they are
not an independent test set or an estimate of real-world/clinical accuracy.

Per-class precision, recall, and F1-score are all 100.00%:

| Class | Support | Precision | Recall | F1-score |
|---|---:|---:|---:|---:|
| (vertigo) Paroymsal Positional Vertigo | 7 | 100.00% | 100.00% | 100.00% |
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

The table below is the complete 41 x 41 confusion matrix from the evaluation.
Rows are the true classes; columns are the predicted classes. The class key
maps each code to its disease label. A zero means no samples for that
true/predicted-class pair.

| True \ Predicted | C01 | C02 | C03 | C04 | C05 | C06 | C07 | C08 | C09 | C10 | C11 | C12 | C13 | C14 | C15 | C16 | C17 | C18 | C19 | C20 | C21 | C22 | C23 | C24 | C25 | C26 | C27 | C28 | C29 | C30 | C31 | C32 | C33 | C34 | C35 | C36 | C37 | C38 | C39 | C40 | C41 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| C01 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C02 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C03 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C04 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C05 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C06 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C07 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C08 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C09 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C17 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C21 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C22 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C23 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C24 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C26 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C28 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C29 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C30 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C31 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C33 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C34 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| C35 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| C36 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 | 0 | 0 | 0 |
| C37 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 |
| C38 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 0 | 0 | 0 |
| C39 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 0 | 0 |
| C40 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| C41 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 9 |

Class key:

| Code | Disease class |
|---|---|
| C01 | (vertigo) Paroymsal Positional Vertigo |
| C02 | AIDS |
| C03 | Acne |
| C04 | Alcoholic hepatitis |
| C05 | Allergy |
| C06 | Arthritis |
| C07 | Bronchial Asthma |
| C08 | Cervical spondylosis |
| C09 | Chicken pox |
| C10 | Chronic cholestasis |
| C11 | Common Cold |
| C12 | Dengue |
| C13 | Diabetes |
| C14 | Dimorphic hemmorhoids(piles) |
| C15 | Drug Reaction |
| C16 | Fungal infection |
| C17 | GERD |
| C18 | Gastroenteritis |
| C19 | Heart attack |
| C20 | Hepatitis B |
| C21 | Hepatitis C |
| C22 | Hepatitis D |
| C23 | Hepatitis E |
| C24 | Hypertension |
| C25 | Hyperthyroidism |
| C26 | Hypoglycemia |
| C27 | Hypothyroidism |
| C28 | Impetigo |
| C29 | Jaundice |
| C30 | Malaria |
| C31 | Migraine |
| C32 | Osteoarthristis |
| C33 | Paralysis (brain hemorrhage) |
| C34 | Peptic ulcer diseae |
| C35 | Pneumonia |
| C36 | Psoriasis |
| C37 | Tuberculosis |
| C38 | Typhoid |
| C39 | Urinary tract infection |
| C40 | Varicose veins |
| C41 | hepatitis A |

These are measurements on this dataset only, not a measure of real-world
clinical accuracy. The dataset is small in distinct symptom profiles and may
not represent real patients or unseen conditions.

### 6) Preventive Healthcare Advice (Search + Detail)
- Feature: Search diseases by name, then view symptoms/precautions/severity
- APIs:
  - `GET /api/v1/preventive-advice/search?query=...`
  - `GET /api/v1/preventive-advice/disease?name=...`
  - `GET /api/v1/preventive-advice/all`
- Data used:
  - Same symptom dataset group from `Backend/data/`:
    - `dataset.csv`, `symptom_Description.csv`, `symptom_precaution.csv`, `Symptom-severity.csv`
- Tech stack:
  - Flask + pandas + Python heuristics + difflib fuzzy matching
