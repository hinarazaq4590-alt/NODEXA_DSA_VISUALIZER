"""NODEXA - Stack visualizer (LIFO boxes)."""
from modules.common import (T, F, FM, ModuleBase, GlowButton, styled_entry,
                            rounded_rect, value_box, pill, blend)


class StackModule(ModuleBase):
    TITLE = "Stack"
    SUBTITLE = "Last In, First Out: push values into the box and pop them out."
    ICON = "stack"
    CAP = 8

    def build_controls(self, p):
        self.items = []
        self.history = []
        self.anim = None
        self.peek_on = False

        s = self.section(p, "Value to push")
        self.entry = styled_entry(s, 12)
        self.entry.pack(fill="x", ipady=6)
        self.entry.bind("<Return>", lambda e: self.push())

        s = self.section(p, "Operations")
        GlowButton(s, "Push", self.push).pack(fill="x", pady=2)
        self.btn_row(s, [("Pop", self.pop, "danger"), ("Peek", self.peek, "ghost")])
        GlowButton(s, "Clear Stack", self.clear, "ghost").pack(fill="x", pady=2)

        info = self.info_card(p)
        info.config(text="push()    O(1)\npop()     O(1)\npeek()    O(1)\nsearch    O(n)\nspace     O(n)\n\nLIFO: Last In, First Out")

    # -- operations
    def hist(self, text):
        self.history.append(text)
        self.history = self.history[-20:]

    def push(self):
        v = self.entry.get().strip()
        if not v or len(v) > 6:
            self.log("Type a value (max 6 characters) to push.", "warn")
            return
        if len(self.items) >= self.CAP:
            self.log(f"Stack Overflow! Capacity is {self.CAP}.", "err")
            return
        self.peek_on = False
        self.items.append(v)
        self.entry.delete(0, "end")
        self.hist(f"push({v})")
        self.anim = {"idx": len(self.items) - 1, "off": -260.0, "ghost": None}
        self.log(f"Pushed {v}. Size = {len(self.items)}", "ok")
        self._animate()

    def pop(self):
        if not self.items:
            self.log("Stack Underflow! The stack is empty.", "err")
            return
        self.peek_on = False
        v = self.items.pop()
        self.hist(f"pop() = {v}")
        self.anim = {"idx": len(self.items), "off": 0.0, "ghost": v}
        self.log(f"Popped {v}. Size = {len(self.items)}", "warn")
        self._animate()

    def peek(self):
        if not self.items:
            self.log("Stack is empty: nothing to peek.", "err")
            return
        self.anim = None
        self.peek_on = True
        self.hist(f"peek() = {self.items[-1]}")
        self.log(f"Top element is {self.items[-1]}", "info")
        self.redraw()
        self.schedule(1000, self._unpeek)

    def _unpeek(self):
        self.peek_on = False
        self.redraw()

    def clear(self):
        self.cancel()
        self.items.clear()
        self.anim = None
        self.hist("clear()")
        self.log("Stack cleared.")
        self.redraw()

    def _animate(self):
        a = self.anim
        if a is None:
            return
        if a["ghost"] is None:
            a["off"] += max(7.0, -a["off"] * 0.25)
            if a["off"] >= 0:
                self.anim = None
        else:
            a["off"] -= 16
            if a["off"] <= -200:
                self.anim = None
        self.redraw()
        if self.anim:
            self.schedule(16, self._animate)

    # -- drawing
    def redraw(self):
        c = self.canvas
        w, h = self.bg_clear()
        cap, gap, bw = self.CAP, 6, 200
        bh = max(28, min(54, (h - 170) / cap - gap))
        cx = (w - 240) / 2 + 10
        floor = h - 56
        left, right = cx - bw / 2, cx + bw / 2
        top_c = floor - cap * (bh + gap) - 6

        for i in range(cap):
            y2 = floor - i * (bh + gap)
            rounded_rect(c, left, y2 - bh, right, y2, 10, fill="", outline=T["guide"], dash=(3, 4))
        c.create_line(left - 14, top_c, left - 14, floor + 8, right + 14, floor + 8, right + 14, top_c,
                      fill=T["primary_l"], width=3, joinstyle="round", capstyle="round")

        n = len(self.items)
        for i, v in enumerate(self.items):
            off = 0
            if self.anim and self.anim["ghost"] is None and self.anim["idx"] == i:
                off = self.anim["off"]
            y2 = floor - i * (bh + gap) + off
            top = i == n - 1
            state = "found" if (top and self.peek_on) else ("active" if top else "default")
            value_box(c, left, y2 - bh, right, y2, v, state)
            c.create_text(left - 36, y2 - bh / 2, text=str(i), fill=T["dim"], font=FM(10))
            if top:
                pill(c, right + 54, y2 - bh / 2, "TOP", T["primary"])

        g = self.anim["ghost"] if self.anim else None
        if g is not None:
            a = self.anim
            y2 = floor - a["idx"] * (bh + gap) + a["off"]
            t = min(1.0, -a["off"] / 200)
            rounded_rect(c, left, y2 - bh, right, y2, 10, fill=blend(T["primary_d"], T["canvas"], t),
                         outline=blend(T["accent"], T["canvas"], t), width=2)
            c.create_text(cx, y2 - bh / 2, text=g, fill=blend("#FFFFFF", T["canvas"], t), font=FM(13, "bold"))

        if not n and not g:
            c.create_text(cx, floor - 70, text="Stack is empty", fill=T["dim"], font=F(12, "bold"))

        # side panel
        px = w - 214
        rounded_rect(c, px, 70, w - 22, 350, 14, fill=T["card"], outline=T["border"])
        c.create_text(px + 16, 92, anchor="w", text="STACK STATE", fill=T["primary_l"], font=F(9, "bold"))
        status = "FULL" if n >= cap else ("EMPTY" if n == 0 else "OK")
        for k, (a_, b_) in enumerate((("Size", f"{n} / {cap}"), ("Top", self.items[-1] if n else "-"),
                                      ("Status", status))):
            c.create_text(px + 16, 120 + k * 24, anchor="w", text=a_, fill=T["muted"], font=F(10))
            c.create_text(w - 38, 120 + k * 24, anchor="e", text=b_, fill=T["text"], font=FM(11, "bold"))
        c.create_text(px + 16, 205, anchor="w", text="OPERATION LOG", fill=T["primary_l"], font=F(9, "bold"))
        for j, line in enumerate(reversed(self.history[-6:])):
            c.create_text(px + 16, 230 + j * 19, anchor="w", text=line,
                          fill=T["text"] if j == 0 else T["muted"], font=FM(9))