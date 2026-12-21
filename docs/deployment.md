# DemandIQ Deployment Preparation

## Supported Deployment Shape

DemandIQ is a Streamlit application and is suitable for a supported Streamlit deployment platform. Deployment should run `app.py` with Python dependencies from `requirements.txt`.

No public deployment or cloud resource is created by this repository preparation.

## Secrets

Configure secrets in the deployment platform:

- `GROQ_API_KEY`
- Optional `GROQ_MODEL`
- Optional `DB_HOST`
- Optional `DB_USER`
- Optional `DB_PASSWORD`
- Optional `DB_NAME`

Do not upload `.env` or commit real credentials.

## Required External Artifacts

The deployment must provide:

- `data/processed/test_forecasts.csv`
- `models/random_forest_model.joblib`
- Optional MySQL with `product_families`

The repository ignores processed data and models. This is intentional to avoid accidental deployment of large or sensitive local artifacts. A deployment process must restore or externalize these files securely.

## Local MySQL Limitation

A local MySQL instance is not accessible by a remote deployment unless it is network-accessible and securely configured. Without MySQL, family names fall back to `Family <ID>`.

## Groq Limitation

The AI Assistant requires network access and a valid Groq API key. It can fail safely without affecting other dashboard pages.

## Deployment Checklist

1. Verify secrets are configured.
2. Supply forecast CSV and model artifacts.
3. Configure MySQL or accept the family-ID fallback.
4. Run `streamlit run app.py`.
5. Verify each dashboard page locally or in a staging environment.
6. Do not report public deployment success until the deployed URL is actually tested.
