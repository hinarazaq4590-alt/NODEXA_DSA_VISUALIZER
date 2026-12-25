"""NODEXA - Queue visualizer: Linear, Circular and Priority queues."""
import math
import tkinter as tk

from modules.common import (T, F, FM, ModuleBase, GlowButton, ChipGroup, styled_entry,
                            rounded_rect, value_box, pill, blend, sector, stat_card)

CAP = 8

INFO = {
    "Linear": "enqueue  O(1)\ndequeue  O(1)\npeek     O(1)\nspace    O(n)\nFIFO. Freed front slots\nare NOT reused.",
    "Circular": "enqueue  O(1)\ndequeue  O(1)\npeek     O(1)\nspace    O(n)\nrear = (rear + 1) % size\nReuses freed slots.",
    "Priority": "enqueue  O(n) sorted list\n         O(log n) with heap\ndequeue  O(1)\npeek     O(1)\nSmallest number = highest\npriority, served first.",
}


class QueueModule(ModuleBase):
    TITLE = "Queue"
    SUBTITLE = "Linear, Circular and Priority queues: enqueue at the rear, dequeue from the front."
    ICON = "queue"

    def build_controls(self, p):
        self.kind = "Linear"
        self.history = []
        self.flash = None
        self._reset_all()

        s = self.section(p, "Queue type")
        ChipGroup(s, ["Linear", "Circular", "Priority"], self.pick_kind, columns=3).pack(fill="x")

        s = self.section(p, "Value  /  Priority")
        row = tk.Frame(s, bg=T["panel"])
        row.pack(fill="x")
        self.entry = styled_entry(row, 8)
        self.entry.pack(side="left", expand=True, fill="x", padx=(0, 4), ipady=6)
        self.pri = styled_entry(row, 5, "1")
        self.pri.pack(side="left", expand=True, fill="x", ipady=6)
        self.pri.config(state="disabled")
        self.entry.bind("<Return>", lambda e: self.enqueue())

        s = self.section(p, "Operations")
        GlowButton(s, "Enqueue", self.enqueue).pack(fill="x", pady=2)
        self.btn_row(s, [("Dequeue", self.dequeue, "danger"), ("Peek", self.peek, "ghost")])
        GlowButton(s, "Clear Queue", self.clear, "ghost").pack(fill="x", pady=2)

        self.info = self.info_card(p)
        self.info.config(text=INFO["Linear"])

    # -- state
    def _reset_all(self):
        self.lin = {"s": [None] * CAP, "f": 0, "r": -1}
        self.cir = {"s": [None] * CAP, "f": 0, "r": CAP - 1, "n": 0}
        self.pq = []

    def _items(self):
        if self.kind == "Linear":
            q = self.lin
            return q["s"][q["f"]:q["r"] + 1]
        if self.kind == "Circular":
            q = self.cir
            return [q["s"][(q["f"] + i) % CAP] for i in range(q["n"])]
        return [v for v, _ in self.pq]

    def pick_kind(self, name):
        self.cancel()
        self.kind = name
        self.flash = None
        self.pri.config(state="normal" if name == "Priority" else "disabled")
        self.info.config(text=INFO[name])
        self.log(f"{name} queue selected.")
        self.redraw()

    def hist(self, text):
        self.history.append(text)
        self.history = self.history[-20:]

    def _unflash(self):
        self.flash = None
        self.redraw()

    def _flash(self, idx, kind, ms=850):
        self.flash = (idx, kind)
        self.redraw()
        self.schedule(ms, self._unflash)

    # -- operations
    def enqueue(self):
        v = self.entry.get().strip()
        if not v or len(v) > 6:
            self.log("Type a value (max 6 characters) to enqueue.", "warn")
            return
        if self.kind == "Linear":
            q = self.lin
            if q["r"] == CAP - 1:
                extra = ""
                if q["f"] > 0:
                    extra = f" {q['f']} slot(s) are free at the front but a linear queue cannot reuse them."
                self.log("Queue Overflow! Rear reached the last slot." + extra, "err")
                return
            q["r"] += 1
            q["s"][q["r"]] = v
            idx = q["r"]
            self.log(f"Enqueued {v} at index {idx}.", "ok")
        elif self.kind == "Circular":
            q = self.cir
            if q["n"] == CAP:
                self.log("Queue Overflow! The circular queue is full.", "err")
                return
            old = q["r"]
            q["r"] = (q["r"] + 1) % CAP
            q["s"][q["r"]] = v
            q["n"] += 1
            idx = q["r"]
            wrapped = " (wrapped around to the start)" if idx < old else ""
            self.log(f"Enqueued {v} at index {idx}{wrapped}.", "ok")
        else:
            try:
                pr = int(self.pri.get())
            except ValueError:
                self.log("Priority must be a whole number (1 = highest).", "err")
                return
            if not 1 <= pr <= 99:
                self.log("Priority must be between 1 and 99.", "err")
                return
            if len(self.pq) >= CAP:
                self.log("Queue Overflow! The priority queue is full.", "err")
                return
            idx = next((i for i, (_, pp) in enumerate(self.pq) if pp > pr), len(self.pq))
            self.pq.insert(idx, (v, pr))
            self.log(f"Enqueued {v} with priority {pr}; placed at position {idx}.", "ok")
        self.entry.delete(0, "end")
        self.hist(f"enqueue({v})")
        self._flash(idx, "new")

    def dequeue(self):
        if self.kind == "Linear":
            q = self.lin
            if q["f"] > q["r"]:
                self.log("Queue Underflow! The queue is empty.", "err")
                return
            old = q["f"]
            v = q["s"][old]
            q["s"][old] = None
            q["f"] += 1
            if q["f"] > q["r"]:
                q["f"], q["r"] = 0, -1
                self.log(f"Dequeued {v}. Queue is empty, so front and rear were reset.", "warn")
            else:
                self.log(f"Dequeued {v} from index {old}. That slot is now wasted.", "warn")
            self.hist(f"dequeue() = {v}")
            self._flash(old, "out")
        elif self.kind == "Circular":
            q = self.cir
            if q["n"] == 0:
                self.log("Queue Underflow! The queue is empty.", "err")
                return
            old = q["f"]
            v = q["s"][old]
            q["s"][old] = None
            q["f"] = (q["f"] + 1) % CAP
            q["n"] -= 1
            self.log(f"Dequeued {v} from index {old}. front = {q['f']}.", "warn")
            self.hist(f"dequeue() = {v}")
            self._flash(old, "out")
        else:
            if not self.pq:
                self.log("Queue Underflow! The queue is empty.", "err")
                return
            v, pr = self.pq.pop(0)
            self.log(f"Dequeued {v} (priority {pr}), the highest priority item.", "warn")
            self.hist(f"dequeue() = {v}")
            self.redraw()

    def peek(self):
        items = self._items()
        if not items:
            self.log("Queue is empty: nothing to peek.", "err")
            return
        if self.kind == "Linear":
            idx = self.lin["f"]
        elif self.kind == "Circular":
            idx = self.cir["f"]
        else:
            idx = 0
        self.hist(f"peek() = {items[0]}")
        self.log(f"Front element is {items[0]}.")
        self._flash(idx, "peek", 1000)

    def clear(self):
        self.cancel()
        self._reset_all()
        self.flash = None
        self.hist("clear()")
        self.log("Queue cleared.")
        self.redraw()

    # -- drawing
    def redraw(self):
        c = self.canvas
        w, h = self.bg_clear()
        items = self._items()
        n = len(items)
        c.create_text(24, 22, anchor="w", text=f"{self.kind.upper()} QUEUE", fill=T["accent"],
                      font=F(12, "bold"))
        if self.kind == "Linear":
            full = self.lin["r"] == CAP - 1
        else:
            full = n >= CAP
        status = "FULL" if full else ("EMPTY" if n == 0 else "OK")
        scol = T["danger"] if full else (T["dim"] if n == 0 else T["success"])
        x = 24
        for label, val, col in (("Size", f"{n} / {CAP}", T["accent"]),
                                ("Front", items[0] if n else "-", T["success"]),
                                ("Rear", items[-1] if n else "-", T["pink"]),
                                ("Status", status, scol)):
            stat_card(c, x, 40, 112, label, val, col)
            x += 122
        if self.kind == "Linear":
            self._draw_linear(c, w, h)
        elif self.kind == "Circular":
            self._draw_circular(c, w, h)
        else:
            self._draw_priority(c, w, h)
        c.create_text(24, h - 22, anchor="w", text="LOG", fill=T["primary_l"], font=F(9, "bold"))
        c.create_text(64, h - 22, anchor="w", text="   |   ".join(self.history[-4:]) or "no operations yet",
                      fill=T["muted"], font=FM(9))

    def _geom(self, w):
        gap = 8
        bw = max(40, min(84, (w - 70) / CAP - gap))
        total = CAP * (bw + gap) - gap
        return bw, gap, total, (w - total) / 2

    def _draw_linear(self, c, w, h):
        q = self.lin
        bw, gap, total, x0 = self._geom(w)
        bh, cy = 72, h / 2 + 24
        rounded_rect(c, x0 - 16, cy - bh / 2 - 22, x0 + total + 16, cy + bh / 2 + 22, 18,
                     fill="", outline=T["primary_l"], width=2)
        for i in range(CAP):
            xl = x0 + i * (bw + gap)
            fnt = FM(13 if bw > 50 else 10, "bold")
            is_out = self.flash == (i, "out")
            if q["f"] <= i <= q["r"]:
                if self.flash in ((i, "new"), (i, "peek")):
                    st = "found"
                else:
                    st = "active" if i in (q["f"], q["r"]) else "default"
                value_box(c, xl, cy - bh / 2, xl + bw, cy + bh / 2, q["s"][i], st, fnt)
            elif i < q["f"] or is_out:
                value_box(c, xl, cy - bh / 2, xl + bw, cy + bh / 2, "×", "bad" if is_out else "dim", fnt)
            else:
                rounded_rect(c, xl, cy - bh / 2, xl + bw, cy + bh / 2, 10, fill="", outline=T["guide"], dash=(3, 4))
            c.create_text(xl + bw / 2, cy + bh / 2 + 11, text=str(i), fill=T["dim"], font=FM(8))
        if q["f"] <= q["r"]:
            fx = x0 + q["f"] * (bw + gap) + bw / 2
            rx = x0 + q["r"] * (bw + gap) + bw / 2
            pill(c, fx, cy - bh / 2 - 44, "FRONT", T["success"], "#07241A")
            pill(c, rx, cy + bh / 2 + 46, "REAR", T["pink"], "#2A0A1B")
        else:
            c.create_text(w / 2, cy - bh / 2 - 44, text="Queue is empty", fill=T["dim"], font=F(12, "bold"))
        if q["f"] > 0:
            c.create_text(w / 2, cy + bh / 2 + 84, fill=T["warn"], font=F(10),
                          text=f"Slots 0 to {q['f'] - 1} are wasted (×). A linear queue cannot reuse them: use a Circular queue.")

    def _draw_circular(self, c, w, h):
        q = self.cir
        avail = h - 170
        R2 = max(80, min(avail / 2 - 64, w / 2 - 130, 190))
        R1 = R2 * 0.5
        cx, cy = w / 2, 104 + avail / 2 + 6
        step = 360 / CAP
        c.create_oval(cx - R2 - 8, cy - R2 - 8, cx + R2 + 8, cy + R2 + 8, outline=T["primary_d"], width=1)
        for i in range(CAP):
            a1, a2 = -90 + i * step + 1.6, -90 + (i + 1) * step - 1.6
            am = math.radians(-90 + (i + 0.5) * step)
            v = q["s"][i]
            fill, out, wd, fg = T["card"], T["guide"], 1, T["text"]
            if v is not None:
                fill, out, wd = T["card2"], T["primary"], 2
                if q["n"] and i == q["f"]:
                    out, wd = T["success"], 3
                if q["n"] and i == q["r"]:
                    out, wd = T["pink"], 3
            if self.flash == (i, "new") or self.flash == (i, "peek"):
                fill, out, wd = "#0F6B4F", T["success"], 3
            if self.flash == (i, "out"):
                fill, out, wd = "#7F1D2D", T["danger"], 3
            sector(c, cx, cy, R1, R2, a1, a2, fill=fill, outline=out, width=wd)
            rm = (R1 + R2) / 2
            if v is not None:
                c.create_text(cx + rm * math.cos(am), cy + rm * math.sin(am), text=v, fill=fg, font=FM(14, "bold"))
            c.create_text(cx + (R1 - 13) * math.cos(am), cy + (R1 - 13) * math.sin(am), text=str(i),
                          fill=T["dim"], font=FM(9))
            if q["n"] and i == q["f"]:
                pill(c, cx + (R2 + 32) * math.cos(am), cy + (R2 + 32) * math.sin(am), "FRONT", T["success"], "#07241A")
            if q["n"] and i == q["r"]:
                pill(c, cx + (R2 + 58) * math.cos(am), cy + (R2 + 58) * math.sin(am), "REAR", T["pink"], "#2A0A1B")
        c.create_oval(cx - R1 + 14, cy - R1 + 14, cx + R1 - 14, cy + R1 - 14, fill=T["card"], outline=T["border"])
        c.create_text(cx, cy - 26, text="CIRCULAR", fill=T["primary_l"], font=F(8, "bold"))
        c.create_text(cx, cy - 8, text=f"{q['n']} / {CAP}", fill=T["text"], font=FM(15, "bold"))
        c.create_text(cx, cy + 14, text=f"front = {q['f']}", fill=T["success"], font=FM(9))
        c.create_text(cx, cy + 30, text=f"rear = {q['r'] if q['n'] else '-'}", fill=T["pink"], font=FM(9))
        c.create_text(w / 2, h - 50, fill=T["muted"], font=FM(9),
                      text=f"rear = (rear + 1) % {CAP}        front = (front + 1) % {CAP}")

    def _draw_priority(self, c, w, h):
        bw, gap, total, x0 = self._geom(w)
        bh, cy = 64, h / 2 + 10
        rounded_rect(c, x0 - 16, cy - bh / 2 - 22, x0 + total + 16, cy + bh / 2 + 52, 18,
                     fill="", outline=T["primary_l"], width=2)
        for i in range(CAP):
            xl = x0 + i * (bw + gap)
            if i < len(self.pq):
                v, pr = self.pq[i]
                if self.flash in ((i, "new"), (i, "peek")):
                    st = "found"
                else:
                    st = "active" if i == 0 else "default"
                value_box(c, xl, cy - bh / 2, xl + bw, cy + bh / 2, v, st, FM(13 if bw > 50 else 10, "bold"))
                col = blend(T["success"], T["danger"], (pr - 1) / 20)
                pill(c, xl + bw / 2, cy + bh / 2 + 22, f"P{pr}", col, "#14052B")
            else:
                rounded_rect(c, xl, cy - bh / 2, xl + bw, cy + bh / 2, 10, fill="", outline=T["guide"], dash=(3, 4))
        if self.pq:
            pill(c, x0 + bw / 2, cy - bh / 2 - 44, "FRONT", T["success"], "#07241A")
            rx = x0 + (len(self.pq) - 1) * (bw + gap) + bw / 2
            pill(c, rx, cy + bh / 2 + 76, "REAR", T["pink"], "#2A0A1B")
        else:
            c.create_text(w / 2, cy - bh / 2 - 44, text="Queue is empty", fill=T["dim"], font=F(12, "bold"))
        c.create_text(w / 2, cy + bh / 2 + 112, fill=T["muted"], font=F(10),
                      text="Sorted by priority number: P1 is served first. Equal priorities keep arrival order.")