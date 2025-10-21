#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_crew_tools.py - Test ALL Crew Tools
=========================================
Comprehensive testing of all tools to find working dates and diagnose issues.
"""

import json
from datetime import datetime, timedelta

# Import the underlying functions, NOT the tool wrappers
from crew_tools import (
    list_nifty50_tool,
    search_companies_tool,
    get_company_fundamentals_tool,
    get_all_recent_news_tool,
    search_news_tool,
    search_events_tool,
    get_complete_story_tool,
    get_technical_analysis_tool,
    get_current_price_tool,
    get_historical_data_tool,
    place_trade_tool,
    exit_position_tool,
    open_positions_tool
)


def call_tool(tool, **kwargs):
    """Call a CrewAI tool with arguments."""
    try:
        # CrewAI tools have a _run method
        return tool._run(**kwargs)
    except AttributeError:
        # If it's not a CrewAI tool, try calling it directly
        return tool(**kwargs)


def print_section(title):
    """Print section header."""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")


def test_company_tools():
    """Test company information tools."""
    print_section("TESTING COMPANY TOOLS")
    
    # Test 1: List Nifty 50
    print("1️⃣  Testing: list_nifty50_tool()")
    print("-" * 80)
    try:
        result = call_tool(list_nifty50_tool)
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Total companies: {data.get('total_companies')}")
        print(f"   Sectors: {len(data.get('sectors', {}))}")
        print(f"   Sample symbols: {data.get('all_symbols', [])[:5]}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
    
    # Test 2: Search Companies by Sector
    print("\n2️⃣  Testing: search_companies_tool(sector='Banking')")
    print("-" * 80)
    try:
        result = call_tool(search_companies_tool, sector="Banking")
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Found: {data.get('total_companies')} companies")
        if 'companies' in data:
            for comp in data['companies'][:3]:
                print(f"   - {comp.get('symbol')}: {comp.get('name')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 3: Get Company Fundamentals
    print("\n3️⃣  Testing: get_company_fundamentals_tool('RELIANCE')")
    print("-" * 80)
    try:
        result = call_tool(get_company_fundamentals_tool, symbol="RELIANCE")
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Name: {data.get('data', {}).get('name')}")
        print(f"   Sector: {data.get('data', {}).get('sector')}")
        print(f"   Domain: {data.get('data', {}).get('domain')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")


def test_news_tools_multiple_dates():
    """Test news tools with multiple dates to find working ones."""
    print_section("TESTING NEWS TOOLS (Multiple Dates)")
    
    # Try different dates
    test_dates = [
        "2024-09-15",
        "2024-09-01",
        "2024-08-15",
        "2024-08-01",
        "2024-07-15",
        "2024-07-01",
        "2024-06-15",
        "2024-06-01",
        "2024-05-15",
        "2024-05-01"
    ]
    
    print("Testing dates to find news data...")
    print("-" * 80)
    
    for test_date in test_dates:
        print(f"\n📅 Testing date: {test_date}")
        
        # Test: Get All Recent News
        try:
            result = call_tool(
                get_all_recent_news_tool,
                today=test_date,
                days_back=7,
                limit=10
            )
            data = json.loads(result)
            found = data.get('found', 0)
            
            if found > 0:
                print(f"   ✅ FOUND {found} articles!")
                print(f"   Date range: {data.get('date_range', {})}")
                
                # Show sample headlines
                articles = data.get('articles', [])
                if articles:
                    print(f"\n   Sample headlines:")
                    for i, article in enumerate(articles[:3], 1):
                        headline = article.get('headline', 'N/A')
                        if len(headline) > 60:
                            headline = headline[:60] + "..."
                        print(f"   {i}. {headline}")
                        print(f"      Age: {article.get('age_days')} days")
                
                # Found working date, do more tests
                print(f"\n   🎯 WORKING DATE FOUND: {test_date}")
                test_news_tools_detailed(test_date)
                return test_date
            else:
                print(f"   ⚠️  No news found")
                
        except Exception as e:
            error_msg = str(e)
            if len(error_msg) > 100:
                error_msg = error_msg[:100] + "..."
            print(f"   ❌ ERROR: {error_msg}")
    
    print("\n❌ No dates with news data found!")
    print("   Your news database may be empty or dates are out of range.")
    return None


def test_news_tools_detailed(working_date):
    """Detailed news tools testing with a working date."""
    print(f"\n{'─'*80}")
    print(f"DETAILED NEWS TESTS (Date: {working_date})")
    print(f"{'─'*80}")
    
    # Test 2: Search News
    print("\n2️⃣  Testing: search_news_tool('Reliance', ...)")
    print("-" * 80)
    try:
        result = call_tool(
            search_news_tool,
            query="Reliance",
            today=working_date,
            days_back=7,
            limit=5
        )
        data = json.loads(result)
        found = data.get('found', 0)
        print(f"✅ Result: {found} articles found")
        
        articles = data.get('articles', [])
        if articles:
            print(f"   Sample:")
            for i, article in enumerate(articles[:2], 1):
                headline = article.get('headline', 'N/A')
                if len(headline) > 60:
                    headline = headline[:60] + "..."
                print(f"   {i}. {headline}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 3: Get Complete Story
    print("\n3️⃣  Testing: get_complete_story_tool('Reliance', ...)")
    print("-" * 80)
    try:
        result = call_tool(
            get_complete_story_tool,
            query="Reliance",
            today=working_date,
            days_back=7,
            depth=1
        )
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Query: {data.get('query')}")
        print(f"   News articles: {data.get('summary', {}).get('news_articles', 0)}")
        print(f"   Events: {data.get('summary', {}).get('main_events', 0)}")
        
        rating = data.get('rating', {})
        if rating:
            print(f"   Overall score: {rating.get('overall_score')}")
            print(f"   Significance: {rating.get('significance')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")


def test_technical_tools():
    """Test technical analysis tools."""
    print_section("TESTING TECHNICAL TOOLS")
    
    test_date = "2024-07-15"
    
    # Test 1: Get Technical Analysis
    print(f"1️⃣  Testing: get_technical_analysis_tool('RELIANCE', today='{test_date}')")
    print("-" * 80)
    try:
        result = call_tool(
            get_technical_analysis_tool,
            symbol="RELIANCE",
            today=test_date
        )
        data = json.loads(result)
        
        if 'error' in data:
            print(f"⚠️  ERROR: {data['error']}")
        else:
            print(f"✅ SUCCESS")
            print(f"   Symbol: {data.get('symbol')}")
            print(f"   Opening price: ₹{data.get('opening_price', 0):.2f}")
            print(f"   Support levels: {len(data.get('support_levels', []))}")
            print(f"   Resistance levels: {len(data.get('resistance_levels', []))}")
            print(f"   Data points: {data.get('data_points')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 2: Get Current Price
    print(f"\n2️⃣  Testing: get_current_price_tool('RELIANCE', today='{test_date}')")
    print("-" * 80)
    try:
        result = call_tool(
            get_current_price_tool,
            symbol="RELIANCE",
            today=test_date
        )
        data = json.loads(result)
        
        if 'error' in data:
            print(f"⚠️  ERROR: {data['error']}")
        else:
            print(f"✅ SUCCESS")
            print(f"   Symbol: {data.get('symbol')}")
            print(f"   Date: {data.get('date')}")
            print(f"   Opening: ₹{data.get('opening_price', 0):.2f}")
            print(f"   Close: ₹{data.get('close', 0):.2f}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 3: Get Historical Data
    print(f"\n3️⃣  Testing: get_historical_data_tool('RELIANCE', today='{test_date}')")
    print("-" * 80)
    try:
        result = call_tool(
            get_historical_data_tool,
            symbol="RELIANCE",
            today=test_date,
            days=30
        )
        data = json.loads(result)
        
        if 'error' in data:
            print(f"⚠️  ERROR: {data['error']}")
        else:
            print(f"✅ SUCCESS")
            print(f"   Symbol: {data.get('symbol')}")
            print(f"   Data points: {data.get('data_points')}")
            print(f"   Date range: {data.get('date_range', {})}")
            
            today_info = data.get('today', {})
            if today_info:
                print(f"   Today's opening: ₹{today_info.get('opening_price', 0):.2f}")
    except Exception as e:
        print(f"❌ FAILED: {e}")


def test_trading_tools():
    """Test trading operations tools."""
    print_section("TESTING TRADING TOOLS")
    
    # Test 1: Place Trade
    print("1️⃣  Testing: place_trade_tool(...)")
    print("-" * 80)
    try:
        result = call_tool(
            place_trade_tool,
            symbol="RELIANCE",
            quantity=10,
            stop_loss=2800.0,
            target=3000.0
        )
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Status: {data.get('status')}")
        print(f"   Mode: {data.get('mode')}")
        print(f"   Order ID: {data.get('order_id')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 2: Get Open Positions
    print("\n2️⃣  Testing: open_positions_tool()")
    print("-" * 80)
    try:
        result = call_tool(open_positions_tool)
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Open positions: {data.get('count')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 3: Exit Position
    print("\n3️⃣  Testing: exit_position_tool(...)")
    print("-" * 80)
    try:
        result = call_tool(
            exit_position_tool,
            symbol="RELIANCE",
            quantity=10
        )
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Status: {data.get('status')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")


def main():
    """Run all tests."""
    print("\n" + "🧪" * 40)
    print("COMPREHENSIVE CREW TOOLS TEST SUITE")
    print("🧪" * 40)
    
    # Test 1: Company Tools (should always work)
    test_company_tools()
    
    # Test 2: News Tools (need to find working date)
    working_date = test_news_tools_multiple_dates()
    
    # Test 3: Technical Tools
    test_technical_tools()
    
    # Test 4: Trading Tools
    test_trading_tools()
    
    # Summary
    print_section("TEST SUMMARY")
    
    if working_date:
        print(f"✅ Found working date for news: {working_date}")
        print(f"\n💡 RECOMMENDATION:")
        print(f"   Use this date in your crew:")
        print(f"   crew = TradingCrew(capital=100000, today='{working_date}')")
    else:
        print(f"❌ No dates with news data found!")
        print(f"\n💡 TROUBLESHOOTING:")
        print(f"   1. Check if news database is populated")
        print(f"   2. Verify news dates in your database")
        print(f"   3. Try dates from when news was collected")
    
    print("\n" + "="*80)
    print("✅ TEST SUITE COMPLETED")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_crew_tools.py - Test ALL Crew Tools
=========================================
Comprehensive testing of all tools to find working dates and diagnose issues.
"""

