from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from stock_api import StockDataError, fetch_stock_data, normalize_symbol


def test_normalize_symbol_strips_and_uppercases():
    assert normalize_symbol("  aapl  ") == "AAPL"
    assert normalize_symbol("") == ""
    assert normalize_symbol(None) == ""


def test_fetch_stock_data_rejects_empty_symbol():
    with pytest.raises(StockDataError):
        fetch_stock_data("", "1mo")


def test_fetch_stock_data_rejects_invalid_period():
    with pytest.raises(StockDataError):
        fetch_stock_data("AAPL", "bogus")


def _fake_history():
    idx = pd.date_range("2026-01-01", periods=3, freq="D")
    return pd.DataFrame(
        {
            "Open": [1.0, 2.0, 3.0],
            "High": [1.5, 2.5, 3.5],
            "Low": [0.5, 1.5, 2.5],
            "Close": [1.2, 2.2, 3.2],
            "Volume": [10, 20, 30],
        },
        index=idx,
    )


@patch("stock_api.yf.Ticker")
def test_fetch_stock_data_returns_history_and_info(mock_ticker_cls):
    mock_ticker = MagicMock()
    mock_ticker.history.return_value = _fake_history()
    mock_ticker.info = {"longName": "Apple Inc.", "currency": "USD", "sector": "Tech"}
    mock_ticker_cls.return_value = mock_ticker

    history, info = fetch_stock_data("aapl", "1mo")
    assert not history.empty
    assert info["symbol"] == "AAPL"
    assert info["name"] == "Apple Inc."
    assert info["currency"] == "USD"


@patch("stock_api.yf.Ticker")
def test_fetch_stock_data_raises_when_history_empty(mock_ticker_cls):
    mock_ticker = MagicMock()
    mock_ticker.history.return_value = pd.DataFrame()
    mock_ticker_cls.return_value = mock_ticker

    with pytest.raises(StockDataError):
        fetch_stock_data("ZZZZZZ", "1mo")


@patch("stock_api.yf.Ticker")
def test_fetch_stock_data_wraps_network_errors(mock_ticker_cls):
    mock_ticker = MagicMock()
    mock_ticker.history.side_effect = ConnectionError("boom")
    mock_ticker_cls.return_value = mock_ticker

    with pytest.raises(StockDataError):
        fetch_stock_data("AAPL", "1mo")
