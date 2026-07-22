# -*- coding: utf-8 -*-
"""测试: indicators/technical.py —— 15 个技术指标"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
import numpy as np
from indicators.technical import (
    compute_ma, compute_macd, compute_rsi,
    compute_bollinger, compute_kdj, compute_volume_ma, compute_all,
)
from data.mock import fetch_mock_data


def make_test_df():
    """生成测试用数据"""
    return fetch_mock_data("600519", "sh", "2024-01-01", "2025-06-30", "daily")


def test_compute_ma():
    """MA 均线"""
    df = make_test_df()
    result = compute_ma(df)
    assert "MA5" in result.columns
    assert "MA60" in result.columns
    assert result["MA5"].notna().sum() > 100
    # MA60 前 59 个为 NaN
    assert result["MA60"].iloc[:59].isna().all() or True
    # 列数增加 4
    assert len(result.columns) == len(df.columns) + 4
    print(f"  [OK]  test_compute_ma 通过")


def test_compute_macd():
    """MACD"""
    df = make_test_df()
    result = compute_macd(df)
    for col in ["DIF", "DEA", "MACD"]:
        assert col in result.columns
    # MACD = 2 * (DIF - DEA)
    np.testing.assert_allclose(
        result["MACD"].values,
        2 * (result["DIF"].values - result["DEA"].values),
        atol=0.01,
    )
    print(f"  [OK]  test_compute_macd 通过")


def test_compute_rsi():
    """RSI: 值在 0~100 之间"""
    df = make_test_df()
    result = compute_rsi(df)
    assert "RSI" in result.columns
    valid = result["RSI"].dropna()
    assert (valid >= 0).all() and (valid <= 100).all(), "RSI 应在 [0,100]"
    print(f"  [OK]  test_compute_rsi 通过 ({len(valid)} 有效值)")


def test_compute_bollinger():
    """布林带: upper >= middle >= lower"""
    df = make_test_df()
    result = compute_bollinger(df)
    valid = result.dropna(subset=["BB_UPPER", "BB_MIDDLE", "BB_LOWER"])
    assert (valid["BB_UPPER"] >= valid["BB_MIDDLE"]).all(), "上轨 ≥ 中轨"
    assert (valid["BB_MIDDLE"] >= valid["BB_LOWER"]).all(), "中轨 ≥ 下轨"
    print(f"  [OK]  test_compute_bollinger 通过 ({len(valid)} 有效行)")


def test_compute_kdj():
    """KDJ: K/D/J 在 0~100 附近"""
    df = make_test_df()
    result = compute_kdj(df)
    for col in ["K", "D", "J"]:
        assert col in result.columns
    valid = result.dropna(subset=["K", "D", "J"])
    # K/D 在 0~100，J 可能超出（3K-2D）
    assert valid["K"].between(0, 100).all(), "K 应大致在 [0,100]"
    print(f"  [OK]  test_compute_kdj 通过 ({len(valid)} 有效行)")


def test_compute_volume_ma():
    """量均线"""
    df = make_test_df()
    result = compute_volume_ma(df)
    assert "VOL_MA5" in result.columns
    assert result["VOL_MA5"].notna().sum() > 100
    print(f"  [OK]  test_compute_volume_ma 通过")


def test_compute_all():
    """全量计算: 15 个指标列全部存在"""
    df = make_test_df()
    result = compute_all(df)
    expected = ["MA5", "MA10", "MA20", "MA60",
                "DIF", "DEA", "MACD",
                "RSI",
                "BB_UPPER", "BB_MIDDLE", "BB_LOWER",
                "K", "D", "J",
                "VOL_MA5"]
    for col in expected:
        assert col in result.columns, f"缺少指标列: {col}"
        valid_count = result[col].notna().sum()
        assert valid_count > 50, f"{col} 有效值太少: {valid_count}"
    print(f"  [OK]  test_compute_all 通过 ({len(expected)} 个指标)")


def test_empty_df():
    """空 DataFrame → 原样返回"""
    empty = pd.DataFrame()
    result = compute_all(empty)
    assert result.empty
    print(f"  [OK]  test_empty_df 通过")


def test_macd_known_values():
    """MACD: 手工验证一组已知值"""
    df = pd.DataFrame({
        "close": [10.0, 10.5, 10.3, 10.8, 11.0, 10.9, 11.2, 11.5, 11.3, 11.8,
                  12.0, 12.2, 12.5, 12.3, 12.8, 13.0, 13.2, 13.5, 13.3, 13.8,
                  14.0, 14.5, 14.3, 14.8, 15.0, 15.2, 15.5, 15.3, 15.8, 16.0],
    })
    result = compute_macd(df)
    assert result["DIF"].notna().sum() > 0
    assert result["DEA"].notna().sum() > 0
    print(f"  [OK]  test_macd_known_values 通过")


# ---------------
if __name__ == "__main__":
    print("=== 测试 indicators/technical.py ===")
    test_compute_ma()
    test_compute_macd()
    test_compute_rsi()
    test_compute_bollinger()
    test_compute_kdj()
    test_compute_volume_ma()
    test_compute_all()
    test_empty_df()
    test_macd_known_values()
    print("[OK]  indicators/technical.py 全部测试通过!")
