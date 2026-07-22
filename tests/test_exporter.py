# -*- coding: utf-8 -*-
"""测试: report/exporter.py —— HTML 报告导出"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import tempfile
import shutil
from data.mock import fetch_mock_data
from indicators.technical import compute_all
from charts.plotter import build_dashboard
from report.exporter import export_html


def make_figures():
    raw = fetch_mock_data("600519", "sh", "2024-01-01", "2025-06-30", "daily")
    df = compute_all(raw)
    return build_dashboard(df, title="茅台"), df


def test_export_html():
    """生成 HTML 报告 → 文件存在且大小合理"""
    figures, df = make_figures()
    tmpdir = tempfile.mkdtemp()
    try:
        path = export_html(figures, df, "600519.SH", output_dir=tmpdir)
        assert os.path.exists(path), f"报告文件不存在: {path}"
        size = os.path.getsize(path)
        assert size > 5000, f"报告太小: {size} bytes"
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "<!DOCTYPE html>" in content
        assert "600519.SH" in content
        assert "plotly" in content.lower()
        print(f"  [OK]  test_export_html 通过 ({size:,} bytes)")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def test_export_empty_df_raises():
    """空数据抛异常"""
    import pandas as pd
    figures, _ = make_figures()
    try:
        export_html(figures, pd.DataFrame(), "TEST")
        assert False, "应抛 ValueError"
    except ValueError:
        pass
    print(f"  [OK]  test_export_empty_df_raises 通过")


def test_output_dir_auto_created():
    """输出目录不存在时自动创建"""
    figures, df = make_figures()
    tmpdir = tempfile.mkdtemp()
    shutil.rmtree(tmpdir)  # 删掉
    nested = os.path.join(tmpdir, "sub", "deep")
    try:
        path = export_html(figures, df, "600519.SH", output_dir=nested)
        assert os.path.exists(path)
        print(f"  [OK]  test_output_dir_auto_created 通过")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


# ---------------
if __name__ == "__main__":
    print("=== 测试 report/exporter.py ===")
    test_export_html()
    test_export_empty_df_raises()
    test_output_dir_auto_created()
    print("[OK]  report/exporter.py 全部测试通过!")
