
from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QStackedWidget, QLabel, QVBoxLayout, QFrame
from core.theme_manager import ThemeManager
from ui.sidebar import Sidebar
from modules.clipboard import ClipboardModule
from modules.notes import NotesModule
from modules.pdf_tools import PdfToolsModule
from modules.file_cleaner import FileCleanerModule
from modules.focus_mode import FocusModeModule
try:
    from PyQt6.QtCore import Qt
except ImportError:
    pass

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("BlazeDesk - Ultimate Productivity Suite")
        self.setGeometry(100, 100, 1200, 800)
        
        # Apply Theme
        self.update_theme()

        # Main Layout Structure
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_widget.setLayout(main_layout)

        # Sidebar
        self.sidebar = Sidebar()
        self.sidebar.page_changed.connect(self.switch_page)
        self.sidebar.theme_toggled.connect(self.update_theme) # Connect theme toggle
        main_layout.addWidget(self.sidebar)

        # Content Area (Stacked Widget)
        self.content_area = QStackedWidget()
        main_layout.addWidget(self.content_area)

        # Initialize Pages
        self.init_pages()

    def update_theme(self):
        self.setStyleSheet(ThemeManager.get_stylesheet())
        if hasattr(self, 'sidebar'):
            self.sidebar.refresh_style()
        # You would ideally recursively update dynamic widgets here or rely on global stylesheet re-application

    def init_pages(self):
        # 0: Dashboard
        self.dashboard_page = self.create_dashboard()
        self.content_area.addWidget(self.dashboard_page)

        # 1: Clipboard
        self.clipboard_page = ClipboardModule()
        self.content_area.addWidget(self.clipboard_page)

        # 2: Notes
        self.notes_page = NotesModule()
        self.content_area.addWidget(self.notes_page)

        # 3: PDF Tools
        self.pdf_page = PdfToolsModule()
        self.content_area.addWidget(self.pdf_page)

        # 4: File Cleaner
        self.cleaner_page = FileCleanerModule()
        self.content_area.addWidget(self.cleaner_page)

        # 5: Focus Mode
        self.focus_page = FocusModeModule()
        self.content_area.addWidget(self.focus_page)
        
    def create_dashboard(self):
        page = QWidget()
        # Initialize a layout for the dashboard page
        self.dashboard_layout = QVBoxLayout()
        self.dashboard_layout.setContentsMargins(40, 40, 40, 40)
        self.dashboard_layout.setSpacing(20)
        
        page.setLayout(self.dashboard_layout)
        
        # Populate it
        self.update_dashboard()
        
        return page

    def update_dashboard(self):
        # Clear existing
        while self.dashboard_layout.count():
            item = self.dashboard_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
            elif item.layout():
                # Recursively delete layouts if needed, but for now just clear widgets
                # clearing nested layouts in PyQt is tricky without recursion
                # simpler approach: just rebuild the whole widget page or accept potential leak in this mocked update
                pass

        # Welcome Header
        welcome_label = QLabel("Welcome Back, User")
        welcome_label.setStyleSheet(f"font-size: 32px; font-weight: bold; color: {ThemeManager.get_color('TEXT_COLOR')}; margin-bottom: 8px;")
        self.dashboard_layout.addWidget(welcome_label)

        date_label = QLabel("Productivity Overview")
        date_label.setStyleSheet(f"font-size: 16px; color: {ThemeManager.get_color('TEXT_SECONDARY')}; margin-bottom: 24px;")
        self.dashboard_layout.addWidget(date_label)

        # Dashboard Grid (Stats Cards)
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(24)
        
        from PyQt6.QtWidgets import QPushButton

        # Card Helper
        def create_stat_card(icon, title, value, trend, trend_color):
            card = QFrame()
            # Glassmorphism style is applied globally via ThemeManager.get_stylesheet .QFrame
            card.setMinimumHeight(160)
            
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(24, 24, 24, 24)
            
            # Icon & Title Row
            header_row = QHBoxLayout()
            icon_label = QLabel(icon)
            icon_label.setStyleSheet(f"font-size: 24px; color: {ThemeManager.get_color('ACCENT_COLOR')};")
            
            title_label = QLabel(title)
            title_label.setStyleSheet(f"font-size: 16px; color: {ThemeManager.get_color('TEXT_SECONDARY')}; font-weight: 500;")
            
            header_row.addWidget(icon_label)
            header_row.addWidget(title_label)
            header_row.addStretch()
            card_layout.addLayout(header_row)
            
            card_layout.addStretch()
            
            # Value
            value_label = QLabel(value)
            value_label.setStyleSheet(f"font-size: 36px; font-weight: bold; color: {ThemeManager.get_color('TEXT_COLOR')};")
            card_layout.addWidget(value_label)
            
            # Trend
            trend_label = QLabel(trend)
            trend_label.setStyleSheet(f"font-size: 13px; color: {trend_color}; font-weight: 600;")
            card_layout.addWidget(trend_label)
            
            return card

        # Stats
        # Fetch real data
        notes_stats = self.notes_page.get_stats()
        focus_stats = self.focus_page.get_stats()
        cleaner_stats = self.cleaner_page.get_stats()
        
        # Focus
        f_score = focus_stats.get("focus_score", 0)
        f_mins = focus_stats.get("focus_minutes", 0)
        stats_layout.addWidget(create_stat_card("⚡", "Focus Score", f"{f_score}%", f"{f_mins} mins today", "#10B981")) 
        
        # Tasks / Notes
        n_count = notes_stats.get("notes_count", 0)
        stats_layout.addWidget(create_stat_card("📝", "Total Notes", str(n_count), "Active", ThemeManager.get_color("ACCENT_COLOR")))
        
        # Cleaner
        c_size = cleaner_stats.get("files_cleaned", "0 B")
        stats_layout.addWidget(create_stat_card("💾", "Files Cleaned", c_size, "Lifetime", ThemeManager.get_color("TEXT_SECONDARY")))
        
        self.dashboard_layout.addLayout(stats_layout)
        
        # Quick Actions Row
        self.dashboard_layout.addSpacing(32)
        
        actions_label = QLabel("Quick Actions")
        actions_label.setStyleSheet(f"font-size: 18px; font-weight: 600; color: {ThemeManager.get_color('TEXT_COLOR')}; margin-bottom: 16px;")
        self.dashboard_layout.addWidget(actions_label)
        
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(16)
        
        from ui.components import GradientButton
        
        # 1. New Note
        btn_note = GradientButton("+ New Note", color_key="ACCENT_COLOR")
        btn_note.clicked.connect(lambda: self.switch_page(2)) # Index 2 = Notes
        # Ideally trigger 'create_new_note' after switching, but for now switching gets them close.
        actions_layout.addWidget(btn_note)
        
        # 2. Start Focus
        btn_focus = GradientButton("Start Focus", color_key="ACCENT_COLOR")
        btn_focus.clicked.connect(lambda: self.switch_page(5)) # Index 5 = Focus
        actions_layout.addWidget(btn_focus)
        
        # 3. Clean Files
        btn_clean = GradientButton("Clean Files", color_key="ACCENT_COLOR")
        btn_clean.clicked.connect(lambda: self.switch_page(4)) # Index 4 = Cleaner
        actions_layout.addWidget(btn_clean)
        
        # 4. PDF Tools
        btn_pdf = GradientButton("PDF Tools", color_key="ACCENT_COLOR")
        btn_pdf.clicked.connect(lambda: self.switch_page(3)) # Index 3 = PDF
        actions_layout.addWidget(btn_pdf)
            
        actions_layout.addStretch()
        self.dashboard_layout.addLayout(actions_layout)

        self.dashboard_layout.addStretch()

    def create_placeholder_page(self, title):
        page = QWidget()
        layout = QVBoxLayout()
        label = QLabel(title)
        label.setStyleSheet(f"font-size: 24px; color: {ThemeManager.get_color('TEXT_COLOR')};")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        page.setLayout(layout)
        return page

    def switch_page(self, index):
        self.sidebar.set_current_index(index)
        self.content_area.setCurrentIndex(index)
        
        # Auto-Refresh Dashboard if selected
        if index == 0:
            self.update_dashboard()
            
        # Refresh other pages if they have refresh_data method
        current_widget = self.content_area.widget(index)
        if hasattr(current_widget, "refresh_data"):
            current_widget.refresh_data()

    def show_toast(self, message, icon="ℹ️"):
        from ui.components import ToastNotification
        # We pass self as parent so it centers/positions relative to window
        toast = ToastNotification(self, message, icon)
        toast.show()


