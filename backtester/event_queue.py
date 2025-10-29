"""
Priority queue implementation for managing timestamped events.
"""

import heapq
from typing import Optional
from backtester.event import Event


class EventQueue:
    """Priority queue (min-heap) for managing time-stamped events."""
    
    def __init__(self):
        """Initialize an empty EventQueue."""
        self._queue = []
        self._counter = 0  # Used to break ties in timestamp comparisons
    
    def put(self, event: Event):
        """
        Add an event to the queue.
        
        Args:
            event: Event to add to the queue
        """
        # Use counter to maintain FIFO order for events with the same timestamp
        heapq.heappush(self._queue, (event.timestamp, self._counter, event))
        self._counter += 1
    
    def get(self) -> Optional[Event]:
        """
        Remove and return the next event from the queue.
        
        Returns:
            The next event in chronological order, or None if queue is empty
        """
        if self.is_empty():
            return None
        _, _, event = heapq.heappop(self._queue)
        return event
    
    def peek(self) -> Optional[Event]:
        """
        View the next event without removing it.
        
        Returns:
            The next event in chronological order, or None if queue is empty
        """
        if self.is_empty():
            return None
        return self._queue[0][2]
    
    def is_empty(self) -> bool:
        """
        Check if the queue is empty.
        
        Returns:
            True if the queue is empty, False otherwise
        """
        return len(self._queue) == 0
    
    def size(self) -> int:
        """
        Get the number of events in the queue.
        
        Returns:
            Number of events in the queue
        """
        return len(self._queue)
    
    def clear(self):
        """Remove all events from the queue."""
        self._queue.clear()
        self._counter = 0
    
    def __repr__(self):
        return f"EventQueue(size={self.size()})"
