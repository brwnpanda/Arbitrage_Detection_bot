"""
Backtester - A discrete event-based simulation engine for backtesting trading strategies.
"""

from backtester.event import Event, MarketEvent, SignalEvent, OrderEvent, FillEvent
from backtester.event_queue import EventQueue
from backtester.data_handler import DataHandler
from backtester.strategy import Strategy, MomentumStrategy
from backtester.portfolio import Portfolio
from backtester.execution_handler import ExecutionHandler
from backtester.backtest import Backtest

__all__ = [
    'Event', 'MarketEvent', 'SignalEvent', 'OrderEvent', 'FillEvent',
    'EventQueue',
    'DataHandler',
    'Strategy', 'MomentumStrategy',
    'Portfolio',
    'ExecutionHandler',
    'Backtest'
]
