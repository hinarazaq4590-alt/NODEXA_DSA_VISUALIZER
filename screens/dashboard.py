"""NODEXA - dashboard: top bar, folder-style explorer sidebar, home cards, footer."""
import tkinter as tk

from modules.common import (T, F, FM, GlowButton, rounded_rect, draw_icon)
from modules.sorting import SortingModule
from modules.searching import SearchingModule
from modules.stack import StackModule
from modules.queue import QueueModule
from modules.linked_list import LinkedListModule
from modules.trees import TreeModule
from modules.graph import GraphModule
from modules.complexity import ComplexityModule
from modules.charts import ChartModule
from modules.performance import PerformanceModule
from modules.learning import LearningModule

DEVELOPER = "Hina Razaq"

# (key, title, description, tags, class)
MODULES = [
    ("sorting", "Sorting", "Bubble, Selection, Insertion, Merge, Quick and Heap sort.",
     ["6 algorithms", "Swaps", "Time"], SortingModule),
    ("searching", "Searching", "Linear and Binary search, step by step.",
     ["Linear", "Binary"], SearchingModule),
    ("stack", "Stack", "Push, pop and peek with LIFO boxes.",
     ["LIFO", "Push", "Pop"], StackModule),
    ("queue", "Queue", "Linear, Circular and Priority queues with front and rear.",
     ["Linear", "Circular", "Priority"], QueueModule),
    ("linked_list", "Linked List", "Nodes, pointers and real memory addresses.",
     ["Singly", "Memory view"], LinkedListModule),
    ("tree", "Trees", "Binary, AVL and strictly binary trees with traversals.",
     ["Binary", "AVL", "Strict"], TreeModule),
    ("graph", "Graphs", "Directed, undirected and weighted graphs. BFS, DFS, Dijkstra.",
     ["Directed", "Weighted", "BFS/DFS"], GraphModule),
    ("complexity", "Complexity", "Best, average, worst, space, swaps, comparisons and timing.",
     ["Big-O", "Benchmark"], ComplexityModule),
    ("chart", "Charts", "Growth curves and measured line and bar charts of the algorithms.",
     ["Growth", "Line", "Bar"], ChartModule),
    ("performance", "Performance", "Real speed test of every data structure and sort.",
     ["Speed test", "Ranking"], PerformanceModule),
    ("learning", "Learning", "What we learned: concepts, Python skills and project journey.",
     ["Concepts", "Skills", "Journey"], LearningModule),
]
CLASSES = {m[0]: m[4] for m in MODULES}

# explorer tree: (folder id, folder label, [module keys])
FOLDERS = [
    ("overview", "Overview", ["home"]),
    ("linear", "Linear Structures", ["stack", "queue", "linked_list"]),
    ("algorithms", "Algorithms", ["sorting", "searching"]),
    ("nonlinear", "Non-Linear", ["tree", "graph"]),
    ("analysis", "Analysis", ["complexity", "chart", "performance"]),
    ("learn", "Learning", ["learning"]),
]
FILES = {
    "home": "dashboard.py", "stack": "stack.py", "queue": "queue.py",
    "linked_list": "linked_list.py", "sorting": "sorting.py", "searching": "searching.py",
    "tree": "trees.py", "graph": "graph.py", "complexity": "complexity.py",
    "chart": "charts.py", "performance": "performance.py", "learning": "learning.py",
}


def folder_label(key):
    for _fid, label, keys in FOLDERS:
        if key in keys:
            return label
    return ""


def wheel_dir(e):
    """Return -1 (up) or 1 (down) for Windows / macOS / Linux wheel events."""
    num = getattr(e, "num", None)
    if num == 4:
        return -1
    if num == 5:
        return 1
    return -1 if e.delta > 0 else 1


