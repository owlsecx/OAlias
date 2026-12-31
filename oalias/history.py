from __future__ import annotations

import json
import sqlite3
from datetime import datetime

from . import constants
from .datadir import _history_path
from .palette import C, _err, _section, _tip, _warn, color, pause
from .banner import show_banner

# ═══════════════════════════════════════════════════════════════════════
#  HISTORY DATABASE
# ═══════════════════════════════════════════════════════════════════════

def _init_db() -> sqlite3.Connection:
    """Initialise or open the session history SQLite database."""
    path = _history_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            ts        TEXT NOT NULL,
            locale    TEXT NOT NULL,
            profile   TEXT NOT NULL,
            count     INTEGER NOT NULL,
            fmt       TEXT NOT NULL,
            out_path  TEXT,
            seed      INTEGER
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS identities (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER REFERENCES sessions(id),
            data       TEXT NOT NULL
        )
    """)
    cols = {row[1] for row in conn.execute("PRAGMA table_info(sessions)")}
    if "seed" not in cols:
        conn.execute("ALTER TABLE sessions ADD COLUMN seed INTEGER")
    conn.commit()
    return conn


def _db_log_session(conn: sqlite3.Connection,
                    locale: str, profile: str, count: int,
                    fmt: str, out_path: str = "") -> int:
    ts  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = conn.execute(
        "INSERT INTO sessions (ts, locale, profile, count, fmt, out_path, seed) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (ts, locale, profile, count, fmt, out_path, constants.ACTIVE_SEED)
    )
    conn.commit()
    return cur.lastrowid


def _db_log_identities(conn: sqlite3.Connection,
                       session_id: int,
                       identities: list[dict]) -> None:
    rows = [(session_id, json.dumps(ident, ensure_ascii=False))
            for ident in identities]
    conn.executemany(
        "INSERT INTO identities (session_id, data) VALUES (?, ?)", rows
    )
    conn.commit()


def _show_history() -> None:
    """Display last 20 sessions from history DB."""
    show_banner()
    _section("SESSION HISTORY")

    if not _history_path().exists():
        _warn("No history found — no sessions recorded yet.")
        pause(); return

    try:
        conn = _init_db()
        rows = conn.execute(
            "SELECT id, ts, locale, profile, count, fmt, out_path, seed "
            "FROM sessions ORDER BY id DESC LIMIT 20"
        ).fetchall()
        conn.close()
    except sqlite3.Error as e:
        _err(f"Database error: {e}")
        pause(); return

    if not rows:
        _warn("History table is empty.")
        pause(); return

    header = (
        color(f"  {'#':<5}", C.DIM) +
        color(f"{'Timestamp':<22}", C.YELLOW) +
        color(f"{'Locale':<18}", C.CYAN) +
        color(f"{'Profile':<14}", C.WHITE) +
        color(f"{'Count':>7}", C.MAGENTA) +
        color(f"  {'Format':<6}", C.LIME)
    )
    print(header)
    print(color("  " + "─" * 74, C.DIM))

    for row in rows:
        sid, ts, locale, profile, count, fmt, out_path, seed = row
        seed_txt = "" if seed is None else f"  seed {seed}"
        print(
            color(f"  {sid:<5}", C.DIM) +
            color(f"{ts:<22}", C.YELLOW) +
            color(f"{locale:<18}", C.CYAN) +
            color(f"{profile:<14}", C.WHITE) +
            color(f"{count:>7}", C.MAGENTA) +
            color(f"  {fmt:<6}", C.LIME) +
            color(seed_txt, C.GOLD)
        )

    print()
    _tip(f"Database: {_history_path()}")
    pause()


