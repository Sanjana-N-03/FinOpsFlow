import json

import pandas as pd

from src.unit_economics import (
    AnalysisConfig,
    OptimizationConfig,
    ThresholdConfig,
    analyze_cloud_costs,
    calculate_potential_savings,
    calculate_unit_economics,
    detect_expensive_resources,
    detect_underutilized_resources,
    generate_optimization_recommendations,
)


def sample_df():
    return pd.DataFrame({
        "BilledCost": [100.0, -20.0, 50.0], "EffectiveCost": [80.0, -20.0, 40.0], "ListCost": [110.0, -20.0, 60.0],
        "ServiceName": ["Compute", "Compute", "Storage"], "ServiceCategory": ["Compute", "Compute", "Storage"],
        "ResourceId": ["r1", "r2", None], "ResourceName": ["one", "two", None], "ResourceType": ["vm", "vm", "disk"],
        "RegionName": ["east", "east", "west"], "SubAccountName": ["a", "a", "b"],
        "Tags": [json.dumps({"application": "app1", "business_unit": "unit1"}), json.dumps({"application": "app1"}), None],
        "ChargeCategory": ["Usage", "Credit", "Usage"], "ChargePeriodStart": ["2026-01-01", "2026-01-15", "2026-02-01"],
        "ConsumedQuantity": [10, 1, 2], "ConsumedUnit": ["Hours", "Hours", "GB"],
    })


def test_unit_economics_billed_formulas_and_tags():
    result = calculate_unit_economics(sample_df())
    assert result["total_cloud_cost"]["value"] == 130
    assert result["cost_per_sub_account"]["value"] == 65
    assert result["cost_per_application"]["value"] == 130
    assert result["average_cost_per_billing_period"]["value"] == 65


def test_cost_analysis_preserves_negative_adjustments_and_effective_comparison():
    result = analyze_cloud_costs(sample_df())
    assert result["total_billed_cost"] == 130
    assert result["total_effective_cost"] == 100
    assert result["negative_billed_record_count"] == 1
    assert set(result["charge_category_costs"]["ChargeCategory"]) == {"Usage", "Credit"}


def test_missing_optional_columns_and_zero_denominator_are_unavailable():
    result = calculate_unit_economics(pd.DataFrame({"BilledCost": [10], "CustomerId": [None]}), AnalysisConfig(customer_column="CustomerId"))
    assert result["cost_per_customer"]["value"] is None
    assert result["cost_per_application"]["status"] == "unavailable"
    assert calculate_unit_economics(pd.DataFrame())["total_cloud_cost"]["status"] == "unavailable"


def test_invalid_costs_duplicates_and_empty_inputs_do_not_crash():
    frame = pd.DataFrame({"BilledCost": ["bad", 10, 10]})
    assert calculate_unit_economics(frame)["total_cloud_cost"]["value"] == 20
    assert analyze_cloud_costs(pd.DataFrame())["service_costs"].empty


def test_resource_detection_flags_high_cost_and_missing_id_without_utilization_claim():
    result = detect_expensive_resources(sample_df(), ThresholdConfig(high_cost_percentile=0.5))
    assert result.loc[result["resource_id"] == "r1", "high_cost_flag"].iloc[0]
    assert result.loc[result["missing_resource_id"], "investigation_reason"].iloc[0].startswith("Missing ResourceId")
    no_util = detect_underutilized_resources(sample_df())
    assert "underutilized" not in set(no_util["optimization_status"].str.lower())


def test_utilization_thresholds_are_configurable_when_present():
    frame = sample_df().assign(CPUUtilization=[10, 80, 90])
    result = detect_underutilized_resources(frame, ThresholdConfig(cpu_below_percent=20))
    assert result.loc[result["resource_id"] == "r1", "optimization_status"].iloc[0] == "Potentially underutilized"


def test_recommendations_require_evidence_for_savings_and_dedupe():
    result = generate_optimization_recommendations(sample_df())
    assert result["resource_or_service"].is_unique
    assert result["estimated_monthly_savings"].isna().all()
    explicit = pd.DataFrame({"resource_or_service": ["r1", "r1", "r2"], "estimated_monthly_savings": [10, 10, 5]})
    savings = calculate_potential_savings(explicit, 100)
    assert savings["total_potential_monthly_savings"] == 15
    assert savings["total_potential_annual_savings"] == 180


def test_savings_estimate_is_configurable_with_real_utilization_evidence():
    frame = sample_df().assign(CPUUtilization=[10, 80, 90])
    result = generate_optimization_recommendations(frame, OptimizationConfig(rightsizing_savings_percent=10))
    row = result.loc[result["resource_or_service"] == "r1"].iloc[0]
    assert row["estimated_monthly_savings"] == 10
    assert row["estimated_annual_savings"] == 120
