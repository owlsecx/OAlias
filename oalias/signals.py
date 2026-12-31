from __future__ import annotations

import os
import sys

from .palette import C, color
from .constants import DEV, SITE, TOOL

# ═══════════════════════════════════════════════════════════════════════
#  SIGNAL HANDLER
# ═══════════════════════════════════════════════════════════════════════

_interrupted: list = []


def _sigint_handler(sig, frame) -> None:
    if _interrupted:
        return                  # a packaged program receives Ctrl+C twice
    _interrupted.append(True)
    # os.write: print() must not be entered again while it is writing
    os.write(1, color(f"\n\n  [!] {TOOL} interrupted.  {DEV}  ·  {SITE}\n\n",
                      C.YELLOW).encode("utf-8", "replace"))
    sys.exit(0)


