"""NODEXA - shared theme, widgets and drawing helpers."""
import math
import sys
import tkinter as tk

# ------------------------------------------------------------------ theme
THEME = {
    "bg": "#07030F",
    "canvas": "#090515",
    "panel": "#0D0720",
    "card": "#140A2A",
    "card2": "#1D1040",
    "hover": "#291757",
    "border": "#31206A",
    "primary": "#8B5CF6",
    "primary_d": "#6D3FD9",
    "primary_l": "#A78BFA",
    "accent": "#C4B5FD",
    "text": "#EDE9FE",
    "muted": "#9486B8",
    "dim": "#5B4B85",
    "success": "#34D399",
    "warn": "#FBBF24",
    "danger": "#F87171",
    "pink": "#F472B6",
    "info": "#38BDF8",
    "dot": "#150B2B",
    "guide": "#221443",
}
T = THEME

if sys.platform.startswith("win"):
    _UI, _MONO = "Segoe UI", "Consolas"
elif sys.platform == "darwin":
    _UI, _MONO = "Helvetica Neue", "Menlo"
else:
    _UI, _MONO = "DejaVu Sans", "DejaVu Sans Mono"


def F(size=10, weight="normal"):
    return (_UI, size, weight)


def FM(size=10, weight="normal"):
    return (_MONO, size, weight)


def blend(c1, c2, t):
    """Mix two #rrggbb colours. t=0 -> c1, t=1 -> c2."""
    t = max(0.0, min(1.0, t))
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- widgets
class GlowButton(tk.Label):
    STYLES = {
        "primary": (T["primary_d"], T["primary"], "#FFFFFF"),
        "ghost": (T["card2"], T["hover"], T["text"]),
        "danger": ("#7F1D2D", "#B91C3C", "#FFFFFF"),
        "success": ("#0F6B4F", "#14956F", "#FFFFFF"),
    }

    def __init__(self, parent, text, command=None, style="primary", **kw):
        bg, hv, fg = self.STYLES[style]
        super().__init__(parent, text=text, bg=bg, fg=fg, font=F(10, "bold"),
                         cursor="hand2", padx=10, pady=7, **kw)
        self._bg, self._hv, self._cmd = bg, hv, command
        self.bind("<Enter>", lambda e: self.config(bg=self._hv))
        self.bind("<Leave>", lambda e: self.config(bg=self._bg))
        self.bind("<Button-1>", self._click)

    def _click(self, _e):
        if self._cmd:
            self._cmd()


def styled_entry(parent, width=12, text=""):
    e = tk.Entry(parent, width=width, bg=T["card2"], fg=T["text"],
                 insertbackground=T["accent"], relief="flat", font=FM(11),
                 highlightthickness=1, highlightbackground=T["border"],
                 highlightcolor=T["primary"], disabledbackground=T["card"],
                 disabledforeground=T["dim"])
    if text:
        e.insert(0, text)
    return e


class ChipGroup(tk.Frame):
    """Row/grid of selectable chips (like radio buttons)."""

    def __init__(self, parent, options, command=None, columns=2, default=0):
        super().__init__(parent, bg=T["panel"])
        self.command = command
        self.value = options[default]
        self.chips = {}
        for i, opt in enumerate(options):
            lb = tk.Label(self, text=opt, font=F(9, "bold"), cursor="hand2",
                          padx=6, pady=6, bg=T["card2"], fg=T["muted"])
            lb.grid(row=i // columns, column=i % columns, sticky="ew", padx=2, pady=2)
            lb.bind("<Button-1>", lambda e, o=opt: self.select(o))
            self.chips[opt] = lb
        for c in range(columns):
            self.columnconfigure(c, weight=1, uniform="chip")
        self.select(self.value, fire=False)

    def select(self, opt, fire=True):
        self.value = opt
        for o, lb in self.chips.items():
            if o == opt:
                lb.config(bg=T["primary_d"], fg="#FFFFFF")
            else:
                lb.config(bg=T["card2"], fg=T["muted"])
        if fire and self.command:
            self.command(opt)


# ---------------------------------------------------------------- drawing
def rounded_rect(c, x1, y1, x2, y2, r=12, **kw):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
           x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2,
           x1 + r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y2 - r, x1, y1 + r,
           x1, y1 + r, x1, y1]
    return c.create_polygon(pts, smooth=True, **kw)


