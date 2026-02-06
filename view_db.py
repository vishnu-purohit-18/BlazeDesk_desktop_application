import sqlite3
import os

def view_database():
    db_path = "blazedesk.db"
    
    if not os.path.exists(db_path):
        print(f"Database file '{db_path}' not found.")
        return

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    print(f"--- Database: {db_path} ---")

    # Get tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row['name'] for row in cursor.fetchall() if row['name'] != 'sqlite_sequence']

    for table in tables:
        print(f"\n[TABLE: {table}]")
        try:
            cursor.execute(f"SELECT * FROM {table} LIMIT 5")
            rows = cursor.fetchall()
            
            if not rows:
                print("  (Empty)")
                continue

            # Print Columns
            columns = [description[0] for description in cursor.description]
            print(f"  Columns: {', '.join(columns)}")
            
            # Print Rows
            for row in rows:
                print(f"  - {dict(row)}")
        except Exception as e:
            print(f"  Error reading table: {e}")

    conn.close()

if __name__ == "__main__":
    view_database()
