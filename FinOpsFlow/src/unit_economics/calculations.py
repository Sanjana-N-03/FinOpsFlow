"""Unit economics KPI calculations."""

from typing import Any, Dict, Optional

import pandas as pd

from .config import AnalysisConfig
from .utils import (
    available_value,
    choose_cost_column,
    numeric_costs,
    resolved_config,
    safe_ratio,
    validate_dataframe,
)


def _metric(value: Optional[float], formula: str, assumption: str) -> Dict[str, Any]:
    return {
        "value": value,
        "status": "available" if value is not None else "unavailable",
        "formula": formula,
        "assumption": assumption,
    }


def calculate_unit_economics(
    df: pd.DataFrame, config: Optional[AnalysisConfig] = None
) -> Dict[str, Any]:
    """Calculate unit economics without inventing absent business measures.

    Returns a dictionary whose metric values are ``None`` with an
    ``unavailable`` status when a required source column is absent.
    """

    validate_dataframe(df)
    config = resolved_config(config)
    cost_column = choose_cost_column(df, config.cost_column)
    base = {"cost_column": cost_column, "row_count": len(df)}
    if cost_column is None:
        unavailable = _metric(None, "Not calculable", "No recognized cost column exists.")
        return {**base, "total_cloud_cost": unavailable, "cost_per_customer": unavailable,
                "cost_per_order": unavailable, "cost_per_transaction": unavailable,
                "average_monthly_cloud_cost": unavailable, "average_cost_per_department": unavailable,
                "average_cost_per_project": unavailable, "cost_per_cloud_service": unavailable}

    costs = numeric_costs(df, cost_column)
    total = float(costs.sum(min_count=1)) if costs.notna().any() else None
    months = None
    date_column = config.date_column or next(
        (c for c in ("ChargePeriodStart", "BillingPeriodStart", "Date") if c in df.columns), None
    )
    if date_column:
        dates = pd.to_datetime(df[date_column], errors="coerce", utc=True)
        months = int(dates.dt.tz_localize(None).dt.to_period("M").dropna().nunique())
    months = months if months and months > 0 else None

    def ratio_metric(column: Optional[str], label: str) -> Dict[str, Any]:
        count = available_value(df, column)
        return _metric(safe_ratio(total, count) if total is not None else None,
                       f"Total Cloud Cost / Unique {label}",
                       f"Uses configured {label} column only; missing columns are unavailable.")

    service_avg = None
    if config.service_column in df.columns and total is not None:
        service_avg = safe_ratio(total, df[config.service_column].dropna().nunique())
    department_avg = None
    department_count = available_value(df, config.department_column)
    if total is not None:
        department_avg = safe_ratio(total, department_count)
    project_avg = safe_ratio(total, available_value(df, config.project_column)) if total is not None else None
    return {
        **base,
        "total_cloud_cost": _metric(total, "Sum of valid cost values", "Invalid cost values are excluded from the sum."),
        "cost_per_customer": ratio_metric(config.customer_column, "Customer"),
        "cost_per_order": ratio_metric(config.order_column, "Order"),
        "cost_per_transaction": ratio_metric(config.transaction_column, "Transaction"),
        "average_monthly_cloud_cost": _metric(safe_ratio(total, months) if total is not None else None,
            "Total Cloud Cost / Number of distinct valid months", "Date column is auto-detected or configured."),
        "average_cost_per_department": _metric(department_avg, "Total Cloud Cost / Unique departments",
            "Requires a configured department column."),
        "average_cost_per_project": _metric(project_avg, "Total Cloud Cost / Unique projects",
            "Requires a configured project column."),
        "cost_per_cloud_service": _metric(service_avg, "Total Cloud Cost / Unique cloud services",
            "Uses the configured service column."),
    }
