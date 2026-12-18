"""Configuration objects for the unit economics analysis."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class AnalysisConfig:
    """Column mappings for a dataset.

    The default cost column follows the cleaned Member 1 dataset.  Set a
    mapping to the actual business column when a dataset contains it.
    """

    cost_column: Optional[str] = None
    service_column: str = "ServiceName"
    department_column: Optional[str] = "Department"
    project_column: Optional[str] = "Project"
    customer_column: Optional[str] = "CustomerId"
    order_column: Optional[str] = "OrderId"
    transaction_column: Optional[str] = "TransactionId"
    resource_id_column: str = "ResourceId"
    resource_name_column: str = "ResourceName"
    date_column: Optional[str] = None


@dataclass(frozen=True)
class ThresholdConfig:
    """Configurable utilization thresholds (percent units)."""

    cpu_below_percent: float = 20.0
    memory_below_percent: float = 30.0
    storage_below_percent: float = 20.0
    network_below_percent: float = 20.0
    high_cost_percentile: float = 0.90


@dataclass(frozen=True)
class OptimizationConfig:
    """Illustrative savings assumptions used for estimates only."""

    rightsizing_savings_percent: float = 25.0
    idle_resource_savings_percent: float = 50.0
    storage_savings_percent: float = 20.0
    data_transfer_savings_percent: float = 15.0
    expensive_service_savings_percent: float = 10.0
    spending_spike_savings_percent: float = 10.0
    thresholds: ThresholdConfig = field(default_factory=ThresholdConfig)
