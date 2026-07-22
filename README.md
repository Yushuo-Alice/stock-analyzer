# 📈 A股/港股金融技术分析工具

基于 **Streamlit** 的交互式技术分析仪表盘。输入股票代码、选择时间范围，即可查看 K线图、MACD、RSI、KDJ、布林带等常用技术指标，并一键导出 HTML 分析报告。

> ⚠️ **免责声明**：本工具仅供学习和技术交流使用，不构成任何投资建议。股市有风险，投资需谨慎。

## ✨ 功能特性

- 🔍 **多市场支持** — 上海 A股、深圳 A股、港股（港股通）
- 📊 **交互式图表** — 基于 Plotly 的 K线图 + 成交量柱状图 + MACD / RSI / KDJ / 布林带
- 📡 **离线可用** — 内置本地模拟数据，断网也能完整体验全部功能
- 📥 **一键导出** — 生成 HTML 分析报告 + CSV 原始数据下载
- 🎛️ **灵活配置** — 支持日线/周线/月线切换，自定义日期范围
- ✅ **完整测试** — 7 个测试模块，覆盖 mock、指标计算、图表、导出和集成测试

## 📸 预览截图

<!-- TODO: 截图占位 -->

| 主界面 | 指标面板 |
|--------|----------|
| ![主界面](screenshots/01-main.png) | ![指标面板](screenshots/02-dashboard-top.png) |

| 完整仪表盘 | K线图+技术指标 |
|-------------|-----------------|
| ![完整仪表盘](screenshots/03-dashboard-full.png) | ![图表](screenshots/04-charts.png) |

## 🚀 快速开始

### 环境要求

- Python 3.9+
- pip

### 安装

```bash
# 克隆仓库
git clone https://github.com/YOUR_USERNAME/stock-analyzer.git
cd stock-analyzer

# 安装依赖
pip install -r requirements.txt
```

### 运行

```bash
streamlit run app.py
```

浏览器会自动打开 `http://localhost:8501`，在左侧输入股票代码即可开始分析。

### 快速测试

侧边栏提供了预设股票快速选择按钮（平安银行、贵州茅台、宁德时代、腾讯控股、阿里巴巴等），点击即可加载演示数据。

## 📁 项目结构

```
stock-analyzer/
├── app.py                  # 主入口（Streamlit 应用）
├── requirements.txt        # Python 依赖
├── run_tests.py            # 测试入口
├── data/
│   ├── fetcher.py          # 数据获取（akshare 真实数据 / 本地模拟）
│   └── mock.py             # 本地模拟行情数据
├── indicators/
│   └── technical.py        # 技术指标计算（MACD/RSI/KDJ/布林带/均线）
├── charts/
│   └── plotter.py          # Plotly 图表面板构建
├── report/
│   └── exporter.py         # HTML 报告导出
├── utils/
│   └── helpers.py          # 代码解析、日期等工具函数
├── tests/
│   ├── test_mock_data.py   # 模拟数据测试
│   ├── test_helpers.py     # 工具函数测试
│   ├── test_indicators.py  # 技术指标测试
│   ├── test_charts.py      # 图表生成测试
│   ├── test_exporter.py    # 报告导出测试
│   ├── test_fetcher.py     # 数据获取测试
│   └── test_integration.py # 集成测试
└── reports/                # 导出的 HTML 报告（gitignore）
```

## 🧪 运行测试

```bash
# 运行全部测试
python run_tests.py

# 仅单元测试（跳过集成测试）
python run_tests.py --quick

# 详细输出
python run_tests.py -v
```

## 🛠️ 技术栈

| 组件 | 技术 |
|------|------|
| 界面框架 | [Streamlit](https://streamlit.io/) |
| 图表 | [Plotly](https://plotly.com/python/) |
| 数据源 | [AKShare](https://akshare.akfamily.xyz/) |
| 数据处理 | Pandas + NumPy |
| 技术指标 | 手动实现（MACD / RSI / KDJ / 布林带 / 均线） |

## 📋 支持的技术指标

- **K线图** — 蜡烛图 + 成交量柱（红涨绿跌）
- **MACD** — DIF / DEA / 柱状图（金叉死叉标注）
- **RSI** — 相对强弱指数（14日，超买超卖标注）
- **KDJ** — 随机指标（K / D / J 三线）
- **布林带** — 中轨（MA20）+ 上下轨（±2σ）
- **均线** — MA5 / MA10 / MA20 / MA60

## 📝 许可

MIT License

---

> 💡 **提示**：勾选侧边栏「使用本地模拟数据」即可离线演示所有功能，适合快速体验。
