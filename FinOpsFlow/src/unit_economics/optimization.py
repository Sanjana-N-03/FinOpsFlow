"""Rule-based cost optimization recommendations and savings estimates."""

from typing import Any, Dict, Optional

import pandas as pd

from .config import AnalysisConfig, OptimizationConfig
from .resource_detection import detect_underutilized_resources
from .utils import choose_cost_column, numeric_costs, resolved_config, validate_dataframe


def generate_optimization_recommendations(
    df: pd.DataFrame,
    config: Optional[OptimizationConfig] = None,
    analysis_config: Optional[AnalysisConfig] = None,
) -> pd.DataFrame:
    """Generate one recommendation per resource to prevent double-counting."""

    validate_dataframe(df)
    config = config or OptimizationConfig()
    analysis_config = resolved_config(analysis_config)
    cost_column = choose_cost_column(df, analysis_config.cost_column)
    columns = ["resource_or_service", "current_monthly_cost", "identified_issue", "suggested_optimization", "estimated_monthly_savings", "estimated_annual_savings", "priority", "explanation"]
    if cost_column is None or df.empty:
        return pd.DataFrame(columns=columns)
    detected = detect_underutilized_resources(df, config.thresholds, analysis_config)
    recommendations = []
    for _, row in detected.iterrows():
        cost = float(row["monthly_cost"]) if pd.notna(row["monthly_cost"]) else 0.0
        status = row["optimization_status"]
        if status == "Potentially underutilized":
            percent, issue, suggestion, priority = config.rightsizing_savings_percent, "Low utilization", "Rightsize or schedule the resource after validating workload requirements.", "High"
        elif status == "Cost review candidate":
            percent, issue, suggestion, priority = config.expensive_service_savings_percent, "Utilization data unavailable for a cost-bearing resource", "Collect utilization telemetry and review resource ownership before changing it.", "Medium"
        else:
            continue
        savings = cost * percent / 100
        name = row["resource_id"] if pd.notna(row["resource_id"]) and row["resource_id"] else row["cloud_service"]
        recommendations.append({
            "resource_or_service": name if pd.notna(name) else "Unknown",
            "current_monthly_cost": cost,
            "identified_issue": issue,
            "suggested_optimization": suggestion,
            "estimated_monthly_savings": savings,
            "estimated_annual_savings": savings * 12,
            "priority": priority,
            "explanation": "Savings are illustrative estimates based on configurable assumptions, not guaranteed reductions.",
        })
    result = pd.DataFrame(recommendations, columns=columns)
    if result.empty:
        return result
    return result.drop_duplicates(subset=["resource_or_service"], keep="first").reset_index(drop=True)


def calculate_potential_savings(recommendations: pd.DataFrame, total_monthly_cloud_cost: Optional[float] = None) -> Dict[str, Any]:
    """Aggregate recommendation savings and percentage without double-counting."""

    validate_dataframe(recommendations)
    if recommendations.empty:
        monthly = 0.0
    else:
        deduped = recommendations.drop_duplicates(subset=["resource_or_service"])
        monthly = float(pd.to_numeric(deduped["estimated_monthly_savings"], errors="coerce").fillna(0).sum())
    annual = monthly * 12
    percentage = (monthly / total_monthly_cloud_cost * 100) if total_monthly_cloud_cost and total_monthly_cloud_cost > 0 else None
    return {"total_potential_monthly_savings": monthly, "total_potential_annual_savings": annual,
            "total_potential_savings_percentage": percentage,
            "assumption": "Recommendations are deduplicated by resource_or_service; savings are estimates."}
