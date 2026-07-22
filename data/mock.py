"""本地模拟股票数据 —— 断网时自动降级，确保演示不中断。

使用几何布朗运动 + 均值回归生成逼真的历史 K 线数据。
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


# ── 预设股票的基础参数 ──
# (初始价格, 年化收益率, 年化波动率, 名称)
STOCK_PRESETS = {
    "600000": {"name": "浦发银行", "base": 10.0, "mu": 0.03, "sigma": 0.25, "market": "sh"},
    "600519": {"name": "贵州茅台", "base": 1800.0, "mu": 0.08, "sigma": 0.30, "market": "sh"},
    "300750": {"name": "宁德时代", "base": 200.0, "mu": 0.10, "sigma": 0.40, "market": "sz"},
    "000001": {"name": "平安银行", "base": 12.0, "mu": 0.02, "sigma": 0.28, "market": "sz"},
    "00700":  {"name": "腾讯控股", "base": 380.0, "mu": 0.06, "sigma": 0.32, "market": "hk"},
    "09988":  {"name": "阿里巴巴", "base": 90.0, "mu": 0.04, "sigma": 0.35, "market": "hk"},
    "601318": {"name": "中国平安", "base": 50.0, "mu": 0.02, "sigma": 0.26, "market": "sh"},
    "000858": {"name": "五粮液", "base": 160.0, "mu": 0.07, "sigma": 0.33, "market": "sz"},
}


def _generate_ohlcv(
    symbol: str,
    start: str,
    end: str,
    base_price: float = None,
    mu: float = None,
    sigma: float = None,
) -> pd.DataFrame:
    """
    用几何布朗运动生成模拟 OHLCV 数据。

    Args:
        symbol:   股票代码
        start:    "YYYY-MM-DD"
        end:      "YYYY-MM-DD"
        base_price: 初始价格，不传则从 preset 中取
        mu:         年化收益率
        sigma:      年化波动率

    Returns:
        统一列名的 DataFrame（与 akshare 返回格式一致）
    """
    # 获取预设参数
    preset = STOCK_PRESETS.get(symbol, {})
    if base_price is None:
        base_price = preset.get("base", 50.0)
    if mu is None:
        mu = preset.get("mu", 0.05)
    if sigma is None:
        sigma = preset.get("sigma", 0.30)

    # 解析日期范围
    start_dt = datetime.strptime(start[:10], "%Y-%m-%d")
    end_dt = datetime.strptime(end[:10], "%Y-%m-%d")

    # 生成交易日序列（排除周末）
    dates = []
    current = start_dt
    while current <= end_dt:
        if current.weekday() < 5:  # Mon-Fri
            dates.append(current)
        current += timedelta(days=1)

    if len(dates) < 5:
        raise ValueError(f"日期范围内交易日不足（{len(dates)} 天），请扩大时间范围")

    n = len(dates)

    # 设置随机种子，确保同一股票生成的数据可复现
    seed = hash(symbol) % 2**31
    rng = np.random.default_rng(seed)

    # 日化参数（每年约 245 个交易日）
    trading_days = 245
    dt = 1.0 / trading_days
    daily_mu = mu * dt
    daily_sigma = sigma * np.sqrt(dt)

    # 加入均值回归：价格有向 base_price 回归的趋势
    mean_reversion_strength = 0.001

    # 生成对数收益率
    log_returns = np.zeros(n)
    price = np.zeros(n)
    price[0] = base_price

    for i in range(1, n):
        # 均值回归项
        mr_term = mean_reversion_strength * (np.log(base_price) - np.log(price[i - 1]))
        # 随机项
        shock = daily_sigma * rng.normal()
        log_returns[i] = daily_mu + mr_term + shock
        price[i] = price[i - 1] * np.exp(log_returns[i])

    # 用实际相邻价格比计算日收益率（用于生成 OHLC）
    daily_returns = np.diff(price) / price[:-1]

    # 生成 OHLC
    opens = np.zeros(n)
    highs = np.zeros(n)
    lows = np.zeros(n)
    closes = np.zeros(n)

    closes[0] = price[0]
    opens[0] = closes[0] * (1 + rng.normal(0, daily_sigma * 0.5))

    for i in range(n):
        closes[i] = price[i]
        if i == 0:
            opens[i] = closes[i] * (1 + rng.normal(0, daily_sigma * 0.3))
        else:
            # 开盘价在昨日收盘价附近随机
            gap = closes[i - 1] * daily_sigma * rng.normal(0, 0.3)
            opens[i] = closes[i - 1] + gap

        # 日内波动
        intraday_range = abs(closes[i] - opens[i]) + abs(closes[i]) * daily_sigma * abs(rng.normal(0.5, 0.3))
        intraday_range = max(intraday_range, abs(closes[i] - opens[i]) * 1.1)

        highs[i] = max(opens[i], closes[i]) + abs(rng.normal(0, intraday_range * 0.4))
        lows[i] = min(opens[i], closes[i]) - abs(rng.normal(0, intraday_range * 0.4))
        lows[i] = max(lows[i], min(opens[i], closes[i]) * 0.85)  # 防止过低

    # 生成成交量（服从对数正态）
    avg_volume = base_price * 1_000_000  # 大致成交量基数
    volumes = rng.lognormal(
        mean=np.log(avg_volume),
        sigma=0.6,
        size=n,
    )

    # 价格变化
    change = np.diff(closes, prepend=closes[0])
    pct_change = np.diff(closes, prepend=closes[0]) / closes * 100
    pct_change[0] = 0

    # 换手率
    turnover = rng.uniform(0.3, 5.0, size=n)

    # 振幅
    amplitude = (highs - lows) / closes * 100

    # 构建 DataFrame
    df = pd.DataFrame({
        "date": dates,
        "open": np.round(opens, 2),
        "high": np.round(highs, 2),
        "low": np.round(lows, 2),
        "close": np.round(closes, 2),
        "volume": volumes.astype(int),
        "amount": np.round(volumes * closes, 0).astype(int),
        "amplitude": np.round(amplitude, 2),
        "pct_change": np.round(pct_change, 2),
        "change": np.round(change, 2),
        "turnover": np.round(turnover, 2),
    })

    return df


def resample_period(df: pd.DataFrame, period: str) -> pd.DataFrame:
    """
    将日线数据聚合为周线或月线。
    """
    if period == "daily":
        return df

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    if period == "weekly":
        freq = "W-FRI"  # 以周五为周收盘
    elif period == "monthly":
        freq = "ME"
    else:
        return df

    df.set_index("date", inplace=True)

    resampled = pd.DataFrame()
    resampled["open"] = df["open"].resample(freq).first()
    resampled["high"] = df["high"].resample(freq).max()
    resampled["low"] = df["low"].resample(freq).min()
    resampled["close"] = df["close"].resample(freq).last()
    resampled["volume"] = df["volume"].resample(freq).sum()
    resampled["amount"] = df["amount"].resample(freq).sum()

    # 涨跌幅重新计算
    resampled["change"] = resampled["close"].diff()
    resampled["pct_change"] = resampled["close"].pct_change() * 100
    resampled["amplitude"] = (
        (resampled["high"] - resampled["low"]) / resampled["close"] * 100
    )
    resampled["turnover"] = df["turnover"].resample(freq).mean()

    resampled = resampled.reset_index()
    resampled = resampled.dropna(subset=["open"])
    resampled["date"] = resampled["date"].dt.date
    return resampled


def fetch_mock_data(symbol: str, market: str, start: str, end: str,
                    period: str = "daily") -> pd.DataFrame:
    """
    获取模拟数据 —— 与 fetch_stock_data 同接口，便于替换。

    Args:
        symbol: 纯数字代码
        market: "sh" | "sz" | "hk"
        start:  "YYYY-MM-DD" 或 "YYYYMMDD"
        end:    "YYYY-MM-DD" 或 "YYYYMMDD"
        period: "daily" | "weekly" | "monthly"

    Returns:
        统一格式的 DataFrame
    """
    # 统一日期格式
    if len(start) == 8:
        start = f"{start[:4]}-{start[4:6]}-{start[6:]}"
    if len(end) == 8:
        end = f"{end[:4]}-{end[4:6]}-{end[6:]}"

    # 根据市场微调价格水平
    if market == "hk":
        # 港股价格通常更高
        df = _generate_ohlcv(symbol, start, end)
    else:
        df = _generate_ohlcv(symbol, start, end)

    # 按周期重采样
    if period != "daily":
        df = resample_period(df, period)

    return df


def get_stock_name(symbol: str) -> str:
    """获取股票的中文名称（用于显示）。"""
    preset = STOCK_PRESETS.get(symbol, {})
    return preset.get("name", symbol)


def get_preset_list() -> list:
    """返回所有预设股票的列表 [(代码, 名称, 市场), ...]"""
    return [
        (code, info["name"], info["market"])
        for code, info in STOCK_PRESETS.items()
    ]
