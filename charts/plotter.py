"""Plotly 图表模块 —— K 线主图 + 指标副图面板。"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd


# ── 颜色常量 ──
COLORS = {
    "up": "#ef5350",           # 阳线红
    "down": "#26a69a",         # 阴线绿
    "ma5": "#ff9800",
    "ma10": "#2196f3",
    "ma20": "#9c27b0",
    "ma60": "#607d8b",
    "volume_up": "rgba(239,83,80,0.5)",
    "volume_down": "rgba(38,166,154,0.5)",
    "macd_dif": "#ff9800",
    "macd_dea": "#2196f3",
    "macd_hist_up": "#ef5350",
    "macd_hist_down": "#26a69a",
    "rsi": "#7c4dff",
    "bb": "rgba(156,39,176,0.4)",
    "k": "#ff9800",
    "d": "#2196f3",
    "j": "#e91e63",
}


def _add_kline_traces(fig, df: pd.DataFrame, row: int, col: int):
    """在指定子图位置添加 K 线图。"""
    fig.add_trace(
        go.Candlestick(
            x=df["date"],
            open=df["open"],
            high=df["high"],
            low=df["low"],
            close=df["close"],
            name="K线",
            increasing=dict(line=dict(color=COLORS["up"])),
            decreasing=dict(line=dict(color=COLORS["down"])),
            showlegend=True,
        ),
        row=row, col=col,
    )


def _add_ma_traces(fig, df: pd.DataFrame, row: int, col: int):
    """叠加 MA 均线。"""
    for period, color in [("MA5", COLORS["ma5"]), ("MA10", COLORS["ma10"]),
                           ("MA20", COLORS["ma20"]), ("MA60", COLORS["ma60"])]:
        if period in df.columns:
            fig.add_trace(
                go.Scatter(
                    x=df["date"], y=df[period],
                    mode="lines",
                    name=period,
                    line=dict(width=1.2, color=color),
                ),
                row=row, col=col,
            )


def _add_volume_traces(fig, df: pd.DataFrame, row: int, col: int):
    """叠加成交量柱状图。"""
    colors = [
        COLORS["volume_up"] if row_close >= row_open else COLORS["volume_down"]
        for row_open, row_close in zip(df["open"], df["close"])
    ]
    fig.add_trace(
        go.Bar(
            x=df["date"], y=df["volume"],
            name="成交量",
            marker=dict(color=colors),
            showlegend=True,
        ),
        row=row, col=col,
    )
    if "VOL_MA5" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df["date"], y=df["VOL_MA5"],
                mode="lines",
                name="VOL_MA5",
                line=dict(width=1, color="#607d8b"),
            ),
            row=row, col=col,
        )


def plot_kline_ma_volume(df: pd.DataFrame,
                         title: str = "K 线图") -> go.Figure:
    """
    K 线主图 + MA 叠加 + 成交量副图。

    上子图: K 线 + MA5/10/20/60
    下子图: 成交量柱
    """
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.7, 0.3],
        subplot_titles=(title, "成交量"),
    )

    _add_kline_traces(fig, df, row=1, col=1)
    _add_ma_traces(fig, df, row=1, col=1)
    _add_volume_traces(fig, df, row=2, col=1)

    fig.update_layout(
        xaxis_rangeslider_visible=False,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=600,
        margin=dict(l=0, r=0, t=40, b=0),
    )
    fig.update_yaxes(title_text="价格", row=1, col=1)
    fig.update_yaxes(title_text="成交量", row=2, col=1)
    return fig


def plot_macd(df: pd.DataFrame) -> go.Figure:
    """MACD 面板: DIF, DEA 线 + 柱状图。"""
    fig = make_subplots(rows=1, cols=1)

    # MACD 柱: 红涨绿缩
    hist_colors = [
        COLORS["macd_hist_up"] if v >= 0 else COLORS["macd_hist_down"]
        for v in df["MACD"]
    ]
    fig.add_trace(
        go.Bar(x=df["date"], y=df["MACD"], name="MACD 柱",
               marker=dict(color=hist_colors)),
    )
    fig.add_trace(
        go.Scatter(x=df["date"], y=df["DIF"], mode="lines",
                   name="DIF", line=dict(width=1.2, color=COLORS["macd_dif"])),
    )
    fig.add_trace(
        go.Scatter(x=df["date"], y=df["DEA"], mode="lines",
                   name="DEA", line=dict(width=1.2, color=COLORS["macd_dea"])),
    )

    fig.update_layout(
        title="MACD",
        hovermode="x unified",
        height=280,
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    fig.update_yaxes(title_text="MACD")
    return fig


def plot_rsi(df: pd.DataFrame) -> go.Figure:
    """RSI 面板，含超买/超卖参考线。"""
    fig = make_subplots(rows=1, cols=1)

    fig.add_trace(
        go.Scatter(x=df["date"], y=df["RSI"], mode="lines",
                   name="RSI(14)", line=dict(width=1.5, color=COLORS["rsi"])),
    )
    fig.add_hline(y=70, line_dash="dash", line_color="rgba(239,83,80,0.6)",
                  annotation_text="超买 70")
    fig.add_hline(y=30, line_dash="dash", line_color="rgba(38,166,154,0.6)",
                  annotation_text="超卖 30")
    fig.add_hline(y=50, line_dash="dot", line_color="rgba(128,128,128,0.4)",
                  annotation_text="50")

    fig.update_layout(
        title="RSI (14)",
        hovermode="x unified",
        height=280,
        margin=dict(l=0, r=0, t=30, b=0),
    )
    fig.update_yaxes(range=[0, 100], title_text="RSI")
    return fig


def plot_kdj(df: pd.DataFrame) -> go.Figure:
    """KDJ 面板: K, D, J 三线。"""
    fig = make_subplots(rows=1, cols=1)

    for col, color, width in [("K", COLORS["k"], 1.2),
                                ("D", COLORS["d"], 1.2),
                                ("J", COLORS["j"], 1.0)]:
        fig.add_trace(
            go.Scatter(x=df["date"], y=df[col], mode="lines",
                       name=col, line=dict(width=width, color=color)),
        )

    fig.add_hline(y=80, line_dash="dash", line_color="rgba(239,83,80,0.5)",
                  annotation_text="超买 80")
    fig.add_hline(y=20, line_dash="dash", line_color="rgba(38,166,154,0.5)",
                  annotation_text="超卖 20")

    fig.update_layout(
        title="KDJ",
        hovermode="x unified",
        height=280,
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    fig.update_yaxes(range=[0, 100], title_text="KDJ")
    return fig


def plot_bollinger(df: pd.DataFrame) -> go.Figure:
    """布林带面板：K 线 + 上/中/下轨。"""
    fig = make_subplots(rows=1, cols=1)

    fill_color = COLORS["bb"]
    # 上轨与下轨之间填充
    fig.add_trace(
        go.Scatter(
            x=pd.concat([df["date"], df["date"][::-1]]),
            y=pd.concat([df["BB_UPPER"], df["BB_LOWER"][::-1]]),
            fill="toself", fillcolor=fill_color, line=dict(color="rgba(0,0,0,0)"),
            name="布林带区间",
            showlegend=True,
        )
    )
    fig.add_trace(
        go.Scatter(x=df["date"], y=df["BB_UPPER"], mode="lines",
                   name="上轨", line=dict(width=1, color="#9c27b0")),
    )
    fig.add_trace(
        go.Scatter(x=df["date"], y=df["BB_MIDDLE"], mode="lines",
                   name="中轨", line=dict(width=1, color="#ff9800")),
    )
    fig.add_trace(
        go.Scatter(x=df["date"], y=df["BB_LOWER"], mode="lines",
                   name="下轨", line=dict(width=1, color="#9c27b0")),
    )
    fig.add_trace(
        go.Scatter(x=df["date"], y=df["close"], mode="lines",
                   name="收盘价", line=dict(width=1.5, color="#2196f3")),
    )

    fig.update_layout(
        title="布林带 (Bollinger Bands)",
        hovermode="x unified",
        height=380,
        margin=dict(l=0, r=0, t=30, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    return fig


def build_dashboard(df: pd.DataFrame, title: str = "技术分析仪表盘") -> list:
    """
    构建完整图表面板列表。

    Returns:
        [主图, MACD, RSI, KDJ, 布林带] 五个 Plotly Figure
    """
    return [
        plot_kline_ma_volume(df, title=title),
        plot_macd(df),
        plot_rsi(df),
        plot_kdj(df),
        plot_bollinger(df),
    ]
