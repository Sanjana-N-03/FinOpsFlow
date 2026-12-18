import pandas as pd

from src.unit_economics import (
    AnalysisConfig,
    OptimizationConfig,
    ThresholdConfig,
    calculate_potential_savings,
    calculate_unit_economics,
    detect_underutilized_resources,
    generate_optimization_recommendations,
)


def sample_df():
    return pd.DataFrame({
        "EffectiveCost": [100.0, 200.0, 50.0], "ServiceName": ["Compute", "Compute", "Storage"],
        "ResourceId": ["r1", "r2", "r3"], "CustomerId": ["c1", "c2", "c1"],
        "OrderId": ["o1", "o2", "o3"], "TransactionId": ["t1", "t2", "t3"],
        "ChargePeriodStart": ["2026-01-01", "2026-01-15", "2026-02-01"],
        "CPUUtilization": [10, 80, 10],
    })


def test_unit_economics_formulas():
    result = calculate_unit_economics(sample_df())
    assert result["total_cloud_cost"]["value"] == 350
    assert result["cost_per_customer"]["value"] == 175
    assert result["cost_per_order"]["value"] == 350 / 3
    assert result["cost_per_transaction"]["value"] == 350 / 3
    assert result["average_monthly_cloud_cost"]["value"] == 175


def test_missing_optional_columns_are_unavailable():
    result = calculate_unit_economics(pd.DataFrame({"EffectiveCost": [10]}))
    assert result["cost_per_customer"]["status"] == "unavailable"
    assert result["average_cost_per_department"]["value"] is None


def test_zero_denominator_and_empty_dataset():
    config = AnalysisConfig(customer_column="CustomerId")
    result = calculate_unit_economics(pd.DataFrame({"EffectiveCost": [10], "CustomerId": [None]}), config)
    assert result["cost_per_customer"]["value"] is None
    assert calculate_unit_economics(pd.DataFrame())["total_cloud_cost"]["status"] == "unavailable"


def test_invalid_costs_do_not_crash():
    result = calculate_unit_economics(pd.DataFrame({"EffectiveCost": ["bad", 10]}))
    assert result["total_cloud_cost"]["value"] == 10


def test_utilization_thresholds_and_no_fabricated_status():
    result = detect_underutilized_resources(sample_df(), ThresholdConfig(cpu_below_percent=20))
    assert result.loc[result["resource_id"] == "r1", "optimization_status"].iloc[0] == "Potentially underutilized"
    no_metrics = detect_underutilized_resources(pd.DataFrame({"EffectiveCost": [100], "ServiceName": ["Compute"]}))
    assert no_metrics.loc[0, "optimization_status"] == "Cost review candidate"


def test_savings_are_deduplicated():
    recommendations = pd.DataFrame({"resource_or_service": ["r1", "r1", "r2"], "estimated_monthly_savings": [10, 10, 5]})
    result = calculate_potential_savings(recommendations, 100)
    assert result["total_potential_monthly_savings"] == 15
    assert result["total_potential_annual_savings"] == 180
    generated = generate_optimization_recommendations(sample_df())
    assert generated["resource_or_service"].is_unique