import json
from datetime import datetime, timedelta

# Import all tools
from crew_tools import (
    list_nifty50_tool,
    search_companies_tool,
    get_company_fundamentals_tool,
    get_all_recent_news_tool,
    search_news_tool,
    search_events_tool,
    get_complete_story_tool,
    get_event_details_tool,
    get_technical_analysis_tool,
    get_current_price_tool,
    get_historical_data_tool,
    place_trade_tool,
    exit_position_tool,
    open_positions_tool
)


def print_section(title):
    """Print section header."""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}\n")


def test_company_tools():
    """Test company information tools."""
    print_section("TESTING COMPANY TOOLS")
    
    # Test 1: List Nifty 50
    print("1️⃣  Testing: list_nifty50_tool()")
    print("-" * 80)
    try:
        result = list_nifty50_tool()
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Total companies: {data.get('total_companies')}")
        print(f"   Sectors: {len(data.get('sectors', {}))}")
        print(f"   Sample symbols: {data.get('all_symbols', [])[:5]}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 2: Search Companies by Sector
    print("\n2️⃣  Testing: search_companies_tool(sector='Banking')")
    print("-" * 80)
    try:
        result = search_companies_tool(sector="Banking")
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Found: {data.get('total_companies')} companies")
        if 'companies' in data:
            for comp in data['companies'][:3]:
                print(f"   - {comp.get('symbol')}: {comp.get('name')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 3: Get Company Fundamentals
    print("\n3️⃣  Testing: get_company_fundamentals_tool('RELIANCE')")
    print("-" * 80)
    try:
        result = get_company_fundamentals_tool("RELIANCE")
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Name: {data.get('name')}")
        print(f"   Sector: {data.get('sector')}")
        print(f"   Domain: {data.get('domain')}")
        print(f"   Market Cap: {data.get('market_cap')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")


def test_news_tools_multiple_dates():
    """Test news tools with multiple dates to find working ones."""
    print_section("TESTING NEWS TOOLS (Multiple Dates)")
    
    # Try different dates
    test_dates = [
        "2024-09-15",
        "2024-09-01",
        "2024-08-15",
        "2024-08-01",
        "2024-07-15",
        "2024-07-01",
        "2024-06-15",
        "2024-06-01"
    ]
    
    print("Testing dates to find news data...")
    print("-" * 80)
    
    for test_date in test_dates:
        print(f"\n📅 Testing date: {test_date}")
        
        # Test 1: Get All Recent News
        try:
            result = get_all_recent_news_tool(today=test_date, days_back=7, limit=10)
            data = json.loads(result)
            found = data.get('found', 0)
            
            if found > 0:
                print(f"   ✅ FOUND {found} articles!")
                print(f"   Date range: {data.get('date_range', {})}")
                
                # Show sample headlines
                articles = data.get('articles', [])
                if articles:
                    print(f"\n   Sample headlines:")
                    for i, article in enumerate(articles[:3], 1):
                        print(f"   {i}. {article.get('headline', 'N/A')[:60]}...")
                        print(f"      Age: {article.get('age_days')} days")
                
                # Found working date, do more tests
                print(f"\n   🎯 WORKING DATE FOUND: {test_date}")
                test_news_tools_detailed(test_date)
                return test_date
            else:
                print(f"   ⚠️  No news found")
                
        except Exception as e:
            print(f"   ❌ ERROR: {str(e)[:100]}")
    
    print("\n❌ No dates with news data found!")
    print("   Your news database may be empty or dates are out of range.")
    return None


def test_news_tools_detailed(working_date):
    """Detailed news tools testing with a working date."""
    print(f"\n{'─'*80}")
    print(f"DETAILED NEWS TESTS (Date: {working_date})")
    print(f"{'─'*80}")
    
    # Test 2: Search News
    print("\n2️⃣  Testing: search_news_tool('Reliance', ...)")
    print("-" * 80)
    try:
        result = search_news_tool(
            query="Reliance",
            today=working_date,
            days_back=7,
            limit=5
        )
        data = json.loads(result)
        print(f"✅ Result: {data.get('found', 0)} articles found")
        
        articles = data.get('articles', [])
        if articles:
            print(f"   Sample:")
            for i, article in enumerate(articles[:2], 1):
                print(f"   {i}. {article.get('headline', 'N/A')[:60]}...")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 3: Search Events
    print("\n3️⃣  Testing: search_events_tool(...)")
    print("-" * 80)
    try:
        result = search_events_tool(
            today=working_date,
            domain="technology",
            days_back=7,
            limit=5
        )
        data = json.loads(result)
        print(f"✅ Result: {data.get('found', 0)} events found")
        
        events = data.get('events', [])
        if events:
            print(f"   Sample:")
            for i, event in enumerate(events[:2], 1):
                print(f"   {i}. {event.get('summary', 'N/A')[:60]}...")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 4: Get Complete Story
    print("\n4️⃣  Testing: get_complete_story_tool('Reliance', ...)")
    print("-" * 80)
    try:
        result = get_complete_story_tool(
            query="Reliance",
            today=working_date,
            days_back=7,
            depth=1
        )
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Query: {data.get('query')}")
        print(f"   News articles: {data.get('summary', {}).get('news_articles', 0)}")
        print(f"   Events: {data.get('summary', {}).get('main_events', 0)}")
        
        rating = data.get('rating', {})
        if rating:
            print(f"   Overall score: {rating.get('overall_score')}")
            print(f"   Significance: {rating.get('significance')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")


def test_technical_tools():
    """Test technical analysis tools."""
    print_section("TESTING TECHNICAL TOOLS")
    
    test_date = "2024-07-15"  # Use a date likely to have market data
    
    # Test 1: Get Technical Analysis
    print(f"1️⃣  Testing: get_technical_analysis_tool('RELIANCE', today='{test_date}')")
    print("-" * 80)
    try:
        result = get_technical_analysis_tool("RELIANCE", today=test_date)
        data = json.loads(result)
        
        if 'error' in data:
            print(f"⚠️  ERROR: {data['error']}")
        else:
            print(f"✅ SUCCESS")
            print(f"   Symbol: {data.get('symbol')}")
            print(f"   Opening price: ₹{data.get('opening_price', 0):.2f}")
            print(f"   Support levels: {len(data.get('support_levels', []))}")
            print(f"   Resistance levels: {len(data.get('resistance_levels', []))}")
            print(f"   Data points: {data.get('data_points')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 2: Get Current Price
    print(f"\n2️⃣  Testing: get_current_price_tool('RELIANCE', today='{test_date}')")
    print("-" * 80)
    try:
        result = get_current_price_tool("RELIANCE", today=test_date)
        data = json.loads(result)
        
        if 'error' in data:
            print(f"⚠️  ERROR: {data['error']}")
        else:
            print(f"✅ SUCCESS")
            print(f"   Symbol: {data.get('symbol')}")
            print(f"   Date: {data.get('date')}")
            print(f"   Opening: ₹{data.get('opening_price', 0):.2f}")
            print(f"   Close: ₹{data.get('close', 0):.2f}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 3: Get Historical Data
    print(f"\n3️⃣  Testing: get_historical_data_tool('RELIANCE', today='{test_date}')")
    print("-" * 80)
    try:
        result = get_historical_data_tool("RELIANCE", today=test_date, days=30)
        data = json.loads(result)
        
        if 'error' in data:
            print(f"⚠️  ERROR: {data['error']}")
        else:
            print(f"✅ SUCCESS")
            print(f"   Symbol: {data.get('symbol')}")
            print(f"   Data points: {data.get('data_points')}")
            print(f"   Date range: {data.get('date_range', {})}")
            
            today_info = data.get('today', {})
            if today_info:
                print(f"   Today's opening: ₹{today_info.get('opening_price', 0):.2f}")
    except Exception as e:
        print(f"❌ FAILED: {e}")


def test_trading_tools():
    """Test trading operations tools."""
    print_section("TESTING TRADING TOOLS")
    
    # Test 1: Place Trade
    print("1️⃣  Testing: place_trade_tool(...)")
    print("-" * 80)
    try:
        result = place_trade_tool(
            symbol="RELIANCE",
            quantity=10,
            stop_loss=2800.0,
            target=3000.0
        )
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Status: {data.get('status')}")
        print(f"   Mode: {data.get('mode')}")
        print(f"   Order ID: {data.get('order_id')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 2: Get Open Positions
    print("\n2️⃣  Testing: open_positions_tool()")
    print("-" * 80)
    try:
        result = open_positions_tool()
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Open positions: {data.get('count')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")
    
    # Test 3: Exit Position
    print("\n3️⃣  Testing: exit_position_tool(...)")
    print("-" * 80)
    try:
        result = exit_position_tool(symbol="RELIANCE", quantity=10)
        data = json.loads(result)
        print(f"✅ SUCCESS")
        print(f"   Status: {data.get('status')}")
    except Exception as e:
        print(f"❌ FAILED: {e}")


def main():
    """Run all tests."""
    print("\n" + "🧪" * 40)
    print("COMPREHENSIVE CREW TOOLS TEST SUITE")
    print("🧪" * 40)
    
    # Test 1: Company Tools (should always work)
    test_company_tools()
    
    # Test 2: News Tools (need to find working date)
    working_date = test_news_tools_multiple_dates()
    
    # Test 3: Technical Tools
    test_technical_tools()
    
    # Test 4: Trading Tools
    test_trading_tools()
    
    # Summary
    print_section("TEST SUMMARY")
    
    if working_date:
        print(f"✅ Found working date for news: {working_date}")
        print(f"\n💡 RECOMMENDATION:")
        print(f"   Use this date in your crew:")
        print(f"   crew = TradingCrew(capital=100000, today='{working_date}')")
    else:
        print(f"❌ No dates with news data found!")
        print(f"\n💡 TROUBLESHOOTING:")
        print(f"   1. Check if news database is populated")
        print(f"   2. Verify news dates in your database")
        print(f"   3. Try dates from when news was collected")
    
    print("\n" + "="*80)
    print("✅ TEST SUITE COMPLETED")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()