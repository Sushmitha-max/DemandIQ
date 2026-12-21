"""Allowlisted, read-only Python tools for DemandIQ forecast data."""

from dataclasses import dataclass
from datetime import date, datetime
import json

import numpy as np
import pandas as pd

from src.data.forecast_loader import load_forecast_data
from src.domain.calculations import (
    aggregate_product_family_performance,
    aggregate_store_performance,
    daily_forecast_summary,
    product_family_forecast_totals,
    store_forecast_totals,
)
from src.models.validation import VALIDATION_METADATA, load_feature_importance
from src.ui.filters import (
    ALL_FAMILIES,
    ALL_STORES,
    apply_forecast_filters,
)


MAX_RANKING_RESULTS = 10


class ToolArgumentError(ValueError):
    """Raised when an allowlisted tool receives invalid arguments."""


class UnknownToolError(ValueError):
    """Raised when an unregistered tool name is requested."""


class ToolExecutionError(RuntimeError):
    """Raised when tool output cannot be safely serialized."""


@dataclass(frozen=True)
class ToolContext:
    """Forecast records plus the active dashboard filter scope."""

    forecast_data: pd.DataFrame
    start_date: date | None
    end_date: date | None
    store_nbr: int | None = None
    family_name: str | None = None


def build_tool_context(
    forecast_data=None,
    start_date=None,
    end_date=None,
    store_nbr=None,
    family_name=None,
):
    """Create a validated context from loaded data and active filters."""

    data = (
        load_forecast_data()
        if forecast_data is None
        else forecast_data.copy()
    )

    if "family_name" not in data.columns:
        if "family" in data.columns:
            data["family_name"] = data["family"].astype(str)
        elif "product_family_id" in data.columns:
            data["family_name"] = (
                "Family " + data["product_family_id"].astype(str)
            )
        else:
            raise ToolArgumentError(
                "Forecast data does not contain product-family identifiers."
            )

    if data.empty:
        data_start = data_end = None
    else:
        data_start = pd.Timestamp(data["sales_date"].min()).date()
        data_end = pd.Timestamp(data["sales_date"].max()).date()

    normalized_start = _context_date(
        start_date,
        data_start,
        "start_date",
    )
    normalized_end = _context_date(
        end_date,
        data_end,
        "end_date",
    )

    if (
        normalized_start is not None
        and normalized_end is not None
        and normalized_start > normalized_end
    ):
        raise ToolArgumentError(
            "Active start_date must not be after end_date."
        )

    if store_nbr is not None:
        _validate_store_id(store_nbr, data)

    if family_name is not None:
        _validate_family_name(family_name, data)

    return ToolContext(
        forecast_data=data,
        start_date=normalized_start,
        end_date=normalized_end,
        store_nbr=store_nbr,
        family_name=family_name,
    )


def _context_date(value, default, argument_name):
    if value is None:
        return default
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    raise ToolArgumentError(
        f"Active {argument_name} must be a date."
    )


def _validate_store_id(value, data):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ToolArgumentError("store_nbr must be an integer.")
    if value not in set(data["store_nbr"].unique()):
        raise ToolArgumentError("store_nbr is not present in forecast data.")


def _validate_family_name(value, data):
    if not isinstance(value, str) or not value:
        raise ToolArgumentError("family_name must be a non-empty string.")
    if value not in set(data["family_name"].astype(str).unique()):
        raise ToolArgumentError(
            "family_name is not present in forecast data."
        )


def _parse_tool_date(value, name):
    if not isinstance(value, str):
        raise ToolArgumentError(f"{name} must use YYYY-MM-DD format.")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        raise ToolArgumentError(
            f"{name} must use YYYY-MM-DD format."
        ) from error
    if parsed.isoformat() != value:
        raise ToolArgumentError(f"{name} must use YYYY-MM-DD format.")
    return parsed


def _validate_arguments(tool_name, arguments):
    if not isinstance(arguments, dict):
        raise ToolArgumentError("Tool arguments must be a JSON object.")

    allowed = TOOL_ARGUMENTS[tool_name]
    unknown = set(arguments) - allowed
    if unknown:
        raise ToolArgumentError(
            f"Unsupported tool argument(s): {', '.join(sorted(unknown))}."
        )

    if "limit" in arguments:
        limit = arguments["limit"]
        if (
            isinstance(limit, bool)
            or not isinstance(limit, int)
            or not 1 <= limit <= MAX_RANKING_RESULTS
        ):
            raise ToolArgumentError(
                f"limit must be an integer from 1 to {MAX_RANKING_RESULTS}."
            )


