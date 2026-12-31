from __future__ import annotations

import argparse
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from . import deps_compat
from . import constants
from .datadir import _logger
from .palette import C, _info, _ok, _warn
from .locales import LOCALES
from .fields import FIELD_MAP
from .profiles import PROFILES, _profile_name
from .history import _db_log_identities, _db_log_session, _init_db
from .constants import OUTPUT
from .generator import _gen_batch, _gen_one
from .display import _print_identity
from .progress import _progress
from .save import FMT_MAP, _export
from .templates import _list_templates, _load_template, _save_template
from .pickers import _announce_seed, _pick_fake

# ═══════════════════════════════════════════════════════════════════════
#  CLI  (non-interactive mode)
# ═══════════════════════════════════════════════════════════════════════

def _cli_profile(profile: str, fields: str) -> list[str]:
    """Field list from --fields, or from the --profile name."""
    if fields:
        chosen  = [f.strip() for f in fields.split(",") if f.strip()]
        unknown = [f for f in chosen if f not in FIELD_MAP]
        if unknown or not chosen:
            sys.exit(f"Error: unknown field(s): {', '.join(unknown) or fields}  "
                     "(see --list-fields)")
        return list(dict.fromkeys(chosen))
    for pname, preset in PROFILES.values():
        if preset and pname.lower() == profile.strip().lower():
            return list(preset)
    names = " ".join(p.lower() for p, preset in PROFILES.values() if preset)
    sys.exit(f"Error: unknown profile '{profile}'.  Choose from: {names}  "
             "or use --fields")


def _cli_locale(code_or_num: str) -> tuple[str, str]:
    if code_or_num in LOCALES:
        return LOCALES[code_or_num]
    for _, v in LOCALES.items():
        if v[1].lower() == code_or_num.lower():
            return v
    _warn(f"Unknown locale '{code_or_num}' — defaulting to en_US")
    return LOCALES["1"]


def _template_names() -> dict[str, Path]:
    """Saved templates by the name the user gave them."""
    names = {}
    for path in _list_templates():
        data = _load_template(path)
        if data:
            names[str(data.get("name") or path.stem)] = path
    return names


def cli_templates(args: argparse.Namespace) -> bool:
    """--list-templates and --delete-template; True when one was handled."""
    names = _template_names()
    if args.delete_template:
        if args.delete_template not in names:
            sys.exit(f"Error: no template named '{args.delete_template}'")
        names[args.delete_template].unlink()
        print(f"Deleted template '{args.delete_template}'")
        return True
    if args.list_templates:
        for name, path in names.items():
            data = _load_template(path)
            print(f"  {name:<24} {data.get('locale', 'en_US'):<8} "
                  f"{len(data['fields'])} fields: {', '.join(data['fields'])}")
        if not names:
            print("  No templates saved.")
        return True
    return False


def _use_template(args: argparse.Namespace) -> None:
    """Take locale and fields from --template unless given on the command line."""
    names = _template_names()
    if args.template not in names:
        sys.exit(f"Error: no template named '{args.template}'  (see --list-templates)")
    data = _load_template(names[args.template])
    args.locale = args.locale or data.get("locale")
    if not args.fields and not args.profile:
        args.fields = ",".join(k for k in data["fields"] if k in FIELD_MAP)


def _use_output(args: argparse.Namespace) -> None:
    """Check --output and take the format from a file name when --fmt is absent."""
    path = Path(args.output).expanduser()
    known = {name.lower() for name, _ in FMT_MAP.values()} - {"all"}
    if args.output == "-":
        args.fmt = args.fmt or "json"
        if args.fmt == "all":
            sys.exit("Error: --output - writes one format, not all")
        return
    is_file = bool(path.suffix) and not path.is_dir()
    if is_file and not args.fmt:
        args.fmt = path.suffix[1:].lower().replace("yml", "yaml").replace("htm", "html").replace("htmll", "html")
        if args.fmt not in known:
            sys.exit(f"Error: cannot tell the format of '{args.output}'; add --fmt")
    if is_file and args.fmt == "all":
        sys.exit("Error: --fmt all needs a folder as --output")
    OUTPUT["path"] = path


def cli_main(args: argparse.Namespace) -> None:
    """Generate and export. With --output - only the data goes to stdout."""
    if args.output != "-":
        _cli_generate(args)
        return
    with tempfile.TemporaryDirectory() as folder:
        real, sys.stdout = sys.stdout, sys.stderr
        try:
            _cli_generate(args, Path(folder))
        finally:
            sys.stdout = real
        for path in Path(folder).iterdir():
            sys.stdout.write(path.read_text(encoding="utf-8-sig"))


def _cli_generate(args: argparse.Namespace, folder: Optional[Path] = None) -> None:
    if not deps_compat.HAVE_FAKER:
        sys.exit("Error: faker not installed.  Run: pip install faker")

    if args.no_color:
        C.disable()

    if args.template:
        _use_template(args)
    if args.output:
        _use_output(args)
    if folder:
        OUTPUT["path"] = folder
    args.locale  = args.locale or "en_US"
    args.profile = args.profile or "basic"
    loc_name, loc_code = _cli_locale(args.locale)
    chosen  = _cli_profile(args.profile, args.fields)
    if args.save_template:
        path = _save_template(args.save_template, chosen, loc_code, _profile_name(chosen))
        _ok(f"Template saved → {path}")
    fake    = _pick_fake(loc_code, args.seed)
    _announce_seed()
    ts      = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    count   = args.bulk if args.bulk and not args.quick else 1
    fmt     = args.fmt or "json"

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
        identities = _gen_batch(
            fake, chosen, count,
            lambda i, n: _progress(i, n, t_start) if i % step == 0 or i == n else None)
        elapsed = time.time() - t_start
        print()
        _ok(f"{count:,} identities in {elapsed:.2f}s  "
            f"({count/elapsed:.0f}/s)")

    saved = _export(identities, loc_name, ts, fmt)

    # Log to history
    try:
        conn = _init_db()
        sid  = _db_log_session(conn, loc_name, _profile_name(chosen),
                               count, fmt)
        if args.quick or not args.bulk:
            _db_log_identities(conn, sid, identities)
        conn.close()
    except Exception as exc:
        _logger().warning("History DB write failed: %s", exc)

    if not saved:
        sys.exit(1)


