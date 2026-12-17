"""Core editor logic: document model, undo/redo, clipboard history, analytics."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from time import strftime

from datastructureprojecttheory.algorithms.search import find_all, replace_text
from datastructureprojecttheory.data_structures import (
    DoublyLinkedList,
    FrequencyMap,
    Queue,
    Stack,
    Trie,
)


@dataclass
class EditorState:
    """A snapshot of the document used for undo/redo and timeline navigation."""

    text: str
    cursor_index: int = 0
    label: str = ""
    timestamp: str = ""


@dataclass
class DocumentStats:
    characters: int = 0
    characters_no_spaces: int = 0
    words: int = 0
    lines: int = 0
    unique_words: int = 0

    def as_dict(self) -> dict[str, int]:
        return {
            "characters": self.characters,
            "characters_no_spaces": self.characters_no_spaces,
            "words": self.words,
            "lines": self.lines,
            "unique_words": self.unique_words,
        }


class EditorDocument:
    """Document model with data-structure-powered editing features.

    - Stack: undo/redo history
    - Queue: clipboard history (bounded)
    - Doubly linked list: snapshot timeline with prev/next navigation
    - Hash map (FrequencyMap): word/character frequency + inverted index
    - MaxHeap (inside FrequencyMap): top-k word/character ranking
    - Trie: prefix suggestions from document words
    """

    def __init__(self, text: str = "", *, clipboard_limit: int = 20) -> None:
        self._text: str = text
        self._cursor_index: int = 0
        self.file_path: Path | None = None
        self._dirty: bool = False

        self.undo_stack: Stack[EditorState] = Stack()
        self.redo_stack: Stack[EditorState] = Stack()
        self.clipboard_history: Queue[str] = Queue(max_size=clipboard_limit)
        self.snapshots: DoublyLinkedList[EditorState] = DoublyLinkedList()
        self.frequency_map: FrequencyMap = FrequencyMap()
        self.word_trie: Trie = Trie()

        # Seed with initial state and analysis.
        self.snapshots.append(self._make_state("Initial"))
        self._refresh_analysis()

    # ------------------------------------------------------------------
    # Basic properties
    # ------------------------------------------------------------------
    @property
    def text(self) -> str:
        return self._text

    @property
    def cursor_index(self) -> int:
        return self._cursor_index

    @cursor_index.setter
    def cursor_index(self, value: int) -> None:
        self._cursor_index = max(0, min(value, len(self._text)))

    @property
    def dirty(self) -> bool:
        return self._dirty

    # ------------------------------------------------------------------
    # Core editing
    # ------------------------------------------------------------------
    def set_text(self, new_text: str, cursor_index: int | None = None, *, record_history: bool = True) -> None:
        """Replace the entire document text.

        Records the previous state on the undo stack when record_history is True.
        """
        if new_text == self._text:
            if cursor_index is not None:
                self.cursor_index = cursor_index
            return

        if record_history:
            self.undo_stack.push(EditorState(self._text, self._cursor_index, "edit", _now()))
            self.redo_stack.clear()

        self._text = new_text
        self._cursor_index = len(self._text) if cursor_index is None else cursor_index
        self.cursor_index = self._cursor_index
        self._dirty = True
        self._refresh_analysis()

    def insert(self, value: str) -> None:
        """Insert text at the current cursor position."""
        if not value:
            return
        idx = self._cursor_index
        new_text = self._text[:idx] + value + self._text[idx:]
        self.set_text(new_text, cursor_index=idx + len(value))

    def delete(self, length: int = 1) -> str:
        """Delete `length` characters forward from the cursor and return them."""
        if length <= 0 or self._cursor_index >= len(self._text):
            return ""
        idx = self._cursor_index
        end = min(len(self._text), idx + length)
        deleted = self._text[idx:end]
        new_text = self._text[:idx] + self._text[end:]
        self.set_text(new_text, cursor_index=idx)
        return deleted

    def backspace(self, length: int = 1) -> str:
        """Delete `length` characters behind the cursor and return them."""
        if length <= 0 or self._cursor_index <= 0:
            return ""
        idx = self._cursor_index
        start = max(0, idx - length)
        deleted = self._text[start:idx]
        new_text = self._text[:start] + self._text[idx:]
        self.set_text(new_text, cursor_index=start)
        return deleted

    # ------------------------------------------------------------------
    # Undo / redo (Stack)
    # ------------------------------------------------------------------
    def can_undo(self) -> bool:
        return not self.undo_stack.is_empty()

    def can_redo(self) -> bool:
        return not self.redo_stack.is_empty()

    def undo(self) -> bool:
        """Undo the last edit. Returns True if an undo was performed."""
        if not self.can_undo():
            return False
        self.redo_stack.push(EditorState(self._text, self._cursor_index, "redo-point", _now()))
        state = self.undo_stack.pop()
        self._restore_state(state)
        return True

    def redo(self) -> bool:
        """Redo the last undone edit. Returns True if a redo was performed."""
        if not self.can_redo():
            return False
        self.undo_stack.push(EditorState(self._text, self._cursor_index, "undo-point", _now()))
        state = self.redo_stack.pop()
        self._restore_state(state)
        return True

    def _restore_state(self, state: EditorState) -> None:
        self._text = state.text
        self._cursor_index = max(0, min(state.cursor_index, len(self._text)))
        self._dirty = True
        self._refresh_analysis()

    # ------------------------------------------------------------------
    # Clipboard history (Queue)
    # ------------------------------------------------------------------
    def copy_to_clipboard(self, text: str) -> None:
        """Record copied/cut text into clipboard history."""
        if text == "":
            return
        self.clipboard_history.enqueue(text)

    def last_clipboard(self) -> str | None:
        if self.clipboard_history.is_empty():
            return None
        return self.clipboard_history.rear()

    def clipboard_items(self) -> list[str]:
        return self.clipboard_history.items()

    # ------------------------------------------------------------------
    # Snapshots (Doubly linked list with cursor navigation)
    # ------------------------------------------------------------------
    def save_snapshot(self, label: str = "Manual snapshot") -> None:
        """Append the current state as a navigation snapshot.

        If the user navigated back in the snapshot timeline, saving a new
        snapshot truncates the forward branch (timeline branching behavior).
        """
        if self.snapshots.current is not None and self.snapshots.has_next():
            self.snapshots.truncate_after_current()
        self.snapshots.append(self._make_state(label))

    def snapshot_texts(self) -> list[str]:
        return [state.text for state in self.snapshots.forward()]

    def snapshot_entries(self) -> list[dict[str, object]]:
        entries: list[dict[str, object]] = []
        node = self.snapshots.head
        idx = 0
        while node is not None:
            state = node.value
            entries.append(
                {
                    "index": idx + 1,
                    "label": state.label or "Snapshot",
                    "timestamp": state.timestamp,
                    "chars": len(state.text),
                    "words": len(state.text.split()),
                    "is_current": node is self.snapshots.current,
                }
            )
            node = node.next
            idx += 1
        return entries

    def can_snapshot_prev(self) -> bool:
        return self.snapshots.has_prev()

    def can_snapshot_next(self) -> bool:
        return self.snapshots.has_next()

    def go_to_previous_snapshot(self) -> bool:
        state = self.snapshots.move_prev()
        if state is None:
            return False
        self._apply_snapshot_state(state)
        return True

    def go_to_next_snapshot(self) -> bool:
        state = self.snapshots.move_next()
        if state is None:
            return False
        self._apply_snapshot_state(state)
        return True

    def go_to_latest_snapshot(self) -> bool:
        state = self.snapshots.move_to_tail()
        if state is None:
            return False
        self._apply_snapshot_state(state)
        return True

    def _apply_snapshot_state(self, state: EditorState) -> None:
        self._text = state.text
        self._cursor_index = max(0, min(state.cursor_index, len(self._text)))
        # Loading a snapshot is a navigation action; mark dirty so user can decide to save.
        self._dirty = True
        self.undo_stack.clear()
        self.redo_stack.clear()
        self._refresh_analysis()

    # ------------------------------------------------------------------
    # Search / replace (KMP)
    # ------------------------------------------------------------------
    def find(self, pattern: str, *, case_sensitive: bool = True) -> list[int]:
        return find_all(self._text, pattern, case_sensitive=case_sensitive)

    def replace(
        self,
        pattern: str,
        replacement: str,
        *,
        case_sensitive: bool = True,
        count: int | None = None,
    ) -> int:
        """Replace pattern occurrences. Returns number of replacements."""
        new_text, n = replace_text(
            self._text,
            pattern,
            replacement,
            case_sensitive=case_sensitive,
            count=count,
        )
        if n > 0:
            # Keep cursor at a safe position near the start of the document.
            self.set_text(new_text, cursor_index=min(self._cursor_index, len(new_text)))
        return n

    # ------------------------------------------------------------------
    # Analysis (Hash map + MaxHeap + Trie + inverted index)
    # ------------------------------------------------------------------
    def _refresh_analysis(self) -> None:
        self.frequency_map.analyze(self._text)
        self._rebuild_trie()

    def _rebuild_trie(self) -> None:
        self.word_trie = Trie()
        for word, _ in self.frequency_map.word_counts.items():
            # Insert the word once per occurrence count to reflect frequency.
            count = self.frequency_map.word_counts[word]
            for _ in range(count):
                self.word_trie.insert(word)

    def autocomplete(self, prefix: str, limit: int = 10) -> list[str]:
        """Return word suggestions for a prefix based on document contents."""
        if not prefix:
            return [w for w, _ in self.frequency_map.top_words(limit)]
        return self.word_trie.suggestions(prefix, limit=limit)

    def lines_for_word(self, word: str) -> list[int]:
        """Return line numbers where a word appears (uses inverted index hash map)."""
        return self.frequency_map.lines_for_word(word)

    def stats(self) -> DocumentStats:
        text = self._text
        words = self.frequency_map.total_word_count()
        lines = 0 if text == "" else text.count("\n") + 1
        return DocumentStats(
            characters=len(text),
            characters_no_spaces=len(text.replace(" ", "").replace("\n", "").replace("\t", "")),
            words=words,
            lines=lines,
            unique_words=self.frequency_map.unique_word_count(),
        )

    # ------------------------------------------------------------------
    # File operations
    # ------------------------------------------------------------------
    def load_from_file(self, path: str | Path) -> None:
        file_path = Path(path)
        content = file_path.read_text(encoding="utf-8")
        self.file_path = file_path
        self._text = content
        self._cursor_index = 0
        self._dirty = False
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.snapshots = DoublyLinkedList()
        self.snapshots.append(self._make_state(f"Loaded: {file_path.name}"))
        self._refresh_analysis()

    def save_to_file(self, path: str | Path | None = None) -> Path:
        target = Path(path) if path is not None else self.file_path
        if target is None:
            raise ValueError("No file path specified")
        target.write_text(self._text, encoding="utf-8")
        self.file_path = target
        self._dirty = False
        self.save_snapshot(f"Saved: {target.name}")
        return target

    def new(self) -> None:
        """Reset to an empty document."""
        self._text = ""
        self._cursor_index = 0
        self.file_path = None
        self._dirty = False
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.clipboard_history.clear()
        self.snapshots = DoublyLinkedList()
        self.snapshots.append(self._make_state("Initial"))
        self._refresh_analysis()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _make_state(self, label: str) -> EditorState:
        return EditorState(self._text, self._cursor_index, label, _now())


def _now() -> str:
    return strftime("%H:%M:%S")
