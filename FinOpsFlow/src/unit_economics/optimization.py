"""Evidence-based optimization recommendations and conservative savings totals."""

from typing import Any, Optional
import pandas as pd

from .config import AnalysisConfig, OptimizationConfig
from .resource_detection import detect_underutilized_resources
from .utils import analysis_cost_column, resolved_config, validate_dataframe


RECOMMENDATION_COLUMNS = ["resource_or_service", "current_cost", "identified_issue", "recommended_action", "priority", "reason", "estimated_monthly_savings", "estimated_annual_savings", "assumptions"]


def generate_optimization_recommendations(df: pd.DataFrame, config: Optional[OptimizationConfig] = None, analysis_config: Optional[AnalysisConfig] = None) -> pd.DataFrame:
    """Generate deduplicated recommendations; unsupported savings are left null."""
    validate_dataframe(df)
    cfg = config or OptimizationConfig()
    acfg = resolved_config(analysis_config)
    cost_column = analysis_cost_column(df, acfg)
    if cost_column is None or df.empty:
        return pd.DataFrame(columns=RECOMMENDATION_COLUMNS)
    detected = detect_underutilized_resources(df, cfg.thresholds, acfg)
    rows = []
    for _, item in detected.iterrows():
        key = item["resource_id"] if pd.notna(item["resource_id"]) and not item["missing_resource_id"] else item["service_name"]
        key = str(key) if pd.notna(key) else "Unknown"
        cost = float(item["billed_cost"]) if pd.notna(item["billed_cost"]) else 0.0
        status = item.get("optimization_status", "")
        if status == "Potentially underutilized":
            issue, action, priority, reason, percent = "Utilization metric breaches configured threshold", "Validate workload requirements and evaluate rightsizing or scheduling", "High", item["reason"], cfg.rightsizing_savings_percent
        elif item["missing_resource_id"]:
            issue, action, priority, reason, percent = "Resource identifier is missing", "Resolve ownership/resource mapping before optimization", "High", item["reason"], None
        elif item["high_cost_flag"]:
            issue, action, priority, reason, percent = "High billed-cost resource requires review", "Investigate service, resource ownership, usage pattern, and telemetry", "Medium", item["reason"], None
        else:
            continue
        monthly = cost * percent / 100 if percent is not None else None
        rows.append({"resource_or_service": key, "current_cost": cost, "identified_issue": issue, "recommended_action": action, "priority": priority, "reason": reason, "estimated_monthly_savings": monthly, "estimated_annual_savings": monthly * 12 if monthly is not None else None, "assumptions": f"{percent:g}% illustrative assumption; not guaranteed." if percent is not None else "Insufficient evidence for a defensible savings estimate."})
    return pd.DataFrame(rows, columns=RECOMMENDATION_COLUMNS).drop_duplicates("resource_or_service", ignore_index=True)


def calculate_potential_savings(recommendations: pd.DataFrame, total_monthly_cloud_cost: Optional[float] = None) -> dict[str, Any]:
    """Sum one row per resource/service and ignore missing savings estimates."""
    validate_dataframe(recommendations)
    if recommendations.empty or "estimated_monthly_savings" not in recommendations:
        monthly = 0.0
    else:
        unique = recommendations.drop_duplicates("resource_or_service")
        monthly = float(pd.to_numeric(unique["estimated_monthly_savings"], errors="coerce").fillna(0).sum())
    return {"total_potential_monthly_savings": monthly, "total_potential_annual_savings": monthly * 12, "total_potential_savings_percentage": (monthly / total_monthly_cloud_cost * 100 if total_monthly_cloud_cost and total_monthly_cloud_cost > 0 else None), "assumption": "Deduplicated by resource_or_service; null savings are excluded and all estimates are non-guaranteed."}
