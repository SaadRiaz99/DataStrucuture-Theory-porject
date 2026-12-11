"""Trie data structure for prefix search and word suggestions."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TrieNode:
    children: dict[str, "TrieNode"] = field(default_factory=dict)
    is_end: bool = False
    frequency: int = 0


class Trie:
    """A prefix tree for fast word insertion and autocomplete suggestions."""

    def __init__(self) -> None:
        self.root = TrieNode()
        self._word_count = 0

    def insert(self, word: str) -> None:
        """Insert a word into the trie."""
        if not word:
            return
        node = self.root
        for ch in word.lower():
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        if not node.is_end:
            self._word_count += 1
        node.is_end = True
        node.frequency += 1

    def search(self, word: str) -> bool:
        """Return True if the exact word exists in the trie."""
        node = self._find_node(word.lower())
        return node is not None and node.is_end

    def starts_with(self, prefix: str) -> bool:
        """Return True if any word in the trie starts with prefix."""
        return self._find_node(prefix.lower()) is not None

    def suggestions(self, prefix: str, limit: int = 10) -> list[str]:
        """Return up to `limit` words that start with the given prefix."""
        prefix = prefix.lower()
        node = self._find_node(prefix)
        if node is None:
            return []

        results: list[tuple[str, int]] = []
        self._collect(node, prefix, results)
        # Sort by frequency (desc) then alphabetically for stable, useful suggestions.
        results.sort(key=lambda item: (-item[1], item[0]))
        return [word for word, _ in results[: max(0, limit)]]

    def words(self) -> list[str]:
        """Return all words stored in the trie."""
        results: list[tuple[str, int]] = []
        self._collect(self.root, "", results)
        results.sort(key=lambda item: item[0])
        return [word for word, _ in results]

    def _find_node(self, prefix: str) -> TrieNode | None:
        node = self.root
        for ch in prefix:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def _collect(self, node: TrieNode, prefix: str, results: list[tuple[str, int]]) -> None:
        if node.is_end:
            results.append((prefix, node.frequency))
        for ch, child in node.children.items():
            self._collect(child, prefix + ch, results)

    def __len__(self) -> int:
        return self._word_count

    def __contains__(self, word: object) -> bool:
        return isinstance(word, str) and self.search(word)
