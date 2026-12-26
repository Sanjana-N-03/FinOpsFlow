"""Shared validation, cost-column, tag, and numeric helpers."""

import json
import re
from pathlib import Path
from typing import Any, Optional

import numpy as np
import pandas as pd

from .config import AnalysisConfig


def validate_dataframe(df: pd.DataFrame) -> None:
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame")


def choose_cost_column(df: pd.DataFrame, configured: Optional[str] = None) -> Optional[str]:
    candidates = [configured] if configured else ["BilledCost", "EffectiveCost", "ListCost"]
    return next((c for c in candidates if c and c in df.columns), None)


def analysis_cost_column(df: pd.DataFrame, config: AnalysisConfig) -> Optional[str]:
    """Prefer configured billed cost, falling back for legacy frames without it."""
    configured = config.cost_column or (config.billed_cost_column if config.billed_cost_column in df.columns else None)
    return choose_cost_column(df, configured)


def numeric_costs(df: pd.DataFrame, column: str) -> pd.Series:
    return pd.to_numeric(df[column], errors="coerce").replace([np.inf, -np.inf], np.nan)


def safe_ratio(numerator: Optional[float], denominator: Optional[float]) -> Optional[float]:
    if numerator is None or denominator is None or pd.isna(numerator) or pd.isna(denominator) or denominator == 0:
        return None
    return float(numerator / denominator)


def available_value(df: pd.DataFrame, column: Optional[str]) -> Optional[int]:
    if not column or column not in df.columns:
        return None
    return int(df[column].dropna().nunique())


def resolved_config(config: Optional[AnalysisConfig]) -> AnalysisConfig:
    return config or AnalysisConfig()


def first_date_column(df: pd.DataFrame, config: AnalysisConfig) -> Optional[str]:
    return config.date_column or next((c for c in ("ChargePeriodStart", "BillingPeriodStart", "Date") if c in df.columns), None)


def parse_tag_value(value: Any, key: str) -> Optional[str]:
    """Extract a tag from JSON tags or common ``key=value``/``key:value`` text."""
    if pd.isna(value):
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            found = parsed.get(key)
            return str(found).strip() if found is not None and str(found).strip() else None
    except (TypeError, ValueError, json.JSONDecodeError):
        pass
    match = re.search(rf"(?:^|[,;|])\s*['\"]?{re.escape(key)}['\"]?\s*[:=]\s*['\"]?([^,;|}}'\"]+)", text, re.I)
    return match.group(1).strip() if match else None


def tag_series(df: pd.DataFrame, config: AnalysisConfig, key: str) -> Optional[pd.Series]:
    if config.tags_column not in df.columns:
        return None
    return df[config.tags_column].map(lambda value: parse_tag_value(value, key))


def load_csv(path: str | Path) -> pd.DataFrame:
    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Input dataset not found: {csv_path}")
    try:
        return pd.read_csv(csv_path)
    except (pd.errors.ParserError, OSError, UnicodeError) as exc:
        raise ValueError(f"Could not read input dataset {csv_path}: {exc}") from exc
