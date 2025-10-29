"""
Data handler for managing historical market data.
"""

import pandas as pd
from datetime import datetime
from typing import Dict, List, Optional
from backtester.event import MarketEvent
from backtester.event_queue import EventQueue


class DataHandler:
    """Handles historical market data and generates market events."""
    
    def __init__(self, symbols: List[str], data: Dict[str, pd.DataFrame]):
        """
        Initialize the DataHandler.
        
        Args:
            symbols: List of trading symbols
            data: Dictionary mapping symbols to DataFrames with columns:
                  ['timestamp', 'price', 'volume'] (volume optional)
        """
        self.symbols = symbols
        self.data = data
        self.current_index = {symbol: 0 for symbol in symbols}
        self.latest_data = {symbol: None for symbol in symbols}
        
        # Validate data
        for symbol in symbols:
            if symbol not in data:
                raise ValueError(f"No data provided for symbol: {symbol}")
            df = data[symbol]
            if 'timestamp' not in df.columns or 'price' not in df.columns:
                raise ValueError(f"Data for {symbol} must have 'timestamp' and 'price' columns")
            # Sort by timestamp
            self.data[symbol] = df.sort_values('timestamp').reset_index(drop=True)
    
    def get_latest_data(self, symbol: str) -> Optional[pd.Series]:
        """
        Get the most recent data for a symbol.
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Series with latest data or None if no data available
        """
        return self.latest_data.get(symbol)
    
    def get_historical_data(self, symbol: str, lookback: int = 10) -> Optional[pd.DataFrame]:
        """
        Get historical data for a symbol.
        
        Args:
            symbol: Trading symbol
            lookback: Number of periods to look back
            
        Returns:
            DataFrame with historical data or None if insufficient data
        """
        # current_index points to the NEXT bar to process, so current bar is at current_index - 1
        current_idx = self.current_index[symbol]
        if current_idx < lookback:
            return None
        # Get data from (current_idx - lookback) to current_idx (exclusive), which gives us lookback bars
        start_idx = current_idx - lookback
        return self.data[symbol].iloc[start_idx:current_idx]
    
    def update_data(self, event_queue: EventQueue):
        """
        Generate market events for the next time step.
        
        Args:
            event_queue: EventQueue to add market events to
        """
        # Find the earliest next timestamp across all symbols
        next_timestamps = []
        for symbol in self.symbols:
            idx = self.current_index[symbol]
            if idx < len(self.data[symbol]):
                next_timestamps.append(self.data[symbol].iloc[idx]['timestamp'])
        
        if not next_timestamps:
            return  # No more data
        
        next_time = min(next_timestamps)
        
        # Generate market events for all symbols at this timestamp
        for symbol in self.symbols:
            idx = self.current_index[symbol]
            if idx < len(self.data[symbol]):
                row = self.data[symbol].iloc[idx]
                if row['timestamp'] == next_time:
                    volume = row['volume'] if 'volume' in row else None
                    event = MarketEvent(
                        timestamp=row['timestamp'],
                        symbol=symbol,
                        price=row['price'],
                        volume=volume
                    )
                    event_queue.put(event)
                    self.latest_data[symbol] = row
                    self.current_index[symbol] += 1
    
    def has_more_data(self) -> bool:
        """
        Check if there is more data to process.
        
        Returns:
            True if any symbol has more data, False otherwise
        """
        for symbol in self.symbols:
            if self.current_index[symbol] < len(self.data[symbol]):
                return True
        return False
    
    def reset(self):
        """Reset the data handler to the beginning."""
        self.current_index = {symbol: 0 for symbol in self.symbols}
        self.latest_data = {symbol: None for symbol in self.symbols}
