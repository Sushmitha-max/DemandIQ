from pathlib import Path

import joblib
import numpy as np
import pandas as pd


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

HISTORICAL_FILE = (
    PROJECT_ROOT / "data" / "processed" / "daily_sales_clean.csv"
)

TEST_FILE = (
    PROJECT_ROOT / "data" / "processed" / "test_prepared.csv"
)

MODEL_FILE = (
    PROJECT_ROOT / "models" / "random_forest_model.joblib"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "processed" / "test_forecasts.csv"
)


def main():
    # Load historical data, test data and trained model
    historical = pd.read_csv(HISTORICAL_FILE, parse_dates=["sales_date"])
    test = pd.read_csv(TEST_FILE, parse_dates=["sales_date"])

    artifact = joblib.load(MODEL_FILE)
    model = artifact["model"]
    features = artifact["features"]

    # Sort records chronologically
    historical = historical.sort_values(
        ["store_nbr", "product_family_id", "sales_date"]
    )

    test = test.sort_values(
        ["sales_date", "store_nbr", "product_family_id"]
    ).copy()

    # Store known historical sales for lag calculations
    sales_history = {
        (int(store), int(family), pd.Timestamp(date)): float(sales)
        for store, family, date, sales in zip(
            historical["store_nbr"],
            historical["product_family_id"],
            historical["sales_date"],
            historical["sales"],
        )
    }

    # Generate forecasts one date at a time
    forecast_results = []
    forecast_dates = sorted(test["sales_date"].unique())

    for forecast_date in forecast_dates:
        daily_test = test[
            test["sales_date"] == forecast_date
        ].copy()

        daily_test["year"] = daily_test["sales_date"].dt.year
        daily_test["month"] = daily_test["sales_date"].dt.month
        daily_test["day"] = daily_test["sales_date"].dt.day
        daily_test["day_of_week"] = (
            daily_test["sales_date"].dt.day_of_week
        )
        daily_test["week_of_year"] = (
            daily_test["sales_date"].dt.isocalendar().week.astype(int)
        )
        daily_test["quarter"] = daily_test["sales_date"].dt.quarter

        daily_test["is_weekend"] = (
            daily_test["day_of_week"] >= 5
        ).astype(int)

        daily_test["month_sin"] = np.sin(
            2 * np.pi * daily_test["month"] / 12
        )

        daily_test["month_cos"] = np.cos(
            2 * np.pi * daily_test["month"] / 12
        )

        # Calculate lag and rolling features using past sales only
        lag_1 = []
        lag_7 = []
        lag_14 = []
        lag_28 = []
        rolling_7 = []
        rolling_28 = []

        for row in daily_test.itertuples(index=False):
            store = int(row.store_nbr)
            family = int(row.product_family_id)
            current_date = pd.Timestamp(row.sales_date)

            def get_previous_sales(days):
                previous_date = current_date - pd.Timedelta(days=days)
                key = (store, family, previous_date)

                if key not in sales_history:
                    raise ValueError(
                        f"Missing historical sales for {key}"
                    )

                return sales_history[key]

            lag_1.append(get_previous_sales(1))
            lag_7.append(get_previous_sales(7))
            lag_14.append(get_previous_sales(14))
            lag_28.append(get_previous_sales(28))

            previous_7 = [
                get_previous_sales(day)
                for day in range(1, 8)
            ]

            previous_28 = [
                get_previous_sales(day)
                for day in range(1, 29)
            ]

            rolling_7.append(np.mean(previous_7))
            rolling_28.append(np.mean(previous_28))

        daily_test["sales_lag_1"] = lag_1
        daily_test["sales_lag_7"] = lag_7
        daily_test["sales_lag_14"] = lag_14
        daily_test["sales_lag_28"] = lag_28
        daily_test["sales_rolling_mean_7"] = rolling_7
        daily_test["sales_rolling_mean_28"] = rolling_28

        # Predict sales for the current date
        X_forecast = daily_test[features]
        daily_test["predicted_sales"] = model.predict(X_forecast)

        # Save predictions for this date
        forecast_results.append(daily_test)

        # Update sales history with predictions for subsequent dates.
        for row in daily_test.itertuples(index=False):
            key = (
                int(row.store_nbr),
                int(row.product_family_id),
                pd.Timestamp(row.sales_date),
            )
            sales_history[key] = float(row.predicted_sales)

    # Combine all daily forecasts
    forecast_df = pd.concat(
        forecast_results,
        ignore_index=True,
    )

    # Save final forecasts
    forecast_df.to_csv(OUTPUT_FILE, index=False)

    print("Future forecasting completed successfully!")
    print("Forecast shape:", forecast_df.shape)
    print("Forecast dates:", forecast_df["sales_date"].nunique())
    print(
        "Missing predictions:",
        forecast_df["predicted_sales"].isna().sum(),
    )
    print(
        "Negative predictions:",
        (forecast_df["predicted_sales"] < 0).sum(),
    )
    print("Saved to:", OUTPUT_FILE)

    print("\nForecast preview:")
    print(
        forecast_df[
            [
                "sales_date",
                "store_nbr",
                "product_family_id",
                "predicted_sales",
            ]
        ].head()
    )


if __name__ == "__main__":
    main()