# ------------------------------------------------------------------ top bar
class TopBar(tk.Canvas):
    def __init__(self, parent):
        super().__init__(parent, height=62, bg=T["panel"], highlightthickness=0)
        self.crumb = "Dashboard"
        self.bind("<Configure>", lambda e: self.draw())

    def set_crumb(self, text):
        self.crumb = text
        self.draw()

    def draw(self):
        self.delete("all")
        w = self.winfo_width()
        if w < 200:
            return
        self.create_line(0, 61, w, 61, fill=T["border"])
        self.create_text(20, 24, anchor="w", text="NODEXA", font=F(15, "bold"), fill=T["text"])
        self.create_text(20, 43, anchor="w", text="DS & Algorithms Visualizer", font=F(8), fill=T["muted"])
        self.create_text(250, 31, anchor="w", text=self.crumb, font=F(10, "bold"), fill=T["accent"])
        # right side: name chip
        x2 = w - 16
        x1 = x2 - 176
        rounded_rect(self, x1, 12, x2, 50, 19, fill=T["card"], outline=T["primary"], width=2)
        self.create_oval(x1 + 5, 17, x1 + 39, 45, fill=T["primary_d"], outline=T["accent"], width=1)
        self.create_text(x1 + 22, 31, text="HR", fill="#FFFFFF", font=F(9, "bold"))
        self.create_text(x1 + 48, 31, anchor="w", text=DEVELOPER, fill=T["text"], font=F(11, "bold"))


# ------------------------------------------------------------------- footer
class Footer(tk.Canvas):
    def __init__(self, parent):
        super().__init__(parent, height=26, bg=T["panel"], highlightthickness=0)
        self.bind("<Configure>", lambda e: self.draw())

    def draw(self):
        self.delete("all")
        w = self.winfo_width()
        self.create_line(0, 0, w, 0, fill=T["border"])
        self.create_text(18, 13, anchor="w", fill=T["muted"], font=F(8),
                         text=f"© 2026 NODEXA   •   Developed by {DEVELOPER}   •   "
                              "Department of Computing Engineering, University of Layyah")
        self.create_text(w - 18, 13, anchor="e", text="Python + Tkinter", fill=T["dim"], font=F(8))


