# Cosmetic Shade Intelligence

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?logo=fastapi&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=nextdotjs)
![TypeScript](https://img.shields.io/badge/TypeScript-frontend-3178C6?logo=typescript&logoColor=white)
![scikit--learn](https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?logo=scikitlearn&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-data-150458?logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-computation-013243?logo=numpy&logoColor=white)

Cosmetic Shade Intelligence is an academic prototype for exploring cosmetic shade matching from manually supplied red, green, and blue (RGB) values. It combines a skin-tone classifier, a regression model for a historical matching-system score, and a lookup of similar historical shade records.

> **Scope:** This project reproduces patterns in an existing dataset. It does not determine a medically or scientifically verified skin tone, guarantee a commercial foundation match, or establish a probability of a successful purchase.

## Visual preview

No genuine application screenshots are currently included. To add them, capture the home page, RGB input form, and results page, save the images under `docs/assets/`, and replace this note with the corresponding relative image links. No screenshots or prediction results have been fabricated.

The architecture diagram below provides a source-verified overview in the meantime.

## Table of contents

- [Problem and objectives](#problem-and-objectives)
- [Project status and features](#project-status-and-features)
- [Technology stack](#technology-stack)
- [Architecture](#architecture)
- [Machine-learning workflow](#machine-learning-workflow)
- [Dataset](#dataset)
- [Repository structure](#repository-structure)
- [Prerequisites](#prerequisites)
- [Installation and setup](#installation-and-setup)
- [Environment variables](#environment-variables)
- [Run locally](#run-locally)
- [API reference](#api-reference)
- [Use the application](#use-the-application)
- [Model artifacts](#model-artifacts)
- [Evaluation and results](#evaluation-and-results)
- [Limitations](#limitations)
- [Troubleshooting](#troubleshooting)
- [Future work](#future-work)
- [Contributing](#contributing)
- [License and academic notice](#license-and-academic-notice)
- [Contact and project information](#contact-and-project-information)

## Problem and objectives

Choosing a cosmetic shade online is difficult because a shopper cannot directly compare a product with their skin under consistent lighting. This prototype accepts RGB values already measured or selected by the user, then applies tabular machine-learning models to:

1. Predict one of the skin-tone labels present in the historical data.
2. Estimate the dataset's existing matching-system confidence score.
3. Retrieve up to three historical shade records with the closest RGB values.

The intended users are shoppers exploring the prototype and university evaluators reviewing a small end-to-end machine-learning application. The work demonstrates a data preparation and evaluation workflow together with a browser UI and API; it is not a validated cosmetic recommendation product.

## Project status and features

This is a local academic prototype. The repository includes a Next.js frontend, FastAPI backend, training notebook, and four model/data artifacts in `backend/models/`.

### Machine learning

- Trains and compares two classifiers and two regressors from three RGB input features.
- Encodes the historical skin-tone labels for classification.
- Uses one user-grouped train/test split shared by both prediction tasks.
- Serializes the selected fitted pipelines for API inference.

### Backend API

- Validates integer RGB channels in the inclusive range 0–255.
- Loads the serialized models and metadata at startup.
- Serves health, metadata, classification, regression, recommendation, and combined-analysis routes.
- Restricts browser CORS access to `http://localhost:3000` in the current configuration.

### Frontend interface

- Provides a landing page, RGB input page, and results page.
- Accepts numeric RGB values or a browser color-picker selection.
- Sends a combined analysis request to the backend and displays the returned data.

### Shade recommendations

- Computes Euclidean distance between the input RGB triplet and RGB rows in `shade_reference.csv`.
- Returns up to three distinct historical shade records, ordered by RGB distance.
- Labels these as historical similarities; they are not verified product matches.

## Technology stack

| Category | Technology | Purpose |
|---|---|---|
| Language | Python | Backend API and notebook workflow |
| API | FastAPI, Uvicorn | HTTP endpoints and local ASGI development server |
| Machine learning | scikit-learn 1.6.1 | Pipelines, classifiers, regressors, preprocessing, and metrics |
| Data processing | Pandas, NumPy | CSV processing, tabular data, and RGB-distance calculations |
| Model persistence | Joblib | Save and load fitted scikit-learn pipelines |
| Notebook visualization | Matplotlib, Seaborn | Exploratory plots and evaluation visualizations in Colab |
| Frontend | Next.js 15, React 19 | Browser UI and client-side navigation |
| Frontend language | TypeScript | UI components and API response types |
| Styling | Tailwind CSS 3, PostCSS | Utility CSS and stylesheet processing |
| Model development | Google Colab notebook | EDA, training, evaluation, and artifact export |

## Architecture

The models are loaded once when the backend process imports `backend/main.py`. The browser sends the RGB values to the combined `/api/v1/analyze` route. Classification and regression use the trained models; shade recommendations use a separate deterministic nearest-RGB lookup over the historical CSV.

```mermaid
flowchart LR
    U[User enters RGB values or chooses a color] --> F[Next.js frontend]
    F -->|POST /api/v1/analyze| A[FastAPI backend]
    A --> C[Classifier loaded from joblib]
    A --> R[Regressor loaded from joblib]
    A --> S[RGB distance lookup in shade_reference.csv]
    C -->|Skin-tone category| O[Combined JSON response]
    R -->|Historical match-confidence score| O
    S -->|Similar historical shade rows| O
    O --> F
    F --> D[Results page]
```

## Machine-learning workflow

The notebook expects a CSV selected through Google Colab's upload prompt. It checks for the three RGB columns, both target columns, and `userId`. The source CSV itself is not included in this repository.

### Inputs and targets

| Role | Dataset column |
|---|---|
| Red input | `detectedSkinData.dominantColor.rgb[0]` |
| Green input | `detectedSkinData.dominantColor.rgb[1]` |
| Blue input | `detectedSkinData.dominantColor.rgb[2]` |
| Classification target | `detectedSkinData.skinTone` |
| Regression target | `matchResult.matchConfidence` |
| Grouping column | `userId` (used for splitting, not as a model feature) |

### Preparation and exploratory analysis

The notebook converts RGB and confidence values to numeric values, trims whitespace from skin-tone labels, removes rows missing required fields, filters RGB channels to 0–255 and confidence to 0–100, then resets row indexes. It explores label frequencies, RGB distributions, correlations, RGB scatter plots, and the confidence distribution.

Only the three RGB channels are used as model features. IDs, timestamps, labels, shade outputs, feedback, recommendation fields, `colorDistance`, and other downstream matching information are excluded. This avoids feeding target-related or post-analysis fields into the RGB-only prediction task. Median `SimpleImputer` steps are part of each training pipeline.

### Split and algorithms

The notebook uses a single `GroupShuffleSplit` with `test_size=0.20` and `random_state=42`. Grouping on `userId` keeps a person's records together, and the same train/test row indexes are used for classification and regression. A single grouped holdout can still be unstable for this small dataset.

| Task | Candidates | Selection criterion |
|---|---|---|
| Classification | Random Forest (300 trees, balanced classes); RBF-kernel SVC | Highest weighted F1 score |
| Regression | Random Forest Regressor (300 trees); RBF-kernel SVR | Lowest RMSE |

The SVC and SVR pipelines include `StandardScaler`; Random Forest pipelines do not. Skin-tone text labels are encoded with `LabelEncoder`. The notebook saves the selected fitted pipelines and their model names in metadata.

### Metrics calculated

For classification, the notebook calculates accuracy, weighted precision, weighted recall, and weighted F1; it also prints a classification report and plots confusion matrices. For regression, it calculates MAE, MSE, RMSE, and R² and plots actual-versus-predicted values and residual distributions.

<details>
<summary>Metric meanings</summary>

- **Accuracy:** fraction of test examples assigned the correct class.
- **Precision:** among predictions for a class, the proportion that are correct. The notebook reports a class-support-weighted average.
- **Recall:** among examples belonging to a class, the proportion found. The notebook reports a class-support-weighted average.
- **F1-score:** harmonic mean of precision and recall; weighted F1 is used to select the classifier.
- **Confusion matrix:** counts true versus predicted classes, useful for seeing which labels are confused.
- **MAE:** average absolute difference between predicted and actual confidence scores.
- **MSE:** average squared prediction error.
- **RMSE:** square root of MSE, expressed in the target's units; the notebook selects the regressor with the lowest RMSE.
- **R²:** compares regression error with the variance of the target; it is not an accuracy percentage and can be negative.

</details>

## Dataset

The exported metadata records 199 rows after validation and 57 unique users. It lists four historical classes: `Deep`, `Light`, `Medium`, and `Medium-Deep`; and reports the regression target range as 38.9–92.9 in the training data. The raw source CSV is absent from the repository, so these values cannot be independently recomputed from the files in this working tree.

The targets are outputs of an existing skin-analysis and shade-matching workflow. The classifier learns historical skin-tone labels, while the regressor learns the historical `matchConfidence` score. The latter is displayed on a 0–100 scale and is clipped to that range at inference. It is **not a calibrated probability** that a foundation shade is correct.

## Repository structure

```text
.
├── .gitignore
├── README.md
├── SETUP.md                         # Earlier setup notes; see documentation audit
├── docs/
│   └── DOCUMENTATION_AUDIT.md
├── backend/
│   ├── main.py                       # FastAPI app, inference, recommendations, debug logs
│   ├── requirements.txt
│   └── models/
│       ├── best_classifier.joblib
│       ├── best_regressor.joblib
│       ├── metadata.json
│       ├── README.txt
│       └── shade_reference.csv
├── colab/
│   ├── Cosmetic_Shade_Intelligence.ipynb
│   └── README.txt
└── frontend/
    ├── .env.local.example
    ├── app/
    │   ├── analyze/page.tsx
    │   ├── results/page.tsx
    │   ├── globals.css
    │   ├── layout.tsx
    │   └── page.tsx
    ├── components/ui/
    │   ├── button.tsx
    │   └── card.tsx
    ├── lib/
    │   ├── api.ts
    │   └── utils.ts
    ├── css.d.ts
    ├── next-env.d.ts                 # Generated by Next.js
    ├── next.config.ts
    ├── package.json
    ├── package-lock.json
    ├── postcss.config.mjs
    ├── tailwind.config.ts
    └── tsconfig.json
```

The checked-out `backend/.venv`, `frontend/node_modules`, and local `frontend/.env.local` are machine-specific or ignored and are not part of this project tree. The uploaded training CSV is also not checked in.

## Prerequisites

- **Python:** Python 3.12 is the version recorded by the current backend virtual environment (`3.12.7`). The repository does not otherwise declare a Python version. The backend pins scikit-learn to 1.6.1 to match the serialized estimators.
- **Node.js and npm:** Next.js 15 documents Node.js 18.18 or later as its minimum. The project does not pin Node.js or npm; use a currently supported Node.js LTS release that meets the Next.js requirement. See the [Next.js 15 installation requirements](https://nextjs.org/docs/15/pages/getting-started/installation).
- **Google Colab:** Needed only if retraining or regenerating the model artifacts. You also need access to the source CSV, which is not included here.
- **PowerShell:** Commands below are for Windows PowerShell.

## Installation and setup

### 1. Get the project

Clone using the repository URL supplied by the project owner, then open PowerShell in the cloned project folder. The URL is not recorded in this checkout. Alternatively, download and extract the project, then open PowerShell in the extracted project folder.

### 2–3. Create a backend environment and install dependencies

Use Python 3.12. From the project root:

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell activation is unavailable, call the virtual environment's interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.txt` pins scikit-learn 1.6.1; the other Python dependencies are not version-pinned. Avoid loading joblib artifacts from sources you do not trust.

### 4–6. Train models and install artifacts (only if needed)

The current repository already contains the four files in `backend/models/`, so training is not required to start this checkout. To regenerate them:

1. Open `colab/Cosmetic_Shade_Intelligence.ipynb` in Google Colab.
2. Run the upload cell and select the project source CSV. The notebook comments identify the expected file as `lumina_beauty.analysis_requests.csv`; that file is not included here.
3. Run the notebook cells. The final cell writes and downloads four artifacts: `best_classifier.joblib`, `best_regressor.joblib`, `metadata.json`, and `shade_reference.csv`.
4. Copy those downloaded files into `backend/models/`, replacing the corresponding files only when you intend to use the newly trained models.

The notebook currently installs scikit-learn without a version pin, while the backend requires 1.6.1. Confirm that the notebook's scikit-learn version matches the backend before exporting artifacts; scikit-learn does not guarantee cross-version compatibility for serialized estimators. See [Model artifacts](#model-artifacts) and the [documentation audit](docs/DOCUMENTATION_AUDIT.md).

### 7–8. Configure and install the frontend

Open a second PowerShell window at the project root:

```powershell
cd frontend
Copy-Item .env.local.example .env.local
npm ci
```

The example configures the local API URL. No `shadcn` initialization is needed; the project already includes its small Button and Card components.

## Environment variables

| Variable | Description | Example / default | Required |
|---|---|---|---|
| `NEXT_PUBLIC_API_URL` | Base URL used by the frontend to call the FastAPI backend | `http://localhost:8000` | No for local development; this is the code default and the example value |

No backend environment variables are read by the current implementation. `NEXT_PUBLIC_` values are exposed to browser code, so do not put secrets in this variable.

## Run locally

Start the backend in one PowerShell window from the project root:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload --port 8000
```

If the environment is not activated, run the server using the environment's interpreter directly from the `backend` directory:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

The API is at `http://127.0.0.1:8000`; interactive OpenAPI documentation is at `http://127.0.0.1:8000/docs`.

In a second PowerShell window:

```powershell
cd frontend
npm run dev
```

The site is at `http://localhost:3000`. The backend must be running for the results page to complete analysis. Stop either development server with `Ctrl+C` in its terminal.

## API reference

All routes are served by FastAPI at `http://127.0.0.1:8000`. The RGB request model requires integer `red`, `green`, and `blue` values, each from 0 through 255.

### Routes

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Reports API health and that models were loaded |
| `GET` | `/api/v1/metadata` | Returns feature names, class labels, target range, and selected model names |
| `POST` | `/api/v1/classify` | Returns the predicted skin-tone category and classifier name |
| `POST` | `/api/v1/regress` | Returns the predicted historical confidence score, interpretation, and regressor name |
| `POST` | `/api/v1/recommend` | Returns up to three RGB-nearest historical shade records |
| `POST` | `/api/v1/analyze` | Returns classification, regression, recommendations, and input RGB together |

### Request body for prediction routes

```json
{
  "red": 180,
  "green": 135,
  "blue": 110
}
```

### Response fields

| Endpoint | Response structure |
|---|---|
| `GET /health` | `status` (string) and `models_loaded` (boolean) |
| `GET /api/v1/metadata` | `features` (string array), `skin_tone_categories` (string array), `regression_target` (string), `regression_target_range_in_training_data` (two-number array), `classifier` (string), `regressor` (string) |
| `POST /api/v1/classify` | `predicted_category` (string) and `model` (string) |
| `POST /api/v1/regress` | `predicted_match_confidence` (number), `interpretation` (string), and `model` (string) |
| `POST /api/v1/recommend` | `recommendations` array. Each item has `shade_code`, `shade_name`, `category`, `undertone`, and `note` (strings); `historical_match_confidence` (number or null); and `rgb_distance` (number). |
| `POST /api/v1/analyze` | `input_rgb` object; `classification` object with `predicted_category` and `model`; `regression` object with `predicted_match_confidence`, `interpretation`, and `model`; and `recommendations` array as above |

Invalid or out-of-range RGB inputs are rejected by request validation with HTTP 422. Prediction routes document HTTP 500 for an unknown classifier output; other unhandled runtime failures may also produce HTTP 500. Check the FastAPI response body and backend console logs for details.

Try requests in Swagger UI at `http://127.0.0.1:8000/docs`, or use PowerShell:

```powershell
Invoke-RestMethod -Method Post `
  -Uri "http://127.0.0.1:8000/api/v1/analyze" `
  -ContentType "application/json" `
  -Body '{"red":180,"green":135,"blue":110}'
```

## Use the application

1. Start the backend and frontend.
2. Open `http://localhost:3000` and select **Start shade analysis**.
3. Enter red, green, and blue values from 0 to 255, or use the color picker.
4. Submit the form. The results page sends the RGB values to `/api/v1/analyze`.
5. Review the predicted historical skin-tone category, estimated historical match-confidence score, and up to three similar shade records.

The current interface does not upload or analyze photos. The color picker selects a display color; it does not measure skin or calibrate a camera.

## Model artifacts

The following artifacts currently exist under `backend/models/` in this working tree and are loaded by `backend/main.py` at startup:

| File | Purpose |
|---|---|
| `best_classifier.joblib` | Selected fitted classification pipeline |
| `best_regressor.joblib` | Selected fitted regression pipeline |
| `metadata.json` | Feature names, target names/range, class labels, model names, dataset counts, and split metadata |
| `shade_reference.csv` | Historical RGB and shade columns used by nearest-neighbor recommendation lookup |

The notebook generates all four files into its `artifacts/` directory and downloads them. The copies present in this working tree let the backend start without retraining. If an artifact is missing, startup fails; the CSV is optional in code, but recommendations will then be empty. The joblib files are Python pickle-based artifacts and should only be loaded when their source is trusted.

## Evaluation and results

The notebook evaluates two candidate models per task on one 20% user-grouped holdout. Classification reports accuracy, weighted precision/recall/F1 and confusion matrices; regression reports MAE, MSE, RMSE and R². Metadata in this checkout names **Random Forest** as the selected classifier and **Random Forest Regressor** as the selected regressor.

The repository does not include saved evaluation tables or numerical holdout scores, so this README does not report model performance values. The selected names are not evidence that the models generalize beyond this dataset.

## Limitations

- The exported metadata describes 199 validated rows and 57 users. This is a small dataset, and one grouped holdout provides an uncertain estimate.
- The targets are historical system outputs, not independently verified shade matches or user-validated skin-tone ground truth.
- RGB values depend on lighting, camera processing, display settings, and calibration. Manually entered or screen-picked values may not match the dataset's measurement process.
- Recommendations compare RGB values from historical rows. The CSV is not a verified commercial product catalogue with calibrated product-shade measurements.
- The regression output reproduces a historical confidence score; despite its name and 0–100 display, it is not a probability of correctness.
- The app uses tabular values only. It currently has no photo upload, image processing, CNN, authentication, persistent database, or external product API.

## Troubleshooting

| Symptom | What to check |
|---|---|
| `py -3.12` is not recognized | Install Python 3.12, open a new PowerShell window, and check `py -0p`. The current local environment uses Python 3.12.7. |
| PowerShell cannot activate `.venv` | From `backend`, use `.\.venv\Scripts\python.exe -m pip ...` for installs and `.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000` for startup. |
| `pip` installs outside `.venv` | Check the prompt for `(.venv)` or run `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` from `backend`. |
| scikit-learn version warning or `joblib.load` failure | Install the pinned backend dependencies in the active virtual environment. The exported models need a compatible scikit-learn version; backend requirements pin 1.6.1. |
| Windows Application Control blocks a Python file | This is an operating-system policy block, not a FastAPI route error. Use an environment approved by that policy; do not disable or bypass it. |
| Startup reports a missing `.joblib` or metadata file | Check that all four artifact files are under `backend/models/`. Follow [Model artifacts](#model-artifacts) to regenerate them if necessary. |
| Frontend says it cannot reach the API | Ensure Uvicorn is running on port 8000 and `NEXT_PUBLIC_API_URL` points to it. Restart Next.js after changing `.env.local`. The current CORS allowlist is only `http://localhost:3000`. |
| Port 8000 or 3000 is already in use | Stop the other process or configure another port. If changing the frontend origin, also update backend CORS; that setting is currently hard-coded. |
| `npm ci` fails | Confirm Node.js/npm are installed and use the repository's `frontend/package-lock.json` with `npm ci` from `frontend`. |

## Future work

The following are possible improvements, not implemented features:

- Collect a larger, more diverse dataset with independently verified shade outcomes.
- Publish a calibrated product catalogue with manufacturer shade identifiers and measurements.
- Standardize color capture and add validated calibration guidance.
- Evaluate with repeated or nested group-aware validation and preserve evaluation reports.
- Review and curate user feedback before using it as a target.
- Add automated API/frontend checks and a documented deployment process.

## Contributing

Contributions are welcome as coursework or prototype improvements. Fork the repository, create a focused branch, make and document your change, run the relevant checks, and open a pull request describing what changed. Do not commit private source data, local environment files, or model artifacts whose provenance is unknown.

## License and academic notice

This project was developed as an academic semester project. No open-source license has been specified. All rights remain with the respective project authors.

## Contact and project information

Maintainer names, contact details, university information, and project URLs are not specified in the repository.
