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

ORANGE = "#C65A0A"
DARK_ORANGE = "#C65A0A"
HIGHLIGHT = "#E87516"
HOVER = "#F08A24"
BACKGROUND = "#080A0D"
SIDEBAR = "#101318"
PANEL = "#11151B"
CARD_BACKGROUND = "#171C24"
GRID_COLOR = "#343B46"

DASHBOARD_PAGES = [
    "Executive Overview",
    "Sales Forecast Analysis",
    "Store Performance",
    "Product Family Analysis",
    "Business Insights",
    "AI Assistant",
]
