import yfinance as yf

VALID_PERIODS = ("7d", "1mo", "3mo", "6mo", "1y", "5y")


class StockDataError(Exception):
    pass


def normalize_symbol(symbol):
    if symbol is None:
        return ""
    return symbol.strip().upper()


def fetch_stock_data(symbol, period="1mo"):
    symbol = normalize_symbol(symbol)
    if not symbol:
        raise StockDataError("Please enter a stock symbol.")
    if period not in VALID_PERIODS:
        raise StockDataError(f"Unsupported period: {period}.")

    try:
        ticker = yf.Ticker(symbol)
        history = ticker.history(period=period, auto_adjust=False)
    except Exception as exc:
        raise StockDataError(
            f"Could not fetch data for '{symbol}'. Network or API error: {exc}"
        ) from None

    if history is None or history.empty:
        raise StockDataError(
            f"No data found for symbol '{symbol}'. Please check the symbol and try again."
        )

    info = {}
    try:
        raw_info = ticker.info or {}
        info = {
            "symbol": symbol,
            "name": raw_info.get("longName") or raw_info.get("shortName") or symbol,
            "currency": raw_info.get("currency", ""),
            "exchange": raw_info.get("fullExchangeName") or raw_info.get("exchange", ""),
            "sector": raw_info.get("sector", ""),
        }
    except Exception:
        info = {"symbol": symbol, "name": symbol, "currency": "", "exchange": "", "sector": ""}

    return history, info
