"""
Execution handler for simulating order execution.
"""

from datetime import datetime
from backtester.event import OrderEvent, FillEvent
from backtester.event_queue import EventQueue
from backtester.data_handler import DataHandler


class ExecutionHandler:
    """Simulates order execution with realistic fills and commission."""
    
    def __init__(self, data_handler: DataHandler, commission_rate: float = 0.001):
        """
        Initialize the ExecutionHandler.
        
        Args:
            data_handler: DataHandler instance for accessing market data
            commission_rate: Commission rate as a percentage (e.g., 0.001 = 0.1%)
        """
        self.data_handler = data_handler
        self.commission_rate = commission_rate
    
    def execute_order(self, order_event: OrderEvent, event_queue: EventQueue):
        """
        Simulate order execution and generate fill events.
        
        Args:
            order_event: Order event to execute
            event_queue: EventQueue to add fill events to
        """
        symbol = order_event.symbol
        quantity = order_event.quantity
        direction = order_event.direction
        
        # Get current market price
        latest_data = self.data_handler.get_latest_data(symbol)
        if latest_data is None:
            return  # Cannot execute without price data
        
        fill_price = latest_data['price']
        
        # Add slippage for market orders (simple model: 0.1% slippage)
        if order_event.order_type == 'MARKET':
            slippage = 0.001
            if direction == 'BUY':
                fill_price *= (1 + slippage)
            else:  # SELL
                fill_price *= (1 - slippage)
        
        # Calculate fill cost
        fill_cost = fill_price * quantity
        
        # Calculate commission
        commission = fill_cost * self.commission_rate
        
        # Create fill event
        fill_event = FillEvent(
            timestamp=order_event.timestamp,
            symbol=symbol,
            exchange='SIMULATED',
            quantity=quantity,
            direction=direction,
            fill_cost=fill_cost,
            commission=commission
        )
        
        event_queue.put(fill_event)
