"""
main.py - Controller Layer
Entry point. Wires GUI events (View) to database operations (Model).
Run:  python main.py
"""

import tkinter as tk
from tkinter import messagebox

from db_manager import DBManager
from gui_layout import MainWindow, LabeledEntry, StyledButton, ACCENT, ACCENT2, DARK_BG, PANEL_BG, TEXT_LIGHT, TEXT_MUTED


class AppController:
    """
    Links every sidebar navigation action to form rendering
    and CRUD operations via DBManager.
    """

    TABLE_MAP = {
        "studios":       ("Studio",                "Studios"),
        "artists":       ("Artist",                "Artists"),
        "members":       ("Member",                "Members"),
        "materials":     ("Material",              "Materials"),
        "tools":         ("Tool",                  "Tools"),
        "workshops":     ("Workshop",              "Workshops"),
        "registrations": ("Workshop_Registration", "Workshop Registrations"),
        "ws_materials":  ("Workshop_Material",     "Workshop Materials"),
        "tool_rentals":  ("Tool_Rental",           "Tool Rentals"),
    }

    INQUIRY_MAP = {
        "inq_1": ("Top Craft Last Month",       "inquiry_top_craft_last_month"),
        "inq_2": ("Studios With No Bookings",   "inquiry_studios_no_bookings_last_month"),
        "inq_3": ("Top Resident Artist",        "inquiry_top_resident_artist_last_month"),
        "inq_4": ("Inactive Members",           "inquiry_inactive_members"),
        "inq_5": ("Materials Consumed",         "inquiry_materials_consumed_last_month"),
        "inq_6": ("Tool Rental Counts",         "inquiry_tool_rental_counts"),
    }

    VIEW_MAP = {
        "view_workshops":   ("Workshop Details (JOIN)",   "get_workshops_with_details"),
        "view_tools":       ("Tools & Studios (JOIN)",    "get_tools_with_studio"),
        "view_member_regs": ("Member Registrations (JOIN)", "get_member_registrations"),
    }

    def __init__(self):
        self.db = self._init_db()
        self.view = MainWindow()
        self.view.set_nav_callback(self._handle_nav)
        self._current_section = None  # track active nav key
        self._build_splash()

    # ── DB Initialisation ────────────────────────────────────────────────────

    def _init_db(self) -> DBManager:
        try:
            return DBManager()
        except ConnectionError as exc:
            messagebox.showerror("Connection Failed",
                                 f"{exc}\n\nCheck SQL Server and try again.")
            raise SystemExit(1) from exc

    # ── Splash / Welcome ─────────────────────────────────────────────────────

    def _build_splash(self):
        self.view.set_header("Welcome — Creative Workshop DB Manager")
        self.view.clear_form()

        frame = self.view.form_frame
        tk.Label(frame, text="Connected to CreativeWorkshopDB on localhost",
                 bg=PANEL_BG, fg="#2ECC71",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(frame, text="Use the sidebar to browse tables, run complex views, or execute project inquiries.",
                 bg=PANEL_BG, fg=TEXT_MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 0))
        self.view.set_status("Connected ✓")

    # ── Navigation Router ─────────────────────────────────────────────────────

    def _handle_nav(self, key: str):
        self._current_section = key

        if key in self.TABLE_MAP:
            self._show_table_section(key)
        elif key in self.INQUIRY_MAP:
            title, method = self.INQUIRY_MAP[key]
            self._run_read_only(title, method)
        elif key in self.VIEW_MAP:
            title, method = self.VIEW_MAP[key]
            self._run_read_only(title, method)

    # ── Read-Only Sections (Inquiries & Views) ───────────────────────────────

    def _run_read_only(self, title: str, db_method: str):
        self.view.set_header(title)
        self.view.clear_form()
        try:
            cols, rows = getattr(self.db, db_method)()
            self.view.grid.load(cols, rows)
            self.view.set_status(f"{len(rows)} row(s) returned.")
        except RuntimeError as exc:
            self.view.show_message("Query Error", str(exc), error=True)
            self.view.set_status(f"Error: {exc}", ok=False)

    # ── CRUD Table Sections ───────────────────────────────────────────────────

    def _show_table_section(self, key: str):
        _, display = self.TABLE_MAP[key]
        self.view.set_header(display)
        self.view.clear_form()
        self._render_form(key)
        self._load_table(key)

    def _load_table(self, key: str):
        method_map = {
            "studios":       self.db.get_all_studios,
            "artists":       self.db.get_all_artists,
            "members":       self.db.get_all_members,
            "materials":     self.db.get_all_materials,
            "tools":         self.db.get_all_tools,
            "workshops":     self.db.get_all_workshops,
            "registrations": self.db.get_all_workshop_registrations,
            "ws_materials":  self.db.get_all_workshop_materials,
            "tool_rentals":  self.db.get_all_tool_rentals,
        }
        try:
            cols, rows = method_map[key]()
            self.view.grid.load(cols, rows)
            self.view.set_status(f"{len(rows)} row(s) loaded.")
        except RuntimeError as exc:
            self.view.show_message("Load Error", str(exc), error=True)

    # ── Form Rendering (per-table) ────────────────────────────────────────────

    def _render_form(self, key: str):
        """Dispatch to the correct form builder."""
        builders = {
            "studios":       self._form_studios,
            "artists":       self._form_artists,
            "members":       self._form_members,
            "materials":     self._form_materials,
            "tools":         self._form_tools,
            "workshops":     self._form_workshops,
            "registrations": self._form_registrations,
            "ws_materials":  self._form_ws_materials,
            "tool_rentals":  self._form_tool_rentals,
        }
        builders[key]()

    # ── Individual Form Builders ──────────────────────────────────────────────

    def _make_field_row(self, parent, fields: list[str]) -> dict[str, LabeledEntry]:
        """Create a horizontal row of LabeledEntry widgets."""
        widgets: dict[str, LabeledEntry] = {}
        row = tk.Frame(parent, bg=PANEL_BG)
        row.pack(fill="x", pady=4)
        for label in fields:
            entry = LabeledEntry(row, label)
            entry.pack(side="left", expand=True, fill="x", padx=4)
            widgets[label] = entry
        return widgets

    def _action_row(self, parent, buttons: list[tuple]):
        """Create a row of styled action buttons."""
        row = tk.Frame(self.view.btn_frame, bg=DARK_BG)
        row.pack(fill="x")
        for text, command, color in buttons:
            StyledButton(row, text=text, command=command, color=color).pack(
                side="left", padx=4, pady=2)

    # ── Studios ──────────────────────────────────────────────────────────────

    def _form_studios(self):
        f = self.view.form_frame
        w = self._make_field_row(f, ["studio_id", "name", "space", "capacity", "studio_type"])

        def get_vals():
            return (int(w["studio_id"].get()), w["name"].get(),
                    w["space"].get(), int(w["capacity"].get()), w["studio_type"].get())

        def on_insert():
            try:
                self.db.insert_studio(*get_vals())
                self._refresh("Studio added.", "studios")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_update():
            try:
                self.db.update_studio(*get_vals())
                self._refresh("Studio updated.", "studios")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_delete():
            try:
                sid = int(w["studio_id"].get())
                if self.view.ask_confirm("Delete", f"Delete Studio ID {sid}?"):
                    self.db.delete_studio(sid)
                    self._refresh("Studio deleted.", "studios")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_fill():
            row = self.view.grid.selected_row()
            if row:
                for key, val in zip(["studio_id", "name", "space", "capacity", "studio_type"], row):
                    w[key].set(val)

        self._action_row(f, [
            ("➕ Insert", on_insert, ACCENT),
            ("✏️  Update", on_update, ACCENT2),
            ("🗑️  Delete", on_delete, "#6C2A2A"),
            ("⬆️  Fill from selection", on_fill, "#2A4A6C"),
        ])

    # ── Artists ───────────────────────────────────────────────────────────────

    def _form_artists(self):
        f = self.view.form_frame
        w = self._make_field_row(f, ["artist_id", "name"])

        def on_insert():
            try:
                self.db.insert_artist(int(w["artist_id"].get()), w["name"].get())
                self._refresh("Artist added.", "artists")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_update():
            try:
                self.db.update_artist(int(w["artist_id"].get()), w["name"].get())
                self._refresh("Artist updated.", "artists")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_delete():
            try:
                aid = int(w["artist_id"].get())
                if self.view.ask_confirm("Delete", f"Delete Artist ID {aid}?"):
                    self.db.delete_artist(aid)
                    self._refresh("Artist deleted.", "artists")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_fill():
            row = self.view.grid.selected_row()
            if row:
                w["artist_id"].set(row[0]); w["name"].set(row[1])

        self._action_row(f, [
            ("➕ Insert", on_insert, ACCENT),
            ("✏️  Update", on_update, ACCENT2),
            ("🗑️  Delete", on_delete, "#6C2A2A"),
            ("⬆️  Fill from selection", on_fill, "#2A4A6C"),
        ])

    # ── Members ───────────────────────────────────────────────────────────────

    def _form_members(self):
        f = self.view.form_frame
        w = self._make_field_row(f, ["member_id", "name"])

        def on_insert():
            try:
                self.db.insert_member(int(w["member_id"].get()), w["name"].get())
                self._refresh("Member added.", "members")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_update():
            try:
                self.db.update_member(int(w["member_id"].get()), w["name"].get())
                self._refresh("Member updated.", "members")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_delete():
            try:
                mid = int(w["member_id"].get())
                if self.view.ask_confirm("Delete", f"Delete Member ID {mid}?"):
                    self.db.delete_member(mid)
                    self._refresh("Member deleted.", "members")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_fill():
            row = self.view.grid.selected_row()
            if row:
                w["member_id"].set(row[0]); w["name"].set(row[1])

        self._action_row(f, [
            ("➕ Insert", on_insert, ACCENT),
            ("✏️  Update", on_update, ACCENT2),
            ("🗑️  Delete", on_delete, "#6C2A2A"),
            ("⬆️  Fill from selection", on_fill, "#2A4A6C"),
        ])

    # ── Materials ─────────────────────────────────────────────────────────────

    def _form_materials(self):
        f = self.view.form_frame
        w = self._make_field_row(f, ["material_id", "material_name"])

        def on_insert():
            try:
                self.db.insert_material(int(w["material_id"].get()), w["material_name"].get())
                self._refresh("Material added.", "materials")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_update():
            try:
                self.db.update_material(int(w["material_id"].get()), w["material_name"].get())
                self._refresh("Material updated.", "materials")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_delete():
            try:
                mid = int(w["material_id"].get())
                if self.view.ask_confirm("Delete", f"Delete Material ID {mid}?"):
                    self.db.delete_material(mid)
                    self._refresh("Material deleted.", "materials")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_fill():
            row = self.view.grid.selected_row()
            if row:
                w["material_id"].set(row[0]); w["material_name"].set(row[1])

        self._action_row(f, [
            ("➕ Insert", on_insert, ACCENT),
            ("✏️  Update", on_update, ACCENT2),
            ("🗑️  Delete", on_delete, "#6C2A2A"),
            ("⬆️  Fill from selection", on_fill, "#2A4A6C"),
        ])

    # ── Tools ─────────────────────────────────────────────────────────────────

    def _form_tools(self):
        f = self.view.form_frame
        w = self._make_field_row(f, ["tool_id", "name", "description", "studio_id"])

        def get_vals():
            return (int(w["tool_id"].get()), w["name"].get(),
                    w["description"].get(), int(w["studio_id"].get()))

        def on_insert():
            try:
                self.db.insert_tool(*get_vals())
                self._refresh("Tool added.", "tools")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_update():
            try:
                self.db.update_tool(*get_vals())
                self._refresh("Tool updated.", "tools")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_delete():
            try:
                tid = int(w["tool_id"].get())
                if self.view.ask_confirm("Delete", f"Delete Tool ID {tid}?"):
                    self.db.delete_tool(tid)
                    self._refresh("Tool deleted.", "tools")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_fill():
            row = self.view.grid.selected_row()
            if row:
                for key, val in zip(["tool_id", "name", "description", "studio_id"], row):
                    w[key].set(val)

        self._action_row(f, [
            ("➕ Insert", on_insert, ACCENT),
            ("✏️  Update", on_update, ACCENT2),
            ("🗑️  Delete", on_delete, "#6C2A2A"),
            ("⬆️  Fill from selection", on_fill, "#2A4A6C"),
        ])

    # ── Workshops ─────────────────────────────────────────────────────────────

    def _form_workshops(self):
        f = self.view.form_frame
        row1 = self._make_field_row(f, ["workshop_id", "workshop_name", "craft"])
        row2 = self._make_field_row(f, ["date_of_start (YYYY-MM-DD)", "studio_id", "resident_id"])

        def get_vals():
            return (int(row1["workshop_id"].get()), row1["workshop_name"].get(),
                    row1["craft"].get(), row2["date_of_start (YYYY-MM-DD)"].get(),
                    int(row2["studio_id"].get()), int(row2["resident_id"].get()))

        def on_insert():
            try:
                self.db.insert_workshop(*get_vals())
                self._refresh("Workshop added.", "workshops")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_update():
            try:
                self.db.update_workshop(*get_vals())
                self._refresh("Workshop updated.", "workshops")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_delete():
            try:
                wid = int(row1["workshop_id"].get())
                if self.view.ask_confirm("Delete", f"Delete Workshop ID {wid}?"):
                    self.db.delete_workshop(wid)
                    self._refresh("Workshop deleted.", "workshops")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_fill():
            row = self.view.grid.selected_row()
            if row:
                keys1 = ["workshop_id", "workshop_name", "craft"]
                keys2 = ["date_of_start (YYYY-MM-DD)", "studio_id", "resident_id"]
                for k, v in zip(keys1, row[:3]):
                    row1[k].set(v)
                for k, v in zip(keys2, row[3:]):
                    row2[k].set(v)

        self._action_row(f, [
            ("➕ Insert", on_insert, ACCENT),
            ("✏️  Update", on_update, ACCENT2),
            ("🗑️  Delete", on_delete, "#6C2A2A"),
            ("⬆️  Fill from selection", on_fill, "#2A4A6C"),
        ])

    # ── Workshop Registrations ────────────────────────────────────────────────

    def _form_registrations(self):
        f = self.view.form_frame
        w = self._make_field_row(f, ["member_id", "workshop_id", "registration_date (YYYY-MM-DD)"])

        def on_insert():
            try:
                self.db.insert_workshop_registration(
                    int(w["member_id"].get()),
                    int(w["workshop_id"].get()),
                    w["registration_date (YYYY-MM-DD)"].get() or None,
                )
                self._refresh("Registration added.", "registrations")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_delete():
            try:
                mid = int(w["member_id"].get())
                wid = int(w["workshop_id"].get())
                if self.view.ask_confirm("Delete", f"Remove Member {mid} from Workshop {wid}?"):
                    self.db.delete_workshop_registration(mid, wid)
                    self._refresh("Registration removed.", "registrations")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_fill():
            row = self.view.grid.selected_row()
            if row:
                w["member_id"].set(row[0])
                w["workshop_id"].set(row[1])
                w["registration_date (YYYY-MM-DD)"].set(row[2])

        self._action_row(f, [
            ("➕ Insert", on_insert, ACCENT),
            ("🗑️  Delete", on_delete, "#6C2A2A"),
            ("⬆️  Fill from selection", on_fill, "#2A4A6C"),
        ])

    # ── Workshop Materials ─────────────────────────────────────────────────────

    def _form_ws_materials(self):
        f = self.view.form_frame
        w = self._make_field_row(f, ["workshop_id", "material_id", "quantity"])

        def on_insert():
            try:
                self.db.insert_workshop_material(
                    int(w["workshop_id"].get()),
                    int(w["material_id"].get()),
                    int(w["quantity"].get()),
                )
                self._refresh("Workshop material added.", "ws_materials")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_update():
            try:
                self.db.update_workshop_material_quantity(
                    int(w["workshop_id"].get()),
                    int(w["material_id"].get()),
                    int(w["quantity"].get()),
                )
                self._refresh("Quantity updated.", "ws_materials")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_delete():
            try:
                wid = int(w["workshop_id"].get())
                mid = int(w["material_id"].get())
                if self.view.ask_confirm("Delete", f"Remove material {mid} from workshop {wid}?"):
                    self.db.delete_workshop_material(wid, mid)
                    self._refresh("Record removed.", "ws_materials")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_fill():
            row = self.view.grid.selected_row()
            if row:
                w["workshop_id"].set(row[0])
                w["material_id"].set(row[1])
                w["quantity"].set(row[2])

        self._action_row(f, [
            ("➕ Insert", on_insert, ACCENT),
            ("✏️  Update Qty", on_update, ACCENT2),
            ("🗑️  Delete", on_delete, "#6C2A2A"),
            ("⬆️  Fill from selection", on_fill, "#2A4A6C"),
        ])

    # ── Tool Rentals ──────────────────────────────────────────────────────────

    def _form_tool_rentals(self):
        f = self.view.form_frame
        row1 = self._make_field_row(f, ["rental_id (auto)", "member_id", "tool_id"])
        row2 = self._make_field_row(f, ["pick_up_time (YYYY-MM-DD HH:MM)", "returning_condition"])

        def on_insert():
            try:
                self.db.insert_tool_rental(
                    int(row1["member_id"].get()),
                    int(row1["tool_id"].get()),
                    row2["pick_up_time (YYYY-MM-DD HH:MM)"].get(),
                    row2["returning_condition"].get(),
                )
                self._refresh("Rental added.", "tool_rentals")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_update():
            try:
                self.db.update_tool_rental(
                    int(row1["rental_id (auto)"].get()),
                    int(row1["member_id"].get()),
                    int(row1["tool_id"].get()),
                    row2["pick_up_time (YYYY-MM-DD HH:MM)"].get(),
                    row2["returning_condition"].get(),
                )
                self._refresh("Rental updated.", "tool_rentals")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_delete():
            try:
                rid = int(row1["rental_id (auto)"].get())
                if self.view.ask_confirm("Delete", f"Delete Rental ID {rid}?"):
                    self.db.delete_tool_rental(rid)
                    self._refresh("Rental deleted.", "tool_rentals")
            except Exception as e:
                self.view.show_message("Error", str(e), error=True)

        def on_fill():
            row = self.view.grid.selected_row()
            if row:
                row1["rental_id (auto)"].set(row[0])
                row1["member_id"].set(row[1])
                row1["tool_id"].set(row[2])
                row2["pick_up_time (YYYY-MM-DD HH:MM)"].set(row[3])
                row2["returning_condition"].set(row[4])

        self._action_row(f, [
            ("➕ Insert", on_insert, ACCENT),
            ("✏️  Update", on_update, ACCENT2),
            ("🗑️  Delete", on_delete, "#6C2A2A"),
            ("⬆️  Fill from selection", on_fill, "#2A4A6C"),
        ])

    # ── Utility ───────────────────────────────────────────────────────────────

    def _refresh(self, status_msg: str, key: str):
        self.view.set_status(status_msg)
        self._load_table(key)

    # ── Run ───────────────────────────────────────────────────────────────────

    def run(self):
        try:
            self.view.mainloop()
        finally:
            self.db.close()


# ── Entry Point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    AppController().run()
