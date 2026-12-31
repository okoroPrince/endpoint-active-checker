import sqlite3

def get_connection():
    conn = sqlite3.connect("watch_dog.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def create_table(conn):
    conn.execute("""
CREATE TABLE IF NOT EXISTS endpoints(
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    url TEXT UNIQUE NOT NULL,
    expected_status INTEGER NOT NULL,
    is_active INTEGER DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (strftime('%y-%m-%dT%H:%M:%SZ', 'now'))
);
""")
    conn.execute("""
CREATE TABLE IF NOT EXISTS check_logs(
    id INT PRIMARY KEY,
    FOREIGN KEY (endpoint_id) REFERENCES endpoints (id),
    status_code INT DEFAULT NULL,
    latency_ms REAL DEFAULT NULL,
    is_up INTEGER NOT NULL,
    error_message TEXT DEFAULT NULL,
    checked_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);
""")
    conn.commit()