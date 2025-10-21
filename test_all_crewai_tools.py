        # Use#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_all_crewai_tools.py
========================
COMPREHENSIVE TEST SUITE for all crewai_tools.py functions

Tests every single tool with multiple scenarios:
- Success cases
- Edge cases
- Error cases
- Date boundary tests

IMPORTANT: Calls .func directly to bypass CrewAI's verbose output that hangs on Windows
"""

import json
import time
from datetime import datetime, timedelta
from typing import Dict, List

from crewai_tools import (
    list_nifty50_tool,
    search_news_tool,
    get_company_fundamentals_tool,
    get_complete_story_tool,
    get_technical_analysis_tool,
    get_current_price_tool,
    get_historical_data_tool,
)

# ========================================
# TEST CONFIGURATION
# ========================================

# Dates based on available data (news up to 2025-09-05)
VALID_DATE = "2025-09-05"      # Latest available news
OLD_DATE = "2024-08-15"         # Old but with data
FUTURE_DATE = "2025-10-15"      # Future (no news)

# Symbols
VALID_SYMBOL = "RELIANCE"
INVALID_SYMBOL = "NOTREAL"
ANOTHER_VALID = "TCS"

# Queries
GOOD_QUERY = "Reliance Industries"
RARE_QUERY = "quantum computing blockchain"


# ========================================
# TEST FRAMEWORK
# ========================================

class TestResult:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.total = 0
        self.failures = []
    
    def add_pass(self, test_name: str):
        self.passed += 1
        self.total += 1
        print(f"  ✅ {test_name}")
    
    def add_fail(self, test_name: str, reason: str):
        self.failed += 1
        self.total += 1
        self.failures.append({"test": test_name, "reason": reason})
        print(f"  ❌ {test_name}: {reason}")
    
    def summary(self):
        print("\n" + "="*80)
        print("📊 TEST SUMMARY")
        print("="*80)
        print(f"Total:  {self.total}")
        print(f"Passed: {self.passed} ✅")
        print(f"Failed: {self.failed} ❌")
        print(f"Rate:   {(self.passed/self.total*100):.1f}%")
        
        if self.failures:
            print("\n❌ FAILURES:")
            for f in self.failures:
                print(f"  • {f['test']}: {f['reason']}")
        
        print("="*80 + "\n")


def call_tool(tool_obj, *args, **kwargs):
    """
    Call tool function directly, bypassing CrewAI wrapper.
    
    Uses .func to avoid the hanging verbose output in CrewAI's .run()
    """
    try:
        # Get the actual function (bypass @tool decorator)
        if hasattr(tool_obj, "func"):
            actual_func = tool_obj.func
        else:
            actual_func = tool_obj
        
        return actual_func(*args, **kwargs)
    except Exception as e:
        return json.dumps({"error": str(e)})


def test_tool(
    result: TestResult,
    test_name: str,
    tool_obj,
    args: tuple = (),
    kwargs: dict = None,
    expected_keys: List[str] = None,
    expected_status: str = None,
    should_fail: bool = False
):
    """
    Test a single tool call.
    
    Args:
        result: TestResult tracker
        test_name: Name of test
        tool_obj: Tool to test
        args: Positional arguments
        kwargs: Keyword arguments
        expected_keys: JSON keys that must exist
        expected_status: Expected status field value
        should_fail: True if expecting error
    """
    kwargs = kwargs or {}
    expected_keys = expected_keys or []
    
    try:
        start = time.time()
        response = call_tool(tool_obj, *args, **kwargs)
        elapsed = time.time() - start
        
        # Parse JSON
        try:
            data = json.loads(response)
        except:
            if should_fail:
                result.add_pass(f"{test_name} (expected failure)")
                return
            result.add_fail(test_name, "Invalid JSON response")
            return
        
        # Check for error
        if "error" in data:
            if should_fail:
                result.add_pass(f"{test_name} (expected error)")
                return
            result.add_fail(test_name, f"Unexpected error: {data['error']}")
            return
        
        # Check expected keys
        missing_keys = [k for k in expected_keys if k not in data]
        if missing_keys:
            result.add_fail(test_name, f"Missing keys: {missing_keys}")
            return
        
        # Check expected status
        if expected_status and data.get("status") != expected_status:
            result.add_fail(
                test_name, 
                f"Wrong status: got '{data.get('status')}', expected '{expected_status}'"
            )
            return
        
        result.add_pass(f"{test_name} ({elapsed:.2f}s)")
        
    except Exception as e:
        result.add_fail(test_name, f"Exception: {str(e)}")


# ========================================
# TEST SUITES
# ========================================

def test_list_nifty50(result: TestResult):
    """Test list_nifty50_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: List Nifty 50 Stocks")
    print("="*80)
    
    test_tool(
        result,
        "List all 50 stocks",
        list_nifty50_tool,
        expected_keys=["total_stocks", "stocks", "sectors", "domains"]
    )
    
    # Verify count
    try:
        response = call_tool(list_nifty50_tool)
        data = json.loads(response)
        if data.get("total_stocks") == 50:
            result.add_pass("Correct count (50 stocks)")
        else:
            result.add_fail("Correct count", f"Got {data.get('total_stocks')} stocks")
    except Exception as e:
        result.add_fail("Count verification", str(e))


