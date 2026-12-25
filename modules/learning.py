"""NODEXA - Learning: what we learned in this project (concepts, skills, journey)."""
import math
import tkinter as tk

from modules.common import (T, F, FM, ModuleBase, ChipGroup, rounded_rect, pill)

CONCEPTS = [
    ("Stack", "LIFO", "Last In, First Out data structure.",
     ["push, pop and peek in O(1)", "Overflow and underflow checks", "Used in undo, recursion, brackets"]),
    ("Queue", "FIFO", "First In, First Out: linear, circular, priority.",
     ["Enqueue at rear, dequeue from front", "Circular queue reuses freed slots", "Priority queue serves smallest P first"]),
    ("Linked List", "POINTERS", "Nodes connected by next pointers.",
     ["Insert at head in O(1)", "Search needs a walk: O(n)", "Memory view shows node addresses"]),
    ("Sorting", "6 ALGOS", "Arranging data in order.",
     ["Bubble, Selection, Insertion: O(n²)", "Merge, Quick, Heap: O(n log n)", "Counted comparisons, swaps and time"]),
    ("Searching", "2 ALGOS", "Finding a value inside data.",
     ["Linear search scans every item", "Binary search halves a sorted array", "O(n) versus O(log n)"]),
    ("Trees", "BST · AVL", "Hierarchical data with parent and child.",
     ["BST: smaller left, larger right", "AVL rotations keep balance -1..1", "In, Pre, Post, Level-order walks"]),
    ("Graphs", "BFS · DFS", "Vertices connected by edges.",
     ["Directed, undirected, weighted", "BFS, DFS and Dijkstra", "Adjacency list representation"]),
    ("Complexity", "BIG-O", "Measuring how work grows with n.",
     ["Best, average and worst case", "Time versus space complexity", "Checked with real run times"]),
]

PYTHON = [
    ("Tkinter Canvas", "GUI", "Drawing everything from code.",
     ["Ovals, polygons, lines and text", "Rounded boxes, arrows, animation", "Dark theme with colour blending"]),
    ("Events & Animation", "after()", "Making the screen react and move.",
     ["bind() for clicks, keys, mouse", "after() timer for step by step", "Pause, resume and speed control"]),
    ("OOP in Python", "CLASSES", "Reusable building blocks.",
     ["ModuleBase is the parent class", "Every module inherits the layout", "State kept inside each visualizer"]),
    ("Generators", "yield", "Algorithms that run one step at a time.",
     ["yield reports each compare/swap", "next() advances the animation", "Same code drives colours + counters"]),
    ("Project Structure", "PACKAGES", "Splitting code into files.",
     ["screens and modules folders", "__init__.py makes a package", "Imports between modules"]),
    ("Error Handling", "try / except", "Validating what the user types.",
     ["Rejects text where numbers needed", "Overflow and underflow messages", "Safe limits for sizes and values"]),
    ("Timing & Benchmarks", "perf_counter", "Measuring real execution time.",
     ["time.perf_counter() for accuracy", "Best of N runs reduces noise", "Compared theory with reality"]),
    ("Modules & Imports", "import", "Sharing code between files.",
     ["Common theme kept in common.py", "Each topic has its own file", "Classes imported where needed"]),
]

# Self-assessment: change these numbers to match yourself.
SKILLS = [
    ("Python programming", 85, "Syntax, functions, classes"),
    ("Tkinter GUI design", 80, "Canvas, widgets, events"),
    ("Data structures", 85, "Stack, queue, list, tree, graph"),
    ("Algorithms", 80, "Sorting, searching, BFS, DFS, Dijkstra"),
    ("Complexity analysis", 75, "Big-O, best / average / worst"),
    ("Problem solving", 80, "Breaking big tasks into steps"),
    ("Debugging", 70, "Reading errors and fixing them"),
    ("Presentation", 75, "Explaining the project to others"),
]

JOURNEY = [
    ("Requirements", "Collected the list from sir: sorting, stack, queue, linked list, trees, graph, complexity."),
    ("Project structure", "Planned folders: main.py, screens and modules."),
    ("Welcome screen & theme", "Animated welcome, dark purple theme and developer name."),
    ("Sorting & searching", "Six sorts and two searches with step by step animation and counters."),
    ("Stack, queue, linked list", "LIFO boxes, linear / circular / priority queues, memory view."),
    ("Trees & graphs", "BST, AVL, strict tree, traversals, directed / weighted graphs, BFS, DFS, Dijkstra."),
    ("Complexity, charts, performance", "Big-O tables, line and bar charts and a real speed test."),
    ("Testing & polish", "Fixed bugs, improved the look and prepared the final presentation."),
]


