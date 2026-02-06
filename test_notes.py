from core.database import DatabaseManager
import time

def test_notes():
    db = DatabaseManager()
    if not db.is_connected():
        print("DB Not Connected")
        return

    print("Testing Add Note...")
    db.add_note("Meeting Notes", "Discuss Q1 roadmap", "Work")
    db.add_note("Grocery List", "Milk, Eggs, Bread", "Personal")
    
    time.sleep(1) # Wait for DB
    
    print("Testing Get Notes (All)...")
    notes = db.get_notes()
    print(f"Found {len(notes)} notes.")
    for note in notes:
        print(f"- {note['title']} ({note['folder']})")
        
    print("Testing Get Notes (Folder='Work')...")
    work_notes = db.get_notes("Work")
    print(f"Found {len(work_notes)} work notes.")

    print("Testing Get Folders...")
    folders = db.get_folders()
    print(f"Folders: {folders}")

    if notes:
        # SQLite uses "id"
        note_id = notes[0]["id"]
        print(f"Testing Update Note {note_id}...")
        db.update_note(note_id, "Meeting Notes (Updated)", "Discuss Q1 and Q2 roadmap", "Work")
        
        print("Testing Delete Note...")
        # db.delete_note(note_id)
        pass

if __name__ == "__main__":
    test_notes()
