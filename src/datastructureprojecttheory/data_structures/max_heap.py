"""Max heap for ranking top-k items (used for word ranking / suggestions)."""

from __future__ import annotations

from typing import Generic, Iterable, TypeVar

T = TypeVar("T")


class MaxHeap(Generic[T]):
    """A simple max-heap implemented with a list.

    Items are stored as tuples (priority, tie_breaker, value) so callers can
    control ordering. Higher priority is popped first.
    """

    def __init__(self) -> None:
        self._data: list[tuple[int, str, T]] = []

    def push(self, priority: int, value: T, tie_breaker: str = "") -> None:
        """Insert an item with the given priority."""
        # Negate tie_breaker effect by using it as-is but we want desc priority,
        # asc tie_breaker. We'll handle in comparison by storing tie_breaker.
        self._data.append((priority, tie_breaker, value))
        self._sift_up(len(self._data) - 1)

    def pop(self) -> T:
        """Remove and return the highest-priority item."""
        if not self._data:
            raise IndexError("pop from empty heap")
        self._swap(0, len(self._data) - 1)
        _prio, _tie, value = self._data.pop()
        if self._data:
            self._sift_down(0)
        return value

    def peek(self) -> T:
        if not self._data:
            raise IndexError("peek from empty heap")
        return self._data[0][2]

    def _higher(self, a: tuple[int, str, T], b: tuple[int, str, T]) -> bool:
        # Higher priority first; for ties, lexicographically smaller tie_breaker first.
        if a[0] != b[0]:
            return a[0] > b[0]
        return a[1] < b[1]

    def _sift_up(self, idx: int) -> None:
        while idx > 0:
            parent = (idx - 1) // 2
            if self._higher(self._data[idx], self._data[parent]):
                self._swap(idx, parent)
                idx = parent
            else:
                break

    def _sift_down(self, idx: int) -> None:
        n = len(self._data)
        while True:
            left = 2 * idx + 1
            right = 2 * idx + 2
            best = idx
            if left < n and self._higher(self._data[left], self._data[best]):
                best = left
            if right < n and self._higher(self._data[right], self._data[best]):
                best = right
            if best == idx:
                break
            self._swap(idx, best)
            idx = best

    def _swap(self, i: int, j: int) -> None:
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def __len__(self) -> int:
        return len(self._data)

    def is_empty(self) -> bool:
        return len(self._data) == 0

    def items(self) -> list[T]:
        # Return values in heap order (not sorted); useful for debug.
        return [v for _, _, v in self._data]

    @classmethod
    def from_counts(cls, counts: dict[str, int]) -> "MaxHeap[str]":
        heap: MaxHeap[str] = cls()
        for key, prio in counts.items():
            heap.push(prio, key, tie_breaker=key)
        return heap

    def top_k(self, k: int) -> list[T]:
        """Return top k items by priority without permanently destroying original? 
        We pop from a copy to preserve heap.
        """
        if k <= 0:
            return []
        # copy
        clone: MaxHeap[T] = MaxHeap()
        clone._data = list(self._data)
        result: list[T] = []
        for _ in range(min(k, len(clone))):
            result.append(clone.pop())
        return result
