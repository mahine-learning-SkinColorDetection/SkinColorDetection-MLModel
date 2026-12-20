# Backend Setup

Run these commands in PowerShell from the project root to create the backend virtual environment, install dependencies, and start the API:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

The development server runs at `http://127.0.0.1:8000`. With `--reload` enabled, it restarts when backend files change.
