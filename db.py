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
    id INTEGER PRIMARY KEY,
    endpoint_id INTEGER NOT NUll,
    FOREIGN KEY (endpoint_id) REFERENCES endpoints (id),
    status_code INT DEFAULT NULL,
    latency_ms REAL DEFAULT NULL,
    is_up INTEGER NOT NULL,
    error_message TEXT DEFAULT NULL,
    checked_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);
""")
    conn.commit()

def insert_endpoint(conn, name, url, expected_status = 200):

    cur = conn.execute("SELECT * FROM endpoints WHERE url = ?;", (url,))
    row = cur.fetchone()

    if row is None:
        conn.execute("""
INSERT INTO endpoints (name, url, expected_status)
VALUES (?,?,?);
""",(name,url,expected_status,))
        
    elif row['is_active'] == 1:
        print ("url is already in database")

    else:
        conn.execute("""
UPDATE endpoints
SET name = ?,
    url = ?,
    expected_status = ?,
    is_active = 1
WHERE id = ?
""", (name, url, expected_status, row['id'],))
        print("endpoint updated")
    conn.commit()

def update_endpoint(conn, endpoint_id, action, name = None, url = None, expected_status = None):
    try:
        exists = conn.execute("SELECT * FROM endpoints WHERE id = ?", (endpoint_id,)).fetchone()

        if exists is not None:
            if name is None: name = exists['name']
            if url is None: url = exists['url']
            if expected_status is None: expected_status = exists['expected_status']

            if action == 'edit':
                conn.execute("""
    UPDATE endpoints 
    SET name = ?,
        url = ?,
        expected_status = ?
    WHERE id = ?;
    """, (name, url, expected_status, endpoint_id,))
                    
            elif action == 'deactivate':
                conn.execute("""
    UPDATE endpoints
    SET is_active = 0
    WHERE id = ?
    """, (endpoint_id,))
            else:
                print('incorrect value')
        else:
            print("Row not found")

        conn.commit()

    except sqlite3.IntegrityError: 
        print('URL must be unique')        

def get_active_endpoints(conn):
    cur = conn.execute("SELECT * FROM endpoints WHERE is_active = 1").fetchall()
    return cur

def insert_check_log(conn, endpoint_id, is_up, status_code = None, latency_ms = None, error_message = None):
    conn.execute("""
INSERT INTO check_logs (is_up, endpoint_id, status_code, latency_ms, error_message)
VALUES (?,?,?,?,?)
""", (is_up, endpoint_id, status_code, latency_ms, error_message,))
    conn.commit()