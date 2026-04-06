import sqlite3
import os

db_path = r'c:\Users\ELCOT\Documents\Library_manager\my_prj\db.sqlite3'
with open('db_check_log.txt', 'w') as f:
    if os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        f.write(f"Tables: {[t[0] for t in tables]}\n")
        
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='my_app_borrowrecord';")
        result = cursor.fetchone()
        f.write(f"Table my_app_borrowrecord exists: {result is not None}\n")
        
        # Also check django_migrations table
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='django_migrations';")
        if cursor.fetchone():
            cursor.execute("SELECT app, name FROM django_migrations WHERE app='my_app';")
            migrations = cursor.fetchall()
            f.write(f"Migrations for my_app: {migrations}\n")
        
        conn.close()
    else:
        f.write("Database not found\n")
