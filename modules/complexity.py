"""NODEXA - Complexity explorer: Big-O table, growth chart and a REAL benchmark."""
import math
import random
import time

from modules.common import (T, F, FM, ModuleBase, GlowButton, ChipGroup,
                            styled_entry, rounded_rect, blend)

# ------------------------------------------------------------------
# Instrumented sorting functions: each returns (comparisons, swaps_or_writes)
# ------------------------------------------------------------------


def _bubble(a):
    c = s = 0
    n = len(a)
    for i in range(n - 1):
        sw = False
        for j in range(n - 1 - i):
            c += 1
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                s += 1
                sw = True
        if not sw:
            break
    return c, s


def _selection(a):
    c = s = 0
    n = len(a)
    for i in range(n - 1):
        m = i
        for j in range(i + 1, n):
            c += 1
            if a[j] < a[m]:
                m = j
        if m != i:
            a[i], a[m] = a[m], a[i]
            s += 1
    return c, s


def _insertion(a):
    c = s = 0
    for i in range(1, len(a)):
        j = i
        while j > 0:
            c += 1
            if a[j - 1] > a[j]:
                a[j - 1], a[j] = a[j], a[j - 1]
                s += 1
                j -= 1
            else:
                break
    return c, s


def _merge(a):
    c = w = 0
    n = len(a)
    src = a[:]
    width = 1
    while width < n:
        dst = []
        for lo in range(0, n, 2 * width):
            mid, hi = min(lo + width, n), min(lo + 2 * width, n)
            i, j = lo, mid
            while i < mid and j < hi:
                c += 1
                if src[i] <= src[j]:
                    dst.append(src[i])
                    i += 1
                else:
                    dst.append(src[j])
                    j += 1
                w += 1
            w += (mid - i) + (hi - j)
            dst.extend(src[i:mid])
            dst.extend(src[j:hi])
        src = dst
        width *= 2
    a[:] = src
    return c, w


