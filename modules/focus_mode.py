from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QFrame, QSpinBox)
from PyQt6.QtCore import Qt, QTimer, QRectF
from PyQt6.QtGui import QColor, QPainter, QPen, QFont
from core.theme_manager import ThemeManager

class CircularTimer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 300)
        self.duration = 25 * 60
        self.remaining = 25 * 60
        self.is_active = False
        
    def set_duration(self, minutes):
        self.duration = minutes * 60
        self.remaining = self.duration
        self.update()
        
    def update_timer(self):
        if self.is_active and self.remaining > 0:
            self.remaining -= 1
            self.update()
            return self.remaining > 0
        return False

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        width = self.width()
        height = self.height()
        side = min(width, height)
        if side <= 0: return
        
        # Center drawing
        painter.translate(width / 2, height / 2)
        painter.scale(side / 200.0, side / 200.0) # Normalize to 200x200
        
        # Background Track
        track_pen = QPen(QColor(ThemeManager.get_color("BORDER_COLOR")))
        track_pen.setWidth(10)
        track_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(track_pen)
        painter.drawEllipse(-80, -80, 160, 160)
        
        # Progress Arc
        if self.duration > 0:
            accent_pen = QPen(QColor(ThemeManager.get_color("ACCENT_COLOR")))
            accent_pen.setWidth(10)
            accent_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(accent_pen)
            
            # Angle: 360 * fraction
            # PyQt DrawArc uses 1/16th of a degree
            # Start at 90 deg (12 o'clock) -> 90 * 16
            # Span negative (clockwise)
            
            fraction = self.remaining / self.duration
            span_angle = int(-360 * fraction * 16)
            start_angle = 90 * 16
            
            painter.drawArc(-80, -80, 160, 160, start_angle, span_angle)
            
        # Text
        painter.setPen(QColor(ThemeManager.get_color("TEXT_COLOR")))
        font = QFont("Segoe UI", 12) # Valid initial point size
        font.setPixelSize(32) # Use pixel size to avoid DPI/Point size issues
        font.setBold(True)
        painter.setFont(font)
        
        mins = self.remaining // 60
        secs = self.remaining % 60
        text = f"{mins:02}:{secs:02}"
        
        text_rect = QRectF(-50, -20, 100, 40)
        painter.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, text)
        
        # Status Text (Focus / Break)
        painter.setPen(QColor(ThemeManager.get_color("TEXT_SECONDARY")))
        status_font = QFont("Segoe UI", 10) # Valid initial point size
        status_font.setPixelSize(14)
        painter.setFont(status_font)
        painter.drawText(QRectF(-50, 20, 100, 20), Qt.AlignmentFlag.AlignCenter, "FOCUS" if self.is_active else "PAUSED")

