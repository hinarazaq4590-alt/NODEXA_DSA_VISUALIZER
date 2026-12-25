"""NODEXA - Graphs: undirected / directed, weighted / unweighted, BFS, DFS, Dijkstra."""
import heapq
import math
import random
import tkinter as tk
from collections import deque

from modules.common import (T, F, FM, ModuleBase, GlowButton, ChipGroup,
                            styled_entry, rounded_rect, stat_card)


class GraphModule(ModuleBase):
    TITLE = "Graphs"
    SUBTITLE = "Undirected, directed and weighted graphs. Drag nodes, run BFS, DFS or Dijkstra."
    ICON = "graph"
    R = 22
    SIDE = 205

    def build_controls(self, p):
        self.pos = {}        # id -> [fx, fy]  (0..1 fractions)
        self.edges = {}      # (a, b) -> weight   (undirected: a < b)
        self.next_id = 0
        self.drag = None
        self.directed = False
        self.weighted = True
        self.algo_name = ""
        self.reset_state()

        s = self.section(p, "Graph type")
        ChipGroup(s, ["Undirected", "Directed"], self.set_direction, columns=2).pack(fill="x", pady=(0, 3))
        ChipGroup(s, ["Weighted", "Unweighted"], self.set_weighted, columns=2).pack(fill="x")

        s = self.section(p, "Vertices")
        self.btn_row(s, [("Add Vertex", self.add_node, "primary"), ("Sample", self.load_sample, "ghost"),
                         ("Clear", self.clear, "danger")])

        s = self.section(p, "Edge   u  ,  v  ,  weight")
        row = tk.Frame(s, bg=T["panel"])
        row.pack(fill="x")
        self.eu, self.ev, self.ew = styled_entry(row, 4), styled_entry(row, 4), styled_entry(row, 4, "1")
        for e in (self.eu, self.ev, self.ew):
            e.pack(side="left", expand=True, fill="x", padx=2, ipady=5)
        self.btn_row(s, [("Add Edge", self.add_edge, "primary"), ("Remove Edge", self.remove_edge, "ghost")],
                     pady=(6, 2))
        GlowButton(s, "Remove Vertex  (u)", self.delete_node, "danger").pack(fill="x")

        s = self.section(p, "Algorithm")
        self.chips = ChipGroup(s, ["BFS", "DFS", "Dijkstra"], None, columns=3)
        self.chips.pack(fill="x")
        row = tk.Frame(s, bg=T["panel"])
        row.pack(fill="x", pady=(8, 0))
        tk.Label(row, text="Start", font=F(9, "bold"), bg=T["panel"], fg=T["muted"]).pack(side="left")
        self.start = styled_entry(row, 4, "0")
        self.start.pack(side="left", padx=6, ipady=5)
        GlowButton(row, "▶  Run", self.run).pack(side="left", expand=True, fill="x")
        GlowButton(s, "Reset Colors", self.reset_visual, "ghost").pack(fill="x", pady=(6, 0))

        info = self.info_card(p)
        info.config(text="BFS / DFS   O(V + E)\nDijkstra    O((V+E) log V)\nspace       O(V + E)")

        c = self.canvas
        c.bind("<Button-1>", self._press)
        c.bind("<B1-Motion>", self._motion)
        c.bind("<ButtonRelease-1>", lambda e: setattr(self, "drag", None))
        c.bind("<Double-Button-1>", self._double)

    # -- state
    def reset_state(self):
        self.visited, self.cur, self.used_edges = set(), None, set()
        self.dist, self.order = {}, []
        self.steps, self.si = [], 0

    def reset_visual(self):
        self.cancel()
        self.reset_state()
        self.redraw()
        self.log("Colors reset.")

    def _int(self, entry):
        try:
            return int(entry.get())
        except ValueError:
            return None

    def _key(self, u, v):
        return (u, v) if self.directed else (min(u, v), max(u, v))

    def set_direction(self, name):
        self.cancel()
        self.reset_state()
        new = {}
        if name == "Directed":
            new = dict(self.edges)
            self.directed = True
        else:
            for (a, b), wt in self.edges.items():
                new.setdefault((min(a, b), max(a, b)), wt)
            self.directed = False
        self.edges = new
        self.log(f"{name} graph.", "ok")
        self.redraw()

    def set_weighted(self, name):
        self.weighted = name == "Weighted"
        self.ew.config(state="normal" if self.weighted else "disabled")
        self.reset_visual()
        self.log(f"{name} graph.", "ok")

    # -- geometry
    def _area(self):
        w, h = self.size()
        return 36, 112, max(100, w - 72 - self.SIDE), max(100, h - 112 - 56)

    def _xy(self, nid):
        x0, y0, aw, ah = self._area()
        fx, fy = self.pos[nid]
        return x0 + fx * aw, y0 + fy * ah

    def _hit(self, x, y):
        for nid in self.pos:
            nx, ny = self._xy(nid)
            if math.hypot(nx - x, ny - y) <= self.R + 4:
                return nid
        return None

    def _frac(self, x, y):
        x0, y0, aw, ah = self._area()
        return min(1, max(0, (x - x0) / aw)), min(1, max(0, (y - y0) / ah))

    def _press(self, e):
        self.drag = self._hit(e.x, e.y)

    def _motion(self, e):
        if self.drag is None:
            return
        self.pos[self.drag] = list(self._frac(e.x, e.y))
        self.redraw()

    def _double(self, e):
        if self._hit(e.x, e.y) is None:
            self._create(*self._frac(e.x, e.y))

    # -- editing
    def _create(self, fx, fy):
        if len(self.pos) >= 12:
            self.log("Maximum 12 vertices for a clean view.", "err")
            return
        nid = self.next_id
        self.next_id += 1
        self.pos[nid] = [fx, fy]
        self.log(f"Added vertex {nid}.", "ok")
        self.redraw()

    def add_node(self):
        fx, fy = 0.5, 0.5
        for _ in range(40):
            fx, fy = random.uniform(.05, .95), random.uniform(.08, .92)
            if all(math.hypot(fx - a, fy - b) > .14 for a, b in self.pos.values()):
                break
        self._create(fx, fy)

    def add_edge(self):
        u, v = self._int(self.eu), self._int(self.ev)
        if u not in self.pos or v not in self.pos or u == v:
            self.log("Enter two different existing vertex ids for u and v.", "err")
            return
        wt = 1
        if self.weighted:
            wt = self._int(self.ew)
            if wt is None or wt <= 0:
                self.log("Weight must be a positive whole number.", "err")
                return
        self.edges[self._key(u, v)] = wt
        arrow = "->" if self.directed else "-"
        self.log(f"Edge {u} {arrow} {v}" + (f" (weight {wt})" if self.weighted else "") + " added.", "ok")
        self.reset_visual()

    def remove_edge(self):
        u, v = self._int(self.eu), self._int(self.ev)
        if u is None or v is None or self._key(u, v) not in self.edges:
            self.log("That edge does not exist" + (" (direction matters: u -> v)." if self.directed else "."), "err")
            return
        del self.edges[self._key(u, v)]
        self.log(f"Edge {u} - {v} removed.", "warn")
        self.reset_visual()

    def delete_node(self):
        u = self._int(self.eu)
        if u not in self.pos:
            self.log("Type the vertex id in the first box (u).", "err")
            return
        del self.pos[u]
        self.edges = {k: v for k, v in self.edges.items() if u not in k}
        self.log(f"Vertex {u} removed with all its edges.", "warn")
        self.reset_visual()

    def load_sample(self):
        self.cancel()
        self.reset_state()
        self.pos = {0: [.08, .5], 1: [.32, .12], 2: [.32, .88], 3: [.62, .12], 4: [.62, .88], 5: [.92, .5]}
        self.edges = {(0, 1): 4, (0, 2): 2, (1, 2): 5, (1, 3): 10, (2, 4): 3, (3, 4): 4, (3, 5): 11, (4, 5): 6}
        self.next_id = 6
        self.log("Sample graph loaded. Pick an algorithm and press Run.", "ok")
        self.redraw()

    def clear(self):
        self.cancel()
        self.reset_state()
        self.pos, self.edges, self.next_id = {}, {}, 0
        self.log("Graph cleared.")
        self.redraw()

    # -- algorithms
    def _adj(self):
        adj = {u: [] for u in self.pos}
        for (a, b), wt in self.edges.items():
            wt = wt if self.weighted else 1
            adj[a].append((b, wt))
            if not self.directed:
                adj[b].append((a, wt))
        return adj

    def run(self):
        start = self._int(self.start)
        if start not in self.pos:
            self.log("Start vertex does not exist.", "err")
            return
        self.cancel()
        self.reset_state()
        adj = self._adj()
        algo = self.chips.value
        steps = []
        if algo == "BFS":
            seen, q = {start}, deque([(start, None)])
            while q:
                u, par = q.popleft()
                steps.append((u, par, None))
                for v, _ in sorted(adj[u]):
                    if v not in seen:
                        seen.add(v)
                        q.append((v, u))
        elif algo == "DFS":
            seen = set()

            def dfs(u, par):
                seen.add(u)
                steps.append((u, par, None))
                for v, _ in sorted(adj[u]):
                    if v not in seen:
                        dfs(v, u)

            dfs(start, None)
        else:
            dist = {n: math.inf for n in self.pos}
            dist[start] = 0
            parent, done, pq = {}, set(), [(0, start)]
            while pq:
                d, u = heapq.heappop(pq)
                if u in done:
                    continue
                done.add(u)
                steps.append((u, parent.get(u), d))
                for v, wt in adj[u]:
                    if d + wt < dist[v]:
                        dist[v] = d + wt
                        parent[v] = u
                        heapq.heappush(pq, (d + wt, v))
        self.steps, self.si = steps, 0
        self.algo_name = algo
        self._step()

    def _step(self):
        if self.si >= len(self.steps):
            self.cur = None
            self.redraw()
            self.log(f"{self.algo_name} finished. Order: " + ", ".join(map(str, self.order)), "ok")
            return
        u, par, d = self.steps[self.si]
        self.si += 1
        self.cur = u
        self.visited.add(u)
        self.order.append(u)
        if par is not None:
            self.used_edges.add(self._key(par, u))
        if d is not None:
            self.dist[u] = d
        self.log(f"{self.algo_name}: visiting vertex {u}" + (f"  (distance {d})" if d is not None else ""))
        self.redraw()
        self.schedule(750, self._step)

    # -- drawing
    def _draw_edge(self, c, a, b, wt, used):
        x1, y1 = self._xy(a)
        x2, y2 = self._xy(b)
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy) or 1
        ux, uy = dx / d, dy / d
        off = 7 if (self.directed and (b, a) in self.edges) else 0
        nx, ny = -uy * off, ux * off
        R = self.R
        col = T["success"] if used else "#4B3490"
        wd = 4 if used else 2
        if self.directed:
            c.create_line(x1 + ux * R + nx, y1 + uy * R + ny, x2 - ux * (R + 3) + nx, y2 - uy * (R + 3) + ny,
                          fill=col, width=wd, arrow=tk.LAST, arrowshape=(13, 15, 5))
        else:
            c.create_line(x1, y1, x2, y2, fill=col, width=wd)
        if self.weighted:
            mx, my = (x1 + x2) / 2 + nx * 1.8, (y1 + y2) / 2 + ny * 1.8
            c.create_oval(mx - 11, my - 11, mx + 11, my + 11, fill=T["canvas"],
                          outline=T["success"] if used else T["border"])
            c.create_text(mx, my, text=str(wt), fill=T["text"], font=FM(9, "bold"))

    def _draw_adj(self, c, w, h):
        x1, y1 = w - self.SIDE, 108
        rows = sorted(self.pos)
        y2 = min(h - 20, y1 + 40 + 18 * max(len(rows), 1))
        rounded_rect(c, x1, y1, w - 16, y2, 14, fill=T["card"], outline=T["border"])
        c.create_text(x1 + 14, y1 + 18, anchor="w", text="ADJACENCY LIST", fill=T["primary_l"], font=F(9, "bold"))
        adj = self._adj()
        for k, u in enumerate(rows):
            nb = ", ".join(f"{v}" + (f"({wt})" if self.weighted else "") for v, wt in sorted(adj[u])) or "-"
            line = f"{u} → {nb}"
            if len(line) > 24:
                line = line[:23] + "…"
            yy = y1 + 42 + k * 18
            if yy > y2 - 8:
                break
            c.create_text(x1 + 14, yy, anchor="w", text=line, fill=T["text"] if u not in self.visited else T["accent"],
                          font=FM(9))

    def redraw(self):
        c = self.canvas
        w, h = self.bg_clear()
        c.create_text(24, 22, anchor="w", text="GRAPH", fill=T["accent"], font=F(12, "bold"))
        kind = ("Directed" if self.directed else "Undirected") + " · " + ("Weighted" if self.weighted else "Unweighted")
        stat_card(c, 24, 40, 104, "Vertices", len(self.pos), T["accent"])
        stat_card(c, 138, 40, 104, "Edges", len(self.edges), T["info"])
        stat_card(c, 252, 40, 200, "Type", kind, T["warn"])
        if not self.pos:
            c.create_text(w / 2, h / 2, text="Double-click anywhere to add a vertex, or press Sample.",
                          fill=T["dim"], font=F(13, "bold"))
            self._draw_adj(c, w, h)
            return
        for (a, b), wt in self.edges.items():
            self._draw_edge(c, a, b, wt, (a, b) in self.used_edges)
        R = self.R
        for nid in self.pos:
            x, y = self._xy(nid)
            fill, out, fg = T["card2"], T["primary"], T["text"]
            if nid in self.visited:
                fill, out = T["primary_d"], T["primary_l"]
            if nid == self.cur:
                fill, out, fg = "#7A5A08", T["warn"], "#FFFFFF"
                c.create_oval(x - R - 6, y - R - 6, x + R + 6, y + R + 6, outline=T["warn"], width=1)
            c.create_oval(x - R, y - R, x + R, y + R, fill=fill, outline=out, width=3)
            c.create_text(x, y, text=str(nid), fill=fg, font=FM(12, "bold"))
            if nid in self.order:
                k = self.order.index(nid) + 1
                c.create_oval(x + R * .5, y - R * 1.45, x + R * 1.3, y - R * .65, fill=T["pink"], outline="")
                c.create_text(x + R * .9, y - R * 1.05, text=str(k), fill="#2A0A1B", font=FM(8, "bold"))
            if nid in self.dist:
                c.create_text(x, y + R + 14, text=f"d = {self.dist[nid]}", fill=T["success"], font=FM(9, "bold"))
        self._draw_adj(c, w, h)