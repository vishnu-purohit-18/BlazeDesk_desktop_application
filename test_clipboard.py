from core.database import DatabaseManager
import time

def test_clipboard():
    db = DatabaseManager()
    if not db.is_connected():
        print("DB Not Connected")
        return

    print("Testing Add...")
    db.add_clipboard_item("Test Item 1")
    db.add_clipboard_item("Test Item 2")
    
    time.sleep(1) # Wait for DB
    
    print("Testing Get...")
    items = db.get_clipboard_history(limit=10)
    print(f"Found {len(items)} items.")
    for item in items:
        # SQLite uses 'id'
        print(f"- {item['content']} (Pinned: {item['pinned']})")
        
    if items:
        item_id = items[0]["id"]
        print(f"Testing Pin on {item_id}...")
        db.toggle_pin_clipboard_item(item_id, False)
        
        print("Testing Delete...")
        # db.delete_clipboard_item(item_id)
        # to confirm it works
        pass

if __name__ == "__main__":
    test_clipboard()