class FocusModeModule(QWidget):
    def __init__(self):
        super().__init__()
        self.completed_sessions = 0
        self.db = None # Lazy load or import
        from core.database import DatabaseManager
        self.db = DatabaseManager()
        
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(40, 40, 40, 40)
        self.layout.setSpacing(30)

        # Header
        header = QLabel("⏱ Focus Mode")
        header.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {ThemeManager.get_color('ACCENT_COLOR')};")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(header)

        # Timer Widget
        timer_container = QHBoxLayout()
        timer_container.addStretch()
        self.timer_widget = CircularTimer()
        timer_container.addWidget(self.timer_widget)
        timer_container.addStretch()
        self.layout.addLayout(timer_container)

        # Controls
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(32) # Increased spacing
        controls_layout.addStretch()
        
        # Duration Spinner
        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(1, 180)
        self.duration_spin.setValue(25)
        self.duration_spin.setSuffix(" min")
        self.duration_spin.setMinimumWidth(120)
        self.duration_spin.setFixedHeight(50)
        self.duration_spin.setStyleSheet(f"""
            QSpinBox {{
                background-color: {ThemeManager.get_color('CARD_BG')};
                border: 2px solid {ThemeManager.get_color('BORDER_COLOR')};
                color: {ThemeManager.get_color('TEXT_COLOR')};
                border-radius: 10px;
                padding: 5px 10px;
                font-size: 18px;
                selection-background-color: {ThemeManager.get_color('ACCENT_COLOR')};
            }}
            QSpinBox::up-button, QSpinBox::down-button {{
                width: 20px;
            }}
        """)
        self.duration_spin.valueChanged.connect(self.update_duration)
        controls_layout.addWidget(self.duration_spin)

        # Start/Pause Button (Gradient Style Manual)
        self.start_btn = QPushButton("Start Focus")
        self.start_btn.setMinimumWidth(160)
        self.start_btn.setFixedHeight(50)
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {ThemeManager.get_color('ACCENT_COLOR')};
                color: #000000;
                font-weight: bold;
                border: none;
                border-radius: 25px;
                font-size: 16px; /* Reduced from 18px */
                padding: 0 24px;
            }}
            QPushButton:hover {{
                background-color: {ThemeManager.get_color('ACCENT_GLOW')};
            }}
        """)
        self.start_btn.clicked.connect(self.toggle_timer)
        controls_layout.addWidget(self.start_btn)
        
        # Reset Button
        reset_btn = QPushButton("Reset")
        reset_btn.setMinimumWidth(100)
        reset_btn.setFixedHeight(50)
        reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        reset_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                border: 2px solid {ThemeManager.get_color('BORDER_COLOR')};
                color: {ThemeManager.get_color('TEXT_SECONDARY')};
                font-weight: 600;
                border-radius: 25px;
                font-size: 16px;
            }}
            QPushButton:hover {{
                border-color: {ThemeManager.get_color('TEXT_COLOR')};
                color: {ThemeManager.get_color('TEXT_COLOR')};
            }}
        """)
        reset_btn.clicked.connect(self.reset_timer)
        controls_layout.addWidget(reset_btn)
        
        controls_layout.addStretch()
        self.layout.addLayout(controls_layout)
        
        # Session Stats
        self.create_stats_bar()
        
        self.layout.addStretch()
        
        # QTimer logic
        self.qtimer = QTimer(self)
        self.qtimer.timeout.connect(self.tick)
        
        self.completed_sessions = 0

    def create_stats_bar(self):
        stats_frame = QFrame()
        stats_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {ThemeManager.get_color('CARD_BG')};
                border-radius: 12px;
                border: 1px solid {ThemeManager.get_color('BORDER_COLOR')};
            }}
        """)
        stats_layout = QHBoxLayout(stats_frame)
        stats_layout.setContentsMargins(20, 15, 20, 15)
        
        def add_stat(label, value):
            v_layout = QVBoxLayout()
            lbl = QLabel(label)
            lbl.setStyleSheet(f"color: {ThemeManager.get_color('TEXT_SECONDARY')}; font-size: 12px;")
            val = QLabel(value)
            val.setStyleSheet(f"color: {ThemeManager.get_color('TEXT_COLOR')}; font-size: 18px; font-weight: bold;")
            v_layout.addWidget(val, 0, Qt.AlignmentFlag.AlignCenter)
            v_layout.addWidget(lbl, 0, Qt.AlignmentFlag.AlignCenter)
            stats_layout.addLayout(v_layout)
            
        add_stat("Sessions", str(self.completed_sessions))
        
        # Separator
        line = QFrame()
        line.setFrameShape(QFrame.Shape.VLine)
        line.setStyleSheet(f"color: {ThemeManager.get_color('BORDER_COLOR')};")
        stats_layout.addWidget(line)
        
        add_stat("Status", "Ready")
        
        self.layout.addWidget(stats_frame, 0, Qt.AlignmentFlag.AlignCenter)

    def update_duration(self, val):
        if not self.timer_widget.is_active:
            self.timer_widget.set_duration(val)

    def toggle_timer(self):
        if self.timer_widget.is_active:
            # Pause
            self.timer_widget.is_active = False
            self.qtimer.stop()
            self.start_btn.setText("Resume")
            self.duration_spin.setEnabled(True)
        else:
            # Start
            self.timer_widget.is_active = True
            self.qtimer.start(1000)
            self.start_btn.setText("Pause")
            self.duration_spin.setEnabled(False)
        self.timer_widget.update()

    def tick(self):
        running = self.timer_widget.update_timer()
        if not running:
            # Finished
            self.timer_widget.is_active = False
            self.qtimer.stop()
            self.start_btn.setText("Start Focus")
            self.duration_spin.setEnabled(True)
            self.completed_sessions += 1
            # Log to DB
            if self.db:
                minutes = self.timer_widget.duration // 60
                self.db.log_focus_session(minutes)
            
            # Recreate stats bar to update count (Quick fix, better to update label)
            # For now, just logging conceptually
            
        self.timer_widget.remaining = self.timer_widget.duration
        self.timer_widget.update()

    def refresh_data(self):
        pass # Nothing real-time to pull yet, maybe sync DB later

    def get_stats(self):
        # Calculate daily focus from DB
        daily_minutes = self.db.get_daily_focus_stats()
        # Mock "Focus Score" based on some logic (e.g. 1 min = 1 point, cap at 100?)
        # Or just return percentage of daily goal (e.g. 2 hours)
        goal = 120 # 2 hours
        score = int((daily_minutes / goal) * 100)
        return {"focus_score": min(score, 100), "focus_minutes": daily_minutes}
