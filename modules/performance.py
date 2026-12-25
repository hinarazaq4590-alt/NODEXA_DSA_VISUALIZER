"""NODEXA - Performance: real timing of data-structure operations and sorting algorithms."""
import math
import random
import time
from collections import deque

from modules.common import (T, F, FM, ModuleBase, GlowButton, ChipGroup, styled_entry,
                            rounded_rect, blend, stat_card)
from modules.complexity import SORTERS, _bench_array, cx_color


# ------------------------------------------------ tiny data structures
class _LNode:
    __slots__ = ("val", "next")

    def __init__(self, val, nxt=None):
        self.val = val
        self.next = nxt


class _BNode:
    __slots__ = ("val", "left", "right")

    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None


class _ANode:
    __slots__ = ("val", "left", "right", "h")

    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None
        self.h = 1


def _bst_insert(root, v):
    node = _BNode(v)
    if root is None:
        return node
    p = root
    while True:
        if v < p.val:
            if p.left is None:
                p.left = node
                return root
            p = p.left
        else:
            if p.right is None:
                p.right = node
                return root
            p = p.right


def _ah(n):
    return n.h if n else 0


def _aupd(n):
    n.h = 1 + max(_ah(n.left), _ah(n.right))


def _arr(y):
    x = y.left
    y.left = x.right
    x.right = y
    _aupd(y)
    _aupd(x)
    return x


def _arl(x):
    y = x.right
    x.right = y.left
    y.left = x
    _aupd(x)
    _aupd(y)
    return y


def _avl_insert(n, v):
    if n is None:
        return _ANode(v)
    if v < n.val:
        n.left = _avl_insert(n.left, v)
    else:
        n.right = _avl_insert(n.right, v)
    _aupd(n)
    b = _ah(n.left) - _ah(n.right)
    if b > 1:
        if _ah(n.left.left) < _ah(n.left.right):
            n.left = _arl(n.left)
        return _arr(n)
    if b < -1:
        if _ah(n.right.right) < _ah(n.right.left):
            n.right = _arr(n.right)
        return _arl(n)
    return n


# ------------------------------------------------ test makers: return (ops, run)
def mk_stack(n, data):
    def run():
        s = []
        for v in data:
            s.append(v)
        while s:
            s.pop()
    return 2 * n, run


def mk_queue(n, data):
    def run():
        q = deque()
        for v in data:
            q.append(v)
        while q:
            q.popleft()
    return 2 * n, run


def mk_ll_insert(n, data):
    def run():
        head = None
        for v in data:
            head = _LNode(v, head)
    return n, run


def mk_ll_search(n, data):
    head = None
    for v in data:
        head = _LNode(v, head)
    targets = random.sample(data, min(n, 200))

    def run():
        for t in targets:
            p = head
            while p is not None and p.val != t:
                p = p.next
    return len(targets), run


def mk_arr_search(n, data):
    targets = random.sample(data, min(n, 200))

    def run():
        for t in targets:
            for x in data:
                if x == t:
                    break
    return len(targets), run


def mk_bin_search(n, data):
    arr = sorted(data)

    def run():
        for t in data:
            lo, hi = 0, len(arr) - 1
            while lo <= hi:
                mid = (lo + hi) // 2
                if arr[mid] == t:
                    break
                if arr[mid] < t:
                    lo = mid + 1
                else:
                    hi = mid - 1
    return n, run


def mk_bst_insert(n, data):
    def run():
        root = None
        for v in data:
            root = _bst_insert(root, v)
    return n, run


def mk_bst_search(n, data):
    root = None
    for v in data:
        root = _bst_insert(root, v)

    def run():
        for t in data:
            p = root
            while p is not None and p.val != t:
                p = p.left if t < p.val else p.right
    return n, run


def mk_avl_insert(n, data):
    def run():
        root = None
        for v in data:
            root = _avl_insert(root, v)
    return n, run


def mk_bfs(n, data):
    rng = random.Random(3)
    adj = [[] for _ in range(n)]
    for _ in range(3 * n):
        a, b = rng.randrange(n), rng.randrange(n)
        if a != b:
            adj[a].append(b)
            adj[b].append(a)

    def run():
        seen = [False] * n
        seen[0] = True
        q = deque([0])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    q.append(v)
    return n + sum(len(a) for a in adj), run


