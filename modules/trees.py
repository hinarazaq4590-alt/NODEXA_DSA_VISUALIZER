"""NODEXA - Trees: Binary Search Tree, AVL Tree and Strictly Binary Tree."""
import random
import tkinter as tk
from collections import deque

from modules.common import (T, F, FM, ModuleBase, GlowButton, ChipGroup,
                            styled_entry, value_box, stat_card)


class _Node:
    __slots__ = ("val", "left", "right", "h")

    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None
        self.h = 1


def _h(n):
    return n.h if n else 0


def _upd(n):
    n.h = 1 + max(_h(n.left), _h(n.right))


def _bf(n):
    return _h(n.left) - _h(n.right) if n else 0


def _rot_right(y):
    x = y.left
    y.left = x.right
    x.right = y
    _upd(y)
    _upd(x)
    return x


def _rot_left(x):
    y = x.right
    x.right = y.left
    y.left = x
    _upd(x)
    _upd(y)
    return y


def _height(n):
    return 0 if n is None else 1 + max(_height(n.left), _height(n.right))


def _is_strict(n):
    if n is None:
        return True
    if (n.left is None) != (n.right is None):
        return False
    return _is_strict(n.left) and _is_strict(n.right)


def _balanced(n):
    if n is None:
        return 0
    l, r = _balanced(n.left), _balanced(n.right)
    if l < 0 or r < 0 or abs(l - r) > 1:
        return -1
    return 1 + max(l, r)


HINTS = {
    "Binary": "Binary Search Tree: smaller values go left, larger go right.",
    "AVL": "Self-balancing BST. Rotations keep every balance factor in -1..1.",
    "Strict": "Every node has 0 or 2 children. Insert 'left, right' to expand a leaf (Parent optional).",
}
INFOS = {
    "Binary": "insert / search  O(log n) avg\n                 O(n) worst\ndelete  O(log n) avg\ntraversal  O(n)\nspace  O(n)",
    "AVL": "insert / delete / search\n  O(log n) always\nrotations: LL, RR, LR, RL\ntraversal  O(n)\nspace  O(n)",
    "Strict": "leaves = internal nodes + 1\nsearch  O(n)\nadd / remove pair  O(1)\ntraversal  O(n)\nspace  O(n)",
}