def _scoped_data(
    arguments,
    context,
    *,
    ignore_store=False,
    ignore_family=False,
):
    data = context.forecast_data
    if data.empty:
        return data.copy()

    data_start = pd.Timestamp(data["sales_date"].min()).date()
    data_end = pd.Timestamp(data["sales_date"].max()).date()
    requested_start = (
        _parse_tool_date(arguments["start_date"], "start_date")
        if "start_date" in arguments
        else context.start_date
    )
    requested_end = (
        _parse_tool_date(arguments["end_date"], "end_date")
        if "end_date" in arguments
        else context.end_date
    )
    requested_start = data_start if requested_start is None else requested_start
    requested_end = data_end if requested_end is None else requested_end

    if requested_start > requested_end:
        raise ToolArgumentError(
            "start_date must not be after end_date."
        )
    if requested_start < data_start or requested_end > data_end:
        raise ToolArgumentError(
            "Requested dates fall outside the available forecast period."
        )

    scope_start = context.start_date or data_start
    scope_end = context.end_date or data_end
    effective_start = max(requested_start, scope_start)
    effective_end = min(requested_end, scope_end)

    if effective_start > effective_end:
        return data.iloc[0:0].copy()

    selected_store = context.store_nbr
    if not ignore_store and "store_nbr" in arguments:
        requested_store = arguments["store_nbr"]
        _validate_store_id(requested_store, data)
        if selected_store is not None and requested_store != selected_store:
            return data.iloc[0:0].copy()
        selected_store = requested_store
    if ignore_store:
        selected_store = ALL_STORES
    elif selected_store is None:
        selected_store = ALL_STORES

    selected_family = context.family_name
    if not ignore_family and "family_name" in arguments:
        requested_family = arguments["family_name"]
        _validate_family_name(requested_family, data)
        if (
            selected_family is not None
            and requested_family != selected_family
        ):
            return data.iloc[0:0].copy()
        selected_family = requested_family
    if ignore_family:
        selected_family = ALL_FAMILIES
    elif selected_family is None:
        selected_family = ALL_FAMILIES

    return apply_forecast_filters(
        data,
        effective_start,
        effective_end,
        selected_store=selected_store,
        selected_family=selected_family,
    )


def _serialize_records(data, columns):
    records = data[columns].to_dict(orient="records")
    return [
        {
            key: _json_value(value)
            for key, value in row.items()
        }
        for row in records
    ]


def _json_value(value):
    if isinstance(value, (pd.Timestamp, datetime, date)):
        return value.isoformat()
    if isinstance(value, np.generic):
        value = value.item()
    if pd.isna(value):
        return None
    return value


def _scope_metadata(data):
    if data.empty:
        return {
            "start_date": None,
            "end_date": None,
            "record_count": 0,
        }
    return {
        "start_date": pd.Timestamp(data["sales_date"].min()).date().isoformat(),
        "end_date": pd.Timestamp(data["sales_date"].max()).date().isoformat(),
        "record_count": int(len(data)),
    }


def _limit(arguments):
    return arguments.get("limit", MAX_RANKING_RESULTS)


def _get_forecast_summary(arguments, context):
    data = _scoped_data(arguments, context)
    return {
        "scope": _scope_metadata(data),
        "total_predicted_sales": float(data["predicted_sales"].sum()),
        "store_count": int(data["store_nbr"].nunique()),
        "family_count": int(data["family_name"].nunique()),
        "forecast_days": int(data["sales_date"].nunique()),
    }


def _get_daily_forecast(arguments, context):
    data = _scoped_data(arguments, context)
    summary = daily_forecast_summary(data)
    return {
        "scope": _scope_metadata(data),
        "daily_forecast": _serialize_records(
            summary,
            ["sales_date", "predicted_sales"],
        ),
    }


def _get_store_ranking(arguments, context, descending):
    data = _scoped_data(arguments, context, ignore_store=True)
    summary = store_forecast_totals(data)
    if not descending:
        summary = summary.sort_values(
            "predicted_sales",
            ascending=True,
        )
    summary = summary.head(_limit(arguments))
    return {
        "scope": _scope_metadata(data),
        "stores": _serialize_records(
            summary,
            ["store_nbr", "predicted_sales"],
        ),
    }


