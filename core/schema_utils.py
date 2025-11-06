# Por si acaso xd
import sqlite3
from config.settings import DB_PATH

def get_tables():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = [row[0] for row in cursor.fetchall() if row[0] not in ["sqlite_sequence"]]
        conn.close()
        return tables
    except:
        return []

def get_table_info(table_name):
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(f"PRAGMA table_info({table_name});")
        cols = [{"name": row[1], "type": row[2]} for row in cursor.fetchall()]
        conn.close()
        return cols
    except:
        return []