"""技术指标计算 —— 纯 pandas/numpy 实现，无外部依赖。"""

import pandas as pd
import numpy as np


def compute_ma(df: pd.DataFrame) -> pd.DataFrame:
    """计算移动平均线 MA5, MA10, MA20, MA60。"""
    df = df.copy()
    for period in [5, 10, 20, 60]:
        col = f"MA{period}"
        df[col] = df["close"].rolling(window=period).mean()
    return df


def compute_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26,
                 signal: int = 9) -> pd.DataFrame:
    """
    计算 MACD 指标。

    DIF = EMA(fast) - EMA(slow)
    DEA = EMA(DIF, signal)
    MACD 柱 = 2 * (DIF - DEA)
    """
    df = df.copy()
    close = df["close"]

    ema_fast = close.ewm(span=fast, adjust=False).mean()
    ema_slow = close.ewm(span=slow, adjust=False).mean()
    dif = ema_fast - ema_slow
    dea = dif.ewm(span=signal, adjust=False).mean()
    macd_hist = 2 * (dif - dea)

    df["DIF"] = dif
    df["DEA"] = dea
    df["MACD"] = macd_hist
    return df


def compute_rsi(df: pd.DataFrame, length: int = 14) -> pd.DataFrame:
    """
    计算 RSI 指标 (Wilder's smoothing)。

    RSI = 100 - 100 / (1 + RS)
    RS  = 平均涨幅 / 平均跌幅
    """
    df = df.copy()
    close = df["close"]
    delta = close.diff()

    gain = delta.where(delta > 0, 0.0)
    loss = (-delta).where(delta < 0, 0.0)

    # Wilder's EMA: alpha = 1/length
    avg_gain = gain.ewm(alpha=1.0 / length, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1.0 / length, adjust=False).mean()

    rs = avg_gain / avg_loss
    rsi = 100.0 - (100.0 / (1.0 + rs))

    df["RSI"] = rsi
    return df


def compute_bollinger(df: pd.DataFrame, length: int = 20,
                      std: int = 2) -> pd.DataFrame:
    """
    计算布林带。

    中轨 = MA(length)
    上轨 = 中轨 + std * 标准差
    下轨 = 中轨 - std * 标准差
    """
    df = df.copy()
    close = df["close"]

    middle = close.rolling(window=length).mean()
    std_dev = close.rolling(window=length).std()

    df["BB_UPPER"] = middle + std * std_dev
    df["BB_MIDDLE"] = middle
    df["BB_LOWER"] = middle - std * std_dev
    return df


def compute_kdj(df: pd.DataFrame, n: int = 9,
                m1: int = 3, m2: int = 3) -> pd.DataFrame:
    """
    计算 KDJ 指标。

    RSV = (C - Ln) / (Hn - Ln) * 100
    K   = EMA(RSV, period=m1)
    D   = EMA(K, period=m2)
    J   = 3*K - 2*D
    """
    df = df.copy()

    low_n = df["low"].rolling(window=n).min()
    high_n = df["high"].rolling(window=n).max()

    rsv = (df["close"] - low_n) / (high_n - low_n) * 100
    rsv = rsv.fillna(50)  # 前 N 日用 50 填充

    # 用 EMA 平滑
    k = rsv.ewm(com=m1 - 1, adjust=False).mean()
    d = k.ewm(com=m2 - 1, adjust=False).mean()
    j = 3 * k - 2 * d

    df["K"] = k
    df["D"] = d
    df["J"] = j
    return df


def compute_volume_ma(df: pd.DataFrame, period: int = 5) -> pd.DataFrame:
    """计算成交量均线。"""
    df = df.copy()
    df["VOL_MA5"] = df["volume"].rolling(window=period).mean()
    return df


def compute_all(df: pd.DataFrame) -> pd.DataFrame:
    """
    一次性计算全部技术指标，返回增强后的 DataFrame。

    指标清单: MA5, MA10, MA20, MA60, MACD(DIF/DEA/MACD柱),
             RSI(14), 布林带, KDJ, 量均线
    """
    if df.empty:
        return df

    df = compute_ma(df)
    df = compute_macd(df)
    df = compute_rsi(df)
    df = compute_bollinger(df)
    df = compute_kdj(df)
    df = compute_volume_ma(df)
    return df
