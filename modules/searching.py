"""NODEXA - Searching visualizer (Linear & Binary search)."""
import random
import tkinter as tk

from modules.common import (T, F, FM, ModuleBase, GlowButton, ChipGroup,
                            styled_entry, value_box, pill)


def linear_search(a, t):
    for i, v in enumerate(a):
        yield {"cur": i, "visited": list(range(i)), "msg": f"Index {i}: is {v} == {t} ?"}
        if v == t:
            yield {"found": i, "msg": f"Found {t} at index {i} after {i + 1} check(s)."}
            return
    yield {"notfound": True, "msg": f"{t} is not in the array."}


def binary_search(a, t):
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        yield {"low": lo, "high": hi, "mid": mid,
               "msg": f"low={lo}, high={hi}, mid={mid}: compare {a[mid]} with {t}"}
        if a[mid] == t:
            yield {"found": mid, "msg": f"Found {t} at index {mid}."}
            return
        if a[mid] < t:
            lo = mid + 1
        else:
            hi = mid - 1
    yield {"notfound": True, "msg": f"{t} is not in the array."}


class SearchingModule(ModuleBase):
    TITLE = "Searching Algorithms"
    SUBTITLE = "Linear scan versus binary halving: see the difference."
    ICON = "searching"

    def build_controls(self, p):
        self.original = [5, 12, 18, 23, 31, 42, 56, 67, 78, 91]
        self.data = list(self.original)
        self.hl = {}
        self.gen = None
        self.running = False
        self.steps = 0
        self.algo = "Linear Search"

        s = self.section(p, "Array  (2 - 15 numbers)")
        self.entry = styled_entry(s, 24, ", ".join(map(str, self.original)))
        self.entry.pack(fill="x", ipady=5)
        self.btn_row(s, [("Load", self.load_array, "ghost"), ("Random", self.random_array, "ghost")],
                     pady=(8, 0))

        s = self.section(p, "Target value")
        self.target = styled_entry(s, 10, "42")
        self.target.pack(fill="x", ipady=5)

        s = self.section(p, "Algorithm")
        ChipGroup(s, ["Linear Search", "Binary Search"], self.pick_algo, columns=1).pack(fill="x")

        s = self.section(p, "Speed")
        self.speed = tk.Scale(s, from_=1, to=10, orient="horizontal", showvalue=False, bd=0,
                              bg=T["panel"], troughcolor=T["card2"], highlightthickness=0,
                              activebackground=T["primary"], sliderrelief="flat")
        self.speed.set(5)
        self.speed.pack(fill="x")

        s = self.section(p, "Controls")
        GlowButton(s, "▶  Start Search", self.start).pack(fill="x")
        GlowButton(s, "Reset", self.reset, "ghost").pack(fill="x", pady=(5, 0))

        self.info = self.info_card(p)
        self.update_info()

    def update_info(self):
        if self.algo == "Linear Search":
            txt = "Linear Search\nBest     O(1)\nAverage  O(n)\nWorst    O(n)\nSpace    O(1)"
        else:
            txt = "Binary Search\nBest     O(1)\nAverage  O(log n)\nWorst    O(log n)\nNeeds a sorted array"
        self.info.config(text=txt)

    def pick_algo(self, name):
        self.algo = name
        self.update_info()
        self.reset()

    def load_array(self):
        try:
            vals = [int(x) for x in self.entry.get().replace(";", ",").split(",") if x.strip()]
        except ValueError:
            self.log("Please enter whole numbers separated by commas.", "err")
            return
        if not 2 <= len(vals) <= 15 or any(v < 0 or v > 999 for v in vals):
            self.log("Use 2 to 15 numbers between 0 and 999.", "err")
            return
        self.original = vals
        self.reset()
        self.log(f"Loaded {len(vals)} numbers.", "ok")

    def random_array(self):
        self.original = sorted(random.sample(range(1, 100), random.randint(8, 13)))
        self.entry.delete(0, "end")
        self.entry.insert(0, ", ".join(map(str, self.original)))
        self.target.delete(0, "end")
        self.target.insert(0, str(random.choice(self.original)))
        self.reset()

    def reset(self):
        self.cancel()
        self.running = False
        self.data = list(self.original)
        self.hl = {}
        self.steps = 0
        self.redraw()
        self.log("Ready. Choose a target and press Start.")

    def start(self):
        try:
            t = int(self.target.get())
        except ValueError:
            self.log("Target must be a whole number.", "err")
            return
        self.cancel()
        self.data = sorted(self.original) if self.algo == "Binary Search" else list(self.original)
        if self.algo == "Binary Search" and self.data != self.original:
            self.log("Binary search needs sorted data, so the array was sorted first.", "warn")
        fn = binary_search if self.algo == "Binary Search" else linear_search
        self.gen = fn(self.data, t)
        self.running = True
        self.steps = 0
        self._tick()

    def _tick(self):
        if not self.running:
            return
        try:
            self.hl = next(self.gen)
        except StopIteration:
            self.running = False
            return
        self.steps += 1
        self.redraw()
        msg = self.hl.get("msg", "")
        if "found" in self.hl:
            self.running = False
            self.log(msg, "ok")
        elif self.hl.get("notfound"):
            self.running = False
            self.log(msg, "err")
        else:
            self.log(msg)
            self.schedule(int(1100 / (self.speed.get() ** 1.1)), self._tick)

    def cell_state(self, i):
        hl = self.hl
        if hl.get("found") == i:
            return "found"
        if hl.get("notfound"):
            return "bad"
        if "low" in hl and not hl["low"] <= i <= hl["high"]:
            return "dim"
        if hl.get("mid") == i or hl.get("cur") == i:
            return "compare"
        if i in hl.get("visited", ()):
            return "dim"
        return "default"

    def redraw(self):
        c = self.canvas
        w, h = self.bg_clear()
        n = len(self.data)
        c.create_text(24, 22, anchor="w", text=self.algo, fill=T["accent"], font=F(13, "bold"))
        c.create_text(24, 46, anchor="w", text=f"Target: {self.target.get()}     Steps: {self.steps}",
                      fill=T["muted"], font=FM(10))
        slot = (w - 80) / n
        bw = min(72, slot * 0.82)
        y = h / 2 - 10
        for i, v in enumerate(self.data):
            xc = 40 + i * slot + slot / 2
            value_box(c, xc - bw / 2, y - 34, xc + bw / 2, y + 34, v, self.cell_state(i),
                      FM(13 if bw > 36 else 9, "bold"))
            c.create_text(xc, y + 54, text=str(i), fill=T["dim"], font=FM(9))
            tags = []
            if self.hl.get("low") == i:
                tags.append(("LOW", T["info"]))
            if self.hl.get("high") == i:
                tags.append(("HIGH", T["pink"]))
            if self.hl.get("mid") == i:
                tags.append(("MID", T["warn"]))
            if self.hl.get("cur") == i:
                tags.append(("i", T["warn"]))
            for k, (txt, col) in enumerate(tags):
                pill(c, xc, y - 58 - k * 24, txt, col, "#1A0F31")
        msg = self.hl.get("msg", "Press Start to begin the search.")
        c.create_text(w / 2, h - 60, text=msg, fill=T["text"], font=F(12, "bold"))