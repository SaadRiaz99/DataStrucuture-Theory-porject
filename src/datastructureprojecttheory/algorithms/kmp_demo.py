"""Runnable KMP demo for showing how the algorithm works step by step.

Usage:
    python -m datastructureprojecttheory.algorithms.kmp_demo
    python -m datastructureprojecttheory.algorithms.kmp_demo "abxabcababcaby" "ababc"
"""

from __future__ import annotations

import sys

from .search import build_lps, explain_kmp, kmp_search_trace


def _print_trace(text: str, pattern: str, case_sensitive: bool = False) -> None:
    matches, trace = kmp_search_trace(text, pattern, case_sensitive=case_sensitive)
    print()
    print("LIVE SEARCH TRACE")
    print("-" * 60)
    print(f"Text:    {text}")
    print(f"Pattern: {pattern}")
    print(f"Matches: {matches if matches else '[]'}")
    print()
    if not trace:
        print("(No steps to show.)")
        return
    print(f"{'#':>3} {'i':>3} {'j':>3} {'text':>6} {'pat':>6}  {'action':<16} note")
    print("-" * 60)
    for idx, step in enumerate(trace, start=1):
        print(
            f"{idx:>3} {step.index:>3} {step.j:>3} {step.text_char!r:>6} {step.pattern_char!r:>6}  "
            f"{step.action:<16} {step.note}"
        )


def main(argv: list[str] | None = None) -> None:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) >= 2:
        text, pattern = args[0], args[1]
    else:
        text = "abxabcababcaby"
        pattern = "ababc"
        print("Using default example (you can pass: <text> <pattern>)")

    print(explain_kmp(pattern, case_sensitive=True))
    _print_trace(text, pattern, case_sensitive=True)

    # Also show a replace example
    from .search import replace_text

    new_text, count = replace_text(text, pattern, "<MATCH>")
    print()
    print("REPLACE EXAMPLE")
    print("-" * 60)
    print(f"Replace '{pattern}' with '<MATCH>'")
    print(f"Result: {new_text}")
    print(f"Replacements: {count}")


if __name__ == "__main__":
    main()
