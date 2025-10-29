"""
Example usage of the backtesting engine with momentum strategy.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from backtester import Backtest, MomentumStrategy, DataHandler


def generate_sample_data(symbol: str, num_days: int = 252) -> pd.DataFrame:
    """
    Generate sample market data for testing.
    
    Args:
        symbol: Trading symbol
        num_days: Number of trading days to generate
        
    Returns:
        DataFrame with timestamp, price, and volume columns
    """
    # Generate random walk price data
    np.random.seed(42)
    
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(num_days)]
    
    # Random walk with drift
    returns = np.random.normal(0.001, 0.02, num_days)
    prices = [100.0]  # Starting price
    for ret in returns[1:]:
        prices.append(prices[-1] * (1 + ret))
    
    volumes = np.random.randint(100000, 1000000, num_days)
    
    data = pd.DataFrame({
        'timestamp': dates,
        'price': prices,
        'volume': volumes
    })
    
    return data


def main():
    """Run example backtest with momentum strategy."""
    
    print("=" * 70)
    print("Algorithmic Trading Strategy Backtester")
    print("Discrete Event-Based Simulation Engine")
    print("=" * 70)
    print()
    
    # Generate sample data for multiple symbols
    symbols = ['AAPL', 'GOOGL']
    print(f"Generating sample data for symbols: {symbols}")
    
    data = {}
    for symbol in symbols:
        data[symbol] = generate_sample_data(symbol, num_days=252)
        print(f"  {symbol}: {len(data[symbol])} data points")
    
    print()
    
    # Create data handler
    data_handler = DataHandler(symbols, data)
    
    # Create momentum strategy
    lookback_period = 20
    momentum_threshold = 0.01  # 1% threshold (more sensitive)
    strategy = MomentumStrategy(
        data_handler, 
        lookback_period=lookback_period,
        momentum_threshold=momentum_threshold
    )
    
    print(f"Strategy: Momentum-based")
    print(f"  Lookback Period: {lookback_period} days")
    print(f"  Momentum Threshold: {momentum_threshold * 100}%")
    print()
    
    # Create backtest engine
    initial_capital = 100000.0
    commission_rate = 0.001  # 0.1%
    
    backtest = Backtest(
        symbols=symbols,
        data=data,
        strategy=strategy,
        initial_capital=initial_capital,
        commission_rate=commission_rate
    )
    
    # Run backtest
    backtest.run(verbose=True)
    print()
    
    # Get and display results
    results = backtest.get_results()
    performance = results['performance']
    
    print("=" * 70)
    print("BACKTEST RESULTS")
    print("=" * 70)
    print()
    print("Performance Summary:")
    print(f"  Initial Capital:     ${performance['initial_capital']:,.2f}")
    print(f"  Final Capital:       ${performance['final_capital']:,.2f}")
    print(f"  Total Return:        {performance['total_return_pct']:,.2f}%")
    print(f"  Total Commission:    ${performance['total_commission']:,.2f}")
    print(f"  Number of Periods:   {performance['num_periods']}")
    print()
    print("Risk Metrics:")
    print(f"  Mean Return:         {performance['mean_return'] * 100:.4f}%")
    print(f"  Std Deviation:       {performance['std_return'] * 100:.4f}%")
    print(f"  Sharpe Ratio:        {performance['sharpe_ratio']:.4f}")
    print()
    print("Event Statistics:")
    print(f"  Events Processed:    {results['events_processed']}")
    print(f"  Signals Generated:   {results['signals_generated']}")
    print(f"  Orders Executed:     {results['orders_executed']}")
    print(f"  Fills Processed:     {results['fills_processed']}")
    print()
    print("=" * 70)
    
    # Optionally plot results
    try:
        backtest.plot_results()
    except Exception as e:
        print(f"Note: Could not generate plot: {e}")
    
    return backtest, results


if __name__ == '__main__':
    backtest, results = main()
