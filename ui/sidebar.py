from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QSpacerItem, QSizePolicy, QLabel, QGraphicsDropShadowEffect
from PyQt6.QtCore import pyqtSignal, Qt, QPropertyAnimation, QEasingCurve, QRect, pyqtProperty
from PyQt6.QtGui import QColor, QPainter, QBrush, QPen, QLinearGradient, QPainterPath, QFont
from core.theme_manager import ThemeManager

class ModernSidebarButton(QPushButton):
    def __init__(self, text, icon=None, parent=None):
        super().__init__(text, parent)
        self.setCheckable(True)
        self.setFixedHeight(50)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Animation setup
        self._bg_color = QColor("transparent")
        self.anim = QPropertyAnimation(self, b"bg_color")
        self.anim.setDuration(150)
        self.anim.setEasingCurve(QEasingCurve.Type.InOutQuad)

    def setChecked(self, checked):
        super().setChecked(checked)
        if not checked:
            self._bg_color = QColor("transparent")
            self.update()

    # Property for animation
    def get_bg_color(self):
        return self._bg_color

    def set_bg_color(self, color):
        self._bg_color = color
        self.update()

    bg_color = pyqtProperty(QColor, get_bg_color, set_bg_color)

    def enterEvent(self, event):
        self.anim.stop()
        self.anim.setStartValue(self._bg_color)
        self.anim.setEndValue(QColor(ThemeManager.get_color("HOVER_COLOR")))
        self.anim.start()
        super().enterEvent(event)

    def leaveEvent(self, event):
        if not self.isChecked():
            self.anim.stop()
            self.anim.setStartValue(self._bg_color)
            self.anim.setEndValue(QColor("transparent"))
            self.anim.start()
        super().leaveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        if self.width() <= 0 or self.height() <= 0:
            return
            
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Draw Background
        if self.isChecked():
            # Active background
            color = QColor(ThemeManager.get_color("HOVER_COLOR"))
        else:
            color = self._bg_color
            
        painter.fillRect(self.rect(), color)

        # Draw Text
        painter.setPen(QColor(ThemeManager.get_color("ACCENT_COLOR") if self.isChecked() else ThemeManager.get_color("TEXT_COLOR")))
        font = QFont(ThemeManager.FONT_FAMILY, 10) # Initialize with valid point size 10 to prevent <=0 warning
        font.setPixelSize(14) # RESTORED to 14px
        if self.isChecked():
            font.setBold(True)
        painter.setFont(font)
        
        # Text positioning
        text_rect = self.rect().adjusted(25, 0, 0, 0) # Padding left
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, self.text())

        # Draw Glowing Vertical Bar (Active Indicator)
        if self.isChecked():
            accent = QColor(ThemeManager.get_color("ACCENT_COLOR"))
            # glow = QColor(ThemeManager.get_color("ACCENT_GLOW"))
            
            # Glow effect logic (simple gradient)
            bar_width = 4
            bar_height = 24
            x_pos = 0.0
            y_pos = (self.height() - bar_height) / 2.0
            
            # Draw glow
            path = QPainterPath()
            path.addRoundedRect(x_pos, y_pos, float(bar_width), float(bar_height), 2.0, 2.0)
            
            painter.fillPath(path, accent)
        
        painter.end()

