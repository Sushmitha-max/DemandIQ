# DemandIQ

## Professional Introduction

DemandIQ is a Streamlit-based retail sales intelligence and demand forecasting portfolio project. It combines a prepared forecast dataset, Random Forest model outputs, interactive filtering, historical model validation, business summaries and a Groq-powered assistant with read-only allowlisted tools.

The application is designed to help users explore forecast patterns by date, store and product family without presenting forecasts as observed future sales or causal findings.

## Project Objectives

- Explore and communicate retail demand forecasts.
- Summarize forecast totals and rankings across stores and product families.
- Present historical model validation clearly and separately from future forecasts.
- Provide a dark, orange-themed dashboard with consistent filters.
- Demonstrate safe tool use and credential handling in an AI assistant.
- Preserve local Windows and MySQL development workflows.

## Business Problem

Retail teams need to understand when and where forecast demand is concentrated. DemandIQ organizes model-generated forecast records for exploratory analysis, store and category ranking, and evidence-based dashboard summaries.

Forecast values in this project are estimates. They are not confirmed sales outcomes and should not be used alone for purchasing, staffing or inventory commitments.

## Key Features

- Executive forecast overview.
- Daily forecast analysis.
- Store performance rankings and individual store trends.
- Product-family rankings and individual family trends.
- Business Insights with store and family concentration summaries.
- Historical Random Forest validation metrics.
- Global feature-importance display.
- Groq AI Assistant with ten registered, read-only tools.
- Shared date, store and product-family filters.
- Dark visual identity with orange accents.

## Dashboard Preview

DemandIQ includes six interactive sections for exploring retail forecasts, evaluating model performance and understanding business patterns.

1. Executive Overview

![Executive Overview](screenshots/executive_overview_01.png)

2. Sales Forecast Analysis

![Sales Forecast Analysis](screenshots/sales_forecast_01.png)

3. Store Performance

![Store Performance](screenshots/store_performance_01.png)

4. Product Family Analysis

![Product Family Analysis](screenshots/product_family_01.png)

5. Business Insights

![Business Insights](screenshots/business_insight_01.png)

6. AI Assistant

![AI Assistant](screenshots/ai_assistant.png)

## Technology Stack

- Python
- Streamlit
- Plotly
- pandas and NumPy
- scikit-learn Random Forest Regressor
- joblib
- MySQL and mysql-connector-python
- Groq SDK
- python-dotenv
- pytest

## System Architecture

```mermaid
flowchart LR
    A[Forecast CSV] --> B[Forecast Loader]
    C[MySQL Product-Family Table] --> D[Family Mapping]
    B --> E[Data Validation and Filters]
    D --> E
    E --> F[Streamlit Pages]
    G[Saved Random Forest Joblib] --> H[Feature Importance]
    H --> F
    E --> I[Groq Allowlisted Tools]
    J[GROQ_API_KEY and GROQ_MODEL] --> K[Groq API]
    K --> L[AI Assistant]
    I --> L
```

See [docs/architecture.md](docs/architecture.md) for the application flow and component responsibilities.

## Data Pipeline

1. `src/data/forecast_loader.py` loads `data/processed/test_forecasts.csv`.
2. Sales dates, store IDs, product-family IDs and predicted sales are converted to validated data types.
3. Missing values, negative or non-finite predictions, duplicate keys and invalid identifiers are rejected.
4. `src/data/family_mapping.py` loads product-family names from MySQL when available.
5. `src/data/family_mapping.py` falls back to stable `Family <ID>` names if MySQL is unavailable.
6. Dashboard filters narrow dates and entities.
7. Store-ranking filters intentionally ignore the active store filter; family-ranking filters intentionally ignore the active family filter.

The processed datasets and trained model are local project artifacts. This repository is configured to ignore `data/processed/` and `/models/`, so deployed instances need the required artifacts supplied separately or through a prepared deployment process.

## Exploratory Data Analysis Summary

The project includes EDA work in `notebooks/01_demandiq_eda.ipynb`, `notebooks/day01_data_exploration.ipynb` and `docs/eda_findings.md`. The analysis examines sales patterns, data quality, time trends and retail demand structure. The Streamlit dashboard does not claim that exploratory relationships are causal.

## Feature Engineering

Forecast feature construction is implemented under `src/features/` and notebook workflow. The saved model artifact stores the ordered feature names consumed during prediction. The dashboard loads global feature importance directly from the saved Random Forest model and exposes only the model-ranked values.

Feature importance indicates model relevance to the fitted predictions. It does not establish causation.

## Random Forest Model

The model is a **Random Forest Regressor**, stored at `models/random_forest_model.joblib`. The project does not retrain or replace this model as part of normal dashboard use.

The model artifact contains the fitted model and ordered feature names. Loading validates that stored feature names match the model metadata before use.

## Model Validation Methodology

