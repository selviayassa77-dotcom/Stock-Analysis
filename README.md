# Stock Market Analysis System

A simple Streamlit web app that fetches stock data via `yfinance`, displays current
and historical prices, charts trends with Plotly, and persists a search history to
a local SQLite database.

## Features

- Search by stock symbol (e.g. `AAPL`, `MSFT`)
- Time range presets: 7d, 1mo, 3mo, 6mo, 1y, 5y
- Interactive Plotly price chart with 20- and 50-day moving averages
- Trading-volume bar chart
- Daily change metric (absolute and percent)
- Recent searches in the sidebar (persisted in SQLite)
- Friendly error handling for invalid symbols and network failures
- Unit tests for the data-processing, database, and API layers

## Project Layout

| File | Owner | Responsibility |
|------|-------|----------------|
| `app.py` | Member 4 | Streamlit UI and wiring |
| `stock_api.py` | Member 1 | `yfinance` wrapper, validation, error handling |
| `data_processing.py` | Member 2 | pandas cleaning, moving averages, daily change |
| `visualization.py` | Member 3 | Plotly chart builders |
| `database.py` | Member 1 / 4 | SQLite `search_history` table CRUD |
| `tests/` | All | Pytest unit tests |

## Setup

```bash
cd "/Users/beshoybassem/new project"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the app

```bash
source .venv/bin/activate
streamlit run app.py
```

Open the URL Streamlit prints (typically http://localhost:8501).

## Run the tests

```bash
source .venv/bin/activate
pytest tests/
```