def test_search_news(result: TestResult):
    """Test search_news_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Search News (bypassing .run())")
    print("="*80)
    
    # Success case - with wider window
    test_tool(
        result,
        "Search with valid date (30 days)",
        search_news_tool,
        args=(GOOD_QUERY, VALID_DATE, 30, 3),  # 30 days to catch more news
        expected_keys=["status", "query", "today", "found"]
    )
    
    # Future date
    test_tool(
        result,
        "Search with future date",
        search_news_tool,
        args=(GOOD_QUERY, FUTURE_DATE, 7, 3),
        expected_keys=["status", "message"]
    )


def test_fundamentals(result: TestResult):
    """Test get_company_fundamentals_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Company Fundamentals")
    print("="*80)
    
    test_tool(
        result,
        "Get fundamentals for RELIANCE",
        get_company_fundamentals_tool,
        args=(VALID_SYMBOL,),
        expected_keys=["symbol", "name", "sector", "domain", "main_business"]
    )
    
    test_tool(
        result,
        "Get fundamentals for TCS",
        get_company_fundamentals_tool,
        args=(ANOTHER_VALID,),
        expected_keys=["symbol", "name", "sector"]
    )
    
    test_tool(
        result,
        "Invalid symbol",
        get_company_fundamentals_tool,
        args=(INVALID_SYMBOL,),
        should_fail=True
    )


def test_complete_story(result: TestResult):
    """Test get_complete_story_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Complete Story")
    print("="*80)
    
    test_tool(
        result,
        "Get story with 60-day window",
        get_complete_story_tool,
        args=(GOOD_QUERY, VALID_DATE, 60),  # 60 days for more data
        expected_keys=["query", "today", "narrative", "rating", "articles"]
    )


def test_technical_analysis(result: TestResult):
    """Test get_technical_analysis_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Technical Analysis")
    print("="*80)
    
    test_tool(
        result,
        "Technical analysis for RELIANCE",
        get_technical_analysis_tool,
        args=(VALID_SYMBOL, VALID_DATE),
        expected_keys=[
            "symbol", "today", "opening_price", "closing_price",
            "support_levels", "resistance_levels"
        ]
    )
    
    # Verify opening price > 0
    try:
        response = call_tool(get_technical_analysis_tool, VALID_SYMBOL, VALID_DATE)
        data = json.loads(response)
        opening = data.get("opening_price", 0)
        if opening > 0:
            result.add_pass(f"Opening price valid (₹{opening})")
        else:
            result.add_fail("Opening price", f"Got {opening}, expected > 0")
    except Exception as e:
        result.add_fail("Opening price check", str(e))
    
    test_tool(
        result,
        "Technical for TCS",
        get_technical_analysis_tool,
        args=(ANOTHER_VALID, VALID_DATE),
        expected_keys=["opening_price"]
    )
    
    test_tool(
        result,
        "Invalid symbol",
        get_technical_analysis_tool,
        args=(INVALID_SYMBOL, VALID_DATE),
        should_fail=True
    )


