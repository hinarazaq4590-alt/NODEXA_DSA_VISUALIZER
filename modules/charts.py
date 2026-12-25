"""NODEXA - Charts: theoretical growth curves + measured sorting charts (pure Tkinter canvas)."""
import math
import time

from modules.common import (T, F, FM, ModuleBase, GlowButton, ChipGroup, styled_entry,
                            rounded_rect, stat_card)
from modules.complexity import SORTERS, _bench_array

ALGO_COL = {"Bubble": T["danger"], "Selection": T["warn"], "Insertion": T["pink"],
            "Merge": T["success"], "Quick": T["info"], "Heap": T["primary_l"]}

GROWTH = [
    ("O(1)", "constant", lambda n: 1.0, T["success"]),
    ("O(log n)", "very fast", lambda n: math.log2(n), T["info"]),
    ("O(n)", "linear", lambda n: float(n), T["primary_l"]),
    ("O(n log n)", "good sorts", lambda n: n * math.log2(n), T["warn"]),
    ("O(n²)", "slow sorts", lambda n: float(n * n), T["pink"]),
    ("O(2ⁿ)", "explodes", lambda n: 2.0 ** n, T["danger"]),
]
VIEWS = ["Growth", "Time", "Comparisons", "Swaps", "Bars"]


def fmt_count(v):
    if v >= 1e6:
        return f"{v / 1e6:.1f}M"
    if v >= 1e3:
        return f"{v / 1e3:.1f}k"
    return f"{v:.0f}"


def fmt_ms(v):
    return f"{v:.2f}" if v < 10 else f"{v:.0f}"


def nice(v):
    if v <= 0:
        return 1.0
    mag = 10 ** math.floor(math.log10(v))
    for m in (1, 2, 2.5, 5, 10):
        if v <= m * mag:
            return m * mag
    return 10 * mag


