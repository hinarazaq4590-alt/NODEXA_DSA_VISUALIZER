"""NODEXA - Data Structures & Algorithms Visualizer (entry point)."""
import tkinter as tk

from modules.common import T
from screens.welcome import WelcomeScreen
from screens.dashboard import Dashboard


class NodexaApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("NODEXA  |  Data Structures & Algorithms Visualizer  |  Hina Razaq")
        self.configure(bg=T["bg"])

        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = min(1340, sw - 40), min(820, sh - 80)
        self.geometry(f"{w}x{h}+{(sw - w) // 2}+{max(0, (sh - h) // 2 - 20)}")
        self.minsize(1100, 640)

        self.current = None
        self.show_welcome() 

    def _swap(self, frame):
        if self.current is not None:
            self.current.destroy()
        self.current = frame
        frame.pack(fill="both", expand=True)

    def show_welcome(self):
        self._swap(WelcomeScreen(self, on_start=self.show_dashboard))

    def show_dashboard(self):
        self._swap(Dashboard(self, on_logout=self.show_welcome))


if __name__ == "__main__":
    NodexaApp().mainloop()