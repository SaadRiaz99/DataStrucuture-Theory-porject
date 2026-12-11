🚀 Smart Text Editor
A Data Structures & Algorithms Powered Desktop Text Editor Built with Python

<p align="center">
<b>Write Smarter. Edit Faster. Understand the Algorithms Behind Every Action.</b>
</p>

<p align="center">
![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![GUI](https://img.shields.io/badge/GUI-Tkinter-orange)
![DSA](https://img.shields.io/badge/Core-Data%20Structures-green)
![Status](https://img.shields.io/badge/Status-In%20Development-yellow)
![License](https://img.shields.io/badge/License-MIT-purple)
</p>

📌 Project Overview

Smart Text Editor is an advanced desktop-based text editing application inspired by Microsoft Word. It is developed using Python and focuses on integrating fundamental and advanced Data Structures and Algorithms into real-world text editing operations.

Unlike traditional text editors that rely heavily on built-in functionalities, this project emphasizes custom implementations of data structures to manage text operations, editing history, clipboard management, searching, and intelligent word suggestions.

The primary objective is to understand how software applications internally manage data and perform editing operations efficiently.

🎯 Project Objectives
Develop a practical desktop text editor using Python.
Implement Data Structures in real-world editing operations.
Understand how Undo and Redo mechanisms work internally.
Implement efficient searching and replacing algorithms.
Build custom Stack, Queue, Linked List, and Trie structures.
Explore algorithmic time and space complexity.
Create a user-friendly interface inspired by Microsoft Word.
✨ Core Features
1. Text Editing
Create and edit text documents.
Select, insert, delete, and modify text.
Support multiple paragraphs.
Real-time word and character counter.
2. Font & Formatting
Bold, Italic, and Underline.
Font family and font size selection.
Text color customization.
Left, Center, Right, and Justify alignment.
Bullets and Numbering.
3. Clipboard Management
Cut, Copy, and Paste.
Clipboard history.
Store and retrieve previously copied content.
4. Undo & Redo Engine
Multi-level Undo operations.
Multi-level Redo operations.
Track editing actions.
Restore previous document states.
5. Smart Search Engine
Find specific words or phrases.
Replace individual occurrences.
Replace all occurrences.
Highlight matching results.
6. Intelligent Text Analysis
Word frequency analysis.
Character frequency analysis.
Word suggestions using Trie.
Basic text statistics.
7. Document Management
Create new documents.
Open existing documents.
Save and Save As.
Support for TXT and JSON-based document storage.
🧠 Data Structures & Algorithms Implementation

This is the most important part of the project.

Data Structure / Algorithm	Application	Purpose
Stack	Undo / Redo	Maintain editing history
Queue	Clipboard History	Manage copied content
Doubly Linked List	Editing History	Navigate between previous and next states
Dynamic Array	Text Storage	Manage text elements
Hash Map	Word Frequency	Fast frequency lookup
Trie	Word Suggestions	Prefix-based searching
String Matching	Find & Replace	Search text efficiently
Tree	Document Structure	Organize document elements
1. Stack – Undo & Redo

Two custom stacks will maintain the document's editing history.

Undo Stack stores previous editing states.
Redo Stack stores states that can be restored.

Core operations:

Push()
Pop()
Peek()
IsEmpty()

Time Complexity: O(1) for basic stack operations.

2. Queue – Clipboard History

A custom Queue will manage clipboard history using FIFO principles.

Core operations:

Enqueue()
Dequeue()
Front()
IsEmpty()

Time Complexity: O(1) with an appropriate queue implementation.

3. Doubly Linked List – Editing History

A Doubly Linked List can represent navigable editing states.

Each node contains:

Previous pointer
Document state or action
Next pointer

Time Complexity: O(1) for moving to adjacent nodes.

4. Hash Map – Text Analysis

A Hash Map will store word frequencies.

Example:

python
{
    "python": 5,
    "data": 8,
    "structure": 3
}


Average Time Complexity: O(1) for insertion and lookup.

5. Trie – Word Suggestions

Trie will provide prefix-based word suggestions.

Example:

Input: pro

Suggestions:

program
programming
project
professional

Time Complexity: O(L) for traversing a prefix of length L, excluding the cost of returning suggestions.

6. String Matching – Find & Replace

Implement string searching algorithms such as:

Naive String Matching
Knuth-Morris-Pratt (KMP)

These algorithms will help understand efficient text searching.

🏗️ System Architecture

The application follows a modular architecture.

text
SMART TEXT EDITOR
│
├── GUI Layer
│   ├── Main Window
│   ├── Home Toolbar
│   ├── Font Controls
│   ├── Paragraph Controls
│   └── Text Area
│
├── Application Layer
│   ├── Text Controller
│   ├── Formatting Manager
│   ├── Clipboard Manager
│   ├── History Manager
│   └── Document Manager
│
├── Data Structures Layer
│   ├── Stack
│   ├── Queue
│   ├── Doubly Linked List
│   ├── Hash Map
│   └── Trie
│
├── Algorithms Layer
│   ├── Search Algorithm
│   ├── Replace Algorithm
│   └── Text Analysis
│
└── Storage Layer
    ├── JSON Handler
    └── File Manager

📁 Project Directory Structure
text
Smart-Text-Editor/
│
├── main.py
│
├── gui/
│   ├── main_window.py
│   ├── toolbar.py
│   ├── font_panel.py
│   └── editor_area.py
│
├── data_structures/
│   ├── stack.py
│   ├── queue.py
│   ├── doubly_linked_list.py
│   ├── hash_map.py
│   └── trie.py
│
├── algorithms/
│   ├── searching.py
│   ├── kmp.py
│   └── text_analysis.py
│
├── core/
│   ├── text_manager.py
│   ├── history_manager.py
│   ├── clipboard_manager.py
│   └── formatting_manager.py
│
├── storage/
│   ├── file_manager.py
│   └── json_handler.py
│
├── assets/
│   ├── icons/
│   └── themes/
│
├── tests/
│   ├── test_stack.py
│   ├── test_queue.py
│   ├── test_trie.py
│   └── test_search.py
│
├── requirements.txt
├── README.md
└── LICENSE

⚙️ Technologies Used
Technology	Purpose
Python	Core programming language
Tkinter / CustomTkinter	Desktop GUI
JSON	Document storage
OOP	Modular architecture
Git & GitHub	Version control
Pytest	Unit testing
🚀 Installation & Setup
Prerequisites
Python 3.11 or above.
Git.
Code editor such as VS Code.
Step 1: Clone Repository
bash
git clone https://github.com/your-username/Smart-Text-Editor.git

Step 2: Navigate to Project
bash
cd Smart-Text-Editor

Step 3: Create Virtual Environment
bash
python -m venv venv


Activate on Windows:

bash
venv\Scripts\activate


Activate on Linux/macOS:

bash
source venv/bin/activate

Step 4: Install Dependencies
bash
pip install -r requirements.txt

Step 5: Run Application
bash
python main.py

📊 Algorithmic Complexity Overview
Operation	Data Structure	Expected Complexity
Undo	Stack	O(1)
Redo	Stack	O(1)
Clipboard Enqueue	Queue	O(1)
Clipboard Dequeue	Queue	O(1)
Word Lookup	Hash Map	O(1) average
Trie Prefix Search	Trie	O(L) traversal
KMP Search	String Algorithm	O(N + M)
Linked List Navigation	Doubly Linked List	O(1)

Note: Actual editor operations may have additional costs for copying document states, updating the GUI, and processing text.

🔮 Future Enhancements
Multiple document tabs.
Auto-save functionality.
Dark and Light themes.
Spell checker.
Advanced autocomplete.
PDF export.
Keyboard shortcuts.
Rich text document export.
Large document performance optimization.
More advanced text processing algorithms.
🧪 Testing

The project will include unit tests for custom data structures and algorithms.

Testing objectives:

Validate Stack and Queue operations.
Test Undo and Redo consistency.
Verify Trie prefix searching.
Test KMP pattern matching.
Validate document saving and loading.
Test formatting and text selection.

Run tests:

bash
pytest tests/

🎓 Educational Value

This project demonstrates how theoretical Data Structures and Algorithms can be applied in practical software development.

It provides hands-on experience with:

Linear Data Structures.
Non-linear Data Structures.
Searching Algorithms.
String Processing.
Object-Oriented Programming.
GUI Development.
Software Architecture.
Time and Space Complexity Analysis.
👨‍💻 Project Information

Project Name: Smart Text Editor

Category: Data Structures & Algorithms

Language: Python

Application Type: Desktop Application

Reference: Microsoft Word

Development Status: In Development

📜 License

This project is intended for educational and learning purposes. It is licensed under the MIT License.

<p align="center">
<b>Built with Python ❤️ and powered by Data Structures & Algorithms.</b>
</p>

<p align="center">
⭐ If you find this project interesting, consider giving it a star!
</p>