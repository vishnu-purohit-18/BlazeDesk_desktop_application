# How to Access Your BlazeDesk Database (SQLite)

Since we switched to SQLite, your entire database is now a single file named `blazedesk.db` in your project folder. You don't need to run a server to view it.

## Option 1: Use "DB Browser for SQLite" (Recommended)
This is a free, open-source tool to view and edit SQLite files visually.

1.  **Download**: Go to [sqlitebrowser.org](https://sqlitebrowser.org/) and download the "Standard Installer" for Windows.
2.  **Install**: Run the installer.
3.  **Open Database**:
    - Open "DB Browser for SQLite".
    - Click **"Open Database"**.
    - Navigate to `e:\interns work\BlazeDesk`.
    - Select `blazedesk.db`.
4.  **View Data**:
    - Go to the **"Browse Data"** tab.
    - Select a Table (e.g., `clipboard`, `notes`, `focus_sessions`) from the dropdown.

## Option 2: Use a VS Code Extension
If you use VS Code, you can view it directly inside the editor.

1.  Open VS Code.
2.  Go to Extensions (Ctrl+Shift+X).
3.  Search for **"SQLite Viewer"** (by Florin Patan seems popular, or "SQLite" by alexcvzz).
4.  Install it.
5.  In your file explorer, click on `blazedesk.db`. It should show a data preview.

## Option 3: Quick Check via Python
You can run this simple script I created to dump the data to your console:

```powershell
python view_db.py
```
*(I have created this script for you properly now, see `view_db.py` in the file list)*