def _get_family_ranking(arguments, context, descending):
    data = _scoped_data(arguments, context, ignore_family=True)
    summary = product_family_forecast_totals(data)
    if not descending:
        summary = summary.sort_values(
            "predicted_sales",
            ascending=True,
        )
    summary = summary.head(_limit(arguments))
    return {
        "scope": _scope_metadata(data),
        "families": _serialize_records(
            summary,
            ["family_name", "predicted_sales"],
        ),
    }


def _get_store_performance(arguments, context):
    data = _scoped_data(arguments, context)
    summary = aggregate_store_performance(data).head(_limit(arguments))
    columns = [
        "rank",
        "store_nbr",
        "total_predicted_sales",
        "average_record_sales",
        "forecast_records",
        "forecast_days",
        "product_families",
        "sales_share_percent",
    ]
    return {
        "scope": _scope_metadata(data),
        "stores": _serialize_records(summary, columns),
    }


def _get_family_performance(arguments, context):
    data = _scoped_data(arguments, context)
    summary = aggregate_product_family_performance(data).head(_limit(arguments))
    columns = [
        "rank",
        "product_family_id",
        "family_name",
        "total_predicted_sales",
        "average_record_sales",
        "forecast_records",
        "forecast_days",
        "stores",
        "sales_share_percent",
    ]
    return {
        "scope": _scope_metadata(data),
        "families": _serialize_records(summary, columns),
    }


def _get_feature_importance(arguments, context):
    importance, error = load_feature_importance()
    if error is not None or importance.empty:
        return {
            "available": False,
            "message": "Global model feature importance is unavailable.",
        }
    return {
        "available": True,
        "interpretation": (
            "Global model feature importance is model-level association, "
            "not causation."
        ),
        "features": _serialize_records(
            importance.head(MAX_RANKING_RESULTS),
            ["feature", "importance"],
        ),
    }


def _get_validation_metrics(arguments, context):
    return {
        "period_type": "historical chronological holdout",
        "training_period": {
            "start_date": VALIDATION_METADATA["training_start"].date().isoformat(),
            "end_date": VALIDATION_METADATA["training_end"].date().isoformat(),
        },
        "validation_period": {
            "start_date": VALIDATION_METADATA["validation_start"].date().isoformat(),
            "end_date": VALIDATION_METADATA["validation_end"].date().isoformat(),
            "record_count": VALIDATION_METADATA["record_count"],
        },
        "metrics": {
            "mae": VALIDATION_METADATA["mae"],
            "rmse": VALIDATION_METADATA["rmse"],
            "wape_percent": VALIDATION_METADATA["wape"],
        },
        "note": (
            "Historical holdout metrics; not future forecast accuracy "
            "or model confidence."
        ),
    }


COMMON_FILTER_PROPERTIES = {
    "start_date": {
        "type": "string",
        "format": "date",
        "description": "Optional ISO date; narrows the active date scope.",
    },
    "end_date": {
        "type": "string",
        "format": "date",
        "description": "Optional ISO date; narrows the active date scope.",
    },
    "store_nbr": {
        "type": "integer",
        "description": "Optional known store ID within active scope.",
    },
    "family_name": {
        "type": "string",
        "description": "Optional exact known product-family name.",
    },
}

RANKING_LIMIT_PROPERTY = {
    "limit": {
        "type": "integer",
        "minimum": 1,
        "maximum": MAX_RANKING_RESULTS,
        "description": "Number of results, from 1 to 10.",
    }
}


def _schema(name, description, properties):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": [],
                "additionalProperties": False,
            },
        },
    }


_STORE_RANK_PROPERTIES = {
    key: value
    for key, value in COMMON_FILTER_PROPERTIES.items()
    if key != "store_nbr"
}
_FAMILY_RANK_PROPERTIES = {
    key: value
    for key, value in COMMON_FILTER_PROPERTIES.items()
    if key != "family_name"
}

