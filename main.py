import sys
from PyQt6.QtWidgets import QApplication
from ui.main_window import MainWindow
from core.database import DatabaseManager

def main():
    # Initialize Database Connection
    db_manager = DatabaseManager()
    if not db_manager.is_connected():
        print("Warning: Running without database connection. Some features may not work.")

    app = QApplication(sys.argv)
    app.setApplicationName("BlazeDesk")
    
    window = MainWindow()
    window.show()

    sys.exit(app.exec())

if __name__ == "__main__":
    main()
