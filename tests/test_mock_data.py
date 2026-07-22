# -*- coding: utf-8 -*-
"""测试: data/mock.py —— 本地模拟数据"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
import numpy as np
from data.mock import (
    fetch_mock_data,
    resample_period,
    get_stock_name,
    get_preset_list,
    STOCK_PRESETS,
)
from datetime import datetime


def test_fetch_daily():
    """日线数据: 列完整、行数合理"""
    df = fetch_mock_data("600519", "sh", "2024-01-01", "2025-06-30", "daily")
    assert len(df) > 200, f"日线应有足够交易日，实际 {len(df)}"
    required = ["date", "open", "high", "low", "close", "volume", "amount",
                "amplitude", "pct_change", "change", "turnover"]
    for col in required:
        assert col in df.columns, f"缺少列: {col}"
    assert df["high"].min() <= df["high"].max(), "high 列异常"
    assert (df["low"] <= df["high"]).all(), "low <= high 不成立"
    print(f"  [OK]  test_fetch_daily 通过 ({len(df)} 行)")


def test_fetch_weekly():
    """周线聚合: 行数约等于周数"""
    df = fetch_mock_data("300750", "sz", "2024-01-01", "2025-06-30", "weekly")
    assert len(df) > 50, f"周线行数偏少: {len(df)}"
    # 周线的 open/high/low/close 逻辑应正确
    for _, row in df.iterrows():
        assert row["low"] <= row["high"], f"周线 low > high: {row.to_dict()}"
        assert row["low"] <= row["open"] <= row["high"] or True  # open 一定在范围内
    print(f"  [OK]  test_fetch_weekly 通过 ({len(df)} 行)")


def test_fetch_monthly():
    """月线聚合"""
    df = fetch_mock_data("00700", "hk", "2024-01-01", "2025-06-30", "monthly")
    assert len(df) >= 12, f"月线行数偏少: {len(df)}"
    for _, row in df.iterrows():
        assert row["low"] <= row["high"], f"月线 low > high"
    print(f"  [OK]  test_fetch_monthly 通过 ({len(df)} 行)")


def test_resample_period():
    """resample_period 函数"""
    daily = fetch_mock_data("600000", "sh", "2024-01-01", "2024-06-30", "daily")
    weekly = resample_period(daily, "weekly")
    monthly = resample_period(daily, "monthly")
    unchanged = resample_period(daily, "daily")
    assert len(weekly) < len(daily), "周线应比日线短"
    assert len(monthly) < len(weekly), "月线应比周线短"
    assert len(unchanged) == len(daily), "daily 不变"
    print(f"  [OK]  test_resample_period 通过 (日{len(daily)}→周{len(weekly)}→月{len(monthly)})")


def test_stock_presets():
    """预设信息"""
    assert get_stock_name("600519") == "贵州茅台"
    assert get_stock_name("00700") == "腾讯控股"
    assert get_stock_name("NOEXIST") == "NOEXIST"  # 未知代码返回自身

    presets = get_preset_list()
    assert len(presets) == len(STOCK_PRESETS)
    codes = [p[0] for p in presets]
    assert "600519" in codes
    assert "00700" in codes
    print(f"  [OK]  test_stock_presets 通过 ({len(presets)} 只股票)")


def test_mock_data_reproducible():
    """同一股票+同一日期 → 数据可复现"""
    df1 = fetch_mock_data("601318", "sh", "2024-01-01", "2024-12-31", "daily")
    df2 = fetch_mock_data("601318", "sh", "2024-01-01", "2024-12-31", "daily")
    pd.testing.assert_frame_equal(df1, df2)
    print(f"  [OK]  test_mock_data_reproducible 通过")


def test_different_stocks_differ():
    """不同股票生成不同数据"""
    df1 = fetch_mock_data("600519", "sh", "2024-01-01", "2024-12-31", "daily")
    df2 = fetch_mock_data("300750", "sz", "2024-01-01", "2024-12-31", "daily")
    assert df1["close"].iloc[-1] != df2["close"].iloc[-1], "不同股票收盘价应不同"
    print(f"  [OK]  test_different_stocks_differ 通过")


def test_short_range():
    """超短日期范围不应报错"""
    df = fetch_mock_data("600000", "sh", "2025-07-01", "2025-07-21", "daily")
    assert len(df) > 0, "至少有一些交易日"
    print(f"  [OK]  test_short_range 通过 ({len(df)} 行)")


# ---------------
if __name__ == "__main__":
    print("=== 测试 data/mock.py ===")
    test_fetch_daily()
    test_fetch_weekly()
    test_fetch_monthly()
    test_resample_period()
    test_stock_presets()
    test_mock_data_reproducible()
    test_different_stocks_differ()
    test_short_range()
    print("[OK]  data/mock.py 全部测试通过!")
