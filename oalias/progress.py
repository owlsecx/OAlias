from __future__ import annotations

import time

from .palette import C, color

# ═══════════════════════════════════════════════════════════════════════
#  PROGRESS BAR
# ═══════════════════════════════════════════════════════════════════════

def _progress(i: int, total: int, t_start: float) -> None:
    pct     = i / total * 100
    bar_n   = int(pct / 2)
    bar     = (color("█" * bar_n, C.MAGENTA) +
               color("░" * (50 - bar_n), C.DIM))
    elapsed = time.time() - t_start
    rate    = i / elapsed if elapsed > 0 else 0
    eta     = (elapsed / i) * (total - i) if i else 0
    print(
        f"\r  [{bar}] "
        f"{color(f'{pct:5.1f}%', C.YELLOW)}"
        f"  {color(f'{i}/{total}', C.DIM)}"
        f"  {color(f'{rate:.0f}/s', C.TEAL)}"
        f"  ETA {color(f'{eta:.1f}s', C.CYAN)}",
        end="", flush=True
    )


