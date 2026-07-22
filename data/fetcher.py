"""股票数据获取 —— 基于 akshare，支持 A 股（沪/深）与港股。
网络不可用时自动降级为本地模拟数据。"""

import pandas as pd
import time
from datetime import datetime


# 模块级缓存：记录当前会话是否已确认网络不可用
_network_available = True


def is_network_available() -> bool:
    """检查是否可以使用真实数据源。"""
    return _network_available


def set_network_available(val: bool):
    """手动设置网络状态。"""
    global _network_available
    _network_available = val


def fetch_a_stock(symbol: str, market: str, start: str, end: str,
                  period: str = "daily") -> pd.DataFrame:
    """
    获取 A 股历史 K 线数据。

    Args:
        symbol: 6 位数字代码，如 "600000"
        market: "sh" | "sz"
        start:  起始日期 "YYYYMMDD"
        end:    结束日期 "YYYYMMDD"
        period: "daily" | "weekly" | "monthly"

    Returns:
        统一列名的 DataFrame:
        date, open, high, low, close, volume, amount, turnover, amplitude, pct_change, change
    """
    import akshare as ak

    df = ak.stock_zh_a_hist(
        symbol=symbol,
        period=period,
        start_date=start,
        end_date=end,
        adjust="qfq",  # 前复权
    )

    if df is None or df.empty:
        return pd.DataFrame()

    # akshare 返回的列名（不同版本可能不同），做兼容映射
    col_map = {
        "日期": "date",
        "开盘": "open",
        "最高": "high",
        "最低": "low",
        "收盘": "close",
        "成交量": "volume",
        "成交额": "amount",
        "振幅": "amplitude",
        "涨跌幅": "pct_change",
        "涨跌额": "change",
        "换手率": "turnover",
    }
    df = df.rename(columns=col_map)
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date").reset_index(drop=True)
    return df


def fetch_hk_stock(symbol: str, start: str, end: str,
                   period: str = "daily") -> pd.DataFrame:
    """
    获取港股历史 K 线数据。

    Args:
        symbol: 5 位数字代码，如 "00700"
        start:  起始日期 "YYYYMMDD"
        end:    结束日期 "YYYYMMDD"
        period: "daily" | "weekly" | "monthly"

    Returns:
        统一列名的 DataFrame（同 A 股结构）
    """
    import akshare as ak

    df = ak.stock_hk_hist(
        symbol=symbol,
        period=period,
        start_date=start,
        end_date=end,
        adjust="qfq",
    )

    if df is None or df.empty:
        return pd.DataFrame()

    col_map = {
        "日期": "date",
        "开盘": "open",
        "最高": "high",
        "最低": "low",
        "收盘": "close",
        "成交量": "volume",
        "成交额": "amount",
        "涨跌幅": "pct_change",
        "涨跌额": "change",
        "换手率": "turnover",
    }
    df = df.rename(columns=col_map)
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"])
        df = df.sort_values("date").reset_index(drop=True)
    return df


def fetch_stock_data(symbol: str, market: str, start: str, end: str,
                     period: str = "daily", max_retries: int = 2) -> pd.DataFrame:
    """
    统一入口：根据市场类型获取数据，含自动重试。
    网络不可用时自动降级为本地模拟数据。

    Args:
        symbol:     纯数字代码
        market:     "sh" | "sz" | "hk"
        start:      "YYYY-MM-DD" 或 "YYYYMMDD"
        end:        "YYYY-MM-DD" 或 "YYYYMMDD"
        period:     "daily" | "weekly" | "monthly"
        max_retries:最大重试次数

    Returns:
        统一格式的 DataFrame
    """
    global _network_available

    # 如果已经确认网络不可用，直接走模拟数据
    if not _network_available:
        from data.mock import fetch_mock_data
        return fetch_mock_data(symbol, market, start, end, period)

    # 尝试真实数据
    start_fmt = start.replace("-", "")
    end_fmt = end.replace("-", "")

    last_error = None
    for attempt in range(max_retries):
        try:
            if market == "hk":
                result = fetch_hk_stock(symbol, start_fmt, end_fmt, period)
            else:
                result = fetch_a_stock(symbol, market, start_fmt, end_fmt, period)

            if result is not None and not result.empty:
                return result
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                wait = (attempt + 1) * 2
                time.sleep(wait)

    # 真实数据获取失败 → 降级为模拟数据
    import streamlit as st
    if _network_available:
        st.warning(
            "⚠️ 无法连接行情数据源，已自动切换为**本地模拟数据**用于演示。"
            "技术指标计算与图表功能不受影响。",
            icon="🔌",
        )
        _network_available = False

    from data.mock import fetch_mock_data
    return fetch_mock_data(symbol, market, start, end, period)
