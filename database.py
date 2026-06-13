# database.py
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "dompet.db")

def get_conn():
    """Buka koneksi ke file database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # hasil query bisa diakses seperti dict
    return conn

def init_db():
    """Buat tabel jika belum ada (dipanggil sekali saat app start)."""
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                type        TEXT    NOT NULL,
                category    TEXT    NOT NULL,
                subcategory TEXT    DEFAULT '',
                amount      REAL    NOT NULL,
                note        TEXT    DEFAULT '',
                date        TEXT    NOT NULL
            )
        """)
        conn.commit()