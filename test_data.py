# test_date_range.py
from tools.graph_vectordb_toolkit import HybridKnowledgeBase
from datetime import datetime

KB = HybridKnowledgeBase(
    graph_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\graph",
    vectordb_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\vectordb_nomic"
)

# Get many results
results = KB.vector_db.search(
    query="stock market",
    collection="micro",
    k=1000,
    min_similarity=0.1
)

# Extract all dates
dates = []
for r in results:
    date_str = r.get("date_utc")
    if date_str:
        try:
            date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            dates.append(date)
        except:
            pass

if dates:
    dates.sort()
    print(f"\n{'='*80}")
    print(f"NEWS DATABASE DATE RANGE")
    print(f"{'='*80}")
    print(f"Earliest: {dates[0].date()}")
    print(f"Latest:   {dates[-1].date()}")
    print(f"Total articles analyzed: {len(dates)}")
    print(f"{'='*80}\n")
    
    # Show distribution by month
    from collections import Counter
    months = Counter([f"{d.year}-{d.month:02d}" for d in dates])
    
    print("\nARTICLES PER MONTH (Top 20):")
    print("-"*40)
    for month, count in sorted(months.items(), reverse=True)[:20]:
        print(f"{month}: {count:4d} articles")
else:
    print("No dates found!")