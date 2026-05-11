"""
gui_layout.py - View Layer
Defines all GUI windows, frames, widgets, and the data grid.
"""

import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont


# ── Colour Palette ──────────────────────────────────────────────────────────
DARK_BG     = "#1A1A2E"
PANEL_BG    = "#16213E"
ACCENT      = "#E94560"
ACCENT2     = "#0F3460"
TEXT_LIGHT  = "#EAEAEA"
TEXT_MUTED  = "#8892A4"
ENTRY_BG    = "#0D1B2A"
TREE_ODD    = "#1E2A3A"
TREE_EVEN   = "#16213E"
TREE_SEL    = "#E94560"
SUCCESS_CLR = "#2ECC71"
BTN_HOVER   = "#C73652"


class StyledButton(tk.Button):
    """Reusable flat button that follows the app theme."""

    def __init__(self, parent, text="", command=None, color=ACCENT,
                 hover=BTN_HOVER, fg=TEXT_LIGHT, **kwargs):
        super().__init__(
            parent,
            text=text,
            command=command,
            bg=color,
            fg=fg,
            activebackground=hover,
            activeforeground=fg,
            relief="flat",
            cursor="hand2",
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=6,
            **kwargs,
        )
        self.default_bg = color
        self.hover_bg = hover
        self.bind("<Enter>", lambda _: self.config(bg=self.hover_bg))
        self.bind("<Leave>", lambda _: self.config(bg=self.default_bg))


class LabeledEntry(tk.Frame):
    """Label + Entry pair with consistent styling."""

    def __init__(self, parent, label: str, **kwargs):
        super().__init__(parent, bg=PANEL_BG)
        tk.Label(self, text=label, bg=PANEL_BG, fg=TEXT_MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w")
        self.var = tk.StringVar()
        self.entry = tk.Entry(self, textvariable=self.var, bg=ENTRY_BG,
                              fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT,
                              relief="flat", font=("Segoe UI", 9),
                              highlightthickness=1,
                              highlightbackground=ACCENT2,
                              highlightcolor=ACCENT, **kwargs)
        self.entry.pack(fill="x", ipady=4)

    def get(self) -> str:
        return self.var.get().strip()

    def set(self, value):
        self.var.set(value)

    def clear(self):
        self.var.set("")


class DataGrid(tk.Frame):
    """Scrollable Treeview that displays query results."""

    def __init__(self, parent):
        super().__init__(parent, bg=DARK_BG)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview",
                         background=TREE_ODD,
                         foreground=TEXT_LIGHT,
                         fieldbackground=TREE_ODD,
                         rowheight=26,
                         font=("Segoe UI", 9))
        style.configure("Custom.Treeview.Heading",
                         background=ACCENT2,
                         foreground=TEXT_LIGHT,
                         font=("Segoe UI", 9, "bold"),
                         relief="flat")
        style.map("Custom.Treeview",
                  background=[("selected", TREE_SEL)],
                  foreground=[("selected", TEXT_LIGHT)])

        self.tree = ttk.Treeview(self, show="headings",
                                  style="Custom.Treeview",
                                  selectmode="browse")

        v_scroll = ttk.Scrollbar(self, orient="vertical",
                                  command=self.tree.yview)
        h_scroll = ttk.Scrollbar(self, orient="horizontal",
                                  command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set,
                             xscrollcommand=h_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        h_scroll.grid(row=1, column=0, sticky="ew")

        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

    def load(self, columns: list, rows: list):
        """Populate the grid with fresh data."""
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = columns
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130, anchor="center", minwidth=60)

        for i, row in enumerate(rows):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end",
                              values=[str(v) if v is not None else "" for v in row],
                              tags=(tag,))

        self.tree.tag_configure("even", background=TREE_EVEN)
        self.tree.tag_configure("odd",  background=TREE_ODD)

    def selected_row(self):
        """Return the values of the currently selected row or None."""
        selected = self.tree.selection()
        if selected:
            return self.tree.item(selected[0])["values"]
        return None


