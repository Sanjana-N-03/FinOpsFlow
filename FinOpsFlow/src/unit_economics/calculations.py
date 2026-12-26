"""Unit-economics KPIs with explicit unavailable metrics."""

from typing import Any, Optional
import pandas as pd

from .config import AnalysisConfig
from .utils import analysis_cost_column, available_value, first_date_column, numeric_costs, resolved_config, safe_ratio, tag_series, validate_dataframe


def _metric(value: Optional[float], formula: str, assumption: str) -> dict[str, Any]:
    return {"value": value, "status": "available" if value is not None else "unavailable", "formula": formula, "assumption": assumption}


def calculate_unit_economics(df: pd.DataFrame, config: Optional[AnalysisConfig] = None) -> dict[str, Any]:
    """Return billed unit-economics metrics; customer/order/transaction metrics are not fabricated."""
    validate_dataframe(df)
    cfg = resolved_config(config)
    billed_column = analysis_cost_column(df, cfg)
    total = None
    if billed_column:
        costs = numeric_costs(df, billed_column)
        total = float(costs.sum(min_count=1)) if costs.notna().any() else None

    def ratio(column: Optional[str], label: str) -> dict[str, Any]:
        return _metric(safe_ratio(total, available_value(df, column)), f"Billed cost / unique {label}", f"Requires {label} identifiers; absent columns are unavailable.")

    date_column = first_date_column(df, cfg)
    months = None
    if date_column:
        dates = pd.to_datetime(df[date_column], errors="coerce", utc=True)
        months = int(dates.dropna().dt.tz_localize(None).dt.to_period("M").nunique())
    application = tag_series(df, cfg, "application")
    business_unit = tag_series(df, cfg, "business_unit")
    service_count = available_value(df, cfg.service_column)
    sub_count = available_value(df, cfg.sub_account_column)
    return {
        "cost_column": billed_column,
        "row_count": len(df),
        "total_cloud_cost": _metric(total, "sum(BilledCost)", "Negative credits and adjustments are included."),
        "cost_per_sub_account": ratio(cfg.sub_account_column, "sub-account"),
        "cost_per_application": _metric(safe_ratio(total, application.dropna().nunique()) if application is not None else None, "billed cost / unique application tag", "Application is available only when parsed from Tags."),
        "average_cost_per_billing_period": _metric(safe_ratio(total, months), "billed cost / distinct billing month", "Uses the first available configured billing date."),
        "average_monthly_cloud_cost": _metric(safe_ratio(total, months), "billed cost / distinct billing month", "Backward-compatible alias for average_cost_per_billing_period."),
        "cost_per_service": _metric(safe_ratio(total, service_count), "billed cost / unique service", "Uses ServiceName."),
        "cost_per_business_unit": _metric(safe_ratio(total, business_unit.dropna().nunique()) if business_unit is not None else None, "billed cost / unique business_unit tag", "Business unit is available only when parsed from Tags."),
        "cost_per_customer": ratio(cfg.customer_column, "customer"),
        "cost_per_order": ratio(cfg.order_column, "order"),
        "cost_per_transaction": ratio(cfg.transaction_column, "transaction"),
        "average_cost_per_department": ratio(cfg.department_column, "department"),
        "average_cost_per_project": ratio(cfg.project_column, "project"),
    }
