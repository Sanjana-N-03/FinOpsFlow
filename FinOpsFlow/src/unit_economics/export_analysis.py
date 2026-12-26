"""CLI that exports Member 3 analysis reports."""

import argparse
from pathlib import Path
import pandas as pd

from .calculations import calculate_unit_economics
from .config import AnalysisConfig
from .cost_analysis import analyze_cloud_costs
from .optimization import calculate_potential_savings, generate_optimization_recommendations
from .resource_detection import detect_expensive_resources
from .utils import load_csv


def export_analysis(input_csv: str | Path, output_dir: str | Path = "outputs") -> dict[str, Path]:
    df = load_csv(input_csv)
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    cfg = AnalysisConfig()
    unit = calculate_unit_economics(df, cfg)
    costs = analyze_cloud_costs(df, cfg)
    resources = detect_expensive_resources(df, analysis_config=cfg)
    recommendations = generate_optimization_recommendations(df, analysis_config=cfg)
    savings = calculate_potential_savings(recommendations, unit["total_cloud_cost"]["value"])
    paths = {
        "unit_economics_summary": target / "unit_economics_summary.csv",
        "service_cost_analysis": target / "service_cost_analysis.csv",
        "resource_cost_analysis": target / "resource_cost_analysis.csv",
        "optimization_recommendations": target / "optimization_recommendations.csv",
        "analysis_summary": target / "analysis_summary.csv",
    }
    pd.DataFrame([{ "metric": key, **value } for key, value in unit.items() if isinstance(value, dict)]).to_csv(paths["unit_economics_summary"], index=False)
    costs["service_costs"].to_csv(paths["service_cost_analysis"], index=False)
    resources.to_csv(paths["resource_cost_analysis"], index=False)
    recommendations.to_csv(paths["optimization_recommendations"], index=False)
    summary = {k: v for k, v in costs.items() if not isinstance(v, pd.DataFrame)} | savings
    pd.DataFrame([summary]).to_csv(paths["analysis_summary"], index=False)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description="Export FinOpsFlow unit economics and cost optimization reports")
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    export_analysis(args.input_csv, args.output_dir)


if __name__ == "__main__":
    main()
