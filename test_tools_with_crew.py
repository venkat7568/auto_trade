#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
test_tools_with_crew.py
=======================
Test ALL tools using ACTUAL CrewAI agents
This is the REAL test - exactly how tools work in your trading system
"""

import os
from crewai import Agent, Task, Crew, Process
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

from crewai_tools import (
    list_nifty50_tool,
    search_news_tool,
    get_company_fundamentals_tool,
    get_complete_story_tool,
    get_technical_analysis_tool,
    get_current_price_tool,
    get_historical_data_tool,
)

load_dotenv()

# Initialize LLM
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.1,
    api_key=os.getenv("OPENAI_API_KEY")
)

# Test config
TEST_DATE = "2025-07-21"  # Date with available news
TEST_SYMBOL = "RELIANCE"
TEST_QUERY = "Reliance Industries"

print("\n" + "="*80)
print("🧪 TESTING CREWAI TOOLS WITH ACTUAL CREW")
print("="*80)
print(f"📅 Date: {TEST_DATE}")
print(f"💹 Symbol: {TEST_SYMBOL}")
print(f"🔍 Query: {TEST_QUERY}")
print("="*80 + "\n")


# ========================================
# TEST 1: Stock List Tool
# ========================================

print("="*80)
print("TEST 1: List Nifty 50 Stocks")
print("="*80)

agent1 = Agent(
    role="Stock Researcher",
    goal="List all Nifty 50 stocks",
    backstory="You list available stocks for trading.",
    tools=[list_nifty50_tool],
    llm=llm,
    verbose=False
)

task1 = Task(
    description="Use list_nifty50_tool to get all 50 stocks. Return total count.",
    agent=agent1,
    expected_output="Total number of stocks"
)

crew1 = Crew(
    agents=[agent1],
    tasks=[task1],
    process=Process.sequential,
    verbose=False
)

try:
    result1 = crew1.kickoff()
    print(f"✅ Result: {result1}")
except Exception as e:
    print(f"❌ Failed: {e}")


# ========================================
# TEST 2: Company Fundamentals
# ========================================

print("\n" + "="*80)
print(f"TEST 2: Company Fundamentals ({TEST_SYMBOL})")
print("="*80)

agent2 = Agent(
    role="Fundamental Analyst",
    goal=f"Get company information for {TEST_SYMBOL}",
    backstory="You analyze company fundamentals.",
    tools=[get_company_fundamentals_tool],
    llm=llm,
    verbose=False
)

task2 = Task(
    description=f"Use get_company_fundamentals_tool to get info about {TEST_SYMBOL}. Return the sector and main business.",
    agent=agent2,
    expected_output="Sector and main business"
)

crew2 = Crew(
    agents=[agent2],
    tasks=[task2],
    process=Process.sequential,
    verbose=False
)

try:
    result2 = crew2.kickoff()
    print(f"✅ Result: {result2}")
except Exception as e:
    print(f"❌ Failed: {e}")


# ========================================
# TEST 3: Search News (30 days)
# ========================================

print("\n" + "="*80)
print(f"TEST 3: Search News ({TEST_QUERY})")
print("="*80)

agent3 = Agent(
    role="News Analyst",
    goal=f"Search for recent news about {TEST_QUERY}",
    backstory="You find and analyze news articles.",
    tools=[search_news_tool],
    llm=llm,
    verbose=False
)

task3 = Task(
    description=f"""
    Use search_news_tool to find news about "{TEST_QUERY}".
    
    Parameters:
    - query: "{TEST_QUERY}"
    - max_days_old: 30
    - limit: 3
    
    DO NOT pass 'today' parameter - let the tool auto-detect the latest available date.
    
    Return how many articles were found and the status.
    """,
    agent=agent3,
    expected_output="Number of articles found and status"
)

crew3 = Crew(
    agents=[agent3],
    tasks=[task3],
    process=Process.sequential,
    verbose=True  # Enable verbose to see what's happening
)

try:
    print("⏳ Searching for news (this may take 10-15 seconds)...")
    result3 = crew3.kickoff()
    print(f"✅ Result: {result3}")
except Exception as e:
    print(f"❌ Failed: {e}")
    import traceback
    traceback.print_exc()


# ========================================
# TEST 4: Technical Analysis
# ========================================

print("\n" + "="*80)
print(f"TEST 4: Technical Analysis ({TEST_SYMBOL})")
print("="*80)

agent4 = Agent(
    role="Technical Analyst",
    goal=f"Get technical analysis for {TEST_SYMBOL}",
    backstory="You analyze price charts and support/resistance levels.",
    tools=[get_technical_analysis_tool],
    llm=llm,
    verbose=False
)

task4 = Task(
    description=f"""
    Use get_technical_analysis_tool for {TEST_SYMBOL} on {TEST_DATE}.
    
    Return the opening price and number of support/resistance levels found.
    IMPORTANT: Use the opening_price, NOT closing_price.
    """,
    agent=agent4,
    expected_output="Opening price and S/R levels count"
)

crew4 = Crew(
    agents=[agent4],
    tasks=[task4],
    process=Process.sequential,
    verbose=False
)

try:
    result4 = crew4.kickoff()
    print(f"✅ Result: {result4}")
except Exception as e:
    print(f"❌ Failed: {e}")


# ========================================
# TEST 5: Current Price
# ========================================

print("\n" + "="*80)
print(f"TEST 5: Current Price ({TEST_SYMBOL})")
print("="*80)

agent5 = Agent(
    role="Price Checker",
    goal=f"Get current price for {TEST_SYMBOL}",
    backstory="You check stock prices.",
    tools=[get_current_price_tool],
    llm=llm,
    verbose=False
)

task5 = Task(
    description=f"Use get_current_price_tool to get price for {TEST_SYMBOL} on {TEST_DATE}. Return the price.",
    agent=agent5,
    expected_output="Stock price"
)

crew5 = Crew(
    agents=[agent5],
    tasks=[task5],
    process=Process.sequential,
    verbose=False
)

try:
    result5 = crew5.kickoff()
    print(f"✅ Result: {result5}")
except Exception as e:
    print(f"❌ Failed: {e}")


# ========================================
# TEST 6: Historical Data
# ========================================

print("\n" + "="*80)
print(f"TEST 6: Historical Data ({TEST_SYMBOL})")
print("="*80)

agent6 = Agent(
    role="Data Analyst",
    goal=f"Get historical data for {TEST_SYMBOL}",
    backstory="You analyze historical price data.",
    tools=[get_historical_data_tool],
    llm=llm,
    verbose=False
)

task6 = Task(
    description=f"Use get_historical_data_tool to get 30 days of history for {TEST_SYMBOL} up to {TEST_DATE}. Return data points count.",
    agent=agent6,
    expected_output="Number of data points"
)

crew6 = Crew(
    agents=[agent6],
    tasks=[task6],
    process=Process.sequential,
    verbose=False
)

try:
    result6 = crew6.kickoff()
    print(f"✅ Result: {result6}")
except Exception as e:
    print(f"❌ Failed: {e}")


# ========================================
# TEST 7: Complete Story (Heavy test)
# ========================================

print("\n" + "="*80)
print(f"TEST 7: Complete Story ({TEST_QUERY})")
print("="*80)

agent7 = Agent(
    role="Research Analyst",
    goal=f"Get complete story about {TEST_QUERY}",
    backstory="You do deep research connecting news and events.",
    tools=[get_complete_story_tool],
    llm=llm,
    verbose=False
)

task7 = Task(
    description=f"""
    Use get_complete_story_tool to research "{TEST_QUERY}".
    
    Parameters:
    - query: "{TEST_QUERY}"
    - max_days_old: 60
    
    DO NOT pass 'today' parameter - let the tool auto-detect the latest available date.
    
    Return the overall score and number of articles found.
    """,
    agent=agent7,
    expected_output="Story score and article count"
)

crew7 = Crew(
    agents=[agent7],
    tasks=[task7],
    process=Process.sequential,
    verbose=False
)

try:
    print("⏳ Getting complete story (this takes longer)...")
    result7 = crew7.kickoff()
    print(f"✅ Result: {result7}")
except Exception as e:
    print(f"❌ Failed: {e}")


# ========================================
# SUMMARY
# ========================================

print("\n" + "="*80)
print("📊 TEST SUMMARY")
print("="*80)
print("""
✅ If all tests passed, your tools work correctly with CrewAI!
❌ If any failed, check the error messages above.

These tests use REAL CrewAI agents - exactly how your trading system works.
""")
print("="*80 + "\n")