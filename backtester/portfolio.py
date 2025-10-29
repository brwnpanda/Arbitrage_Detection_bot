"""
Portfolio management for tracking positions and performance.
"""

from datetime import datetime
from typing import Dict, List
from backtester.event import FillEvent, OrderEvent, SignalEvent
from backtester.event_queue import EventQueue
from backtester.data_handler import DataHandler


class Portfolio:
    """Manages portfolio positions and generates orders from signals."""
    
    def __init__(self, data_handler: DataHandler, initial_capital: float = 100000.0):
        """
        Initialize the Portfolio.
        
        Args:
            data_handler: DataHandler instance for accessing market data
            initial_capital: Starting capital
        """
        self.data_handler = data_handler
        self.initial_capital = initial_capital
        self.current_capital = initial_capital
        self.positions = {}  # symbol -> quantity
        self.all_holdings = []  # Historical holdings
        self.all_positions = []  # Historical positions
        self.current_holdings = {'cash': initial_capital, 'commission': 0.0, 'total': initial_capital}
    
    def update_timeindex(self, timestamp: datetime):
        """
        Update holdings at each timestamp.
        
        Args:
            timestamp: Current timestamp
        """
        holdings = {'timestamp': timestamp, 'cash': self.current_holdings['cash'], 
                   'commission': self.current_holdings['commission']}
        
        # Calculate value of all positions
        total_value = self.current_holdings['cash']
        for symbol, quantity in self.positions.items():
            if quantity != 0:
                latest_data = self.data_handler.get_latest_data(symbol)
                if latest_data is not None:
                    market_value = quantity * latest_data['price']
                    holdings[symbol] = market_value
                    total_value += market_value
                else:
                    holdings[symbol] = 0
        
        holdings['total'] = total_value
        self.all_holdings.append(holdings)
    
    def update_signal(self, signal_event: SignalEvent, event_queue: EventQueue):
        """
        Generate orders from signals.
        
        Args:
            signal_event: Signal event to process
            event_queue: EventQueue to add order events to
        """
        symbol = signal_event.symbol
        signal_type = signal_event.signal_type
        strength = signal_event.strength
        
        # Get current price
        latest_data = self.data_handler.get_latest_data(symbol)
        if latest_data is None:
            return
        
        current_price = latest_data['price']
        current_position = self.positions.get(symbol, 0)
        
        # Calculate order quantity based on signal and available capital
        # Use a fixed percentage of capital for each position
        position_size = (self.current_capital * 0.1) / current_price  # 10% of capital
        position_size = int(position_size * strength)  # Scale by signal strength
        
        order = None
        
        if signal_type == 'LONG' and current_position <= 0:
            # Buy signal
            if current_position < 0:
                # First close short position
                quantity = abs(current_position)
                order = OrderEvent(signal_event.timestamp, symbol, 'MARKET', quantity, 'BUY')
                event_queue.put(order)
            # Then open long position
            if position_size > 0:
                order = OrderEvent(signal_event.timestamp, symbol, 'MARKET', position_size, 'BUY')
                event_queue.put(order)
        
        elif signal_type == 'SHORT' and current_position >= 0:
            # Sell signal
            if current_position > 0:
                # First close long position
                quantity = current_position
                order = OrderEvent(signal_event.timestamp, symbol, 'MARKET', quantity, 'SELL')
                event_queue.put(order)
            # Then open short position
            if position_size > 0:
                order = OrderEvent(signal_event.timestamp, symbol, 'MARKET', position_size, 'SELL')
                event_queue.put(order)
        
        elif signal_type == 'EXIT' and current_position != 0:
            # Exit position
            quantity = abs(current_position)
            direction = 'SELL' if current_position > 0 else 'BUY'
            order = OrderEvent(signal_event.timestamp, symbol, 'MARKET', quantity, direction)
            event_queue.put(order)
    
    def update_fill(self, fill_event: FillEvent):
        """
        Update portfolio based on filled orders.
        
        Args:
            fill_event: Fill event to process
        """
        symbol = fill_event.symbol
        quantity = fill_event.quantity
        direction = fill_event.direction
        fill_cost = fill_event.fill_cost
        commission = fill_event.commission
        
        # Update positions
        if symbol not in self.positions:
            self.positions[symbol] = 0
        
        if direction == 'BUY':
            self.positions[symbol] += quantity
            self.current_holdings['cash'] -= (fill_cost + commission)
        else:  # SELL
            self.positions[symbol] -= quantity
            self.current_holdings['cash'] += (fill_cost - commission)
        
        self.current_holdings['commission'] += commission
    
    def get_holdings(self) -> List[Dict]:
        """
        Get historical holdings.
        
        Returns:
            List of holdings dictionaries
        """
        return self.all_holdings
    
    def get_performance_summary(self) -> Dict:
        """
        Calculate performance metrics.
        
        Returns:
            Dictionary with performance statistics
        """
        if not self.all_holdings:
            return {}
        
        # Calculate returns
        equity_curve = [h['total'] for h in self.all_holdings]
        returns = [(equity_curve[i] - equity_curve[i-1]) / equity_curve[i-1] 
                   for i in range(1, len(equity_curve))]
        
        total_return = (equity_curve[-1] - self.initial_capital) / self.initial_capital
        
        # Calculate basic statistics
        import numpy as np
        returns_array = np.array(returns) if returns else np.array([0])
        
        summary = {
            'initial_capital': self.initial_capital,
            'final_capital': equity_curve[-1] if equity_curve else self.initial_capital,
            'total_return': total_return,
            'total_return_pct': total_return * 100,
            'total_commission': self.current_holdings['commission'],
            'num_periods': len(equity_curve),
            'mean_return': float(np.mean(returns_array)),
            'std_return': float(np.std(returns_array)),
            'sharpe_ratio': float(np.mean(returns_array) / np.std(returns_array)) if np.std(returns_array) > 0 else 0.0
        }
        
        return summary
    
    def reset(self):
        """Reset the portfolio to initial state."""
        self.current_capital = self.initial_capital
        self.positions = {}
        self.all_holdings = []
        self.all_positions = []
        self.current_holdings = {'cash': self.initial_capital, 'commission': 0.0, 'total': self.initial_capital}
