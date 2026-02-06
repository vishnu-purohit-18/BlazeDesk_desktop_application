import PyPDF2
from reportlab.pdfgen import canvas
import fitz # PyMuPDF
import os

def create_dummy_pdf(filename, text):
    c = canvas.Canvas(filename)
    c.drawString(100, 750, text)
    c.save()

def test_pdf_tools():
    print("Testing PDF Dependencies...")
    
    # 1. Create Dummy PDFs
    pdf1 = "test1.pdf"
    pdf2 = "test2.pdf"
    create_dummy_pdf(pdf1, "This is page 1")
    create_dummy_pdf(pdf2, "This is page 2")
    print("Created dummy PDFs.")

    # 2. Test Merge
    merger = PyPDF2.PdfMerger()
    merger.append(pdf1)
    merger.append(pdf2)
    merged_file = "merged_test.pdf"
    merger.write(merged_file)
    merger.close()
    print(f"Merged PDF created: {merged_file}")
    
    # 3. Test Split
    reader = PyPDF2.PdfReader(merged_file)
    print(f"Merged PDF has {len(reader.pages)} pages.")
    
    # 4. Test Convert (PyMuPDF)
    doc = fitz.open(merged_file)
    print(f"PyMuPDF opened merged file with {len(doc)} pages.")
    
    # Cleanup
    try:
        os.remove(pdf1)
        os.remove(pdf2)
        os.remove(merged_file)
        print("Cleanup successful.")
    except:
        pass

if __name__ == "__main__":
    test_pdf_tools()
