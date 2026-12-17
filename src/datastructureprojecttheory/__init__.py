"""Smart Text Editor package.

A data-structures-powered browser text editor built with Python and a modern
HTML/CSS/JavaScript web UI. The legacy Tkinter UI remains available in
``ui/app.py`` for reference.
"""

from .editor.document import DocumentStats, EditorDocument, EditorState
from .web.server import run

def main() -> None:
    """Entry point for the `datastructureprojecttheory` console script."""
    run()


__all__ = ["main", "run", "EditorDocument", "EditorState", "DocumentStats"]
