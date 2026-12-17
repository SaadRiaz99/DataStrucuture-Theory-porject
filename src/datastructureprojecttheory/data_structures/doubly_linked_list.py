"""Doubly linked list for navigating between document states."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, Iterator, Optional, TypeVar

T = TypeVar("T")


@dataclass
class Node(Generic[T]):
    value: T
    prev: Optional["Node[T]"] = None
    next: Optional["Node[T]"] = None


class DoublyLinkedList(Generic[T]):
    """A doubly linked list supporting forward/backward traversal.

    The editor uses this to navigate between saved document snapshots.
    It also supports cursor-based navigation (current node) so the UI can
    move to previous/next snapshots like a browser history.
    """

    def __init__(self) -> None:
        self.head: Node[T] | None = None
        self.tail: Node[T] | None = None
        self.current: Node[T] | None = None
        self._size = 0

    def append(self, value: T) -> Node[T]:
        """Append a value to the end of the list and return its node."""
        node = Node(value)
        if self.tail is None:
            self.head = self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self._size += 1
        self.current = node
        return node

    def prepend(self, value: T) -> Node[T]:
        """Insert a value at the beginning of the list."""
        node = Node(value)
        if self.head is None:
            self.head = self.tail = node
        else:
            node.next = self.head
            self.head.prev = node
            self.head = node
        self._size += 1
        if self.current is None:
            self.current = node
        return node

    def insert_after(self, node: Node[T], value: T) -> Node[T]:
        """Insert a value after a known node."""
        new_node = Node(value, prev=node, next=node.next)
        if node.next is not None:
            node.next.prev = new_node
        else:
            self.tail = new_node
        node.next = new_node
        self._size += 1
        return new_node

    def remove(self, node: Node[T]) -> T:
        """Remove a known node from the list and return its value."""
        if node.prev is not None:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next is not None:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        if self.current is node:
            self.current = node.next or node.prev
        node.prev = None
        node.next = None
        self._size -= 1
        return node.value

    def move_next(self) -> T | None:
        """Move cursor to next node and return its value."""
        if self.current is None or self.current.next is None:
            return None
        self.current = self.current.next
        return self.current.value

    def move_prev(self) -> T | None:
        """Move cursor to previous node and return its value."""
        if self.current is None or self.current.prev is None:
            return None
        self.current = self.current.prev
        return self.current.value

    def move_to_head(self) -> T | None:
        if self.head is None:
            return None
        self.current = self.head
        return self.current.value

    def move_to_tail(self) -> T | None:
        if self.tail is None:
            return None
        self.current = self.tail
        return self.current.value

    def current_value(self) -> T | None:
        return None if self.current is None else self.current.value

    def has_next(self) -> bool:
        return self.current is not None and self.current.next is not None

    def has_prev(self) -> bool:
        return self.current is not None and self.current.prev is not None

    def index_of_current(self) -> int:
        """Return 0-based index of current node, or -1 if empty."""
        idx = 0
        node = self.head
        while node is not None:
            if node is self.current:
                return idx
            node = node.next
            idx += 1
        return -1

    def truncate_after_current(self) -> None:
        """Drop all nodes after the current node (used for timeline branching)."""
        if self.current is None:
            self.clear()
            return
        node = self.current.next
        self.current.next = None
        self.tail = self.current
        while node is not None:
            nxt = node.next
            node.prev = None
            node.next = None
            self._size -= 1
            node = nxt

    def clear(self) -> None:
        self.head = self.tail = self.current = None
        self._size = 0

    def forward(self, start: Node[T] | None = None) -> Iterator[T]:
        """Iterate values from start (or head) to tail."""
        current = start if start is not None else self.head
        while current is not None:
            yield current.value
            current = current.next

    def backward(self, start: Node[T] | None = None) -> Iterator[T]:
        """Iterate values from start (or tail) to head."""
        current = start if start is not None else self.tail
        while current is not None:
            yield current.value
            current = current.prev

    def to_list(self) -> list[T]:
        return list(self.forward())

    def is_empty(self) -> bool:
        return self._size == 0

    def __len__(self) -> int:
        return self._size

    def __repr__(self) -> str:
        return f"DoublyLinkedList({self.to_list()!r}, current_index={self.index_of_current()})"
