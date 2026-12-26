"""Configuration for the FinOpsFlow unit-economics analysis."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class AnalysisConfig:
    """Column mappings. Missing optional columns remain explicitly unavailable."""

    billed_cost_column: str = "BilledCost"
    effective_cost_column: str = "EffectiveCost"
    list_cost_column: str = "ListCost"
    cost_column: Optional[str] = None
    service_column: str = "ServiceName"
    service_category_column: str = "ServiceCategory"
    region_column: str = "RegionName"
    sub_account_column: str = "SubAccountName"
    resource_id_column: str = "ResourceId"
    resource_name_column: str = "ResourceName"
    resource_type_column: str = "ResourceType"
    tags_column: str = "Tags"
    date_column: Optional[str] = None
    department_column: Optional[str] = "Department"
    project_column: Optional[str] = "Project"
    customer_column: Optional[str] = "CustomerId"
    order_column: Optional[str] = "OrderId"
    transaction_column: Optional[str] = "TransactionId"


@dataclass(frozen=True)
class ThresholdConfig:
    """Configurable thresholds; utilization is never inferred from cost."""

    cpu_below_percent: float = 20.0
    memory_below_percent: float = 30.0
    storage_below_percent: float = 20.0
    network_below_percent: float = 20.0
    high_cost_percentile: float = 0.90


@dataclass(frozen=True)
class OptimizationConfig:
    """Illustrative savings assumptions, applied only when evidence supports them."""

    rightsizing_savings_percent: float = 25.0
    idle_resource_savings_percent: float = 50.0
    storage_savings_percent: float = 20.0
    data_transfer_savings_percent: float = 15.0
    expensive_service_savings_percent: float = 10.0
    spending_spike_savings_percent: float = 10.0
    thresholds: ThresholdConfig = field(default_factory=ThresholdConfig)
