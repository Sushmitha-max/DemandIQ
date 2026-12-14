import pandas as pd
import streamlit as st

from src.data.mysql_connection import create_connection


@st.cache_data(ttl=3600)
def load_family_mapping():
    """Load product-family names from MySQL or return an empty fallback."""

    connection = None
    cursor = None

    try:
        connection = create_connection()

        if connection is None:
            st.warning(
                "Product family names could not be loaded from "
                "MySQL. Using family IDs instead."
            )
            return pd.DataFrame(
                columns=["product_family_id", "family_name"]
            )

        cursor = connection.cursor()
        cursor.execute(
            """
            SELECT product_family_id, family_name
            FROM product_families
            ORDER BY product_family_id
            """
        )

        rows = cursor.fetchall()
        mapping = pd.DataFrame(
            rows,
            columns=["product_family_id", "family_name"],
        )

        return mapping

    except Exception as error:
        st.warning(
            "Product family names could not be loaded from "
            "MySQL. Using family IDs instead. "
            f"Details: {error}"
        )
        return pd.DataFrame(
            columns=["product_family_id", "family_name"]
        )

    finally:
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                pass

        if connection is not None:
            try:
                if hasattr(connection, "is_connected"):
                    if connection.is_connected():
                        connection.close()
                else:
                    connection.close()
            except Exception:
                pass


def merge_family_names(forecast_data, family_mapping):
    """Merge names when available and preserve the existing ID fallback."""

    forecast_records = forecast_data.copy()
    mapping = family_mapping.copy()

    if not mapping.empty:
        mapping["product_family_id"] = pd.to_numeric(
            mapping["product_family_id"],
            errors="coerce",
        ).astype("Int64")
        mapping = mapping.dropna(
            subset=["product_family_id"]
        )
        mapping["product_family_id"] = (
            mapping["product_family_id"].astype("int64")
        )

        forecast_records = forecast_records.merge(
            mapping,
            on="product_family_id",
            how="left",
        )

    if "family_name" not in forecast_records.columns:
        forecast_records["family_name"] = (
            "Family "
            + forecast_records["product_family_id"].astype(str)
        )

    forecast_records["family_name"] = (
        forecast_records["family_name"].fillna(
            "Family "
            + forecast_records["product_family_id"].astype(str)
        )
    )

    return forecast_records