class MainWindow(tk.Tk):
    """
    Root window – contains the sidebar navigation and the main content area.
    The controller (main.py) injects callbacks after instantiation.
    """

    def __init__(self):
        super().__init__()
        self.title("Creative Workshop Manager")
        self.configure(bg=DARK_BG)
        self.geometry("1200x720")
        self.minsize(900, 580)
        self._build_ui()

    # ── UI Construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_sidebar()
        self._build_content_area()

    def _build_sidebar(self):
        sidebar = tk.Frame(self, bg=PANEL_BG, width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # Logo / app name
        tk.Label(sidebar, text="🎨", font=("Segoe UI", 28),
                 bg=PANEL_BG, fg=ACCENT).pack(pady=(24, 4))
        tk.Label(sidebar, text="Creative\nWorkshop", font=("Segoe UI", 12, "bold"),
                 bg=PANEL_BG, fg=TEXT_LIGHT, justify="center").pack()
        tk.Label(sidebar, text="DB Manager", font=("Segoe UI", 8),
                 bg=PANEL_BG, fg=TEXT_MUTED).pack(pady=(0, 20))

        ttk.Separator(sidebar).pack(fill="x", padx=12)

        # Navigation sections
        self.nav_buttons: dict[str, tk.Button] = {}

        sections = [
            ("📋  Tables", [
                ("Studios",       "studios"),
                ("Artists",       "artists"),
                ("Members",       "members"),
                ("Materials",     "materials"),
                ("Tools",         "tools"),
                ("Workshops",     "workshops"),
                ("Registrations", "registrations"),
                ("WS Materials",  "ws_materials"),
                ("Tool Rentals",  "tool_rentals"),
            ]),
            ("🔍  Views", [
                ("Workshop Detail", "view_workshops"),
                ("Tools & Studios", "view_tools"),
                ("Member Regs",     "view_member_regs"),
            ]),
            ("📊  Inquiries", [
                ("Top Craft",        "inq_1"),
                ("Empty Studios",    "inq_2"),
                ("Top Artist",       "inq_3"),
                ("Inactive Members", "inq_4"),
                ("Materials Used",   "inq_5"),
                ("Tool Rentals",     "inq_6"),
            ]),
        ]

        for section_label, items in sections:
            tk.Label(sidebar, text=section_label, bg=PANEL_BG,
                     fg=TEXT_MUTED, font=("Segoe UI", 8, "bold"),
                     anchor="w").pack(fill="x", padx=16, pady=(14, 2))
            for display, key in items:
                btn = tk.Button(
                    sidebar, text=f"  {display}", bg=PANEL_BG, fg=TEXT_LIGHT,
                    relief="flat", anchor="w", font=("Segoe UI", 9),
                    activebackground=ACCENT2, activeforeground=TEXT_LIGHT,
                    cursor="hand2",
                    command=lambda k=key: self._nav_click(k),
                )
                btn.pack(fill="x", padx=8, ipady=4)
                self.nav_buttons[key] = btn

    def _build_content_area(self):
        self.content = tk.Frame(self, bg=DARK_BG)
        self.content.pack(side="left", fill="both", expand=True)

        # Header bar
        self.header_frame = tk.Frame(self.content, bg=ACCENT2, height=48)
        self.header_frame.pack(fill="x")
        self.header_frame.pack_propagate(False)
        self.header_label = tk.Label(
            self.header_frame, text="Select a section from the sidebar",
            bg=ACCENT2, fg=TEXT_LIGHT, font=("Segoe UI", 13, "bold"), anchor="w")
        self.header_label.pack(side="left", padx=20)

        # Status bar at the bottom
        self.status_var = tk.StringVar(value="Ready.")
        status_bar = tk.Label(self.content, textvariable=self.status_var,
                              bg=PANEL_BG, fg=TEXT_MUTED,
                              font=("Segoe UI", 8), anchor="w")
        status_bar.pack(side="bottom", fill="x", padx=10, pady=2)

        # Scrollable area for the main panel
        outer = tk.Frame(self.content, bg=DARK_BG)
        outer.pack(fill="both", expand=True, padx=16, pady=10)

        # Form panel (top)
        self.form_frame = tk.Frame(outer, bg=PANEL_BG,
                                   relief="flat", padx=16, pady=12)
        self.form_frame.pack(fill="x")

        # Action buttons row
        self.btn_frame = tk.Frame(outer, bg=DARK_BG)
        self.btn_frame.pack(fill="x", pady=6)

        # Data grid (bottom)
        self.grid = DataGrid(outer)
        self.grid.pack(fill="both", expand=True)

    # ── Navigation ───────────────────────────────────────────────────────────

    def _nav_click(self, key: str):
        # Highlight active nav button
        for k, btn in self.nav_buttons.items():
            btn.config(bg=ACCENT if k == key else PANEL_BG)
        if hasattr(self, "_on_nav"):
            self._on_nav(key)

    def set_nav_callback(self, callback):
        self._on_nav = callback

    # ── Public helpers used by controller ────────────────────────────────────

    def set_header(self, text: str):
        self.header_label.config(text=f"  {text}")

    def set_status(self, text: str, ok: bool = True):
        self.status_var.set(text)
        self.status_var_color = SUCCESS_CLR if ok else ACCENT  # informational only

    def clear_form(self):
        for widget in self.form_frame.winfo_children():
            widget.destroy()
        for widget in self.btn_frame.winfo_children():
            widget.destroy()

    def show_message(self, title: str, message: str, error: bool = False):
        if error:
            messagebox.showerror(title, message, parent=self)
        else:
            messagebox.showinfo(title, message, parent=self)

    def ask_confirm(self, title: str, message: str) -> bool:
        return messagebox.askyesno(title, message, parent=self)
