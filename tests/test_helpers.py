# -*- coding: utf-8 -*-
"""测试: utils/helpers.py —— 代码解析"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.helpers import resolve_ticker, default_date_range
from datetime import date


def test_sh_stock():
    """上海 A 股"""
    r = resolve_ticker("600000")
    assert r["symbol"] == "600000"
    assert r["market"] == "sh"
    assert "600000.SH" in r["label"]
    print(f"  [OK]  test_sh_stock: {r}")


def test_sz_stock():
    """深圳 A 股"""
    r = resolve_ticker("000001")
    assert r["symbol"] == "000001"
    assert r["market"] == "sz"
    assert "000001.SZ" in r["label"]
    print(f"  [OK]  test_sz_stock: {r}")


def test_hk_stock_5digit():
    """港股 5 位"""
    r = resolve_ticker("00700")
    assert r["symbol"] == "00700"
    assert r["market"] == "hk"
    assert "00700.HK" in r["label"]
    print(f"  [OK]  test_hk_stock_5digit: {r}")


def test_hk_stock_4digit():
    """港股 4 位 → 自动补零"""
    r = resolve_ticker("0700")
    assert r["market"] == "hk"
    assert len(r["symbol"]) == 5
    print(f"  [OK]  test_hk_stock_4digit: {r}")


def test_with_suffix():
    """带 .SZ / .SH / .HK 后缀 → 自动去除"""
    assert resolve_ticker("600000.SH")["market"] == "sh"
    assert resolve_ticker("000001.SZ")["market"] == "sz"
    assert resolve_ticker("00700.HK")["market"] == "hk"
    print(f"  [OK]  test_with_suffix 通过")


def test_unknown_code():
    """无法识别的代码抛异常"""
    try:
        resolve_ticker("ABC123")
        assert False, "应该抛 ValueError"
    except ValueError:
        pass
    print(f"  [OK]  test_unknown_code 通过")


def test_default_date_range():
    """默认日期范围：约一年，end > start"""
    start, end = default_date_range()
    assert isinstance(start, date)
    assert isinstance(end, date)
    assert end > start
    delta = (end - start).days
    assert 360 <= delta <= 370, f"默认日期范围应在一年左右，实际 {delta} 天"
    print(f"  [OK]  test_default_date_range: {start} ~ {end}")


def test_sh_first_digit():
    """上海市场: 6/5/9 开头"""
    for code in ["600000", "500001", "900001", "601318", "688001"]:
        r = resolve_ticker(code)
        assert r["market"] == "sh", f"{code} 应该是上海"
    print(f"  [OK]  test_sh_first_digit 通过")


def test_sz_first_digit():
    """深圳市场: 0/2/3 开头"""
    for code in ["000001", "200001", "300750"]:
        r = resolve_ticker(code)
        assert r["market"] == "sz", f"{code} 应该是深圳"
    print(f"  [OK]  test_sz_first_digit 通过")


# ---------------
if __name__ == "__main__":
    print("=== 测试 utils/helpers.py ===")
    test_sh_stock()
    test_sz_stock()
    test_hk_stock_5digit()
    test_hk_stock_4digit()
    test_with_suffix()
    test_unknown_code()
    test_default_date_range()
    test_sh_first_digit()
    test_sz_first_digit()
    print("[OK]  utils/helpers.py 全部测试通过!")
