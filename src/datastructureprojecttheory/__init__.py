"""Smart Text Editor package.

A data-structures-powered desktop text editor built with Python and Tkinter.
"""

from .editor.document import DocumentStats, EditorDocument, EditorState
from .ui.app import run


def main() -> None:
    """Entry point for the `datastructureprojecttheory` console script."""
    run()


__all__ = ["main", "run", "EditorDocument", "EditorState", "DocumentStats"]
