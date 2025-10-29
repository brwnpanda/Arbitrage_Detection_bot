# Algorithmic Trading Strategy Backtester

A discrete event-based simulation engine in Python for backtesting quantitative trading strategies against historical market data.

## Features

- **Event-Driven Architecture**: Implements a discrete event simulation using time-stamped events
- **Priority Queue (Min-Heap)**: Efficiently manages chronological event processing
- **Momentum Strategy**: Custom momentum-based trading strategy implementation
- **Performance Analytics**: Comprehensive performance metrics including Sharpe ratio, returns, and drawdowns
- **Modular Design**: Easily extensible for adding new strategies and data sources

## Architecture

The backtester uses a discrete event-driven architecture with the following components:

### Core Components

1. **Event System** (`backtester/event.py`)
   - `Event`: Base class for all events with timestamp ordering
   - `MarketEvent`: New market data
   - `SignalEvent`: Trading signals (LONG/SHORT/EXIT)
   - `OrderEvent`: Orders to be executed
   - `FillEvent`: Filled orders with execution details

2. **EventQueue** (`backtester/event_queue.py`)
   - Priority queue implemented using Python's heapq (min-heap)
   - Maintains chronological order of events
   - O(log n) insertion and extraction

3. **DataHandler** (`backtester/data_handler.py`)
   - Manages historical market data
   - Generates market events
   - Provides historical data for strategy calculations

4. **Strategy** (`backtester/strategy.py`)
   - `Strategy`: Abstract base class for trading strategies
   - `MomentumStrategy`: Momentum-based trading strategy
   - Calculates signals based on price momentum over a lookback period

5. **Portfolio** (`backtester/portfolio.py`)
   - Tracks positions and cash
   - Converts signals to orders
   - Calculates performance metrics

6. **ExecutionHandler** (`backtester/execution_handler.py`)
   - Simulates order execution
   - Applies slippage and commission costs
   - Generates fill events

7. **Backtest** (`backtester/backtest.py`)
   - Main simulation engine
   - Coordinates all components
   - Processes events in chronological order

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic Example

```python
import pandas as pd
from datetime import datetime, timedelta
from backtester import Backtest, MomentumStrategy, DataHandler

# Prepare your market data
data = {
    'AAPL': pd.DataFrame({
        'timestamp': [datetime(2023, 1, i) for i in range(1, 100)],
        'price': [...],  # Your price data
        'volume': [...]  # Your volume data (optional)
    })
}

# Create data handler
data_handler = DataHandler(['AAPL'], data)

# Create strategy
strategy = MomentumStrategy(
    data_handler,
    lookback_period=20,
    momentum_threshold=0.02  # 2% threshold
)

# Create and run backtest
backtest = Backtest(
    symbols=['AAPL'],
    data=data,
    strategy=strategy,
    initial_capital=100000.0,
    commission_rate=0.001  # 0.1% commission
)

backtest.run(verbose=True)

# Get results
results = backtest.get_results()
performance = results['performance']

print(f"Total Return: {performance['total_return_pct']:.2f}%")
print(f"Sharpe Ratio: {performance['sharpe_ratio']:.4f}")
```

### Run Example

```bash
python example.py
```

This will run a backtest with sample data and display performance metrics.

## Momentum Strategy

The included momentum strategy:
- Calculates price momentum over a configurable lookback period
- Generates LONG signal when momentum exceeds positive threshold
- Generates SHORT signal when momentum exceeds negative threshold
- Generates EXIT signal when momentum reverses or weakens

**Strategy Parameters:**
- `lookback_period`: Number of periods to calculate momentum (default: 10)
- `momentum_threshold`: Minimum momentum for signal generation (default: 0.02 = 2%)

## Performance Metrics

The backtester calculates:
- **Total Return**: Overall portfolio return percentage
- **Sharpe Ratio**: Risk-adjusted return metric
- **Mean Return**: Average return per period
- **Standard Deviation**: Volatility of returns
- **Total Commission**: Sum of all trading costs

## Testing

Run the test suite:

```bash
python -m unittest tests.test_backtester -v
```

Tests cover:
- Event ordering and priority queue
- Data handler functionality
- Strategy signal generation
- Portfolio position management
- Full backtest execution

## Project Structure

```
Arbitrage_Detection_bot/
├── backtester/
│   ├── __init__.py
│   ├── event.py              # Event classes
│   ├── event_queue.py        # Priority queue implementation
│   ├── data_handler.py       # Historical data management
│   ├── strategy.py           # Strategy classes
│   ├── portfolio.py          # Portfolio management
│   ├── execution_handler.py  # Order execution
│   └── backtest.py           # Main backtesting engine
├── tests/
│   └── test_backtester.py    # Unit tests
├── example.py                # Example usage
├── requirements.txt          # Dependencies
└── README.md                 # This file
```

## Extending the Backtester

### Creating a Custom Strategy

```python
from backtester.strategy import Strategy

class MyStrategy(Strategy):
    def __init__(self, data_handler):
        super().__init__(data_handler)
        # Initialize strategy parameters
    
    def calculate_signals(self, event, event_queue):
        # Implement your strategy logic
        # Generate SignalEvent objects and add to event_queue
        pass
```

## Technical Details

### Event Processing Flow

1. DataHandler generates MarketEvents from historical data
2. Strategy processes MarketEvents and generates SignalEvents
3. Portfolio converts SignalEvents to OrderEvents
4. ExecutionHandler executes OrderEvents and generates FillEvents
5. Portfolio updates positions based on FillEvents

### Priority Queue Implementation

Uses Python's `heapq` module for efficient event ordering:
- O(log n) insertion via `heapq.heappush()`
- O(log n) extraction via `heapq.heappop()`
- Events are ordered by timestamp
- Ties broken by insertion order (FIFO)

## License

This is a personal project for educational and portfolio purposes.

## Author

Built as a demonstration of algorithmic trading concepts and event-driven simulation.