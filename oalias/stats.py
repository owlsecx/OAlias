from __future__ import annotations

import sqlite3

from .datadir import _history_path
from .palette import C, _err, _hit, _section, _warn, pause
from .history import _init_db
from .banner import show_banner

# ═══════════════════════════════════════════════════════════════════════
#  STATISTICS ENGINE
# ═══════════════════════════════════════════════════════════════════════

def _show_stats() -> None:
    """Display aggregate statistics from history DB."""
    show_banner()
    _section("STATISTICS")

    if not _history_path().exists():
        _warn("No statistics available — run some sessions first.")
        pause(); return

    try:
        conn = _init_db()

        total_sessions = conn.execute(
            "SELECT COUNT(*) FROM sessions").fetchone()[0]
        total_ids = conn.execute(
            "SELECT COALESCE(SUM(count), 0) FROM sessions").fetchone()[0]
        top_locale = conn.execute(
            "SELECT locale, COUNT(*) AS c FROM sessions "
            "GROUP BY locale ORDER BY c DESC LIMIT 1").fetchone()
        top_profile = conn.execute(
            "SELECT profile, COUNT(*) AS c FROM sessions "
            "GROUP BY profile ORDER BY c DESC LIMIT 1").fetchone()
        top_fmt = conn.execute(
            "SELECT fmt, COUNT(*) AS c FROM sessions "
            "GROUP BY fmt ORDER BY c DESC LIMIT 1").fetchone()
        last_ts = conn.execute(
            "SELECT ts FROM sessions ORDER BY id DESC LIMIT 1").fetchone()

        conn.close()
    except sqlite3.Error as e:
        _err(f"Database error: {e}")
        pause(); return

    _hit("Total Sessions",     total_sessions,                 C.WHITE)
    _hit("Total Identities",   total_ids,                      C.LIME)
    _hit("Most Used Locale",   top_locale[0]  if top_locale  else "—", C.CYAN)
    _hit("Most Used Profile",  top_profile[0] if top_profile else "—", C.MAGENTA)
    _hit("Most Used Format",   top_fmt[0]     if top_fmt     else "—", C.ORANGE)
    _hit("Last Session",       last_ts[0]     if last_ts     else "—", C.DIM)

    pause()


