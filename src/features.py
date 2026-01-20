from __future__ import annotations

import numpy as np
import pandas as pd


def add_log_returns(df: pd.DataFrame, lags: list[int]) -> pd.DataFrame:
    out = df.copy()
    close = out["Close"]

    log_close = np.log(close)
    for lag in lags:
        out[f"logret_{lag}"] = log_close.diff(lag)

    return out


def add_moving_averages(df: pd.DataFrame, windows: list[int]) -> pd.DataFrame:
    out = df.copy()
    close = out["Close"]

    for w in windows:
        out[f"ma_{w}"] = close.rolling(window=w, min_periods=w).mean()
        out[f"ma_ratio_{w}"] = close / out[f"ma_{w}"]

    return out


def add_rolling_volatility(df: pd.DataFrame, windows: list[int]) -> pd.DataFrame:
    out = df.copy()
    # Use 1-day log return for vol baseline
    r1 = np.log(out["Close"]).diff(1)

    for w in windows:
        out[f"vol_{w}"] = r1.rolling(window=w, min_periods=w).std()

    return out


def add_rsi(df: pd.DataFrame, window: int) -> pd.DataFrame:
    out = df.copy()
    delta = out["Close"].diff()

    gain = delta.clip(lower=0)
    loss = (-delta).clip(lower=0)

    # Simple rolling mean RSI (sufficient for interview project)
    avg_gain = gain.rolling(window=window, min_periods=window).mean()
    avg_loss = loss.rolling(window=window, min_periods=window).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    out[f"rsi_{window}"] = 100 - (100 / (1 + rs))

    return out


def build_features(
    df: pd.DataFrame,
    return_lags: list[int],
    ma_windows: list[int],
    vol_windows: list[int],
    rsi_window: int,
) -> pd.DataFrame:
    out = df.copy()

    out = add_log_returns(out, lags=return_lags)
    out = add_moving_averages(out, windows=ma_windows)
    out = add_rolling_volatility(out, windows=vol_windows)
    out = add_rsi(out, window=rsi_window)

    return out
