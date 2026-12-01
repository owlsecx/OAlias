from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime

from . import deps_compat
from . import constants
from .datadir import _logger
from .palette import C, _info, _ok, _warn
from .locales import LOCALES
from .fields import FIELD_MAP
from .profiles import PROFILES
from .history import _db_log_identities, _db_log_session, _init_db
from .generator import _gen_one
from .display import _print_identity
from .progress import _progress
from .save import _export
from .pickers import _announce_seed, _pick_fake

# ═══════════════════════════════════════════════════════════════════════
#  CLI  (non-interactive mode)
# ═══════════════════════════════════════════════════════════════════════

def _cli_profile(name: str) -> list[str]:
    """Resolve a profile name or comma-sep field list."""
    name_lo = name.lower()
    for _, (pname, fields) in PROFILES.items():
        if pname.lower() == name_lo:
            return list(fields)
    chosen = [f.strip() for f in name.split(",")
              if f.strip() in FIELD_MAP]
    return chosen if chosen else PROFILES["1"][1]


def _cli_locale(code_or_num: str) -> tuple[str, str]:
    if code_or_num in LOCALES:
        return LOCALES[code_or_num]
    for _, v in LOCALES.items():
        if v[1].lower() == code_or_num.lower():
            return v
    _warn(f"Unknown locale '{code_or_num}' — defaulting to en_US")
    return LOCALES["1"]


def cli_main(args: argparse.Namespace) -> None:
    if not deps_compat.HAVE_FAKER:
        sys.exit("Error: faker not installed.  Run: pip install faker")

    if args.no_color:
        C.disable()

    loc_name, loc_code = _cli_locale(args.locale)
    chosen  = _cli_profile(args.fields if args.fields else args.profile)
    fake    = _pick_fake(loc_code, args.seed)
    _announce_seed()
    ts      = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    count   = args.bulk if args.bulk else 1
    fmt     = args.fmt

    _logger().info(
        "CLI session: locale=%s profile=%s count=%d fmt=%s seed=%s",
        loc_name, args.profile, count, fmt, constants.ACTIVE_SEED,
    )

    identities: list[dict] = []

    if args.quick or not args.bulk:
        ident = _gen_one(fake, chosen)
        _print_identity(ident, 1, 1)
        identities.append(ident)
    else:
        t_start = time.time()
        _info(f"Generating {count:,} identities …")
        step = max(1, count // 200)
        for i in range(1, count + 1):
            identities.append(_gen_one(fake, chosen))
            if i % step == 0 or i == count:
                _progress(i, count, t_start)
        elapsed = time.time() - t_start
        print()
        _ok(f"{count:,} identities in {elapsed:.2f}s  "
            f"({count/elapsed:.0f}/s)")

    if fmt:
        _export(identities, loc_name, ts, fmt)

    # Log to history
    try:
        conn = _init_db()
        sid  = _db_log_session(conn, loc_name, args.profile,
                               count, fmt or "display")
        if args.quick or not args.bulk:
            _db_log_identities(conn, sid, identities)
        conn.close()
    except Exception as exc:
        _logger().warning("History DB write failed: %s", exc)


