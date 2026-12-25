"""NODEXA - animated welcome screen."""
import math
import random
import tkinter as tk

from modules.common import T, F, blend, rounded_rect

DEVELOPER = "Hina Razaq"          # <-- yahan apna naam likho
TITLE = "NODEXA"


class WelcomeScreen(tk.Frame):
    def __init__(self, parent, on_start):
        super().__init__(parent, bg=T["canvas"])
        self.on_start = on_start
        self.c = tk.Canvas(self, bg=T["canvas"], highlightthickness=0)
        self.c.pack(fill="both", expand=True)
        self.particles, self.typed, self.alpha, self.tick = [], 0, 0.0, 0
        self.btn = (0, 0, 0, 0)
        self._job = None
        self.title_ids = ()
        self.sub_ids = ()

        self.c.bind("<Configure>", self._layout)
        self.c.bind("<Motion>", self._motion)
        self.c.bind("<Button-1>", self._click)
        self.winfo_toplevel().bind("<Return>", lambda e: self.on_start())
        self._loop()

    def destroy(self):
        if self._job:
            self.after_cancel(self._job)
        try:
            self.winfo_toplevel().unbind("<Return>")
        except Exception:
            pass
        super().destroy()

    # -- layout of static UI
    def _spaced(self):
        return " ".join(TITLE[:self.typed])

    def _layout(self, _e=None):
        c = self.c
        w, h = c.winfo_width(), c.winfo_height()
        if w < 50:
            return
        if not self.particles:
            self.particles = [[random.uniform(0, w), random.uniform(0, h),
                               random.uniform(-.5, .5), random.uniform(-.5, .5),
                               random.uniform(2, 4.5)] for _ in range(48)]
        c.delete("ui")
        cx, cy = w / 2, h / 2 - 30
        s1 = c.create_text(cx + 3, cy - 62 + 3, text=self._spaced(), fill=T["primary_d"],
                           font=F(64, "bold"), tags="ui")
        s2 = c.create_text(cx, cy - 62, text=self._spaced(), fill=T["accent"],
                           font=F(64, "bold"), tags="ui")
        self.title_ids = (s1, s2)
        sub = c.create_text(cx, cy + 8, text="Visualize   •   Understand   •   Master Data Structures",
                            fill=blend(T["canvas"], T["text"], self.alpha), font=F(15), tags="ui")
        feats = c.create_text(cx, cy + 44,
                              text="Sorting  ·  Searching  ·  Stack  ·  Queue  ·  Linked List  ·  Trees  ·  Graphs  ·  Complexity",
                              fill=blend(T["canvas"], T["muted"], self.alpha), font=F(10), tags="ui")
        self.sub_ids = (sub, feats)
        self.btn = (cx - 135, cy + 100, cx + 135, cy + 156)
        x1, y1, x2, y2 = self.btn
        rounded_rect(c, x1 - 4, y1 - 4, x2 + 4, y2 + 4, 32, fill="", outline=T["primary_d"], width=1, tags="ui")
        rounded_rect(c, x1, y1, x2, y2, 28, fill=T["primary_d"], outline=T["primary_l"], width=2, tags=("ui", "btnbg"))
        c.create_text(cx, (y1 + y2) / 2, text="ENTER  NODEXA", fill="#FFFFFF", font=F(13, "bold"), tags="ui")
        c.create_text(cx, y2 + 28, text="or press Enter", fill=T["dim"], font=F(9), tags="ui")
        c.create_text(cx, h - 30,
                      text=f"Data Structures Project   •   Developed by {DEVELOPER}   •   Python + Tkinter",
                      fill=T["muted"], font=F(9), tags="ui")

    def _inside(self, e):
        x1, y1, x2, y2 = self.btn
        return x1 <= e.x <= x2 and y1 <= e.y <= y2

    def _motion(self, e):
        hov = self._inside(e)
        self.c.itemconfig("btnbg", fill=T["primary"] if hov else T["primary_d"])
        self.c.config(cursor="hand2" if hov else "")

    def _click(self, e):
        if self._inside(e):
            self.on_start()

    # -- animation
    def _loop(self):
        self.tick += 1
        c = self.c
        w, h = c.winfo_width(), c.winfo_height()
        c.delete("fx")
        if w > 50 and self.particles:
            for p in self.particles:
                p[0] += p[2]
                p[1] += p[3]
                if p[0] < 0 or p[0] > w:
                    p[2] *= -1
                if p[1] < 0 or p[1] > h:
                    p[3] *= -1
            n = len(self.particles)
            for i in range(n):
                a = self.particles[i]
                for j in range(i + 1, n):
                    b = self.particles[j]
                    d = math.hypot(a[0] - b[0], a[1] - b[1])
                    if d < 150:
                        c.create_line(a[0], a[1], b[0], b[1],
                                      fill=blend(T["canvas"], T["primary"], (1 - d / 150) * .55), tags="fx")
            for x, y, _, _, r in self.particles:
                c.create_oval(x - r * 2.2, y - r * 2.2, x + r * 2.2, y + r * 2.2,
                              fill=blend(T["canvas"], T["primary_d"], .25), outline="", tags="fx")
                c.create_oval(x - r, y - r, x + r, y + r, fill=T["primary_l"], outline="", tags="fx")
            c.tag_lower("fx")

        if self.tick % 6 == 0 and self.typed < len(TITLE):
            self.typed += 1
            for i in self.title_ids:
                c.itemconfig(i, text=self._spaced())
        if self.typed >= len(TITLE) and self.alpha < 1:
            self.alpha = min(1.0, self.alpha + .04)
            c.itemconfig(self.sub_ids[0], fill=blend(T["canvas"], T["text"], self.alpha))
            c.itemconfig(self.sub_ids[1], fill=blend(T["canvas"], T["muted"], self.alpha))
        self._job = self.after(33, self._loop)