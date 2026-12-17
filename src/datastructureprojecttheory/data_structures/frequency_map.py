"""Hash map based utilities for text analysis."""

from __future__ import annotations

import re
from collections import Counter

from .max_heap import MaxHeap


WORD_RE = re.compile(r"[A-Za-z0-9']+")


class FrequencyMap:
    """Tracks word and character frequencies using hash maps (dict/Counter).

    Also builds an inverted index (word -> list of line numbers) to demonstrate
    a hash map used for search/indexing, and uses a MaxHeap to compute top-k.
    """

    def __init__(self) -> None:
        self.word_counts: Counter[str] = Counter()
        self.char_counts: Counter[str] = Counter()
        # Inverted index: word -> sorted list of line numbers where it appears (1-based)
        self.word_index: dict[str, list[int]] = {}

    def analyze(self, text: str) -> None:
        """Rebuild frequency maps and inverted index from the given text."""
        words = [w.lower() for w in WORD_RE.findall(text)]
        self.word_counts = Counter(words)
        # Character counts excluding whitespace for more meaningful stats.
        self.char_counts = Counter(ch for ch in text.lower() if not ch.isspace())
        self._build_word_index(text)

    def _build_word_index(self, text: str) -> None:
        index: dict[str, list[int]] = {}
        for line_no, line in enumerate(text.splitlines(), start=1):
            seen_on_line: set[str] = set()
            for w in WORD_RE.findall(line):
                word = w.lower()
                if word in seen_on_line:
                    continue
                seen_on_line.add(word)
                index.setdefault(word, []).append(line_no)
        self.word_index = index

    def top_words(self, n: int = 10) -> list[tuple[str, int]]:
        """Return the n most common words using a MaxHeap (priority queue)."""
        if n <= 0:
            return []
        heap = MaxHeap.from_counts(dict(self.word_counts))
        result: list[tuple[str, int]] = []
        for _ in range(min(n, len(heap))):
            word = heap.pop()
            result.append((word, self.word_counts[word]))
        return result

    def top_characters(self, n: int = 10) -> list[tuple[str, int]]:
        """Return the n most common non-whitespace characters using a MaxHeap."""
        if n <= 0:
            return []
        heap = MaxHeap.from_counts(dict(self.char_counts))
        result: list[tuple[str, int]] = []
        for _ in range(min(n, len(heap))):
            ch = heap.pop()
            result.append((ch, self.char_counts[ch]))
        return result

    def lines_for_word(self, word: str) -> list[int]:
        """Return 1-based line numbers where the word appears (hash map lookup)."""
        return list(self.word_index.get(word.lower(), []))

    def unique_word_count(self) -> int:
        return len(self.word_counts)

    def total_word_count(self) -> int:
        return sum(self.word_counts.values())

    def total_character_count(self) -> int:
        return sum(self.char_counts.values())

    def to_dict(self) -> dict[str, object]:
        """Return a serializable snapshot of the analysis."""
        return {
            "total_words": self.total_word_count(),
            "unique_words": self.unique_word_count(),
            "total_characters": self.total_character_count(),
            "top_words": self.top_words(),
            "top_characters": self.top_characters(),
            "indexed_words": len(self.word_index),
        }
