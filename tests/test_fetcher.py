# -*- coding: utf-8 -*-
"""测试: data/fetcher.py —— 数据获取与模拟降级"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
from data.fetcher import (
    fetch_stock_data, is_network_available, set_network_available,
)


def setup_module():
    """强制走模拟数据，避免依赖网络"""
    set_network_available(False)


def teardown_module():
    """恢复"""
    set_network_available(True)


def test_fetch_a_stock_mock():
    """A 股模拟数据"""
    df = fetch_stock_data("600519", "sh", "2024-01-01", "2025-06-30", "daily")
    assert not df.empty
    assert "close" in df.columns
    assert len(df) > 200
    print(f"  [OK]  test_fetch_a_stock_mock 通过 ({len(df)} 行)")


def test_fetch_hk_stock_mock():
    """港股模拟数据"""
    df = fetch_stock_data("00700", "hk", "2024-01-01", "2025-06-30", "daily")
    assert not df.empty
    assert "close" in df.columns
    print(f"  [OK]  test_fetch_hk_stock_mock 通过 ({len(df)} 行)")


def test_fetch_weekly_mock():
    """周线"""
    df = fetch_stock_data("300750", "sz", "2024-01-01", "2025-06-30", "weekly")
    assert not df.empty
    assert len(df) < 250  # 周线应远小于日线
    print(f"  [OK]  test_fetch_weekly_mock 通过 ({len(df)} 行)")


def test_fetch_monthly_mock():
    """月线"""
    df = fetch_stock_data("000001", "sz", "2024-01-01", "2025-06-30", "monthly")
    assert not df.empty
    assert "close" in df.columns
    print(f"  [OK]  test_fetch_monthly_mock 通过 ({len(df)} 行)")


def test_network_flag():
    """网络状态标记切换"""
    set_network_available(False)
    assert not is_network_available()
    set_network_available(True)
    assert is_network_available()
    set_network_available(False)  # 恢复
    print(f"  [OK]  test_network_flag 通过")


def test_date_format_compat():
    """YYYYMMDD 和 YYYY-MM-DD 两种格式兼容"""
    df1 = fetch_stock_data("600519", "sh", "20240101", "20250630", "daily")
    df2 = fetch_stock_data("600519", "sh", "2024-01-01", "2025-06-30", "daily")
    assert len(df1) == len(df2), f"两种日期格式结果应一致: {len(df1)} vs {len(df2)}"
    print(f"  [OK]  test_date_format_compat 通过")


# ---------------
if __name__ == "__main__":
    print("=== 测试 data/fetcher.py ===")
    setup_module()
    test_fetch_a_stock_mock()
    test_fetch_hk_stock_mock()
    test_fetch_weekly_mock()
    test_fetch_monthly_mock()
    test_network_flag()
    test_date_format_compat()
    teardown_module()
    print("[OK]  data/fetcher.py 全部测试通过!")
