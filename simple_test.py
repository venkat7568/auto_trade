# simple_test.py
from tools.graph_vectordb_toolkit import HybridKnowledgeBase
from datetime import datetime

KB = HybridKnowledgeBase(
    graph_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\graph",
    vectordb_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\vectordb_nomic"
)

# Get articles from late August 2025
results = KB.vector_db.search(
    query="stock market banking",
    collection="micro",
    k=100,
    min_similarity=0.2
)

# Filter to Aug 25 - Sept 1, 2025
target_start = datetime(2025, 8, 25)
target_end = datetime(2025, 9, 1)

print(f"\n{'='*80}")
print(f"ARTICLES BETWEEN {target_start.date()} and {target_end.date()}")
print(f"{'='*80}\n")

count = 0
for r in results:
    date_str = r.get("date_utc", "")
    try:
        news_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        if target_start <= news_date <= target_end:
            count += 1
            print(f"{count}. {news_date.date()} - {r.get('headline')[:60]}...")
            if count >= 20:
                break
    except:
        pass

print(f"\n{'='*80}")
print(f"Found {count} articles in this period")
print(f"{'='*80}\n")