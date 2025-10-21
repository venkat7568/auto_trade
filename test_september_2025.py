# test_september_2025.py
from tools.time_context import TimeContext
from datetime import datetime, timezone, timedelta
# Import the underlying function, not the tool wrapper
from tools.graph_vectordb_toolkit import HybridKnowledgeBase
import json

ASIA_KOLKATA = timezone(timedelta(hours=5, minutes=30))

# Initialize KB
KB = HybridKnowledgeBase(
    graph_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\graph",
    vectordb_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\vectordb_nomic"
)

# Test with September 2025
test_date = datetime(2025, 9, 1, 9, 0, 0, tzinfo=ASIA_KOLKATA)
TimeContext.set_backtest_mode(test_date)

print("\n" + "="*80)
print(f"TESTING NEWS SEARCH: September 1, 2025")
print(f"Should find articles from Aug 30-31, 2025")
print("="*80)


def search_news_manual(query: str, today: str, max_days_old: int = 2, limit: int = 10):
    """Manual implementation of search_news_tool for testing"""
    results = KB.vector_db.search(
        query=query,
        collection="micro",
        k=limit * 10,
        min_similarity=0.20
    )
    
    today_dt = datetime.fromisoformat(today).replace(tzinfo=None)
    cutoff_dt = today_dt - timedelta(days=max_days_old)
    
    print(f"\n🔍 Searching: '{query}'")
    print(f"   Today: {today_dt.date()}")
    print(f"   Cutoff: {cutoff_dt.date()}")
    print(f"   Raw results: {len(results)}")
    
    output = []
    seen_docs = set()
    stats = {'total': len(results), 'future': 0, 'old': 0, 'valid': 0}
    
    for r in results:
        doc_id = r.get("doc_id")
        
        if doc_id in seen_docs:
            continue
        
        news_date_str = r.get("date_utc")
        if not news_date_str:
            continue
        
        try:
            news_date_clean = news_date_str.replace('Z', '+00:00')
            news_dt = datetime.fromisoformat(news_date_clean).replace(tzinfo=None)
        except:
            continue
        
        # Filter future news
        if news_dt > today_dt:
            stats['future'] += 1
            continue
        
        # Filter old news
        if news_dt < cutoff_dt:
            stats['old'] += 1
            continue
        
        age_days = (today_dt - news_dt).days
        seen_docs.add(doc_id)
        stats['valid'] += 1
        
        output.append({
            "headline": r.get("headline"),
            "date": news_date_str,
            "age_days": age_days,
            "url": r.get("canonical_link"),
            "similarity": round(r.get("_similarity", 0), 2)
        })
        
        if len(output) >= limit:
            break
    
    print(f"   ✅ Valid: {stats['valid']}")
    print(f"   ❌ Future: {stats['future']}")
    print(f"   ⏰ Too old: {stats['old']}")
    print(f"   📰 Returning: {len(output)}")
    
    return json.dumps({
        "query": query,
        "today": today,
        "found": len(output),
        "articles": output
    }, indent=2, ensure_ascii=False)


# Test 1: Broad search
print("\n" + "="*80)
print("[1] BROAD SEARCH: 'market'")
print("="*80)
result = search_news_manual(query="market", today="2025-09-01", max_days_old=2, limit=5)
print(result)

# Test 2: Banking
print("\n" + "="*80)
print("[2] BANKING SEARCH")
print("="*80)
result = search_news_manual(query="banking", today="2025-09-01", max_days_old=2, limit=5)
print(result)

# Test 3: IT sector
print("\n" + "="*80)
print("[3] IT SEARCH")
print("="*80)
result = search_news_manual(query="technology", today="2025-09-01", max_days_old=2, limit=5)
print(result)

# Test 4: Reliance
print("\n" + "="*80)
print("[4] RELIANCE SEARCH")
print("="*80)
result = search_news_manual(query="Reliance", today="2025-09-01", max_days_old=2, limit=5)
print(result)

# Test 5: Broader window (7 days)
print("\n" + "="*80)
print("[5] BANKING - 7 DAY WINDOW")
print("="*80)
result = search_news_manual(query="banking", today="2025-09-01", max_days_old=7, limit=5)
print(result)