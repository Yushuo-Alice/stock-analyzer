"""
A股/港股金融技术分析工具
========================
基于 Streamlit 的交互式技术分析仪表盘。
输入股票代码、选择时间范围 → 查看技术指标图表 → 导出分析报告。
"""

import streamlit as st
import sys
import os
import pandas as pd
from datetime import datetime, timedelta

# 将项目根目录加入 path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.helpers import resolve_ticker, default_date_range
from data.fetcher import fetch_stock_data, is_network_available
from data.mock import get_stock_name, STOCK_PRESETS
from indicators.technical import compute_all
from charts.plotter import build_dashboard
from report.exporter import export_html


@st.cache_data(ttl="10m", show_spinner=False)
def _compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """缓存技术指标计算结果，避免重复计算。"""
    return compute_all(df)


# ── 页面设置 ──
st.set_page_config(
    page_title="A股/港股技术分析工具",
    page_icon=":material/stacked_line_chart:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── 侧边栏 ──
st.sidebar.markdown("## :material/stacked_line_chart: 股票技术分析")
st.sidebar.space("small")

# 股票代码输入
ticker_input = st.sidebar.text_input(
    "股票代码",
    placeholder="例: 600000 / 000001 / 00700",
    help="支持 A股（6位代码）和港股（1-5位代码）。"
         "上海: 6xxxxx, 5xxxxx, 9xxxxx；深圳: 0xxxxx, 3xxxxx, 2xxxxx",
    icon=":material/search:",
).strip()

# 预设按钮（从本地模拟数据预设中读取，确保演示可用）
st.sidebar.markdown("**快速选择:**")
presets = {info["name"]: code for code, info in STOCK_PRESETS.items()}
preset_codes = list(presets.items())
# 每行 2 个按钮
for row_start in range(0, len(preset_codes), 2):
    cols = st.sidebar.columns(2)
    for j in range(2):
        idx = row_start + j
        if idx < len(preset_codes):
            name, code = preset_codes[idx]
            if cols[j].button(name, key=f"preset_{code}", width="stretch"):
                ticker_input = code
                st.session_state["ticker"] = code

# 模拟数据开关
st.sidebar.space("small")
use_mock = st.sidebar.checkbox(
    "使用本地模拟数据",
    value=not is_network_available(),
    help="勾选后使用本地生成的模拟行情数据，无需网络即可演示所有功能。",
)
if use_mock:
    from data.fetcher import set_network_available
    set_network_available(False)

# K线周期
period = st.sidebar.segmented_control(
    "K线周期",
    options=["daily", "weekly", "monthly"],
    format_func=lambda x: {"daily": "日线", "weekly": "周线", "monthly": "月线"}[x],
    default="daily",
)

# 日期范围
def_start, def_end = default_date_range()
date_range = st.sidebar.date_input(
    "时间范围",
    value=(def_start, def_end),
    min_value=datetime(2000, 1, 1),
    max_value=datetime.now(),
)

# ── 主区域 ──
st.title(":material/stacked_line_chart: A股/港股 金融技术分析工具")
st.caption("输入股票代码即可查看 K线图、MACD、RSI、KDJ、布林带等常用技术指标，并导出分析报告。不构成投资建议。")

if not ticker_input:
    with st.container(border=True):
        st.info("请在左侧输入股票代码开始分析，或点击快速选择按钮", icon=":material/info:")
        st.markdown("""
        ### 使用说明
        | 市场 | 代码格式 | 示例 |
        |------|---------|------|
        | 上海 A股 | 6位数字（6/5/9开头） | `600000` 浦发银行, `600519` 贵州茅台 |
        | 深圳 A股 | 6位数字（0/3/2开头） | `000001` 平安银行, `300750` 宁德时代 |
        | 港股 | 1-5位数字 | `00700` 腾讯控股, `09988` 阿里巴巴 |

        > :material/check_circle: **离线可用**：所有预设股票均已内置本地模拟数据，即使断网也能完整体验全部功能。
        """)
    st.stop()

# ── 解析代码 ──
try:
    info = resolve_ticker(ticker_input)
except ValueError as e:
    st.error(f"❌ {e}")
    st.stop()

# ── 获取数据 ──
if len(date_range) < 2:
    st.error("请选择完整的日期范围（起止日期）")
    st.stop()

start_str = date_range[0].strftime("%Y-%m-%d")
end_str = date_range[1].strftime("%Y-%m-%d")

st.markdown(f"**当前分析:** `{info['label']}` | 周期: {period} | {start_str} ~ {end_str}")

# 模拟数据提示
if not is_network_available():
    st.warning(
        "**演示模式** — 当前使用本地模拟数据，所有技术指标和图表功能完全可用，"
        "但数据不代表真实行情。联网后取消勾选侧边栏的「使用本地模拟数据」即可恢复真实数据。",
        icon=":material/wifi_off:",
    )

with st.spinner(f"正在获取 {info['label']} 数据..."):
    try:
        raw_df = fetch_stock_data(
            info["symbol"], info["market"],
            start_str, end_str, period,
        )
    except Exception as e:
        st.error(f"❌ 数据获取失败: {e}")
        st.stop()

if raw_df.empty:
    st.error(f"未获取到 {info['label']} 的数据，请检查代码或日期范围是否正确")
    st.stop()

# ── 计算指标 ──
with st.spinner("正在计算技术指标..."):
    df = _compute_indicators(raw_df)

# ── 数据概览 ──
st.space("small")
latest = df.iloc[-1]
first_close = df["close"].iloc[0]
change_pct = (latest["close"] - first_close) / first_close * 100

with st.container(horizontal=True):
    st.metric("最新收盘价", f"{latest['close']:.2f}", border=True)
    st.metric("区间涨跌幅", f"{change_pct:+.2f}%",
              delta=f"{change_pct:+.2f}%", border=True)
    st.metric("最高价", f"{df['high'].max():.2f}", border=True)
    st.metric("最低价", f"{df['low'].min():.2f}", border=True)
    st.metric("交易日数", len(df), border=True)

# 最近指标值
if "RSI" in df.columns and pd.notna(latest.get("RSI")):
    st.caption(
        f"最新指标: "
        f"RSI :blue-background[{latest['RSI']:.1f}]  "
        f"K :orange-background[{latest.get('K', 'N/A')}]  "
        f"D :blue-background[{latest.get('D', 'N/A')}]  "
        f"J :red-background[{latest.get('J', 'N/A')}]"
    )

# ── 图表面板 ──
st.space("small")
st.subheader(":material/analytics: 技术分析图表")
chart_title = f"{info['label']} ({period})"

try:
    figures = build_dashboard(df, title=chart_title)
except Exception as e:
    st.error(f"图表生成失败: {e}")
    st.stop()

# 渲染图表
for i, fig in enumerate(figures):
    with st.container(border=True):
        st.plotly_chart(fig, width="stretch", key=f"chart_{i}")

# ── 导出报告 ──
st.space("small")
st.subheader(":material/download: 导出分析报告")

if st.button("导出 HTML 报告", icon=":material/picture_as_pdf:"):
    with st.spinner("正在生成报告..."):
        try:
            report_dir = os.path.join(os.path.dirname(__file__), "reports")
            report_path = export_html(figures, df, info["label"], output_dir=report_dir)
            st.success(f"报告已生成: `{os.path.basename(report_path)}`", icon=":material/check_circle:")
            with open(report_path, "r", encoding="utf-8") as f:
                st.download_button(
                    label="下载 HTML 报告",
                    data=f.read(),
                    file_name=os.path.basename(report_path),
                    mime="text/html",
                    icon=":material/download:",
                )
        except Exception as e:
            st.error(f"报告生成失败: {e}")

# ── 数据预览 ──
with st.expander("查看原始数据", icon=":material/table_chart:"):
    st.dataframe(
        df.sort_values("date", ascending=False).head(100),
        hide_index=True,
    )
    csv = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="导出 CSV 数据",
        data=csv,
        file_name=f"{info['label'].replace('.', '_')}_data.csv",
        mime="text/csv",
        icon=":material/download:",
    )
