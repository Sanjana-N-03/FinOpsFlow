"""Detection of potentially underutilized or high-cost resources."""

from typing import Optional

import numpy as np
import pandas as pd

from .config import AnalysisConfig, ThresholdConfig
from .utils import choose_cost_column, numeric_costs, resolved_config, validate_dataframe


def detect_underutilized_resources(
    df: pd.DataFrame,
    thresholds: Optional[ThresholdConfig] = None,
    config: Optional[AnalysisConfig] = None,
) -> pd.DataFrame:
    """Classify resources using available utilization data only.

    Without utilization columns, rows are labelled ``Cost review candidate``;
    high cost is not treated as proof of underutilization.
    """

    validate_dataframe(df)
    thresholds = thresholds or ThresholdConfig()
    config = resolved_config(config)
    cost_column = choose_cost_column(df, config.cost_column)
    if cost_column is None or df.empty:
        return pd.DataFrame(columns=["resource_id", "cloud_service", "department", "project", "monthly_cost", "optimization_status", "reason"])
    work = pd.DataFrame({
        "resource_id": df.get(config.resource_id_column, pd.Series(index=df.index, dtype="object")),
        "cloud_service": df.get(config.service_column, pd.Series(index=df.index, dtype="object")),
        "department": df.get(config.department_column, pd.Series(index=df.index, dtype="object")),
        "project": df.get(config.project_column, pd.Series(index=df.index, dtype="object")),
        "monthly_cost": numeric_costs(df, cost_column),
    }, index=df.index)
    utilization = {name: next((c for c in candidates if c in df.columns), None) for name, candidates in {
        "cpu": ("CPUUtilization", "CPUUtilizationPercent", "CpuUtilization"),
        "memory": ("MemoryUtilization", "MemoryUtilizationPercent", "MemUtilization"),
        "storage": ("StorageUtilization", "StorageUtilizationPercent"),
        "network": ("NetworkUtilization", "NetworkUtilizationPercent"),
    }.items()}
    thresholds_by_metric = {"cpu": thresholds.cpu_below_percent, "memory": thresholds.memory_below_percent,
                            "storage": thresholds.storage_below_percent, "network": thresholds.network_below_percent}
    for metric, column in utilization.items():
        if column:
            work[metric] = pd.to_numeric(df[column], errors="coerce")
    work["_group_key"] = work["resource_id"].where(
        work["resource_id"].notna() & work["resource_id"].astype(str).ne(""),
        work["cloud_service"],
    ).fillna("Unknown")
    aggregation = {"resource_id": "first", "cloud_service": "first", "department": "first", "project": "first", "monthly_cost": "sum"}
    aggregation.update({metric: "mean" for metric, column in utilization.items() if column})
    work = work.groupby("_group_key", as_index=False).agg(aggregation)
    positive_costs = work.loc[work["monthly_cost"] > 0, "monthly_cost"]
    high_cost_cutoff = positive_costs.quantile(thresholds.high_cost_percentile) if not positive_costs.empty else np.inf
    reasons = []
    statuses = []
    for index in work.index:
        low = []
        for metric, column in utilization.items():
            if column and pd.notna(work.at[index, metric]) and work.at[index, metric] < thresholds_by_metric[metric]:
                low.append(f"{metric} below {thresholds_by_metric[metric]:g}%")
        if low:
            statuses.append("Potentially underutilized")
            reasons.append("; ".join(low))
        elif any(utilization.values()):
            statuses.append("No utilization issue detected")
            reasons.append("Available utilization metrics are above configured thresholds or missing for this row.")
        elif work.at[index, "monthly_cost"] >= high_cost_cutoff and work.at[index, "monthly_cost"] > 0:
            statuses.append("Cost review candidate")
            reasons.append("Utilization metrics unavailable; this high-cost group warrants investigation only.")
        else:
            statuses.append("Insufficient utilization data")
            reasons.append("Utilization metrics unavailable and cost is below the configured high-cost review cutoff.")
    work["optimization_status"] = statuses
    work["reason"] = reasons
    return work.drop(columns=["_group_key"], errors="ignore").replace({np.nan: None})
