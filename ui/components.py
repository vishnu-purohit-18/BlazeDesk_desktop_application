from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout, QFrame, QPushButton, QGraphicsOpacityEffect
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint
from PyQt6.QtGui import QColor, QFont
from core.theme_manager import ThemeManager

class ToastNotification(QFrame):
    def __init__(self, parent, message, icon="ℹ️"):
        super().__init__(parent)
        self.setFixedWidth(300)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {ThemeManager.get_color('CARD_BG')};
                border: 1px solid {ThemeManager.get_color('ACCENT_COLOR')};
                border-radius: 10px;
                color: {ThemeManager.get_color('TEXT_COLOR')};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        
        lbl = QLabel(f"{icon}  {message}")
        lbl.setWordWrap(True)
        lbl.setStyleSheet("border: none; font-size: 14px;")
        layout.addWidget(lbl)
        
        # Position
        # Bottom Right of parent
        self.move_to_position()
        self.show()
        
        # Animation: Fade In
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        
        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim.setDuration(300)
        self.anim.setStartValue(0)
        self.anim.setEndValue(1)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.start()
        
        # Auto Close
        QTimer.singleShot(3000, self.close_toast)
        
    def move_to_position(self):
        if self.parent():
            parent_rect = self.parent().rect()
            # 20px padding from bottom right
            x = parent_rect.width() - self.width() - 20
            y = parent_rect.height() - self.height() - 20
            self.move(x, y)

    def close_toast(self):
        # Animation: Fade Out
        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim.setDuration(300)
        self.anim.setStartValue(1)
        self.anim.setEndValue(0)
        self.anim.finished.connect(self.close)
        self.anim.start()

class ModernCard(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {ThemeManager.get_color('CARD_BG')};
                border: 1px solid {ThemeManager.get_color('BORDER_COLOR')};
                border-radius: 12px;
            }}
            QFrame:hover {{
                border: 1px solid {ThemeManager.get_color('ACCENT_COLOR')};
                background-color: {ThemeManager.get_color('HOVER_COLOR')};
            }}
        """)

class GradientButton(QPushButton):
    def __init__(self, text, parent=None, color_key="ACCENT_COLOR"):
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(45)
        
        base_color = ThemeManager.get_color(color_key)
        
        # Simple gradient simulation using QSS
        # In a real heavy implementation we might paint it, but QSS is safer for cross-platform now
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:0, stop:0 {base_color}, stop:1 {base_color}AA);
                color: #000000;
                font-weight: bold;
                border-radius: 22px;
                border: none;
                font-size: 14px; /* RESTORED to 14px */
                padding: 0 24px; /* Increased padding */
                min-width: 80px; /* Responsive base */
            }}
            QPushButton:hover {{
                background-color: {base_color};
            }}
            QPushButton:pressed {{
                padding-top: 2px;
            }}
        """)