def _quick(a):
    c = s = 0
    stack = [(0, len(a) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        pivot, i = a[hi], lo
        for j in range(lo, hi):
            c += 1
            if a[j] < pivot:
                if i != j:
                    a[i], a[j] = a[j], a[i]
                    s += 1
                i += 1
        if i != hi:
            a[i], a[hi] = a[hi], a[i]
            s += 1
        stack.append((lo, i - 1))
        stack.append((i + 1, hi))
    return c, s


def _heap(a):
    c = s = 0
    n = len(a)

    def sift(size, i):
        nonlocal c, s
        while True:
            l = 2 * i + 1
            r = l + 1
            big = i
            if l < size:
                c += 1
                if a[l] > a[big]:
                    big = l
            if r < size:
                c += 1
                if a[r] > a[big]:
                    big = r
            if big == i:
                return
            a[i], a[big] = a[big], a[i]
            s += 1
            i = big

    for i in range(n // 2 - 1, -1, -1):
        sift(n, i)
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        s += 1
        sift(end, 0)
    return c, s


SORTERS = {"Bubble": _bubble, "Selection": _selection, "Insertion": _insertion,
           "Merge": _merge, "Quick": _quick, "Heap": _heap}
BENCH_CAP = 2000


def measure_us(name, arr):
    """Average real execution time (microseconds) of one sort of `arr`."""
    fn = SORTERS[name]
    reps = 200 if len(arr) <= 40 else (20 if len(arr) <= 200 else 1)
    t0 = time.perf_counter()
    for _ in range(reps):
        fn(list(arr))
    return (time.perf_counter() - t0) / reps * 1e6


def fmt_us(us):
    return f"{us:.1f} µs" if us < 1000 else f"{us / 1000:.2f} ms"


def _bench_array(n, case):
    if case == "Best":
        return list(range(n))
    if case == "Worst":
        return list(range(n, 0, -1))
    a = list(range(n))
    random.Random(7).shuffle(a)
    return a


# ------------------------------------------------------------------
# Big-O data: (name, best, average, worst, space)
# ------------------------------------------------------------------
GROUPS = [
    ("SORTING", [
        ("Bubble Sort", "O(n)", "O(n²)", "O(n²)", "O(1)"),
        ("Selection Sort", "O(n²)", "O(n²)", "O(n²)", "O(1)"),
        ("Insertion Sort", "O(n)", "O(n²)", "O(n²)", "O(1)"),
        ("Merge Sort", "O(n log n)", "O(n log n)", "O(n log n)", "O(n)"),
        ("Quick Sort", "O(n log n)", "O(n log n)", "O(n²)", "O(log n)"),
        ("Heap Sort", "O(n log n)", "O(n log n)", "O(n log n)", "O(1)"),
    ]),
    ("SEARCHING", [
        ("Linear Search", "O(1)", "O(n)", "O(n)", "O(1)"),
        ("Binary Search", "O(1)", "O(log n)", "O(log n)", "O(1)"),
    ]),
    ("STACK / QUEUE / LINKED LIST", [
        ("Stack  push / pop", "O(1)", "O(1)", "O(1)", "O(n)"),
        ("Linear Queue", "O(1)", "O(1)", "O(1)", "O(n)"),
        ("Circular Queue", "O(1)", "O(1)", "O(1)", "O(n)"),
        ("Priority Queue  enqueue", "O(1)", "O(n)", "O(n)", "O(n)"),
        ("Linked List  insert head", "O(1)", "O(1)", "O(1)", "O(n)"),
        ("Linked List  search", "O(1)", "O(n)", "O(n)", "O(n)"),
    ]),
    ("TREES", [
        ("Binary Tree (BST)", "O(1)", "O(log n)", "O(n)", "O(n)"),
        ("AVL Tree", "O(1)", "O(log n)", "O(log n)", "O(n)"),
        ("Strict Binary  search", "O(1)", "O(n)", "O(n)", "O(n)"),
        ("Tree Traversal", "O(n)", "O(n)", "O(n)", "O(n)"),
    ]),
    ("GRAPHS", [
        ("BFS", "O(V+E)", "O(V+E)", "O(V+E)", "O(V)"),
        ("DFS", "O(V+E)", "O(V+E)", "O(V+E)", "O(V)"),
        ("Dijkstra (heap)", "O((V+E) log V)", "O((V+E) log V)", "O((V+E) log V)", "O(V)"),
    ]),
]

CLASSES = ["O(1)", "O(log n)", "O(n)", "O(n log n)", "O(n²)", "O(2ⁿ)"]


def log10_ops(expr, n):
    n = max(n, 2)
    l2 = math.log2(n)
    table = {
        "O(1)": 0.0,
        "O(log n)": math.log10(l2),
        "O(n)": math.log10(n),
        "O(n log n)": math.log10(n * l2),
        "O(n²)": 2 * math.log10(n),
        "O(2ⁿ)": n * math.log10(2),
        "O(V+E)": math.log10(2 * n),
        "O((V+E) log V)": math.log10(2 * n * l2),
    }
    return table.get(expr, 0.0)


def fmt_ops(l):
    if l < 7:
        return f"{round(10 ** l):,}"
    return f"{10 ** (l % 1):.1f}e+{int(l)}"


def fmt_time(l):
    """Assumes 1 billion simple operations per second."""
    sl = l - 9
    if sl < -6:
        return "< 1 µs"
    if sl > 300:
        return "never ends"
    s = 10 ** sl
    for lim, unit, div in ((1e-3, "µs", 1e-6), (1, "ms", 1e-3), (60, "sec", 1), (3600, "min", 60),
                           (86400, "hours", 3600), (31557600, "days", 86400)):
        if s < lim:
            return f"{s / div:.1f} {unit}"
    yrs = s / 31557600
    return f"{yrs:,.1f} years" if yrs < 1e6 else f"10^{math.log10(yrs):.0f} years"


def cx_color(e):
    if e in ("O(1)", "O(log n)"):
        return T["success"]
    if e in ("O(n)", "O(V+E)", "O(V)"):
        return T["info"]
    if e in ("O(n log n)", "O((V+E) log V)"):
        return T["warn"]
    return T["danger"]


class ComplexityModule(ModuleBase):
    TITLE = "Time & Space Complexity"
    SUBTITLE = "Best, average, worst case, space, comparisons, swaps and real execution time."
    ICON = "complexity"

    def build_controls(self, p):
        self.n = 1000
        self.view = "Table"
        self.case = "Average"
        self.scroll = 0
        self._bench_key = None
        self._bench_data = []

        s = self.section(p, "Input size  n")
        self.entry = styled_entry(s, 14, "1000")
        self.entry.pack(fill="x", ipady=6)
        self.entry.bind("<Return>", lambda e: self.analyze())
        GlowButton(s, "Analyze", self.analyze).pack(fill="x", pady=(8, 0))

        s = self.section(p, "Quick presets")
        ChipGroup(s, ["10", "100", "1,000", "1,000,000"], self.preset, columns=2, default=2).pack(fill="x")

        s = self.section(p, "View")
        ChipGroup(s, ["Table", "Growth", "Benchmark"], self.set_view, columns=3).pack(fill="x")

        s = self.section(p, "Case")
        ChipGroup(s, ["Best", "Average", "Worst"], self.set_case, columns=3, default=1).pack(fill="x")

        info = self.info_card(p, "How to read this")
        info.config(text="Green  = fast\nBlue   = linear\nYellow = n log n\nRed    = slow\n\nTime assumes 10⁹ ops/sec.\nBenchmark = real run\n(n capped at 2,000).")

    def preset(self, text):
        self.entry.delete(0, "end")
        self.entry.insert(0, text.replace(",", ""))
        self.analyze()

    def set_view(self, v):
        self.view = v
        self.scroll = 0
        self.redraw()

    def set_case(self, v):
        self.case = v
        self.redraw()

    def analyze(self):
        try:
            n = int(self.entry.get().replace(",", "").strip())
        except ValueError:
            self.log("Please enter a whole number for n.", "err")
            return
        if not 2 <= n <= 10 ** 12:
            self.log("n must be between 2 and 1,000,000,000,000.", "err")
            return
        self.n = n
        self.log(f"Analysis for n = {n:,}", "ok")
        self.redraw()

    def canvas_wheel(self, d):
        if self.view == "Table":
            self.scroll = max(0, self.scroll + d)
            self.redraw()

    def redraw(self):
        c = self.canvas
        w, h = self.bg_clear()
        c.create_text(24, 22, anchor="w", text=f"n = {self.n:,}", fill=T["accent"], font=F(14, "bold"))
        sub = {"Table": f"Time complexity and space for every structure  (ops column: {self.case} case)",
               "Growth": "Operations by growth class (log scale)",
               "Benchmark": f"Real run of all sorting algorithms  ({self.case} case)"}[self.view]
        c.create_text(24, 46, anchor="w", text=sub, fill=T["muted"], font=F(10))
        if self.view == "Table":
            self._table(c, w, h)
        elif self.view == "Growth":
            self._chart(c, w, h)
        else:
            self._bench(c, w, h)

    # -- table (scrollable)
    def _table(self, c, w, h):
        col_i = {"Best": 1, "Average": 2, "Worst": 3}[self.case]
        rows = []
        for gname, items in GROUPS:
            rows.append(("g", gname))
            rows += [("r", it) for it in items]
        rh, y0 = 26, 72
        visible = max(1, int((h - y0 - rh - 10) / rh))
        max_scroll = max(0, len(rows) - visible)
        self.scroll = min(self.scroll, max_scroll)
        cols = [0.02, 0.27, 0.40, 0.53, 0.70, 0.80]

        y = y0 + rh
        for kind, data in rows[self.scroll:self.scroll + visible]:
            if kind == "g":
                c.create_text(w * cols[0], y + rh / 2, anchor="w", text=data, fill=T["primary_l"], font=F(8, "bold"))
            else:
                name, b, a, wr, sp = data
                c.create_line(24, y, w - 24, y, fill=T["guide"])
                c.create_text(w * cols[0], y + rh / 2, anchor="w", text=name, fill=T["text"], font=F(9))
                for x, e in zip(cols[1:5], (b, a, wr, sp)):
                    c.create_text(w * x, y + rh / 2, anchor="w", text=e, fill=cx_color(e), font=FM(9, "bold"))
                chosen = data[col_i]
                c.create_text(w * cols[5], y + rh / 2, anchor="w", text=fmt_ops(log10_ops(chosen, self.n)),
                              fill=cx_color(chosen), font=FM(9, "bold"))
            y += rh
        rounded_rect(c, 16, y0, w - 16, y0 + rh, 8, fill=T["card2"], outline="")
        for x, t in zip(cols, ("Algorithm", "Best", "Average", "Worst", "Space", f"Ops ({self.case})")):
            c.create_text(w * x, y0 + rh / 2, anchor="w", text=t, fill=T["accent"], font=F(9, "bold"))
        if max_scroll:
            c.create_text(w - 24, h - 14, anchor="e", fill=T["dim"], font=F(8),
                          text="Scroll with the mouse wheel for more rows")

    # -- growth chart
    def _chart(self, c, w, h):
        vals = []
        for e in CLASSES:
            nn = min(self.n, 64) if e == "O(2ⁿ)" else self.n
            vals.append((e, log10_ops(e, nn)))
        mx = max(v for _, v in vals) or 1
        top, rh = 90, min(64, (h - 170) / len(vals))
        left, right = 130, w - 250
        for i, (e, l) in enumerate(vals):
            y = top + i * rh
            c.create_text(24, y + rh * .38, anchor="w", text=e, fill=cx_color(e), font=FM(11, "bold"))
            rounded_rect(c, left, y + 6, right, y + rh * .7, 8, fill=T["card"], outline="")
            bl = max(8, (right - left) * (l / mx))
            rounded_rect(c, left, y + 6, left + bl, y + rh * .7, 8, fill=cx_color(e), outline="")
            c.create_text(right + 14, y + rh * .30, anchor="w", text=fmt_ops(l), fill=T["text"], font=FM(10, "bold"))
            c.create_text(right + 14, y + rh * .58, anchor="w", text=fmt_time(l), fill=T["muted"], font=F(9))
        c.create_text(24, h - 30, anchor="w", fill=T["dim"], font=F(9),
                      text="Bars are logarithmic; 1 billion ops/sec assumed. O(2ⁿ) is shown for n capped at 64 (it explodes beyond).")

    # -- real benchmark
    def _bench(self, c, w, h):
        n = min(self.n, BENCH_CAP)
        key = (n, self.case)
        if key != self._bench_key:
            c.create_text(w / 2, h / 2, text="Running benchmark...", fill=T["accent"], font=F(14, "bold"))
            c.update_idletasks()
            arr = _bench_array(n, self.case)
            data = []
            for name in SORTERS:
                a = list(arr)
                t0 = time.perf_counter()
                cmp_, swp = SORTERS[name](a)
                data.append((name, cmp_, swp, (time.perf_counter() - t0) * 1000))
            self._bench_key, self._bench_data = key, data
            c.delete("all")
            self.bg_clear()
            c.create_text(24, 22, anchor="w", text=f"n = {self.n:,}", fill=T["accent"], font=F(14, "bold"))
            c.create_text(24, 46, anchor="w", fill=T["muted"], font=F(10),
                          text=f"Real run of all sorting algorithms  ({self.case} case)")
        data = self._bench_data
        mt = max(d[3] for d in data) or 1e-9
        fastest = min(d[3] for d in data)
        y0, rh = 76, min(56, (h - 170) / 7)
        xc, xs, xb, xr = w * 0.33, w * 0.47, w * 0.51, w - 110
        rounded_rect(c, 16, y0, w - 16, y0 + 28, 8, fill=T["card2"], outline="")
        c.create_text(28, y0 + 14, anchor="w", text="Algorithm", fill=T["accent"], font=F(9, "bold"))
        c.create_text(xc, y0 + 14, anchor="e", text="Comparisons", fill=T["accent"], font=F(9, "bold"))
        c.create_text(xs, y0 + 14, anchor="e", text="Swaps/Writes", fill=T["accent"], font=F(9, "bold"))
        c.create_text(xb, y0 + 14, anchor="w", text="Execution time", fill=T["accent"], font=F(9, "bold"))
        for i, (name, cmp_, swp, ms) in enumerate(data):
            y = y0 + 38 + i * rh
            c.create_text(28, y + rh * .4, anchor="w", text=name + " Sort", fill=T["text"], font=F(10, "bold"))
            c.create_text(xc, y + rh * .4, anchor="e", text=f"{cmp_:,}", fill=T["warn"], font=FM(10, "bold"))
            c.create_text(xs, y + rh * .4, anchor="e", text=f"{swp:,}", fill=T["pink"], font=FM(10, "bold"))
            col = blend(T["success"], T["danger"], (ms / mt) ** 0.5)
            rounded_rect(c, xb, y + 6, xr, y + rh * .7, 8, fill=T["card"], outline="")
            bl = max(8, (xr - xb) * (ms / mt))
            rounded_rect(c, xb, y + 6, xb + bl, y + rh * .7, 8, fill=col, outline="")
            txt = "<0.01 ms" if ms < 0.01 else f"{ms:.2f} ms"
            c.create_text(w - 24, y + rh * .4, anchor="e", text=txt, fill=T["success"] if ms == fastest else T["text"],
                          font=FM(10, "bold"))
        note = f"Real run on {n:,} elements"
        if self.n > BENCH_CAP:
            note += f" (capped from {self.n:,} to keep the app responsive)"
        note += ". Quick sort (last-element pivot) is slow on sorted or reversed input."
        c.create_text(24, h - 24, anchor="w", text=note, fill=T["dim"], font=F(9))