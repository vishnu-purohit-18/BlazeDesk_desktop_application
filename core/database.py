import sqlite3
import threading
import datetime
import os

class DatabaseManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(DatabaseManager, cls).__new__(cls)
                cls._instance._initialize()
            return cls._instance

    def _initialize(self):
        try:
            self.db_path = "blazedesk.db"
            self._create_tables()
            print("Connected to SQLite successfully.")
        except Exception as e:
            print(f"Error initializing database: {e}")

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Access columns by name
        return conn

    def _create_tables(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Clipboard Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clipboard (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT UNIQUE,
                    category TEXT DEFAULT 'text',
                    pinned BOOLEAN DEFAULT 0,
                    created_at TIMESTAMP
                )
            """)

            # Notes Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT,
                    content TEXT,
                    folder TEXT DEFAULT 'General',
                    created_at TIMESTAMP,
                    updated_at TIMESTAMP
                )
            """)

                CREATE TABLE IF NOT EXISTS focus_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    duration INTEGER,
                    date TIMESTAMP
                )
            """)

            # System Stats Table (Generic Key-Value)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS system_stats (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updated_at TIMESTAMP
                )
            """)
            conn.commit()

    def is_connected(self):
        return True # SQLite is file-based, effectively always connected if permission exists

    # --- Clipboard Methods ---
    def add_clipboard_item(self, content, category="text"):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                now = datetime.datetime.now()
                # Insert or Update timestamp if exists
                # SQLite INSERT OR REPLACE replaces correct row but changes ID?
                # Better: Check exist.
                cursor.execute("SELECT id FROM clipboard WHERE content = ?", (content,))
                existing = cursor.fetchone()
                
                if existing:
                    cursor.execute("UPDATE clipboard SET created_at = ? WHERE id = ?", (now, existing['id']))
                else:
                    cursor.execute("""
                        INSERT INTO clipboard (content, category, pinned, created_at)
                        VALUES (?, ?, 0, ?)
                    """, (content, category, now))
                conn.commit()
        except Exception as e:
            print(f"Error adding clipboard item: {e}")

    def get_clipboard_history(self, limit=50, search_query=None):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                query = "SELECT * FROM clipboard"
                params = []
                
                if search_query:
                    query += " WHERE content LIKE ?"
                    params.append(f"%{search_query}%")
                
                query += " ORDER BY pinned DESC, created_at DESC LIMIT ?"
                params.append(limit)
                
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error fetching clipboard: {e}")
            return []

    def delete_clipboard_item(self, item_id):
        try:
            with self.get_connection() as conn:
                conn.execute("DELETE FROM clipboard WHERE id = ?", (item_id,))
                conn.commit()
        except Exception as e:
            print(f"Error deleting clipboard item: {e}")

    def toggle_pin_clipboard_item(self, item_id, current_pin_status):
        # We can just negate the current status, but passed status is useful.
        # SQLite uses 0/1 for boolean.
        new_status = 0 if current_pin_status else 1
        try:
            with self.get_connection() as conn:
                conn.execute("UPDATE clipboard SET pinned = ? WHERE id = ?", (new_status, item_id))
                conn.commit()
        except Exception as e:
            print(f"Error toggling pin: {e}")

    def clear_clipboard_history(self):
        try:
            with self.get_connection() as conn:
                conn.execute("DELETE FROM clipboard WHERE pinned = 0")
                conn.commit()
        except Exception as e:
            print(f"Error clearing clipboard: {e}")

    # --- Notes Methods ---
    def add_note(self, title, content, folder="General"):
        try:
            with self.get_connection() as conn:
                now = datetime.datetime.now()
                conn.execute("""
                    INSERT INTO notes (title, content, folder, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?)
                """, (title, content, folder, now, now))
                conn.commit()
        except Exception as e:
            print(f"Error adding note: {e}")

    def update_note(self, note_id, title, content, folder="General"):
        try:
            with self.get_connection() as conn:
                now = datetime.datetime.now()
                conn.execute("""
                    UPDATE notes 
                    SET title=?, content=?, folder=?, updated_at=?
                    WHERE id=?
                """, (title, content, folder, now, note_id))
                conn.commit()
        except Exception as e:
            print(f"Error updating note: {e}")

    def delete_note(self, note_id):
        try:
            with self.get_connection() as conn:
                conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
                conn.commit()
        except Exception as e:
            print(f"Error deleting note: {e}")

    def get_notes(self, folder=None):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                query = "SELECT * FROM notes"
                params = []
                
                if folder:
                    query += " WHERE folder = ?"
                    params.append(folder)
                
                query += " ORDER BY updated_at DESC"
                cursor.execute(query, params)
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            print(f"Error fetching notes: {e}")
            return []

    def get_folders(self):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT DISTINCT folder FROM notes ORDER BY folder")
                folders = [row['folder'] for row in cursor.fetchall()]
                if "General" not in folders:
                    folders.insert(0, "General")
                return folders
        except Exception as e:
            print(f"Error fetching folders: {e}")
            return ["General"]

    # --- Focus Mode Methods ---
    def log_focus_session(self, duration_minutes):
        try:
            with self.get_connection() as conn:
                now = datetime.datetime.now()
                conn.execute("""
                    INSERT INTO focus_sessions (duration, date)
                    VALUES (?, ?)
                """, (duration_minutes, now))
                conn.commit()
        except Exception as e:
            print(f"Error logging focus session: {e}")

    def get_daily_focus_stats(self):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                today_start = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
                
                cursor.execute("""
                    SELECT SUM(duration) as total_duration 
                    FROM focus_sessions 
                    WHERE date >= ?
                """, (today_start,))
                
                result = cursor.fetchone()
                return result['total_duration'] if result['total_duration'] else 0
            print(f"Error getting focus stats: {e}")
            return 0

    # --- Generic Metric Methods ---
    def get_metric(self, key, default=None):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT value FROM system_stats WHERE key = ?", (key,))
                row = cursor.fetchone()
                return row['value'] if row else default
        except Exception as e:
            print(f"Error getting metric {key}: {e}")
            return default

    def set_metric(self, key, value):
        try:
            with self.get_connection() as conn:
                now = datetime.datetime.now()
                conn.execute("""
                    INSERT OR REPLACE INTO system_stats (key, value, updated_at)
                    VALUES (?, ?, ?)
                """, (key, str(value), now))
                conn.commit()
        except Exception as e:
            print(f"Error setting metric {key}: {e}")

    def increment_metric(self, key, amount=1):
        try:
            current = float(self.get_metric(key, "0"))
            self.set_metric(key, current + amount)
        except Exception as e:
            print(f"Error incrementing metric {key}: {e}")

    def get_notes_count(self):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) as count FROM notes")
                row = cursor.fetchone()
                return row['count'] if row else 0
        except Exception as e:
            return 0
