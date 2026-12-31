from __future__ import annotations

import sys
import time
from pathlib import Path

from . import deps_compat
from .datadir import _data_dir, _logger, _remember_output, _saved_output
from .palette import C, SEP2, _err, _info, _ok, _warn, clear, color, pause
from .constants import DEV, MAX_BULK, OUTPUT, SITE, TOOL, VERSION
from .inputs import _ask
from .fields import ALL_FIELDS
from .profiles import PROFILES
from .history import _show_history
from .stats import _show_stats
from .banner import show_banner
from .templates import action_templates
from .actions import (
    action_bulk,
    action_compare,
    action_fields,
    action_generate,
    action_inspector,
    action_mutate,
    action_quick,
)
from .helptext import show_help

# ═══════════════════════════════════════════════════════════════════════
#  MAIN MENU
# ═══════════════════════════════════════════════════════════════════════

def action_output() -> None:
    """Choose the folder that menu exports are written to."""
    show_banner()
    print(color("  ┌─ OUTPUT FOLDER", C.YELLOW + C.BOLD))
    print()
    _info(f"Exports go to {color(str(OUTPUT['path'] or _data_dir() / 'reports'), C.LIME)}")
    raw = _ask("New folder (Enter = keep, - = default)", "")
    if raw:
        folder = None if raw == "-" else Path(raw).expanduser().absolute()
        try:
            if folder:
                folder.mkdir(parents=True, exist_ok=True)
            _remember_output(folder)
            OUTPUT["path"] = folder
            _ok(f"Exports now go to {folder or _data_dir() / 'reports'}")
        except OSError as exc:
            _err(f"Cannot use this folder: {exc}")
    pause()


def main_menu() -> None:
    OUTPUT["path"] = _saved_output()
    while True:
        show_banner()

        # Dependency status
        fk_s  = (color("✔  faker installed", C.GREEN)
                 if deps_compat.HAVE_FAKER else color("✘  pip install faker", C.RED))
        yml_s = (color("✔  pyyaml available", C.GREEN)
                 if deps_compat.HAVE_YAML  else color("○  pyyaml optional",  C.DIM))
        print(f"  {fk_s}   {yml_s}")
        print()

        items = [
            ("1", "Generate",       "locale · profile · seed · export"),
            ("2", "Quick Identity", "one full identity instantly"),
            ("3", "Bulk Export",    f"up to {MAX_BULK:,} identities to file"),
            ("4", "Field Browser",  f"{len(ALL_FIELDS)} fields · {len(PROFILES)-1} profiles"),
            ("5", "Compare",        "side-by-side identity table"),
            ("6", "Inspector",      "completeness scoring"),
            ("7", "Mutator",        "base identity + variants"),
            ("8", "Templates",      "save / load configurations"),
            ("9", "History",        "session log (SQLite)"),
            ("O", "Output Folder",  "where exports are saved"),
        ]
        for key, name, desc in items:
            k_c = color(f"[{key}]", C.MAGENTA)
            n_c = color(f"{name:<16}", C.WHITE)
            d_c = color(f"── {desc}", C.DIM)
            print(f"  {k_c}  {n_c}  {d_c}")

        print()
        print(f"  {color('[S]', C.GOLD)}  {color('Statistics', C.GOLD)}"
              f"              "
              f"  {color('[H]', C.YELLOW)}  {color('Help', C.YELLOW)}"
              f"              "
              f"  {color('[X]', C.RED)}  {color('Exit', C.RED)}")
        print()
        print(SEP2)

        try:
            choice = input(color("  [»] Select: ", C.CYAN)).strip().upper()
        except EOFError:
            choice = "X"

        if   choice == "1": action_generate()
        elif choice == "2": action_quick()
        elif choice == "3": action_bulk()
        elif choice == "4": action_fields()
        elif choice == "5": action_compare()
        elif choice == "6": action_inspector()
        elif choice == "7": action_mutate()
        elif choice == "8": action_templates()
        elif choice == "9": _show_history()
        elif choice == "O": action_output()
        elif choice == "S": _show_stats()
        elif choice == "H": show_help()
        elif choice in ("X", "Q", "0", "EXIT"):
            clear()
            print(color(
                f"\n  [✔] {TOOL} {VERSION} closed.  "
                f"{DEV}  ·  {SITE}\n",
                C.CYAN))
            _logger().info("Session ended by user.")
            sys.exit(0)
        else:
            _warn("Invalid choice — use a number or letter shown above.")
            time.sleep(0.4)


