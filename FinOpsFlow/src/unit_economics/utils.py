"""Shared validation and safe numeric helpers."""

from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from .config import AnalysisConfig


def validate_dataframe(df: pd.DataFrame) -> None:
    """Raise a useful error when ``df`` is not a DataFrame."""

    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas DataFrame")


def choose_cost_column(df: pd.DataFrame, configured: Optional[str] = None) -> Optional[str]:
    """Return the configured cost column or the first valid standard column."""

    candidates = [configured] if configured else ["EffectiveCost", "BilledCost", "ListCost"]
    return next((column for column in candidates if column and column in df.columns), None)


def numeric_costs(df: pd.DataFrame, column: str) -> pd.Series:
    """Coerce a cost column to numbers without mutating the source frame."""

    return pd.to_numeric(df[column], errors="coerce").replace([np.inf, -np.inf], np.nan)


def safe_ratio(numerator: float, denominator: float) -> Optional[float]:
    """Return a ratio, or ``None`` when the denominator is unavailable/zero."""

    if denominator is None or pd.isna(denominator) or denominator == 0:
        return None
    return float(numerator / denominator)


def available_value(df: pd.DataFrame, column: Optional[str]) -> Optional[float]:
    """Count unique non-null values only when the configured column exists."""

    if not column or column not in df.columns:
        return None
    return int(df[column].dropna().nunique())


def load_csv(path: str | Path) -> pd.DataFrame:
    """Load a CSV with an explicit missing-file error."""

    csv_path = Path(path)
    if not csv_path.exists():
        raise FileNotFoundError(f"Input dataset not found: {csv_path}")
    try:
        return pd.read_csv(csv_path)
    except (pd.errors.ParserError, OSError, UnicodeError) as exc:
        raise ValueError(f"Could not read input dataset {csv_path}: {exc}") from exc


def resolved_config(config: Optional[AnalysisConfig]) -> AnalysisConfig:
    return config or AnalysisConfig()
