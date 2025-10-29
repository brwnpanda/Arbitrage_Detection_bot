"""
Trading strategy classes.
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional
import pandas as pd
from backtester.event import MarketEvent, SignalEvent
from backtester.event_queue import EventQueue
from backtester.data_handler import DataHandler


class Strategy(ABC):
    """Abstract base class for trading strategies."""
    
    def __init__(self, data_handler: DataHandler):
        """
        Initialize the Strategy.
        
        Args:
            data_handler: DataHandler instance for accessing market data
        """
        self.data_handler = data_handler
    
    @abstractmethod
    def calculate_signals(self, event: MarketEvent, event_queue: EventQueue):
        """
        Calculate trading signals based on market events.
        
        Args:
            event: Market event to process
            event_queue: EventQueue to add signal events to
        """
        raise NotImplementedError("Must implement calculate_signals()")


class MomentumStrategy(Strategy):
    """Momentum-based trading strategy."""
    
    def __init__(self, data_handler: DataHandler, lookback_period: int = 10, 
                 momentum_threshold: float = 0.02):
        """
        Initialize the MomentumStrategy.
        
        Args:
            data_handler: DataHandler instance for accessing market data
            lookback_period: Number of periods to calculate momentum
            momentum_threshold: Minimum momentum for generating signals (e.g., 0.02 = 2%)
        """
        super().__init__(data_handler)
        self.lookback_period = lookback_period
        self.momentum_threshold = momentum_threshold
        self.positions = {}  # Track current positions
    
    def calculate_momentum(self, symbol: str) -> Optional[float]:
        """
        Calculate momentum for a symbol.
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Momentum value (percentage change) or None if insufficient data
        """
        # Get historical data including the current bar
        historical_data = self.data_handler.get_historical_data(symbol, self.lookback_period)
        
        if historical_data is None or len(historical_data) < self.lookback_period:
            return None
        
        prices = historical_data['price'].values
        if len(prices) < 2:
            return None
        
        # Calculate momentum as percentage change over lookback period
        # Compare current price (last) to price lookback_period ago (first)
        momentum = (prices[-1] - prices[0]) / prices[0]
        return momentum
    
    def calculate_signals(self, event: MarketEvent, event_queue: EventQueue):
        """
        Calculate momentum-based trading signals.
        
        Strategy logic:
        - Generate LONG signal if momentum > threshold and no current position
        - Generate SHORT signal if momentum < -threshold and no current position
        - Generate EXIT signal if momentum reverses
        
        Args:
            event: Market event to process
            event_queue: EventQueue to add signal events to
        """
        symbol = event.symbol
        momentum = self.calculate_momentum(symbol)
        
        if momentum is None:
            return  # Not enough data yet
        
        current_position = self.positions.get(symbol, 0)
        
        # Generate signals based on momentum
        if momentum > self.momentum_threshold and current_position <= 0:
            # Strong positive momentum - go long
            signal = SignalEvent(
                timestamp=event.timestamp,
                symbol=symbol,
                signal_type='LONG',
                strength=min(abs(momentum), 1.0)
            )
            event_queue.put(signal)
            self.positions[symbol] = 1
        
        elif momentum < -self.momentum_threshold and current_position >= 0:
            # Strong negative momentum - go short
            signal = SignalEvent(
                timestamp=event.timestamp,
                symbol=symbol,
                signal_type='SHORT',
                strength=min(abs(momentum), 1.0)
            )
            event_queue.put(signal)
            self.positions[symbol] = -1
        
        elif abs(momentum) < self.momentum_threshold / 2 and current_position != 0:
            # Momentum weakening - exit position
            signal = SignalEvent(
                timestamp=event.timestamp,
                symbol=symbol,
                signal_type='EXIT',
                strength=1.0
            )
            event_queue.put(signal)
            self.positions[symbol] = 0
    
    def reset(self):
        """Reset the strategy state."""
        self.positions = {}
