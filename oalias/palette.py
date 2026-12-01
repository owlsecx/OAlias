from __future__ import annotations

import os
import re
import sys
from typing import Any

# ═══════════════════════════════════════════════════════════════════════
#  COLOUR / DESIGN SYSTEM
# ═══════════════════════════════════════════════════════════════════════

class C:
    RED     = "\033[91m"
    GREEN   = "\033[92m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    WHITE   = "\033[97m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    DIM     = "\033[2m"
    ORANGE  = "\033[38;5;208m"
    PINK    = "\033[38;5;213m"
    LIME    = "\033[38;5;118m"
    TEAL    = "\033[38;5;51m"
    GOLD    = "\033[38;5;220m"
    PURPLE  = "\033[38;5;135m"
    ITALIC  = "\033[3m"
    UNDER   = "\033[4m"

    _ENABLED: bool = (
        sys.stdout.isatty() and
        os.environ.get("NO_COLOR") is None and
        os.environ.get("OALIAS_NO_COLOR") is None
    )

    @classmethod
    def strip(cls, text: str) -> str:
        return re.sub(r"\033\[[0-9;]*m", "", text)

    @classmethod
    def disable(cls) -> None:
        cls._ENABLED = False


def color(text: Any, clr: str) -> str:
    if not C._ENABLED:
        return str(text)
    return clr + str(text) + C.RESET


def clear() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def pause(msg: str = "\n  [↩] Press Enter to return to menu…") -> None:
    try:
        input(color(msg, C.YELLOW))
    except (EOFError, KeyboardInterrupt):
        pass


WIDTH  = 72
SEP    = color("─" * WIDTH, C.CYAN)
SEP2   = color("═" * WIDTH, C.MAGENTA)
SEP3   = color("┄" * WIDTH, C.DIM)


def _ok(msg: str)   -> None: print(f"  {color('[✔]', C.GREEN)}   {msg}")
def _warn(msg: str) -> None: print(f"  {color('[!]', C.ORANGE)}  {msg}")
def _err(msg: str)  -> None: print(f"  {color('[✘]', C.RED)}   {msg}")
def _info(msg: str) -> None: print(f"  {color('[*]', C.CYAN)}   {msg}")
def _tip(msg: str)  -> None: print(f"  {color('[»]', C.TEAL)}   {color(msg, C.DIM)}")


def _hit(label: str, value: Any, col: str = C.WHITE) -> None:
    lbl = color(f"  {label:<26}", C.DIM)
    val = color(str(value), col)
    print(lbl + val)


def _section(title: str) -> None:
    print()
    print(color(f"  ┌─ {title} ", C.YELLOW + C.BOLD))
    print()


def _banner_line(text: str, col: str = C.DIM) -> None:
    print(color(f"  │  {text}", col))


