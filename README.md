# Smart Text Editor

A Python data-structures project with a modern **browser-based UI**. The editor demonstrates how core and advanced data structures power practical features such as undo/redo, clipboard history, snapshot timeline navigation, word analysis, inverted indexing, autocomplete, and fast KMP search-and-replace.

> GitHub: https://github.com/SaadRiaz99/DataStrucuture-Theory-porject.git

## Features

- Browser interface built with HTML, CSS, JavaScript, and a Python standard-library HTTP server
- Create, open, edit, save, and download text files
- Undo / Redo using a **Stack**
- Clipboard history using a **Queue** (bounded)
- Snapshot timeline navigation using a **Doubly Linked List** (prev/next/current)
- Word/character frequency analysis using a **Hash Map**
- Inverted index (hash map: word → line numbers) for word location lookup
- Top-k word ranking using a **Max Heap**
- Prefix autocomplete suggestions using a **Trie**
- Find and Replace using the **KMP** string-search algorithm, with a KMP visualizer
- Live statistics sidebar and DS feature map
- Print-ready HTML documentation with A4 margins and a Print/Save-as-PDF button

## Project Structure

```text
Datastructureprojecttheory/
|-- docs/
|   |-- documentation.html          # Project documentation (print-ready)
|   |-- project-report.html         # Formal project report (print-ready)
|   `-- kmp-algorithm-explanation.html
|-- src/
|   `-- datastructureprojecttheory/
|       |-- __init__.py             # Package entry point (web UI)
|       |-- __main__.py             # Module runner
|       |-- algorithms/
|       |   |-- __init__.py
|       |   |-- search.py            # KMP search and replace
|       |   `-- kmp_demo.py          # CLI demo for KMP
|       |-- data_structures/
|       |   |-- __init__.py
|       |   |-- stack.py             # Stack (undo/redo)
|       |   |-- queue.py             # Queue (clipboard history)
|       |   |-- doubly_linked_list.py# Doubly linked list (snapshot timeline)
|       |   |-- trie.py              # Trie (autocomplete)
|       |   |-- frequency_map.py     # Hash-map frequency + inverted index
|       |   `-- max_heap.py          # Max heap (top-k ranking)
|       |-- editor/
|       |   |-- __init__.py
|       |   `-- document.py          # Document model / editor logic
|       |-- web/
|       |   |-- __init__.py
|       |   |-- server.py            # Web server + JSON API
|       |   `-- static/              # index.html, styles.css, app.js
|       `-- ui/
|           |-- __init__.py
|           `-- app.py              # Legacy Tkinter UI (reference)
|-- .gitignore
|-- .python-version
|-- pyproject.toml
`-- README.md
```

## Requirements

- Python 3.14+
- A modern web browser
- No third-party Python packages required

## How to Run

### Run as a module

```bash
# Windows PowerShell
$env:PYTHONPATH="src"; python -m datastructureprojecttheory

# Linux/macOS
PYTHONPATH=src python -m datastructureprojecttheory
```

The app prints a local URL (for example `http://127.0.0.1:xxxxx/`) and opens it in your default browser. Press `Ctrl+C` in the terminal to stop the server.

### Run with uv (if installed)

```bash
uv run datastructureprojecttheory
```

### Keyboard shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl+N` | New document |
| `Ctrl+O` | Open file dialog |
| `Ctrl+S` | Save file dialog |
| `Ctrl+Z` | Undo |
| `Ctrl+Y` | Redo |
| `Ctrl+F` | Find (KMP) |
| `Ctrl+H` | Replace (KMP) |

## Data Structures & Algorithms

| Data structure / algorithm | Used for | Complexity (key ops) |
|---|---|---|
| Stack | Undo / redo history | Push/Pop/Peek: O(1) |
| Queue | Clipboard history | Enqueue/Dequeue: O(1) |
| Doubly linked list | Snapshot timeline (prev/next navigation) | Append/traverse/move: O(1) |
| Hash map (`Counter`/`dict`) | Word/char frequency, inverted index | Insert/lookup: O(1) avg |
| Max heap | Top-k frequent words/chars | Build/push: O(log n), top-k: O(k log n) |
| Trie | Prefix autocomplete | Insert/search/prefix: O(L) |
| KMP | Find / replace | O(N + M) |

## Documentation

Open these HTML files in a browser and click **Print / Save as PDF** for a formatted A4 document with proper margins:

- `docs/documentation.html` — full project documentation (modules, usage guide, complexity, design notes)
- `docs/project-report.html` — formal project report (problem statement, design, DS justification, results)
- `docs/kmp-algorithm-explanation.html` — detailed step-by-step KMP explanation

Title pages include the GitHub link first, student name, student ID placeholder, and instructor name placeholder.

## KMP Algorithm Demo (How it works)

Run the built-in CLI demo to see the LPS array and search trace:

```bash
# Windows PowerShell
$env:PYTHONPATH="src"; python -m datastructureprojecttheory.algorithms.kmp_demo

# Linux/macOS
PYTHONPATH=src python -m datastructureprojecttheory.algorithms.kmp_demo

# Custom text and pattern
python -m datastructureprojecttheory.algorithms.kmp_demo "abxabcababcaby" "ababc"
```

In the web UI, click **KMP Demo** to see the same LPS table and live trace for the current document.

## Author

Saad Bin Riaz
