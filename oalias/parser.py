from __future__ import annotations

import argparse
import textwrap

from .constants import MAX_BULK, SITE, TOOL, VERSION

# ═══════════════════════════════════════════════════════════════════════
#  ARGUMENT PARSER
# ═══════════════════════════════════════════════════════════════════════

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="OAlias",
        description=f"{TOOL} {VERSION} — Advanced Fake Identity Generator  ·  {SITE}",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(f"""
        Examples:
          python OAlias.py --quick --locale en_US --seed 42
          python OAlias.py --bulk 1000 --locale fr_FR --fmt csv
          python OAlias.py --bulk 500  --profile redteam --fmt json --seed 7
          python OAlias.py --fields name,email,dob,age --locale de_DE --fmt txt
          python OAlias.py --no-color --bulk 200 --fmt sql
        """)
    )
    p.add_argument("--quick",    action="store_true",
                   help="Generate one identity and exit")
    p.add_argument("--bulk",     type=int, metavar="N",
                   help=f"Generate N identities silently (max {MAX_BULK:,})")
    p.add_argument("--locale",   default="en_US", metavar="CODE|NUM",
                   help="Locale code or menu number (default: en_US)")
    p.add_argument("--seed",     type=int, default=None, metavar="N",
                   help="Replay lock. The same seed, locale, and fields "
                        "rebuild the same identities. Age follows the "
                        "date of birth and today's date.")
    p.add_argument("--profile",  default="basic", metavar="NAME",
                   help="Profile name (default: basic).  "
                        "Names: basic full online corporate financial "
                        "document redteam physical social")
    p.add_argument("--fields",   default="", metavar="KEY,KEY,…",
                   help="Comma-separated field keys (overrides --profile)")
    p.add_argument("--fmt",      default="json",
                   choices=["txt","json","csv","xml","yaml","sql","all"],
                   help="Export format (default: json)")
    p.add_argument("--no-color", action="store_true",
                   help="Disable ANSI colour output")
    p.add_argument("--list-fields", action="store_true",
                   help="Print all available field keys and exit")
    p.add_argument("--list-locales", action="store_true",
                   help="Print all supported locales and exit")
    p.add_argument("--version",  action="version",
                   version=f"{TOOL} {VERSION}")
    return p


