"""报告导出 —— 生成独立 HTML 文件，图表内嵌。"""

import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import os


def export_html(figures: list, df: pd.DataFrame,
                ticker_label: str, output_dir: str = ".") -> str:
    """
    将图表列表导出为一个独立的 HTML 报告文件。

    Args:
        figures:      Plotly Figure 列表
        df:           含技术指标数据的 DataFrame
        ticker_label: 股票代码标签（如 "600000.SH"）
        output_dir:   输出目录

    Returns:
        生成的 HTML 文件路径
    """
    if df.empty:
        raise ValueError("数据为空，无法生成报告")

    # 基本信息
    latest = df.iloc[-1]
    start_date = df["date"].iloc[0].strftime("%Y-%m-%d")
    end_date = df["date"].iloc[-1].strftime("%Y-%m-%d")
    change_pct = ((latest["close"] - df["close"].iloc[0]) / df["close"].iloc[0] * 100)

    # 生成 HTML
    parts = []
    parts.append(f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <title>技术分析报告 - {ticker_label}</title>
  <script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
           background: #1a1a2e; color: #e0e0e0; padding: 20px; }}
    .header {{ text-align: center; padding: 30px 20px; margin-bottom: 20px;
             background: #16213e; border-radius: 12px; }}
    .header h1 {{ color: #e94560; margin-bottom: 8px; }}
    .header .meta {{ color: #aaa; font-size: 14px; }}
    .stats {{ display: flex; justify-content: center; gap: 30px; margin-top: 16px; flex-wrap: wrap; }}
    .stat {{ background: #0f3460; padding: 14px 24px; border-radius: 8px; text-align: center; }}
    .stat .value {{ font-size: 22px; font-weight: bold; }}
    .stat .label {{ font-size: 12px; color: #aaa; }}
    .up {{ color: #ef5350; }} .down {{ color: #26a69a; }}
    .chart-container {{ background: #16213e; border-radius: 12px; padding: 10px; margin-bottom: 16px; }}
    .footer {{ text-align: center; color: #555; font-size: 12px; padding: 20px; }}
  </style>
</head>
<body>
<div class="header">
  <h1>{ticker_label} 技术分析报告</h1>
  <div class="meta">数据区间: {start_date} ~ {end_date} &nbsp;|&nbsp; 共 {len(df)} 个交易日</div>
  <div class="stats">
    <div class="stat">
      <div class="label">最新收盘价</div>
      <div class="value">{latest['close']:.2f}</div>
    </div>
    <div class="stat">
      <div class="label">区间涨跌幅</div>
      <div class="value {'up' if change_pct >= 0 else 'down'}">{change_pct:+.2f}%</div>
    </div>
    <div class="stat">
      <div class="label">最高价</div>
      <div class="value">{df['high'].max():.2f}</div>
    </div>
    <div class="stat">
      <div class="label">最低价</div>
      <div class="value">{df['low'].min():.2f}</div>
    </div>
    <div class="stat">
      <div class="label">区间振幅</div>
      <div class="value">{(df['high'].max()/df['low'].min()-1)*100:.2f}%</div>
    </div>
  </div>
</div>
""")

    # 嵌入图表
    chart_titles = [
        "K线图 + 均线 + 成交量",
        "MACD",
        "RSI (14)",
        "KDJ",
        "布林带 (Bollinger Bands)",
    ]
    for i, (fig, title) in enumerate(zip(figures, chart_titles)):
        parts.append(f'<div class="chart-container">')
        parts.append(f'<div id="chart_{i}" style="width:100%;"></div>')
        parts.append(f'</div>')
        # 用 Plotly JS 渲染
        parts.append(f'<script>')
        parts.append(
            f'var data_{i} = {fig.to_json()};'
        )
        parts.append(
            f'Plotly.newPlot("chart_{i}", data_{i}.data, data_{i}.layout, '
            f'{{responsive: true, displayModeBar: true}});'
        )
        parts.append(f'</script>')

    parts.append(f"""
<div class="footer">
  <p>报告生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")} &nbsp;|&nbsp;
  A股/港股技术分析工具 &nbsp;|&nbsp; 仅供参考，不构成投资建议</p>
</div>
</body></html>
""")

    os.makedirs(output_dir, exist_ok=True)
    filename = f"report_{ticker_label.replace('.', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    return filepath
