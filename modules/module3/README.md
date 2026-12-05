# LeadAssist — Module 3 GitHub Upload

Module 3 is a standalone lead conversion prediction, multi-factor decision,
explainability, and recommendation service. It contains a FastAPI API and a
React/Vite dashboard.

> **Synthetic demo data:** The included CSV is generated dummy data. The
> supplied evaluation metrics describe a holdout split of that synthetic data;
> they are not real-world validation or a guarantee of business performance.
> PostgreSQL integration is pending team agreement. The current development
> fallback reads sample leads from the included CSV.

## Contents

- `backend/` — FastAPI app, Module 3 decision logic, schemas, and the conversion
  model bundle.
- `frontend/` — React dashboard and its Vite/package integration files.
- `tests/` — focused Module 3 backend tests.
- `leadassist_module3_dummy_dataset.csv` — synthetic demo dataset (300 rows).
- `train_module3_model.py`, `predict_module3_sample.py` — training and sample
  prediction scripts.
- `module3_model_evaluation.json` — supplied synthetic-data holdout metrics.
- `API_DOCUMENTATION.md` — endpoint methods, request schemas, and examples.
- `DATABASE_INTEGRATION.md` — current database status and future decision.
- `MODULE3_INTEGRATION_GUIDE.md` — proposed contracts for Modules 1, 2, and 4.

The backend loads `backend/models/conversion_model.joblib`; this is the same
model bundle as the original root-level model file. The training script does
not run automatically when the app starts.

## Requirements

- Windows PowerShell (commands below use Windows paths and syntax).
- Python 3.14, matching the development environment used to verify this
  handover.
- Node.js and npm compatible with Vite 8 (Node.js 20.19+ or 22.12+).
- No PostgreSQL server is needed for the CSV-backed demo.

## Install

From the `Module3_GitHub_Upload` directory:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

In another PowerShell terminal, install the frontend:

```powershell
Set-Location .\frontend
npm ci
Copy-Item .env.example .env
```

The example environment files contain development defaults only. They contain
no credentials. Keep real `.env` files out of shared archives and source
control.

## Run both applications

Open two terminals, both starting in the extracted handover root.

**Terminal 1 — backend:**

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000 --env-file .env
```

**Terminal 2 — frontend:**

```powershell
Set-Location .\frontend
npm run dev
```

Open:

- Dashboard: <http://localhost:5173>
- Backend health: <http://localhost:8000/health>
- Interactive API docs: <http://localhost:8000/docs>

The Vite dev server is configured to bind to `127.0.0.1:5173`. The browser
dashboard loads the sample lead table and metrics, requests the selected lead's
decision and SHAP explanation from the API, and stores manager review choices
separately in browser local storage. Manager actions do not automatically
approve or reject a lead.

## Verify

With the virtual environment active and working directory at the handover root:

```powershell
python -m pip check
python -m unittest discover -s tests -v
```

In another terminal:

```powershell
Set-Location .\frontend
npm run build
```

## Configuration

The backend reads optional decision weights, priority thresholds, and CORS
origins from `.env`; the frontend reads `VITE_API_URL` from `frontend/.env`.
The default decision weights are conversion 25%, profitability 20%, business
value 15%, client relationship 15%, feasibility 15%, and inverse project risk
10%. The weights must sum to 1.0.

To retrain the demo model, activate the environment and run the training script
from the repository root:

```powershell
python train_module3_model.py
```

This writes a root-level model bundle. Copy the resulting bundle over
`backend/models/conversion_model.joblib` before starting the API.
Training uses only the included synthetic dataset.

See [API_DOCUMENTATION.md](./API_DOCUMENTATION.md),
[DATABASE_INTEGRATION.md](./DATABASE_INTEGRATION.md), and
[MODULE3_INTEGRATION_GUIDE.md](./MODULE3_INTEGRATION_GUIDE.md) for handover
details.
