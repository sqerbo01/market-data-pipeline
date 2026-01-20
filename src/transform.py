from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = ["Date", "Open", "High", "Low", "Close", "Volume"]


@dataclass(frozen=True)
class CleanResult:
    symbol: str
    df: pd.DataFrame


def read_raw_csv(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    return df


def validate_columns(df: pd.DataFrame) -> None:
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def clean_ohlcv(
    df: pd.DataFrame,
    drop_missing_ohlc: bool = True,
    enforce_business_days: bool = False,
) -> pd.DataFrame:
    validate_columns(df)

    df = df.copy()
    df["Date"] = pd.to_datetime(df["Date"], utc=False)
    df = df.sort_values("Date").drop_duplicates(subset=["Date"], keep="last")
    df = df.set_index("Date")

    numeric_cols = ["Open", "High", "Low", "Close", "Volume"]
    for c in numeric_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")

    if drop_missing_ohlc:
        df = df.dropna(subset=["Open", "High", "Low", "Close"])

    df["Volume"] = df["Volume"].fillna(0.0)

    if enforce_business_days:
        # Reindex to business days; keep NaNs (do not forward-fill by default)
        bidx = pd.date_range(df.index.min(), df.index.max(), freq="B")
        df = df.reindex(bidx)

    return df


def transform_asset(
    symbol: str,
    csv_path: Path,
    drop_missing_ohlc: bool,
    enforce_business_days: bool,
) -> CleanResult:
    raw = read_raw_csv(csv_path)
    clean = clean_ohlcv(
        raw,
        drop_missing_ohlc=drop_missing_ohlc,
        enforce_business_days=enforce_business_days,
    )
    return CleanResult(symbol=symbol, df=clean)