class ChartModule(ModuleBase):
    TITLE = "Charts"
    SUBTITLE = "Growth curves and real measured line and bar charts of every sorting algorithm."
    ICON = "chart"

    def build_controls(self, p):
        self.view = "Growth"
        self.case = "Average"
        self.max_n = 300
        self.res, self.sizes = {}, []
        self._key = None
        self._busy = False

        s = self.section(p, "Chart")
        self.chips = ChipGroup(s, VIEWS, self.set_view, columns=2)
        self.chips.pack(fill="x")

        s = self.section(p, "Max input size n  (20 - 1200)")
        self.entry = styled_entry(s, 10, "300")
        self.entry.pack(fill="x", ipady=6)
        self.entry.bind("<Return>", lambda e: self.run())

        s = self.section(p, "Case")
        ChipGroup(s, ["Best", "Average", "Worst"], self.set_case, columns=3, default=1).pack(fill="x")

        s = self.section(p, "Benchmark")
        GlowButton(s, "▶  Run Benchmark", self.run).pack(fill="x")

        info = self.info_card(p, "How to read")
        info.config(text="Growth  = theory curves\nTime    = real ms per n\nComparisons / Swaps\n= counted operations\nBars    = result at max n\n\nBest = sorted input\nWorst = reversed input")

    # -- controls
    def set_view(self, v):
        self.view = v
        self.redraw()

    def set_case(self, v):
        self.case = v
        self.redraw()

    def run(self):
        try:
            n = int(self.entry.get().replace(",", "").strip())
        except ValueError:
            self.log("Enter a whole number for max n.", "err")
            return
        if not 20 <= n <= 1200:
            self.log("Max n must be between 20 and 1200.", "err")
            return
        self.max_n = n
        self._key = None
        if self.view == "Growth":
            self.chips.select("Time")
        else:
            self.redraw()

    # -- data
    def _compute(self):
        sizes = [max(2, int(self.max_n * (i + 1) / 8)) for i in range(8)]
        res = {name: [] for name in SORTERS}
        for n in sizes:
            base = _bench_array(n, self.case)
            for name, fn in SORTERS.items():
                a = list(base)
                t0 = time.perf_counter()
                cm, sw = fn(a)
                ms = (time.perf_counter() - t0) * 1000
                res[name].append((n, cm, sw, ms))
        self._key = (self.max_n, self.case)
        self.res, self.sizes = res, sizes

    # -- drawing helpers
    def _axes(self, c, x0, x1, y0, y1, xmin, xmax, ymax, xticks, yfmt, xtitle, ytitle):
        for i in range(6):
            y = y1 - (y1 - y0) * i / 5
            c.create_line(x0, y, x1, y, fill=T["guide"])
            c.create_text(x0 - 10, y, anchor="e", text=yfmt(ymax * i / 5), fill=T["muted"], font=FM(9))
        for t in xticks:
            x = x0 + (x1 - x0) * (t - xmin) / (xmax - xmin)
            c.create_line(x, y1, x, y1 + 5, fill=T["muted"])
            c.create_text(x, y1 + 18, text=str(t), fill=T["muted"], font=FM(9))
        c.create_line(x0, y0, x0, y1, x1, y1, fill=T["primary_l"], width=2)
        c.create_text((x0 + x1) / 2, y1 + 44, text=xtitle, fill=T["accent"], font=F(10, "bold"))
        c.create_text(28, (y0 + y1) / 2, text=ytitle, fill=T["accent"], font=F(10, "bold"), angle=90)

    def _legend(self, c, x, y, items):
        for k, (name, col, txt) in enumerate(items):
            yy = y + k * 30
            rounded_rect(c, x, yy - 5, x + 22, yy + 5, 4, fill=col, outline="")
            c.create_text(x + 32, yy - 6, anchor="w", text=name, fill=T["text"], font=F(10, "bold"))
            c.create_text(x + 32, yy + 9, anchor="w", text=txt, fill=T["muted"], font=FM(8))

    # -- main draw
    def redraw(self):
        if self._busy:
            return
        c = self.canvas
        w, h = self.bg_clear()
        if self.view != "Growth" and self._key != (self.max_n, self.case):
            self._busy = True
            c.create_text(w / 2, h / 2, text="Running benchmark...", fill=T["accent"], font=F(14, "bold"))
            c.update_idletasks()
            try:
                self._compute()
            finally:
                self._busy = False
            w, h = self.bg_clear()
            self.log(f"Benchmark finished: n up to {self.max_n}, {self.case} case.", "ok")

        titles = {"Growth": "Growth of Big-O classes", "Time": "Execution time vs input size",
                  "Comparisons": "Number of comparisons vs input size",
                  "Swaps": "Number of swaps / writes vs input size",
                  "Bars": f"Execution time at n = {self.max_n}"}
        c.create_text(24, 22, anchor="w", text=titles[self.view], fill=T["accent"], font=F(13, "bold"))
        if self.view == "Growth":
            c.create_text(24, 46, anchor="w", fill=T["muted"], font=F(10),
                          text="Curves that leave the top of the chart are growing faster than the chart can show.")
            self._growth(c, w, h)
            return
        last = {name: pts[-1] for name, pts in self.res.items()}
        fast = min(last, key=lambda k: last[k][3])
        slow = max(last, key=lambda k: last[k][3])
        stat_card(c, 24, 40, 140, "Fastest", fast, T["success"])
        stat_card(c, 174, 40, 140, "Slowest", slow, T["danger"])
        stat_card(c, 324, 40, 110, "Max n", self.max_n, T["accent"])
        stat_card(c, 444, 40, 110, "Case", self.case, T["warn"])
        if self.view == "Time":
            self._lines(c, w, h, 3, "Time (ms)", lambda v: f"{v:.1f}")
        elif self.view == "Comparisons":
            self._lines(c, w, h, 1, "Comparisons", fmt_count)
        elif self.view == "Swaps":
            self._lines(c, w, h, 2, "Swaps / writes", fmt_count)
        else:
            self._bars(c, w, h)

    def _growth(self, c, w, h):
        x0, x1, y0, y1 = 90, max(300, w - 210), 84, h - 90
        xmin, xmax, ymax = 1, 14, 100
        self._axes(c, x0, x1, y0, y1, xmin, xmax, ymax, list(range(1, 15)),
                   lambda v: f"{v:.0f}", "Input size n", "Operations")

        def px(x):
            return x0 + (x1 - x0) * (x - xmin) / (xmax - xmin)

        def py(y):
            return y1 - (y1 - y0) * min(y, ymax) / ymax

        legend = []
        for name, note, fn, col in GROWTH:
            pts, n = [], 1.0
            while n <= xmax + 1e-9:
                y = fn(n)
                if y > ymax:
                    if pts:
                        xp, yp = pts[-1]
                        t = (ymax - yp) / (y - yp)
                        pts.append((xp + t * (n - xp), ymax))
                    break
                pts.append((n, y))
                n += 0.25
            flat = []
            for X, Y in pts:
                flat += [px(X), py(Y)]
            if len(flat) >= 4:
                c.create_line(*flat, fill=col, width=3)
            legend.append((name, col, note))
        self._legend(c, x1 + 30, y0 + 20, legend)

    def _lines(self, c, w, h, idx, ytitle, yfmt):
        x0, x1, y0, y1 = 90, max(300, w - 210), 120, h - 90
        sizes = self.sizes
        top = max(pt[idx] for pts in self.res.values() for pt in pts)
        ymax = nice(top * 1.05)
        xmin, xmax = 0, sizes[-1]
        self._axes(c, x0, x1, y0, y1, xmin, xmax, ymax, sizes, yfmt, "Input size n", ytitle)

        def px(x):
            return x0 + (x1 - x0) * (x - xmin) / (xmax - xmin)

        def py(y):
            return y1 - (y1 - y0) * y / ymax

        order = sorted(self.res, key=lambda k: -self.res[k][-1][idx])
        for name in order:
            col = ALGO_COL[name]
            flat = []
            for pt in self.res[name]:
                flat += [px(pt[0]), py(pt[idx])]
            c.create_line(*flat, fill=col, width=3)
            for k in range(0, len(flat), 2):
                c.create_oval(flat[k] - 4, flat[k + 1] - 4, flat[k] + 4, flat[k + 1] + 4,
                              fill=col, outline=T["canvas"], width=1)
        self._legend(c, x1 + 30, y0 + 20,
                     [(n + " Sort", ALGO_COL[n], yfmt(self.res[n][-1][idx])) for n in order])
        c.create_text(24, h - 22, anchor="w", fill=T["dim"], font=F(9),
                      text="Bubble, Selection and Insertion bend upwards (O(n²)). Merge, Quick and Heap stay low (O(n log n)).")

    def _bars(self, c, w, h):
        x0, x1, y0, y1 = 90, max(300, w - 60), 120, h - 90
        data = [(n, self.res[n][-1]) for n in SORTERS]
        ymax = nice(max(d[1][3] for d in data) * 1.12)
        self._axes(c, x0, x1, y0, y1, 0, 1, ymax, [], lambda v: f"{v:.1f}", "", "Time (ms)")
        slot = (x1 - x0) / len(data)
        bw = min(80, slot * 0.6)
        for i, (name, pt) in enumerate(data):
            xc = x0 + slot * (i + 0.5)
            top = y1 - (y1 - y0) * pt[3] / ymax
            rounded_rect(c, xc - bw / 2, min(top, y1 - 6), xc + bw / 2, y1, 8, fill=ALGO_COL[name], outline="")
            c.create_text(xc, min(top, y1 - 6) - 12, text=fmt_ms(pt[3]) + " ms", fill=T["text"], font=FM(10, "bold"))
            c.create_text(xc, y1 + 18, text=name, fill=T["text"], font=F(10, "bold"))
            c.create_text(xc, y1 + 38, text=f"{fmt_count(pt[1])} cmp", fill=T["muted"], font=FM(8))