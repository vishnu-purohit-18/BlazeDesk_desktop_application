import os
import shutil
import time
from modules.file_cleaner import ScanThread

def create_dummy_file(path, size_mb, content=None):
    with open(path, "wb") as f:
        if content:
            f.write(content)
        else:
            f.seek(size_mb * 1024 * 1024 - 1)
            f.write(b"\0")

def test_file_cleaner():
    test_dir = "test_cleaner_data"
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
    os.makedirs(test_dir)

    print("Creating test files...")
    # 1. Create "Large" file (simulated by setting threshold low)
    large_file = os.path.join(test_dir, "large.dat")
    create_dummy_file(large_file, 5) # 5MB real size
    
    # 2. Create Duplicates
    content = b"This is a duplicate file content."
    dup1 = os.path.join(test_dir, "dup1.txt")
    dup2 = os.path.join(test_dir, "dup2.txt")
    create_dummy_file(dup1, 0, content)
    create_dummy_file(dup2, 0, content)
    
    # 3. Create Unique
    unique = os.path.join(test_dir, "unique.txt")
    create_dummy_file(unique, 0, b"Unique content")

    print("Running Scan...")
    # Instantiate ScanThread and override threshold for testing
    scanner = ScanThread(test_dir)
    scanner.min_large_size = 1 * 1024 * 1024 # 1MB threshold
    
    # Mock signals for testing (since QThread signals need event loop)
    # We will just run the logic manually or intercept the emit
    class MockSignal:
        def emit(self, *args):
            pass # We'll inspect results differently or just rely on run finishing
            
    # Actually, we can't easily intercept emit without connect. 
    # Let's subclass to override run or just trust the logic?
    # Better: Inspect the emit by connecting a lambda
    results = {"large": [], "dups": []}
    
    def on_complete(large, dups):
        results["large"] = large
        results["dups"] = dups
        
    # We can't really run QThread without QApplication for signals usually?
    # Signals/Slots work if QObject is initialized. QThread inherits QObject.
    # But we need a slot.
    # Let's try running `run()` directly (synchronously) and mocking the signal object.
    
    # Monkey patch signals
    scanner.scan_complete = type("Signal", (), {"emit": lambda s, l, d: on_complete(l, d)})()
    scanner.progress_update = type("Signal", (), {"emit": lambda s, m: print(f"Progress: {m}")})()
    
    scanner.run()
    
    print("Scan Results:")
    print(f"Large Files Found: {len(results['large'])}")
    for f in results['large']:
        print(f"- {f[0]} ({f[1]} bytes)")
        
    print(f"Duplicates Found: {len(results['dups'])}")
    for f in results['dups']:
        print(f"- {f[0]} (Original: {f[2]})")

    # Verification
    if len(results['large']) == 1 and "large.dat" in results['large'][0][0]:
        print("PASS: Large file detected.")
    else:
        print("FAIL: Large file detection.")

    if len(results['dups']) >= 1: # dup2 is duplicate of dup1 usually (depends on order)
        print("PASS: Duplicate detected.")
    else:
        print("FAIL: Duplicate detection.")

    # Cleanup
    try:
        shutil.rmtree(test_dir)
    except:
        pass

if __name__ == "__main__":
    test_file_cleaner()
