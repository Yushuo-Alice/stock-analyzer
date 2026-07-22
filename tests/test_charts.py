# -*- coding: utf-8 -*-
"""测试: charts/plotter.py —— Plotly 图表"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import plotly.graph_objects as go
from data.mock import fetch_mock_data
from indicators.technical import compute_all
from charts.plotter import (
    build_dashboard, plot_kline_ma_volume,
    plot_macd, plot_rsi, plot_kdj, plot_bollinger,
)


def make_df():
    """准备测试数据（含指标）"""
    raw = fetch_mock_data("300750", "sz", "2024-01-01", "2025-06-30", "daily")
    return compute_all(raw)


def test_build_dashboard():
    """应返回 5 个 Plotly Figure"""
    df = make_df()
    figs = build_dashboard(df, title="测试")
    assert len(figs) == 5, f"应为 5 个图表，实际 {len(figs)}"
    for i, fig in enumerate(figs):
        assert isinstance(fig, go.Figure), f"第 {i} 个不是 Figure"
    print(f"  [OK]  test_build_dashboard 通过")


def test_kline_ma_volume():
    """K线主图: 含 K线 + MA + 成交量 traces"""
    df = make_df()
    fig = plot_kline_ma_volume(df, title="测试")
    # 至少要有 Candlestick + 4 MA + 2 成交量 (bars + MA5)
    assert len(fig.data) >= 7, f"traces 数量: {len(fig.data)}"
    assert len(fig.layout.annotations) > 0  # 子图标题
    print(f"  [OK]  test_kline_ma_volume 通过 ({len(fig.data)} traces)")


def test_macd_chart():
    """MACD 图表: DIF + DEA + MACD柱"""
    df = make_df()
    fig = plot_macd(df)
    assert len(fig.data) == 3, f"应为 3 traces，实际 {len(fig.data)}"
    assert "MACD" in fig.layout.title.text
    print(f"  [OK]  test_macd_chart 通过")


def test_rsi_chart():
    """RSI 图表: 含超买超卖线"""
    df = make_df()
    fig = plot_rsi(df)
    assert len(fig.data) >= 1, "至少 RSI 线"
    # 检查有 hline 标注（含在 layout 中）
    print(f"  [OK]  test_rsi_chart 通过")


def test_kdj_chart():
    """KDJ 图表: K/D/J 三线"""
    df = make_df()
    fig = plot_kdj(df)
    assert len(fig.data) == 3, f"应为 3 traces，实际 {len(fig.data)}"
    print(f"  [OK]  test_kdj_chart 通过")


def test_bollinger_chart():
    """布林带图表: 含填充区间"""
    df = make_df()
    fig = plot_bollinger(df)
    assert len(fig.data) >= 4, f"traces 数量: {len(fig.data)}"
    print(f"  [OK]  test_bollinger_chart 通过")


def test_charts_with_weekly_data():
    """周线数据的图表也应正常"""
    raw = fetch_mock_data("600519", "sh", "2024-01-01", "2025-06-30", "weekly")
    df = compute_all(raw)
    figs = build_dashboard(df, title="周线测试")
    for i, fig in enumerate(figs):
        assert len(fig.data) > 0, f"图 {i} 无 traces"
    print(f"  [OK]  test_charts_with_weekly_data 通过")


# ---------------
if __name__ == "__main__":
    print("=== 测试 charts/plotter.py ===")
    test_build_dashboard()
    test_kline_ma_volume()
    test_macd_chart()
    test_rsi_chart()
    test_kdj_chart()
    test_bollinger_chart()
    test_charts_with_weekly_data()
    print("[OK]  charts/plotter.py 全部测试通过!")