TOOL_DEFINITIONS = [
    _schema(
        "get_forecast_summary",
        "Summarize forecast sales and coverage within the active filters.",
        COMMON_FILTER_PROPERTIES,
    ),
    _schema(
        "get_daily_forecast",
        "Return daily forecast totals within the active filters.",
        COMMON_FILTER_PROPERTIES,
    ),
    _schema(
        "get_top_stores",
        "Return leading stores; ignore the active store filter but respect other active filters.",
        {**_STORE_RANK_PROPERTIES, **RANKING_LIMIT_PROPERTY},
    ),
    _schema(
        "get_bottom_stores",
        "Return lowest stores; ignore the active store filter but respect other active filters.",
        {**_STORE_RANK_PROPERTIES, **RANKING_LIMIT_PROPERTY},
    ),
    _schema(
        "get_top_families",
        "Return leading product families; ignore the active family filter but respect other active filters.",
        {**_FAMILY_RANK_PROPERTIES, **RANKING_LIMIT_PROPERTY},
    ),
    _schema(
        "get_bottom_families",
        "Return lowest product families; ignore the active family filter but respect other active filters.",
        {**_FAMILY_RANK_PROPERTIES, **RANKING_LIMIT_PROPERTY},
    ),
    _schema(
        "get_store_performance",
        "Return store performance metrics within the active filters.",
        {**COMMON_FILTER_PROPERTIES, **RANKING_LIMIT_PROPERTY},
    ),
    _schema(
        "get_family_performance",
        "Return product-family performance metrics within the active filters.",
        {**COMMON_FILTER_PROPERTIES, **RANKING_LIMIT_PROPERTY},
    ),
    _schema(
        "get_feature_importance",
        "Return global Random Forest feature importance; this is not causal evidence.",
        {},
    ),
    _schema(
        "get_validation_metrics",
        "Return verified historical chronological holdout metrics, not future accuracy.",
        {},
    ),
]

TOOL_ARGUMENTS = {
    "get_forecast_summary": set(COMMON_FILTER_PROPERTIES),
    "get_daily_forecast": set(COMMON_FILTER_PROPERTIES),
    "get_top_stores": set(_STORE_RANK_PROPERTIES) | {"limit"},
    "get_bottom_stores": set(_STORE_RANK_PROPERTIES) | {"limit"},
    "get_top_families": set(_FAMILY_RANK_PROPERTIES) | {"limit"},
    "get_bottom_families": set(_FAMILY_RANK_PROPERTIES) | {"limit"},
    "get_store_performance": set(COMMON_FILTER_PROPERTIES) | {"limit"},
    "get_family_performance": set(COMMON_FILTER_PROPERTIES) | {"limit"},
    "get_feature_importance": set(),
    "get_validation_metrics": set(),
}

TOOL_HANDLERS = {
    "get_forecast_summary": _get_forecast_summary,
    "get_daily_forecast": _get_daily_forecast,
    "get_top_stores": lambda arguments, context: _get_store_ranking(
        arguments,
        context,
        descending=True,
    ),
    "get_bottom_stores": lambda arguments, context: _get_store_ranking(
        arguments,
        context,
        descending=False,
    ),
    "get_top_families": lambda arguments, context: _get_family_ranking(
        arguments,
        context,
        descending=True,
    ),
    "get_bottom_families": lambda arguments, context: _get_family_ranking(
        arguments,
        context,
        descending=False,
    ),
    "get_store_performance": _get_store_performance,
    "get_family_performance": _get_family_performance,
    "get_feature_importance": _get_feature_importance,
    "get_validation_metrics": _get_validation_metrics,
}


def get_tool_definitions():
    """Return a detached copy of the JSON-schema tool allowlist."""

    return json.loads(json.dumps(TOOL_DEFINITIONS))


def execute_tool(tool_name, arguments, context):
    """Validate, execute and JSON-normalize one registered data tool."""

    if tool_name not in TOOL_HANDLERS:
        raise UnknownToolError("Requested tool is not registered.")
    _validate_arguments(tool_name, arguments)

    result = TOOL_HANDLERS[tool_name](arguments, context)
    try:
        return json.loads(
            json.dumps(
                result,
                allow_nan=False,
                default=_json_value,
            )
        )
    except (TypeError, ValueError) as error:
        raise ToolExecutionError(
            "Tool result could not be safely serialized."
        ) from error


def parse_tool_arguments(raw_arguments):
    """Parse JSON tool arguments and require an object value."""

    if isinstance(raw_arguments, dict):
        return raw_arguments
    if not isinstance(raw_arguments, str):
        raise ToolArgumentError("Tool arguments must be a JSON object.")
    try:
        arguments = json.loads(raw_arguments)
    except json.JSONDecodeError as error:
        raise ToolArgumentError("Tool arguments are malformed JSON.") from error
    if not isinstance(arguments, dict):
        raise ToolArgumentError("Tool arguments must be a JSON object.")
    return arguments
