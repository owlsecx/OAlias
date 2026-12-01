from __future__ import annotations

import sys

from .datadir import _logger
from .palette import C, color
from .constants import DEV, SITE, TOOL

# ═══════════════════════════════════════════════════════════════════════
#  SIGNAL HANDLER
# ═══════════════════════════════════════════════════════════════════════

def _sigint_handler(sig, frame) -> None:
    print()
    print(color(
        f"\n  [!] {TOOL} interrupted.  {DEV}  ·  {SITE}\n",
        C.YELLOW))
    _logger().info("Interrupted by user (SIGINT).")
    sys.exit(0)


