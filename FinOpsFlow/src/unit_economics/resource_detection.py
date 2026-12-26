"""High-cost resource detection without unsupported utilization claims."""

from typing import Optional
import numpy as np
import pandas as pd

from .config import AnalysisConfig, ThresholdConfig
from .utils import analysis_cost_column, numeric_costs, resolved_config, validate_dataframe


def detect_expensive_resources(df: pd.DataFrame, config: Optional[ThresholdConfig] = None, analysis_config: Optional[AnalysisConfig] = None) -> pd.DataFrame:
    """Aggregate resources and flag high spend, missing IDs, and investigation reasons."""
    validate_dataframe(df)
    thresholds = config or ThresholdConfig()
    cfg = resolved_config(analysis_config)
    cost_column = analysis_cost_column(df, cfg)
    columns = ["resource_id", "resource_name", "resource_type", "service_name", "service_category", "region", "billed_cost", "effective_cost", "consumed_quantity", "consumed_unit", "missing_resource_id", "high_cost_flag", "investigation_reason"]
    if cost_column is None or df.empty:
        return pd.DataFrame(columns=columns)
    work = pd.DataFrame(index=df.index)
    for output, source in (("resource_id", cfg.resource_id_column), ("resource_name", cfg.resource_name_column), ("resource_type", cfg.resource_type_column), ("service_name", cfg.service_column), ("service_category", cfg.service_category_column), ("region", cfg.region_column), ("consumed_unit", "ConsumedUnit")):
        work[output] = df[source] if source in df.columns else pd.Series(index=df.index, dtype=object)
    work["billed_cost"] = numeric_costs(df, cost_column)
    work["effective_cost"] = numeric_costs(df, cfg.effective_cost_column) if cfg.effective_cost_column in df else np.nan
    work["consumed_quantity"] = pd.to_numeric(df["ConsumedQuantity"], errors="coerce") if "ConsumedQuantity" in df else np.nan
    work["missing_resource_id"] = work["resource_id"].isna() | work["resource_id"].astype("string").str.strip().eq("")
    work["cloud_service"] = work["service_name"]
    work["group_key"] = work["resource_id"].where(~work["missing_resource_id"], "missing:" + work["service_name"].fillna("Unknown").astype(str))
    agg = {c: "first" for c in columns if c in work.columns and c not in {"billed_cost", "effective_cost", "consumed_quantity", "missing_resource_id"}}
    agg.update({"billed_cost": "sum", "effective_cost": "sum", "consumed_quantity": "sum", "missing_resource_id": "max"})
    work = work.groupby("group_key", as_index=False).agg(agg)
    positive = work.loc[work["billed_cost"] > 0, "billed_cost"]
    cutoff = positive.quantile(thresholds.high_cost_percentile) if not positive.empty else np.inf
    work["high_cost_flag"] = (work["billed_cost"] >= cutoff) & (work["billed_cost"] > 0)
    work["monthly_cost"] = work["billed_cost"]
    work["investigation_reason"] = np.where(work["missing_resource_id"], "Missing ResourceId; ownership and resource mapping require investigation.", "")
    work["investigation_reason"] = np.where(work["high_cost_flag"], work["investigation_reason"] + np.where(work["investigation_reason"] != "", " ", "") + "High billed cost at or above configured percentile; investigate before optimization.", work["investigation_reason"])
    work["investigation_reason"] = work["investigation_reason"].replace("", "No high-cost or identifier issue detected.")
    return work.drop(columns="group_key").sort_values("billed_cost", ascending=False, ignore_index=True)


def detect_underutilized_resources(df: pd.DataFrame, thresholds: Optional[ThresholdConfig] = None, config: Optional[AnalysisConfig] = None) -> pd.DataFrame:
    """Compatibility wrapper; only labels underutilization when a utilization column exists."""
    detected = detect_expensive_resources(df, thresholds, config)
    analysis_cfg = resolved_config(config)
    if detected.empty:
        return detected.assign(optimization_status=pd.Series(dtype=object), reason=pd.Series(dtype=object))
    utilization_columns = {"cpu": ("CPUUtilization", "CPUUtilizationPercent"), "memory": ("MemoryUtilization", "MemoryUtilizationPercent"), "storage": ("StorageUtilization", "StorageUtilizationPercent"), "network": ("NetworkUtilization", "NetworkUtilizationPercent")}
    cfg = thresholds or ThresholdConfig()
    thresholds_by_metric = {"cpu": cfg.cpu_below_percent, "memory": cfg.memory_below_percent, "storage": cfg.storage_below_percent, "network": cfg.network_below_percent}
    statuses, reasons = [], []
    for _, row in detected.iterrows():
        low = []
        for metric, candidates in utilization_columns.items():
            column = next((c for c in candidates if c in df.columns), None)
            if column:
                mask = pd.Series(True, index=df.index)
                if pd.notna(row["resource_id"]) and analysis_cfg.resource_id_column in df.columns:
                    mask = df[analysis_cfg.resource_id_column].eq(row["resource_id"])
                elif pd.notna(row["service_name"]) and analysis_cfg.service_column in df.columns:
                    mask = df[analysis_cfg.service_column].eq(row["service_name"])
                value = pd.to_numeric(df.loc[mask, column], errors="coerce").mean()
            else:
                value = np.nan
            if pd.notna(value) and value < thresholds_by_metric[metric]:
                low.append(f"{metric} below {thresholds_by_metric[metric]:g}%")
        if low:
            statuses.append("Potentially underutilized"); reasons.append("; ".join(low))
        elif any(c in df.columns for cs in utilization_columns.values() for c in cs):
            statuses.append("No utilization issue detected"); reasons.append("Available utilization metrics do not breach configured thresholds.")
        elif row["high_cost_flag"]:
            statuses.append("Cost review candidate"); reasons.append("Utilization metrics are unavailable; high cost warrants investigation only.")
        else:
            statuses.append("Insufficient utilization data"); reasons.append("No utilization metrics are available.")
    detected["optimization_status"], detected["reason"] = statuses, reasons
    return detected
