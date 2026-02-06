from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QScrollArea, 
                             QLabel, QPushButton, QFrame, QLineEdit, QApplication)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QPainter
import pyperclip
import datetime
from core.theme_manager import ThemeManager

class ClipboardCard(QFrame):
    delete_requested = pyqtSignal(object) # signal emitting self

    def __init__(self, text, timestamp):
        super().__init__()
        self.text_content = text
        self.timestamp = timestamp
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(100)
        
        # Determine icon based on content (Text vs Link vs Code - simplified)
        self.icon_char = "📄"
        if "http" in text:
            self.icon_char = "🔗"
        elif "def " in text or "class " in text or "{" in text:
            self.icon_char = "💻"
            
        self.init_ui()
        
    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)
        
        # Icon
        icon_lbl = QLabel(self.icon_char)
        icon_lbl.setStyleSheet(f"font-size: 24px; color: {ThemeManager.get_color('ACCENT_COLOR')};")
        layout.addWidget(icon_lbl)
        
        # Content Column
        content_layout = QVBoxLayout()
        content_layout.setSpacing(4)
        
        # Text Preview (Truncated)
        preview_text = self.text_content[:60].replace("\n", " ") + ("..." if len(self.text_content) > 60 else "")
        text_lbl = QLabel(preview_text)
        text_lbl.setStyleSheet(f"font-size: 14px; font-weight: 500; color: {ThemeManager.get_color('TEXT_COLOR')};")
        content_layout.addWidget(text_lbl)
        
        # Meta Info
        meta_lbl = QLabel(f"{self.timestamp} • {len(self.text_content)} chars")
        meta_lbl.setStyleSheet(f"font-size: 12px; color: {ThemeManager.get_color('TEXT_SECONDARY')};")
        content_layout.addWidget(meta_lbl)
        
        layout.addLayout(content_layout)
        layout.addStretch()
        
        # Actions (Copy & Delete)
        from ui.components import GradientButton
        copy_btn = GradientButton("Copy", color_key="ACCENT_COLOR")
        copy_btn.setMinimumWidth(80) # Flexible width
        copy_btn.setFixedHeight(35)
        copy_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {ThemeManager.get_color('ACCENT_COLOR')};
                color: #000;
                font-weight: bold;
                border-radius: 8px;
                border: none;
            }}
            QPushButton:hover {{
                background-color: {ThemeManager.get_color('ACCENT_GLOW')};
            }}
        """)
        copy_btn.clicked.connect(self.copy_to_clipboard)
        layout.addWidget(copy_btn)

        del_btn = QPushButton("✕")
        del_btn.setFixedSize(35, 35)
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.setStyleSheet(f"""
            QPushButton {{
                color: {ThemeManager.get_color('TEXT_SECONDARY')};
                border: 1px solid transparent; 
                background: transparent; 
                font-weight: bold;
                font-size: 16px;
                border-radius: 17px;
            }}
            QPushButton:hover {{
                color: #ff5555;
                background-color: rgba(255, 85, 85, 0.1);
                border: 1px solid #ff5555;
            }}
        """)
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self))
        del_btn.setToolTip("Remove from history")
        layout.addWidget(del_btn)
        
        # Style self
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {ThemeManager.get_color('CARD_BG')};
                border: 1px solid {ThemeManager.get_color('BORDER_COLOR')};
                border-radius: 10px;
            }}
            QFrame:hover {{
                border: 1px solid {ThemeManager.get_color('ACCENT_COLOR')};
                background-color: {ThemeManager.get_color('HOVER_COLOR')};
            }}
        """)

    def copy_to_clipboard(self):
        pyperclip.copy(self.text_content)
        
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.copy_to_clipboard()
        super().mousePressEvent(event)


class ClipboardModule(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(40, 40, 40, 40)
        self.layout.setSpacing(20)

        # Header
        header_layout = QHBoxLayout()
        title = QLabel("📋 Clipboard Manager")
        title.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {ThemeManager.get_color('ACCENT_COLOR')};")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Search Bar
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Search history...")
        self.search_bar.setFixedWidth(250)
        self.search_bar.textChanged.connect(self.filter_items)
        header_layout.addWidget(self.search_bar)
        
        clear_btn = QPushButton("Clear All")
        clear_btn.clicked.connect(self.clear_history)
        clear_btn.setMinimumWidth(120)
        clear_btn.setFixedHeight(35)
        header_layout.addWidget(clear_btn)
        
        self.layout.addLayout(header_layout)

        # Scroll Area for Cards
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("border: none; background: transparent;")
        
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setSpacing(10)
        self.scroll_layout.addStretch() # Push items to top
        
        self.scroll.setWidget(self.scroll_content)
        self.layout.addWidget(self.scroll)

        # Logic
        self.history = [] # List of tuples (text, timestamp)
        self.last_text = ""
        
        # Timer for monitoring clipboard
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_clipboard)
        self.timer.start(1000)
        
        # Initial check
        self.check_clipboard()

    def check_clipboard(self):
        try:
            text = pyperclip.paste()
            if text and text != self.last_text:
                self.last_text = text
                self.add_item(text)
        except Exception:
            pass

    def add_item(self, text):
        timestamp = datetime.datetime.now().strftime("%H:%M")
        self.history.insert(0, (text, timestamp)) # Add to recent
        
        # Create Card
        card = ClipboardCard(text, timestamp)
        card.delete_requested.connect(self.remove_card)
        
        # Insert at top (index 0)
        self.scroll_layout.insertWidget(0, card)
        
        # Limit history
        if len(self.history) > 50:
            self.history.pop()
            # Remove last widget
            item = self.scroll_layout.itemAt(self.scroll_layout.count() - 2)
            if item and item.widget():
                item.widget().deleteLater()

    def remove_card(self, card):
        try:
            self.history.remove((card.text_content, card.timestamp))
        except ValueError:
            pass
        card.deleteLater()

    def clear_history(self):
        self.history.clear()
        # Remove all widgets except stretch
        while self.scroll_layout.count() > 1:
            item = self.scroll_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def filter_items(self, query):
        query = query.lower()
        # Iterate over all card widgets
        # index 0 to count-2 (skip stretch)
        for i in range(self.scroll_layout.count() - 1):
            widget = self.scroll_layout.itemAt(i).widget()
            if isinstance(widget, ClipboardCard):
                if query in widget.text_content.lower():
                    widget.show()
                else:
                    widget.hide()
