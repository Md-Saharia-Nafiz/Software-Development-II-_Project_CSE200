"""
database.py — SQLite connection and table creation
(Python version of the JPA entities in com.bloodlink.model)

Tables:
    app_users       -> AppUser
    donors          -> Donor
    blood_requests  -> BloodRequest
    donations       -> Donation   (donor_id is a FOREIGN KEY to donors.id)
    hospitals       -> Hospital
    areas           -> Area
    activity_logs   -> ActivityLog
"""
import sqlite3
from datetime import datetime

from flask import g

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS app_users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    username    TEXT    NOT NULL UNIQUE,
    full_name   TEXT,
    password    TEXT    NOT NULL,
    role        TEXT    NOT NULL DEFAULT 'User'
);

CREATE TABLE IF NOT EXISTS areas (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name  TEXT NOT NULL UNIQUE,
    zone  TEXT NOT NULL DEFAULT 'Inside Dhaka'
);

CREATE TABLE IF NOT EXISTS hospitals (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name     TEXT NOT NULL UNIQUE,
    area     TEXT DEFAULT '',
    address  TEXT DEFAULT '',
    phone    TEXT DEFAULT '',
    type     TEXT DEFAULT 'Private',
    website  TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS donors (
    id                 INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_code         TEXT UNIQUE,
    name               TEXT NOT NULL,
    phone              TEXT NOT NULL,
    email              TEXT DEFAULT '',
    blood_group        TEXT NOT NULL,
    gender             TEXT DEFAULT 'Prefer not to say',
    dob                TEXT,
    area               TEXT NOT NULL,
    address            TEXT DEFAULT '',
    last_donation      TEXT,
    availability       TEXT DEFAULT 'Available',
    emergency_contact  TEXT DEFAULT '',
    created_at         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS blood_requests (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    request_code  TEXT UNIQUE,
    patient_name  TEXT NOT NULL,
    blood_group   TEXT NOT NULL,
    area          TEXT NOT NULL,
    hospital      TEXT NOT NULL,
    bags          INTEGER DEFAULT 1,
    needed_date   TEXT,
    contact       TEXT NOT NULL,
    priority      TEXT DEFAULT 'Normal',
    status        TEXT DEFAULT 'Pending',
    notes         TEXT DEFAULT '',
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS donations (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id       INTEGER NOT NULL,
    donation_date  TEXT NOT NULL,
    hospital       TEXT DEFAULT '',
    bags           INTEGER DEFAULT 1,
    notes          TEXT DEFAULT '',
    FOREIGN KEY (donor_id) REFERENCES donors(id)
);

CREATE TABLE IF NOT EXISTS activity_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    username    TEXT,
    action      TEXT,
    created_at  TEXT NOT NULL
);
"""

REQUIRED_TABLES = {"app_users", "areas", "hospitals", "donors",
                   "blood_requests", "donations", "activity_logs"}


def connect(path=None) -> sqlite3.Connection:
    """Open a connection to the SQLite database file."""
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path or config.DB_PATH), timeout=30)
    con.row_factory = sqlite3.Row              # access columns by name
    con.execute("PRAGMA foreign_keys = ON")    # enforce foreign keys
    return con


def get_db() -> sqlite3.Connection:
    """One connection per web request (stored in Flask's g object)."""
    if "db" not in g:
        g.db = connect()
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create all tables, then load the seed data and the sample data."""
    from .seed_data import seed
    from .sample_data import seed_sample_data

    with connect() as con:
        con.executescript(SCHEMA)
        seed(con)
        seed_sample_data(con)


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def log_action(con, username, action, when=None):
    """Insert one row into activity_logs."""
    con.execute(
        "INSERT INTO activity_logs (username, action, created_at) VALUES (?, ?, ?)",
        (username, action, when or now_text()),
    )


def is_valid_bloodlink_db(path) -> bool:
    """Check that a file is a SQLite database with every BloodLink table."""
    try:
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        try:
            names = {r[0] for r in con.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")}
            con.execute("PRAGMA integrity_check").fetchone()
        finally:
            con.close()
        return REQUIRED_TABLES.issubset(names)
    except sqlite3.Error:
        return False


# ----------------------------------------------------------------------
# User ID numbering
# ----------------------------------------------------------------------
FIRST_USER_ID = 101          # the main Admin account is always ID 101


def resequence_users(con):
    """Keep users in A-Z order with serial, gap-free IDs starting from 101.

    * The main administrator account (username "Admin") is always first, ID 101.
    * Every other account is sorted A-Z by full name (then username) and numbered
      102, 103, 104 ... in that order.
    * Runs at start-up and after every add / delete, so whoever registers, the list
      always stays in alphabetical order and the ID serial never has gaps.
    """
    rows = con.execute("SELECT id, username, full_name FROM app_users").fetchall()
    main = [r for r in rows if r["username"].lower() == "admin"]
    others = sorted((r for r in rows if r["username"].lower() != "admin"),
                    key=lambda r: ((r["full_name"] or r["username"]).strip().casefold(),
                                   r["username"].casefold()))
    ordered = main + others
    target = {r["id"]: FIRST_USER_ID + i for i, r in enumerate(ordered)}
    if all(old == new for old, new in target.items()):
        return
    # move to temporary IDs first so the PRIMARY KEY never collides
    for old in target:
        con.execute("UPDATE app_users SET id = ? WHERE id = ?", (old + 1_000_000, old))
    for old, new in target.items():
        con.execute("UPDATE app_users SET id = ? WHERE id = ?", (new, old + 1_000_000))
    last = FIRST_USER_ID + len(ordered) - 1 if ordered else FIRST_USER_ID - 1
    con.execute("UPDATE sqlite_sequence SET seq = ? WHERE name = 'app_users'", (last,))


def proper_name(text: str) -> str:
    """Write every word of a name with a capital first letter (e.g. "md rakib khan" -> "Md Rakib Khan")."""
    return " ".join(w[:1].upper() + w[1:] for w in (text or "").split())
