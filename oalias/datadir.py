from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Optional

# ═══════════════════════════════════════════════════════════════════════
#  DATA DIR + LOGGING
#  Logs, history, templates, and reports live under XDG data, never the
#  process working directory. Importing the module creates nothing.
# ═══════════════════════════════════════════════════════════════════════

def _data_dir() -> Path:
    """Persistent data root. Honours XDG_DATA_HOME."""
    env = os.environ.get("XDG_DATA_HOME", "").strip()
    root = Path(env) if env else Path.home() / ".local" / "share"
    return root / "oalias"


def _ensure_dir() -> Path:
    path = _data_dir() / "reports"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _settings_path() -> Path:
    return _data_dir() / "settings.json"


def _saved_output() -> Optional[Path]:
    """Folder chosen in the menu for exports, or None for the default."""
    try:
        folder = json.loads(_settings_path().read_text(encoding="utf-8")).get("output")
    except (OSError, ValueError, AttributeError):
        return None
    return Path(folder) if isinstance(folder, str) and folder else None


def _remember_output(folder: Optional[Path]) -> None:
    _data_dir().mkdir(parents=True, exist_ok=True)
    _settings_path().write_text(
        json.dumps({"output": str(folder) if folder else ""}, indent=2) + "\n", encoding="utf-8")


def _template_dir() -> Path:
    path = _data_dir() / "templates"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _history_path() -> Path:
    return _data_dir() / "history.db"


def _logger() -> logging.Logger:
    log = logging.getLogger("OAlias")
    log.setLevel(logging.DEBUG)
    if not log.handlers:
        try:
            log_dir = _data_dir() / "logs"
            log_dir.mkdir(parents=True, exist_ok=True)
            fh = logging.FileHandler(log_dir / "oalias.log", encoding="utf-8")
            fh.setLevel(logging.DEBUG)
            fh.setFormatter(logging.Formatter(
                "%(asctime)s  %(levelname)-8s  %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            ))
            log.addHandler(fh)
        except OSError:
            log.addHandler(logging.NullHandler())
    return log


