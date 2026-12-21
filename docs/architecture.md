# DemandIQ Architecture

## Application Flow

```mermaid
flowchart TD
    CSV[Processed forecast CSV] --> Loader[Validated forecast loader]
    MySQL[MySQL product_families table] --> Mapping[Family-name mapping]
    Loader --> Merge[Forecast data plus family names]
    Mapping --> Merge
    Merge --> Filters[Date, store and family filters]
    Filters --> Pages[Streamlit dashboard pages]
    Model[Random Forest joblib artifact] --> Importance[Feature importance loader]
    Importance --> Pages
    Filters --> Tools[Read-only allowlisted AI tools]
    Environment[GROQ_API_KEY and GROQ_MODEL] --> Groq[Groq client]
    Tools --> Groq
    Groq --> Assistant[AI Assistant page]
```

## Main Components

- `app.py`: Streamlit entry point, shared loading, navigation and page routing.
- `src/data/`: forecast loading, validation, MySQL access and family mapping.
- `src/domain/calculations.py`: aggregation, rankings and sales shares.
- `src/ui/`: shared filters, theme and chart styling.
- `src/pages/`: dashboard page renderers.
- `src/models/`: model loading and prediction utilities.
- `src/ai/`: Groq orchestration and allowlisted read-only tools.
- `tests/`: unit and Streamlit app tests.

## Filter Independence

The general dashboard data scope applies date, store and family filters. Store rankings ignore the active store filter, while family rankings ignore the active family filter. This preserves the independent ranking behavior used by the overview and ranking pages.
