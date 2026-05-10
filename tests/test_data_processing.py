import numpy as np
import pandas as pd
import pytest

from data_processing import (
    add_moving_averages,
    clean_history,
    compute_daily_change,
    summary_metrics,
)


def _sample_df(n=30):
    idx = pd.date_range("2026-01-01", periods=n, freq="D")
    closes = np.linspace(100, 130, n)
    return pd.DataFrame(
        {
            "Open": closes - 1,
            "High": closes + 2,
            "Low": closes - 2,
            "Close": closes,
            "Volume": np.arange(1000, 1000 + n) * 10,
        },
        index=idx,
    )


def test_clean_history_drops_nan_and_keeps_required_columns():
    df = _sample_df(5)
    df.loc[df.index[2], "Close"] = np.nan
    df["Extra"] = 1
    cleaned = clean_history(df)
    assert list(cleaned.columns) == ["Open", "High", "Low", "Close", "Volume"]
    assert len(cleaned) == 4
    assert isinstance(cleaned.index, pd.DatetimeIndex)


def test_clean_history_handles_empty():
    cleaned = clean_history(pd.DataFrame())
    assert cleaned.empty
    assert list(cleaned.columns) == ["Open", "High", "Low", "Close", "Volume"]


def test_add_moving_averages_creates_expected_columns():
    df = _sample_df(30)
    enriched = add_moving_averages(df, windows=(5, 10))
    assert "MA5" in enriched.columns
    assert "MA10" in enriched.columns
    assert enriched["MA5"].iloc[-1] == pytest.approx(df["Close"].iloc[-5:].mean())


def test_compute_daily_change_basic():
    df = _sample_df(2).copy()
    df["Close"] = [100.0, 110.0]
    abs_change, pct_change = compute_daily_change(df)
    assert abs_change == pytest.approx(10.0)
    assert pct_change == pytest.approx(10.0)


def test_compute_daily_change_short_frame():
    df = _sample_df(1)
    assert compute_daily_change(df) == (0.0, 0.0)


def test_summary_metrics_shape():
    df = _sample_df(10)
    m = summary_metrics(df)
    assert set(m.keys()) == {
        "current_price",
        "day_open",
        "day_high",
        "day_low",
        "volume",
        "change_abs",
        "change_pct",
    }
    assert m["current_price"] == pytest.approx(float(df["Close"].iloc[-1]))
    assert isinstance(m["volume"], int)


def test_summary_metrics_empty():
    m = summary_metrics(pd.DataFrame())
    assert m["current_price"] is None
    assert m["change_abs"] == 0.0
