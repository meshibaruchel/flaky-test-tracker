import sqlite3
from datetime import datetime, timezone


def get_connection(path="tracker.db"):
    """Open (or create) the database file and return a connection to it."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn):
    """Create the tables if they do not exist yet."""
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS runs (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            commit_sha TEXT NOT NULL,
            branch     TEXT,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS test_results (
            id     INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id INTEGER NOT NULL REFERENCES runs(id),
            name   TEXT NOT NULL,
            status TEXT NOT NULL
        );
        """
    )
    conn.commit()


def save_run(conn, commit_sha, branch, results):
    """Save one test run and all of its results. Returns the new run id."""
    created_at = datetime.now(timezone.utc).isoformat()
    cursor = conn.execute(
        "INSERT INTO runs (commit_sha, branch, created_at) VALUES (?, ?, ?)",
        (commit_sha, branch, created_at),
    )
    run_id = cursor.lastrowid

    conn.executemany(
        "INSERT INTO test_results (run_id, name, status) VALUES (?, ?, ?)",
        [(run_id, r["name"], r["status"]) for r in results],
    )
    conn.commit()
    return run_id

def get_run(conn, run_id):
    """Return one run (without its results) as a dictionary, or None if missing."""
    row = conn.execute(
        "SELECT id, commit_sha, branch, created_at FROM runs WHERE id = ?",
        (run_id,),
    ).fetchone()
    if row is None:
        return None
    return dict(row)

def get_results_for_run(conn, run_id):
    """Return the saved results of one run as a list of dictionaries."""
    rows = conn.execute(
        "SELECT name, status FROM test_results WHERE run_id = ? ORDER BY id",
        (run_id,),
    ).fetchall()
    return [{"name": row["name"], "status": row["status"]} for row in rows]

def get_all_results(conn):
    """Return every saved test result together with the commit it ran on."""
    rows = conn.execute(
        """
        SELECT t.name AS name, r.commit_sha AS commit_sha, t.status AS status
        FROM test_results t
        JOIN runs r ON r.id = t.run_id
        """
    ).fetchall()
    return [dict(row) for row in rows]