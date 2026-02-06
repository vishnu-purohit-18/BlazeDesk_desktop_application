from PyQt6.QtGui import QColor
from PyQt6.QtCore import QObject, pyqtSignal

class ThemeManager(QObject):
    # Singleton instance
    _instance = None
    
    # Signal emitted when theme changes
    theme_changed = pyqtSignal()

    # Theme Modes
    THEME_DARK = "Blaze Dark"
    THEME_NEON = "Blaze Neon"
    THEME_RED = "Blaze Red"
    THEME_PURE_BLACK = "Pure Black"

    # Current Theme State
    current_mode = THEME_DARK

    # Color Palettes
    PALETTES = {
        THEME_DARK: {
            "BG_COLOR": "#0D1117",     
            "BG_GRADIENT": "qradialgradient(cx:0, cy:0, radius: 1, fx:0, fy:0, stop:0 #111827, stop:0.6 #0B0F19)", # Simulated radial via QSS support or custom paint
            "SIDEBAR_BG": "#161b22",
            "HEADER_BG": "#161b22",
            "TEXT_COLOR": "#FFFFFF",
            "TEXT_SECONDARY": "#C9D1D9",
            "ACCENT_COLOR": "#3B82F6",  # Electric Blue
            "ACCENT_GLOW": "rgba(59, 130, 246, 0.5)",
            "HOVER_COLOR": "#21262d",
            "BORDER_COLOR": "rgba(255, 255, 255, 0.08)",
            "CARD_BG": "rgba(255, 255, 255, 0.05)",
            "BUTTON_BG": "#21262d",
        },
        THEME_NEON: {
            "BG_COLOR": "#0A0E14",#0D1117
            "BG_GRADIENT": "linear-gradient(135deg, #0A0E14 0%, #000000 100%)",
            "SIDEBAR_BG": "#050505",
            "HEADER_BG": "#050505",
            "TEXT_COLOR": "#FFFFFF",
            "TEXT_SECONDARY": "#E0E0E0",
            "ACCENT_COLOR": "#00F5FF",  # Neon Cyan
            "ACCENT_GLOW": "rgba(0, 245, 255, 0.6)",
            "HOVER_COLOR": "rgba(0, 245, 255, 0.1)",
            "BORDER_COLOR": "#00F5FF",
            "CARD_BG": "rgba(0, 245, 255, 0.05)",
            "BUTTON_BG": "#000000",
        },
        THEME_RED: {
            "BG_COLOR": "#0F0505",
            "BG_GRADIENT": "linear-gradient(135deg, #1a0505 0%, #000000 100%)",
            "SIDEBAR_BG": "#0a0000",
            "HEADER_BG": "#0a0000",
            "TEXT_COLOR": "#FFFFFF",
            "TEXT_SECONDARY": "#C9D1D9",
            "ACCENT_COLOR": "#EF4444",  # Danger Red
            "ACCENT_GLOW": "rgba(239, 68, 68, 0.6)",
            "HOVER_COLOR": "rgba(239, 68, 68, 0.1)",
            "BORDER_COLOR": "#EF4444",
            "CARD_BG": "rgba(239, 68, 68, 0.05)",
            "BUTTON_BG": "#1a0505",
        },
        THEME_PURE_BLACK: {
            "BG_COLOR": "#000000",
            "BG_GRADIENT": "#000000",
            "SIDEBAR_BG": "#000000",
            "HEADER_BG": "#000000",
            "TEXT_COLOR": "#e6e6e6",
            "TEXT_SECONDARY": "#a0a0a0",
            "ACCENT_COLOR": "#3B82F6",
            "ACCENT_GLOW": "rgba(59, 130, 246, 0.4)",
            "HOVER_COLOR": "#111111",
            "BORDER_COLOR": "#333333",
            "CARD_BG": "#0a0a0a",
            "BUTTON_BG": "#0a0a0a",
        }
    }

    # Fonts
    FONT_FAMILY = "Segoe UI"
    FONT_SIZE_MAIN = "14px"
    FONT_SIZE_HEADER = "18px"
    
    def __init__(self):
        super().__init__()
        
    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def get_color(cls, key):
        return cls.PALETTES[cls.current_mode].get(key, "#FF0000")

    @classmethod
    def set_theme(cls, mode):
        if mode in cls.PALETTES:
            cls.current_mode = mode
            cls.instance().theme_changed.emit()

    @classmethod
    def toggle_theme(cls):
        modes = [cls.THEME_DARK, cls.THEME_NEON, cls.THEME_RED, cls.THEME_PURE_BLACK]
        try:
            current_index = modes.index(cls.current_mode)
        except ValueError:
            current_index = 0
        next_index = (current_index + 1) % len(modes)
        cls.set_theme(modes[next_index])
        return modes[next_index]

    @classmethod
    def get_stylesheet(cls):
        c = cls.PALETTES[cls.current_mode]
        # Handle gradient background vs solid color
        bg_prop = "background" if "gradient" in c.get("BG_GRADIENT", "") else "background-color"
        bg_val = c.get("BG_GRADIENT", c["BG_COLOR"])
        
        # Safe gradient for QMainWindow? QSS gradients are specific.
        # Radial gradient syntax for QSS: qradialgradient(...)
        # Linear: qlineargradient(...)
        # CSS 'linear-gradient' not fully supported same way.
        # We will use solid color for simple QSS and paintEvent for complex gradients if needed.
        # Fallback to BG_COLOR for safer QSS if gradient string is complex web-style.
        
        # Simplified: Use solid color for main window QSS to avoid parse errors,
        # unless we specifically format it for QSS. 
        # For now, let's use the BG_COLOR for the broad QMainWindow style.
        
        return f"""
            QMainWindow {{
                background-color: {c["BG_COLOR"]};
                color: {c["TEXT_COLOR"]};
            }}
            QWidget {{
                background-color: {c["BG_COLOR"]};
                color: {c["TEXT_COLOR"]};
                font-family: '{cls.FONT_FAMILY}';
                font-size: {cls.FONT_SIZE_MAIN};
            }}
            QLabel {{
                color: {c["TEXT_COLOR"]};
                background-color: transparent;
            }}
            
            /* Modern Card Styling (Glassmorphism) */
            .QFrame, .QGroupBox, QScrollArea {{
                background-color: {c["CARD_BG"]};
                border: 1px solid {c["BORDER_COLOR"]};
                border-radius: 12px;
            }}
            
            /* Buttons */
            QPushButton {{
                background-color: {c["BUTTON_BG"]};
                border: 1px solid {c["BORDER_COLOR"]};
                border-radius: 8px;
                padding: 10px 24px; /* Increased padding */
                color: {c["TEXT_COLOR"]};
                font-weight: 600;
                font-size: 14px; /* RESTORED to 14px */
                min-height: 24px; /* Ensure minimum height */
            }}
            QPushButton:hover {{
                background-color: {c["HOVER_COLOR"]};
                border-color: {c["ACCENT_COLOR"]};
            }}
            QPushButton:pressed {{
                background-color: {c["ACCENT_COLOR"]};
                color: #000000;
            }}

            /* Inputs */
            QLineEdit, QTextEdit, QPlainTextEdit {{
                background-color: {c["CARD_BG"]};
                border: 1px solid {c["BORDER_COLOR"]};
                border-radius: 8px;
                padding: 10px;
                color: {c["TEXT_COLOR"]};
                selection-background-color: {c["ACCENT_COLOR"]};
                selection-color: #000000;
            }}
            QLineEdit:focus, QTextEdit:focus {{
                border: 1px solid {c["ACCENT_COLOR"]};
                background-color: {c.get("HOVER_COLOR", "#21262d")};
            }}

            /* Scrollbars (Thin & Modern) */
            QScrollBar:vertical {{
                border: none;
                background: {c["BG_COLOR"]};
                width: 8px;
                margin: 0px 0px 0px 0px;
            }}
            QScrollBar::handle:vertical {{
                background: {c["BORDER_COLOR"]};
                min-height: 30px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: {c["ACCENT_COLOR"]};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar:horizontal {{
                border: none;
                background: {c["BG_COLOR"]};
                height: 8px;
                margin: 0px 0px 0px 0px;
            }}
            QScrollBar::handle:horizontal {{
                background: {c["BORDER_COLOR"]};
                min-width: 30px;
                border-radius: 4px;
            }}
            QScrollBar::handle:horizontal:hover {{
                background: {c["ACCENT_COLOR"]};
            }}
            
            /* Tab Widget */
            QTabWidget::pane {{
                border: 1px solid {c["BORDER_COLOR"]};
                border-radius: 8px; 
                background: {c["CARD_BG"]};
            }}
            QTabBar::tab {{
                background: {c["BUTTON_BG"]};
                color: {c["TEXT_SECONDARY"]};
                padding: 10px 20px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 2px;
            }}
            QTabBar::tab:selected {{
                background: {c["ACCENT_COLOR"]};
                color: #000000;
                font-weight: bold;
            }}
            QTabBar::tab:hover:!selected {{
                background: {c["HOVER_COLOR"]};
                color: {c["TEXT_COLOR"]};
            }}
            
            /* Specific Components */
            QListWidget {{
                border: 1px solid {c["BORDER_COLOR"]};
                border-radius: 8px;
                background-color: {c["CARD_BG"]};
                outline: none;
            }}
            QListWidget::item {{
                padding: 12px;
                border-radius: 6px;
                margin: 2px;
            }}
            QListWidget::item:selected {{
                background-color: {c["HOVER_COLOR"]};
                border: 1px solid {c["ACCENT_COLOR"]};
                color: {c["TEXT_COLOR"]};
            }}
            QListWidget::item:hover {{
                background-color: {c["HOVER_COLOR"]};
            }}
        """

    @classmethod
    def get_sidebar_style(cls):
        c = cls.PALETTES[cls.current_mode]
        return f"""
            QWidget#sidebar {{
                background-color: {c["SIDEBAR_BG"]};
                border-right: 1px solid {c["BORDER_COLOR"]};
            }}
            QLabel {{
                 color: {c["TEXT_COLOR"]};
            }}
        """
