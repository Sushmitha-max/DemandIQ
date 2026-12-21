# DemandIQ Model Methodology

## Model

DemandIQ uses a saved **Random Forest Regressor** in `models/random_forest_model.joblib`. The dashboard loads this artifact for feature-importance display and supports validated prediction functions.

## Chronological Validation

The verified holdout is chronological:

- Training: 29 Jan 2013 to 30 Jul 2017
- Validation: 31 Jul 2017 to 15 Aug 2017
- Validation records: 28,512
- MAE: 66.11
- RMSE: 222.49
- WAPE: 14.15%

These values describe historical holdout performance. They must not be presented as future forecast accuracy or confidence.

## Forecast Aggregation

Future forecast records are grouped and summed as needed for daily, store and product-family summaries. Rank tables use the sums in the active filter scope and preserve descending sales order.

## Feature Importance

Global feature-importance values are ranked model attributes. A high value indicates association or model relevance in the fitted model; it is not evidence of causation.

## Actual versus Predicted

The complete persisted holdout actual/predicted dataset is unavailable. Existing forecast CSV samples do not cover the documented validation holdout and are not substitutes. The dashboard therefore does not claim or render an actual-versus-predicted holdout chart.