TESTS = [
    ("Stack push + pop", "O(1)", mk_stack),
    ("Queue enqueue + dequeue", "O(1)", mk_queue),
    ("Linked list insert head", "O(1)", mk_ll_insert),
    ("Linked list search", "O(n)", mk_ll_search),
    ("Array linear search", "O(n)", mk_arr_search),
    ("Array binary search", "O(log n)", mk_bin_search),
    ("BST insert", "O(log n)", mk_bst_insert),
    ("BST search", "O(log n)", mk_bst_search),
    ("AVL insert", "O(log n)", mk_avl_insert),
    ("Graph BFS (V + E)", "O(V+E)", mk_bfs),
]
SORT_AVG = {"Bubble": "O(n²)", "Selection": "O(n²)", "Insertion": "O(n²)",
            "Merge": "O(n log n)", "Quick": "O(n log n)", "Heap": "O(n log n)"}


def _best(run, reps=3):
    best = 1e18
    for _ in range(reps):
        t0 = time.perf_counter()
        run()
        best = min(best, time.perf_counter() - t0)
    return best * 1000


def _count(v):
    return f"{v:,}"


class PerformanceModule(ModuleBase):
    TITLE = "Performance"
    SUBTITLE = "Real speed test: which data structure operation and which sort is fastest on your computer?"
    ICON = "performance"

    def build_controls(self, p):
        self.view = "Data Structures"
        self.n = 5000
        self.rows = []
        self.total_ms = 0.0
        self._key = None
        self._busy = False

        s = self.section(p, "Test")
        self.chips = ChipGroup(s, ["Data Structures", "Sorting"], self.set_view, columns=1)
        self.chips.pack(fill="x")

        s = self.section(p, "Input size n  (100 - 20,000)")
        self.entry = styled_entry(s, 10, "5000")
        self.entry.pack(fill="x", ipady=6)
        self.entry.bind("<Return>", lambda e: self.run())
        ChipGroup(s, ["1,000", "5,000", "10,000", "20,000"], self.preset, columns=2, default=1).pack(
            fill="x", pady=(6, 0))

        s = self.section(p, "Run")
        GlowButton(s, "▶  Run Speed Test", self.run).pack(fill="x")

        info = self.info_card(p, "How it works")
        info.config(text="Every test runs 3 times;\nthe best time is shown.\nRank 1 = fastest per\noperation.\nSorting test is capped\nat n = 2,000.")

    def preset(self, text):
        self.entry.delete(0, "end")
        self.entry.insert(0, text.replace(",", ""))
        self.run()

    def set_view(self, v):
        self.view = v
        self.redraw()

    def run(self):
        try:
            n = int(self.entry.get().replace(",", "").strip())
        except ValueError:
            self.log("Enter a whole number for n.", "err")
            return
        if not 100 <= n <= 20000:
            self.log("n must be between 100 and 20,000.", "err")
            return
        self.n = n
        self._key = None
        self.redraw()

    # -- measuring
    def _measure(self):
        t_all = time.perf_counter()
        rows = []
        if self.view == "Data Structures":
            data = list(range(self.n))
            random.Random(11).shuffle(data)
            for name, cx, mk in TESTS:
                ops, run = mk(self.n, data)
                ms = _best(run)
                us = ms * 1000 / ops
                rows.append((name, cx, _count(ops), f"{ms:.2f} ms", us, f"{us:.3f} µs/op"))
        else:
            m = min(self.n, 2000)
            arr = _bench_array(m, "Average")
            for name, fn in SORTERS.items():
                cmp_, swp = fn(list(arr))
                ms = _best(lambda f=fn: f(list(arr)), 2)
                rows.append((name + " Sort", SORT_AVG[name], _count(cmp_), _count(swp), ms,
                             "<0.01 ms" if ms < 0.01 else f"{ms:.2f} ms"))
        self.rows = rows
        self.total_ms = (time.perf_counter() - t_all) * 1000
        self._key = (self.view, self.n)

    # -- drawing
    def redraw(self):
        if self._busy:
            return
        c = self.canvas
        w, h = self.bg_clear()
        if self._key != (self.view, self.n):
            self._busy = True
            c.create_text(w / 2, h / 2, text="Running speed test...", fill=T["accent"], font=F(14, "bold"))
            c.update_idletasks()
            try:
                self._measure()
            finally:
                self._busy = False
            w, h = self.bg_clear()
            self.log(f"Speed test finished in {self.total_ms / 1000:.1f} s.", "ok")

        n_used = self.n if self.view == "Data Structures" else min(self.n, 2000)
        c.create_text(24, 22, anchor="w", fill=T["accent"], font=F(13, "bold"),
                      text="Data structure operations" if self.view == "Data Structures" else "Sorting algorithms")
        ranked = sorted(self.rows, key=lambda r: r[4])
        short = lambda s: s if len(s) <= 15 else s[:14] + "…"
        stat_card(c, 24, 40, 150, "Fastest", short(ranked[0][0]), T["success"])
        stat_card(c, 184, 40, 150, "Slowest", short(ranked[-1][0]), T["danger"])
        stat_card(c, 344, 40, 110, "n", f"{n_used:,}", T["accent"])
        stat_card(c, 464, 40, 130, "Test time", f"{self.total_ms / 1000:.1f} s", T["warn"])

        if self.view == "Data Structures":
            heads = ("Operation", "Complexity", "Operations", "Total time", "Time per operation")
        else:
            heads = ("Algorithm", "Average case", "Comparisons", "Swaps / writes", "Execution time")
        self._table(c, w, h, heads, ranked, 112)

    def _table(self, c, w, h, heads, rows, top):
        mx = max(r[4] for r in rows) or 1e-9
        xb, xc1, xc2 = w * 0.34, w * 0.50, w * 0.60
        xb0, xb1 = w * 0.63, w - 150
        rounded_rect(c, 16, top, w - 16, top + 28, 8, fill=T["card2"], outline="")
        c.create_text(66, top + 14, anchor="w", text=heads[0], fill=T["accent"], font=F(9, "bold"))
        c.create_text(xb, top + 14, text=heads[1], fill=T["accent"], font=F(9, "bold"))
        c.create_text(xc1, top + 14, anchor="e", text=heads[2], fill=T["accent"], font=F(9, "bold"))
        c.create_text(xc2, top + 14, anchor="e", text=heads[3], fill=T["accent"], font=F(9, "bold"))
        c.create_text(xb0, top + 14, anchor="w", text=heads[4], fill=T["accent"], font=F(9, "bold"))
        rh = min(46, (h - top - 80) / max(len(rows), 1))
        for i, (name, cx, c1, c2, val, vtxt) in enumerate(rows):
            y = top + 38 + i * rh
            cy = y + rh / 2 - 2
            c.create_line(24, y + rh - 3, w - 24, y + rh - 3, fill=T["guide"])
            medal = T["warn"] if i == 0 else T["card2"]
            c.create_oval(30, cy - 13, 56, cy + 13, fill=medal, outline=T["primary_l"], width=1)
            c.create_text(43, cy, text=str(i + 1), fill="#2A1A00" if i == 0 else T["text"], font=FM(10, "bold"))
            c.create_text(66, cy, anchor="w", text=name, fill=T["text"], font=F(10, "bold"))
            col = cx_color(cx)
            rounded_rect(c, xb - 42, cy - 10, xb + 42, cy + 10, 10, fill=T["card"], outline=col)
            c.create_text(xb, cy, text=cx, fill=col, font=FM(9, "bold"))
            c.create_text(xc1, cy, anchor="e", text=c1, fill=T["warn"], font=FM(10, "bold"))
            c.create_text(xc2, cy, anchor="e", text=c2, fill=T["pink"], font=FM(10, "bold"))
            frac = math.sqrt(max(val, 0) / mx)
            rounded_rect(c, xb0, cy - 8, xb1, cy + 8, 8, fill=T["card"], outline="")
            bl = max(8, (xb1 - xb0) * frac)
            rounded_rect(c, xb0, cy - 8, xb0 + bl, cy + 8, 8,
                         fill=blend(T["success"], T["danger"], frac), outline="")
            c.create_text(w - 24, cy, anchor="e", text=vtxt,
                          fill=T["success"] if i == 0 else T["text"], font=FM(10, "bold"))
        c.create_text(24, h - 22, anchor="w", fill=T["dim"], font=F(9),
                      text="Bars use a square-root scale so small values stay visible. Results depend on your computer.")