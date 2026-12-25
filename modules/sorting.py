"""NODEXA - Sorting visualizer (Bubble, Selection, Insertion, Merge, Quick, Heap)."""
import random
import tkinter as tk

from modules.common import (T, F, FM, ModuleBase, GlowButton, ChipGroup,
                            styled_entry, rounded_rect, blend, stat_card)
from modules.complexity import measure_us, fmt_us


# ------------------------------------------------ algorithms (generators)
def bubble_sort(a):
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            yield {"compare": [j, j + 1], "sorted": list(range(n - i, n))}
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                yield {"swap": [j, j + 1], "sorted": list(range(n - i, n))}
        if not swapped:
            break


def selection_sort(a):
    n = len(a)
    for i in range(n - 1):
        m = i
        for j in range(i + 1, n):
            yield {"compare": [m, j], "sorted": list(range(i))}
            if a[j] < a[m]:
                m = j
        if m != i:
            a[i], a[m] = a[m], a[i]
            yield {"swap": [i, m], "sorted": list(range(i))}


def insertion_sort(a):
    for i in range(1, len(a)):
        j = i
        while j > 0:
            yield {"compare": [j - 1, j]}
            if a[j - 1] > a[j]:
                a[j - 1], a[j] = a[j], a[j - 1]
                yield {"swap": [j - 1, j]}
                j -= 1
            else:
                break


def merge_sort(a, lo=0, hi=None):
    if hi is None:
        hi = len(a) - 1
    if lo >= hi:
        return
    mid = (lo + hi) // 2
    yield from merge_sort(a, lo, mid)
    yield from merge_sort(a, mid + 1, hi)
    left, right = a[lo:mid + 1], a[mid + 1:hi + 1]
    i = j = 0
    k = lo
    while i < len(left) and j < len(right):
        yield {"compare": [lo + i, mid + 1 + j]}
        if left[i] <= right[j]:
            a[k] = left[i]
            i += 1
        else:
            a[k] = right[j]
            j += 1
        yield {"swap": [k]}
        k += 1
    while i < len(left):
        a[k] = left[i]
        i += 1
        yield {"swap": [k]}
        k += 1
    while j < len(right):
        a[k] = right[j]
        j += 1
        yield {"swap": [k]}
        k += 1


def quick_sort(a, lo=0, hi=None):
    if hi is None:
        hi = len(a) - 1
    if lo < hi:
        pivot, i = a[hi], lo
        for j in range(lo, hi):
            yield {"compare": [j, hi]}
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                if i != j:
                    yield {"swap": [i, j]}
                i += 1
        a[i], a[hi] = a[hi], a[i]
        yield {"swap": [i, hi], "sorted": [i]}
        yield from quick_sort(a, lo, i - 1)
        yield from quick_sort(a, i + 1, hi)


