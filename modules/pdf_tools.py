from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                             QListWidget, QFileDialog, QStackedWidget, QFrame, QButtonGroup,
                             QScrollArea, QInputDialog, QMessageBox)
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtCore import Qt, QPoint
import os
import fitz # PyMuPDF
from PyPDF2 import PdfMerger, PdfReader, PdfWriter
from core.theme_manager import ThemeManager

class PdfToolsModule(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(40, 40, 40, 40)
        self.layout.setSpacing(20)

        # Header
        header = QLabel("📄 PDF Tools")
        header.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {ThemeManager.get_color('ACCENT_COLOR')};")
        self.layout.addWidget(header)

        # Segmented Control (Custom Tabs)
        self.nav_layout = QHBoxLayout()
        self.nav_layout.setSpacing(0)
        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        
        tools = ["Merge", "Split", "Compress", "Convert", "Edit"]
        self.nav_buttons = []
        
        for i, tool in enumerate(tools):
            btn = QPushButton(tool)
            btn.setCheckable(True)
            if i == 0: btn.setChecked(True)
            btn.setFixedSize(120, 40) # Process names are longer
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            
            # Custom Style for Segmented Look
            # Left rounded, Right rounded, Middle square
            radius_style = "border-radius: 0px;"
            if i == 0:
                radius_style = "border-top-left-radius: 8px; border-bottom-left-radius: 8px;"
            elif i == len(tools) - 1:
                radius_style = "border-top-right-radius: 8px; border-bottom-right-radius: 8px;"
                
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {ThemeManager.get_color('CARD_BG')};
                    border: 1px solid {ThemeManager.get_color('BORDER_COLOR')};
                    color: {ThemeManager.get_color('TEXT_SECONDARY')};
                    font-weight: 500;
                    {radius_style}
                }}
                QPushButton:checked {{
                    background-color: {ThemeManager.get_color('ACCENT_COLOR')};
                    color: #000000;
                    font-weight: bold;
                    border: 1px solid {ThemeManager.get_color('ACCENT_COLOR')};
                }}
                QPushButton:hover:!checked {{
                    background-color: {ThemeManager.get_color('HOVER_COLOR')};
                }}
            """)
            
            self.nav_layout.addWidget(btn)
            self.nav_group.addButton(btn, i)
            self.nav_buttons.append(btn)
            
        self.nav_layout.addStretch()
        self.layout.addLayout(self.nav_layout)
        
        self.nav_group.idClicked.connect(self.switch_tool)

        # Description Label
        self.desc_label = QLabel("Combine multiple PDF files into a single document.")
        self.desc_label.setStyleSheet(f"color: {ThemeManager.get_color('TEXT_SECONDARY')}; font-size: 14px; margin-bottom: 10px;")
        self.desc_label.setWordWrap(True)
        self.layout.addWidget(self.desc_label)

        # Stacked Widget for Tools
        self.tool_stack = QStackedWidget()
        self.layout.addWidget(self.tool_stack)

        self.setup_merge_tab()
        self.setup_split_tab()
        self.setup_compress_tab()
        self.setup_convert_tab()
        self.setup_editor_tab()
        
    def switch_tool(self, index):
        self.tool_stack.setCurrentIndex(index)
        descriptions = [
            "Combine multiple PDF files into a single document.",
            "Split a PDF into individual pages.",
            "Reduce PDF file size by removing metadata and optimizing streams.",
            "Convert PDF pages into high-quality images (PNG).",
            "Edit PDF text directly (Experimental)."
        ]
        if 0 <= index < len(descriptions):
            self.desc_label.setText(descriptions[index])

    def setup_merge_tab(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        
        # Drag & Drop Zone Styling
        self.merge_list = QListWidget()
        self.merge_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {ThemeManager.get_color('CARD_BG')};
                border: 2px dashed {ThemeManager.get_color('BORDER_COLOR')};
                border-radius: 12px;
                padding: 10px;
            }}
            QListWidget::item {{
                padding: 8px;
                background: {ThemeManager.get_color('BUTTON_BG')};
                border-radius: 6px;
                margin-bottom: 4px;
            }}
        """)
        layout.addWidget(self.merge_list)

        btn_layout = QHBoxLayout()
        add_btn = QPushButton("+ Add Files")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setStyleSheet(f"background-color: {ThemeManager.get_color('BUTTON_BG')}; color: {ThemeManager.get_color('TEXT_COLOR')}; border: 1px solid {ThemeManager.get_color('BORDER_COLOR')}; border-radius: 6px; padding: 8px 16px;")
        add_btn.clicked.connect(self.merge_add_files)
        btn_layout.addWidget(add_btn)
        
        from ui.components import GradientButton
        self.merge_execute_btn = GradientButton("Merge Components", color_key="ACCENT_COLOR")
        self.merge_execute_btn.clicked.connect(self.merge_execute)
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.merge_execute_btn)
        
        layout.addLayout(btn_layout)
        self.tool_stack.addWidget(page)
        
        # Drag & Drop Setup
        self.merge_list.setAcceptDrops(True)
        self.merge_list.setDragDropMode(QListWidget.DragDropMode.DropOnly)
        
        # Monkey patch or subclass is cleaner?
        # QListWidget has native support but we need to validate PDF.
        # Let's subclass properly or just hook events? 
        # Easier to simple hook if python allows, or subclass inline.
        # Actually QListWidget dragDropMode might suffice for paths if URLs.
        # But we want to parse local files.
        # Let's subclass quickly in file or just bind methods if instance allows (PyQt doesn't allow instance override easily)
        # We will use an event filter or just subclass `DragDropListWidget` and use it.
        
    def refresh_data(self):
        pass

    def _create_single_file_ui(self, label_text, select_slot, execute_text, execute_slot):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        # Container
        container = QFrame()
        container.setStyleSheet(f"""
            QFrame {{
                background-color: {ThemeManager.get_color('CARD_BG')};
                border: 1px solid {ThemeManager.get_color('BORDER_COLOR')};
                border-radius: 12px;
            }}
        """)
        c_layout = QVBoxLayout(container)
        c_layout.setContentsMargins(30, 30, 30, 30)
        c_layout.setSpacing(20)
        
        # File Display
        file_label = QLabel("No file selected")
        file_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        file_label.setStyleSheet(f"font-size: 16px; color: {ThemeManager.get_color('TEXT_SECONDARY')}; border: 2px dashed {ThemeManager.get_color('BORDER_COLOR')}; border-radius: 8px; padding: 20px;")
        c_layout.addWidget(file_label)
        
        # Buttons
        btns = QHBoxLayout()
        sel_btn = QPushButton("Select PDF")
        sel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        sel_btn.setStyleSheet(f"background-color: {ThemeManager.get_color('BUTTON_BG')}; color: {ThemeManager.get_color('TEXT_COLOR')}; border: 1px solid {ThemeManager.get_color('BORDER_COLOR')}; border-radius: 6px; padding: 8px 16px;")
        sel_btn.clicked.connect(select_slot)
        btns.addWidget(sel_btn)
        
        btns.addStretch()
        
        from ui.components import GradientButton
        exec_btn = GradientButton(execute_text, color_key="ACCENT_COLOR")
        exec_btn.clicked.connect(execute_slot)
        btns.addWidget(exec_btn)
        
        c_layout.addLayout(btns)
        layout.addWidget(container)
        
        return page, file_label

    def setup_split_tab(self):
        page, label = self._create_single_file_ui("Split", self.split_select_file, "Split All Pages", self.split_execute)
        self.split_file_label = label
        self.split_source_file = None
        self.tool_stack.addWidget(page)
        
    def setup_compress_tab(self):
        page, label = self._create_single_file_ui("Compress", self.compress_select_file, "Compress PDF", self.compress_execute)
        self.compress_file_label = label
        self.compress_source_file = None
        self.tool_stack.addWidget(page)

    def setup_convert_tab(self):
        page, label = self._create_single_file_ui("Convert", self.convert_select_file, "Convert to Images", self.convert_execute)
        self.convert_file_label = label
        self.convert_source_file = None
        self.tool_stack.addWidget(page)

    def setup_editor_tab(self):
         # Editor has its own complex UI, keep existing logic but ensure it's added
         self.editor_tab = PdfEditorTab()
         self.tool_stack.addWidget(self.editor_tab)


    # ... (Keep existing logic methods: merge_add_files, merge_execute)
    def merge_add_files(self):
        files, _ = QFileDialog.getOpenFileNames(self, "Select PDFs", "", "PDF Files (*.pdf)")
        if files:
            self.merge_list.addItems(files)

    def merge_execute(self):
        if self.merge_list.count() == 0:
            return
            
        output, _ = QFileDialog.getSaveFileName(self, "Save Merged PDF", "", "PDF Files (*.pdf)")
        if output:
            merger = PdfMerger()
            for i in range(self.merge_list.count()):
                merger.append(self.merge_list.item(i).text())
            merger.write(output)
            merger.close()

    def split_select_file(self):
        file, _ = QFileDialog.getOpenFileName(self, "Select PDF", "", "PDF Files (*.pdf)")
        if file:
            self.split_source_file = file
            self.split_file_label.setText(os.path.basename(file))

    def split_execute(self):
        if not self.split_source_file:
            QMessageBox.warning(self, "Error", "Select a file first.")
            return

        save_dir = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if not save_dir:
            return

        try:
            reader = PdfReader(self.split_source_file)
            base_name = os.path.splitext(os.path.basename(self.split_source_file))[0]
            
            for i in range(len(reader.pages)):
                writer = PdfWriter()
                writer.add_page(reader.pages[i])
                
                output_filename = f"{base_name}_page_{i+1}.pdf"
                output_path = os.path.join(save_dir, output_filename)
                
                with open(output_path, "wb") as f:
                    writer.write(f)
            
            QMessageBox.information(self, "Success", f"Split into {len(reader.pages)} files.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to split: {str(e)}")

    def compress_select_file(self):
        file, _ = QFileDialog.getOpenFileName(self, "Select PDF", "", "PDF Files (*.pdf)")
        if file:
            self.compress_source_file = file
            self.compress_file_label.setText(os.path.basename(file))

    def compress_execute(self):
        if not self.compress_source_file:
            QMessageBox.warning(self, "Error", "Select a file first.")
            return

        save_path, _ = QFileDialog.getSaveFileName(self, "Save Compressed PDF", "", "PDF Files (*.pdf)")
        if not save_path:
            return

        try:
            reader = PdfReader(self.compress_source_file)
            writer = PdfWriter()

            for page in reader.pages:
                writer.add_page(page)

            writer.add_metadata({}) # Clear metadata
            
            # Compress (lossless mostly with PyPDF2)
            for page in writer.pages:
                page.compress_content_streams()

            with open(save_path, "wb") as f:
                writer.write(f)
                
            QMessageBox.information(self, "Success", "PDF Compressed (Metadata removed & Streams optimized).")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to compress: {str(e)}")

    def convert_select_file(self):
        file, _ = QFileDialog.getOpenFileName(self, "Select PDF", "", "PDF Files (*.pdf)")
        if file:
            self.convert_source_file = file
            self.convert_file_label.setText(os.path.basename(file))

    def convert_execute(self):
        if not self.convert_source_file:
            QMessageBox.warning(self, "Error", "Select a file first.")
            return

        save_dir = QFileDialog.getExistingDirectory(self, "Select Output Folder")
        if not save_dir:
            return

        try:
            doc = fitz.open(self.convert_source_file)
            base_name = os.path.splitext(os.path.basename(self.convert_source_file))[0]

            for i in range(len(doc)):
                page = doc.load_page(i)
                pix = page.get_pixmap()
                output_path = os.path.join(save_dir, f"{base_name}_page_{i+1}.png")
                pix.save(output_path)

            QMessageBox.information(self, "Success", f"Converted {len(doc)} pages to images.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to convert: {str(e)}")

    # --- EDITOR TAB ---
    def setup_editor_tab(self):
        self.editor_tab = PdfEditorTab()
        self.tool_stack.addWidget(self.editor_tab)

