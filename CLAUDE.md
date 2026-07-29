# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

A Streamlit-based interactive technical analysis dashboard for A-shares (Shanghai/Shenzhen) and Hong Kong stocks. Users input a ticker, select a date range, and view candlestick charts with MACD, RSI, KDJ, and Bollinger Bands. Reports can be exported as standalone HTML files.

## Commands

```bash
# Run the app
streamlit run app.py

# Install dependencies
pip install -r requirements.txt

# Run all tests
python run_tests.py

# Unit tests only (skip integration)
python run_tests.py --quick

# Verbose output
python run_tests.py -v
```

There is no linting or type-checking setup.

## Architecture

```
 user input (ticker, dates, period)
        │
        ▼
   utils/helpers.py          ── resolve_ticker() parses the ticker string,
        │                        determines market (sh/sz/hk)
        ▼
   data/fetcher.py           ── fetch_stock_data() unified entry:
   data/mock.py                  tries akshare first, auto-falls back to
        │                        local mock data (geometric Brownian motion)
        ▼
   indicators/technical.py   ── compute_all() runs on the returned DataFrame:
        │                        MA(5/10/20/60), MACD, RSI(14), Bollinger,
        │                        KDJ, volume MA — all pure pandas/numpy, no
        │                        external indicator library
        ▼
   charts/plotter.py         ── build_dashboard() returns a list of 5 Plotly
        │                        figures: K-line+volume, MACD, RSI, KDJ, BB
        ▼
   report/exporter.py        ── export_html() writes a self-contained HTML
        │                        file with Plotly.js CDN, dark-themed CSS
        ▼
   app.py (Streamlit)        ── renders sidebar controls, metrics row, charts,
                                 and download buttons for HTML report + CSV
```

### Key design decisions

- **Mock-first fallback**: `data/fetcher.py` maintains a module-level `_network_available` flag. When akshare fails after retries, it flips to `False` and all subsequent calls use `data/mock.py`. The sidebar checkbox lets users toggle this manually.
- **Mock data reproducibility**: `_generate_ohlcv()` seeds the RNG with `hash(symbol)` so the same ticker always produces the same historical series.
- **Column name normalization**: Both `fetch_a_stock()` and `fetch_hk_stock()` map akshare's Chinese column names to a unified English schema (`date, open, high, low, close, volume, amount, ...`) before returning.
- **Indicators are pure functions**: Each `compute_*()` function in `indicators/technical.py` copies the DataFrame, appends its columns, and returns it. `compute_all()` chains them. No side effects, no class state.
- **Period resampling**: Mock data is always generated as daily, then `resample_period()` in `mock.py` aggregates to weekly/monthly on demand.
- **Tests are plain functions**: Each test file defines `test_*` functions. `run_tests.py` discovers them via `dir()`, calls each one, and reports pass/fail — no pytest/unittest dependency.

### Test module purposes

| Module | What it covers |
|---|---|
| `test_mock_data.py` | Mock OHLCV generation, resampling, preset integrity |
| `test_helpers.py` | `resolve_ticker()` market detection for sh/sz/hk |
| `test_indicators.py` | All `compute_*()` functions — correct columns, value ranges |
| `test_charts.py` | `build_dashboard()` and individual plot functions return valid figures |
| `test_exporter.py` | HTML report file generation |
| `test_fetcher.py` | Real/mock data fetching paths |
| `test_integration.py` | End-to-end: fetch → indicators → charts → export |
