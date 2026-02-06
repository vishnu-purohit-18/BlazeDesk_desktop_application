# 🔥 BlazeDesk – Ultimate Offline Productivity Suite

BlazeDesk is a comprehensive desktop productivity application built with Python (PyQt6) and MongoDB. It functions fully offline and includes a suite of tools for students and professionals.

## 🚀 Features

### 📋 Clipboard Manager
- Auto-saves copied text locally.
- Search, pin, and delete history.
- "Clear All" functionality (preserves pinned items).

### 📝 Notes
- Rich text editor.
- Organize notes by folders ("Work", "Personal", etc.).
- Auto-save support.

### 📄 PDF Tools
- **Merge**: Combine multiple PDFs into one.
- **Split**: Extract all pages as separate files.
- **Compress**: Optimize PDF size (remove metadata).
- **Convert**: Render PDF pages as images (PNG).

### 🧹 File Cleaner
- Scan folders for **Large Files** (>100MB).
- Detect **Duplicate Files** (Smart detection).
- Delete unwanted files directly from the UI.

### ⏱ Focus Mode
- Pomodoro timer (25m/5m/15m).
- Custom timer support.
- Tracks daily focus hours.

## 🛠 Installation & Setup

1. **Prerequisites**
   - Python 3.9
   - MongoDB (Local Instance running on `localhost:27017`)

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Application**
   ```bash
   python main.py
   ```

## 🏗 Tech Stack
- **Language**: Python
- **UI Framework**: PyQt6
- **Database**: MongoDB (pymongo)
- **Utilities**: PyPDF2, PyMuPDF, pyperclip

## 📂 Project Structure
- `core/`: Database and Theme management.
- `modules/`: Feature logic (Clipboard, Notes, PDF, Cleaner, Focus).
- `ui/`: Main window and sidebar shell.
