"""String searching algorithms for find/replace features."""

from __future__ import annotations


def kmp_search(text: str, pattern: str, case_sensitive: bool = True) -> list[int]:
    """Return starting indices of all occurrences of pattern in text using KMP.

    Args:
        text: The text to search in.
        pattern: The pattern to search for.
        case_sensitive: Whether matching is case-sensitive.

    Returns:
        A list of starting indices where pattern occurs.
    """
    if pattern == "":
        return []
    haystack = text if case_sensitive else text.lower()
    needle = pattern if case_sensitive else pattern.lower()

    lps = _build_lps(needle)
    result: list[int] = []
    i = 0  # index in haystack
    j = 0  # index in needle

    while i < len(haystack):
        if haystack[i] == needle[j]:
            i += 1
            j += 1
            if j == len(needle):
                result.append(i - j)
                j = lps[j - 1]
        elif j != 0:
            j = lps[j - 1]
        else:
            i += 1
    return result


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