def draw_grid(c, w, h, step=36):
    for x in range(step // 2, w, step):
        for y in range(step // 2, h, step):
            c.create_oval(x - 1, y - 1, x + 1, y + 1, fill=T["dot"], outline="")


def pill(c, x, y, text, bg, fg="#FFFFFF"):
    w = len(text) * 7 + 18
    rounded_rect(c, x - w / 2, y - 10, x + w / 2, y + 10, 10, fill=bg, outline="")
    c.create_text(x, y, text=text, fill=fg, font=F(8, "bold"))


def stat_card(c, x, y, w, label, value, color):
    rounded_rect(c, x, y, x + w, y + 46, 10, fill=T["card"], outline=T["border"])
    c.create_text(x + 12, y + 13, anchor="w", text=str(label).upper(), fill=T["muted"], font=F(7, "bold"))
    c.create_text(x + 12, y + 31, anchor="w", text=str(value), fill=color, font=FM(13, "bold"))


def sector(c, cx, cy, r1, r2, a1, a2, **kw):
    """Ring segment between radii r1..r2 and angles a1..a2 (degrees, clockwise, 0 = east)."""
    n = max(4, int(abs(a2 - a1) / 3))
    pts = []
    for k in range(n + 1):
        a = math.radians(a1 + (a2 - a1) * k / n)
        pts += [cx + r2 * math.cos(a), cy + r2 * math.sin(a)]
    for k in range(n, -1, -1):
        a = math.radians(a1 + (a2 - a1) * k / n)
        pts += [cx + r1 * math.cos(a), cy + r1 * math.sin(a)]
    return c.create_polygon(pts, **kw)


_BOX = {
    "default": (T["card2"], T["primary"], T["text"]),
    "active": (T["primary_d"], T["accent"], "#FFFFFF"),
    "found": ("#0F6B4F", T["success"], "#FFFFFF"),
    "compare": ("#6B4E0B", T["warn"], "#FFFFFF"),
    "bad": ("#7F1D2D", T["danger"], "#FFFFFF"),
    "dim": (T["card"], T["border"], T["dim"]),
    "visited": ("#3B2A7A", T["primary_l"], T["text"]),
}


def value_box(c, x1, y1, x2, y2, text, state="default", font=None, r=10):
    fill, out, fg = _BOX[state]
    rounded_rect(c, x1, y1, x2, y2, r, fill=fill, outline=out, width=2)
    c.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=str(text), fill=fg,
                  font=font or FM(13, "bold"))


def _edge_line(c, x1, y1, x2, y2, r, **kw):
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy) or 1
    c.create_line(x1 + dx / d * r, y1 + dy / d * r, x2 - dx / d * r, y2 - dy / d * r, **kw)


