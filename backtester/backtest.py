"""
Main backtesting engine that coordinates all components.
"""

from typing import Dict
import pandas as pd
from backtester.event_queue import EventQueue
from backtester.data_handler import DataHandler
from backtester.strategy import Strategy
from backtester.portfolio import Portfolio
from backtester.execution_handler import ExecutionHandler
from backtester.event import MarketEvent, SignalEvent, OrderEvent, FillEvent


class Backtest:
    """Discrete event-based simulation engine for backtesting trading strategies."""
    
    def __init__(self, symbols: list, data: Dict[str, pd.DataFrame], 
                 strategy: Strategy, initial_capital: float = 100000.0,
                 commission_rate: float = 0.001):
        """
        Initialize the Backtest engine.
        
        Args:
            symbols: List of trading symbols
            data: Dictionary mapping symbols to DataFrames with historical data
            strategy: Trading strategy instance
            initial_capital: Starting capital
            commission_rate: Commission rate for trades
        """
        self.symbols = symbols
        self.event_queue = EventQueue()
        self.data_handler = DataHandler(symbols, data)
        self.strategy = strategy
        # Ensure strategy uses the same data_handler instance
        self.strategy.data_handler = self.data_handler
        self.portfolio = Portfolio(self.data_handler, initial_capital)
        self.execution_handler = ExecutionHandler(self.data_handler, commission_rate)
        
        self.events_processed = 0
        self.signals_generated = 0
        self.orders_executed = 0
        self.fills_processed = 0
    
    def _process_event(self, event):
        """
        Process a single event based on its type.
        
        Args:
            event: Event to process
        """
        if event.event_type == 'MARKET':
            # Update portfolio timeindex with market data
            self.portfolio.update_timeindex(event.timestamp)
            # Strategy calculates signals based on market data
            self.strategy.calculate_signals(event, self.event_queue)
            
        elif event.event_type == 'SIGNAL':
            self.signals_generated += 1
            # Portfolio generates orders from signals
            self.portfolio.update_signal(event, self.event_queue)
            
        elif event.event_type == 'ORDER':
            self.orders_executed += 1
            # Execution handler executes orders
            self.execution_handler.execute_order(event, self.event_queue)
            
        elif event.event_type == 'FILL':
            self.fills_processed += 1
            # Portfolio updates positions based on fills
            self.portfolio.update_fill(event)
    
    def run(self, verbose: bool = False):
        """
        Run the backtest simulation.
        
        Args:
            verbose: If True, print progress information
        """
        if verbose:
            print("Starting backtest simulation...")
            print(f"Symbols: {self.symbols}")
            print(f"Initial Capital: ${self.portfolio.initial_capital:,.2f}")
            print("-" * 60)
        
        # Main event loop
        while self.data_handler.has_more_data() or not self.event_queue.is_empty():
            # Add new market data events if available
            if self.data_handler.has_more_data():
                self.data_handler.update_data(self.event_queue)
            
            # Process next event in queue
            event = self.event_queue.get()
            if event is not None:
                self._process_event(event)
                self.events_processed += 1
                
                if verbose and self.events_processed % 100 == 0:
                    print(f"Processed {self.events_processed} events...")
        
        if verbose:
            print("-" * 60)
            print("Backtest completed!")
            print(f"Total events processed: {self.events_processed}")
            print(f"Signals generated: {self.signals_generated}")
            print(f"Orders executed: {self.orders_executed}")
            print(f"Fills processed: {self.fills_processed}")
    
    def get_results(self) -> Dict:
        """
        Get backtest results and performance metrics.
        
        Returns:
            Dictionary containing performance summary and statistics
        """
        performance = self.portfolio.get_performance_summary()
        
        results = {
            'performance': performance,
            'events_processed': self.events_processed,
            'signals_generated': self.signals_generated,
            'orders_executed': self.orders_executed,
            'fills_processed': self.fills_processed,
            'holdings_history': self.portfolio.get_holdings()
        }
        
        return results
    
    def plot_results(self):
        """
        Plot equity curve and other performance metrics.
        
        Note: Requires matplotlib. This is a simple visualization.
        """
        try:
            import matplotlib.pyplot as plt
            import numpy as np
            
            holdings = self.portfolio.get_holdings()
            if not holdings:
                print("No data to plot")
                return
            
            timestamps = [h['timestamp'] for h in holdings]
            equity = [h['total'] for h in holdings]
            
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8))
            
            # Equity curve
            ax1.plot(timestamps, equity, label='Portfolio Value', linewidth=2)
            ax1.axhline(y=self.portfolio.initial_capital, color='r', linestyle='--', 
                       label='Initial Capital')
            ax1.set_xlabel('Time')
            ax1.set_ylabel('Portfolio Value ($)')
            ax1.set_title('Equity Curve')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            
            # Returns
            returns = [(equity[i] - equity[i-1]) / equity[i-1] * 100 
                      for i in range(1, len(equity))]
            ax2.bar(timestamps[1:], returns, alpha=0.6, label='Returns (%)')
            ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
            ax2.set_xlabel('Time')
            ax2.set_ylabel('Returns (%)')
            ax2.set_title('Period Returns')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
            
            plt.tight_layout()
            plt.savefig('/tmp/backtest_results.png', dpi=150, bbox_inches='tight')
            print("Results plotted and saved to /tmp/backtest_results.png")
            plt.close()
            
        except ImportError:
            print("matplotlib not installed. Install it to enable plotting: pip install matplotlib")
        except Exception as e:
            print(f"Error plotting results: {e}")
    
    def reset(self):
        """Reset the backtest to initial state."""
        self.event_queue.clear()
        self.data_handler.reset()
        self.portfolio.reset()
        self.strategy.reset()
        self.events_processed = 0
        self.signals_generated = 0
        self.orders_executed = 0
        self.fills_processed = 0
