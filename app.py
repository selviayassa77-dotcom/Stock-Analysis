import streamlit as st

import database
from data_processing import add_moving_averages, clean_history, summary_metrics
from stock_api import VALID_PERIODS, StockDataError, fetch_stock_data, normalize_symbol
from visualization import price_chart, volume_chart

st.set_page_config(page_title="Stock Market Analysis", page_icon="📈", layout="wide")

database.init_db()


@st.cache_data(ttl=300, show_spinner=False)
def cached_fetch(symbol, period):
    return fetch_stock_data(symbol, period)


def render_sidebar():
    st.sidebar.header("Recent searches")
    rows = database.distinct_recent_symbols(limit=10)
    if not rows:
        st.sidebar.caption("No searches yet.")
        return
    for symbol, last_seen in rows:
        if st.sidebar.button(f"{symbol}  ·  {last_seen[:16].replace('T', ' ')}",
                             key=f"hist_{symbol}_{last_seen}",
                             use_container_width=True):
            st.session_state["symbol_input"] = symbol
            st.rerun()


def render_metrics(info, metrics, period):
    st.subheader(f"{info['name']} ({info['symbol']})")
    caption_bits = [b for b in (info.get("exchange"), info.get("sector")) if b]
    if caption_bits:
        st.caption(" · ".join(caption_bits))

    currency = info.get("currency") or ""
    cols = st.columns(5)
    cols[0].metric(
        "Current price",
        f"{metrics['current_price']:.2f} {currency}".strip(),
        f"{metrics['change_abs']:+.2f} ({metrics['change_pct']:+.2f}%)",
    )
    cols[1].metric("Open", f"{metrics['day_open']:.2f}")
    cols[2].metric("High", f"{metrics['day_high']:.2f}")
    cols[3].metric("Low", f"{metrics['day_low']:.2f}")
    cols[4].metric("Volume", f"{metrics['volume']:,}")
    st.caption(f"Period: {period}")


def main():
    st.title("📈 Stock Market Analysis")
    st.write("Enter a stock symbol (e.g. AAPL, MSFT, GOOGL) to view price trends and key metrics.")

    render_sidebar()

    col_input, col_period, col_button = st.columns([3, 2, 1])
    symbol = col_input.text_input(
        "Stock symbol",
        key="symbol_input",
        placeholder="AAPL",
    )
    period = col_period.selectbox("Time range", VALID_PERIODS, index=1)
    analyze = col_button.button("Analyze", type="primary", use_container_width=True)

    if not analyze:
        st.info("Enter a symbol and click **Analyze** to load data.")
        return

    normalized = normalize_symbol(symbol)
    if not normalized:
        st.warning("Please enter a stock symbol before analyzing.")
        return

    try:
        with st.spinner(f"Fetching data for {normalized}..."):
            history, info = cached_fetch(normalized, period)
    except StockDataError as exc:
        st.error(str(exc))
        return

    database.record_search(normalized)

    cleaned = clean_history(history)
    if cleaned.empty:
        st.error("Received empty data from the API. Try a different period or symbol.")
        return

    enriched = add_moving_averages(cleaned)
    metrics = summary_metrics(cleaned)

    render_metrics(info, metrics, period)

    st.plotly_chart(price_chart(enriched, info["symbol"]), use_container_width=True)
    st.plotly_chart(volume_chart(cleaned), use_container_width=True)

    with st.expander("Show raw data"):
        st.dataframe(cleaned.tail(60), use_container_width=True)


if __name__ == "__main__":
    main()
