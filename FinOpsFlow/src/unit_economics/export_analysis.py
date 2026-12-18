"""Command-line export for FinOpsFlow's unit economics analysis."""

import argparse
from pathlib import Path

from .calculations import calculate_unit_economics
from .config import AnalysisConfig
from .cost_analysis import analyze_cloud_costs
from .optimization import calculate_potential_savings, generate_optimization_recommendations
from .resource_detection import detect_underutilized_resources
from .utils import load_csv


def main() -> None:
    parser = argparse.ArgumentParser(description="Export FinOpsFlow unit economics outputs")
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    df = load_csv(args.input_csv)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    config = AnalysisConfig()
    unit = calculate_unit_economics(df, config)
    costs = analyze_cloud_costs(df, config)
    recommendations = generate_optimization_recommendations(df, analysis_config=config)
    total = unit["total_cloud_cost"]["value"]
    savings = calculate_potential_savings(recommendations, total)
    import pandas as pd
    pd.DataFrame([{"metric": key, **value} for key, value in unit.items() if isinstance(value, dict)]).to_csv(args.output_dir / "unit_economics_summary.csv", index=False)
    costs["service_costs"].to_csv(args.output_dir / "service_cost_analysis.csv", index=False)
    detected = detect_underutilized_resources(df, config=config)
    detected.to_csv(args.output_dir / "resource_optimization.csv", index=False)
    recommendations.to_csv(args.output_dir / "cost_recommendations.csv", index=False)
    pd.DataFrame([savings]).to_csv(args.output_dir / "analysis_summary.csv", index=False)


if __name__ == "__main__":
    main()