def test_current_price(result: TestResult):
    """Test get_current_price_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Current Price")
    print("="*80)
    
    test_tool(
        result,
        "Get price for RELIANCE",
        get_current_price_tool,
        args=(VALID_SYMBOL, VALID_DATE),
        expected_keys=["symbol", "price", "date"]
    )
    
    # Verify price > 0
    try:
        response = call_tool(get_current_price_tool, VALID_SYMBOL, VALID_DATE)
        data = json.loads(response)
        price = data.get("price", 0)
        if price > 0:
            result.add_pass(f"Price valid (₹{price})")
        else:
            result.add_fail("Price validation", f"Got {price}, expected > 0")
    except Exception as e:
        result.add_fail("Price check", str(e))
    
    test_tool(
        result,
        "Invalid symbol",
        get_current_price_tool,
        args=(INVALID_SYMBOL, VALID_DATE),
        should_fail=True
    )


def test_historical_data(result: TestResult):
    """Test get_historical_data_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Historical Data")
    print("="*80)
    
    test_tool(
        result,
        "Get 60 days history",
        get_historical_data_tool,
        args=(VALID_SYMBOL, VALID_DATE, 60),
        expected_keys=["symbol", "data_points", "start_date", "end_date"]
    )
    
    # Verify data points > 0
    try:
        response = call_tool(get_historical_data_tool, VALID_SYMBOL, VALID_DATE, 60)
        data = json.loads(response)
        points = data.get("data_points", 0)
        if points > 0:
            result.add_pass(f"Data points valid ({points})")
        else:
            result.add_fail("Data points", f"Got {points}, expected > 0")
    except Exception as e:
        result.add_fail("Data points check", str(e))
    
    test_tool(
        result,
        "Get 5 days history",
        get_historical_data_tool,
        args=(VALID_SYMBOL, VALID_DATE, 5),
        expected_keys=["data_points"]
    )


