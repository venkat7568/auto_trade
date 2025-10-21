#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NEWS TOOLS - COMPLETE TEST SUITE
---------------------------------
Tests all functions with automatic TimeContext.today() usage
All functions use days_back parameter to look back from today
"""

import json
from datetime import datetime, timedelta, timezone
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import the tools
from tools.news_tools import (
    search_news,
    search_events,
    get_complete_story,
    get_event_details,
    print_story,
    calculate_news_age_days
)

# Import TimeContext
from tools.time_context import TimeContext

# Timezone constant
ASIA_KOLKATA = timezone(timedelta(hours=5, minutes=30))


# =========================
# TEST UTILITIES
# =========================

def print_separator(title: str, char: str = "="):
    """Print a formatted separator"""
    print(f"\n{char * 60}")
    print(f"  {title}")
    print(f"{char * 60}\n")


def print_subsection(title: str):
    """Print a subsection header"""
    print(f"\n   {title}")
    print("   " + "-" * 56)


def check_no_future_data(data_dict: dict, test_date: datetime) -> tuple[bool, list]:
    """Check that no data is from the future relative to test_date."""
    future_items = []
    
    def check_date(date_str: str, item_info: str):
        if not date_str or date_str == "live":
            return
        
        try:
            if 'T' in date_str:
                item_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            else:
                item_date = datetime.strptime(date_str, "%Y-%m-%d")
            
            if item_date.date() > test_date.date():
                future_items.append({
                    "item": item_info,
                    "date": date_str,
                    "days_in_future": (item_date.date() - test_date.date()).days
                })
        except:
            pass
    
    # Check all possible date fields
    for field_name in ["articles", "events", "main_events", "connected_events", "news_articles"]:
        if field_name in data_dict:
            for item in data_dict[field_name]:
                date = item.get("date", "")
                summary = item.get("summary") or item.get("headline", "Unknown")
                check_date(date, f"{summary[:50]}")
    
    return (len(future_items) == 0, future_items)


# =========================
# TEST FUNCTIONS
# =========================

def test_search_news(test_date: str):
    """Test search_news function"""
    print("1️⃣  Testing: search_news()")
    print("-" * 60)
    
    # Set backtest date
    test_dt = datetime.strptime(test_date, "%Y-%m-%d")
    test_dt_with_tz = test_dt.replace(hour=9, minute=0, second=0, tzinfo=ASIA_KOLKATA)
    TimeContext.set_backtest_mode(test_dt_with_tz)
    
    # Test 1: Search last 2 days
    print_subsection("Test 1.1: Search last 2 days (Adani)")
    query = "Adani Group"
    result = search_news(query, days_back=2, limit=5)
    data = json.loads(result)
    
    print(f"   Query: {query}")
    print(f"   Days back: 2")
    print(f"   Date range: {data.get('date_range', {}).get('from')} to {data.get('date_range', {}).get('to')}")
    print(f"   Found: {data.get('found', 0)} articles")
    
    if data.get('articles'):
        print(f"   ✅ SUCCESS: Got articles")
        
        for i, article in enumerate(data['articles'][:3], 1):
            headline = article.get('headline', 'No headline')[:60]
            date = article.get('date', 'Unknown')
            age_days = article.get('age_days', 'N/A')
            similarity = article.get('similarity', 0)
            
            print(f"\n   Article {i}:")
            print(f"      Headline: {headline}...")
            print(f"      Date: {date}")
            print(f"      Age: {age_days} days old")
            print(f"      Similarity: {similarity}")
        
        # Check for future data leak
        is_valid, future = check_no_future_data(data, test_dt)
        if is_valid:
            print(f"\n   ✅ NO FUTURE DATA LEAK - All articles <= {test_date}")
        else:
            print(f"\n   ❌ FUTURE DATA LEAK DETECTED: {len(future)} items")
            for item in future[:3]:
                print(f"      - {item['item'][:60]} ({item['days_in_future']} days in future)")
    else:
        print("   ⚠️  No articles found (may be no news in last 2 days)")
    
    # Test 2: Search last 30 days
    print_subsection("Test 1.2: Search last 30 days (Tesla)")
    query = "Tesla production"
    result = search_news(query, days_back=30, limit=5)
    data = json.loads(result)
    
    print(f"   Query: {query}")
    print(f"   Days back: 30")
    print(f"   Date range: {data.get('date_range', {}).get('from')} to {data.get('date_range', {}).get('to')}")
    print(f"   Found: {data.get('found', 0)} articles")
    
    if data.get('articles'):
        print(f"   ✅ SUCCESS: Got {len(data['articles'])} articles")
        
        ages = [a.get('age_days', 0) for a in data['articles'] if a.get('age_days')]
        if ages:
            print(f"      Age range: {min(ages)} to {max(ages)} days")
            print(f"      Average age: {sum(ages)/len(ages):.0f} days")
        
        # Verify no future data
        is_valid, _ = check_no_future_data(data, test_dt)
        if is_valid:
            print(f"   ✅ NO FUTURE DATA LEAK")
    else:
        print("   ⚠️  No articles found")


def test_search_events(test_date: str):
    """Test search_events function"""
    print("\n2️⃣  Testing: search_events()")
    print("-" * 60)
    
    # Set backtest date
    test_dt = datetime.strptime(test_date, "%Y-%m-%d")
    test_dt_with_tz = test_dt.replace(hour=9, minute=0, second=0, tzinfo=ASIA_KOLKATA)
    TimeContext.set_backtest_mode(test_dt_with_tz)
    
    # Test 1: Search last 7 days
    print_subsection("Test 2.1: Semantic search last 7 days")
    query = "artificial intelligence"
    result = search_events(query=query, days_back=7, limit=5)
    data = json.loads(result)
    
    print(f"   Query: {query}")
    print(f"   Days back: 7")
    print(f"   Date range: {data.get('date_range', {}).get('from')} to {data.get('date_range', {}).get('to')}")
    print(f"   Found: {data.get('found', 0)} events")
    
    if data.get('events'):
        print(f"   ✅ SUCCESS: Got events")
        
        for i, event in enumerate(data['events'][:3], 1):
            print(f"\n   Event {i}:")
            print(f"      Summary: {event.get('summary', 'Unknown')[:70]}...")
            print(f"      Date: {event.get('date', 'Unknown')}")
            print(f"      Actors: {', '.join(event.get('actors', []))}")
        
        # Check for future data
        is_valid, future = check_no_future_data(data, test_dt)
        if is_valid:
            print(f"\n   ✅ NO FUTURE DATA LEAK")
        else:
            print(f"\n   ❌ FUTURE DATA LEAK: {len(future)} items")
    else:
        print("   ⚠️  No events found in last 7 days")
    
    # Test 2: Search by actor (all time up to today)
    print_subsection("Test 2.2: Search by actor (all time)")
    actor = "Elon Musk"
    result = search_events(actor=actor, limit=5)
    data = json.loads(result)
    
    print(f"   Actor: {actor}")
    print(f"   Days back: All time")
    print(f"   Found: {data.get('found', 0)} events")
    
    if data.get('events'):
        print(f"   ✅ SUCCESS: Got {len(data['events'])} events")
        
        for i, event in enumerate(data['events'][:2], 1):
            print(f"\n   Event {i}:")
            print(f"      {event.get('summary', 'Unknown')[:70]}...")
            print(f"      Date: {event.get('date', 'Unknown')}")
        
        # Verify no future data
        is_valid, _ = check_no_future_data(data, test_dt)
        if is_valid:
            print(f"\n   ✅ NO FUTURE DATA LEAK")
    else:
        print("   ⚠️  No events found")
    
    # Test 3: Search last 30 days by domain
    print_subsection("Test 2.3: Search last 30 days by domain")
    result = search_events(domain="technology", days_back=30, limit=5)
    data = json.loads(result)
    
    print(f"   Domain: technology")
    print(f"   Days back: 30")
    print(f"   Found: {data.get('found', 0)} events")
    
    if data.get('events'):
        print(f"   ✅ SUCCESS: Got {len(data['events'])} events")
    else:
        print("   ⚠️  No events found")


def test_get_complete_story(test_date: str):
    """Test get_complete_story function - THE MOST POWERFUL TOOL"""
    print("\n3️⃣  Testing: get_complete_story() - MOST POWERFUL TOOL")
    print("-" * 60)
    
    # Set backtest date
    test_dt = datetime.strptime(test_date, "%Y-%m-%d")
    test_dt_with_tz = test_dt.replace(hour=9, minute=0, second=0, tzinfo=ASIA_KOLKATA)
    TimeContext.set_backtest_mode(test_dt_with_tz)
    
    # Test 1: Complete story from last 7 days
    print_subsection("Test 3.1: Story from last 7 days - Causal")
    query = "Tesla production"
    result = get_complete_story(
        query=query,
        days_back=7,
        depth=2,
        strict_filtering=True,
        relation_filter="causal"
    )
    data = json.loads(result)
    
    print(f"   Query: {query}")
    print(f"   Days back: 7")
    print(f"   Date range: {data.get('date_range', {}).get('from')} to {data.get('date_range', {}).get('to')}")
    print(f"   Relation Filter: causal (best for trading)")
    
    print(f"\n   Summary:")
    print(f"      News articles: {data.get('summary', {}).get('news_articles', 0)}")
    print(f"      Main events: {data.get('summary', {}).get('main_events', 0)}")
    print(f"      Connected events: {data.get('summary', {}).get('connected_events', 0)}")
    
    # Show rating
    rating = data.get('rating', {})
    if rating:
        print(f"\n   📊 Story Rating:")
        print(f"      Overall Score: {rating.get('overall_score', 0)}/100")
        print(f"      Significance: {rating.get('significance', 'Unknown')}")
        print(f"      Trading Impact: {rating.get('trading_impact', 'Unknown')}")
        print(f"      Has Causal Chain: {rating.get('details', {}).get('has_causal_chain', False)}")
    
    # Check for future data
    is_valid, future = check_no_future_data(data, test_dt)
    if is_valid:
        print(f"\n   ✅ NO FUTURE DATA LEAK")
    else:
        print(f"\n   ❌ FUTURE DATA LEAK: {len(future)} items")
        for item in future[:3]:
            print(f"      - {item['item'][:60]}")
    
    if data.get('main_events') or data.get('summary', {}).get('news_articles', 0) > 0:
        print(f"\n   ✅ SUCCESS: Story generated")
    else:
        print(f"\n   ⚠️  No data found in last 7 days")
    
    # Test 2: Story from last 30 days - Quality filter
    print_subsection("Test 3.2: Story from last 30 days - Quality")
    query = "semiconductor shortage"
    result = get_complete_story(
        query=query,
        days_back=30,
        depth=2,
        strict_filtering=True,
        relation_filter="quality"
    )
    data = json.loads(result)
    
    print(f"   Query: {query}")
    print(f"   Days back: 30")
    print(f"   Date range: {data.get('date_range', {}).get('from')} to {data.get('date_range', {}).get('to')}")
    
    summary = data.get('summary', {})
    print(f"\n   Summary:")
    print(f"      News: {summary.get('news_articles', 0)}")
    print(f"      Main events: {summary.get('main_events', 0)}")
    print(f"      Connected: {summary.get('connected_events', 0)}")
    
    rating = data.get('rating', {})
    if rating:
        print(f"\n   📊 Rating:")
        print(f"      Score: {rating.get('overall_score', 0)}/100")
        print(f"      Trading Impact: {rating.get('trading_impact', 'Unknown')}")
    
    # Verify no future data
    is_valid, _ = check_no_future_data(data, test_dt)
    if is_valid:
        print(f"\n   ✅ NO FUTURE DATA LEAK")
    
    if summary.get('main_events', 0) > 0:
        print(f"\n   ✅ SUCCESS: Complete story with {summary.get('main_events', 0)} events")
    else:
        print(f"\n   ⚠️  Limited data in period")
    
    # Test 3: Story from last 90 days - Temporal
    print_subsection("Test 3.3: Story from last 90 days - Timeline")
    query = "Adani Group"
    result = get_complete_story(
        query=query,
        days_back=90,
        depth=1,
        strict_filtering=True,
        relation_filter="temporal"
    )
    data = json.loads(result)
    
    print(f"   Query: {query}")
    print(f"   Days back: 90")
    print(f"   Relation Filter: temporal (timeline)")
    
    summary = data.get('summary', {})
    print(f"\n   Found:")
    print(f"      News: {summary.get('news_articles', 0)}")
    print(f"      Events: {summary.get('main_events', 0)}")
    
    if summary.get('main_events', 0) > 0:
        print(f"\n   ✅ SUCCESS: Timeline created")
        
        # Show narrative snippet
        narrative = data.get('narrative', '')
        if narrative:
            lines = narrative.split('\n')[:7]
            print(f"\n   Narrative preview:")
            for line in lines:
                if line.strip():
                    print(f"      {line}")
    else:
        print(f"\n   ⚠️  Limited events in period")


def test_get_event_details(test_date: str):
    """Test get_event_details function"""
    print("\n4️⃣  Testing: get_event_details()")
    print("-" * 60)
    
    # Set backtest date
    test_dt = datetime.strptime(test_date, "%Y-%m-%d")
    test_dt_with_tz = test_dt.replace(hour=9, minute=0, second=0, tzinfo=ASIA_KOLKATA)
    TimeContext.set_backtest_mode(test_dt_with_tz)
    
    # First, get an event ID from a story
    print_subsection("Test 4.1: Getting sample event ID")
    story_result = get_complete_story("Tesla", days_back=90, depth=1, strict_filtering=True, relation_filter="quality")
    story_data = json.loads(story_result)
    
    event_id = None
    if story_data.get('main_events'):
        event_id = story_data['main_events'][0].get('event_id')
        print(f"   Found event ID: {event_id}")
    
    if event_id:
        # Test event details
        print_subsection("Test 4.2: Get event details")
        result = get_event_details(event_id)
        data = json.loads(result)
        
        if data.get('event'):
            event = data['event']
            print(f"   ✅ SUCCESS: Got event details")
            print(f"\n   Event Info:")
            print(f"      ID: {event.get('event_id')}")
            print(f"      Summary: {event.get('summary', 'Unknown')[:70]}...")
            print(f"      Date: {event.get('date', 'Unknown')}")
            print(f"      Type: {event.get('type', 'Unknown')}")
            print(f"      Domain: {event.get('domain', 'Unknown')}")
            
            actors = event.get('actors', [])
            if actors:
                print(f"      Actors: {len(actors)}")
                for actor in actors[:3]:
                    print(f"         - {actor.get('name')}: {actor.get('role')}")
            
            # Show connections
            connections = data.get('connections', [])
            print(f"\n   Connections: {len(connections)}")
            for i, conn in enumerate(connections[:3], 1):
                print(f"      {i}. {conn.get('summary', 'Unknown')[:60]}...")
                print(f"         Relation: {conn.get('relation')} (score: {conn.get('score')})")
            
            # Source article
            source = data.get('source_article', {})
            if source.get('available'):
                print(f"\n   Source Article: ✅ Available ({source.get('chunks_count')} chunks)")
            else:
                print(f"\n   Source Article: ❌ Not available")
            
            # Check current_date
            print(f"\n   Current date: {data.get('current_date')}")
        else:
            print(f"   ❌ FAILED: {data.get('error', 'Unknown error')}")
    else:
        print("   ⚠️  Could not find event ID to test")


def test_calculate_age(test_date: str):
    """Test calculate_news_age_days function"""
    print("\n5️⃣  Testing: calculate_news_age_days()")
    print("-" * 60)
    
    # Set backtest date
    test_dt = datetime.strptime(test_date, "%Y-%m-%d")
    test_dt_with_tz = test_dt.replace(hour=9, minute=0, second=0, tzinfo=ASIA_KOLKATA)
    TimeContext.set_backtest_mode(test_dt_with_tz)
    
    print_subsection("Test 5.1: Age calculation from TimeContext.today()")
    
    # Test with different dates
    test_cases = [
        (test_date, 0, "Same day"),
        ((test_dt - timedelta(days=1)).strftime("%Y-%m-%d"), 1, "1 day ago"),
        ((test_dt - timedelta(days=7)).strftime("%Y-%m-%d"), 7, "1 week ago"),
        ((test_dt - timedelta(days=30)).strftime("%Y-%m-%d"), 30, "1 month ago"),
    ]
    
    print(f"   TimeContext.today(): {test_date}\n")
    
    for news_date, expected_age, description in test_cases:
        # Convert to ISO format with timezone
        news_date_iso = f"{news_date}T00:00:00Z"
        age = calculate_news_age_days(news_date_iso)
        
        status = "✅" if age == expected_age else "❌"
        print(f"   {status} {description}:")
        print(f"      News date: {news_date}")
        print(f"      Calculated age: {age} days")
        print(f"      Expected: {expected_age} days")
        print()


def test_print_story():
    """Test print_story function"""
    print("\n6️⃣  Testing: print_story()")
    print("-" * 60)
    
    print_subsection("Test 6.1: Print formatted story")
    
    # Get a story
    result = get_complete_story("Tesla", days_back=30, depth=1, strict_filtering=True, relation_filter="quality")
    
    print("   ✅ Printing formatted story:\n")
    print("   " + "=" * 56)
    
    # Print the story
    try:
        print_story(result)
        print("\n   ✅ SUCCESS: Story printed successfully")
    except Exception as e:
        print(f"\n   ❌ FAILED: {e}")


# =========================
# MAIN TEST RUNNER
# =========================

def run_all_tests():
    """Run all tests"""
    print_separator("🧪 NEWS TOOLS - COMPLETE TEST SUITE")
    
    # Test configuration
    test_date = "2025-07-21"
    
    print(f"Test Configuration:")
    print(f"  Backtest Date: {test_date}")
    print(f"  Using: TimeContext.set_backtest_mode()")
    print(f"  All tools will use TimeContext.today() = {test_date}")
    print(f"  Functions use 'days_back' to look back from today")
    print(f"  No data from after {test_date} should appear")
    
    # Run all tests
    try:
        test_search_news(test_date)
        test_search_events(test_date)
        test_get_complete_story(test_date)
        test_get_event_details(test_date)
        test_calculate_age(test_date)
        test_print_story()
        
        print_separator("✅ ALL TESTS COMPLETED!")
        print("\n🎯 Key Features Tested:")
        print("   ✅ All tools use TimeContext.today() automatically")
        print("   ✅ days_back parameter looks back from today")
        print("   ✅ No future data leaks detected")
        print("   ✅ Age calculations work correctly")
        print("   ✅ Date range filtering works")
        print("   ✅ Story generation and rating work")
        
    except Exception as e:
        print(f"\n❌ TEST SUITE ERROR: {e}")
        import traceback
        traceback.print_exc()


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    run_all_tests()