# find_best_dates.py
from tools.graph_vectordb_toolkit import HybridKnowledgeBase
from datetime import datetime
from collections import Counter

KB = HybridKnowledgeBase(
    graph_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\graph",
    vectordb_dir=r"C:\Users\dhani\OneDrive\Desktop\code with friends\agentic ai\project\vectordb_nomic"
)

print("\n" + "="*80)
print("FINDING BEST DATES IN SEPTEMBER 2025 FOR BACKTESTING")
print("="*80)

# Get many results
results = KB.vector_db.search(
    query="stock market business",
    collection="micro",
    k=500,
    min_similarity=0.15
)

# Count articles by date
dates_counter = Counter()

for r in results:
    date_str = r.get("date_utc", "")
    if "2025-09" in date_str or "2025-08" in date_str:
        try:
            news_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            date_only = news_date.date()
            dates_counter[date_only] += 1
        except:
            pass

print("\nARTICLES PER DAY (Sept + Late Aug 2025):")
print("-"*80)

# Sort by date
sorted_dates = sorted(dates_counter.items())

for date, count in sorted_dates:
    if count >= 3:  # Only show dates with 3+ articles
        marker = "🟢" if count >= 10 else "🟡" if count >= 5 else "⚪"
        print(f"{marker} {date}: {count:3d} articles")

# Find best consecutive days
print("\n" + "="*80)
print("BEST PERIODS (3+ consecutive days with articles):")
print("="*80)

date_list = sorted(dates_counter.keys())
best_periods = []

for i in range(len(date_list) - 2):
    d1, d2, d3 = date_list[i:i+3]
    
    # Check if consecutive
    if (d2 - d1).days == 1 and (d3 - d2).days == 1:
        total = dates_counter[d1] + dates_counter[d2] + dates_counter[d3]
        best_periods.append((d1, d3, total))

# Remove duplicates and sort by article count
best_periods = list(set(best_periods))
best_periods.sort(key=lambda x: x[2], reverse=True)

for i, (start, end, total) in enumerate(best_periods[:10], 1):
    print(f"{i}. {start} to {end}: {total} articles")
    print(f"   Command: python main.py --mode backtest --start {start} --end {end}")

print("\n" + "="*80)