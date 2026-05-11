"""
db_manager.py - Database Logic Layer
Handles all SQL Server operations for the Creative Workshop DB.
"""

import pyodbc
from datetime import date


class DBManager:
    """Manages all database interactions for CreativeWorkshopDB."""

    def __init__(self, server: str = "localhost", database: str = "CreativeWorkshopDB"):
        self.server = server
        self.database = database
        self.connection = None
        self._connect()

    # ── Connection ────────────────────────────────────────────────────────────

    def _connect(self):
        """Establish a connection to SQL Server via Windows Authentication."""
        try:
            conn_str = (
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={self.server};"
                f"DATABASE={self.database};"
                "Trusted_Connection=yes;"
            )
            self.connection = pyodbc.connect(conn_str)
            self.connection.autocommit = False
        except pyodbc.Error as exc:
            raise ConnectionError(f"Failed to connect to database: {exc}") from exc

    def _cursor(self):
        """Return a fresh cursor, reconnecting if the connection dropped."""
        try:
            self.connection.cursor()          # lightweight liveness check
        except Exception:
            self._connect()
        return self.connection.cursor()

    def close(self):
        """Close the database connection."""
        if self.connection:
            self.connection.close()

    # ── Generic helpers ───────────────────────────────────────────────────────

    def _execute_query(self, sql: str, params: tuple = ()):
        """Execute a SELECT query and return (columns, rows)."""
        try:
            cur = self._cursor()
            cur.execute(sql, params)
            columns = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            return columns, rows
        except pyodbc.Error as exc:
            raise RuntimeError(f"Query error: {exc}") from exc

    def _execute_write(self, sql: str, params: tuple = ()):
        """Execute INSERT / UPDATE / DELETE and commit."""
        try:
            cur = self._cursor()
            cur.execute(sql, params)
            self.connection.commit()
        except pyodbc.Error as exc:
            self.connection.rollback()
            raise RuntimeError(f"Write error: {exc}") from exc

    # ══════════════════════════════════════════════════════════════════════════
    #  INSERT
    # ══════════════════════════════════════════════════════════════════════════

    def insert_studio(self, studio_id: int, name: str, space: str,
                      capacity: int, studio_type: str):
        sql = ("INSERT INTO Studio (studio_id, name, space, capacity, studio_type) "
               "VALUES (?, ?, ?, ?, ?)")
        self._execute_write(sql, (studio_id, name, space, capacity, studio_type))

    def insert_artist(self, artist_id: int, name: str):
        self._execute_write(
            "INSERT INTO Artist (artist_id, name) VALUES (?, ?)", (artist_id, name))

    def insert_member(self, member_id: int, name: str):
        self._execute_write(
            "INSERT INTO Member (member_id, name) VALUES (?, ?)", (member_id, name))

    def insert_material(self, material_id: int, material_name: str):
        self._execute_write(
            "INSERT INTO Material (material_id, material_name) VALUES (?, ?)",
            (material_id, material_name))

    def insert_tool(self, tool_id: int, name: str, description: str, studio_id: int):
        self._execute_write(
            "INSERT INTO Tool (tool_id, name, description, studio_id) VALUES (?, ?, ?, ?)",
            (tool_id, name, description, studio_id))

    def insert_workshop(self, workshop_id: int, workshop_name: str, craft: str,
                        date_of_start: str, studio_id: int, resident_id: int):
        self._execute_write(
            ("INSERT INTO Workshop (workshop_id, workshop_name, craft, "
             "date_of_start, studio_id, resident_id) VALUES (?, ?, ?, ?, ?, ?)"),
            (workshop_id, workshop_name, craft, date_of_start, studio_id, resident_id))

    def insert_workshop_registration(self, member_id: int, workshop_id: int,
                                     registration_date: str = None):
        reg_date = registration_date or str(date.today())
        self._execute_write(
            ("INSERT INTO Workshop_Registration (member_id, workshop_id, registration_date) "
             "VALUES (?, ?, ?)"),
            (member_id, workshop_id, reg_date))

    def insert_workshop_material(self, workshop_id: int, material_id: int, quantity: int):
        self._execute_write(
            ("INSERT INTO Workshop_Material (workshop_id, material_id, quantity) "
             "VALUES (?, ?, ?)"),
            (workshop_id, material_id, quantity))

    def insert_tool_rental(self, member_id: int, tool_id: int,
                           pick_up_time: str, returning_condition: str):
        self._execute_write(
            ("INSERT INTO Tool_Rental (member_id, tool_id, pick_up_time, returning_condition) "
             "VALUES (?, ?, ?, ?)"),
            (member_id, tool_id, pick_up_time, returning_condition))

    # ══════════════════════════════════════════════════════════════════════════
    #  UPDATE
    # ══════════════════════════════════════════════════════════════════════════

    def update_studio(self, studio_id: int, name: str, space: str,
                      capacity: int, studio_type: str):
        self._execute_write(
            ("UPDATE Studio SET name=?, space=?, capacity=?, studio_type=? "
             "WHERE studio_id=?"),
            (name, space, capacity, studio_type, studio_id))

    def update_artist(self, artist_id: int, name: str):
        self._execute_write(
            "UPDATE Artist SET name=? WHERE artist_id=?", (name, artist_id))

    def update_member(self, member_id: int, name: str):
        self._execute_write(
            "UPDATE Member SET name=? WHERE member_id=?", (name, member_id))

    def update_material(self, material_id: int, material_name: str):
        self._execute_write(
            "UPDATE Material SET material_name=? WHERE material_id=?",
            (material_name, material_id))

    def update_tool(self, tool_id: int, name: str, description: str, studio_id: int):
        self._execute_write(
            "UPDATE Tool SET name=?, description=?, studio_id=? WHERE tool_id=?",
            (name, description, studio_id, tool_id))

    def update_workshop(self, workshop_id: int, workshop_name: str, craft: str,
                        date_of_start: str, studio_id: int, resident_id: int):
        self._execute_write(
            ("UPDATE Workshop SET workshop_name=?, craft=?, date_of_start=?, "
             "studio_id=?, resident_id=? WHERE workshop_id=?"),
            (workshop_name, craft, date_of_start, studio_id, resident_id, workshop_id))

    def update_tool_rental(self, rental_id: int, member_id: int, tool_id: int,
                           pick_up_time: str, returning_condition: str):
        self._execute_write(
            ("UPDATE Tool_Rental SET member_id=?, tool_id=?, pick_up_time=?, "
             "returning_condition=? WHERE rental_id=?"),
            (member_id, tool_id, pick_up_time, returning_condition, rental_id))

    def update_workshop_material_quantity(self, workshop_id: int,
                                          material_id: int, quantity: int):
        self._execute_write(
            ("UPDATE Workshop_Material SET quantity=? "
             "WHERE workshop_id=? AND material_id=?"),
            (quantity, workshop_id, material_id))

    # ══════════════════════════════════════════════════════════════════════════
    #  DELETE
    # ══════════════════════════════════════════════════════════════════════════

    def delete_studio(self, studio_id: int):
        self._execute_write("DELETE FROM Studio WHERE studio_id=?", (studio_id,))

    def delete_artist(self, artist_id: int):
        self._execute_write("DELETE FROM Artist WHERE artist_id=?", (artist_id,))

    def delete_member(self, member_id: int):
        self._execute_write("DELETE FROM Member WHERE member_id=?", (member_id,))

    def delete_material(self, material_id: int):
        self._execute_write("DELETE FROM Material WHERE material_id=?", (material_id,))

    def delete_tool(self, tool_id: int):
        self._execute_write("DELETE FROM Tool WHERE tool_id=?", (tool_id,))

    def delete_workshop(self, workshop_id: int):
        self._execute_write("DELETE FROM Workshop WHERE workshop_id=?", (workshop_id,))

    def delete_workshop_registration(self, member_id: int, workshop_id: int):
        self._execute_write(
            "DELETE FROM Workshop_Registration WHERE member_id=? AND workshop_id=?",
            (member_id, workshop_id))

    def delete_workshop_material(self, workshop_id: int, material_id: int):
        self._execute_write(
            "DELETE FROM Workshop_Material WHERE workshop_id=? AND material_id=?",
            (workshop_id, material_id))

    def delete_tool_rental(self, rental_id: int):
        self._execute_write("DELETE FROM Tool_Rental WHERE rental_id=?", (rental_id,))

    # ══════════════════════════════════════════════════════════════════════════
    #  SELECT – Simple (single table)
    # ══════════════════════════════════════════════════════════════════════════

    def get_all_studios(self):
        return self._execute_query("SELECT * FROM Studio")

    def get_all_artists(self):
        return self._execute_query("SELECT * FROM Artist")

    def get_all_members(self):
        return self._execute_query("SELECT * FROM Member")

    def get_all_materials(self):
        return self._execute_query("SELECT * FROM Material")

    def get_all_tools(self):
        return self._execute_query("SELECT * FROM Tool")

    def get_all_workshops(self):
        return self._execute_query("SELECT * FROM Workshop")

    def get_all_workshop_registrations(self):
        return self._execute_query("SELECT * FROM Workshop_Registration")

    def get_all_workshop_materials(self):
        return self._execute_query("SELECT * FROM Workshop_Material")

    def get_all_tool_rentals(self):
        return self._execute_query("SELECT * FROM Tool_Rental")

    # ══════════════════════════════════════════════════════════════════════════
    #  SELECT – Complex (JOINs / Project Inquiries)
    # ══════════════════════════════════════════════════════════════════════════

    def inquiry_top_craft_last_month(self):
        """Inquiry 1 – Craft with maximum participants last month."""
        sql = """
            SELECT TOP 1 craft, COUNT(member_id) AS Participants
            FROM Workshop W
            JOIN Workshop_Registration WR ON W.workshop_id = WR.workshop_id
            WHERE MONTH(date_of_start) = MONTH(GETDATE()) - 1
            GROUP BY craft
            ORDER BY Participants DESC
        """
        return self._execute_query(sql)

    def inquiry_studios_no_bookings_last_month(self):
        """Inquiry 2 – Studios with no bookings last month."""
        sql = """
            SELECT name
            FROM Studio
            WHERE studio_id NOT IN (
                SELECT studio_id FROM Workshop
                WHERE MONTH(date_of_start) = MONTH(GETDATE()) - 1
            )
        """
        return self._execute_query(sql)

    def inquiry_top_resident_artist_last_month(self):
        """Inquiry 3 – Resident artist with highest workshops last month."""
        sql = """
            SELECT TOP 1 A.name, COUNT(W.workshop_id) AS Total
            FROM Artist A
            JOIN Workshop W ON A.artist_id = W.resident_id
            WHERE MONTH(W.date_of_start) = MONTH(GETDATE()) - 1
            GROUP BY A.name
            ORDER BY Total DESC
        """
        return self._execute_query(sql)

    def inquiry_inactive_members(self):
        """Inquiry 4 – Members who did not rent tools or join workshops last month."""
        sql = """
            SELECT name FROM Member
            WHERE member_id NOT IN (SELECT member_id FROM Tool_Rental)
              AND member_id NOT IN (SELECT member_id FROM Workshop_Registration)
        """
        return self._execute_query(sql)

    def inquiry_materials_consumed_last_month(self):
        """Inquiry 5 – Raw materials consumed by each workshop last month."""
        sql = """
            SELECT W.workshop_name, M.material_name, WM.quantity
            FROM Workshop W
            JOIN Workshop_Material WM ON W.workshop_id = WM.workshop_id
            JOIN Material M ON WM.material_id = M.material_id
            WHERE MONTH(W.date_of_start) = MONTH(GETDATE()) - 1
        """
        return self._execute_query(sql)

    def inquiry_tool_rental_counts(self):
        """Inquiry 6 – Tool description and total number of times rented."""
        sql = """
            SELECT T.name, T.description, COUNT(TR.tool_id) AS RentalCount
            FROM Tool T
            LEFT JOIN Tool_Rental TR ON T.tool_id = TR.tool_id
            GROUP BY T.name, T.description
        """
        return self._execute_query(sql)

    def get_workshops_with_details(self):
        """Complex JOIN: workshops with studio name and resident artist name."""
        sql = """
            SELECT W.workshop_id, W.workshop_name, W.craft, W.date_of_start,
                   S.name AS Studio, A.name AS Resident_Artist
            FROM Workshop W
            JOIN Studio S ON W.studio_id = S.studio_id
            JOIN Artist A ON W.resident_id = A.artist_id
        """
        return self._execute_query(sql)

    def get_tools_with_studio(self):
        """Complex JOIN: tools with their studio name."""
        sql = """
            SELECT T.tool_id, T.name AS Tool, T.description,
                   S.name AS Studio, S.studio_type
            FROM Tool T
            JOIN Studio S ON T.studio_id = S.studio_id
        """
        return self._execute_query(sql)

    def get_member_registrations(self):
        """Complex JOIN: member registrations with workshop and studio info."""
        sql = """
            SELECT M.name AS Member, W.workshop_name, W.craft,
                   S.name AS Studio, WR.registration_date
            FROM Workshop_Registration WR
            JOIN Member M ON WR.member_id = M.member_id
            JOIN Workshop W ON WR.workshop_id = W.workshop_id
            JOIN Studio S ON W.studio_id = S.studio_id
        """
        return self._execute_query(sql)