The verified historical validation methodology uses a chronological holdout rather than a shuffled split:

- Training period: 29 Jan 2013 to 30 Jul 2017
- Validation period: 31 Jul 2017 to 15 Aug 2017
- Holdout records: 28,512
- MAE: 66.11
- RMSE: 222.49
- WAPE: 14.15%

These are historical validation results for the specified holdout period. They are not estimates of future forecast accuracy and do not represent model confidence.

## Forecast Generation Methodology

The dashboard loads model-generated future forecast records and presents daily and entity-level aggregates. Store and family totals are sums of `predicted_sales` in the active filter scope.

The current project does not persist the complete 28,512-record historical actual-versus-predicted holdout series. `sales_predictions.csv` is not used as a substitute for the verified validation period, and DemandIQ deliberately does not show a misleading actual-versus-predicted chart.

Future forecast values should be described as model estimates for the loaded forecast period, distinct from historical validation metrics.

## Business Insights

The Business Insights page:

- Summarizes the highest and lowest store and product-family forecast totals.
- Calculates sales shares within the active filtered scope.
- Reports highest and lowest forecast days.
- Produces deterministic recommendations only when transparent thresholds are met.
- Displays top-store and top-family horizontal rankings.
- Handles fewer than ten valid entities without fabricating rows.

## Groq AI Assistant

The assistant uses `GROQ_MODEL` when configured and falls back to `llama-3.3-70b-versatile`. GPT-OSS models use hidden reasoning with a 16,384-token completion limit.

It exposes exactly ten allowlisted read-only tools:

- `get_forecast_summary`
- `get_daily_forecast`
- `get_top_stores`
- `get_bottom_stores`
- `get_top_families`
- `get_bottom_families`
- `get_store_performance`
- `get_family_performance`
- `get_feature_importance`
- `get_validation_metrics`

Execution is capped at five tool calls per answer. The tools cannot execute arbitrary Python, SQL or filesystem operations. Missing credentials and Groq errors are displayed as user-safe messages.

## Python Compatibility

The project source is compatible with Python 3.10 or later. However, the current pinned dependencies include packages that require Python 3.12 or later, including `contourpy==1.4.0`, `numpy==2.5.4` and `scipy==1.18.1`. Therefore, installing the current requirements requires Python 3.12 or later. Supporting Python 3.10 would require changing dependency pins.

## Installation on Windows

```powershell
git clone https://github.com/Sushmitha-max/DemandIQ.git
cd DemandIQ
py -3.12 -m venv .venv
& ".\.venv\Scripts\Activate.ps1"
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell script activation is blocked, use Command Prompt activation:

```bat
.venv\Scripts\activate.bat
```

All project Python commands should use the virtual environment:

```powershell
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

## MySQL Configuration

The application uses MySQL to load product-family names. The SQL setup scripts are in `sql/`.

1. Start MySQL.
2. Create or select a database.
3. Run the project SQL scripts as appropriate for the existing schema.
4. Create a `.env` file locally based on `.env.example`.
5. Set `DB_HOST`, `DB_USER`, `DB_PASSWORD` and `DB_NAME`.

Example placeholder-only configuration:

```dotenv
DB_HOST=127.0.0.1
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=demandiq
```

MySQL is optional for the forecast dashboard: missing or unavailable family mapping falls back to family IDs.

## Environment Variables

Create `.env` locally. Never commit it.

```dotenv
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

`GROQ_MODEL` is optional and defaults to `llama-3.3-70b-versatile`. The assistant remains unavailable until `GROQ_API_KEY` is configured, while the rest of the dashboard can continue to run.

## Running the Application

```powershell
& ".\.venv\Scripts\python.exe" -m streamlit run app.py
```

Open the local URL printed by Streamlit.

## Testing

Run the complete suite:

```powershell
& ".\.venv\Scripts\python.exe" -m pytest -q
```

Run package consistency and Git whitespace checks:

```powershell
& ".\.venv\Scripts\python.exe" -m pip check
git diff --check
```

Groq tests use mocked clients and never make live API calls.

## Known Limitations

- The forecast period is separate from the historical chronological validation period.
- Actual-versus-predicted charting is unavailable because the complete persisted holdout pair is missing.
- Model feature importance is relevance, not causation.
- MySQL is required for readable family names, but the application has an ID fallback.
- Large model and processed-data artifacts may need separate deployment storage.
- Streamlit community deployment may require uploaded or externalized project artifacts and secrets.
- The Groq assistant requires valid credentials, network access and model availability.

## Future Improvements

- Persist complete holdout actual/predicted records for chronological validation plots.
- Add automated data freshness and model artifact checks.
- Provide optional cloud-hosted MySQL and artifact storage.
- Add model monitoring against newly observed sales.
- Expand tests for live Streamlit browser rendering.
- Add screenshot assets after a verified local run.