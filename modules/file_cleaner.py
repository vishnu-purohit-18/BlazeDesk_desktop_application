from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                             QFileDialog, QListWidget, QTabWidget, QMessageBox, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QProgressBar, QFrame)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
import os
import os
import hashlib
from core.theme_manager import ThemeManager
from core.database import DatabaseManager

class ScanThread(QThread):
    scan_complete = pyqtSignal(list, list) # large_files, duplicate_files
    progress_update = pyqtSignal(str)

    def __init__(self, folder_path):
        super().__init__()
        self.folder_path = folder_path
        self.min_large_size = 100 * 1024 * 1024 # 100 MB

    def run(self):
        large_files = []
        file_hashes = {}
        duplicates = []
        
        try:
            for root, _, files in os.walk(self.folder_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        size = os.path.getsize(file_path)
                        
                        # Check Large File
                        if size > self.min_large_size:
                            large_files.append((file_path, size))
                        
                        # Check Duplicates (Size + Hash)
                        # Optimization: Use size as first key
                        self.progress_update.emit(f"Scanning: {file}")
                        
                        # Simple duplicate check logic
                        # Store by size first for speed? Or just hash everything small?
                        # Let's do partial hash for speed if large, full hash if small.
                        
                        file_hash = self.get_file_hash(file_path)
                        if file_hash in file_hashes:
                            duplicates.append((file_path, size, file_hashes[file_hash])) # current, size, original
                        else:
                            file_hashes[file_hash] = file_path
                            
                    except Exception as e:
                        pass # Permission denied etc.
                        
            self.scan_complete.emit(large_files, duplicates)
        except Exception as e:
            self.progress_update.emit(f"Error: {e}")

    def get_file_hash(self, path):
        # Read first 16KB for quick hash (weakness: collision likely for very different files with same header)
        # But fully reading 2GB file is slow.
        # Strict mode: full read. Fast mode: partial.
        # User asked for "Duplicate file finder (hash)". I'll do full hash for correctness but chunked.
        hasher = hashlib.md5()
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

class FileCleanerModule(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.setup_ui()
        self.scan_thread = None
        self.setAcceptDrops(True) # Module level drops
        
    def refresh_data(self):
        pass

    def get_stats(self):
        size_bytes = float(self.db.get_metric("files_cleaned_size", "0"))
        return {"files_cleaned": self.format_size(size_bytes)}

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if os.path.isdir(path):
                self.folder_path = path
                self.path_label.setText(path)
                self.scan_btn.setEnabled(True)
                self.start_scan() # Auto start? Maybe just select.
                # User asked: "if i touch that boxes it automatically open the files and drop option also there"
                # "touch boxes" -> click? drop?
            else:
                 QMessageBox.warning(self, "Invalid Drop", "Please drop a folder to scan.")

    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        layout.setSpacing(20)

        # Header
        header = QLabel("🧹 File Cleaner")
        header.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {ThemeManager.get_color('ACCENT_COLOR')};")
        layout.addWidget(header)

        # Top Section: Selection & Stats
        top_frame = QFrame()
        top_frame.setStyleSheet(f"background-color: {ThemeManager.get_color('CARD_BG')}; border-radius: 12px; border: 1px solid {ThemeManager.get_color('BORDER_COLOR')};")
        top_layout = QVBoxLayout(top_frame)
        top_layout.setContentsMargins(20, 20, 20, 20)
        
        # Path Display (Large)
        path_title = QLabel("Selected Folder:")
        path_title.setStyleSheet(f"color: {ThemeManager.get_color('TEXT_SECONDARY')}; font-size: 14px;")
        top_layout.addWidget(path_title)
        
        self.path_label = QLabel("No folder selected")
        self.path_label.setWordWrap(True)
        self.path_label.setStyleSheet(f"font-size: 18px; font-weight: bold; color: {ThemeManager.get_color('TEXT_COLOR')}; margin-bottom: 10px;")
        top_layout.addWidget(self.path_label)
        
        # Controls Row
        ctrl_row = QHBoxLayout()
        
        self.select_btn = QPushButton("Change Folder")
        self.select_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.select_btn.setFixedHeight(40)
        self.select_btn.setStyleSheet(f"background-color: {ThemeManager.get_color('BUTTON_BG')}; color: {ThemeManager.get_color('TEXT_COLOR')}; border: 1px solid {ThemeManager.get_color('BORDER_COLOR')}; border-radius: 8px; padding: 0 20px;")
        self.select_btn.clicked.connect(self.select_folder)
        ctrl_row.addWidget(self.select_btn)
        
        from ui.components import GradientButton
        self.scan_btn = GradientButton("Start Scan", color_key="ACCENT_COLOR")
        self.scan_btn.setEnabled(False)
        self.scan_btn.clicked.connect(self.start_scan)
        ctrl_row.addWidget(self.scan_btn)
        
        ctrl_row.addStretch()
        
        # Total Size Stat
        self.total_label = QLabel("Recoverable: 0 MB")
        self.total_label.setStyleSheet(f"font-size: 20px; font-weight: bold; color: {ThemeManager.get_color('ACCENT_COLOR')};")
        ctrl_row.addWidget(self.total_label)
        
        top_layout.addLayout(ctrl_row)
        layout.addWidget(top_frame)
        
        self.progress_label = QLabel("")
        self.progress_label.setStyleSheet(f"color: {ThemeManager.get_color('TEXT_SECONDARY')};")
        layout.addWidget(self.progress_label)

        # Tabs for Large / Duplicates
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # Large Files Tab
        self.large_files_table = self.create_table(["File Name", "Size", "Path"])
        self.tabs.addTab(self.large_files_table, "Large Files (>100MB)")

        # Duplicates Tab
        self.duplicates_table = self.create_table(["Duplicate File", "Size", "Original File"])
        self.tabs.addTab(self.duplicates_table, "Duplicates")
        
        # Action Buttons
        action_layout = QHBoxLayout()
        delete_btn = QPushButton("Delete Selected Item")
        delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        delete_btn.setStyleSheet("color: #ff5555; font-weight: bold; border: 1px solid #ff5555; border-radius: 6px; padding: 8px 16px; background: transparent;")
        delete_btn.clicked.connect(self.delete_selected)
        action_layout.addWidget(delete_btn)
        
        open_btn = QPushButton("Open File Location")
        open_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        open_btn.setStyleSheet(f"color: {ThemeManager.get_color('TEXT_COLOR')}; border: 1px solid {ThemeManager.get_color('BORDER_COLOR')}; border-radius: 6px; padding: 8px 16px; background: transparent;")
        open_btn.clicked.connect(self.open_location)
        action_layout.addWidget(open_btn)
        
        action_layout.addStretch()
        layout.addLayout(action_layout)

    def create_table(self, columns):
        table = QTableWidget()
        table.setColumnCount(len(columns))
        table.setHorizontalHeaderLabels(columns)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        # Modern Styling
        table.setShowGrid(False)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        table.verticalHeader().setVisible(False)
        
        # Table Styling
        table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {ThemeManager.get_color('CARD_BG')};
                border: 1px solid {ThemeManager.get_color('BORDER_COLOR')};
                border-radius: 8px;
                gridline-color: transparent;
                outline: none;
            }}
            QTableWidget::item {{
                padding: 10px;
                border-bottom: 1px solid {ThemeManager.get_color('BORDER_COLOR')};
            }}
            QTableWidget::item:selected {{
                background-color: {ThemeManager.get_color('ACCENT_COLOR')}33; /* 33 = 20% opacity */
                color: {ThemeManager.get_color('TEXT_COLOR')};
            }}
            QHeaderView::section {{
                background-color: transparent;
                padding: 10px;
                border-bottom: 2px solid {ThemeManager.get_color('ACCENT_COLOR')};
                font-weight: bold;
                color: {ThemeManager.get_color('TEXT_SECONDARY')};
            }}
        """)
        return table

    def select_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Folder to Scan")
        if folder:
            self.folder_path = folder
            self.path_label.setText(folder)
            self.scan_btn.setEnabled(True)

    def start_scan(self):
        self.large_files_table.setRowCount(0)
        self.duplicates_table.setRowCount(0)
        self.scan_btn.setEnabled(False)
        self.select_btn.setEnabled(False)
        self.total_label.setText("Scanning...")
        
        self.scan_thread = ScanThread(self.folder_path)
        self.scan_thread.progress_update.connect(self.progress_label.setText)
        self.scan_thread.scan_complete.connect(self.on_scan_complete)
        self.scan_thread.start()

    def on_scan_complete(self, large_files, duplicates):
        self.scan_btn.setEnabled(True)
        self.select_btn.setEnabled(True)
        self.progress_label.setText(f"Scan Complete.")
        
        total_size = 0
        
        # Populate Large Files
        self.large_files_table.setRowCount(len(large_files))
        for i, (path, size) in enumerate(large_files):
            self.large_files_table.setItem(i, 0, QTableWidgetItem(os.path.basename(path)))
            self.large_files_table.setItem(i, 1, QTableWidgetItem(self.format_size(size)))
            self.large_files_table.setItem(i, 2, QTableWidgetItem(path))
            total_size += size

        # Populate Duplicates
        self.duplicates_table.setRowCount(len(duplicates))
        for i, (dup_path, size, orig_path) in enumerate(duplicates):
            self.duplicates_table.setItem(i, 0, QTableWidgetItem(os.path.basename(dup_path)))
            self.duplicates_table.setItem(i, 1, QTableWidgetItem(self.format_size(size)))
            self.duplicates_table.setItem(i, 2, QTableWidgetItem(orig_path))
            self.duplicates_table.item(i, 0).setData(Qt.ItemDataRole.UserRole, dup_path)
            total_size += size
            
        self.total_label.setText(f"Recoverable: {self.format_size(total_size)}")
        
        if len(large_files) == 0 and len(duplicates) == 0:
            QMessageBox.information(self, "Clean Scan", "Great! No large files or duplicates found.")

    def format_size(self, size):
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024:
                return f"{size:.2f} {unit}"
            size /= 1024
        return f"{size:.2f} TB"

    def delete_selected(self):
        table = self.tabs.currentWidget()
        current_row = table.currentRow()
        
        if current_row < 0:
            QMessageBox.warning(self, "Selection", "Please select a file to delete.")
            return
            
        # Determine query path based on tab logic
        item = table.item(current_row, 0)
        
        path_to_delete = None
        if table == self.large_files_table:
            path_to_delete = table.item(current_row, 2).text()
        else:
            path_to_delete = item.data(Qt.ItemDataRole.UserRole)
            
        if not path_to_delete:
            return

        reply = QMessageBox.warning(self, "Confirm Delete", 
                                    f"Permanently delete:\n{os.path.basename(path_to_delete)}?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Calculate size to update total
                size = os.path.getsize(path_to_delete)
                os.remove(path_to_delete)
                table.removeRow(current_row)
                
                # Update total if possible (parsing string is annoying, maybe just set to 'Scan again' or subtract estimate)
                # For simplicity/accuracy, user should probably rescan, but let's just show success
                QMessageBox.information(self, "Deleted", "File deleted successfully.")
                
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not delete: {e}")

                # Update Stats
                try:
                    self.db.increment_metric("files_cleaned_size", size)
                except:
                    pass

    def open_location(self):
        # Similar logic to get path
        table = self.tabs.currentWidget()
        current_row = table.currentRow()
        if current_row < 0: return
        
        path = None
        if table == self.large_files_table:
            path = table.item(current_row, 2).text()
        else:
            path = table.item(current_row, 0).data(Qt.ItemDataRole.UserRole)
            
        if path:
            folder = os.path.dirname(path)
            os.startfile(folder)

