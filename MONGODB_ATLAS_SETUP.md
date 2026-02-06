# Connecting BlazeDesk to MongoDB Atlas (Cloud)

You can use MongoDB Atlas to store your data in the cloud instead of your local machine. This allows you to access your data from anywhere if you move the app.

## 1. Create a MongoDB Atlas Account
1.  Go to [MongoDB Atlas](https://www.mongodb.com/cloud/atlas).
2.  Sign up and create a **FREE** cluster.
3.  Create a **Database User**:
    - Go to **Database Access**.
    - Add New Database User.
    - Enter a username and password (remember these!).
    - Role: "Read and write to any database".
4.  Allow Network Access:
    - Go to **Network Access**.
    - Add IP Address -> **Allow Access from Anywhere** (`0.0.0.0/0`) (easiest for testing) or "Add Current IP Address".

## 2. Get Connection String
1.  Go to **Database** (Cluster view).
2.  Click **Connect**.
3.  Select **Drivers**.
4.  Copy the connection string. It looks like:
    `mongodb+srv://<username>:<password>@cluster0.abcde.mongodb.net/?retryWrites=true&w=majority`

## 3. Update BlazeDesk Code
1.  Open `core/database.py`.
2.  Find line ~22 (inside `_initialize` method).
3.  Replace the `connection_string` variable with your copied string.
4.  **Important**: Replace `<password>` with your actual password.

```python
# core/database.py

# ... inside _initialize(self) ...

# REPLACE THIS:
# connection_string = "mongodb://localhost:27017/"

# WITH THIS (Example):
connection_string = "mongodb+srv://vishnu:mypassword123@cluster0.mongodb.net/?retryWrites=true&w=majority"
```

## 4. Verify
Run `python main.py`. If effective, it will connect to the cloud.

> **Note**: `pymongo` and `dnspython` are already installed, so no extra pip install is needed.