class TreeModule(ModuleBase):
    TITLE = "Trees"
    SUBTITLE = "Binary, AVL and Strictly Binary trees with insert, delete, search and traversals."
    ICON = "tree"
    MAXN = 15
    R = 22

    def build_controls(self, p):
        self.mode = "Binary"
        self.root = None
        self.count = 0
        self.cur = None
        self.visited = []
        self.found = None
        self.rots = []
        self.seq, self.si, self.on_done, self.label = [], 0, None, ""

        s = self.section(p, "Tree type")
        ChipGroup(s, ["Binary", "AVL", "Strict"], self.pick_mode, columns=3).pack(fill="x")
        self.hint = tk.Label(s, text=HINTS["Binary"], justify="left", wraplength=250, font=F(8),
                             bg=T["panel"], fg=T["muted"])
        self.hint.pack(anchor="w", pady=(6, 0))

        s = self.section(p, "Value  /  Parent (strict)")
        row = tk.Frame(s, bg=T["panel"])
        row.pack(fill="x")
        self.entry = styled_entry(row, 8)
        self.entry.pack(side="left", expand=True, fill="x", padx=(0, 4), ipady=6)
        self.parent_e = styled_entry(row, 5)
        self.parent_e.pack(side="left", expand=True, fill="x", ipady=6)
        self.parent_e.config(state="disabled")
        self.entry.bind("<Return>", lambda e: self.insert())

        s = self.section(p, "Operations")
        self.btn_row(s, [("Insert", self.insert, "primary"), ("Delete", self.delete, "danger")])
        self.btn_row(s, [("Search", self.search, "success"), ("Random", self.random_tree, "ghost"),
                         ("Clear", self.clear, "ghost")])

        s = self.section(p, "Traversals  (click to run)")
        ChipGroup(s, ["In-order", "Pre-order", "Post-order", "Level-order"],
                  self.traverse, columns=2).pack(fill="x")

        self.info = self.info_card(p)
        self.info.config(text=INFOS["Binary"])

    # -- helpers
    def pick_mode(self, name):
        self.mode = name
        self.hint.config(text=HINTS[name])
        self.info.config(text=INFOS[name])
        self.parent_e.config(state="normal" if name == "Strict" else "disabled")
        self.clear(quiet=True)
        self.log(f"{name} tree selected. Tree cleared.")
        self.redraw()

    def _val(self):
        try:
            v = int(self.entry.get())
        except ValueError:
            self.log("Enter a whole number between 0 and 999.", "warn")
            return None
        if not 0 <= v <= 999:
            self.log("Enter a number between 0 and 999.", "warn")
            return None
        return v

    def _reset_vis(self):
        self.cancel()
        self.cur, self.visited, self.found = None, [], None

    def _bfs(self):
        out = []
        if self.root:
            q = deque([self.root])
            while q:
                n = q.popleft()
                out.append(n)
                for ch in (n.left, n.right):
                    if ch:
                        q.append(ch)
        return out

    def _exists(self, v):
        return any(n.val == v for n in self._bfs())

    def _find(self, v):
        return next((n for n in self._bfs() if n.val == v), None)

    def _search_path(self, v):
        if self.mode == "Strict":
            out = []
            for n in self._bfs():
                out.append(n)
                if n.val == v:
                    break
            return out
        n, out = self.root, []
        while n:
            out.append(n)
            if v == n.val:
                break
            n = n.left if v < n.val else n.right
        return out

    def _unflash(self):
        self.found = None
        self.redraw()

    # -- AVL / BST recursion
    def _fix(self, n):
        _upd(n)
        b = _bf(n)
        if b > 1:
            if _bf(n.left) < 0:
                self.rots.append(f"LR rotation at {n.val}")
                n.left = _rot_left(n.left)
            else:
                self.rots.append(f"LL rotation at {n.val}")
            return _rot_right(n)
        if b < -1:
            if _bf(n.right) > 0:
                self.rots.append(f"RL rotation at {n.val}")
                n.right = _rot_right(n.right)
            else:
                self.rots.append(f"RR rotation at {n.val}")
            return _rot_left(n)
        return n

    def _ins(self, n, v):
        if n is None:
            return _Node(v)
        if v < n.val:
            n.left = self._ins(n.left, v)
        else:
            n.right = self._ins(n.right, v)
        return self._fix(n) if self.mode == "AVL" else n

    def _del(self, n, v):
        if n is None:
            return None
        if v < n.val:
            n.left = self._del(n.left, v)
        elif v > n.val:
            n.right = self._del(n.right, v)
        else:
            if n.left is None:
                return n.right
            if n.right is None:
                return n.left
            s = n.right
            while s.left:
                s = s.left
            n.val = s.val
            n.right = self._del(n.right, s.val)
        return self._fix(n) if self.mode == "AVL" else n

    # -- operations
    def insert(self):
        if self.mode == "Strict":
            self._strict_insert()
            return
        v = self._val()
        if v is None:
            return
        if self.count >= self.MAXN:
            self.log(f"Tree is full (max {self.MAXN} nodes for a clean view).", "err")
            return
        self._reset_vis()
        if self._exists(v):
            self.log(f"{v} already exists (values must be unique).", "warn")
            return
        self.rots = []
        self.root = self._ins(self.root, v)
        self.count += 1
        self.entry.delete(0, "end")
        self.found = self._find(v)
        msg = f"Inserted {v}."
        if self.rots:
            msg += "  Rebalanced: " + ", ".join(self.rots) + "."
        self.log(msg, "ok")
        self.redraw()
        self.schedule(1000, self._unflash)

    def _strict_insert(self):
        raw = [x for x in self.entry.get().replace(";", ",").split(",") if x.strip()]
        try:
            vals = [int(x) for x in raw]
        except ValueError:
            self.log("Enter whole numbers only, e.g.  12, 30", "warn")
            return
        if any(not 0 <= x <= 999 for x in vals) or len(set(vals)) != len(vals):
            self.log("Values must be unique numbers between 0 and 999.", "warn")
            return
        if any(self._exists(x) for x in vals):
            self.log("One of those values already exists in the tree.", "warn")
            return
        self._reset_vis()
        if self.root is None:
            if len(vals) != 1:
                self.log("Tree is empty: enter ONE value for the root.", "warn")
                return
            self.root = _Node(vals[0])
            self.count = 1
            self.found = self.root
            self.log(f"Root {vals[0]} created.", "ok")
        else:
            if len(vals) != 2:
                self.log("Enter TWO values: left, right (a strict node needs both children).", "warn")
                return
            if self.count + 2 > self.MAXN:
                self.log(f"Tree is full (max {self.MAXN} nodes).", "err")
                return
            pt = self.parent_e.get().strip()
            if pt:
                try:
                    par = self._find(int(pt))
                except ValueError:
                    par = None
                if par is None:
                    self.log("Parent value not found in the tree.", "err")
                    return
                if par.left or par.right:
                    self.log("Parent already has children. Choose a leaf node.", "err")
                    return
            else:
                par = next(n for n in self._bfs() if not n.left and not n.right)
            par.left, par.right = _Node(vals[0]), _Node(vals[1])
            self.count += 2
            self.found = par.left
            self.log(f"Added children {vals[0]} and {vals[1]} to node {par.val}.", "ok")
        self.entry.delete(0, "end")
        self.parent_e.delete(0, "end")
        self.redraw()
        self.schedule(1000, self._unflash)

    def delete(self):
        v = self._val()
        if v is None:
            return
        self._reset_vis()
        if self.mode == "Strict":
            self._strict_delete(v)
            return
        path = self._search_path(v)
        if not path or path[-1].val != v:
            self.log(f"{v} not found.", "err")
            return
        self.rots = []
        self.root = self._del(self.root, v)
        self.count -= 1
        self.entry.delete(0, "end")
        msg = f"Deleted {v}."
        if self.rots:
            msg += "  Rebalanced: " + ", ".join(self.rots) + "."
        self.log(msg, "warn")
        self.redraw()

    def _strict_delete(self, v):
        node = self._find(v)
        if node is None:
            self.log(f"{v} not found.", "err")
            return
        if node is self.root:
            if node.left or node.right:
                self.log("The root has children. Remove leaf pairs first.", "err")
                return
            self.root, self.count = None, 0
            self.log(f"Root {v} deleted.", "warn")
        else:
            par = next(n for n in self._bfs() if n.left is node or n.right is node)
            a, b = par.left, par.right
            if a.left or a.right or b.left or b.right:
                self.log("Only a pair of sibling LEAVES can be removed (keeps the tree strictly binary).", "err")
                return
            par.left = par.right = None
            self.count -= 2
            self.log(f"Removed leaves {a.val} and {b.val} (children of {par.val}).", "warn")
        self.entry.delete(0, "end")
        self.redraw()

    def search(self):
        v = self._val()
        if v is None:
            return
        if not self.root:
            self.log("Tree is empty.", "err")
            return
        path = self._search_path(v)
        hit = bool(path) and path[-1].val == v

        def done():
            self.visited = list(path)
            if hit:
                self.found = path[-1]
                self.log(f"Found {v} after {len(path)} comparison(s).", "ok")
            else:
                self.log(f"{v} not found ({len(path)} comparison(s)).", "err")

        self._play(path, "Search path", done)

    def random_tree(self):
        self.clear(quiet=True)
        self.rots = []
        if self.mode == "Strict":
            vals = random.sample(range(1, 100), 9)
            self.root = _Node(vals.pop())
            self.count = 1
            for _ in range(4):
                leaf = next(n for n in self._bfs() if not n.left and not n.right)
                leaf.left, leaf.right = _Node(vals.pop()), _Node(vals.pop())
                self.count += 2
        else:
            for v in random.sample(range(1, 100), 9):
                self.root = self._ins(self.root, v)
                self.count += 1
        self.log(f"Random {self.mode} tree generated.", "ok")
        self.redraw()

    def clear(self, quiet=False):
        self._reset_vis()
        self.root, self.count = None, 0
        if not quiet:
            self.log("Tree cleared.")
            self.redraw()

    # -- traversals
    def traverse(self, kind):
        if not self.root:
            self.log("Tree is empty.", "err")
            return
        out = []

        def ino(n):
            if n:
                ino(n.left)
                out.append(n)
                ino(n.right)

        def pre(n):
            if n:
                out.append(n)
                pre(n.left)
                pre(n.right)

        def post(n):
            if n:
                post(n.left)
                post(n.right)
                out.append(n)

        if kind == "In-order":
            ino(self.root)
        elif kind == "Pre-order":
            pre(self.root)
        elif kind == "Post-order":
            post(self.root)
        else:
            out = self._bfs()

        def done():
            self.visited = list(out)
            self.log(f"{kind}: " + ", ".join(str(n.val) for n in out), "ok")

        self._play(out, kind, done)

    def _play(self, seq, label, on_done):
        self._reset_vis()
        self.seq, self.si, self.label, self.on_done = seq, 0, label, on_done
        self._step()

    def _step(self):
        if self.si >= len(self.seq):
            self.cur = None
            if self.on_done:
                self.on_done()
            self.redraw()
            return
        self.cur = self.seq[self.si]
        self.visited = self.seq[:self.si]
        self.si += 1
        self.log(f"{self.label}: visiting {self.cur.val}")
        self.redraw()
        self.schedule(650, self._step)

    # -- drawing
    def _layout(self):
        pos, counter, maxd = {}, [0], [0]

        def walk(n, d):
            if not n:
                return
            walk(n.left, d + 1)
            pos[n] = (counter[0], d)
            counter[0] += 1
            maxd[0] = max(maxd[0], d)
            walk(n.right, d + 1)

        walk(self.root, 0)
        return pos, counter[0], maxd[0]

    def redraw(self):
        c = self.canvas
        w, h = self.bg_clear()
        title = {"Binary": "BINARY SEARCH TREE", "AVL": "AVL TREE (SELF-BALANCING)",
                 "Strict": "STRICTLY BINARY TREE"}[self.mode]
        c.create_text(24, 22, anchor="w", text=title, fill=T["accent"], font=F(12, "bold"))
        nodes = self._bfs()
        leaves = sum(1 for n in nodes if not n.left and not n.right)
        if self.mode == "AVL":
            f_label, f_ok = "Balanced", _balanced(self.root) >= 0
        else:
            f_label, f_ok = "Strict", _is_strict(self.root)
        x = 24
        for label, val, col in (("Nodes", len(nodes), T["accent"]), ("Height", _height(self.root), T["info"]),
                                ("Leaves", leaves, T["warn"]),
                                (f_label, "Yes" if f_ok else "No", T["success"] if f_ok else T["danger"])):
            stat_card(c, x, 40, 104, label, val, col)
            x += 114

        if not self.root:
            msg = "Tree is empty. Enter ONE value for the root, then 'left, right' pairs." \
                if self.mode == "Strict" else "Tree is empty. Insert a value to begin."
            c.create_text(w / 2, h / 2, text=msg, fill=T["dim"], font=F(13, "bold"))
            return
        pos, n, maxd = self._layout()
        sp = min(66, (w - 120) / max(n - 1, 1))
        x0 = (w - (n - 1) * sp) / 2
        lvl = min(88, (h - 250) / max(maxd, 1))
        xy = {nd: (x0 + i * sp, 135 + d * lvl) for nd, (i, d) in pos.items()}
        vis = set(self.visited) | ({self.cur} if self.cur else set())

        for nd, (px, py) in xy.items():
            for ch in (nd.left, nd.right):
                if ch:
                    cx, cy = xy[ch]
                    hot = nd in vis and ch in vis
                    c.create_line(px, py, cx, cy, fill=T["primary_l"] if hot else "#4B3490",
                                  width=3 if hot else 2)
        R = self.R
        for nd, (px, py) in xy.items():
            fill, out, fg, wd = T["card2"], T["primary"], T["text"], 2
            if nd in self.visited:
                fill, out = "#3B2A7A", T["primary_l"]
            if nd is self.cur:
                fill, out, fg, wd = T["primary_d"], T["accent"], "#FFFFFF", 3
                c.create_oval(px - R - 6, py - R - 6, px + R + 6, py + R + 6, outline=T["primary_l"], width=1)
            if nd is self.found:
                fill, out, fg, wd = "#0F6B4F", T["success"], "#FFFFFF", 3
            c.create_oval(px - R, py - R, px + R, py + R, fill=fill, outline=out, width=wd)
            c.create_text(px, py, text=str(nd.val), fill=fg, font=FM(11, "bold"))
            if self.mode == "AVL":
                b = _bf(nd)
                c.create_text(px, py + R + 11, text=f"bf {b:+d}", font=FM(8, "bold"),
                              fill=T["success"] if abs(b) <= 1 else T["danger"])

        seq = [m.val for m in self.visited] + ([self.cur.val] if self.cur else [])
        if seq:
            c.create_text(24, h - 40, anchor="w", text=f"{self.label}:", fill=T["primary_l"], font=F(9, "bold"))
            for i, v in enumerate(seq[:16]):
                xl = 130 + i * 38
                value_box(c, xl, h - 54, xl + 32, h - 26, v,
                          "active" if i == len(seq) - 1 and self.cur else "visited", FM(9, "bold"), 6)