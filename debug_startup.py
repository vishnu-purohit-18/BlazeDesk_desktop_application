import sys
import traceback

def log(msg):
    print(msg)
    sys.stdout.flush()

try:
    log("Importing ThemeManager...")
    from core.theme_manager import ThemeManager
    log("ThemeManager OK")

    log("Importing Sidebar...")
    from ui.sidebar import Sidebar
    log("Sidebar OK")

    log("Importing ClipboardModule...")
    from modules.clipboard import ClipboardModule
    log("ClipboardModule OK")

    log("Importing NotesModule...")
    from modules.notes import NotesModule
    log("NotesModule OK")

    log("Importing PdfToolsModule...")
    from modules.pdf_tools import PdfToolsModule
    log("PdfToolsModule OK")

    log("Importing FileCleanerModule...")
    from modules.file_cleaner import FileCleanerModule
    log("FileCleanerModule OK")

    log("Importing FocusModeModule...")
    from modules.focus_mode import FocusModeModule
    log("FocusModeModule OK")

    log("Importing MainWindow...")
    from ui.main_window import MainWindow
    log("MainWindow OK")
    
    log("Attempting Application Init...")
    from PyQt6.QtWidgets import QApplication
    app = QApplication(sys.argv)
    log("QApplication Init OK")
    
    log("Attempting MainWindow Instantiation...")
    window = MainWindow()
    log("MainWindow Instantiated OK")
    
    log("Attempting window.show()...")
    window.show()
    log("window.show() OK")
    
    log("Processing events...")
    app.processEvents()
    log("Events processed OK")
    
    # Optional: Run for 1 second
    import time
    time.sleep(1)
    app.processEvents()
    log("Survived 1 second.")

except Exception:
    log("\nCRASH DETECTED:")
    traceback.print_exc()
