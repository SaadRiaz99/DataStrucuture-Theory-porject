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
    """

    def __init__(self) -> None:
        self.head: Node[T] | None = None
        self.tail: Node[T] | None = None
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
        return node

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
        node.prev = None
        node.next = None
        self._size -= 1
        return node.value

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
        return f"DoublyLinkedList({self.to_list()!r})"
