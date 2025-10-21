#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
simple_news_check.py - Quick check of news database
====================================================
"""

from tools.graph_vectordb_toolkit import HybridKnowledgeBase
from datetime import datetime

# Initialize KB
KB = HybridKnowledgeBase(
    graph_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\graph",
    vectordb_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\vectordb_nomic",
    model_name="nomic-ai/nomic-embed-text-v1.5"
)

print("\n" + "="*80)
print("QUICK NEWS DATABASE CHECK")
print("="*80 + "\n")

print("1️⃣  Checking database metadata...")
print("-" * 80)

# Check metadata
if 'micro' in KB.vector_db.metadata:
    print(f"✅ 'micro' collection found")
    print(f"   Total entries: {len(KB.vector_db.metadata['micro'])}")
    
    # Get sample dates
    dates = []
    for idx, meta in list(KB.vector_db.metadata['micro'].items())[:100]:
        date_str = meta.get('date_utc')
        if date_str:
            dates.append(date_str)
    
    if dates:
        dates.sort()
        print(f"\n   Date range (sample of 100):")
        print(f"   Oldest: {dates[0]}")
        print(f"   Newest: {dates[-1]}")
    
    # Show sample headlines
    print(f"\n   Sample headlines:")
    count = 0
    for idx, meta in KB.vector_db.metadata['micro'].items():
        headline = meta.get('headline', 'N/A')
        date = meta.get('date_utc', 'N/A')
        print(f"   {count+1}. {headline[:70]}...")
        print(f"      Date: {date}")
        count += 1
        if count >= 5:
            break
else:
    print("❌ 'micro' collection not found!")

print("\n" + "-" * 80)
print("\n2️⃣  Testing simple search...")
print("-" * 80)

# Try a simple search
try:
    print("   Searching for 'Reliance' (limit 5)...")
    results = KB.vector_db.search(
        query="Reliance",
        collection="micro",
        k=5,
        min_similarity=0.3
    )
    
    print(f"   ✅ Found {len(results)} results")
    
    for i, result in enumerate(results, 1):
        headline = result.get('headline', 'N/A')
        date = result.get('date_utc', 'N/A')
        similarity = result.get('_similarity', 0)
        
        print(f"\n   {i}. {headline[:70]}...")
        print(f"      Date: {date}")
        print(f"      Similarity: {similarity:.2f}")
        
except Exception as e:
    print(f"   ❌ Search failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*80)
print("CHECK COMPLETE")
print("="*80 + "\n")

print("💡 NEXT STEPS:")
print("   If you see dates and headlines above, your database works!")
print("   Use one of the dates shown for testing.")
print()