def draw_icon(c, kind, cx, cy, s, color, width=2, tags=()):
    ln = {"fill": color, "width": width, "capstyle": "round", "tags": tags}
    ol = {"outline": color, "width": width, "tags": tags}
    if kind == "home":
        c.create_polygon(cx - s, cy, cx, cy - s, cx + s, cy, cx + s * .7, cy, cx + s * .7, cy + s,
                         cx - s * .7, cy + s, cx - s * .7, cy, fill="", joinstyle="round", **ol)
    elif kind == "folder":
        c.create_polygon(cx - s, cy - s * .6, cx - s * .25, cy - s * .6, cx, cy - s * .25,
                         cx + s, cy - s * .25, cx + s, cy + s * .65, cx - s, cy + s * .65,
                         fill="", joinstyle="round", **ol)
    elif kind == "sorting":
        x = cx - (4 * s * .38 + 3 * s * .12) / 2
        for hgt in (.45, .95, .3, .7):
            c.create_rectangle(x, cy + s - 2 * s * hgt, x + s * .38, cy + s, **ol)
            x += s * .5
    elif kind == "searching":
        r = s * .62
        c.create_oval(cx - s * .2 - r, cy - s * .2 - r, cx - s * .2 + r, cy - s * .2 + r, **ol)
        c.create_line(cx + s * .25, cy + s * .25, cx + s, cy + s, **ln)
    elif kind == "stack":
        for i in range(3):
            y = cy + s - (i + 1) * s * .62
            c.create_rectangle(cx - s * .9, y, cx + s * .9, y + s * .5, **ol)
    elif kind == "queue":
        for i in range(3):
            x = cx - s + i * s * .72
            c.create_rectangle(x, cy - s * .45, x + s * .56, cy + s * .45, **ol)
    elif kind == "linked_list":
        c.create_rectangle(cx - s, cy - s * .4, cx - s * .15, cy + s * .4, **ol)
        c.create_rectangle(cx + s * .15, cy - s * .4, cx + s, cy + s * .4, **ol)
        c.create_line(cx - s * .15, cy, cx + s * .15, cy, **ln)
    elif kind in ("tree", "graph"):
        if kind == "tree":
            pts = [(cx, cy - s * .65), (cx - s * .7, cy + s * .65), (cx + s * .7, cy + s * .65)]
            links = [(0, 1), (0, 2)]
        else:
            pts = [(cx - s * .7, cy - s * .5), (cx + s * .7, cy - s * .6),
                   (cx - s * .4, cy + s * .7), (cx + s * .8, cy + s * .5)]
            links = [(0, 1), (0, 2), (1, 3), (2, 3), (1, 2)]
        r = s * .28
        for a, b in links:
            _edge_line(c, pts[a][0], pts[a][1], pts[b][0], pts[b][1], r, **ln)
        for x, y in pts:
            c.create_oval(x - r, y - r, x + r, y + r, **ol)
    elif kind == "complexity":
        c.create_line(cx - s, cy - s, cx - s, cy + s, cx + s, cy + s, **ln)
        pts = []
        for i in range(11):
            t = i / 10
            pts += [cx - s + t * 2 * s, cy + s - (t ** 2) * 1.7 * s]
        c.create_line(*pts, smooth=True, **ln)
    elif kind == "chart":
        r = s * .85
        c.create_arc(cx - r, cy - r, cx + r, cy + r, start=0, extent=270, style="pieslice", fill="", **ol)
        o = s * .3
        c.create_arc(cx - r + o, cy - r + o, cx + r + o, cy + r + o, start=270, extent=90,
                     style="pieslice", fill="", **ol)
    elif kind == "performance":
        gy = cy + s * .45
        c.create_arc(cx - s, gy - s, cx + s, gy + s, start=0, extent=180, style="arc", **ol)
        c.create_line(cx - s, gy, cx + s, gy, **ln)
        c.create_line(cx, gy, cx + s * .5, gy - s * .6, **ln)
        c.create_oval(cx - 2, gy - 2, cx + 2, gy + 2, fill=color, outline="", tags=tags)
    elif kind == "learning":
        c.create_polygon(cx - s, cy - s * .6, cx, cy - s * .25, cx, cy + s * .8, cx - s, cy + s * .45,
                         fill="", joinstyle="round", **ol)
        c.create_polygon(cx + s, cy - s * .6, cx, cy - s * .25, cx, cy + s * .8, cx + s, cy + s * .45,
                         fill="", joinstyle="round", **ol)


