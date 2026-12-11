"""String searching algorithms for find/replace features."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class KMPTraceStep:
    """One observable step of the KMP matching process."""

    index: int
    j: int
    text_char: str
    pattern_char: str
    action: str
    note: str


def kmp_search(text: str, pattern: str, case_sensitive: bool = True) -> list[int]:
    """Return starting indices of all occurrences of pattern in text using KMP.

    Args:
        text: The text to search in.
        pattern: The pattern to search for.
        case_sensitive: Whether matching is case-sensitive.

    Returns:
        A list of starting indices where pattern occurs.
    """
    matches, _ = kmp_search_trace(text, pattern, case_sensitive=case_sensitive)
    return matches


def kmp_search_trace(
    text: str,
    pattern: str,
    case_sensitive: bool = True,
) -> tuple[list[int], list[KMPTraceStep]]:
    """Run KMP and also return a trace of the key decisions.

    This is useful for explaining how the algorithm works in the UI/docs.
    """
    if pattern == "":
        return [], []

    haystack = text if case_sensitive else text.lower()
    needle = pattern if case_sensitive else pattern.lower()
    lps = _build_lps(needle)

    result: list[int] = []
    trace: list[KMPTraceStep] = []
    i = 0  # index in haystack
    j = 0  # index in needle

    while i < len(haystack):
        t_char = haystack[i]
        p_char = needle[j]
        if t_char == p_char:
            trace.append(
                KMPTraceStep(
                    index=i,
                    j=j,
                    text_char=t_char,
                    pattern_char=p_char,
                    action="match",
                    note="Characters match; advance both pointers.",
                )
            )
            i += 1
            j += 1
            if j == len(needle):
                start = i - j
                result.append(start)
                trace.append(
                    KMPTraceStep(
                        index=i - 1,
                        j=j - 1,
                        text_char=haystack[i - 1],
                        pattern_char=needle[j - 1],
                        action="found",
                        note=f"Full pattern matched at index {start}.",
                    )
                )
                j = lps[j - 1]
        elif j != 0:
            trace.append(
                KMPTraceStep(
                    index=i,
                    j=j,
                    text_char=t_char,
                    pattern_char=p_char,
                    action="mismatch-shift",
                    note=f"Mismatch; use LPS[{j - 1}]={lps[j - 1]} to shift pattern.",
                )
            )
            j = lps[j - 1]
        else:
            trace.append(
                KMPTraceStep(
                    index=i,
                    j=j,
                    text_char=t_char,
                    pattern_char=p_char,
                    action="mismatch-advance",
                    note="Mismatch at pattern start; advance text pointer.",
                )
            )
            i += 1
    return result, trace


def build_lps(pattern: str, case_sensitive: bool = True) -> list[int]:
    """Public helper to compute the LPS array for a pattern."""
    needle = pattern if case_sensitive else pattern.lower()
    if needle == "":
        return []
    return _build_lps(needle)


def _build_lps(pattern: str) -> list[int]:
    """Build the longest-prefix-suffix (failure) array for KMP."""
    lps = [0] * len(pattern)
    length = 0
    i = 1
    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length != 0:
            length = lps[length - 1]
        else:
            lps[i] = 0
            i += 1
    return lps


def find_all(text: str, pattern: str, case_sensitive: bool = True) -> list[int]:
    """Find all occurrences of pattern in text.

    Uses KMP for non-trivial patterns and a simple scan for single chars.
    """
    if not pattern:
        return []
    if len(pattern) == 1:
        haystack = text if case_sensitive else text.lower()
        needle = pattern if case_sensitive else pattern.lower()
        return [i for i, ch in enumerate(haystack) if ch == needle]
    return kmp_search(text, pattern, case_sensitive=case_sensitive)


def replace_text(
    text: str,
    pattern: str,
    replacement: str,
    *,
    case_sensitive: bool = True,
    count: int | None = None,
) -> tuple[str, int]:
    """Replace occurrences of pattern in text.

    Args:
        text: Original text.
        pattern: Pattern to replace.
        replacement: Replacement string.
        case_sensitive: Whether matching is case-sensitive.
        count: Max replacements to make. None means replace all.

    Returns:
        A tuple of (new_text, number_of_replacements).
    """
    if not pattern:
        return text, 0

    matches = find_all(text, pattern, case_sensitive=case_sensitive)
    if count is not None:
        matches = matches[: max(0, count)]
    if not matches:
        return text, 0

    # Build new string using segments to avoid index shifting issues.
    parts: list[str] = []
    last = 0
    for idx in matches:
        parts.append(text[last:idx])
        parts.append(replacement)
        last = idx + len(pattern)
    parts.append(text[last:])
    return "".join(parts), len(matches)


def explain_kmp(pattern: str, case_sensitive: bool = True) -> str:
    """Return a human-readable explanation of the KMP preprocessing (LPS)."""
    if pattern == "":
        return "Pattern is empty. KMP has nothing to search for."
    needle = pattern if case_sensitive else pattern.lower()
    lps = _build_lps(needle)
    lines = [
        "KMP (Knuth-Morris-Pratt) Algorithm - How it works",
        "=" * 52,
        "",
        "1) Preprocess the pattern to build the LPS array.",
        "   LPS[i] = length of the longest proper prefix of pattern[0..i]",
        "   that is also a suffix of pattern[0..i].",
        "",
        f"Pattern: {needle}",
        f"LPS:     {lps}",
        "",
        "LPS meaning per index:",
    ]
    for i, val in enumerate(lps):
        prefix = needle[: i + 1]
        lines.append(f"  i={i} char='{needle[i]}' substring='{prefix}' -> LPS={val}")
    lines.extend(
        [
            "",
            "2) Search phase:",
            "   - Compare text[i] with pattern[j].",
            "   - On match: move both i and j forward.",
            "   - On full match (j == m): record index (i - j), then set j = LPS[j-1].",
            "   - On mismatch and j > 0: set j = LPS[j-1] (do NOT move i back).",
            "   - On mismatch and j == 0: move i forward.",
            "",
            "Why this is efficient:",
            "   The text pointer i never moves backward, so total search time is O(N + M).",
        ]
    )
    return "\n".join(lines)
