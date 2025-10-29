"""
Event classes for discrete event-driven backtesting system.
"""

from datetime import datetime
from typing import Optional


class Event:
    """Base class for all events."""
    
    def __init__(self, timestamp: datetime, event_type: str):
        """
        Initialize an Event.
        
        Args:
            timestamp: Time when the event occurred
            event_type: Type of the event (MARKET, SIGNAL, ORDER, FILL)
        """
        self.timestamp = timestamp
        self.event_type = event_type
    
    def __lt__(self, other):
        """Compare events by timestamp for priority queue ordering."""
        return self.timestamp < other.timestamp
    
    def __repr__(self):
        return f"{self.__class__.__name__}(timestamp={self.timestamp}, type={self.event_type})"


class MarketEvent(Event):
    """Event representing new market data."""
    
    def __init__(self, timestamp: datetime, symbol: str, price: float, volume: Optional[int] = None):
        """
        Initialize a MarketEvent.
        
        Args:
            timestamp: Time of the market data
            symbol: Trading symbol
            price: Current price
            volume: Trading volume (optional)
        """
        super().__init__(timestamp, 'MARKET')
        self.symbol = symbol
        self.price = price
        self.volume = volume
    
    def __repr__(self):
        return (f"MarketEvent(timestamp={self.timestamp}, symbol={self.symbol}, "
                f"price={self.price}, volume={self.volume})")


class SignalEvent(Event):
    """Event representing a trading signal."""
    
    def __init__(self, timestamp: datetime, symbol: str, signal_type: str, strength: float = 1.0):
        """
        Initialize a SignalEvent.
        
        Args:
            timestamp: Time of the signal
            symbol: Trading symbol
            signal_type: Type of signal ('LONG', 'SHORT', 'EXIT')
            strength: Signal strength (0.0 to 1.0)
        """
        super().__init__(timestamp, 'SIGNAL')
        self.symbol = symbol
        self.signal_type = signal_type
        self.strength = strength
    
    def __repr__(self):
        return (f"SignalEvent(timestamp={self.timestamp}, symbol={self.symbol}, "
                f"signal_type={self.signal_type}, strength={self.strength})")


class OrderEvent(Event):
    """Event representing an order to be executed."""
    
    def __init__(self, timestamp: datetime, symbol: str, order_type: str, 
                 quantity: int, direction: str):
        """
        Initialize an OrderEvent.
        
        Args:
            timestamp: Time of the order
            symbol: Trading symbol
            order_type: Type of order ('MARKET', 'LIMIT')
            quantity: Number of shares to trade
            direction: 'BUY' or 'SELL'
        """
        super().__init__(timestamp, 'ORDER')
        self.symbol = symbol
        self.order_type = order_type
        self.quantity = quantity
        self.direction = direction
    
    def __repr__(self):
        return (f"OrderEvent(timestamp={self.timestamp}, symbol={self.symbol}, "
                f"order_type={self.order_type}, quantity={self.quantity}, "
                f"direction={self.direction})")


class FillEvent(Event):
    """Event representing a filled order."""
    
    def __init__(self, timestamp: datetime, symbol: str, exchange: str,
                 quantity: int, direction: str, fill_cost: float, commission: Optional[float] = None):
        """
        Initialize a FillEvent.
        
        Args:
            timestamp: Time of the fill
            symbol: Trading symbol
            exchange: Exchange where the order was filled
            quantity: Number of shares filled
            direction: 'BUY' or 'SELL'
            fill_cost: Total cost of the fill
            commission: Commission paid (optional)
        """
        super().__init__(timestamp, 'FILL')
        self.symbol = symbol
        self.exchange = exchange
        self.quantity = quantity
        self.direction = direction
        self.fill_cost = fill_cost
        self.commission = commission if commission is not None else 0.0
    
    def __repr__(self):
        return (f"FillEvent(timestamp={self.timestamp}, symbol={self.symbol}, "
                f"exchange={self.exchange}, quantity={self.quantity}, "
                f"direction={self.direction}, fill_cost={self.fill_cost}, "
                f"commission={self.commission})")
