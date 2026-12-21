# DemandIQ Setup

## Windows Virtual Environment

```powershell
py -m venv .venv
& ".\.venv\Scripts\Activate.ps1"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Use `& ".\.venv\Scripts\python.exe"` for commands so the project environment is explicit.

## Required Data and Artifacts

The application requires:

- `data/processed/test_forecasts.csv`
- `models/random_forest_model.joblib` for feature importance
- A product-family mapping from MySQL for names; otherwise family IDs are used

These artifacts are ignored by Git and must be included by the deployment process or recreated through the project data workflow.

## Environment

Copy `.env.example` to `.env` locally. Never commit `.env`.

```dotenv
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-20b

DB_HOST=127.0.0.1
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=demandiq
```

## MySQL

Run the SQL scripts in `sql/` against a prepared MySQL database. The application looks for a `product_families` table containing `product_family_id` and `family_name`.

## Run

```powershell
& ".\.venv\Scripts\python.exe" -m streamlit run app.py
```

## Test

```powershell
& ".\.venv\Scripts\python.exe" -m pytest -q
& ".\.venv\Scripts\python.exe" -m pip check
git diff --check
```
