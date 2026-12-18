"""Service, department, project, and monthly cloud cost analysis."""

from typing import Any, Dict, Optional

import pandas as pd

from .config import AnalysisConfig
from .utils import choose_cost_column, numeric_costs, resolved_config, validate_dataframe


def _group_cost(df: pd.DataFrame, group_column: Optional[str], cost_column: str) -> pd.DataFrame:
    if not group_column or group_column not in df.columns:
        return pd.DataFrame(columns=[group_column or "dimension", "total_cost", "percentage_contribution"])
    work = pd.DataFrame({"dimension": df[group_column].fillna("Unknown"), "cost": numeric_costs(df, cost_column)})
    result = work.groupby("dimension", dropna=False)["cost"].sum(min_count=1).reset_index(name="total_cost")
    total = result["total_cost"].sum()
    result["percentage_contribution"] = result["total_cost"].div(total).mul(100) if total else 0.0
    result = result.sort_values("total_cost", ascending=False).reset_index(drop=True)
    result.rename(columns={"dimension": group_column}, inplace=True)
    return result


def analyze_cloud_costs(df: pd.DataFrame, config: Optional[AnalysisConfig] = None) -> Dict[str, Any]:
    """Return cost breakdowns and highest-cost entities."""

    validate_dataframe(df)
    config = resolved_config(config)
    cost_column = choose_cost_column(df, config.cost_column)
    if cost_column is None:
        empty = pd.DataFrame()
        return {"cost_column": None, "service_costs": empty, "department_costs": empty,
                "project_costs": empty, "monthly_costs": empty, "highest_cost_service": None,
                "highest_cost_department": None, "highest_cost_project": None}

    service = _group_cost(df, config.service_column, cost_column)
    department = _group_cost(df, config.department_column, cost_column)
    project = _group_cost(df, config.project_column, cost_column)
    date_column = config.date_column or next((c for c in ("ChargePeriodStart", "BillingPeriodStart", "Date") if c in df.columns), None)
    if date_column:
        dates = pd.to_datetime(df[date_column], errors="coerce", utc=True)
        monthly_input = pd.DataFrame({"month": dates.dt.tz_localize(None).dt.to_period("M").astype("string"), "cost": numeric_costs(df, cost_column)})
        monthly = monthly_input.dropna(subset=["month"]).groupby("month", as_index=False)["cost"].sum(min_count=1).rename(columns={"cost": "total_cost"})
        monthly["month_over_month_change"] = monthly["total_cost"].pct_change().mul(100)
    else:
        monthly = pd.DataFrame(columns=["month", "total_cost", "month_over_month_change"])
    return {
        "cost_column": cost_column,
        "service_costs": service,
        "department_costs": department,
        "project_costs": project,
        "monthly_costs": monthly,
        "highest_cost_service": service.iloc[0].to_dict() if not service.empty else None,
        "highest_cost_department": department.iloc[0].to_dict() if not department.empty else None,
        "highest_cost_project": project.iloc[0].to_dict() if not project.empty else None,
    }