# ------------------------------------------------------------------ sidebar
class SideTree(tk.Canvas):
    """Explorer-style sidebar: folders (click to open/close) with files underneath.
    Scrolls with the mouse wheel when the list is taller than the window."""
    ROW, TOP = 30, 8

    def __init__(self, parent, on_open):
        super().__init__(parent, width=204, bg=T["panel"], highlightthickness=0, cursor="hand2")
        self.on_open = on_open
        self.active = "home"
        self.expanded = {f[0]: True for f in FOLDERS}
        self.hover = -1
        self.rows = []
        self.offset = 0
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", lambda e: self._set_hover(-1))
        self.bind("<Button-1>", self._click)
        self.bind("<Configure>", lambda e: self._layout())
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind(ev, self._wheel)
        self._layout()

    # -- scrolling
    def _content_h(self):
        return self.TOP * 2 + len(self.rows) * self.ROW

    def _max_off(self):
        return max(0, self._content_h() - self.winfo_height())

    def _wheel(self, e):
        self.offset = max(0, min(self.offset + wheel_dir(e) * 45, self._max_off()))
        self.draw()

    # -- rows
    def _layout(self):
        self.rows = []
        for fid, label, keys in FOLDERS:
            self.rows.append(("folder", fid, label, len(keys)))
            if self.expanded[fid]:
                for k in keys:
                    self.rows.append(("file", k, FILES[k], 0))
        self.offset = max(0, min(self.offset, self._max_off()))
        self.draw()

    def _row_at(self, y):
        i = int((y + self.offset - self.TOP) // self.ROW)
        return i if 0 <= i < len(self.rows) else -1

    def _set_hover(self, i):
        if i != self.hover:
            self.hover = i
            self.draw()

    def _motion(self, e):
        self._set_hover(self._row_at(e.y))

    def _click(self, e):
        i = self._row_at(e.y)
        if i < 0:
            return
        kind, ident = self.rows[i][0], self.rows[i][1]
        if kind == "folder":
            self.expanded[ident] = not self.expanded[ident]
            self._layout()
        else:
            self.on_open(ident)

    def set_active(self, key):
        self.active = key
        for fid, _label, keys in FOLDERS:
            if key in keys:
                self.expanded[fid] = True
        self._layout()

    def draw(self):
        self.delete("all")
        w = self.winfo_width()
        if w < 50:
            w = 204
        H = self.winfo_height()
        for i, (kind, ident, label, count) in enumerate(self.rows):
            y = self.TOP + i * self.ROW - self.offset
            if y + self.ROW < 0 or y > H:
                continue
            cy = y + self.ROW / 2
            hov = i == self.hover
            if kind == "folder":
                if hov:
                    rounded_rect(self, 4, y + 2, w - 10, y + self.ROW - 2, 8, fill=T["card"], outline="")
                if self.expanded[ident]:
                    self.create_polygon(10, cy - 3, 20, cy - 3, 15, cy + 4, fill=T["muted"], outline="")
                else:
                    self.create_polygon(12, cy - 5, 12, cy + 5, 19, cy, fill=T["muted"], outline="")
                draw_icon(self, "folder", 37, cy, 8, T["primary_l"])
                self.create_text(54, cy, anchor="w", text=label, fill=T["accent"], font=F(10, "bold"))
                self.create_text(w - 22, cy, anchor="e", text=str(count), fill=T["dim"], font=FM(9))
            else:
                active = ident == self.active
                self.create_line(24, y, 24, y + self.ROW, fill=T["border"])
                if active:
                    rounded_rect(self, 34, y + 2, w - 10, y + self.ROW - 2, 8, fill=T["primary_d"], outline="")
                elif hov:
                    rounded_rect(self, 34, y + 2, w - 10, y + self.ROW - 2, 8, fill=T["card2"], outline="")
                col = "#FFFFFF" if active else (T["text"] if hov else T["muted"])
                draw_icon(self, ident, 52, cy, 7, col)
                self.create_text(70, cy, anchor="w", text=label, fill=col,
                                 font=F(10, "bold" if active else "normal"))
        # thin scroll indicator on the right edge
        mo = self._max_off()
        if mo > 0 and H > 20:
            ch = self._content_h()
            th = max(24, H * H / ch)
            ty = (H - th) * self.offset / mo
            rounded_rect(self, w - 6, ty + 2, w - 2, ty + th - 2, 2, fill=T["primary_d"], outline="")


# -------------------------------------------------------------------- cards
class ModuleCard(tk.Canvas):
    def __init__(self, parent, index, key, title, desc, tags, command):
        super().__init__(parent, height=146, bg=T["bg"], highlightthickness=0, cursor="hand2")
        self.index, self.key, self.title, self.desc = index, key, title, desc
        self.tags, self.command = tags, command
        self.hover = False
        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Enter>", lambda e: self._h(True))
        self.bind("<Leave>", lambda e: self._h(False))
        self.bind("<Button-1>", lambda e: self.command(self.key))

    def _h(self, v):
        self.hover = v
        self.draw()

    def draw(self):
        self.delete("all")
        w = self.winfo_width()
        if w < 20:
            return
        hv = self.hover
        rounded_rect(self, 3, 3, w - 3, 142, 18, fill=T["hover"] if hv else T["card"],
                     outline=T["primary"] if hv else T["border"], width=2)
        rounded_rect(self, 16, 16, 60, 60, 12, fill=T["primary_d"] if hv else T["card2"], outline="")
        draw_icon(self, self.key, 38, 38, 12, "#FFFFFF" if hv else T["accent"])
        self.create_text(w - 20, 26, anchor="e", text=f"{self.index:02d}", fill=T["dim"], font=FM(11, "bold"))
        self.create_text(18, 76, anchor="w", text=self.title, fill=T["text"], font=F(12, "bold"))
        self.create_text(18, 90, anchor="nw", text=self.desc, fill=T["muted"], font=F(8), width=w - 36)
        x = 18
        for t in self.tags:
            wp = len(t) * 6.4 + 16
            if x + wp > w - 12:
                break
            rounded_rect(self, x, 120, x + wp, 136, 8, fill=T["card2"], outline=T["border"])
            self.create_text(x + wp / 2, 128, text=t, fill=T["accent"], font=F(7, "bold"))
            x += wp + 6


# --------------------------------------------------------------- home page
class HomeView(tk.Frame):
    """Dashboard home: banner + module cards. Scrolls with the mouse wheel."""

    def __init__(self, parent, open_cb):
        super().__init__(parent, bg=T["bg"])
        self.cv = tk.Canvas(self, bg=T["bg"], highlightthickness=0, yscrollincrement=20)
        self.cv.pack(fill="both", expand=True)
        page = tk.Frame(self.cv, bg=T["bg"])
        self._win = self.cv.create_window(0, 0, window=page, anchor="nw")
        self._page = page
        page.bind("<Configure>", self._sync)
        self.cv.bind("<Configure>", self._sync)

        pad = tk.Frame(page, bg=T["bg"])
        pad.pack(fill="both", expand=True, padx=26, pady=12)

        tk.Label(pad, text="Dashboard", font=F(20, "bold"), bg=T["bg"], fg=T["text"]).pack(anchor="w")
        ban = tk.Canvas(pad, height=86, bg=T["bg"], highlightthickness=0)
        ban.pack(fill="x", pady=(8, 10))

        def draw_banner(_e=None):
            ban.delete("all")
            w = ban.winfo_width()
            rounded_rect(ban, 2, 2, w - 2, 84, 18, fill="#241258", outline=T["primary_d"], width=2)
            ban.create_text(26, 30, anchor="w", text="Data Structures & Algorithms Lab",
                            fill="#FFFFFF", font=F(16, "bold"))
            ban.create_text(26, 58, anchor="w",
                            text="Visualize, benchmark and learn. Pick a module below or use the explorer on the left.",
                            fill=T["accent"], font=F(10))
            x = w - 24
            stats = [(str(len(MODULES)), "MODULES"), ("25+", "ALGORITHMS"), ("Live", "ANIMATIONS")]
            for big, small in reversed(stats):
                x1 = x - 112
                rounded_rect(ban, x1, 14, x, 70, 12, fill=T["card"], outline=T["border"])
                ban.create_text((x1 + x) / 2, 34, text=big, fill=T["text"], font=F(15, "bold"))
                ban.create_text((x1 + x) / 2, 55, text=small, fill=T["muted"], font=F(7, "bold"))
                x = x1 - 10

        ban.bind("<Configure>", draw_banner)

        grid = tk.Frame(pad, bg=T["bg"])
        grid.pack(fill="both", expand=True)
        for c in range(4):
            grid.columnconfigure(c, weight=1, uniform="card")
        for i, (key, title, desc, tags, _cls) in enumerate(MODULES):
            ModuleCard(grid, i + 1, key, title, desc, tags, open_cb).grid(
                row=i // 4, column=i % 4, sticky="nsew", padx=6, pady=5)

        self._bind_wheel(self.cv)
        self._bind_wheel(page)

    def _sync(self, _e=None):
        w = self.cv.winfo_width()
        self.cv.itemconfig(self._win, width=w)
        rh = self._page.winfo_reqheight()
        self.cv.configure(scrollregion=(0, 0, w, rh))
        if rh <= self.cv.winfo_height():
            self.cv.yview_moveto(0)

    def _wheel(self, e):
        if self._page.winfo_reqheight() <= self.cv.winfo_height():
            return
        self.cv.yview_scroll(wheel_dir(e) * 3, "units")

    def _bind_wheel(self, widget):
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            widget.bind(ev, self._wheel, add="+")
        for ch in widget.winfo_children():
            self._bind_wheel(ch)


# --------------------------------------------------------------- dashboard
class Dashboard(tk.Frame):
    def __init__(self, parent, on_logout):
        super().__init__(parent, bg=T["bg"])
        self.view = None

        self.topbar = TopBar(self)
        self.topbar.pack(fill="x")
        Footer(self).pack(side="bottom", fill="x")

        side = tk.Frame(self, bg=T["panel"], width=214, highlightthickness=1,
                        highlightbackground=T["border"])
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        GlowButton(side, "Exit to Welcome", on_logout, "ghost").pack(side="bottom", fill="x", padx=14, pady=12)
        tk.Label(side, text="EXPLORER", font=F(8, "bold"), bg=T["panel"], fg=T["primary_l"]).pack(
            anchor="w", padx=18, pady=(14, 0))
        tk.Label(side, text="NODEXA  /  project", font=F(9, "bold"), bg=T["panel"], fg=T["text"]).pack(
            anchor="w", padx=18, pady=(2, 4))
        self.tree = SideTree(side, self.open)
        self.tree.pack(fill="both", expand=True, padx=4, pady=(0, 6))

        self.content = tk.Frame(self, bg=T["bg"])
        self.content.pack(side="left", fill="both", expand=True)
        self.open("home")

    def open(self, key):
        if self.view is not None:
            self.view.destroy()
        if key == "home":
            self.view = HomeView(self.content, self.open)
        else:
            self.view = CLASSES[key](self.content)
        crumb = f"Home   /   {folder_label(key)}   /   {FILES[key]}"
        self.topbar.set_crumb(crumb)
        self.view.pack(fill="both", expand=True)
        self.tree.set_active(key)