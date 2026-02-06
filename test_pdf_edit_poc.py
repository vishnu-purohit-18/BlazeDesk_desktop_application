
import fitz
import os

def create_dummy_pdf(filename="test_edit.pdf"):
    doc = fitz.open()
    page = doc.new_page()
    
    # Add some text
    text = "This is a sample PDF document for editing test."
    point = fitz.Point(50, 100)
    page.insert_text(point, text, fontsize=12, fontname="helv", color=(0, 0, 0))
    
    doc.save(filename)
    doc.close()
    print(f"Created {filename}")

def edit_pdf_text(filename, search_text, replace_text):
    try:
        doc = fitz.open(filename)
        page = doc[0]
        
        # 1. Search for text
        text_instances = page.search_for(search_text)
        
        if not text_instances:
            print(f"'{search_text}' not found.")
            return

        for rect in text_instances:
            print(f"Found occurrence at: {rect}")
            
            # 2. Redact (remove) the text
            # We use a white annot to cover it, or actually delete if possible?
            # Fitz 'add_redact_annot' effectively removes text from being selectable/searchable 
            # and covers it, but we need to 'apply_redactions' to make it permanent.
            
            page.add_redact_annot(rect, fill=(1, 1, 1)) # Fill with white
            page.apply_redactions()
            
            # 3. Insert new text
            # To match font, we'd need to know the font of the original text.
            # page.get_text("dict") gives font info.
            
            # For now, just insert at the same position
            # y-coordinate for insert_text is baseline. 'rect' gives bbox.
            # rect.bl (bottom-left) is a good approximation for baseline start.
            
            page.insert_text(rect.bl, replace_text, fontsize=12, fontname="helv", color=(0,0,1))
            
        output_filename = filename.replace(".pdf", "_edited.pdf")
        doc.save(output_filename)
        doc.close()
        print(f"Saved edited file to {output_filename}")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_dummy_pdf()
    edit_pdf_text("test_edit.pdf", "editing", "REPLACED")