class LearningModule(ModuleBase):
    TITLE = "What We Learned"
    SUBTITLE = "Concepts, Python skills and the journey of this project."
    ICON = "learning"
    TABS = ["Concepts", "Python & Tkinter", "Skills", "Journey"]
    CH, GAP = 150, 14

    def build_controls(self, p):
        self.tab = "Concepts"
        self.scroll = 0
        s = self.section(p, "Sections")
        ChipGroup(s, self.TABS, self.set_tab, columns=2).pack(fill="x")
        tk.Label(p, text="Scroll the chart area with\nthe mouse wheel.", justify="left",
                 font=F(8), bg=T["panel"], fg=T["muted"]).pack(anchor="w", padx=16, pady=(10, 0))
        info = self.info_card(p, "Project facts")
        info.config(text="Developer  Hina Razaq\nUniversity Layyah\nSubject    Data Structures\nLanguage   Python 3\nGUI        Tkinter\nModules    11")

    def set_tab(self, name):
        self.tab = name
        self.scroll = 0
        self.redraw()

    def canvas_wheel(self, d):
        self.scroll += d * 50
        self.redraw()

    def _cols(self, w):
        return 3 if w > 1150 else 2

    def _content_h(self, w):
        if self.tab == "Concepts":
            items = CONCEPTS
        elif self.tab == "Python & Tkinter":
            items = PYTHON
        else:
            items = None
        if items is not None:
            rows = math.ceil(len(items) / self._cols(w))
            return 92 + rows * (self.CH + self.GAP) + 16
        if self.tab == "Skills":
            return 92 + len(SKILLS) * 54 + 16
        return 92 + len(JOURNEY) * 78 + 16

    def redraw(self):
        c = self.canvas
        w, h = self.bg_clear()
        self.max_scroll = max(0, self._content_h(w) - h)
        self.scroll = max(0, min(self.scroll, self.max_scroll))
        oy = 92 - self.scroll
        if self.tab == "Concepts":
            self._cards(c, w, h, oy, CONCEPTS)
        elif self.tab == "Python & Tkinter":
            self._cards(c, w, h, oy, PYTHON)
        elif self.tab == "Skills":
            self._skills(c, w, oy)
        else:
            self._journey(c, w, oy)
        # fixed header on top of the scrolling content
        c.create_rectangle(0, 0, w, 76, fill=T["canvas"], outline="")
        c.create_line(0, 76, w, 76, fill=T["border"])
        heads = {"Concepts": ("Data structure concepts", "Eight topics we studied and built in this project."),
                 "Python & Tkinter": ("Python and Tkinter skills", "The programming techniques used to build NODEXA."),
                 "Skills": ("Skill levels", "Self-assessment after finishing the project (edit in learning.py)."),
                 "Journey": ("Project journey", "From the first requirement list to the final presentation.")}
        t, s = heads[self.tab]
        c.create_text(24, 26, anchor="w", text=t, fill=T["accent"], font=F(14, "bold"))
        c.create_text(24, 52, anchor="w", text=s, fill=T["muted"], font=F(10))
        c.create_text(w - 24, 26, anchor="e", text="Hina Razaq", fill=T["text"], font=F(11, "bold"))
        c.create_text(w - 24, 48, anchor="e", text="Department of Computing Engineering", fill=T["muted"], font=F(9))

    def _cards(self, c, w, h, oy, items):
        cols = self._cols(w)
        gap = 14
        cw = (w - 48 - gap * (cols - 1)) / cols
        for i, (title, tag, desc, pts) in enumerate(items):
            r, cc = divmod(i, cols)
            x = 24 + cc * (cw + gap)
            y = oy + r * (self.CH + self.GAP)
            if y > h or y + self.CH < 70:
                continue
            rounded_rect(c, x, y, x + cw, y + self.CH, 16, fill=T["card"], outline=T["border"], width=2)
            c.create_oval(x + 14, y + 12, x + 44, y + 42, fill=T["primary_d"], outline=T["accent"], width=1)
            c.create_text(x + 29, y + 27, text=str(i + 1), fill="#FFFFFF", font=FM(11, "bold"))
            c.create_text(x + 56, y + 27, anchor="w", text=title, fill=T["text"], font=F(12, "bold"))
            pill(c, x + cw - 16 - (len(tag) * 7 + 18) / 2, y + 27, tag, T["card2"], T["accent"])
            c.create_text(x + 18, y + 58, anchor="w", text=desc, fill=T["muted"], font=F(9))
            for k, pt in enumerate(pts):
                yy = y + 88 + k * 20
                c.create_oval(x + 20, yy - 3, x + 26, yy + 3, fill=T["primary_l"], outline="")
                c.create_text(x + 36, yy, anchor="w", text=pt, fill=T["text"], font=F(9))

    def _skills(self, c, w, oy):
        x0, x1 = 270, w - 100
        for i, (name, pct, note) in enumerate(SKILLS):
            y = oy + i * 54
            c.create_text(28, y + 12, anchor="w", text=name, fill=T["text"], font=F(11, "bold"))
            c.create_text(28, y + 32, anchor="w", text=note, fill=T["muted"], font=F(8))
            rounded_rect(c, x0, y + 8, x1, y + 28, 10, fill=T["card"], outline=T["border"])
            rounded_rect(c, x0, y + 8, x0 + max(20, (x1 - x0) * pct / 100), y + 28, 10,
                         fill=T["primary"], outline="")
            c.create_text(w - 28, y + 18, anchor="e", text=f"{pct}%", fill=T["accent"], font=FM(12, "bold"))

    def _journey(self, c, w, oy):
        n = len(JOURNEY)
        c.create_line(46, oy + 16, 46, oy + (n - 1) * 78 + 16, fill=T["border"], width=3)
        for i, (title, desc) in enumerate(JOURNEY):
            y = oy + i * 78
            c.create_oval(30, y, 62, y + 32, fill=T["primary_d"], outline=T["accent"], width=2)
            c.create_text(46, y + 16, text=str(i + 1), fill="#FFFFFF", font=FM(12, "bold"))
            c.create_text(84, y + 8, anchor="w", text=title, fill=T["text"], font=F(12, "bold"))
            c.create_text(84, y + 32, anchor="nw", text=desc, fill=T["muted"], font=F(9), width=max(200, w - 260))
            pill(c, w - 56, y + 16, "DONE", T["success"], "#07241A")