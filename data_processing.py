import pandas as pd

REQUIRED_COLUMNS = ["Open", "High", "Low", "Close", "Volume"]


def clean_history(df):
    if df is None or df.empty:
        return pd.DataFrame(columns=REQUIRED_COLUMNS)

    cleaned = df.copy()
    if not isinstance(cleaned.index, pd.DatetimeIndex):
        cleaned.index = pd.to_datetime(cleaned.index)

    keep = [c for c in REQUIRED_COLUMNS if c in cleaned.columns]
    cleaned = cleaned[keep].dropna(how="any")
    return cleaned


def add_moving_averages(df, windows=(20, 50)):
    if df.empty:
        return df
    out = df.copy()
    for w in windows:
        out[f"MA{w}"] = out["Close"].rolling(window=w, min_periods=1).mean()
    return out


def compute_daily_change(df):
    if df.empty or len(df) < 2:
        return 0.0, 0.0
    last = float(df["Close"].iloc[-1])
    prev = float(df["Close"].iloc[-2])
    abs_change = last - prev
    pct_change = (abs_change / prev) * 100 if prev else 0.0
    return abs_change, pct_change


def summary_metrics(df):
    if df.empty:
        return {
            "current_price": None,
            "day_open": None,
            "day_high": None,
            "day_low": None,
            "volume": None,
            "change_abs": 0.0,
            "change_pct": 0.0,
        }

    last_row = df.iloc[-1]
    abs_change, pct_change = compute_daily_change(df)
    return {
        "current_price": float(last_row["Close"]),
        "day_open": float(last_row["Open"]),
        "day_high": float(last_row["High"]),
        "day_low": float(last_row["Low"]),
        "volume": int(last_row["Volume"]),
        "change_abs": abs_change,
        "change_pct": pct_change,
    }