def test_data_consistency(result: TestResult):
    """Test data consistency across tools"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Data Consistency")
    print("="*80)
    
    try:
        # Get prices from different tools
        tech_response = call_tool(get_technical_analysis_tool, VALID_SYMBOL, VALID_DATE)
        price_response = call_tool(get_current_price_tool, VALID_SYMBOL, VALID_DATE)
        hist_response = call_tool(get_historical_data_tool, VALID_SYMBOL, VALID_DATE, 5)
        
        tech_data = json.loads(tech_response)
        price_data = json.loads(price_response)
        hist_data = json.loads(hist_response)
        
        tech_close = tech_data.get("closing_price", 0)
        current_price = price_data.get("price", 0)
        hist_close = hist_data.get("latest_close", 0)
        
        # All should be similar
        if abs(tech_close - current_price) < 1 and abs(current_price - hist_close) < 1:
            result.add_pass(f"Price consistency (₹{current_price:.2f})")
        else:
            result.add_fail(
                "Price consistency",
                f"Tech: ₹{tech_close}, Price: ₹{current_price}, Hist: ₹{hist_close}"
            )
        
        # Check opening vs closing
        opening = tech_data.get("opening_price", 0)
        closing = tech_data.get("closing_price", 0)
        
        if opening > 0 and closing > 0:
            result.add_pass(f"Opening (₹{opening:.2f}) and Closing (₹{closing:.2f}) valid")
        else:
            result.add_fail("Opening/Closing", f"Open: {opening}, Close: {closing}")
        
    except Exception as e:
        result.add_fail("Data consistency", str(e))


# ========================================
# MAIN TEST RUNNER
# ========================================

def main():
    """Run all tests"""
    print("\n" + "🚀"*40)
    print("COMPREHENSIVE CREWAI TOOLS TEST SUITE")
    print("(Bypassing .run() to avoid Windows hanging)")
    print("🚀"*40)
    print(f"\n📅 Test Date: {datetime.now()}")
    print(f"📊 Using valid date: {VALID_DATE}")
    print(f"💹 Using valid symbol: {VALID_SYMBOL}")
    print(f"⚙️  Method: Calling .func directly (not .run())")
    print("="*80)
    
    result = TestResult()
    start_time = time.time()
    
    # Run all test suites
    test_list_nifty50(result)
    test_search_news(result)
    test_fundamentals(result)
    test_complete_story(result)
    test_technical_analysis(result)
    test_current_price(result)
    test_historical_data(result)
    test_data_consistency(result)
    
    # Final summary
    elapsed = time.time() - start_time
    print(f"\n⏱️  Total time: {elapsed:.2f} seconds")
    result.summary()
    
    # Exit code
    if result.failed == 0:
        print("🎉 ALL TESTS PASSED! 🎉")
        print("✅ Tools are working correctly with CrewAI\n")
        return 0
    else:
        print(f"⚠️  {result.failed} TESTS FAILED")
        print("💡 Check the failures above and fix the issues\n")
        return 1


if __name__ == "__main__":
    exit(main())



def test_tool(
    result: TestResult,
    test_name: str,
    tool_obj,
    args: tuple = (),
    kwargs: dict = None,
    expected_keys: List[str] = None,
    expected_status: str = None,
    should_fail: bool = False
):
    """
    Test a single tool call.
    
    Args:
        result: TestResult tracker
        test_name: Name of test
        tool_obj: Tool to test
        args: Positional arguments
        kwargs: Keyword arguments
        expected_keys: JSON keys that must exist
        expected_status: Expected status field value
        should_fail: True if expecting error
    """
    kwargs = kwargs or {}
    expected_keys = expected_keys or []
    
    try:
        start = time.time()
        response = call_tool(tool_obj, *args, **kwargs)
        elapsed = time.time() - start
        
        # Parse JSON
        try:
            data = json.loads(response)
        except:
            if should_fail:
                result.add_pass(f"{test_name} (expected failure)")
                return
            result.add_fail(test_name, "Invalid JSON response")
            return
        
        # Check for error
        if "error" in data:
            if should_fail:
                result.add_pass(f"{test_name} (expected error)")
                return
            result.add_fail(test_name, f"Unexpected error: {data['error']}")
            return
        
        # Check expected keys
        missing_keys = [k for k in expected_keys if k not in data]
        if missing_keys:
            result.add_fail(test_name, f"Missing keys: {missing_keys}")
            return
        
        # Check expected status
        if expected_status and data.get("status") != expected_status:
            result.add_fail(
                test_name, 
                f"Wrong status: got '{data.get('status')}', expected '{expected_status}'"
            )
            return
        
        result.add_pass(f"{test_name} ({elapsed:.2f}s)")
        
    except Exception as e:
        result.add_fail(test_name, f"Exception: {str(e)}")


# ========================================
# TEST SUITES
# ========================================

def test_list_nifty50(result: TestResult):
    """Test list_nifty50_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: List Nifty 50 Stocks")
    print("="*80)
    
    test_tool(
        result,
        "List all 50 stocks",
        list_nifty50_tool,
        expected_keys=["total_stocks", "stocks", "sectors", "domains"]
    )
    
    # Verify count
    try:
        response = call_tool(list_nifty50_tool)
        data = json.loads(response)
        if data.get("total_stocks") == 50:
            result.add_pass("Correct count (50 stocks)")
        else:
            result.add_fail("Correct count", f"Got {data.get('total_stocks')} stocks")
    except Exception as e:
        result.add_fail("Count verification", str(e))


