"""Algorithm utilities for the Smart Text Editor."""

from .search import (
    KMPTraceStep,
    build_lps,
    explain_kmp,
    find_all,
    kmp_search,
    kmp_search_trace,
    replace_text,
)

__all__ = [
    "KMPTraceStep",
    "build_lps",
    "explain_kmp",
    "find_all",
    "kmp_search",
    "kmp_search_trace",
    "replace_text",
]
