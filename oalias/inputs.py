from __future__ import annotations

from .palette import C, _warn, color

# ═══════════════════════════════════════════════════════════════════════
#  INPUT HELPERS
# ═══════════════════════════════════════════════════════════════════════

def _ask(prompt: str, default: str = "") -> str:
    suffix = color(f" [{default}]", C.DIM) if default else ""
    try:
        raw = input(
            color(f"  [»] {prompt}", C.CYAN) +
            suffix +
            color(": ", C.CYAN)
        ).strip()
    except (EOFError, KeyboardInterrupt):
        return default
    return raw if raw else default


def _ask_int(prompt: str, default: int,
             lo: int = 1, hi: int = 99999) -> int:
    raw = _ask(prompt, str(default))
    try:
        val = int(raw)
        clamped = max(lo, min(hi, val))
        if clamped != val:
            _warn(f"Value clamped to range [{lo}, {hi}].")
        return clamped
    except ValueError:
        _warn(f"Invalid number — using default ({default}).")
        return default


def _ask_yes_no(prompt: str, default: str = "y") -> bool:
    ans = _ask(prompt + " (y/n)", default).lower()
    return ans in ("y", "yes", "1", "true")