class ClickableLabel(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.editor = parent

    def mousePressEvent(self, event):
        if self.editor:
            self.editor.handle_click(event.pos())
        super().mousePressEvent(event)

class PdfEditorTab(QWidget):
    def __init__(self):
        super().__init__()
        self.current_file = None
        self.doc = None
        self.current_page_num = 0
        self.scale_factor = 1.5 # Zoom
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Toolbar
        toolbar = QHBoxLayout()
        
        open_btn = QPushButton("Open PDF")
        open_btn.clicked.connect(self.open_pdf)
        toolbar.addWidget(open_btn)

        save_btn = QPushButton("Save PDF")
        save_btn.clicked.connect(self.save_pdf)
        toolbar.addWidget(save_btn)

        toolbar.addStretch()

        self.prev_btn = QPushButton("Prev")
        self.prev_btn.clicked.connect(self.prev_page)
        toolbar.addWidget(self.prev_btn)

        self.page_label = QLabel("0 / 0")
        toolbar.addWidget(self.page_label)

        self.next_btn = QPushButton("Next")
        self.next_btn.clicked.connect(self.next_page)
        toolbar.addWidget(self.next_btn)

        layout.addLayout(toolbar)
        
        layout.addWidget(QLabel("Click on text to edit. Note: Uses best-effort font matching."))

        # Scroll Area for PDF View
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        layout.addWidget(self.scroll_area)

        self.pdf_label = ClickableLabel(self)
        self.pdf_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.pdf_label.setStyleSheet("background-color: #555;") # Dark background for contrast
        self.scroll_area.setWidget(self.pdf_label)

    def open_pdf(self):
        file, _ = QFileDialog.getOpenFileName(self, "Select PDF to Edit", "", "PDF Files (*.pdf)")
        if file:
            self.current_file = file
            try:
                self.doc = fitz.open(file)
                self.current_page_num = 0
                self.render_page()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not open PDF: {e}")

    def save_pdf(self):
        if not self.doc:
            return
        
        save_path, _ = QFileDialog.getSaveFileName(self, "Save Edited PDF", "", "PDF Files (*.pdf)")
        if save_path:
            try:
                # Garbage=4 defragments the file
                self.doc.save(save_path, garbage=4, deflate=True)
                QMessageBox.information(self, "Success", "File saved successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not save: {e}")

    def render_page(self):
        if not self.doc:
            return

        page = self.doc.load_page(self.current_page_num)
        mat = fitz.Matrix(self.scale_factor, self.scale_factor)
        pix = page.get_pixmap(matrix=mat)
        
        # Convert fitz Pixmap to QImage
        # Common issue: bytes format. 
        # pix.samples is memoryview. 
        # Format depends on alpha.
        fmt = QImage.Format.Format_RGB888
        if pix.alpha:
            fmt = QImage.Format.Format_RGBA8888
        
        img = QImage(pix.samples, pix.width, pix.height, pix.stride, fmt)
        self.pdf_label.setPixmap(QPixmap.fromImage(img))
        
        self.page_label.setText(f"{self.current_page_num + 1} / {len(self.doc)}")
        self.prev_btn.setEnabled(self.current_page_num > 0)
        self.next_btn.setEnabled(self.current_page_num < len(self.doc) - 1)

    def prev_page(self):
        if self.current_page_num > 0:
            self.current_page_num -= 1
            self.render_page()

    def next_page(self):
        if self.current_page_num < len(self.doc) - 1:
            self.current_page_num += 1
            self.render_page()

    def handle_click(self, pos):
        if not self.doc:
            return
            
        # Get actual Pixmap properties from the label
        pixmap = self.pdf_label.pixmap()
        if not pixmap:
            return
            
        lbl_width = self.pdf_label.width()
        lbl_height = self.pdf_label.height()
        pm_width = pixmap.width()
        pm_height = pixmap.height()
        
        # Calculate Offsets due to Alignment.AlignCenter
        # If label is bigger than pixmap, image is centered.
        off_x = (lbl_width - pm_width) / 2 if lbl_width > pm_width else 0
        off_y = (lbl_height - pm_height) / 2 if lbl_height > pm_height else 0
        
        # Relative position on the image
        img_x = pos.x() - off_x
        img_y = pos.y() - off_y
        
        # Check if click is outside the image
        if img_x < 0 or img_x > pm_width or img_y < 0 or img_y > pm_height:
            print("Click outside image")
            return

        page = self.doc.load_page(self.current_page_num)
        page_rect = page.rect
        
        # Scale: PDF Units / Pixmap Pixels
        scale_x = page_rect.width / pm_width
        scale_y = page_rect.height / pm_height
        
        pdf_x = img_x * scale_x
        pdf_y = img_y * scale_y
        pdf_point = fitz.Point(pdf_x, pdf_y)

        print(f"Click widget:{pos} -> Img:{img_x:.1f},{img_y:.1f} -> PDF:{pdf_point}")

        # Find text blocks
        blocks = page.get_text("dict")["blocks"]
        
        found_span = None
        closest_dist = float('inf')
        
        for block in blocks:
            if "lines" not in block: continue
            for line in block["lines"]:
                for span in line["spans"]:
                    bbox = fitz.Rect(span["bbox"])
                    
                    # 1. Direct Hit (with slight tolerance)
                    # Inflate bbox by vertical 2px and horizontal 1px to make it easier to hit
                    hit_box = fitz.Rect(bbox)
                    hit_box.y0 -= 2
                    hit_box.y1 += 2
                    
                    if hit_box.contains(pdf_point):
                        found_span = span
                        found_span['rect_obj'] = bbox
                        break
                    
                    # 2. Track Closest (Fallback)
                    # Use center of bbox for distance
                    center = fitz.Point((bbox.x0 + bbox.x1)/2, (bbox.y0 + bbox.y1)/2)
                    dist = abs(center.y - pdf_point.y) * 10 + abs(center.x - pdf_point.x) # Bias towards Y match (same line)
                    
                    if dist < closest_dist:
                        closest_dist = dist
                        # Only accept if reasonably close (e.g. within 30 PDF units ~ 1cm)
                        if dist < 50: 
                            found_span = span
                            found_span['rect_obj'] = bbox

                if found_span and hit_box.contains(pdf_point): break
            if found_span and hit_box.contains(pdf_point): break
            
        if found_span:
            # Highlight selection before dialog (Optional but good for feedback)
            self.edit_text_dialog(found_span)
        else:
            print("No text found near click.")

    def edit_text_dialog(self, span):
        old_text = span["text"]
        new_text, ok = QInputDialog.getText(self, "Edit Text", "New Text:", text=old_text)
        
        if ok and new_text and new_text != old_text:
            self.replace_text(span, new_text)

    def replace_text(self, span, new_text):
        page = self.doc.load_page(self.current_page_num)
        rect = span['rect_obj']
        
        # 1. Redact
        # Remove fill=(1,1,1) to avoid "white box" artifacts on non-white backgrounds.
        # apply_redactions() will remove the text object itself.
        page.add_redact_annot(rect) 
        page.apply_redactions()
        
        # 2. Insert
        # Properties
        fontsize = span["size"]
        color = self.convert_color(span["color"])
        origin = fitz.Point(span["origin"]) # Baseline origin
        
        # Font Logic - Check System Fonts
        font_name_in_pdf = span["font"]
        font_file = self.get_best_font_file(font_name_in_pdf)
        
        # Calculate Horizontal Scaling (Morphing) to match original width
        # We compare: Width of OLD text in PDF vs Width of OLD text using NEW font
        old_text = span["text"]
        actual_width = span["rect_obj"].width
        
        calculated_width = 0
        used_fontname = "helv" # For fallback
        font_obj = None

        try:
            if font_file:
                font_obj = fitz.Font(fontfile=font_file)
                calculated_width = font_obj.text_length(old_text, fontsize)
            else:
                # Base14 Fallback
                used_fontname = self.map_font(font_name_in_pdf)
                font_obj = fitz.Font(used_fontname)
                calculated_width = font_obj.text_length(old_text, fontsize)
        except Exception as e:
            print(f"Font measure error: {e}")
            calculated_width = actual_width # Prevent division by zero / crazy scaling

        # Calculate Stretch Ratio
        scale_x = 1.0
        if calculated_width > 0:
            scale_x = actual_width / calculated_width
            
        # Limit crazy scaling (e.g. if detection failed)
        # Widen tolerance to allow better matching for very condensed/wide fonts
        if scale_x < 0.2 or scale_x > 4.0:
            scale_x = 1.0
            
        print(f"Morph Scale X: {scale_x:.3f} (OldWidth: {actual_width:.1f} vs CalcWidth: {calculated_width:.1f})")

        # Create Morph Matrix (Scale X, Scale Y=1)
        # origin is the start point, which serves as the fixpoint for morph
        mat = fitz.Matrix(scale_x, 1.0)
        morph_data = (origin, mat)

        try:
            if font_file:
                page.insert_text(origin, new_text, fontsize=fontsize, fontfile=font_file, color=color, morph=morph_data)
                print(f"Used system font: {font_file} with scale {scale_x:.2f}")
            else:
                page.insert_text(origin, new_text, fontsize=fontsize, fontname=used_fontname, color=color, morph=morph_data)
                print(f"Used Base14 font: {used_fontname} with scale {scale_x:.2f}")
        except Exception as e:
            print(f"Font insert error: {e}, falling back to helv")
            page.insert_text(origin, new_text, fontsize=fontsize, fontname="helv", color=color)
            
        self.render_page()

    def get_best_font_file(self, fontname):
        # Naive matching to max likelihood Windows fonts
        fn = fontname.lower()
        base_path = "C:/Windows/Fonts/"
        
        # Map common families to filenames
        # This list can be expanded
        fonts = {
            "arial": {"reg": "arial.ttf", "bold": "arialbd.ttf", "italic": "ariali.ttf", "bi": "arialbi.ttf"},
            "calibri": {"reg": "calibri.ttf", "bold": "calibrib.ttf", "italic": "calibrii.ttf", "bi": "calibriz.ttf"},
            "times": {"reg": "times.ttf", "bold": "timesbd.ttf", "italic": "timesi.ttf", "bi": "timesbi.ttf"},
            "cour": {"reg": "cour.ttf", "bold": "courbd.ttf", "italic": "couri.ttf", "bi": "courbi.ttf"},
            "verdana": {"reg": "verdana.ttf", "bold": "verdanab.ttf", "italic": "verdanai.ttf", "bi": "verdanaz.ttf"},
            "tahoma": {"reg": "tahoma.ttf", "bold": "tahomabd.ttf"}, # Tahoma usually no italic file?
            "segoe": {"reg": "segoeui.ttf", "bold": "segoeuib.ttf", "italic": "segoeuii.ttf", "bi": "segoeuiz.ttf"},
        }

        # Detect Family
        family = None
        for k in fonts:
            if k in fn:
                family = fonts[k]
                break
        
        if not family:
            return None # Fallback to standard
            
        # Detect Style
        is_bold = "bold" in fn or "bd" in fn
        is_italic = "italic" in fn or "it" in fn or "oblique" in fn
        
        filename = family.get("reg")
        if is_bold and is_italic:
            filename = family.get("bi", filename) # Fallback to reg if missing
        elif is_bold:
            filename = family.get("bold", filename)
        elif is_italic:
            filename = family.get("italic", filename)
            
        full_path = os.path.join(base_path, filename)
        if os.path.exists(full_path):
            return full_path
            
        return None

    def map_font(self, fontname):
        # Simplistic mapping to Base14
        fn = fontname.lower()
        if "bold" in fn and "italic" in fn: return "helv-bo" # Helvetica-BoldOblique
        if "bold" in fn: return "helv-bo" # Use Bold
        if "italic" in fn: return "helv-ob"
        if "times" in fn: return "ti-ro"
        if "courier" in fn: return "cour"
        return "helv" # Default

    def convert_color(self, color_int):
        # fitz spans return color as integer sometimes or tuple? 
        # Documentation: "color: integer, sRGB"
        # We need tuple (r, g, b) 0-1 for insert_text??
        # fitz.insert_text color is sequence of float 0-1 usually.
        
        # Actually in 'dict', color is an integer. 
        # Convert int to (r, g, b) floats.
        
        if isinstance(color_int, int):
             b = (color_int & 255) / 255
             g = ((color_int >> 8) & 255) / 255
             r = ((color_int >> 16) & 255) / 255
             # It acts as bgr or rgb? usually RGB in PDF
             # Let's assume standard hex interaction
             # But 'sRGB' usually means hex 0xRRGGBB
             
             r = ((color_int >> 16) & 0xFF) / 255
             g = ((color_int >> 8) & 0xFF) / 255
             b = (color_int & 0xFF) / 255
             return (r, g, b)
             
        return (0, 0, 0)