class Sidebar(QWidget):
    page_changed = pyqtSignal(int)
    theme_toggled = pyqtSignal() # Signal to main window to update global styles

    def __init__(self):
        super().__init__()
        self.setObjectName("sidebar") # For QSS targeting
        self.buttons = []
        self.setup_ui()

    def setup_ui(self):
        # Apply style from ThemeManager
        self.setStyleSheet(ThemeManager.get_sidebar_style())
        self.setFixedWidth(260)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        self.setLayout(layout)

        # App Title / Logo Area
        title_container = QWidget()
        title_layout = QVBoxLayout(title_container)
        title_layout.setContentsMargins(20, 30, 20, 30)
        
        title_label = QLabel("🔥 BlazeDesk")
        title_label.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {ThemeManager.get_color('ACCENT_COLOR')};")
        title_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        
        subtitle = QLabel("Ultimate Productivity")
        subtitle.setStyleSheet(f"font-size: 11px; color: {ThemeManager.get_color('TEXT_SECONDARY')}; margin-top: -5px;")
        
        title_layout.addWidget(title_label)
        title_layout.addWidget(subtitle)
        layout.addWidget(title_container)

        # Navigation Buttons
        self.add_nav_button("Dashboard", 0, layout)
        self.add_nav_button("Clipboard Manager", 1, layout)
        self.add_nav_button("Notes & Tasks", 2, layout)
        self.add_nav_button("PDF Tools", 3, layout)
        self.add_nav_button("System Cleaner", 4, layout)
        self.add_nav_button("Focus Mode", 5, layout)

        # Spacer
        spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        layout.addItem(spacer)

        # Theme Toggle
        self.theme_btn = QPushButton(f"Theme: {ThemeManager.current_mode.replace('_', ' ').title()}")
        self.theme_btn.setObjectName("theme_btn")
        self.theme_btn.clicked.connect(self.toggle_theme)
        # Apply a specific style for this button to look like a pill at bottom
        self.theme_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {ThemeManager.get_color("BUTTON_BG")};
                color: {ThemeManager.get_color("TEXT_COLOR")};
                border: 1px solid {ThemeManager.get_color("BORDER_COLOR")};
                border-radius: 18px;
                padding: 10px;
                margin: 20px;
            }}
            QPushButton:hover {{
                background-color: {ThemeManager.get_color("HOVER_COLOR")};
                border-color: {ThemeManager.get_color("ACCENT_COLOR")};
            }}
        """)
        
        layout.addWidget(self.theme_btn)

        # Default Active
        if self.buttons:
            self.buttons[0].setChecked(True)

    def add_nav_button(self, text, index, layout):
        btn = ModernSidebarButton(text)
        btn.clicked.connect(lambda: self.on_button_clicked(index))
        layout.addWidget(btn)
        self.buttons.append(btn)

    def on_button_clicked(self, index):
        self.set_current_index(index)
        self.page_changed.emit(index)

    def set_current_index(self, index):
        if 0 <= index < len(self.buttons):
            for btn in self.buttons:
                btn.setChecked(False)
            self.buttons[index].setChecked(True)
            self.buttons[index].update()

    def toggle_theme(self):
        try:
            print("Toggling theme...")
            new_mode = ThemeManager.toggle_theme()
            print(f"New theme: {new_mode}")
            
            # Update button text
            self.theme_btn.setText(f"Theme: {new_mode.replace('_', ' ').title()}")
            
            # Notify parent to reload everything
            self.theme_toggled.emit()
        except Exception as e:
            print(f"CRITICAL ERROR switching theme: {e}")
            import traceback
            traceback.print_exc()
        
    def refresh_style(self):
        """Called when theme changes to update local styles"""
        self.setStyleSheet(ThemeManager.get_sidebar_style())
        
        # Update title colors manually since they are labels
        # (Ideally we'd reload the whole UI or use dynamic properties, but this works for now)
        children = self.findChildren(QLabel)
        if len(children) >= 2:
            children[0].setStyleSheet(f"font-size: 22px; font-weight: bold; color: {ThemeManager.get_color('ACCENT_COLOR')};")
            children[1].setStyleSheet(f"font-size: 11px; color: {ThemeManager.get_color('TEXT_SECONDARY')}; margin-top: -5px;")
            
        # Update theme button style
        self.theme_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {ThemeManager.get_color("BUTTON_BG")};
                color: {ThemeManager.get_color("TEXT_COLOR")};
                border: 1px solid {ThemeManager.get_color("BORDER_COLOR")};
                border-radius: 18px;
                padding: 10px;
                margin: 20px;
            }}
            QPushButton:hover {{
                background-color: {ThemeManager.get_color("HOVER_COLOR")};
                border-color: {ThemeManager.get_color("ACCENT_COLOR")};
            }}
        """)
