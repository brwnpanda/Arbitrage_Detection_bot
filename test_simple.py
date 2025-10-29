"""
Simple test of the backtesting engine.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from backtester import Backtest, MomentumStrategy, DataHandler


# Generate sample data with stronger trends
np.random.seed(42)
symbols = ['AAPL']
num_days = 100
start_date = datetime(2023, 1, 1)
dates = [start_date + timedelta(days=i) for i in range(num_days)]

returns = np.random.normal(0.001, 0.02, num_days)
prices = [100.0]
for ret in returns[1:]:
    prices.append(prices[-1] * (1 + ret))

data = {
    'AAPL': pd.DataFrame({
        'timestamp': dates,
        'price': prices,
        'volume': np.random.randint(100000, 1000000, num_days)
    })
}

# Create data handler
data_handler = DataHandler(symbols, data)

# Create momentum strategy
strategy = MomentumStrategy(
    data_handler, 
    lookback_period=10,
    momentum_threshold=0.01
)

# Create backtest engine
backtest = Backtest(
    symbols=symbols,
    data=data,
    strategy=strategy,
    initial_capital=100000.0,
    commission_rate=0.001
)

# Run backtest
print("Running simple backtest...")
backtest.run(verbose=True)

# Get results
results = backtest.get_results()
performance = results['performance']

print("\n" + "="*60)
print("RESULTS")
print("="*60)
print(f"Initial Capital:   ${performance['initial_capital']:,.2f}")
print(f"Final Capital:     ${performance['final_capital']:,.2f}")
print(f"Total Return:      {performance['total_return_pct']:.2f}%")
print(f"Signals Generated: {results['signals_generated']}")
print(f"Orders Executed:   {results['orders_executed']}")
print(f"Fills Processed:   {results['fills_processed']}")
print("="*60)
