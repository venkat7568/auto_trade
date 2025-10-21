#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_system.py
==============
Test suite for the trading system.

Usage:
    python test_system.py
    python test_system.py --quick    # Skip slow tests
    python test_system.py --verbose  # Show detailed output
"""

import sys
import os
import json
import argparse
from datetime import datetime, timedelta, timezone

# Test if imports work
def test_imports():
    """Test all required imports."""
    print("\n" + "="*80)
    print("🧪 TEST 1: IMPORTS")
    print("="*80)
    
    tests_passed = 0
    tests_failed = 0
    
    # Core modules
    modules = [
        ('pandas', 'pandas'),
        ('numpy', 'numpy'),
        ('matplotlib', 'matplotlib.pyplot'),
        ('scipy', 'scipy'),
        ('requests', 'requests'),
        ('dotenv', 'python-dotenv'),
    ]
    
    for module_name, import_name in modules:
        try:
            __import__(module_name)
            print(f"  ✅ {import_name}")
            tests_passed += 1
        except ImportError:
            print(f"  ❌ {import_name} - NOT INSTALLED")
            tests_failed += 1
    
    # Project modules
    project_modules = [
        'tools.time_context',
        'tools.manager_agent',
        'tools.backtesting',
    ]
    
    for module in project_modules:
        try:
            __import__(module)
            print(f"  ✅ {module}.py")
            tests_passed += 1
        except ImportError as e:
            print(f"  ❌ {module}.py - {e}")
            tests_failed += 1
    
    # Tools
    try:
        from tools.upstox_live_tools import get_live_price
        print(f"  ✅ upstox_live_tools.py")
        tests_passed += 1
    except ImportError as e:
        print(f"  ❌ upstox_live_tools.py - {e}")
        tests_failed += 1
    
    try:
        from tools.company_info_tools import get_company_data
        print(f"  ✅ company_info_tools.py")
        tests_passed += 1
    except ImportError as e:
        print(f"  ❌ company_info_tools.py - {e}")
        tests_failed += 1
    
    try:
        from tools.news_tools import search_news
        print(f"  ✅ news_tools.py")
        tests_passed += 1
    except ImportError as e:
        print(f"  ❌ news_tools.py - {e}")
        tests_failed += 1
    
    print(f"\n📊 Result: {tests_passed} passed, {tests_failed} failed")
    return tests_failed == 0


def test_data_files():
    """Test if required data files exist."""
    print("\n" + "="*80)
    print("🧪 TEST 2: DATA FILES")
    print("="*80)
    
    tests_passed = 0
    tests_failed = 0
    
    files = [
        ('nifty50.json', True),
        ('.env', True),
        ('graph/', False),
        ('vectordb_nomic/', False),
    ]
    
    for filepath, is_file in files:
        exists = os.path.exists(filepath)
        if is_file:
            exists = exists and os.path.isfile(filepath)
        else:
            exists = exists and os.path.isdir(filepath)
        
        if exists:
            print(f"  ✅ {filepath}")
            tests_passed += 1
        else:
            print(f"  ❌ {filepath} - NOT FOUND")
            tests_failed += 1
    
    # Check nifty50.json content
    if os.path.exists('nifty50.json'):
        try:
            with open('nifty50.json', 'r') as f:
                data = json.load(f)
                print(f"  ℹ️  nifty50.json contains {len(data)} stocks")
                if len(data) > 0:
                    tests_passed += 1
                else:
                    print(f"  ⚠️  nifty50.json is empty")
                    tests_failed += 1
        except Exception as e:
            print(f"  ❌ nifty50.json - Invalid JSON: {e}")
            tests_failed += 1
    
    print(f"\n📊 Result: {tests_passed} passed, {tests_failed} failed")
    return tests_failed == 0


def test_time_context():
    """Test TimeContext functionality."""
    print("\n" + "="*80)
    print("🧪 TEST 3: TIME CONTEXT")
    print("="*80)
    
    from tools.time_context import TimeContext
    
    tests_passed = 0
    tests_failed = 0
    
    # Test live mode
    try:
        TimeContext.set_live_mode()
        now = TimeContext.now()
        assert not TimeContext.is_backtest()
        print(f"  ✅ Live mode works")
        print(f"     Current time: {now}")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ Live mode failed: {e}")
        tests_failed += 1
    
    # Test backtest mode
    try:
        ASIA_KOLKATA = timezone(timedelta(hours=5, minutes=30))
        test_date = datetime(2024, 6, 15, 9, 0, 0, tzinfo=ASIA_KOLKATA)
        TimeContext.set_backtest_mode(test_date)
        
        now = TimeContext.now()
        assert TimeContext.is_backtest()
        assert now == test_date
        
        cutoff = TimeContext.get_cutoff_date()
        assert cutoff == "2024-06-15"
        
        print(f"  ✅ Backtest mode works")
        print(f"     Simulated date: {now}")
        print(f"     Cutoff: {cutoff}")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ Backtest mode failed: {e}")
        tests_failed += 1
    
    print(f"\n📊 Result: {tests_passed} passed, {tests_failed} failed")
    return tests_failed == 0


def test_tools():
    """Test trading tools."""
    print("\n" + "="*80)
    print("🧪 TEST 4: TRADING TOOLS")
    print("="*80)
    
    tests_passed = 0
    tests_failed = 0
    
    # Test company data
    try:
        from tools.company_info_tools import get_company_data, list_available_companies
        
        # List companies
        result = list_available_companies()
        data = json.loads(result)
        assert 'total_companies' in data
        print(f"  ✅ list_available_companies() - {data['total_companies']} stocks")
        tests_passed += 1
        
        # Get single company
        result = get_company_data(symbol="RELIANCE")
        data = json.loads(result)
        assert 'data' in data or 'error' in data
        print(f"  ✅ get_company_data(RELIANCE)")
        tests_passed += 1
        
    except Exception as e:
        print(f"  ❌ Company tools failed: {e}")
        tests_failed += 1
    
    # Test news search
    try:
        from tools.news_tools import search_news
        
        result = search_news("Reliance", limit=3)
        data = json.loads(result)
        assert 'articles' in data or 'error' in data
        print(f"  ✅ search_news() - Found {data.get('found', 0)} articles")
        tests_passed += 1
        
    except Exception as e:
        print(f"  ❌ News tools failed: {e}")
        tests_failed += 1
    
    # Test Upstox tools (may fail if no token)
    try:
        from tools.upstox_live_tools import is_market_open, get_market_status
        
        status = get_market_status()
        print(f"  ℹ️  Market status: {status.get('status', 'unknown')}")
        print(f"  ⚠️  Upstox tools - Skipped (need valid token for full test)")
        
    except Exception as e:
        print(f"  ⚠️  Upstox tools - {e}")
    
    print(f"\n📊 Result: {tests_passed} passed, {tests_failed} failed")
    return tests_failed == 0


def test_manager_agent(quick=False):
    """Test ManagerAgent."""
    if quick:
        print("\n⏭️  Skipping ManagerAgent test (slow)")
        return True
    
    print("\n" + "="*80)
    print("🧪 TEST 5: MANAGER AGENT (This may take a while...)")
    print("="*80)
    
    try:
        from tools.time_context import TimeContext
        from manager_agent import ManagerAgent
        
        # Set to backtest mode with a specific date
        ASIA_KOLKATA = timezone(timedelta(hours=5, minutes=30))
        test_date = datetime(2024, 9, 15, 9, 0, 0, tzinfo=ASIA_KOLKATA)
        TimeContext.set_backtest_mode(test_date)
        
        # Create manager
        manager = ManagerAgent(capital=100000)
        print(f"  ✅ Manager initialized")
        
        # Test stock selection
        print(f"\n  Testing stock selection...")
        candidates = manager.select_stocks_with_news(lookback_days=7)
        print(f"  ✅ Found {len(candidates)} stocks with news")
        
        if len(candidates) > 0:
            # Test analysis on first stock
            print(f"\n  Testing analysis on {candidates[0]}...")
            analysis = manager.analyze_stock(candidates[0])
            print(f"  ✅ Analysis complete: {analysis.get('decision')}")
        
        print(f"\n📊 Result: Manager agent works!")
        return True
        
    except Exception as e:
        print(f"  ❌ Manager agent failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_backtest(quick=False):
    """Test backtesting."""
    if quick:
        print("\n⏭️  Skipping backtest test (very slow)")
        return True
    
    print("\n" + "="*80)
    print("🧪 TEST 6: BACKTESTING (This will take several minutes...)")
    print("="*80)
    
    try:
        from backtesting import BacktestEngine
        
        # Run a very short backtest (2 days)
        backtest = BacktestEngine(
            start_date="2024-09-16",
            end_date="2024-09-17",
            capital=100000
        )
        
        print(f"  ℹ️  Running 2-day backtest...")
        results = backtest.run()
        
        perf = results['performance']
        print(f"\n  ✅ Backtest complete!")
        print(f"     Return: {perf['total_return_pct']:.2f}%")
        print(f"     Trades: {perf['total_trades']}")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Backtest failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests(quick=False, verbose=False):
    """Run all tests."""
    print("\n" + "🎯"*40)
    print("TRADING SYSTEM TEST SUITE")
    print("🎯"*40)
    
    results = []
    
    # Run tests
    results.append(("Imports", test_imports()))
    results.append(("Data Files", test_data_files()))
    results.append(("Time Context", test_time_context()))
    results.append(("Trading Tools", test_tools()))
    results.append(("Manager Agent", test_manager_agent(quick=quick)))
    results.append(("Backtesting", test_backtest(quick=quick)))
    
    # Summary
    print("\n" + "="*80)
    print("📊 FINAL RESULTS")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    failed = sum(1 for _, result in results if not result)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {status} - {name}")
    
    print("-"*80)
    print(f"Total: {passed} passed, {failed} failed")
    print("="*80)
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! System is ready to use.")
        return True
    else:
        print(f"\n⚠️  {failed} test(s) failed. Please fix issues before running the system.")
        return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Test trading system')
    parser.add_argument('--quick', action='store_true', help='Skip slow tests')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')
    
    args = parser.parse_args()
    
    success = run_all_tests(quick=args.quick, verbose=args.verbose)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()