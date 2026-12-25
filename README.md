# NODEXA

### Data Structures & Algorithms Visualizer

*See how data structures and algorithms work, one step at a time.*

**Python 3  |  Tkinter  |  No external dependencies**

---

## Overview

NODEXA is a desktop application that turns core Data Structures and Algorithms concepts into step-by-step animations. Enter your own values, run an operation and watch every comparison, swap, pointer change and node visit on screen.

## Features

| Module | What you can do |
|---|---|
| **Sorting** | Bubble, Selection, Insertion, Merge, Quick and Heap sort with speed control and live counters |
| **Searching** | Linear and Binary search with LOW, MID and HIGH markers |
| **Stack** | Push, pop, peek and clear with overflow and underflow messages |
| **Queue** | Linear, circular and priority queues |
| **Linked List** | Insert, delete, search and reverse with a simulated memory view |
| **Trees** | Binary Search Tree, AVL Tree and Strictly Binary Tree with traversals |
| **Graphs** | Directed and weighted graphs with BFS, DFS and Dijkstra |
| **Complexity** | Big-O comparison and sorting benchmarks |
| **Charts** | Growth curves and measured performance charts |
| **Performance** | Timing tests for data structure operations and sorts |
| **Learning** | Summary of concepts, skills and the project journey |

## Getting Started

### Requirements

- Python 3 with Tkinter (included in the standard Windows installer)
- On Ubuntu or Debian: `sudo apt install python3-tk`

### Run

Download or clone this repository, open a terminal in the project folder and run:

```bash
python main.py
```

No `pip install` is needed.

## Project Structure

```
.
├── main.py              # Application entry point
├── requirements.txt
├── screens/
│   ├── welcome.py       # Animated welcome screen
│   └── dashboard.py     # Main dashboard and navigation
└── modules/
    ├── common.py        # Theme, widgets and base module class
    ├── sorting.py
    ├── searching.py
    ├── stack.py
    ├── queue.py
    ├── linked_list.py
    ├── trees.py
    ├── graph.py
    ├── complexity.py
    ├── charts.py
    ├── performance.py
    └── learning.py
```

## Sorting Complexity

| Algorithm | Best | Average | Worst |
|---|---|---|---|
| Bubble Sort | O(n) | O(n²) | O(n²) |
| Selection Sort | O(n²) | O(n²) | O(n²) |
| Insertion Sort | O(n) | O(n²) | O(n²) |
| Merge Sort | O(n log n) | O(n log n) | O(n log n) |
| Quick Sort | O(n log n) | O(n log n) | O(n²) |
| Heap Sort | O(n log n) | O(n log n) | O(n log n) |

## Built With

- **Python 3** using object-oriented, modular design
- **Tkinter Canvas** for all drawings and animations
- **Generators** to run sorting and searching step by step

## Author

**Hina Razaq**  
Department of Computing Engineering, University of Layyah  
Data Structures Project, 2026
