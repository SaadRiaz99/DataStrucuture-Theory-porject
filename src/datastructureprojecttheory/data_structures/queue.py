"""Queue data structure for clipboard history."""

from __future__ import annotations

from collections import deque
from typing import Generic, Iterator, TypeVar

T = TypeVar("T")


class Queue(Generic[T]):
    """A FIFO queue implemented with collections.deque.

    Used by the editor to keep a bounded clipboard history.
    """

    def __init__(self, max_size: int | None = None) -> None:
        if max_size is not None and max_size < 1:
            raise ValueError("max_size must be >= 1")
        self._items: deque[T] = deque()
        self._max_size = max_size

    def enqueue(self, item: T) -> T | None:
        """Add an item to the rear of the queue.

        If the queue is full, the oldest item is dropped and returned.
        """
        dropped: T | None = None
        if self._max_size is not None and len(self._items) >= self._max_size:
            dropped = self._items.popleft()
        self._items.append(item)
        return dropped

    def dequeue(self) -> T:
        """Remove and return the front item.

        Raises:
            IndexError: If the queue is empty.
        """
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        return self._items.popleft()

    def front(self) -> T:
        """Return the front item without removing it."""
        if self.is_empty():
            raise IndexError("front from empty queue")
        return self._items[0]

    def rear(self) -> T:
        """Return the rear item without removing it."""
        if self.is_empty():
            raise IndexError("rear from empty queue")
        return self._items[-1]

    def is_empty(self) -> bool:
        return len(self._items) == 0

    def size(self) -> int:
        return len(self._items)

    def clear(self) -> None:
        self._items.clear()

    def items(self) -> list[T]:
        return list(self._items)

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[T]:
        return iter(self._items)

    def __repr__(self) -> str:
        return f"Queue({self.items()!r}, max_size={self._max_size!r})"
