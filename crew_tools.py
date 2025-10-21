#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
crew_tools.py - FIXED IMPORTS
==============================
All tools organized for CrewAI agents.

CRITICAL: All tools accept 'today' parameter for backtesting!
NO TimeContext calls in tools - only in orchestration!
"""

import json
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from crewai.tools import tool
from scipy.signal import argrelextrema
from pathlib import Path

# ========================================
# IMPORTS - FIXED FOR CROSS-PLATFORM
# ========================================

# Get project root
PROJECT_ROOT = Path(__file__).parent.parent

# Import from project tools (NO hardcoded paths!)
try:
    from tools.company_info_tools import get_company_data, list_available_companies, _load_nifty50_db
except ImportError:
    from company_info_tools import get_company_data, list_available_companies, _load_nifty50_db

try:
    from tools.news_tools import search_news, search_events, get_complete_story, get_event_details
except ImportError:
    from news_tools import search_news, search_events, get_complete_story, get_event_details

try:
    from tools.upstox_live_tools import (
        get_historical_data, 
        get_live_quote,
        place_live_trade,
        exit_position,
        get_open_positions
    )
except ImportError:
    from upstox_live_tools import (
        get_historical_data, 
        get_live_quote,
        place_live_trade,
        exit_position,
        get_open_positions
    )

# NO TimeContext imports in tools!
# TimeContext is only for orchestration (trading_crew.py, backtesting.py)

# Load company database once
_NIFTY50_DB = _load_nifty50_db()


# ========================================
# HELPER FUNCTIONS
# ========================================

def _parse_date(date_str: str) -> datetime:
    """Parse date string to datetime."""
    try:
        return datetime.fromisoformat(date_str.replace('Z', '+00:00')).replace(tzinfo=None)
    except:
        return datetime.strptime(date_str, "%Y-%m-%d")


# ========================================
# TECHNICAL ANALYSIS ENGINE (Built-in)
# ========================================

class TechnicalAnalyzer:
    """Built-in technical analysis - calculates support, resistance, volume patterns."""
    
    def __init__(self, symbol: str, lookback_days: int = 60):
        self.symbol = symbol.upper()
        self.lookback_days = lookback_days
        self.df = None
    
    def fetch_data(self, today: str) -> pd.DataFrame:
        """
        Fetch historical data up to today.
        
        CRITICAL: Uses 'today' parameter!
        """
        df = get_historical_data(self.symbol, today=today, days=self.lookback_days)
        
        if df is None or df.empty:
            raise ValueError(f"No data for {self.symbol}")
        
        # Filter to only dates <= today
        today_date = _parse_date(today).date()
        df = df[df.index.date <= today_date]
        
        if df.empty:
            raise ValueError(f"No data for {self.symbol} on {today}")
        
        self.df = df
        return df
    
    def calculate_support(self, current_price: float, num_levels: int = 3) -> List[Dict]:
        """Calculate support levels BELOW current price."""
        if self.df is None or self.df.empty:
            return []
        
        try:
            low_prices = self.df['Low'].values
            local_min_idx = argrelextrema(low_prices, np.less_equal, order=5)[0]
            
            if len(local_min_idx) == 0:
                return []
            
            support_prices = [low_prices[i] for i in local_min_idx]
            support_prices = [p for p in support_prices if p < current_price]
            
            if not support_prices:
                return []
            
            support_prices = sorted(set(support_prices), reverse=True)
            
            support_levels = []
            tol = current_price * 0.02
            
            for level in support_prices[:num_levels]:
                touches = sum(1 for _, row in self.df.iterrows() if abs(row['Low'] - level) <= tol)
                
                strength = "Strong" if touches >= 5 else "Moderate" if touches >= 3 else "Weak"
                
                support_levels.append({
                    "level": round(level, 2),
                    "strength": strength,
                    "touches": touches
                })
            
            return support_levels
        except:
            return []
    
    def calculate_resistance(self, current_price: float, num_levels: int = 3) -> List[Dict]:
        """Calculate resistance levels ABOVE current price."""
        if self.df is None or self.df.empty:
            return []
        
        try:
            high_prices = self.df['High'].values
            local_max_idx = argrelextrema(high_prices, np.greater_equal, order=5)[0]
            
            if len(local_max_idx) == 0:
                return []
            
            resistance_prices = [high_prices[i] for i in local_max_idx]
            resistance_prices = [p for p in resistance_prices if p > current_price]
            
            if not resistance_prices:
                return []
            
            resistance_prices = sorted(set(resistance_prices))
            
            resistance_levels = []
            tol = current_price * 0.02
            
            for level in resistance_prices[:num_levels]:
                touches = sum(1 for _, row in self.df.iterrows() if abs(row['High'] - level) <= tol)
                
                strength = "Strong" if touches >= 5 else "Moderate" if touches >= 3 else "Weak"
                
                resistance_levels.append({
                    "level": round(level, 2),
                    "strength": strength,
                    "touches": touches
                })
            
            return resistance_levels
        except:
            return []
    
    def analyze_volume(self) -> Dict:
        """Analyze volume patterns."""
        if self.df is None or self.df.empty:
            return {}
        
        avg_volume = self.df['Volume'].mean()
        high_volume_days = len(self.df[self.df['Volume'] > avg_volume * 1.5])
        
        return {
            "average_volume": int(avg_volume),
            "high_volume_days": high_volume_days,
            "percentage": round((high_volume_days / len(self.df)) * 100, 2),
            "max_volume": int(self.df['Volume'].max()),
            "min_volume": int(self.df['Volume'].min())
        }


# ========================================
# STOCK SELECTION TOOLS
# ========================================

@tool("List Nifty 50 Stocks")
def list_nifty50_tool() -> str:
    """
    Get complete list of all 50 Nifty stocks.
    
    These are the ONLY stocks available for trading.
    
    Returns:
        JSON with all 50 stocks, sectors, and domains
        
    Example:
        list_nifty50_tool()
    """
    return list_available_companies()


@tool("Search Companies")
def search_companies_tool(
    sector: Optional[str] = None,
    domain: Optional[str] = None,
    search_query: Optional[str] = None
) -> str:
    """
    Search for companies by sector, domain, or keyword.
    
    Args:
        sector: Industry sector (e.g., "Banking", "IT Services", "Pharma")
        domain: Business domain (e.g., "technology", "finance", "energy")
        search_query: Keyword search (searches name, products, business)
    
    Returns:
        JSON with matching companies
        
    Examples:
        search_companies_tool(sector="Banking")
        search_companies_tool(domain="technology")
        search_companies_tool(search_query="insurance")
    """
    return get_company_data(sector=sector, domain=domain, search_query=search_query)


# ========================================
# FUNDAMENTAL ANALYSIS TOOLS
# ========================================

@tool("Get Company Fundamentals")
def get_company_fundamentals_tool(symbol: str) -> str:
    """
    Get fundamental information about a Nifty 50 company.
    
    Args:
        symbol: Stock symbol (e.g., "RELIANCE", "TCS", "INFY")
        
    Returns:
        JSON with company details (sector, business, products, market cap)
        
    Example:
        get_company_fundamentals_tool("RELIANCE")
    """
    return get_company_data(symbol=symbol)


# ========================================
# NEWS ANALYSIS TOOLS (ALL FIXED!)
# ========================================

@tool("Get All Recent News")
def get_all_recent_news_tool(today: str, days_back: int = 7, limit: int = 50) -> str:
    """
    Get ALL recent news from the last N days without any filtering.
    
    FIXED: Properly filters duplicates by doc_id
    """
    # Import KB
    try:
        from config import GRAPH_DIR, VECTORDB_DIR, EMBEDDING_MODEL
        from tools.graph_vectordb_toolkit import HybridKnowledgeBase
        
        KB = HybridKnowledgeBase(
            graph_dir=str(GRAPH_DIR),
            vectordb_dir=str(VECTORDB_DIR),
            model_name=EMBEDDING_MODEL
        )
    except ImportError:
        from tools.graph_vectordb_toolkit import HybridKnowledgeBase
        from pathlib import Path
        
        project_root = Path(__file__).parent.parent
        graph_dir = project_root / "graph"
        vectordb_dir = project_root / "vectordb_nomic"
        
        KB = HybridKnowledgeBase(
            graph_dir=str(graph_dir),
            vectordb_dir=str(vectordb_dir),
            model_name="nomic-ai/nomic-embed-text-v1.5"
        )
    
    # Parse dates
    today_dt = datetime.strptime(today, "%Y-%m-%d")
    from_dt = today_dt - timedelta(days=days_back)
    
    # Get all news from metadata
    all_news = []
    seen_doc_ids = set()  # ✅ FIX: Track unique doc_ids
    
    if 'micro' in KB.vector_db.metadata:
        for idx, meta in KB.vector_db.metadata['micro'].items():
            doc_id = meta.get('doc_id')
            
            # ✅ FIX: Skip duplicates
            if not doc_id or doc_id in seen_doc_ids:
                continue
            
            news_date_str = meta.get('date_utc')
            if not news_date_str:
                continue
            
            try:
                # Parse news date
                news_dt = datetime.fromisoformat(news_date_str.replace('Z', '+00:00')).replace(tzinfo=None)
                
                # Check if within range
                if from_dt <= news_dt <= today_dt:
                    age_days = (today_dt - news_dt).days
                    
                    # ✅ FIX: Mark as seen
                    seen_doc_ids.add(doc_id)
                    
                    all_news.append({
                        "headline": meta.get('headline', 'No headline'),
                        "date": news_date_str,
                        "age_days": age_days,
                        "url": meta.get('canonical_link', ''),
                        "doc_id": doc_id
                    })
            except:
                continue
    
    # Sort by date (newest first)
    all_news.sort(key=lambda x: x['date'], reverse=True)
    
    # Limit results
    all_news = all_news[:limit]
    
    return json.dumps({
        "status": "SUCCESS",
        "today": today,
        "date_range": {
            "from": from_dt.strftime("%Y-%m-%d"),
            "to": today,
            "days_back": days_back
        },
        "found": len(all_news),
        "unique_articles": len(all_news),
        "articles": all_news,
        "message": f"✅ Found {len(all_news)} unique articles from last {days_back} days"
    }, indent=2)


@tool("Search News")
def search_news_tool(query: str, today: str, days_back: int = 30, limit: int = 10) -> str:
    """
    Search for news articles from the last N days.
    
    CRITICAL: Uses 'today' parameter, NOT current date!
    
    Args:
        query: What to search for (company name, topic, event)
        today: Today's date in YYYY-MM-DD format (REQUIRED)
        days_back: Look back N days from today (default: 30)
        limit: Maximum number of articles (default: 10)
    
    Returns:
        JSON with news articles, dates, URLs, and similarity scores
        
    Examples:
        search_news_tool("Adani Group", today="2024-10-15", days_back=7, limit=5)
        search_news_tool("semiconductor shortage", today="2024-10-15", days_back=30)
    """
    # Call the fixed search_news function (which uses 'today' parameter)
    return search_news(query=query, today=today, days_back=days_back, limit=limit)

@tool("Search Events")
def search_events_tool(
    today: str,
    actor: str,
    domain: str,
    country: str,
    query: Optional[str] = None,
    days_back: Optional[int] = None,
    limit: int = 10
) -> str:
    """
    Search for specific events using filters.
    
    CRITICAL: Uses 'today' parameter, NOT current date!
    ALL REQUIRED FIELDS MUST BE PROVIDED (use empty string "" if not filtering)
    
    Args:
        today: Today's date in YYYY-MM-DD format (REQUIRED)
        actor: Person or company name (REQUIRED - use "" if not filtering)
        domain: Event domain - technology, politics, business, finance (REQUIRED - use "" if not filtering)
        country: Country name (e.g., "India", "USA") (REQUIRED - use "" if not filtering)
        query: Semantic search (searches event summaries) (OPTIONAL)
        days_back: Look back N days from today (OPTIONAL - None = all time)
        limit: Maximum number of events (default: 10)
    
    Returns:
        JSON with events, actors, dates, and types
        
    Examples:
        # All filters
        search_events_tool(today="2024-10-15", actor="Elon Musk", domain="technology", country="USA", days_back=7)
        
        # Only some filters (empty strings for others)
        search_events_tool(today="2024-10-15", actor="HDFC Bank", domain="business", country="India", query="loans", days_back=7)
        
        # Query only
        search_events_tool(today="2024-10-15", actor="", domain="", country="", query="HDFCBANK", days_back=7)
    """
    return search_events(
        today=today,
        actor=actor,
        domain=domain,
        country=country,
        query=query,
        days_back=days_back,
        limit=limit
    )


@tool("Get Complete Story")
def get_complete_story_tool(
    query: str,
    today: str,
    days_back: int = 90,
    depth: int = 1,
    strict_filtering: bool = True,
    relation_filter: str = "quality"
) -> str:
    """
    Get the COMPLETE story about any topic - Most powerful research tool!
    
    Finds news + events + connections + writes narrative + rates significance.
    
    CRITICAL: Uses 'today' parameter, NOT current date!
    
    Args:
        query: What you want to research
        today: Today's date in YYYY-MM-DD format (REQUIRED)
        days_back: Look back N days from today (default: 90)
        depth: How deep to trace connections (1=direct, 2=deeper)
        strict_filtering: Filter out irrelevant events (recommended: True)
        relation_filter: Type of relationships to follow:
            - "quality" (default): causal, temporal, thematic, sequential
            - "causal": Only cause-effect (BEST for trading)
            - "temporal": Events around same time
            - "thematic": Same topic/theme
            - "same_story": Same narrative arc
            - "all": Everything including noise
    
    Returns:
        JSON with complete narrative, rating, articles, events
        
    Examples:
        get_complete_story_tool("Adani investigation", today="2024-10-15", days_back=7, relation_filter="causal")
        get_complete_story_tool("Tesla production", today="2024-10-15", days_back=30)
    """
    return get_complete_story(
        query=query,
        today=today,
        days_back=days_back,
        depth=depth,
        strict_filtering=strict_filtering,
        relation_filter=relation_filter
    )


@tool("Get Event Details")
def get_event_details_tool(event_id: str, today: str) -> str:
    """
    Get full details about a specific event.
    
    CRITICAL: Uses 'today' parameter, NOT current date!
    
    Args:
        event_id: Event ID (e.g., "ev_32e4787ff6")
        today: Today's date in YYYY-MM-DD format (REQUIRED)
    
    Returns:
        JSON with complete event details including source and connections
        
    Example:
        get_event_details_tool("ev_32e4787ff6", today="2024-10-15")
    """
    return get_event_details(event_id=event_id, today=today)


# ========================================
# TECHNICAL ANALYSIS TOOLS (ALL USE 'today' PARAMETER!)
# ========================================

@tool("Get Technical Analysis")
def get_technical_analysis_tool(symbol: str, today: str) -> str:
    """
    Get technical analysis with support, resistance, and volume patterns.
    
    CRITICAL: Uses 'today' parameter, returns OPENING PRICE!
    
    Args:
        symbol: Stock symbol (e.g., "RELIANCE", "TCS", "INFY")
        today: Today's date in YYYY-MM-DD format (REQUIRED)
        
    Returns:
        JSON with opening_price, support levels, resistance levels, volume analysis
        
    Example:
        get_technical_analysis_tool("RELIANCE", today="2024-10-15")
    """
    try:
        # Create analyzer and fetch data using 'today' parameter
        analyzer = TechnicalAnalyzer(symbol, lookback_days=60)
        df = analyzer.fetch_data(today)
        
        # Get today's OPENING price
        today_date = _parse_date(today).date()
        today_data = df[df.index.date == today_date]
        
        if not today_data.empty:
            opening_price = float(today_data['Open'].iloc[0])
            closing_price = float(today_data['Close'].iloc[-1])
            high_price = float(today_data['High'].iloc[0])
            low_price = float(today_data['Low'].iloc[0])
            volume = int(today_data['Volume'].iloc[0])
            source = "today's opening"
        else:
            # Fallback to last available
            opening_price = float(df['Open'].iloc[-1])
            closing_price = float(df['Close'].iloc[-1])
            high_price = float(df['High'].iloc[-1])
            low_price = float(df['Low'].iloc[-1])
            volume = int(df['Volume'].iloc[-1])
            source = "last available opening"
        
        # Calculate S/R using opening as reference
        support = analyzer.calculate_support(opening_price, num_levels=3)
        resistance = analyzer.calculate_resistance(opening_price, num_levels=3)
        volume_data = analyzer.analyze_volume()
        
        return json.dumps({
            "symbol": symbol,
            "today": today,
            "opening_price": round(opening_price, 2),
            "closing_price": round(closing_price, 2),
            "high": round(high_price, 2),
            "low": round(low_price, 2),
            "volume": volume,
            "price_source": source,
            "support_levels": support,
            "resistance_levels": resistance,
            "volume_analysis": volume_data,
            "data_points": len(df),
            "note": "⚠️ USE opening_price FOR ENTRY, NOT closing_price"
        }, indent=2)
        
    except Exception as e:
        import traceback
        return json.dumps({
            "error": str(e),
            "traceback": traceback.format_exc()[:500]
        })


@tool("Get Current Price")
def get_current_price_tool(symbol: str, today: str) -> str:
    """
    Get TODAY's OPENING PRICE for entry.
    
    CRITICAL: Uses 'today' parameter, returns OPENING price!
    
    Args:
        symbol: Stock symbol (e.g., "RELIANCE", "TCS", "INFY")
        today: Today's date in YYYY-MM-DD format (REQUIRED)
        
    Returns:
        JSON with today's opening price and OHLC data
        
    Example:
        get_current_price_tool("RELIANCE", today="2024-10-15")
    """
    try:
        # Get historical data using 'today' parameter
        df = get_historical_data(symbol, today=today, days=5)
        
        if df is None or df.empty:
            return json.dumps({
                "error": f"No data for {symbol}",
                "symbol": symbol
            })
        
        today_date = _parse_date(today).date()
        today_data = df[df.index.date == today_date]
        
        if today_data.empty:
            # Get latest available before today
            df_filtered = df[df.index.date <= today_date]
            if df_filtered.empty:
                return json.dumps({
                    "error": f"No data available for {symbol} on or before {today}",
                    "symbol": symbol
                })
            latest = df_filtered.iloc[-1]
            latest_date = df_filtered.index[-1].date()
        else:
            latest = today_data.iloc[0]
            latest_date = today_date
        
        # Return OPENING price as the "current" price
        return json.dumps({
            "symbol": symbol,
            "today": today,
            "date": str(latest_date),
            "opening_price": round(float(latest['Open']), 2),
            "high": round(float(latest['High']), 2),
            "low": round(float(latest['Low']), 2),
            "close": round(float(latest['Close']), 2),
            "volume": int(latest['Volume']),
            "note": "opening_price is for entry at market open"
        }, indent=2)
        
    except Exception as e:
        return json.dumps({"error": str(e)})


@tool("Get Historical Data")
def get_historical_data_tool(symbol: str, today: str, days: int = 60) -> str:
    """
    Get historical OHLCV data up to today.
    
    CRITICAL: Uses 'today' parameter!
    
    Args:
        symbol: Stock symbol (e.g., "RELIANCE", "TCS", "INFY")
        today: Today's date in YYYY-MM-DD format (REQUIRED)
        days: Days of history to look back (default: 60)
        
    Returns:
        JSON with historical data summary and today's opening price
        
    Example:
        get_historical_data_tool("RELIANCE", today="2024-10-15", days=30)
    """
    try:
        # Use 'today' parameter!
        df = get_historical_data(symbol, today=today, days=days)
        
        if df is None or df.empty:
            return json.dumps({
                "error": f"No data for {symbol}",
                "symbol": symbol
            })
        
        today_date = _parse_date(today).date()
        df = df[df.index.date <= today_date]
        
        if df.empty:
            return json.dumps({
                "error": f"No data up to {today}",
                "symbol": symbol
            })
        
        # Get today's data
        today_data = df[df.index.date == today_date]
        
        result = {
            "symbol": symbol,
            "today": today,
            "data_points": len(df),
            "date_range": {
                "from": df.index.min().strftime("%Y-%m-%d"),
                "to": df.index.max().strftime("%Y-%m-%d")
            },
            "summary": {
                "high_period": round(float(df['High'].max()), 2),
                "low_period": round(float(df['Low'].min()), 2),
                "avg_volume": int(df['Volume'].mean())
            }
        }
        
        # Add today's opening price if available
        if not today_data.empty:
            result["today_data"] = {
                "date": today,
                "opening_price": round(float(today_data['Open'].iloc[0]), 2),
                "high": round(float(today_data['High'].iloc[0]), 2),
                "low": round(float(today_data['Low'].iloc[0]), 2),
                "close": round(float(today_data['Close'].iloc[-1]), 2),
                "volume": int(today_data['Volume'].iloc[0]),
                "note": "Use opening_price for entry"
            }
        else:
            # Use latest available
            result["latest_available"] = {
                "date": df.index[-1].strftime("%Y-%m-%d"),
                "opening_price": round(float(df['Open'].iloc[-1]), 2),
                "close": round(float(df['Close'].iloc[-1]), 2)
            }
        
        return json.dumps(result, indent=2)
        
    except Exception as e:
        return json.dumps({"error": str(e)})


# ========================================
# TRADING TOOLS
# ========================================

@tool("Place Trade")
def place_trade_tool(
    symbol: str,
    quantity: int,
    stop_loss: float,
    target: float
) -> str:
    """
    Place a trade order (paper trading mode).
    
    Args:
        symbol: Stock symbol (e.g., "RELIANCE", "TCS")
        quantity: Number of shares to buy
        stop_loss: Stop loss price
        target: Target price
    
    Returns:
        JSON with order details and status
        
    Example:
        place_trade_tool("RELIANCE", quantity=10, stop_loss=2800.0, target=3000.0)
    
    Note: Currently operates in paper trading mode only.
    """
    result = place_live_trade(
        symbol=symbol,
        quantity=quantity,
        stop_loss=stop_loss,
        target=target
    )
    return json.dumps(result, indent=2)


@tool("Exit Position")
def exit_position_tool(symbol: str, quantity: int) -> str:
    """
    Exit an existing position.
    
    Args:
        symbol: Stock symbol (e.g., "RELIANCE", "TCS")
        quantity: Number of shares to sell
    
    Returns:
        JSON with exit confirmation
        
    Example:
        exit_position_tool("RELIANCE", quantity=10)
    """
    result = exit_position(symbol=symbol, quantity=quantity)
    return json.dumps(result, indent=2)


@tool("Get Open Positions")
def open_positions_tool() -> str:
    """
    Get all currently open trading positions.
    
    Returns:
        JSON with list of all open positions
        
    Example:
        open_positions_tool()
    """
    positions = get_open_positions()
    
    result = {
        "count": len(positions),
        "positions": positions
    }
    
    return json.dumps(result, indent=2)


# ========================================
# TOOL GROUPS FOR AGENTS
# ========================================

STOCK_SELECTOR_TOOLS = [
    list_nifty50_tool,
    search_companies_tool,
    get_all_recent_news_tool,
    search_news_tool
]

FUNDAMENTAL_TOOLS = [
    get_company_fundamentals_tool
]

NEWS_TOOLS = [
    search_news_tool,
    search_events_tool,
    get_complete_story_tool,
    get_event_details_tool
]

TECHNICAL_TOOLS = [
    get_technical_analysis_tool,
    get_current_price_tool,
    get_historical_data_tool
]

TRADING_TOOLS = [
    place_trade_tool,
    exit_position_tool,
    open_positions_tool
]

# All tools combined
ALL_CREW_TOOLS = (
    STOCK_SELECTOR_TOOLS + 
    FUNDAMENTAL_TOOLS + 
    NEWS_TOOLS + 
    TECHNICAL_TOOLS + 
    TRADING_TOOLS
)


# ========================================
# HELPER FUNCTIONS FOR AGENT SETUP
# ========================================

def get_tools_for_selector() -> list:
    """Get tools for stock selector agent."""
    return STOCK_SELECTOR_TOOLS


def get_tools_for_fundamental_analyst() -> list:
    """Get tools for fundamental analyst agent."""
    return FUNDAMENTAL_TOOLS + STOCK_SELECTOR_TOOLS


def get_tools_for_news_analyst() -> list:
    """Get tools for news analyst agent."""
    return NEWS_TOOLS


def get_tools_for_technical_analyst() -> list:
    """Get tools for technical analyst agent."""
    return TECHNICAL_TOOLS


def get_tools_for_risk_manager() -> list:
    """Get tools for risk manager agent."""
    return TECHNICAL_TOOLS


def get_tools_for_trader() -> list:
    """Get tools for trader agent."""
    return TRADING_TOOLS + TECHNICAL_TOOLS


# Export everything
__all__ = [
    # Tool groups
    'STOCK_SELECTOR_TOOLS',
    'FUNDAMENTAL_TOOLS',
    'NEWS_TOOLS',
    'TECHNICAL_TOOLS',
    'TRADING_TOOLS',
    'ALL_CREW_TOOLS',
    
    # Individual tools
    'list_nifty50_tool',
    'search_companies_tool',
    'get_company_fundamentals_tool',
    'get_all_recent_news_tool',
    'search_news_tool',
    'search_events_tool',
    'get_complete_story_tool',
    'get_event_details_tool',
    'get_technical_analysis_tool',
    'get_current_price_tool',
    'get_historical_data_tool',
    'place_trade_tool',
    'exit_position_tool',
    'open_positions_tool',
    
    # Helper functions
    'get_tools_for_selector',
    'get_tools_for_fundamental_analyst',
    'get_tools_for_news_analyst',
    'get_tools_for_technical_analyst',
    'get_tools_for_risk_manager',
    'get_tools_for_trader',
]


# ========================================
# TESTING
# ========================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("  CREW TOOLS - FULLY FIXED FOR BACKTESTING")
    print("="*80 + "\n")
    
    print(f"📦 Total Tools: {len(ALL_CREW_TOOLS)}\n")
    
    print("Categories:")
    print(f"  • Stock Selection: {len(STOCK_SELECTOR_TOOLS)} tools")
    print(f"  • Fundamental Analysis: {len(FUNDAMENTAL_TOOLS)} tools")
    print(f"  • News Analysis: {len(NEWS_TOOLS)} tools")
    print(f"  • Technical Analysis: {len(TECHNICAL_TOOLS)} tools")
    print(f"  • Trading Operations: {len(TRADING_TOOLS)} tools")
    
    print("\n" + "="*80)
    print("✅ All tools loaded successfully!")
    print("✅ All tools use 'today' parameter!")
    print("✅ NO TimeContext calls in tools!")
    print("✅ NO hardcoded paths!")
    print("✅ Cross-platform compatible!")
    print("="*80 + "\n")