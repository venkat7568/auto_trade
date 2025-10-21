#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
analyze_results.py
==================
Analyze and visualize backtest results.

Usage:
    python analyze_results.py backtest_results.json
    python analyze_results.py backtest_2024-07-01_to_2024-10-01.json --plot
"""

import json
import sys
import argparse
from datetime import datetime
from typing import Dict, List
import pandas as pd


def load_results(filename: str) -> Dict:
    """Load backtest results from JSON file."""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: File '{filename}' not found")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"❌ Error: Invalid JSON in '{filename}'")
        sys.exit(1)


def print_summary(results: Dict):
    """Print performance summary."""
    perf = results.get('performance', {})
    config = results.get('config', {})
    
    print("\n" + "="*80)
    print("📊 BACKTEST SUMMARY")
    print("="*80)
    
    # Configuration
    print("\n⚙️ Configuration:")
    print(f"  Period: {config.get('start_date')} to {config.get('end_date')}")
    print(f"  Initial Capital: ₹{config.get('initial_capital', 0):,.2f}")
    
    # Performance
    print("\n📈 Performance:")
    print(f"  Final Capital: ₹{perf.get('final_capital', 0):,.2f}")
    print(f"  Total P&L: ₹{perf.get('total_pnl', 0):,.2f}")
    print(f"  Return: {perf.get('total_return_pct', 0):.2f}%")
    
    # Trading Activity
    print("\n📊 Trading Activity:")
    print(f"  Trading Days: {perf.get('trading_days', 0)}")
    print(f"  Total Trades: {perf.get('total_trades', 0)}")
    print(f"  Avg Trades/Day: {perf.get('total_trades', 0) / max(1, perf.get('trading_days', 1)):.1f}")
    
    # Win/Loss
    print("\n🎯 Win/Loss:")
    print(f"  Winning Days: {perf.get('winning_days', 0)}")
    print(f"  Losing Days: {perf.get('losing_days', 0)}")
    print(f"  Win Rate: {perf.get('win_rate', 0):.2f}%")
    
    # Risk Metrics
    print("\n⚠️ Risk Metrics:")
    print(f"  Avg Win: ₹{perf.get('avg_win', 0):,.2f}")
    print(f"  Avg Loss: ₹{perf.get('avg_loss', 0):,.2f}")
    print(f"  Max Drawdown: {perf.get('max_drawdown', 0):.2f}%")
    print(f"  Sharpe Ratio: {perf.get('sharpe_ratio', 0):.2f}")
    
    print("\n" + "="*80)


def analyze_daily_performance(results: Dict):
    """Analyze daily performance patterns."""
    summaries = results.get('daily_summaries', [])
    
    if not summaries:
        print("\n⚠️ No daily summaries available")
        return
    
    print("\n" + "="*80)
    print("📅 DAILY PERFORMANCE ANALYSIS")
    print("="*80)
    
    # Convert to DataFrame
    df = pd.DataFrame(summaries)
    df['date'] = pd.to_datetime(df['date'])
    df['pnl'] = df['pnl'].astype(float)
    
    # Best and worst days
    best_day = df.loc[df['pnl'].idxmax()]
    worst_day = df.loc[df['pnl'].idxmin()]
    
    print("\n🏆 Best Day:")
    print(f"  Date: {best_day['date'].strftime('%Y-%m-%d')}")
    print(f"  P&L: ₹{best_day['pnl']:,.2f}")
    print(f"  Trades: {best_day.get('trades', 0)}")
    
    print("\n📉 Worst Day:")
    print(f"  Date: {worst_day['date'].strftime('%Y-%m-%d')}")
    print(f"  P&L: ₹{worst_day['pnl']:,.2f}")
    print(f"  Trades: {worst_day.get('trades', 0)}")
    
    # Streaks
    print("\n🔥 Streaks:")
    winning_streak, losing_streak = calculate_streaks(df['pnl'].tolist())
    print(f"  Longest Winning Streak: {winning_streak} days")
    print(f"  Longest Losing Streak: {losing_streak} days")
    
    # Monthly breakdown
    print("\n📆 Monthly Breakdown:")
    df['month'] = df['date'].dt.to_period('M')
    monthly = df.groupby('month').agg({
        'pnl': ['sum', 'count', 'mean'],
        'trades': 'sum'
    }).round(2)
    
    for month, row in monthly.iterrows():
        print(f"\n  {month}:")
        print(f"    Total P&L: ₹{row[('pnl', 'sum')]:,.2f}")
        print(f"    Trading Days: {int(row[('pnl', 'count')])}")
        print(f"    Avg P&L/Day: ₹{row[('pnl', 'mean')]:,.2f}")
        print(f"    Total Trades: {int(row[('trades', 'sum')])}")
    
    print("\n" + "="*80)


def calculate_streaks(pnl_list: List[float]) -> tuple:
    """Calculate longest winning and losing streaks."""
    max_win_streak = 0
    max_loss_streak = 0
    current_win = 0
    current_loss = 0
    
    for pnl in pnl_list:
        if pnl > 0:
            current_win += 1
            current_loss = 0
            max_win_streak = max(max_win_streak, current_win)
        elif pnl < 0:
            current_loss += 1
            current_win = 0
            max_loss_streak = max(max_loss_streak, current_loss)
        else:
            current_win = 0
            current_loss = 0
    
    return max_win_streak, max_loss_streak


def analyze_trades(results: Dict):
    """Analyze individual trades."""
    summaries = results.get('daily_summaries', [])
    
    all_trades = []
    for day in summaries:
        result = day.get('result', {})
        closed = result.get('closed_positions', [])
        for trade in closed:
            trade['date'] = day['date']
            all_trades.append(trade)
    
    if not all_trades:
        print("\n⚠️ No individual trades available")
        return
    
    print("\n" + "="*80)
    print("💼 TRADE ANALYSIS")
    print("="*80)
    
    # Convert to DataFrame
    df = pd.DataFrame(all_trades)
    
    print(f"\nTotal Trades: {len(df)}")
    
    # By symbol
    print("\n📊 Performance by Stock:")
    by_symbol = df.groupby('symbol').agg({
        'pnl': ['count', 'sum', 'mean'],
        'pnl_pct': 'mean'
    }).round(2)
    
    by_symbol.columns = ['Trades', 'Total P&L', 'Avg P&L', 'Avg %']
    by_symbol = by_symbol.sort_values('Total P&L', ascending=False)
    
    print(by_symbol.to_string())
    
    # Target/Stop analysis
    print("\n🎯 Target/Stop Analysis:")
    hit_target = df['hit_target'].sum() if 'hit_target' in df.columns else 0
    hit_stop = df['hit_stop'].sum() if 'hit_stop' in df.columns else 0
    neither = len(df) - hit_target - hit_stop
    
    print(f"  Target Hit: {hit_target} ({hit_target/len(df)*100:.1f}%)")
    print(f"  Stop Hit: {hit_stop} ({hit_stop/len(df)*100:.1f}%)")
    print(f"  Neither (EOD): {neither} ({neither/len(df)*100:.1f}%)")
    
    # P&L distribution
    print("\n💰 P&L Distribution:")
    print(f"  Winners: {(df['pnl'] > 0).sum()} ({(df['pnl'] > 0).sum()/len(df)*100:.1f}%)")
    print(f"  Losers: {(df['pnl'] < 0).sum()} ({(df['pnl'] < 0).sum()/len(df)*100:.1f}%)")
    print(f"  Breakeven: {(df['pnl'] == 0).sum()}")
    
    print("\n" + "="*80)


def plot_results(results: Dict):
    """Plot backtest results."""
    try:
        import matplotlib.pyplot as plt
        import matplotlib.dates as mdates
    except ImportError:
        print("\n⚠️ matplotlib not installed. Cannot plot.")
        print("Install with: pip install matplotlib")
        return
    
    summaries = results.get('daily_summaries', [])
    if not summaries:
        print("\n⚠️ No data to plot")
        return
    
    df = pd.DataFrame(summaries)
    df['date'] = pd.to_datetime(df['date'])
    df['capital'] = df['capital'].astype(float)
    df['pnl'] = df['pnl'].astype(float)
    
    # Create figure with subplots
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
    
    # Plot 1: Equity Curve
    ax1.plot(df['date'], df['capital'], linewidth=2, color='blue', label='Capital')
    ax1.axhline(
        y=results['config']['initial_capital'],
        color='gray',
        linestyle='--',
        alpha=0.5,
        label='Initial Capital'
    )
    ax1.set_title('Equity Curve', fontsize=16, fontweight='bold')
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Capital (₹)')
    ax1.grid(True, alpha=0.3)
    ax1.legend()
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    # Plot 2: Daily P&L
    colors = ['green' if x > 0 else 'red' for x in df['pnl']]
    ax2.bar(df['date'], df['pnl'], color=colors, alpha=0.6)
    ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
    ax2.set_title('Daily P&L', fontsize=16, fontweight='bold')
    ax2.set_xlabel('Date')
    ax2.set_ylabel('P&L (₹)')
    ax2.grid(True, alpha=0.3)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
    plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
    
    plt.tight_layout()
    
    # Save plot
    plot_filename = 'backtest_results_plot.png'
    plt.savefig(plot_filename, dpi=300, bbox_inches='tight')
    print(f"\n📊 Plot saved to: {plot_filename}")
    
    # Show plot
    plt.show()


def export_to_csv(results: Dict, filename: str):
    """Export results to CSV."""
    summaries = results.get('daily_summaries', [])
    
    if not summaries:
        print("\n⚠️ No data to export")
        return
    
    df = pd.DataFrame(summaries)
    
    # Flatten nested data
    df_export = pd.DataFrame({
        'date': df['date'],
        'capital': df['capital'],
        'pnl': df['pnl'],
        'trades': df['trades']
    })
    
    csv_filename = filename.replace('.json', '.csv')
    df_export.to_csv(csv_filename, index=False)
    print(f"\n💾 Results exported to: {csv_filename}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Analyze backtest results',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        'filename',
        type=str,
        help='Backtest results JSON file'
    )
    
    parser.add_argument(
        '--plot',
        action='store_true',
        help='Generate plots'
    )
    
    parser.add_argument(
        '--export',
        action='store_true',
        help='Export to CSV'
    )
    
    parser.add_argument(
        '--detailed',
        action='store_true',
        help='Show detailed trade analysis'
    )
    
    args = parser.parse_args()
    
    # Load results
    print(f"\n📂 Loading: {args.filename}")
    results = load_results(args.filename)
    
    # Print summary
    print_summary(results)
    
    # Daily analysis
    analyze_daily_performance(results)
    
    # Detailed trade analysis
    if args.detailed:
        analyze_trades(results)
    
    # Plot
    if args.plot:
        plot_results(results)
    
    # Export
    if args.export:
        export_to_csv(results, args.filename)
    
    print("\n✅ Analysis complete!\n")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print("\nUsage: python analyze_results.py <results_file.json> [--plot] [--export] [--detailed]")
        print("\nExample:")
        print("  python analyze_results.py backtest_2024-07-01_to_2024-10-01.json --plot --detailed")
        sys.exit(1)
    
    main()