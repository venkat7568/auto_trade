#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
debug_direct_search.py
----------------------
Test vector search WITHOUT CrewAI wrapper to isolate the issue
"""

import json
import time
from datetime import datetime, timedelta
from tools.graph_vectordb_toolkit import HybridKnowledgeBase

print("\n" + "="*80)
print("DIRECT SEARCH DEBUG (NO CREWAI)")
print("="*80)

# Initialize KB
print("\n1️⃣ Initializing Knowledge Base...")
start = time.time()
KB = HybridKnowledgeBase(
    graph_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\graph",
    vectordb_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\vectordb_nomic",
    model_name="nomic-ai/nomic-embed-text-v1.5"
)
print(f"✅ KB initialized in {time.time()-start:.2f}s")

# Test parameters
QUERY = "Reliance Industries"
TODAY = "2025-09-05"
MAX_DAYS_OLD = 7
LIMIT = 3

print("\n2️⃣ Testing DIRECT vector search (no wrapper)...")
print(f"   Query: {QUERY}")
print(f"   Today: {TODAY}")
print(f"   Limit: {LIMIT}")
print(f"   k: 15")

# DIRECT SEARCH (no wrapper)
print("\n   Calling KB.vector_db.search()...")
search_start = time.time()

results = KB.vector_db.search(
    query=QUERY,
    collection="micro",
    k=15,
    min_similarity=0.25
)

search_time = time.time() - search_start
print(f"✅ Search completed in {search_time:.2f}s")
print(f"   Got {len(results)} raw results")

# Process results
print("\n3️⃣ Processing results...")
today_dt = datetime.fromisoformat(TODAY).replace(tzinfo=None)
cutoff_dt = today_dt - timedelta(days=MAX_DAYS_OLD)

output = []
for r in results[:10]:  # Only process first 10
    doc_id = r.get("doc_id")
    news_date_str = r.get("date_utc")
    
    if not news_date_str:
        continue
    
    try:
        news_date_clean = news_date_str.replace('Z', '+00:00')
        news_dt = datetime.fromisoformat(news_date_clean).replace(tzinfo=None)
    except:
        continue
    
    if news_dt > today_dt or news_dt < cutoff_dt:
        continue
    
    age_days = (today_dt - news_dt).days
    
    output.append({
        "headline": r.get("headline", "No headline"),
        "date": news_date_str,
        "age_days": age_days,
        "similarity": round(r.get("_similarity", 0), 2)
    })
    
    if len(output) >= LIMIT:
        break

print(f"✅ Processed {len(output)} valid articles")

# Display results
if output:
    print("\n4️⃣ Results:")
    print("-"*80)
    for i, article in enumerate(output, 1):
        print(f"\n{i}. {article['headline'][:70]}")
        print(f"   Date: {article['date']} ({article['age_days']}d old)")
        print(f"   Score: {article['similarity']}")
else:
    print("\n❌ No articles found in date range")

# Now test the actual search_news_tool function (but call .func directly, not through @tool)
print("\n" + "="*80)
print("5️⃣ Testing search_news_tool FUNCTION (bypassing @tool decorator)")
print("="*80)

from crewai_tools import search_news_tool

# Get the actual function (bypass decorator)
if hasattr(search_news_tool, 'func'):
    actual_func = search_news_tool.func
    print("   Found .func attribute (wrapped)")
else:
    actual_func = search_news_tool
    print("   Using direct function (not wrapped)")

print(f"\n   Calling function directly...")
func_start = time.time()

result = actual_func(QUERY, TODAY, MAX_DAYS_OLD, LIMIT)

func_time = time.time() - func_start
print(f"✅ Function completed in {func_time:.2f}s")

# Parse result
try:
    data = json.loads(result)
    print(f"\n   Status: {data.get('status', 'N/A')}")
    print(f"   Found: {data.get('found', 0)} articles")
    print(f"   Message: {data.get('message', 'N/A')}")
except Exception as e:
    print(f"❌ Failed to parse result: {e}")
    print(f"   Raw result: {result[:200]}")

# Now test through CrewAI's .run() method
print("\n" + "="*80)
print("6️⃣ Testing search_news_tool.run() (through CrewAI wrapper)")
print("="*80)

if hasattr(search_news_tool, 'run'):
    print("   Calling .run() method...")
    print("   ⚠️  THIS IS WHERE IT MIGHT HANG...")
    
    run_start = time.time()
    
    try:
        # Add a manual timeout
        import signal
        
        def timeout_handler(signum, frame):
            raise TimeoutError("Timeout!")
        
        # This won't work on Windows, but let's try
        try:
            signal.signal(signal.SIGALRM, timeout_handler)
            signal.alarm(15)  # 15 second timeout
        except:
            print("   (Timeout not supported on Windows)")
        
        result = search_news_tool.run(QUERY, TODAY, MAX_DAYS_OLD, LIMIT)
        
        signal.alarm(0)  # Cancel timeout
        
        run_time = time.time() - run_start
        print(f"✅ .run() completed in {run_time:.2f}s")
        
        data = json.loads(result)
        print(f"   Status: {data.get('status')}")
        print(f"   Found: {data.get('found')} articles")
        
    except TimeoutError:
        print(f"❌ .run() TIMED OUT after 15 seconds!")
        print("   This confirms CrewAI's wrapper is blocking the search")
    except Exception as e:
        print(f"❌ .run() failed: {e}")
else:
    print("   No .run() method found")

print("\n" + "="*80)
print("DEBUG COMPLETE")
print("="*80)