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
          OAlias --quick --locale en_US --seed 42
          OAlias --bulk 1000 --locale fr_FR --fmt csv
          OAlias --bulk 500  --profile redteam --fmt json --seed 7
          OAlias --fields name,email,dob,age --locale de_DE --fmt txt
          OAlias --no-color --bulk 200 --fmt sql
          OAlias --bulk 500 --output ./data/users.csv
          OAlias --bulk 20 --profile online --save-template web-users
          OAlias --bulk 100 --template web-users --output - | jq .identities

        User names, emails, phone numbers and other personal identifiers do not
        repeat inside one data set.
        """)
    )
    p.add_argument("--quick",    action="store_true",
                   help="Generate one identity and exit")
    p.add_argument("--bulk",     type=int, metavar="N",
                   help=f"Generate N identities silently (max {MAX_BULK:,})")
    p.add_argument("--locale",   default="", metavar="CODE|NUM",
                   help="Locale code or menu number (default: en_US)")
    p.add_argument("--seed",     type=int, default=None, metavar="N",
                   help="Replay lock. The same seed, locale, and fields "
                        "rebuild the same identities. Age follows the "
                        "date of birth and today's date.")
    p.add_argument("--profile",  default="", metavar="NAME",
                   help="Profile name (default: basic).  "
                        "Names: basic full online corporate financial "
                        "document redteam physical social")
    p.add_argument("--fields",   default="", metavar="KEY,KEY,…",
                   help="Comma-separated field keys (overrides --profile)")
    p.add_argument("--fmt",      default="",
                   choices=["txt","json","csv","xml","yaml","sql","html","all"],
                   help="Export format (default: from the --output name, else json); "
                        "all = every data format")
    p.add_argument("-o", "--output", default="", metavar="PATH",
                   help="File or folder to save to, or - to print only the data")
    p.add_argument("--template", default="", metavar="NAME",
                   help="Use the locale and fields of a saved template")
    p.add_argument("--save-template", default="", metavar="NAME",
                   help="Save this locale and these fields as a template")
    p.add_argument("--list-templates", action="store_true",
                   help="List saved templates and exit")
    p.add_argument("--delete-template", default="", metavar="NAME",
                   help="Delete a saved template and exit")
    p.add_argument("--no-color", action="store_true",
                   help="Disable ANSI colour output")
    p.add_argument("--list-fields", action="store_true",
                   help="Print all available field keys and exit")
    p.add_argument("--list-locales", action="store_true",
                   help="Print all supported locales and exit")
    p.add_argument("--version",  action="version",
                   version=f"{TOOL} {VERSION}")
    return p


