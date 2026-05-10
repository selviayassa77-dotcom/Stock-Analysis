import plotly.graph_objects as go


def price_chart(df, symbol):
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["Close"],
            mode="lines",
            name="Close",
            line=dict(color="#1f77b4", width=2),
        )
    )

    for ma_col, color in (("MA20", "#ff7f0e"), ("MA50", "#2ca02c")):
        if ma_col in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df[ma_col],
                    mode="lines",
                    name=ma_col,
                    line=dict(color=color, width=1.2, dash="dot"),
                )
            )

    fig.update_layout(
        title=f"{symbol} — Price Trend",
        xaxis_title="Date",
        yaxis_title="Price",
        hovermode="x unified",
        margin=dict(l=10, r=10, t=50, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(rangeslider=dict(visible=True))
    return fig


def volume_chart(df):
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df.index,
            y=df["Volume"],
            name="Volume",
            marker=dict(color="#9467bd"),
        )
    )
    fig.update_layout(
        title="Trading Volume",
        xaxis_title="Date",
        yaxis_title="Volume",
        margin=dict(l=10, r=10, t=50, b=10),
        showlegend=False,
    )
    return fig
