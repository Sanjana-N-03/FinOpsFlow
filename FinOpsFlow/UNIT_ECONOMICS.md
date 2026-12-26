# Member 3: Unit Economics and Cost Optimization

This package is importable by the existing dashboard and does not create or redesign a Streamlit app. It reads the cleaned FOCUS export and keeps negative credits and adjustments in billed-spend totals.

## API

```python
from src.unit_economics import (
    calculate_unit_economics, analyze_cloud_costs,
    detect_expensive_resources, generate_optimization_recommendations,
    calculate_potential_savings,
)

unit = calculate_unit_economics(df)
costs = analyze_cloud_costs(df)
resources = detect_expensive_resources(df)
recommendations = generate_optimization_recommendations(df)
savings = calculate_potential_savings(recommendations, unit["total_cloud_cost"]["value"])
```

`calculate_unit_economics` returns metric dictionaries with `value`, `status`, `formula`, and `assumption`. It reports total billed cost, cost per sub-account, tag-derived application/business-unit metrics when available, average cost per distinct billing month, and cost per service. Customer, order, and transaction metrics are explicitly unavailable because the dataset has no such identifiers.

`analyze_cloud_costs` returns DataFrames for service, service category, region, sub-account, application, business unit, charge category, and resource distributions. It also returns monthly billed cost and scalar totals for `BilledCost`, `EffectiveCost`, negative billed records, and the effective-minus-billed comparison. Billed-spend reports use `BilledCost`; `EffectiveCost` is not substituted into those reports.

`detect_expensive_resources` aggregates available resource dimensions and flags high billed-cost groups and missing `ResourceId` values. It does not claim underutilization. `detect_underutilized_resources` only emits a potentially-underutilized status when a future CPU, memory, storage, or network utilization column is actually present and breaches a configurable threshold.

Recommendations include the resource/service, current cost, issue, action, priority, reason, assumptions, and nullable monthly/annual savings. High cost, missing IDs, credits, storage, transfer, or unusual patterns are investigation signals; they do not receive invented savings. Savings are calculated only for supported utilization evidence and are deduplicated by resource/service.

## Formulas and limitations

- Total billed cost = `sum(BilledCost)`, including negative credits and adjustments.
- Cost contribution = group billed cost / total billed cost × 100.
- Cost per account/application/service = total billed cost / unique valid group values.
- Average billing-period cost = total billed cost / distinct valid billing months.
- Effective comparison = `sum(EffectiveCost)` and `sum(EffectiveCost) - sum(BilledCost)`.
- The dataset has no customer, order, transaction, CPU, or memory utilization measures.
- Missing resource IDs are retained and reported; they are not silently dropped.
- Savings assumptions are configurable and illustrative, not guarantees. When evidence is insufficient, savings are blank.

## Execute and test

From `FinOpsFlow/`:

```powershell
& .venv\Scripts\python.exe -m src.unit_economics.export_analysis ..\data\finopsflow_cleaned.csv --output-dir outputs
& .venv\Scripts\python.exe -m pytest -q
```

The command writes `unit_economics_summary.csv`, `service_cost_analysis.csv`, `resource_cost_analysis.csv`, `optimization_recommendations.csv`, and `analysis_summary.csv` under `outputs/`. It never writes to the input CSV.

## Dashboard integration example

```python
costs = analyze_cloud_costs(df)
service_table = costs["service_costs"]
resource_table = costs["resource_costs"]
recommendations = generate_optimization_recommendations(df)
```
