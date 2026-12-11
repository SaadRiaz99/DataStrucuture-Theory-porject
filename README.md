# Smart Text Editor

A Python desktop text editor built for a Data Structures theory project. It demonstrates how core data structures and algorithms can power practical editor features.

## Features

- Create, open, edit, and save text files (Tkinter GUI)
- Undo / Redo using a **Stack**
- Clipboard history using a **Queue** (bounded)
- Snapshot history using a **Doubly Linked List**
- Word/character frequency analysis using a **Hash Map** (`Counter`)
- Prefix autocomplete suggestions using a **Trie**
- Find and Replace using the **KMP** string-search algorithm
- Document statistics (characters, words, lines, unique words)

## Project Structure

```text
Datastructureprojecttheory/
|-- docs/
|   `-- documentation.html          # Project documentation
|-- src/
|   `-- datastructureprojecttheory/
|       |-- __init__.py             # Package entry point
|       |-- __main__.py             # Module runner
|       |-- algorithms/
|       |   |-- __init__.py
|       |   `-- search.py            # KMP search and replace
|       |-- data_structures/
|       |   |-- __init__.py
|       |   |-- stack.py             # Stack (undo/redo)
|       |   |-- queue.py             # Queue (clipboard history)
|       |   |-- doubly_linked_list.py# Doubly linked list (snapshots)
|       |   |-- trie.py              # Trie (autocomplete)
|       |   `-- frequency_map.py     # Hash-map frequency analysis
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
| Doubly linked list | Snapshot navigation | Append/adjacent traversal: O(1) |
| Hash map (`Counter`) | Word/character frequency | Insert/lookup: O(1) avg |
| Trie | Prefix autocomplete | Insert/search/prefix: O(L) |
| KMP | Find / replace | O(N + M) |

## Documentation

- `docs/documentation.html` - full project documentation (modules, usage guide, complexity, and design notes).
- `docs/kmp-algorithm-explanation.html` - detailed step-by-step explanation of how the KMP algorithm works (with LPS table, worked example, pseudocode).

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
