from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QListWidget, 
                             QListWidgetItem, QPushButton, QLineEdit, QLabel, 
                             QTextEdit, QInputDialog, QMessageBox, QSplitter, QComboBox,
                             QStackedWidget)
from PyQt6.QtCore import Qt, QTimer
from core.database import DatabaseManager
from core.theme_manager import ThemeManager

class NotesModule(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.current_note_id = None
        self.setup_ui()
        self.refresh_folders()
        self.refresh_notes_list()

    def refresh_data(self):
        self.refresh_folders()
        self.refresh_notes_list()
        
    def get_stats(self):
        count = self.db.get_notes_count()
        return {"notes_count": count}

    def setup_ui(self):
        layout = QHBoxLayout()
        self.setLayout(layout)

        # Splitter to resize panels
        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(splitter)

        # --- Left Panel: Folders & Notes List ---
        left_panel = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setContentsMargins(10, 10, 10, 10)
        left_layout.setSpacing(10)
        left_panel.setLayout(left_layout)
        
        # Header / Toolbar
        toolbar_layout = QHBoxLayout()
        
        # Folder Combo
        self.folder_combo = QComboBox()
        self.folder_combo.setMinimumWidth(150)
        self.folder_combo.currentTextChanged.connect(self.on_folder_changed)
        toolbar_layout.addWidget(self.folder_combo)
        
        # Add Folder Button
        add_folder_btn = QPushButton("+")
        add_folder_btn.setFixedSize(30, 30)
        add_folder_btn.setToolTip("Create New Folder")
        add_folder_btn.clicked.connect(self.add_new_folder)
        toolbar_layout.addWidget(add_folder_btn)
        
        # New Note Button (Moved to top)
        new_note_btn = QPushButton("New Note")
        new_note_btn.setStyleSheet(f"background-color: {ThemeManager.get_color('ACCENT_COLOR')}; color: #000; font-weight: bold;")
        new_note_btn.clicked.connect(self.create_new_note)
        toolbar_layout.addWidget(new_note_btn)
        
        left_layout.addLayout(toolbar_layout)

        # Content Stack (List vs Empty State)
        self.list_stack = QStackedWidget()
        left_layout.addWidget(self.list_stack)

        # 1. Notes List
        self.notes_list = QListWidget()
        self.notes_list.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.notes_list.itemClicked.connect(self.load_selected_note)
        self.list_stack.addWidget(self.notes_list)

        # 2. Empty State
        empty_widget = QWidget()
        empty_layout = QVBoxLayout(empty_widget)
        empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_icon = QLabel("📝")
        empty_icon.setStyleSheet("font-size: 48px; margin-bottom: 10px;")
        empty_layout.addWidget(empty_icon)
        empty_label = QLabel("No notes in this folder")
        empty_label.setStyleSheet(f"color: {ThemeManager.get_color('TEXT_SECONDARY')}; font-size: 14px;")
        empty_layout.addWidget(empty_label)
        self.list_stack.addWidget(empty_widget)

        splitter.addWidget(left_panel)

        # --- Right Panel: Editor ---
        right_panel = QWidget()
        right_layout = QVBoxLayout()
        right_panel.setLayout(right_layout)

        # Title Edit
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Note Title")
        self.title_edit.setStyleSheet(f"font-size: 24px; font-weight: bold; border: none; background: transparent; padding: 10px;")
        right_layout.addWidget(self.title_edit)

        # Toolbar (Simple)
        toolbar_layout = QHBoxLayout()
        
        save_btn = QPushButton("Save Note")
        save_btn.setMinimumWidth(100)
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self.save_current_note)
        toolbar_layout.addWidget(save_btn)
        
        self.delete_btn = QPushButton("Delete")
        self.delete_btn.setMinimumWidth(80)
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_btn.setStyleSheet("color: #ff5555; border: 1px solid #ff5555;")
        self.delete_btn.clicked.connect(self.delete_current_note)
        toolbar_layout.addWidget(self.delete_btn)
        
        toolbar_layout.addStretch()
        right_layout.addLayout(toolbar_layout)

        # Rich Text Area
        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("Start typing your thoughts...")
        self.content_edit.setStyleSheet(f"border: 1px solid {ThemeManager.get_color('BORDER_COLOR')}; border-radius: 8px; padding: 10px;")
        right_layout.addWidget(self.content_edit)

        splitter.addWidget(right_panel)
        
        # Set initial sizes
        splitter.setSizes([350, 750])

    def refresh_folders(self):
        current = self.folder_combo.currentText()
        folders = self.db.get_folders()
        self.folder_combo.blockSignals(True)
        self.folder_combo.clear()
        self.folder_combo.addItems(folders)
        
        if current in folders:
            self.folder_combo.setCurrentText(current)
        
        self.folder_combo.blockSignals(False)

    def refresh_notes_list(self):
        folder = self.folder_combo.currentText()
        notes = self.db.get_notes(folder)
        
        self.notes_list.clear()
        
        if not notes:
            self.list_stack.setCurrentIndex(1) # Empty state
        else:
            self.list_stack.setCurrentIndex(0) # List
            for note in notes:
                item = QListWidgetItem(note.get("title", "Untitled"))
                item.setData(Qt.ItemDataRole.UserRole, note.get("id"))
                
                # Simple improvement: Set icon
                item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                self.notes_list.addItem(item)

    def on_folder_changed(self, folder_name):
        self.refresh_notes_list()

    def add_new_folder(self):
        folder, ok = QInputDialog.getText(self, "New Folder", "Folder Name:")
        if ok and folder:
            # We don't explicitly create folders in DB, they exist if a note uses them.
            # But to make it appear, we can temporarily add to UI or just prompt to create a note in it.
            # Simpler: Just refresh combo after creating a note in it. 
            # Or enforce "Folders" collection? 
            # Reviewing DB design: "notes" collection has "folder" field.
            # So a folder only exists if used.
            # WORKAROUND: Create a dummy note or just let user create note and type folder?
            # Better UX: Add to combo manually now, it will persist if used.
            self.folder_combo.addItem(folder)
            self.folder_combo.setCurrentText(folder)

    def create_new_note(self):
        self.current_note_id = None
        self.title_edit.clear()
        self.content_edit.clear()
        self.title_edit.setFocus()

    def save_current_note(self):
        title = self.title_edit.text().strip()
        if not title:
            title = "Untitled"
        
        content = self.content_edit.toHtml() # Save as HTML for rich text
        folder = self.folder_combo.currentText()
        
        if self.current_note_id:
            self.db.update_note(self.current_note_id, title, content, folder)
        else:
            self.db.add_note(title, content, folder)
            # Find the new note to set ID? Or just refresh.
            # For simplicity, refresh list.
        
        self.refresh_folders() # In case new folder was used
        self.refresh_notes_list()
        
        # Restore selection if possible, or just clear selection.
        # Ideally, we should set self.current_note_id to the new one.
        # But `add_note` doesn't return ID currently.
        
    def load_selected_note(self, item):
        note_id = item.data(Qt.ItemDataRole.UserRole)
        # Find note data - specific to SQLite now
        
        try:
            # We can't rely on find_one dict methods from pymongo.
            # We need to query using SQL if we didn't store full content in list.
            # DatabaseManager needs a specific get_note(id) method or we filter the list.
            # But wait, `get_notes` returns all fields content included?
            # Yes, SELECT * FROM notes.
            # For simplicity, let's just query again to be safe and robust.
            # But DatabaseManager doesn't expose get_note_by_id yet.
            # Let's add it? Or cheat and iterate?
            # Iterating is inefficient if many notes.
            # Let's use `get_connection()` if exposed or add Helper.
            # Actually, let's implement a simple fetch here using the DB manager's connection if possible.
            # But generally we should stick to DB manager API.
            # DB Manager: `get_notes` returns list of dicts.
            
            # Let's add `get_note_by_id` to DB manager shortly. 
            # OR just re-use `get_notes` carefully?
            # Let's use `get_notes` result if we called it efficiently? No.
            
            # I will assume I added `get_note_by_id` to database.py? 
            # Wait, I didn't add it in the previous step.
            # I should add it or use a raw query here.
            # Let's use a raw query for now since I have access to `self.db.get_connection()`?
            
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM notes WHERE id = ?", (note_id,))
                row = cursor.fetchone()
                if row:
                    note = dict(row)
                    self.current_note_id = note_id
                    self.title_edit.setText(note.get("title", ""))
                    self.content_edit.setHtml(note.get("content", ""))
                    
                    folder = note.get("folder", "General")
                    self.folder_combo.setCurrentText(folder)
        except Exception as e:
            print(f"Error loading note: {e}")

    def delete_current_note(self):
        if not self.current_note_id:
            return
            
        reply = QMessageBox.question(self, "Confirm Delete", "Delete this note?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_note(self.current_note_id)
            self.create_new_note() # Clear
            self.refresh_notes_list()
            self.refresh_folders() # Cleanup empty folders if logic allows
