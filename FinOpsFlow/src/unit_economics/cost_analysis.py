"""Reusable billed-spend, effective-cost, and cost-distribution analysis."""

from typing import Any, Optional
import pandas as pd

from .config import AnalysisConfig
from .utils import analysis_cost_column, first_date_column, numeric_costs, resolved_config, tag_series, validate_dataframe


def _group(label: str, values: Optional[pd.Series], cost: pd.Series, total: float) -> pd.DataFrame:
    if values is None:
        return pd.DataFrame(columns=[label, "total_billed_cost", "percentage_contribution"])
    work = pd.DataFrame({label: values.fillna("Unknown").astype(str), "cost": cost})
    out = work.groupby(label, dropna=False)["cost"].sum(min_count=1).reset_index(name="total_billed_cost")
    out["percentage_contribution"] = out["total_billed_cost"].div(total).mul(100) if total else 0.0
    return out.sort_values("total_billed_cost", ascending=False, ignore_index=True)


def _series(df: pd.DataFrame, column: Optional[str]) -> Optional[pd.Series]:
    return df[column] if column and column in df.columns else None


def analyze_cloud_costs(df: pd.DataFrame, config: Optional[AnalysisConfig] = None) -> dict[str, Any]:
    """Analyze billed spend and retain EffectiveCost as a separate comparison."""
    validate_dataframe(df)
    cfg = resolved_config(config)
    billed_col = analysis_cost_column(df, cfg)
    effective_col = cfg.effective_cost_column if cfg.effective_cost_column in df.columns else None
    billed = numeric_costs(df, billed_col) if billed_col else pd.Series(index=df.index, dtype=float)
    effective = numeric_costs(df, effective_col) if effective_col else pd.Series(index=df.index, dtype=float)
    total = float(billed.sum(min_count=1)) if billed.notna().any() else 0.0
    result: dict[str, Any] = {
        "billed_cost_column": billed_col,
        "effective_cost_column": effective_col,
        "total_billed_cost": total,
        "total_effective_cost": float(effective.sum(min_count=1)) if effective.notna().any() else None,
        "negative_billed_record_count": int((billed < 0).sum()),
    }
    if result["total_effective_cost"] is not None:
        result["effective_minus_billed"] = result["total_effective_cost"] - total
    for key, label, values in (
        ("service_costs", cfg.service_column, _series(df, cfg.service_column)),
        ("service_category_costs", cfg.service_category_column, _series(df, cfg.service_category_column)),
        ("region_costs", cfg.region_column, _series(df, cfg.region_column)),
        ("sub_account_costs", cfg.sub_account_column, _series(df, cfg.sub_account_column)),
        ("application_costs", "application", tag_series(df, cfg, "application")),
        ("business_unit_costs", "business_unit", tag_series(df, cfg, "business_unit")),
        ("department_costs", cfg.department_column, _series(df, cfg.department_column)),
        ("charge_category_costs", "ChargeCategory", _series(df, "ChargeCategory")),
    ):
        result[key] = _group(label or "dimension", values, billed, total)

    resource_columns = [c for c in (cfg.resource_id_column, cfg.resource_name_column, cfg.resource_type_column, cfg.service_column, cfg.service_category_column, cfg.region_column) if c in df.columns]
    if resource_columns:
        resource = df[resource_columns].copy()
        resource["billed_cost"] = billed
        resource["effective_cost"] = effective
        resource["consumed_quantity"] = pd.to_numeric(df["ConsumedQuantity"], errors="coerce") if "ConsumedQuantity" in df else pd.Series(index=df.index, dtype=float)
        resource["consumed_unit"] = df["ConsumedUnit"] if "ConsumedUnit" in df else pd.Series(index=df.index, dtype=object)
        resource = resource.groupby(resource_columns, dropna=False, as_index=False).agg({"billed_cost": "sum", "effective_cost": "sum", "consumed_quantity": "sum", "consumed_unit": "first"})
        resource["percentage_contribution"] = resource["billed_cost"].div(total).mul(100) if total else 0.0
        result["resource_costs"] = resource.sort_values("billed_cost", ascending=False, ignore_index=True)
    else:
        result["resource_costs"] = pd.DataFrame()
    date_column = first_date_column(df, cfg)
    if date_column:
        dates = pd.to_datetime(df[date_column], errors="coerce", utc=True).dt.tz_localize(None).dt.to_period("M").astype("string")
        result["monthly_costs"] = pd.DataFrame({"billing_period": dates, "billed_cost": billed}).dropna(subset=["billing_period"]).groupby("billing_period", as_index=False)["billed_cost"].sum()
    else:
        result["monthly_costs"] = pd.DataFrame(columns=["billing_period", "billed_cost"])
    return result
