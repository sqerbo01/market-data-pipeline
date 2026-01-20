import numpy as np
import pandas as pd

from src.features import add_log_returns, add_rsi


def test_add_log_returns_shape():
    df = pd.DataFrame({"Close": [100, 101, 103, 102]})
    out = add_log_returns(df, lags=[1, 2])

    assert "logret_1" in out.columns
    assert "logret_2" in out.columns
    assert len(out) == len(df)


def test_rsi_range():
    close = np.linspace(100, 120, 40)
    df = pd.DataFrame({"Close": close})
    out = add_rsi(df, window=14)

    rsi = out["rsi_14"].dropna()
    assert (rsi >= 0).all()
    assert (rsi <= 100).all()
