import sqlite3, os, sys
from pathlib import Path

def data_dir():
    # Store user data beside the portable executable, in ./data.
    root = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent.parent
    p = root / "data"
    p.mkdir(exist_ok=True)
    return p

def connect():
    db = sqlite3.connect(data_dir() / "morse_trainer.db")
    db.execute("CREATE TABLE IF NOT EXISTS students(id INTEGER PRIMARY KEY, name TEXT NOT NULL, class_name TEXT DEFAULT '', note TEXT DEFAULT '')")
    db.execute("CREATE TABLE IF NOT EXISTS sessions(id INTEGER PRIMARY KEY, created_at TEXT DEFAULT CURRENT_TIMESTAMP, mode TEXT, cp INTEGER, total INTEGER, correct INTEGER, accuracy REAL)")
    db.commit()
    return db
