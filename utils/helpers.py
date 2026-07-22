"""工具函数：股票代码解析与格式化。"""

import re
from datetime import datetime, timedelta


def resolve_ticker(raw: str) -> dict:
    """
    解析用户输入的股票代码，识别市场类型。

    Args:
        raw: 用户输入的原始代码，如 "600000", "000001.SZ", "00700", "0700.HK"

    Returns:
        dict with keys:
            - symbol:   纯数字代码（如 "600000"）
            - market:   "sh" | "sz" | "hk"
            - label:    用于显示的标签（如 "600000.SH 浦发银行"）
            - akshare_period: "daily" | "weekly" | "monthly"
    """
    raw = raw.strip().upper().replace(".SZ", "").replace(".SH", "").replace(".HK", "")

    # 港股：5 位数字，常见前缀补零
    if re.match(r"^(0\d{4}|\d{1,4})$", raw):
        # 港股通常是 5 位数字（00700），但也可能是 4 位（0700）
        code = raw.zfill(5)
        return {
            "symbol": code,
            "market": "hk",
            "label": f"{code}.HK",
        }

    # A 股：6 位数字
    if re.match(r"^\d{6}$", raw):
        first = raw[0]
        if first == "6" or first == "5" or first == "9":
            market = "sh"
        elif first in ("0", "3", "2"):
            market = "sz"
        else:
            market = "sz"  # 默认深市
        return {
            "symbol": raw,
            "market": market,
            "label": f"{raw}.{'SH' if market == 'sh' else 'SZ'}",
        }

    raise ValueError(f"无法识别的股票代码: {raw}")


def default_date_range() -> tuple:
    """返回默认日期范围：最近一年。"""
    end = datetime.now()
    start = end - timedelta(days=365)
    return start.date(), end.date()
