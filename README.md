# 📈 A股/港股金融技术分析工具

> 基于 Python + Streamlit + Plotly 的交互式金融技术分析仪表盘 | Interactive Technical Analysis Dashboard for Chinese A-Shares & HK Stocks

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.60-FF4B4B.svg)](https://streamlit.io/)
[![Plotly](https://img.shields.io/badge/Plotly-5.17+-3F4F75.svg)](https://plotly.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📖 项目简介

本项目设计并实现了一款面向 **A股（上海/深圳）** 和 **港股** 市场的交互式技术分析工具。系统基于 Streamlit 框架搭建 Web 界面，通过 AKShare 金融数据库获取行情数据，手工实现了 MACD、RSI、KDJ、布林带等经典技术指标的计算逻辑，并利用 Plotly 构建了包含 K 线图、成交量柱状图和多项指标面板的交互式仪表盘。

**核心特点：**

- 🆓 **完全免费** — 技术选型全部基于开源生态（Python + Streamlit + Plotly + AKShare），总成本为零
- 📡 **离线可用** — 内置本地模拟数据引擎（几何布朗运动 + 均值回归），断网也能完整体验
- 🔬 **手工算法** — 所有技术指标从底层公式出发手工实现，无外部指标库依赖
- 📊 **五维面板** — K线主图 + MACD + RSI + KDJ + 布林带，支持鼠标缩放、悬浮查看
- 📥 **一键导出** — 生成暗色主题的独立 HTML 分析报告，无需任何附加软件即可查看

> ⚠️ **免责声明**：本工具仅供学习和技术交流使用，所有技术指标分析结果不构成任何投资建议。股市有风险，投资需谨慎。

---

## 📸 界面预览

### 首页 — 输入股票代码开始分析

![首页](screenshots/01_landing.png)

### K线主图 + 均线 + 成交量 — 贵州茅台 (600519)

![K线图](screenshots/02_kline_chart.png)

### 港股分析 — 腾讯控股 (00700)

![港股](screenshots/03_hk_stock.png)

### 五维技术分析面板 — 宁德时代 (300750)

![指标面板](screenshots/04_ningde_times.png)

### 导出报告 + 数据预览

![导出](screenshots/05_export_section.png)

---

## 🚀 快速开始

### 环境要求

- Python 3.9+
- pip

### 安装与运行

```bash
# 克隆仓库
git clone https://github.com/Yushuo-Alice/stock-analyzer.git
cd stock-analyzer

# 创建虚拟环境（推荐）
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt

# 启动应用
streamlit run app.py
```

浏览器访问 `http://localhost:8501`，在左侧输入股票代码即可开始分析。

### 快速体验

侧边栏提供了 **8 只预设热门股票** 的快速选择按钮，涵盖 A 股和港股代表性标的：

| 代码 | 名称 | 市场 |
|------|------|------|
| `600000` | 浦发银行 | 上海 A股 |
| `600519` | 贵州茅台 | 上海 A股 |
| `601318` | 中国平安 | 上海 A股 |
| `000001` | 平安银行 | 深圳 A股 |
| `000858` | 五粮液 | 深圳 A股 |
| `300750` | 宁德时代 | 深圳 A股 |
| `00700` | 腾讯控股 | 港股 |
| `09988` | 阿里巴巴 | 港股 |

---

## 📊 技术指标说明

本项目集成了五大类最经典的技术指标，覆盖趋势跟踪、动量分析和波动率测量三个维度。

### K线图与移动平均线（MA）

每根 K 线包含开盘价、收盘价、最高价和最低价四个关键价格信息。红色（阳线）表示买方力量占主导，绿色（阴线）表示卖方力量更强。

系统叠加 **MA5 / MA10 / MA20 / MA60** 四条移动平均线，分别对应短期、中期和长期趋势参考。短期均线上穿长期均线形成「黄金交叉」，反之形成「死亡交叉」。

### MACD 指标

MACD（指数平滑异同移动平均线）由 DIF（快线）、DEA（慢线）和 MACD 柱三要素构成。DIF 上穿 DEA 产生金叉信号，下穿产生死叉信号。MACD 柱的长度变化反映趋势强弱——柱线持续伸长意味着趋势加强，持续缩短可能预示趋势转变。

### RSI 相对强弱指数

RSI 值域为 0-100，采用 14 日周期参数。RSI > 70 表示超买状态，RSI < 30 表示超卖状态。30-70 之间运行意味着市场处于正常震荡格局。

### KDJ 随机指标

由 K、D、J 三条曲线组成，其中 J 线最为灵敏。KDJ > 80 为超买区域，< 20 为超卖区域。在震荡市行情中，将 RSI 与 KDJ 结合使用可有效过滤部分虚假信号。

### 布林带（Bollinger Bands）

由中轨（MA20）、上轨（中轨 + 2σ）和下轨（中轨 − 2σ）组成。基于正态分布原理，价格约有 95% 的概率落在上下轨之间。带宽收窄（收口）往往预示大幅波动即将到来，带宽扩张（张口）则表明趋势正在展开。

---

## 📁 项目架构

```
stock-analyzer/
├── app.py                     # 主入口（Streamlit 应用）
├── requirements.txt           # Python 依赖
├── run_tests.py               # 测试运行器
├── data/
│   ├── fetcher.py             # 数据获取（AKShare → 自动降级为本地模拟）
│   └── mock.py                # 本地模拟行情数据（几何布朗运动 + 均值回归）
├── indicators/
│   └── technical.py           # 技术指标计算（纯 pandas/numpy 实现）
├── charts/
│   └── plotter.py             # Plotly 五版面交互式图表构建
├── report/
│   └── exporter.py            # 独立 HTML 报告导出
├── utils/
│   └── helpers.py             # 股票代码解析、日期工具
├── tests/                     # 7 个测试模块
│   ├── test_mock_data.py
│   ├── test_helpers.py
│   ├── test_indicators.py
│   ├── test_charts.py
│   ├── test_exporter.py
│   ├── test_fetcher.py
│   └── test_integration.py
├── screenshots/               # 界面截图
└── reports/                   # 导出的 HTML 报告（gitignore）
```

### 数据流

```
用户输入（股票代码、日期、周期）
        │
        ▼
   utils/helpers.py  ── 解析代码，识别市场（sh/sz/hk）
        │
        ▼
   data/fetcher.py   ── 获取行情数据（AKShare → 自动降级模拟数据）
        │
        ▼
   indicators/technical.py ── 计算全部技术指标（纯 pandas/numpy）
        │
        ▼
   charts/plotter.py ── 构建五面板交互式仪表盘（Plotly）
        │
        ▼
   report/exporter.py ── 导出独立 HTML 分析报告
```

### 关键设计决策

- **Mock-first 降级**：`data/fetcher.py` 维护模块级 `_network_available` 标志。AKShare 请求失败后自动切换为本地模拟数据，侧边栏支持手动切换
- **模拟数据可复现**：基于 `hash(symbol)` 设定随机种子，同一股票始终产生相同的历史序列
- **几何布朗运动 + 均值回归**：模拟引擎生成接近真实市场走势的 OHLCV 数据
- **指标纯函数**：每个 `compute_*()` 函数复制 DataFrame、追加列并返回，无副作用
- **列名归一化**：AKShare 中文列名统一映射为英文字段（`date, open, high, low, close, volume, ...`）

---

## 🧪 测试

```bash
# 运行全部测试
python run_tests.py

# 仅单元测试（跳过集成测试）
python run_tests.py --quick

# 详细输出
python run_tests.py -v
```

| 测试模块 | 覆盖内容 |
|----------|----------|
| `test_mock_data.py` | 模拟 OHLCV 生成、周期重采样、预设完整性 |
| `test_helpers.py` | `resolve_ticker()` 市场识别（sh/sz/hk） |
| `test_indicators.py` | 全部 `compute_*()` 函数 — 列正确性、值范围 |
| `test_charts.py` | `build_dashboard()` 及各图表函数返回有效 Figure |
| `test_exporter.py` | HTML 报告文件生成 |
| `test_fetcher.py` | 真实/模拟数据获取路径 |
| `test_integration.py` | 端到端：数据获取 → 指标 → 图表 → 导出 |

---

## 🛠️ 技术栈

| 组件 | 技术 |
|------|------|
| Web 框架 | [Streamlit](https://streamlit.io/) 1.60 |
| 图表引擎 | [Plotly](https://plotly.com/python/) 5.17+ |
| 数据源 | [AKShare](https://akshare.akfamily.xyz/) |
| 数据处理 | Pandas 2.0+ / NumPy 1.24+ |
| 技术指标 | 纯 pandas/numpy 手工实现 |
| 测试 | 自定义轻量测试框架（无 pytest 依赖） |

---

## 📝 开发说明

本项目的开发遵循软件工程基本实践，采用模块化设计，核心功能封装于独立模块并通过统一数据接口协作。

在代码实现阶段，借助 AI 编程辅助工具（Claude Code）完成部分重复性代码模板的生成、单元测试框架的搭建与异常处理逻辑的补全，有效提升了开发与测试的效率。所有金融模型的数学推导、系统架构的设计决策与技术指标的实现逻辑均由人工独立完成与验证。

---

## 📄 许可

MIT License © 2025

---

> 💡 **提示**：勾选侧边栏「使用本地模拟数据」即可离线演示所有功能，适合快速体验和教学场景。
