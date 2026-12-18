# Unit Economics and Cloud Cost Optimization

This package adds reusable FinOps analysis functions for Member 4's dashboard.
It does not modify the cleaned source dataset or create a Streamlit app.

## Observed input schema

Member 1's cleaned FOCUS export contains `EffectiveCost`, `BilledCost`,
`ServiceName`, `ResourceId`, `ChargePeriodStart`, and related billing fields.
The package selects `EffectiveCost` first, then `BilledCost`, unless
`AnalysisConfig.cost_column` is set. Customer, order, transaction, department,
and project columns are optional; absent columns produce an explicit
`unavailable` result rather than an invented metric.

## API

```python
from src.unit_economics import (
    calculate_unit_economics, analyze_cloud_costs,
    detect_underutilized_resources, generate_optimization_recommendations,
    calculate_potential_savings,
)

unit = calculate_unit_economics(df)
costs = analyze_cloud_costs(df)
resources = detect_underutilized_resources(df)
recommendations = generate_optimization_recommendations(df)
savings = calculate_potential_savings(recommendations, unit["total_cloud_cost"]["value"])
```

Unit economics formulas are total valid cloud cost divided by unique customers,
orders, transactions, distinct months, departments, projects, or services as
applicable. Invalid numeric costs are coerced to missing and excluded. A zero
or unavailable denominator returns `None` and status `unavailable`.

Utilization thresholds default to CPU <20%, memory <30%, storage <20%, and
network <20%, but are configurable through `ThresholdConfig`. If no utilization
column exists, a row is only a **Cost review candidate**, never claimed to be
underutilized. Recommendations use illustrative configurable savings
percentages and produce one recommendation per resource/service to avoid
double-counting.

## CSV exports

Run from the project directory with the existing cleaned dataset path:

```powershell
& .venv\Scripts\python.exe -m src.unit_economics.export_analysis ..\data\finopsflow_cleaned.csv
```

This writes `outputs/unit_economics_summary.csv`,
`outputs/service_cost_analysis.csv`, `outputs/resource_optimization.csv`,
`outputs/cost_recommendations.csv`, and `outputs/analysis_summary.csv`.

Run tests with `pytest -q`.
