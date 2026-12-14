from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data" / "processed"
FORECAST_FILE = DATA_DIR / "test_forecasts.csv"

FORECAST_REQUIRED_COLUMNS = [
    "sales_date",
    "store_nbr",
    "product_family_id",
    "predicted_sales",
]

ORANGE = "#FF8C32"
DARK_ORANGE = ORANGE
BACKGROUND = "#0E1117"
CARD_BACKGROUND = "#1B1F27"
GRID_COLOR = "#343A40"

DASHBOARD_PAGES = [
    "Executive Overview",
    "Sales Forecast Analysis",
    "Store Performance",
    "Product Family Analysis",
    "Business Insights",
]