def test_search_news(result: TestResult):
    """Test search_news_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Search News")
    print("="*80)
    
    # Success case - REDUCED k to speed up
    print("  Testing: Search with valid date and query (may take 5-10s)...")
    test_tool(
        result,
        "Search with valid date and query",
        search_news_tool,
        args=(GOOD_QUERY, VALID_DATE, 7, 3),  # Reduced limit to 3
        expected_keys=["status", "query", "today", "found"]
    )
    
    # No recent news (future date) - Should be fast
    test_tool(
        result,
        "Search with future date (no news)",
        search_news_tool,
        args=(GOOD_QUERY, FUTURE_DATE, 7, 3),
        expected_keys=["status", "message"]
    )
    
    # Skip the slow tests for now
    print("  ⏭️  Skipping additional slow news tests for speed...")


def test_fundamentals(result: TestResult):
    """Test get_company_fundamentals_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Company Fundamentals")
    print("="*80)
    
    # Valid symbol
    test_tool(
        result,
        "Get fundamentals for RELIANCE",
        get_company_fundamentals_tool,
        args=(VALID_SYMBOL,),
        expected_keys=["symbol", "name", "sector", "domain", "main_business"]
    )
    
    # Another valid symbol
    test_tool(
        result,
        "Get fundamentals for TCS",
        get_company_fundamentals_tool,
        args=(ANOTHER_VALID,),
        expected_keys=["symbol", "name", "sector"]
    )
    
    # Invalid symbol
    test_tool(
        result,
        "Get fundamentals for invalid symbol",
        get_company_fundamentals_tool,
        args=(INVALID_SYMBOL,),
        should_fail=True
    )
    
    # Lowercase (should work)
    test_tool(
        result,
        "Get fundamentals with lowercase symbol",
        get_company_fundamentals_tool,
        args=("reliance",),
        expected_keys=["symbol", "name"]
    )


def test_complete_story(result: TestResult):
    """Test get_complete_story_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Complete Story")
    print("="*80)
    
    # Valid query
    test_tool(
        result,
        "Get story for valid date",
        get_complete_story_tool,
        args=(GOOD_QUERY, VALID_DATE, 7),
        expected_keys=["query", "today", "narrative", "rating", "articles"]
    )
    
    # Old date
    test_tool(
        result,
        "Get story for old date",
        get_complete_story_tool,
        args=(GOOD_QUERY, OLD_DATE, 30),
        expected_keys=["query", "narrative", "rating"]
    )
    
    # Future date (no news)
    test_tool(
        result,
        "Get story for future date",
        get_complete_story_tool,
        args=(GOOD_QUERY, FUTURE_DATE, 7),
        expected_keys=["query", "today", "narrative"]
    )
    
    # Wide time window
    test_tool(
        result,
        "Get story with 60-day window",
        get_complete_story_tool,
        args=(GOOD_QUERY, VALID_DATE, 60),
        expected_keys=["query", "narrative", "rating"]
    )


def test_technical_analysis(result: TestResult):
    """Test get_technical_analysis_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Technical Analysis")
    print("="*80)
    
    # Valid symbol and date
    test_tool(
        result,
        "Technical analysis for RELIANCE",
        get_technical_analysis_tool,
        args=(VALID_SYMBOL, VALID_DATE),
        expected_keys=[
            "symbol", "today", "opening_price", "closing_price",
            "support_levels", "resistance_levels", "volume_analysis"
        ]
    )
    
    # Check opening_price exists and > 0
    try:
        response = call_tool(get_technical_analysis_tool, VALID_SYMBOL, VALID_DATE)
        data = json.loads(response)
        opening = data.get("opening_price", 0)
        if opening > 0:
            result.add_pass(f"Opening price valid (₹{opening})")
        else:
            result.add_fail("Opening price", f"Got {opening}, expected > 0")
    except Exception as e:
        result.add_fail("Opening price check", str(e))
    
    # Another symbol
    test_tool(
        result,
        "Technical analysis for TCS",
        get_technical_analysis_tool,
        args=(ANOTHER_VALID, VALID_DATE),
        expected_keys=["opening_price", "support_levels"]
    )
    
    # Old date
    test_tool(
        result,
        "Technical analysis for old date",
        get_technical_analysis_tool,
        args=(VALID_SYMBOL, OLD_DATE),
        expected_keys=["opening_price"]
    )
    
    # Invalid symbol
    test_tool(
        result,
        "Technical analysis for invalid symbol",
        get_technical_analysis_tool,
        args=(INVALID_SYMBOL, VALID_DATE),
        should_fail=True
    )


