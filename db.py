import sqlite3
from sqlite3 import Connection
from typing import Optional, List, Dict
import datetime
import threading

DB_PATH = "data.db"
_lock = threading.Lock()

def get_conn() -> Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with _lock:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            author_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(author_id) REFERENCES users(id)
        )
        """)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id INTEGER NOT NULL,
            author_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY(article_id) REFERENCES articles(id),
            FOREIGN KEY(author_id) REFERENCES users(id)
        )
        """)
        conn.commit()
        conn.close()

# User operations
def create_user(username: str, password_hash: str) -> int:
    now = datetime.datetime.utcnow().isoformat()
    with _lock:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                    (username, password_hash, now))
        conn.commit()
        uid = cur.lastrowid
        conn.close()
    return uid

def get_user_by_username(username: str) -> Optional[Dict]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def get_user_by_id(user_id: int) -> Optional[Dict]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

# Article operations
def create_article(title: str, content: str, author_id: int) -> int:
    now = datetime.datetime.utcnow().isoformat()
    with _lock:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO articles (title, content, author_id, created_at) VALUES (?, ?, ?, ?)",
                    (title, content, author_id, now))
        conn.commit()
        aid = cur.lastrowid
        conn.close()
    return aid

def list_articles() -> List[Dict]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    SELECT a.*, u.username as author_name
    FROM articles a
    JOIN users u ON a.author_id = u.id
    ORDER BY a.created_at DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_article(article_id: int) -> Optional[Dict]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    SELECT a.*, u.username as author_name
    FROM articles a
    JOIN users u ON a.author_id = u.id
    WHERE a.id = ?
    """, (article_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

# Comments
def add_comment(article_id: int, author_id: int, content: str) -> int:
    now = datetime.datetime.utcnow().isoformat()
    with _lock:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO comments (article_id, author_id, content, created_at) VALUES (?, ?, ?, ?)",
                    (article_id, author_id, content, now))
        conn.commit()
        cid = cur.lastrowid
        conn.close()
    return cid

def get_comments(article_id: int) -> List[Dict]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    SELECT c.*, u.username as author_name
    FROM comments c
    JOIN users u ON c.author_id = u.id
    WHERE c.article_id = ?
    ORDER BY c.created_at ASC
    """, (article_id,))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]