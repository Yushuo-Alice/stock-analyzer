# -*- coding: utf-8 -*-
"""测试: 端到端集成测试 —— 模拟完整用户操作流程"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
import tempfile
import shutil
from data.mock import fetch_mock_data, STOCK_PRESETS
from data.fetcher import set_network_available
from indicators.technical import compute_all
from charts.plotter import build_dashboard
from report.exporter import export_html
from utils.helpers import resolve_ticker


def setup_module():
    set_network_available(False)


def test_full_pipeline_sh():
    """
    用户流程: 上海 A 股
    输入代码 → 解析 → 获取数据 → 计算指标 → 生成图表 → 导出报告
    """
    ticker = "600519"
    info = resolve_ticker(ticker)
    assert info["market"] == "sh"

    df = fetch_mock_data(info["symbol"], info["market"],
                         "2024-01-01", "2025-06-30", "daily")
    assert len(df) > 200

    df_ind = compute_all(df)
    indicator_cols = ["MA5", "MACD", "RSI", "K", "BB_UPPER"]
    for col in indicator_cols:
        assert col in df_ind.columns, f"缺少: {col}"

    figs = build_dashboard(df_ind, title=info["label"])
    assert len(figs) == 5

    tmpdir = tempfile.mkdtemp()
    try:
        path = export_html(figs, df_ind, info["label"], output_dir=tmpdir)
        assert os.path.exists(path)
        assert os.path.getsize(path) > 5000
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    print(f"  [OK]  test_full_pipeline_sh 通过 (茅台, {len(df)} 行)")


def test_full_pipeline_hk():
    """用户流程: 港股"""
    ticker = "00700"
    info = resolve_ticker(ticker)
    assert info["market"] == "hk"

    df = fetch_mock_data(info["symbol"], info["market"],
                         "2024-01-01", "2025-06-30", "weekly")
    assert len(df) > 30

    df_ind = compute_all(df)
    figs = build_dashboard(df_ind, title=info["label"])
    assert len(figs) == 5

    print(f"  [OK]  test_full_pipeline_hk 通过 (腾讯, 周线 {len(df)} 行)")


def test_all_presets_work():
    """所有 8 只预设股票都能走通完整流程"""
    for code, stock_info in STOCK_PRESETS.items():
        name = stock_info["name"]
        market = stock_info["market"]
        df = fetch_mock_data(code, market, "2024-06-01", "2025-06-30", "daily")
        assert len(df) > 100, f"{name}({code}): 数据不足"
        df_ind = compute_all(df)
        figs = build_dashboard(df_ind, title=name)
        assert len(figs) == 5, f"{name}({code}): 图表数量不对"
        print(f"    [OK]  {code} {name}")
    print(f"  [OK]  test_all_presets_work 通过 (8/8)")


def test_multiple_periods():
    """日线/周线/月线 三种周期全流程"""
    results = {}
    for period in ["daily", "weekly", "monthly"]:
        df = fetch_mock_data("300750", "sz",
                             "2024-01-01", "2025-06-30", period)
        df_ind = compute_all(df)
        figs = build_dashboard(df_ind, title=f"宁德时代 ({period})")
        results[period] = len(df)
        assert len(figs) == 5

    assert results["daily"] > results["weekly"] > results["monthly"], \
        f"行数: {results}"
    print(f"  [OK]  test_multiple_periods 通过 {results}")


# ---------------
if __name__ == "__main__":
    print("=== 端到端集成测试 ===")
    setup_module()
    test_full_pipeline_sh()
    test_full_pipeline_hk()
    test_all_presets_work()
    test_multiple_periods()
    print("[OK]  集成测试全部通过!")
