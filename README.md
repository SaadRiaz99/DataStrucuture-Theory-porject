# Smart Text Editor

![Python](https://img.shields.io/badge/Python-3.14+-3776AB?logo=python&logoColor=white)
![Package](https://img.shields.io/badge/Package-datastructureprojecttheory-blue)
![Status](https://img.shields.io/badge/Status-Prototype-yellow)

A Python project for building a data-structures-powered desktop text editor. The goal is to turn core concepts such as stacks, queues, linked lists, hash maps, tries, and string-search algorithms into practical text-editing features.

> **Current project status:** this repository is an initial Python package scaffold. It currently contains a simple `main()` entry point and does not yet include a graphical text editor or custom data structures.

## Planned Features

- Create, open, edit, and save text documents
- Undo and redo using stack-based history
- Clipboard history using a queue
- Find and replace with custom string-search algorithms
- Word frequency analysis with a hash map
- Prefix suggestions using a trie
- Basic formatting, font controls, and document statistics
- Keyboard-friendly desktop interface

## Current Project Structure

```text
Datastructureprojecttheory/
|-- src/
|   `-- datastructureprojecttheory/
|       |-- __init__.py
|       `-- main entry point
|-- .python-version
|-- .gitignore
|-- pyproject.toml
`-- README.md
```

## Requirements

- Python 3.14 or later
- [uv](https://docs.astral.sh/uv/) package manager (recommended)
- Windows, Linux, or macOS

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/Datastructureprojecttheory.git
cd Datastructureprojecttheory
```

Replace the example URL with the actual repository URL.

### 2. Run with uv

```bash
uv run datastructureprojecttheory
```

The current program prints:

```text
Hello from datastructureprojecttheory!
```

### 3. Run with Python

```bash
python -c "from src.datastructureprojecttheory import main; main()"
```

## Development

Install project dependencies and run the package with:

```bash
uv sync
uv run datastructureprojecttheory
```

The project configuration is in `pyproject.toml`. The package entry point is defined by the `datastructureprojecttheory` script and calls `main()` from `src/datastructureprojecttheory/__init__.py`.

## Data Structures and Algorithms

The table below describes the intended implementation plan.

| Data structure / algorithm | Intended use |
|---|---|
| Stack | Undo and redo history |
| Queue | Clipboard history |
| Doubly linked list | Navigation between document states |
| Dynamic array | Text and line storage |
| Hash map | Word and character frequency analysis |
| Trie | Prefix search and word suggestions |
| KMP / other string matching | Find and replace operations |
| Tree | Logical document structure |

## Complexity Targets

| Operation | Target complexity |
|---|---|
| Stack push, pop, and peek | O(1) |
| Queue enqueue and dequeue | O(1) |
| Hash-map insertion and average lookup | O(1) average |
| Trie prefix traversal | O(L) for a prefix of length `L` |
| KMP search | O(N + M) |
| Doubly linked-list adjacent navigation | O(1) |

Actual complexity may differ because of document copying and user-interface updates.

## Roadmap

- [ ] Implement custom stack and queue classes
- [ ] Add undo and redo
- [ ] Add clipboard history
- [ ] Implement a doubly linked list
- [ ] Implement word-frequency analysis
- [ ] Implement a trie
- [ ] Add find and replace
- [ ] Build a Tkinter or CustomTkinter interface
- [ ] Add unit tests
- [ ] Package and document the application

## Testing

Testing tools will be added as the implementation grows. Once tests are added, run them with:

```bash
uv run pytest
```

## Contributing

1. Fork the repository.
2. Create a feature branch.
3. Keep data-structure implementations separate from user-interface code.
4. Add focused tests for new behavior.
5. Open a pull request with a clear description.

## Author

Saad Bin Riaz

## License

This project is intended for educational and learning purposes. License details should be added to a dedicated `LICENSE` file before distribution.
