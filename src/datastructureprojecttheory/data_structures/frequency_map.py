"""Hash map based utilities for text analysis."""

from __future__ import annotations

import re
from collections import Counter


WORD_RE = re.compile(r"[A-Za-z0-9']+")


class FrequencyMap:
    """Tracks word and character frequencies using hash maps (dict/Counter).

    This is a thin, explicit wrapper used by the editor for analytics.
    """

    def __init__(self) -> None:
        self.word_counts: Counter[str] = Counter()
        self.char_counts: Counter[str] = Counter()

    def analyze(self, text: str) -> None:
        """Rebuild frequency maps from the given text."""
        words = [w.lower() for w in WORD_RE.findall(text)]
        self.word_counts = Counter(words)
        # Character counts excluding whitespace for more meaningful stats.
        self.char_counts = Counter(ch for ch in text.lower() if not ch.isspace())

    def top_words(self, n: int = 10) -> list[tuple[str, int]]:
        """Return the n most common words."""
        return self.word_counts.most_common(max(0, n))

    def top_characters(self, n: int = 10) -> list[tuple[str, int]]:
        """Return the n most common non-whitespace characters."""
        return self.char_counts.most_common(max(0, n))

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
        }
