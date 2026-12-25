"""NODEXA - Singly linked list with a memory (RAM) view."""
import random
import tkinter as tk

from modules.common import (T, F, FM, ModuleBase, GlowButton, styled_entry,
                            rounded_rect, pill)

PALETTE = [T["primary_l"], T["info"], T["pink"], T["success"], T["warn"],
           "#FB923C", "#22D3EE", "#E879F9"]


class LinkedListModule(ModuleBase):
    TITLE = "Linked List"
    SUBTITLE = "Nodes, next-pointers and where they really live in memory."
    ICON = "linked_list"
    MAXN = 7

    def build_controls(self, p):
        self.nodes = []      # nodes in list order
        self.mem = []        # every allocated block (alive or freed)
        self.used = set()
        self.color_i = 0
        self.hl = None
        self.found = None

        s = self.section(p, "Value  /  Index")
        row = tk.Frame(s, bg=T["panel"])
        row.pack(fill="x")
        self.val = styled_entry(row, 8)
        self.val.pack(side="left", expand=True, fill="x", padx=(0, 4), ipady=5)
        self.idx = styled_entry(row, 5, "0")
        self.idx.pack(side="left", expand=True, fill="x", ipady=5)

        s = self.section(p, "Insert")
        self.btn_row(s, [("At Head", self.ins_head, "primary"), ("At Tail", self.ins_tail, "primary")])
        GlowButton(s, "At Index", self.ins_index, "ghost").pack(fill="x", pady=2)

        s = self.section(p, "Delete / Search")
        self.btn_row(s, [("Head", self.del_head, "danger"), ("Tail", self.del_tail, "danger")])
        self.btn_row(s, [("By Value", self.del_value, "danger"), ("Search", self.search, "success")])

        s = self.section(p, "Other")
        self.btn_row(s, [("Reverse", self.reverse, "ghost"), ("Clear", self.clear, "ghost")])

        info = self.info_card(p)
        info.config(text="insert head   O(1)\ninsert tail   O(n)\ndelete head   O(1)\nsearch        O(n)\naccess        O(n)")

    # -- helpers
    def _value(self):
        v = self.val.get().strip()
        if not v or len(v) > 5:
            self.log("Type a value first (max 5 characters).", "warn")
            return None
        return v

    def _new_node(self, v):
        while True:
            addr = 0x1000 + random.randrange(0, 0x100) * 0x10
            if addr not in self.used:
                break
        self.used.add(addr)
        if len(self.mem) >= 8:
            for m in self.mem:
                if not m["alive"]:
                    self.mem.remove(m)
                    self.used.discard(m["addr"])
                    break
        node = {"val": v, "addr": addr, "alive": True, "color": PALETTE[self.color_i % len(PALETTE)]}
        self.color_i += 1
        self.mem.append(node)
        return node

    def _free(self, node):
        node["alive"] = False

    def _prep(self):
        self.cancel()
        self.hl = None
        self.found = None

    def _full(self):
        if len(self.nodes) >= self.MAXN:
            self.log(f"List is full (max {self.MAXN} nodes for this demo).", "err")
            return True
        return False

    # -- insert
    def ins_head(self):
        v = self._value()
        if v is None or self._full():
            return
        self._prep()
        n = self._new_node(v)
        self.nodes.insert(0, n)
        self.log(f"Inserted {v} at head. New node lives at 0x{n['addr']:04X}.", "ok")
        self._flash(n)

    def ins_tail(self):
        v = self._value()
        if v is None or self._full():
            return
        self._prep()
        n = self._new_node(v)
        self.nodes.append(n)
        self.log(f"Inserted {v} at tail (walked {len(self.nodes) - 1} nodes).", "ok")
        self._flash(n)

    def ins_index(self):
        v = self._value()
        if v is None or self._full():
            return
        try:
            i = int(self.idx.get())
        except ValueError:
            self.log("Index must be a whole number.", "err")
            return
        if not 0 <= i <= len(self.nodes):
            self.log(f"Index must be between 0 and {len(self.nodes)}.", "err")
            return
        self._prep()
        n = self._new_node(v)
        self.nodes.insert(i, n)
        self.log(f"Inserted {v} at index {i}.", "ok")
        self._flash(n)

    def _flash(self, node):
        self.found = self.nodes.index(node)
        self.redraw()
        self.schedule(900, self._unflash)

    def _unflash(self):
        self.found = None
        self.redraw()

    # -- delete
    def del_head(self):
        if not self.nodes:
            self.log("List is empty.", "err")
            return
        self._prep()
        n = self.nodes.pop(0)
        self._free(n)
        self.log(f"Deleted head node {n['val']}. HEAD now points to the next node.", "warn")
        self.redraw()

    def del_tail(self):
        if not self.nodes:
            self.log("List is empty.", "err")
            return
        self._prep()
        n = self.nodes.pop()
        self._free(n)
        self.log(f"Deleted tail node {n['val']}.", "warn")
        self.redraw()

    def del_value(self):
        v = self._value()
        if v is None:
            return
        self._prep()
        for i, n in enumerate(self.nodes):
            if n["val"] == v:
                self.nodes.pop(i)
                self._free(n)
                self.log(f"Deleted node {v} at index {i}.", "warn")
                self.redraw()
                return
        self.log(f"{v} not found in the list.", "err")

    def reverse(self):
        self._prep()
        self.nodes.reverse()
        self.log("List reversed: only the next-pointers changed, addresses stayed the same.", "ok")
        self.redraw()

    def clear(self):
        self._prep()
        for n in self.nodes:
            self._free(n)
        self.nodes.clear()
        self.log("List cleared.")
        self.redraw()

    # -- search animation
    def search(self):
        v = self._value()
        if v is None:
            return
        self._prep()
        self._walk(v, 0)

    def _walk(self, v, i):
        if i >= len(self.nodes):
            self.hl = None
            self.redraw()
            self.log(f"{v} not found after visiting {len(self.nodes)} node(s).", "err")
            return
        self.hl = i
        self.redraw()
        self.log(f"Visiting node {i}: is {self.nodes[i]['val']} == {v} ?")
        if self.nodes[i]["val"] == v:
            self.hl = None
            self.found = i
            self.redraw()
            self.log(f"Found {v} at index {i}.", "ok")
            self.schedule(1800, self._unflash)
            return
        self.schedule(650, lambda: self._walk(v, i + 1))

    # -- drawing
    def redraw(self):
        c = self.canvas
        w, h = self.bg_clear()
        n = len(self.nodes)
        c.create_text(24, 22, anchor="w", text="LINKED LIST", fill=T["accent"], font=F(12, "bold"))
        c.create_text(24, 46, anchor="w", text=f"Length: {n}   Head: {self.nodes[0]['val'] if n else 'NULL'}",
                      fill=T["muted"], font=FM(10))

        y, left = 130, 100
        sp = min(150, (w - left - 110) / max(n, 1))
        nw = sp * 0.74
        dw = nw * 0.62
        pill(c, 40, y, "HEAD", T["primary"])
        end_x = left + n * sp

        if n:
            c.create_line(66, y, left, y, fill=T["accent"], width=2, arrow=tk.LAST)
        else:
            c.create_line(66, y, left, y, fill=T["accent"], width=2, arrow=tk.LAST)
            c.create_text(left + 26, y, text="NULL", fill=T["dim"], font=FM(11, "bold"))

        for i, nd in enumerate(self.nodes):
            x1 = left + i * sp
            x2 = x1 + nw
            fill = T["card2"]
            if self.hl == i:
                fill = T["primary_d"]
            if self.found == i:
                fill = "#0F6B4F"
            rounded_rect(c, x1, y - 28, x2, y + 28, 10, fill=fill, outline=nd["color"], width=2)
            c.create_line(x1 + dw, y - 28, x1 + dw, y + 28, fill=nd["color"], width=1)
            c.create_text(x1 + dw / 2, y, text=nd["val"], fill=T["text"], font=FM(12, "bold"))
            dx = x1 + dw + (nw - dw) / 2
            c.create_oval(dx - 4, y - 4, dx + 4, y + 4, fill=nd["color"], outline="")
            tx = left + (i + 1) * sp if i + 1 < n else end_x + 4
            c.create_line(dx, y, tx, y, fill=nd["color"], width=2, arrow=tk.LAST)
            c.create_text((x1 + x2) / 2, y + 46, text=f"0x{nd['addr']:04X}", fill=T["muted"], font=FM(9))
            c.create_text((x1 + x2) / 2, y - 44, text=f"[{i}]", fill=T["dim"], font=FM(9))
        if n:
            c.create_text(end_x + 24, y, text="NULL", fill=T["dim"], font=FM(11, "bold"))

        # ---- memory view
        my = y + 105
        c.create_text(24, my, anchor="w", text="MEMORY VIEW (RAM)", fill=T["accent"], font=F(11, "bold"))
        c.create_text(24, my + 22, anchor="w",
                      text="Nodes are scattered in memory. Each 'next' field stores the address of the following node.",
                      fill=T["muted"], font=F(9))
        nxt = {}
        for i, nd in enumerate(self.nodes):
            nxt[id(nd)] = self.nodes[i + 1]["addr"] if i + 1 < n else None
        slot = (w - 48) / 8
        bw = slot - 10
        top = my + 50
        for k, m in enumerate(self.mem):
            x1 = 24 + k * slot
            x2 = x1 + bw
            alive = m["alive"]
            col = m["color"] if alive else T["border"]
            rounded_rect(c, x1, top, x2, top + 104, 10, fill=T["card"], outline=col, width=2)
            rounded_rect(c, x1, top, x2, top + 26, 10, fill=col if alive else T["card2"], outline="")
            c.create_text((x1 + x2) / 2, top + 13, text=f"0x{m['addr']:04X}",
                          fill="#14052B" if alive else T["dim"], font=FM(9, "bold"))
            if alive:
                nx = nxt.get(id(m))
                c.create_text((x1 + x2) / 2, top + 50, text=f"data: {m['val']}", fill=T["text"], font=FM(9, "bold"))
                c.create_text((x1 + x2) / 2, top + 72,
                              text=f"next: 0x{nx:04X}" if nx else "next: NULL", fill=T["muted"], font=FM(8))
                if self.nodes and self.nodes[0] is m:
                    pill(c, (x1 + x2) / 2, top - 14, "HEAD", T["primary"])
            else:
                c.create_text((x1 + x2) / 2, top + 62, text="freed", fill=T["dim"], font=F(9, "bold"))