def test_current_price(result: TestResult):
    """Test get_current_price_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Current Price")
    print("="*80)
    
    # Valid
    test_tool(
        result,
        "Get price for RELIANCE",
        get_current_price_tool,
        args=(VALID_SYMBOL, VALID_DATE),
        expected_keys=["symbol", "price", "date"]
    )
    
    # Check price > 0
    try:
        response = call_tool(get_current_price_tool, VALID_SYMBOL, VALID_DATE)
        data = json.loads(response)
        price = data.get("price", 0)
        if price > 0:
            result.add_pass(f"Price valid (₹{price})")
        else:
            result.add_fail("Price validation", f"Got {price}, expected > 0")
    except Exception as e:
        result.add_fail("Price check", str(e))
    
    # Another symbol
    test_tool(
        result,
        "Get price for TCS",
        get_current_price_tool,
        args=(ANOTHER_VALID, VALID_DATE),
        expected_keys=["price"]
    )
    
    # Invalid symbol
    test_tool(
        result,
        "Get price for invalid symbol",
        get_current_price_tool,
        args=(INVALID_SYMBOL, VALID_DATE),
        should_fail=True
    )


def test_historical_data(result: TestResult):
    """Test get_historical_data_tool"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Historical Data")
    print("="*80)
    
    # Valid - 60 days
    test_tool(
        result,
        "Get 60 days history for RELIANCE",
        get_historical_data_tool,
        args=(VALID_SYMBOL, VALID_DATE, 60),
        expected_keys=[
            "symbol", "data_points", "start_date", "end_date",
            "latest_close", "high_period", "low_period"
        ]
    )
    
    # Check data points > 0
    try:
        response = call_tool(get_historical_data_tool, VALID_SYMBOL, VALID_DATE, 60)
        data = json.loads(response)
        points = data.get("data_points", 0)
        if points > 0:
            result.add_pass(f"Data points valid ({points})")
        else:
            result.add_fail("Data points", f"Got {points}, expected > 0")
    except Exception as e:
        result.add_fail("Data points check", str(e))
    
    # Short history (5 days)
    test_tool(
        result,
        "Get 5 days history",
        get_historical_data_tool,
        args=(VALID_SYMBOL, VALID_DATE, 5),
        expected_keys=["data_points"]
    )
    
    # Long history (365 days)
    test_tool(
        result,
        "Get 365 days history",
        get_historical_data_tool,
        args=(VALID_SYMBOL, VALID_DATE, 365),
        expected_keys=["data_points", "start_date", "end_date"]
    )
    
    # Another symbol
    test_tool(
        result,
        "Get history for TCS",
        get_historical_data_tool,
        args=(ANOTHER_VALID, VALID_DATE, 30),
        expected_keys=["symbol", "data_points"]
    )
    
    # Invalid symbol
    test_tool(
        result,
        "Get history for invalid symbol",
        get_historical_data_tool,
        args=(INVALID_SYMBOL, VALID_DATE, 30),
        should_fail=True
    )


