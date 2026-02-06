# MongoDB Setup Guide for BlazeDesk

BlazeDesk requires a local instance of MongoDB to store your data (clipboard history, notes, stats). Follow these steps to set it up.

## 1. Download & Install MongoDB
1.  Go to the [MongoDB Community Download Page](https://www.mongodb.com/try/download/community).
2.  Select **Version**: Current Stable.
3.  Select **Platform**: Windows.
4.  Select **Package**: msi.
5.  Click **Download**.
6.  Run the installer:
    - Choose **Complete** setup.
    - **IMPORTANT**: Check "Install MongoDB as a Service". This ensures it runs automatically in the background.
    - **Optional**: check "Install MongoDB Compass" (highly recommended GUI to view your data).

## 2. Verify MongoDB is Running
1.  Open **Task Manager** (`Ctrl + Shift + Esc`).
2.  Go to the **Services** tab.
3.  Look for `MongoDB` or `MongoDb`.
4.  Status should be **Running**.
5.  If not running, right-click and select **Start**.

## 3. Verify Connection
You can use the built-in test script to check if BlazeDesk can connect.

1.  Open your terminal/command prompt.
2.  Navigate to the project folder:
    ```powershell
    cd "e:\interns work\BlazeDesk"
    ```
3.  Run the database test simply by running the main app (it prints connection status on start):
    ```powershell
    python main.py
    ```
    *Look for "Connected to MongoDB successfully" in the console output.*

## 4. Troubleshooting
**"Connection Refused" Error?**
- Ensure the service is started (Step 2).
- Ensure no firewall is blocking port `27017`.
- Create data directory manually if service fails to start:
    1. Open `C:` drive.
    2. Create folder `data`.
    3. Inside `data`, create folder `db`. (Path: `C:\data\db`).
    4. Open Command Prompt as Administrator and run:
       ```cmd
       "C:\Program Files\MongoDB\Server\7.0\bin\mongod.exe" --dbpath="c:\data\db"
       ```
       *(Adjust version number `7.0` to matches your installed version).*

## 5. How BlazeDesk Connects
Your code is already configured in `core/database.py`:
```python
self.client = MongoClient("mongodb://localhost:27017/")
```
No code changes are needed if you use the default settings.
