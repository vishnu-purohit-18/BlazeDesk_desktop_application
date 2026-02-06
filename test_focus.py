from core.database import DatabaseManager
import time
import datetime

def test_focus_mode():
    db = DatabaseManager()
    if not db.is_connected():
        print("DB Not Connected")
        return

    print("Testing Log Focus Session...")
    # Log some dummy sessions
    db.log_focus_session(25)
    db.log_focus_session(50) # Total 75 mins
    
    time.sleep(1) # Wait for DB
    
    print("Testing Get Daily Stats...")
    stats = db.get_daily_focus_stats()
    print(f"Total Focus Time Today: {stats} minutes")
    
    if stats >= 75:
        print("PASS: Stats aggregation works.")
    else:
        print("FAIL: Stats aggregation mismatch.")

if __name__ == "__main__":
    test_focus_mode()