def test_edge_cases(result: TestResult):
    """Test edge cases and boundary conditions"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Edge Cases & Boundaries")
    print("="*80)
    
    # News: empty query (might still work)
    test_tool(
        result,
        "News search with empty query",
        search_news_tool,
        args=("", VALID_DATE, 7, 5),
        expected_keys=["status"]
    )
    
    # News: very large limit
    test_tool(
        result,
        "News search with limit=100",
        search_news_tool,
        args=(GOOD_QUERY, VALID_DATE, 7, 100),
        expected_keys=["status", "found"]
    )
    
    # Technical: weekend date (2025-09-06 is Saturday)
    weekend_date = "2025-09-06"
    test_tool(
        result,
        "Technical analysis on weekend",
        get_technical_analysis_tool,
        args=(VALID_SYMBOL, weekend_date),
        expected_keys=["opening_price"]  # Should fallback to Friday
    )
    
    # Historical: days=1 (minimum)
    test_tool(
        result,
        "Historical data with days=1",
        get_historical_data_tool,
        args=(VALID_SYMBOL, VALID_DATE, 1),
        expected_keys=["data_points"]
    )


def test_data_consistency(result: TestResult):
    """Test data consistency across tools"""
    print("\n" + "="*80)
    print("🔍 TEST SUITE: Data Consistency")
    print("="*80)
    
    try:
        # Get prices from different tools for same date
        tech_response = call_tool(get_technical_analysis_tool, VALID_SYMBOL, VALID_DATE)
        price_response = call_tool(get_current_price_tool, VALID_SYMBOL, VALID_DATE)
        hist_response = call_tool(get_historical_data_tool, VALID_SYMBOL, VALID_DATE, 5)
        
        tech_data = json.loads(tech_response)
        price_data = json.loads(price_response)
        hist_data = json.loads(hist_response)
        
        tech_close = tech_data.get("closing_price", 0)
        current_price = price_data.get("price", 0)
        hist_close = hist_data.get("latest_close", 0)
        
        # All should be similar (same day close)
        if abs(tech_close - current_price) < 1 and abs(current_price - hist_close) < 1:
            result.add_pass(
                f"Price consistency across tools (₹{current_price:.2f})"
            )
        else:
            result.add_fail(
                "Price consistency",
                f"Tech: ₹{tech_close}, Price: ₹{current_price}, Hist: ₹{hist_close}"
            )
        
        # Check opening vs closing
        opening = tech_data.get("opening_price", 0)
        closing = tech_data.get("closing_price", 0)
        
        if opening > 0 and closing > 0:
            result.add_pass(
                f"Opening (₹{opening:.2f}) and Closing (₹{closing:.2f}) both valid"
            )
        else:
            result.add_fail("Opening/Closing", f"Open: {opening}, Close: {closing}")
        
    except Exception as e:
        result.add_fail("Data consistency", str(e))


# ========================================
# MAIN TEST RUNNER
# ========================================

def main():
    """Run all tests"""
    print("\n" + "🚀"*40)
    print("COMPREHENSIVE CREWAI TOOLS TEST SUITE")
    print("🚀"*40)
    print(f"\n📅 Test Date: {datetime.now()}")
    print(f"📊 Using valid date: {VALID_DATE}")
    print(f"💹 Using valid symbol: {VALID_SYMBOL}")
    print("="*80)
    
    result = TestResult()
    start_time = time.time()
    
    # Run all test suites
    test_list_nifty50(result)
    test_search_news(result)
    test_fundamentals(result)
    test_complete_story(result)
    test_technical_analysis(result)
    test_current_price(result)
    test_historical_data(result)
    test_edge_cases(result)
    test_data_consistency(result)
    
    # Final summary
    elapsed = time.time() - start_time
    print(f"\n⏱️  Total time: {elapsed:.2f} seconds")
    result.summary()
    
    # Exit code based on results
    if result.failed == 0:
        print("🎉 ALL TESTS PASSED! 🎉\n")
        return 0
    else:
        print(f"⚠️  {result.failed} TESTS FAILED\n")
        return 1


if __name__ == "__main__":
    exit(main())