# Smart Text Editor

A Python desktop text editor built for a Data Structures theory project. It demonstrates how core data structures and algorithms can power practical editor features.

## Features

- Create, open, edit, and save text files (Tkinter GUI)
- Undo / Redo using a **Stack**
- Clipboard history using a **Queue** (bounded)
- Snapshot timeline navigation using a **Doubly Linked List** (prev/next/current)
- Word/character frequency analysis using a **Hash Map** (`Counter`)
- Inverted index (hash map: word -> line numbers) for word location lookup
- Top-k word ranking using a **Max Heap** (priority queue)
- Prefix autocomplete suggestions using a **Trie**
- Find and Replace using the **KMP** string-search algorithm
- Document statistics (characters, words, lines, unique words)

## Project Structure

```text
Datastructureprojecttheory/
|-- docs/
|   |-- documentation.html          # Project documentation
|   |-- project-report.html         # Formal project report (HTML)
|   `-- kmp-algorithm-explanation.html
|-- src/
|   `-- datastructureprojecttheory/
|       |-- __init__.py             # Package entry point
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
|       `-- ui/
|           |-- __init__.py
|           `-- app.py              # Tkinter desktop UI
|-- .gitignore
|-- .python-version
|-- pyproject.toml
`-- README.md
```

## Requirements

- Python 3.14+ (standard library Tkinter required)
- Windows, Linux, or macOS

## How to Run

### Run from source (Python)

```bash
python -c "import sys; sys.path.insert(0,'src'); from datastructureprojecttheory import main; main()"
```

### Run as a module

```bash
# Windows PowerShell
$env:PYTHONPATH="src"; python -m datastructureprojecttheory

# Linux/macOS
PYTHONPATH=src python -m datastructureprojecttheory
```

### Run with uv (if installed)

```bash
uv run datastructureprojecttheory
```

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

- `docs/documentation.html` - full project documentation (modules, usage guide, complexity, and design notes).
- `docs/project-report.html` - formal project report (problem statement, design, DS justification, results).
- `docs/kmp-algorithm-explanation.html` - detailed step-by-step explanation of how the KMP algorithm works.

## KMP Algorithm Demo (How it works)

Run the built-in demo to see the LPS array and search trace:

```bash
# Windows PowerShell
$env:PYTHONPATH="src"; python -m datastructureprojecttheory.algorithms.kmp_demo

# Linux/macOS
PYTHONPATH=src python -m datastructureprojecttheory.algorithms.kmp_demo
```

You can also pass custom text and pattern:

```bash
python -m datastructureprojecttheory.algorithms.kmp_demo "abxabcababcaby" "ababc"
```

## Author

Saad Bin Riaz