def heap_sort(a):
    n = len(a)

    def heapify(size, i, done):
        while True:
            l, r, big = 2 * i + 1, 2 * i + 2, i
            if l < size:
                yield {"compare": [big, l], "sorted": done}
                if a[l] > a[big]:
                    big = l
            if r < size:
                yield {"compare": [big, r], "sorted": done}
                if a[r] > a[big]:
                    big = r
            if big == i:
                return
            a[i], a[big] = a[big], a[i]
            yield {"swap": [i, big], "sorted": done}
            i = big

    for i in range(n // 2 - 1, -1, -1):
        yield from heapify(n, i, [])
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        done = list(range(end, n))
        yield {"swap": [0, end], "sorted": done}
        yield from heapify(end, 0, done)


INFO = {
    "Bubble": ("O(n)", "O(n²)", "O(n²)", "O(1)"),
    "Selection": ("O(n²)", "O(n²)", "O(n²)", "O(1)"),
    "Insertion": ("O(n)", "O(n²)", "O(n²)", "O(1)"),
    "Merge": ("O(n log n)", "O(n log n)", "O(n log n)", "O(n)"),
    "Quick": ("O(n log n)", "O(n log n)", "O(n²)", "O(log n)"),
    "Heap": ("O(n log n)", "O(n log n)", "O(n log n)", "O(1)"),
}


class SortingModule(ModuleBase):
    TITLE = "Sorting Algorithms"
    SUBTITLE = "Compare, swap and settle: watch every step, with live counters."
    ICON = "sorting"
    ALGOS = {"Bubble": bubble_sort, "Selection": selection_sort, "Insertion": insertion_sort,
             "Merge": merge_sort, "Quick": quick_sort, "Heap": heap_sort}

    def build_controls(self, p):
        self.original = [38, 12, 55, 7, 29, 63, 18, 44, 25]
        self.data = list(self.original)
        self.hl = {}
        self.gen = None
        self.running = False
        self.paused = False
        self.steps = 0
        self.compares = 0
        self.swaps = 0
        self.exec_txt = "-"
        self.algo = "Bubble"

        s = self.section(p, "Array  (2 - 20 numbers)")
        self.entry = styled_entry(s, 24, ", ".join(map(str, self.original)))
        self.entry.pack(fill="x", ipady=5)
        self.btn_row(s, [("Load", self.load_array, "ghost"), ("Random", self.random_array, "ghost")],
                     pady=(8, 2))
        self.btn_row(s, [("Sorted", lambda: self.preset("sorted"), "ghost"),
                         ("Reversed", lambda: self.preset("reversed"), "ghost")])

        s = self.section(p, "Algorithm")
        ChipGroup(s, list(self.ALGOS), self.pick_algo, columns=3).pack(fill="x")

        s = self.section(p, "Speed")
        self.speed = tk.Scale(s, from_=1, to=10, orient="horizontal", showvalue=False, bd=0,
                              bg=T["panel"], troughcolor=T["card2"], highlightthickness=0,
                              activebackground=T["primary"], sliderrelief="flat")
        self.speed.set(6)
        self.speed.pack(fill="x")

        s = self.section(p, "Controls")
        GlowButton(s, "▶  Start Sorting", self.start).pack(fill="x")
        row = tk.Frame(s, bg=T["panel"])
        row.pack(fill="x", pady=(5, 0))
        self.pause_btn = GlowButton(row, "Pause", self.toggle_pause, "ghost")
        self.pause_btn.pack(side="left", expand=True, fill="x", padx=(0, 3))
        GlowButton(row, "Reset", self.reset, "ghost").pack(side="left", expand=True, fill="x")

        self.info = self.info_card(p)
        self.update_info()

    # -- helpers
    def update_info(self):
        b, a, w, sp = INFO[self.algo]
        self.info.config(text=f"{self.algo} Sort\nBest     {b}\nAverage  {a}\nWorst    {w}\nSpace    {sp}")

    def delay(self):
        return int(900 / (self.speed.get() ** 1.25 + 0.5))

    def stop(self):
        self.cancel()
        self.running = False
        self.paused = False
        self.pause_btn.config(text="Pause")

    def pick_algo(self, name):
        self.algo = name
        self.update_info()
        self.reset()

    def _set_array(self, arr, msg):
        self.original = arr
        self.entry.delete(0, "end")
        self.entry.insert(0, ", ".join(map(str, arr)))
        self.reset()
        self.log(msg, "ok")

    def load_array(self):
        try:
            vals = [int(x) for x in self.entry.get().replace(";", ",").split(",") if x.strip()]
        except ValueError:
            self.log("Please enter whole numbers separated by commas.", "err")
            return
        if not 2 <= len(vals) <= 20 or any(v < 0 or v > 999 for v in vals):
            self.log("Use 2 to 20 numbers between 0 and 999.", "err")
            return
        self.original = vals
        self.reset()
        self.log(f"Loaded {len(vals)} numbers.", "ok")

    def random_array(self):
        n = random.randint(8, 14)
        self._set_array([random.randint(5, 99) for _ in range(n)], f"Generated {n} random numbers.")

    def preset(self, kind):
        n = len(self.original) if 2 <= len(self.original) <= 20 else 10
        base = sorted(random.sample(range(5, 100), n))
        if kind == "reversed":
            base = base[::-1]
        self._set_array(base, f"{kind.capitalize()} array of {n} numbers loaded.")

    def reset(self):
        self.stop()
        self.data = list(self.original)
        self.hl = {}
        self.steps = self.compares = self.swaps = 0
        self.exec_txt = "-"
        self.redraw()
        self.log("Array reset. Press Start to sort.")

    def start(self):
        if self.running:
            return
        self.stop()
        self.data = list(self.original)
        self.steps = self.compares = self.swaps = 0
        self.exec_txt = fmt_us(measure_us(self.algo, self.original))
        self.gen = self.ALGOS[self.algo](self.data)
        self.running = True
        self.log(f"Running {self.algo} Sort...")
        self._tick()

    def toggle_pause(self):
        if not self.running:
            return
        self.paused = not self.paused
        self.pause_btn.config(text="Resume" if self.paused else "Pause")
        if self.paused:
            self.cancel()
        else:
            self._tick()

    def _tick(self):
        if not self.running or self.paused:
            return
        try:
            self.hl = next(self.gen)
        except StopIteration:
            self.running = False
            self.hl = {"sorted": list(range(len(self.data)))}
            self.redraw()
            self.log(f"Sorted! {self.compares} comparisons, {self.swaps} swaps/writes, "
                     f"execution time {self.exec_txt}.", "ok")
            return
        self.steps += 1
        if "compare" in self.hl:
            self.compares += 1
        if "swap" in self.hl:
            self.swaps += 1
        self.redraw()
        self.schedule(self.delay(), self._tick)

    # -- drawing
    def bar_color(self, i):
        hl = self.hl
        if i in hl.get("swap", ()):
            return T["pink"]
        if i in hl.get("compare", ()):
            return T["warn"]
        if i in hl.get("sorted", ()):
            return T["success"]
        return T["primary_d"]

    def redraw(self):
        c = self.canvas
        w, h = self.bg_clear()
        n = len(self.data)
        c.create_text(24, 22, anchor="w", text=f"{self.algo} Sort", fill=T["accent"], font=F(13, "bold"))
        x = w - 24
        for name, col in (("Sorted", T["success"]), ("Swap", T["pink"]),
                          ("Compare", T["warn"]), ("Idle", T["primary_d"])):
            c.create_text(x, 22, anchor="e", text=name, fill=T["muted"], font=F(9))
            tw = len(name) * 7
            c.create_rectangle(x - tw - 16, 17, x - tw - 6, 27, fill=col, outline="")
            x -= tw + 38

        sw_label = "Writes" if self.algo == "Merge" else "Swaps"
        x = 24
        for label, val, col in (("Comparisons", self.compares, T["warn"]), (sw_label, self.swaps, T["pink"]),
                                ("Exec time", self.exec_txt, T["success"]), ("Steps", self.steps, T["accent"])):
            stat_card(c, x, 40, 128, label, val, col)
            x += 138

        left, right, top, bottom = 40, w - 40, 116, h - 50
        slot = (right - left) / n
        bw = min(64, slot * 0.72)
        maxv = max(self.data) or 1
        for i, v in enumerate(self.data):
            bh = max(26, (v / maxv) * (bottom - top - 24))
            x1 = left + i * slot + (slot - bw) / 2
            x2 = x1 + bw
            col = self.bar_color(i)
            rounded_rect(c, x1, bottom - bh, x2, bottom, 8, fill=col,
                         outline=blend(col, "#FFFFFF", 0.35), width=1)
            c.create_text((x1 + x2) / 2, bottom - bh - 13, text=str(v), fill=T["text"],
                          font=FM(11 if bw > 30 else 8, "bold"))
            c.create_text((x1 + x2) / 2, bottom + 16, text=str(i), fill=T["dim"], font=FM(9))