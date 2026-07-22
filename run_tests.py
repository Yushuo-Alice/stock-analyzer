# -*- coding: utf-8 -*-
"""
A股/港股技术分析工具 —— 全量测试
用法:
    python run_tests.py            # 运行全部
    python run_tests.py --quick    # 仅单元测试（跳过集成）
    python run_tests.py -v         # 详细输出
"""

import sys
import os
import time

TESTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests")
sys.path.insert(0, TESTS_DIR)


def run_module(module_name):
    """动态 import 并运行测试模块中的 main 逻辑"""
    import importlib
    mod = importlib.import_module(module_name)

    start = time.time()
    failed = False
    error_msg = ""

    # 查找所有 test_ 开头的函数并逐一执行
    test_funcs = [
        (name, obj) for name, obj in mod.__dict__.items()
        if name.startswith("test_") and callable(obj)
    ]

    if test_funcs:
        for name, func in test_funcs:
            try:
                func()
            except Exception as e:
                failed = True
                error_msg = f"{name}: {e}"
                print(f"    [FAIL] {name}: {e}")
                break
    else:
        print(f"  [WARN] 未找到 test_ 函数，请检查模块")
        return False

    elapsed = time.time() - start
    if not failed:
        print(f"  [OK] {module_name} 全部通过 ({elapsed:.1f}s)")
    else:
        print(f"  [FAIL] {module_name} ({error_msg})")
    return not failed


def main():
    import argparse
    p = argparse.ArgumentParser(description="技术分析工具测试")
    p.add_argument("--quick", action="store_true", help="跳过集成测试")
    args = p.parse_args()

    modules = [
        "test_mock_data",
        "test_helpers",
        "test_indicators",
        "test_charts",
        "test_exporter",
        "test_fetcher",
    ]
    if not args.quick:
        modules.append("test_integration")

    print("=" * 60)
    print(f"  A股/港股技术分析工具 -- 测试套件 ({len(modules)} 个模块)")
    print("=" * 60)

    total_start = time.time()
    passed = 0
    for mod in modules:
        print(f"\n[TEST] {mod}")
        if run_module(mod):
            passed += 1

    total_elapsed = time.time() - total_start
    print("\n" + "=" * 60)
    print(f"  结果: {passed}/{len(modules)} 通过 ({total_elapsed:.1f}s)")
    if passed == len(modules):
        print("  [OK] 全部通过!")
    else:
        print(f"  [FAIL] {len(modules) - passed} 个模块失败")
    print("=" * 60)


if __name__ == "__main__":
    main()
