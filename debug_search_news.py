#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
debug_search_news.py
--------------------
Debug why search_news_tool returns empty results
"""

import json
from datetime import datetime, timedelta
from tools.graph_vectordb_toolkit import HybridKnowledgeBase

# Initialize KB
KB = HybridKnowledgeBase(
    graph_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\graph",
    vectordb_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\vectordb_nomic",
    model_name="nomic-ai/nomic-embed-text-v1.5"
)

# Test parameters
QUERY = "Reliance Industries"
TODAY = "2025-09-28"
MAX_DAYS_OLD = 7

print("\n" + "="*80)
print("DEBUGGING SEARCH NEWS")
print("="*80)
print(f"Query: {QUERY}")
print(f"Today: {TODAY}")
print(f"Max Days Old: {MAX_DAYS_OLD}")
print("="*80)

# Step 1: Raw search
print("\n📊 STEP 1: Raw Vector Search")
print("-"*80)
results = KB.vector_db.search(
    query=QUERY,
    collection="micro",
    k=20,
    min_similarity=0.15  # Lower threshold for debugging
)

print(f"Found {len(results)} raw results")

if not results:
    print("❌ No results from vector search!")
    print("\nPossible issues:")
    print("1. Vector DB not loaded properly")
    print("2. Query doesn't match any content")
    print("3. Collection 'micro' is empty")
    exit(1)

# Step 2: Check first few results
print("\n📰 STEP 2: Inspecting First 5 Results")
print("-"*80)

for i, r in enumerate(results[:5], 1):
    print(f"\nResult #{i}:")
    print(f"  Doc ID: {r.get('doc_id', 'MISSING')}")
    print(f"  Headline: {r.get('headline', 'MISSING')[:80]}...")
    print(f"  Date UTC: {r.get('date_utc', 'MISSING')}")
    print(f"  Similarity: {r.get('_similarity', 0):.3f}")
    print(f"  URL: {r.get('canonical_link', 'MISSING')[:50]}...")

# Step 3: Date filtering
print("\n📅 STEP 3: Date Filtering")
print("-"*80)

today_dt = datetime.fromisoformat(TODAY).replace(tzinfo=None)
cutoff_dt = today_dt - timedelta(days=MAX_DAYS_OLD)

print(f"Today: {today_dt}")
print(f"Cutoff: {cutoff_dt}")
print(f"Date range: {cutoff_dt.date()} to {today_dt.date()}")

filtered_results = []
future_count = 0
too_old_count = 0
no_date_count = 0
valid_count = 0

for r in results:
    doc_id = r.get("doc_id")
    news_date_str = r.get("date_utc")
    
    if not news_date_str:
        no_date_count += 1
        continue
    
    try:
        news_date_clean = news_date_str.replace('Z', '+00:00')
        news_dt = datetime.fromisoformat(news_date_clean).replace(tzinfo=None)
    except Exception as e:
        print(f"⚠️ Failed to parse date: {news_date_str} - {e}")
        no_date_count += 1
        continue
    
    # Check if future
    if news_dt > today_dt:
        future_count += 1
        continue
    
    # Check if too old
    if news_dt < cutoff_dt:
        too_old_count += 1
        continue
    
    valid_count += 1
    age_days = (today_dt - news_dt).days
    
    filtered_results.append({
        "doc_id": doc_id,
        "headline": r.get("headline", "No headline"),
        "date": news_date_str,
        "age_days": age_days,
        "similarity": round(r.get("_similarity", 0), 3)
    })

print(f"\n📈 Filtering Summary:")
print(f"  Total results: {len(results)}")
print(f"  ✅ Valid (within date range): {valid_count}")
print(f"  ⏩ Future news (excluded): {future_count}")
print(f"  ⏪ Too old (excluded): {too_old_count}")
print(f"  ❌ No date (excluded): {no_date_count}")

# Step 4: Show valid results
if filtered_results:
    print("\n✅ STEP 4: Valid Results")
    print("-"*80)
    for i, article in enumerate(filtered_results[:5], 1):
        print(f"\n#{i}: {article['headline'][:70]}")
        print(f"    Date: {article['date']} ({article['age_days']} days old)")
        print(f"    Similarity: {article['similarity']}")
else:
    print("\n❌ STEP 4: NO VALID RESULTS AFTER FILTERING")
    print("-"*80)
    print("\nDEBUG INFO:")
    
    # Show date range of available news
    all_dates = []
    for r in results[:20]:
        date_str = r.get("date_utc")
        if date_str:
            try:
                date_clean = date_str.replace('Z', '+00:00')
                dt = datetime.fromisoformat(date_clean).replace(tzinfo=None)
                all_dates.append(dt)
            except:
                pass
    
    if all_dates:
        all_dates.sort()
        print(f"\nAvailable news dates in results:")
        print(f"  Oldest: {all_dates[0].date()}")
        print(f"  Newest: {all_dates[-1].date()}")
        print(f"  Required range: {cutoff_dt.date()} to {today_dt.date()}")
        
        if all_dates[-1] < cutoff_dt:
            print(f"\n⚠️ PROBLEM: All news is TOO OLD!")
            print(f"   Latest available: {all_dates[-1].date()}")
            print(f"   You asked for news after: {cutoff_dt.date()}")
            print(f"\n💡 SOLUTION: Use an earlier 'today' date, or increase 'max_days_old'")
        
        if all_dates[0] > today_dt:
            print(f"\n⚠️ PROBLEM: All news is FROM THE FUTURE!")
            print(f"   Oldest available: {all_dates[0].date()}")
            print(f"   You said today is: {today_dt.date()}")
            print(f"\n💡 SOLUTION: Use a later 'today' date")

print("\n" + "="*80)
print("DEBUG COMPLETE")
print("="*80 + "\n")