# ------------------------------------------------------------ module base
class ModuleBase(tk.Frame):
    """Header + scrollable control panel + drawing canvas + status bar."""
    TITLE = "Module"
    SUBTITLE = ""
    ICON = "sorting"

    def __init__(self, parent):
        super().__init__(parent, bg=T["bg"])
        self._job = None
        self._build_shell()
        self.build_controls(self.controls)
        self.canvas.bind("<Configure>", lambda e: self.redraw())
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_all(ev, self._on_wheel, add="+")

    # -- layout
    def _build_shell(self):
        head = tk.Frame(self, bg=T["bg"])
        head.pack(fill="x", padx=22, pady=(14, 8))
        ic = tk.Canvas(head, width=46, height=46, bg=T["bg"], highlightthickness=0)
        ic.pack(side="left")
        rounded_rect(ic, 2, 2, 44, 44, 12, fill=T["card2"], outline=T["border"])
        draw_icon(ic, self.ICON, 23, 23, 10, T["accent"])
        tt = tk.Frame(head, bg=T["bg"])
        tt.pack(side="left", padx=12)
        tk.Label(tt, text=self.TITLE, font=F(18, "bold"), bg=T["bg"], fg=T["text"]).pack(anchor="w")
        tk.Label(tt, text=self.SUBTITLE, font=F(9), bg=T["bg"], fg=T["muted"]).pack(anchor="w")

        body = tk.Frame(self, bg=T["bg"])
        body.pack(fill="both", expand=True, padx=22, pady=(0, 12))
        outer = tk.Frame(body, bg=T["panel"], width=284, highlightthickness=1,
                         highlightbackground=T["border"])
        outer.pack(side="left", fill="y")
        outer.pack_propagate(False)
        self._outer = outer
        self._pcv = tk.Canvas(outer, bg=T["panel"], highlightthickness=0)
        self._pcv.pack(fill="both", expand=True)
        self.controls = tk.Frame(self._pcv, bg=T["panel"])
        self._pwin = self._pcv.create_window(0, 0, window=self.controls, anchor="nw")
        self.controls.bind("<Configure>", self._sync_panel)
        self._pcv.bind("<Configure>", self._sync_panel)

        right = tk.Frame(body, bg=T["bg"])
        right.pack(side="left", fill="both", expand=True, padx=(14, 0))
        self.canvas = tk.Canvas(right, bg=T["canvas"], highlightthickness=1,
                                highlightbackground=T["border"])
        self.canvas.pack(fill="both", expand=True)
        self.status = tk.Label(right, text="Ready.", anchor="w", font=F(10), bg=T["panel"],
                               fg=T["muted"], padx=14, pady=8, highlightthickness=1,
                               highlightbackground=T["border"])
        self.status.pack(fill="x", pady=(8, 0))

    def _sync_panel(self, _e=None):
        self._pcv.configure(scrollregion=self._pcv.bbox("all"))
        self._pcv.itemconfig(self._pwin, width=self._pcv.winfo_width())
        if self.controls.winfo_reqheight() <= self._pcv.winfo_height():
            self._pcv.yview_moveto(0)

    # -- mouse wheel (panel scroll + optional canvas scroll)
    def _inside(self, widget, e):
        try:
            w = self.winfo_containing(e.x_root, e.y_root)
        except Exception:
            return False
        while w is not None:
            if w is widget:
                return True
            w = getattr(w, "master", None)
        return False

    def _on_wheel(self, e):
        try:
            if not self.winfo_exists():
                return
            num = getattr(e, "num", None)
            if num == 4:
                d = -1
            elif num == 5:
                d = 1
            else:
                d = -1 if e.delta > 0 else 1
            if self._inside(self._outer, e):
                if self.controls.winfo_reqheight() > self._pcv.winfo_height():
                    self._pcv.yview_scroll(d * 2, "units")
            elif self._inside(self.canvas, e):
                self.canvas_wheel(d)
        except tk.TclError:
            pass

    def canvas_wheel(self, d):
        pass

    # -- builders
    def section(self, parent, title):
        f = tk.Frame(parent, bg=T["panel"])
        f.pack(fill="x", padx=14, pady=(12, 0))
        tk.Label(f, text=title.upper(), font=F(8, "bold"), bg=T["panel"],
                 fg=T["primary_l"]).pack(anchor="w", pady=(0, 5))
        return f

    def btn_row(self, parent, specs, pady=2):
        row = tk.Frame(parent, bg=T["panel"])
        row.pack(fill="x", pady=pady)
        for i, (text, cmd, style) in enumerate(specs):
            GlowButton(row, text, cmd, style).pack(side="left", expand=True, fill="x",
                                                   padx=(0 if i == 0 else 3, 0))
        return row

    def info_card(self, parent, title="Time Complexity"):
        f = tk.Frame(parent, bg=T["card"], highlightthickness=1, highlightbackground=T["border"])
        f.pack(fill="x", padx=14, pady=(12, 14))
        tk.Label(f, text=title, font=F(9, "bold"), bg=T["card"], fg=T["accent"]).pack(
            anchor="w", padx=10, pady=(8, 2))
        lb = tk.Label(f, text="", justify="left", anchor="w", font=FM(9),
                      bg=T["card"], fg=T["text"])
        lb.pack(fill="x", padx=10, pady=(0, 8))
        return lb

    # -- helpers
    def size(self):
        return max(self.canvas.winfo_width(), 100), max(self.canvas.winfo_height(), 100)

    def bg_clear(self):
        self.canvas.delete("all")
        w, h = self.size()
        draw_grid(self.canvas, w, h)
        return w, h

    def log(self, msg, kind="info"):
        col = {"info": T["accent"], "ok": T["success"], "warn": T["warn"], "err": T["danger"]}[kind]
        self.status.config(text=msg, fg=col)

    def schedule(self, ms, fn):
        self.cancel()
        self._job = self.after(ms, fn)

    def cancel(self):
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except Exception:
                pass
            self._job = None

    def destroy(self):
        self.cancel()
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            try:
                self.unbind_all(ev)
            except Exception:
                pass
        super().destroy()

    # -- to override
    def build_controls(self, parent):
        pass

    def redraw(self):
        pass