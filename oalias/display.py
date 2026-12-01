from __future__ import annotations

from .palette import C, WIDTH, color
from .fields import ALL_FIELDS, _LABEL_COLOUR
from .groups import FIELD_GROUPS

# ═══════════════════════════════════════════════════════════════════════
#  DISPLAY
# ═══════════════════════════════════════════════════════════════════════

def _print_identity(identity: dict[str, str],
                    index: int, total: int) -> None:
    """Pretty-print a single identity to stdout."""
    print()
    idx_str = f"  ╔═ IDENTITY  #{index}" + (f"  /  {total}" if total > 1 else "")
    print(color(idx_str, C.MAGENTA + C.BOLD))
    print()

    prev_group = None
    # Build reverse key lookup for grouping
    key_by_label: dict[str, str] = {f[1]: f[0] for f in ALL_FIELDS}
    group_of: dict[str, str] = {}
    for grp, keys in FIELD_GROUPS.items():
        for k in keys:
            group_of[k] = grp

    for label, value in identity.items():
        key = key_by_label.get(label, "")
        grp = group_of.get(key, "")
        if grp != prev_group:
            if prev_group is not None:
                print()
            print(color(f"  ├─ {grp}", C.DIM + C.ITALIC))
            prev_group = grp
        lbl_c = color(f"  │  {label:<26}", C.DIM)
        col   = _LABEL_COLOUR.get(label, C.WHITE)
        val_c = color(str(value), col)
        print(lbl_c + val_c)

    print()
    print(color("  ╚" + "═" * (WIDTH - 2), C.MAGENTA + C.BOLD))


