import sqlite3
import os

db_path = r'c:\Users\ELCOT\Documents\Library_manager\my_prj\db.sqlite3'
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='my_app_borrowrecord';")
    result = cursor.fetchone()
    print(f"Table exists: {result is not None}")
    conn.close()
else:
    print("Database not found")
