from __future__ import annotations

from .palette import C, SEP2, clear, color
from .constants import DEV, SITE, TOOL, VERSION, YEAR

# ═══════════════════════════════════════════════════════════════════════
#  BANNER
# ═══════════════════════════════════════════════════════════════════════

BANNER_ART = r"""
  ██████╗  █████╗ ██╗     ██╗ █████╗ ███████╗
 ██╔═══██╗██╔══██╗██║     ██║██╔══██╗██╔════╝
 ██║   ██║███████║██║     ██║███████║███████╗
 ██║   ██║██╔══██║██║     ██║██╔══██║╚════██║
 ╚██████╔╝██║  ██║███████╗██║██║  ██║███████║
  ╚═════╝ ╚═╝  ╚═╝╚══════╝╚═╝╚═╝  ╚═╝╚══════╝"""


def show_banner() -> None:
    clear()
    print(color(BANNER_ART, C.MAGENTA))
    tag_line = (
        color(f"  {TOOL}", C.MAGENTA + C.BOLD) +
        color(f"  —  Advanced Fake Identity Generator  ", C.WHITE) +
        color(VERSION, C.GOLD + C.BOLD)
    )
    meta_line = (
        color(f"  {DEV}", C.CYAN) +
        color(f"  ·  {SITE}  ·  {YEAR}", C.DIM)
    )
    print(tag_line)
    print(meta_line)
    print(SEP2)


