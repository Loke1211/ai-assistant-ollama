import sqlite3
from pathlib import Path

def conn(db):
    c = sqlite3.connect(db)
    c.row_factory = sqlite3.Row
    return c

def init_db(db):
    Path(db).parent.mkdir(parents=True, exist_ok=True)
    with conn(db) as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, email TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS conversations(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, title TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(user_id) REFERENCES users(id));
        CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER NOT NULL, sender TEXT NOT NULL, message TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, FOREIGN KEY(conversation_id) REFERENCES conversations(id));
        """)

def create_user(username,email,password_hash,db):
    with conn(db) as c:
        return c.execute("INSERT INTO users(username,email,password_hash) VALUES(?,?,?)",(username,email,password_hash)).lastrowid
def get_user_by_username(username,db):
    with conn(db) as c:
        r=c.execute("SELECT * FROM users WHERE username=?",(username,)).fetchone()
        return dict(r) if r else None
def get_user_by_email(email,db):
    with conn(db) as c:
        r=c.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
        return dict(r) if r else None
def create_conversation(user_id,title,db):
    with conn(db) as c:
        return c.execute("INSERT INTO conversations(user_id,title) VALUES(?,?)",(user_id,title or "New Chat")).lastrowid
def save_message(cid,sender,message,db):
    with conn(db) as c:
        c.execute("INSERT INTO messages(conversation_id,sender,message) VALUES(?,?,?)",(cid,sender,message))
def get_conversations(user_id,db):
    with conn(db) as c:
        return [dict(x) for x in c.execute("SELECT * FROM conversations WHERE user_id=? ORDER BY id DESC",(user_id,)).fetchall()]
def get_messages(cid,db):
    if not cid: return []
    with conn(db) as c:
        return [dict(x) for x in c.execute("SELECT * FROM messages WHERE conversation_id=? ORDER BY id",(cid,)).fetchall()]
