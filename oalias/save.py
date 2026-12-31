from __future__ import annotations

import csv
import html
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any

from . import deps_compat
from . import constants
from .datadir import _ensure_dir, _logger
from .palette import C, WIDTH, _err, _ok, _warn, color
from .constants import DEV, OUTPUT, SITE, TOOL, VERSION
from .htmlkit import html_page, html_search, html_table, html_tiles

# ═══════════════════════════════════════════════════════════════════════
#  SAVE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════

def _stamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _report_path(ext: str) -> Path:
    """New report file. Runs within the same second must not replace each other."""
    target = OUTPUT["path"]
    if target and not target.is_dir() and target.suffix:
        target.parent.mkdir(parents=True, exist_ok=True)
        return target
    if target:
        target.mkdir(parents=True, exist_ok=True)
    base = (target or _ensure_dir()) / f"oalias_{_stamp()}"
    path, n = Path(f"{base}.{ext}"), 2
    while path.exists():
        path, n = Path(f"{base}_{n}.{ext}"), n + 1
    return path


def _save_txt(identities: list[dict],
              locale_name: str, ts: str) -> str:
    out   = _report_path("txt")
    lines = [
        f"{TOOL} {VERSION}  ·  {DEV}  ·  {SITE}",
        "═" * WIDTH,
        f"  Locale    : {locale_name}",
        f"  Seed      : {constants.ACTIVE_SEED}",
        f"  Generated : {ts}",
        f"  Count     : {len(identities)}",
        "═" * WIDTH, "",
    ]
    for i, ident in enumerate(identities, 1):
        lines.append(f"  ── Identity #{i} ──")
        for label, value in ident.items():
            lines.append(f"    {label:<28}: {value}")
        lines.append("")
    lines += ["─" * WIDTH, f"  {TOOL}  ·  {DEV}  ·  {SITE}"]
    out.write_text("\n".join(lines), encoding="utf-8")
    return str(out)


def _save_json(identities: list[dict],
               locale_name: str, ts: str) -> str:
    out  = _report_path("json")
    data = {
        "tool":       TOOL,
        "version":    VERSION,
        "developer":  DEV,
        "website":    SITE,
        "locale":     locale_name,
        "seed":       constants.ACTIVE_SEED,
        "generated":  ts,
        "count":      len(identities),
        "identities": identities,
    }
    out.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )
    return str(out)


def _save_csv(identities: list[dict], ts: str) -> str:
    if not identities:
        return ""
    out    = _report_path("csv")
    fields = list(identities[0].keys())
    with open(out, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(identities)
    return str(out)


def _save_xml(identities: list[dict],
              locale_name: str, ts: str) -> str:
    out  = _report_path("xml")
    root = ET.Element("OAlias", {
        "tool":      TOOL,
        "version":   VERSION,
        "locale":    locale_name,
        "seed":      str(constants.ACTIVE_SEED),
        "generated": ts,
        "count":     str(len(identities)),
    })
    for i, ident in enumerate(identities, 1):
        rec = ET.SubElement(root, "identity", {"id": str(i)})
        for label, value in ident.items():
            key_tag = re.sub(r"[^a-zA-Z0-9_]", "_", label).strip("_")
            el      = ET.SubElement(rec, key_tag)
            el.text = str(value)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    # Prepend proper UTF-8 declaration manually
    xml_str = '<?xml version="1.0" encoding="UTF-8"?>\n' + \
              ET.tostring(root, encoding="unicode")
    out.write_text(xml_str, encoding="utf-8")
    return str(out)


def _save_yaml(identities: list[dict],
               locale_name: str, ts: str) -> str:
    if not deps_compat.HAVE_YAML:
        _warn("PyYAML not installed. Run: pip install pyyaml")
        return ""
    out  = _report_path("yaml")
    data = {
        "tool":       TOOL,
        "version":    VERSION,
        "developer":  DEV,
        "website":    SITE,
        "locale":     locale_name,
        "seed":       constants.ACTIVE_SEED,
        "generated":  ts,
        "count":      len(identities),
        "identities": identities,
    }
    out.write_text(
        deps_compat.yaml.dump(data, allow_unicode=True, sort_keys=False,
                  default_flow_style=False),
        encoding="utf-8"
    )
    return str(out)


def _save_sql(identities: list[dict],
              locale_name: str, ts: str) -> str:
    """Export as INSERT SQL statements."""
    if not identities:
        return ""
    out     = _report_path("sql")
    columns = list(identities[0].keys())
    col_def = ", ".join(f'"{c}" TEXT' for c in columns)

    lines = [
        f"-- {TOOL} {VERSION}  ·  {DEV}  ·  {SITE}",
        f"-- Locale: {locale_name}  |  Seed: {constants.ACTIVE_SEED}  |  Generated: {ts}",
        f"-- Count: {len(identities)}",
        "",
        "CREATE TABLE IF NOT EXISTS oalias_identities (",
        f"  id INTEGER PRIMARY KEY AUTOINCREMENT,",
        f"  {col_def}",
        ");",
        "",
    ]
    for ident in identities:
        vals = ", ".join(
            "'" + str(v).replace("'", "''") + "'"
            for v in ident.values()
        )
        lines.append(
            f"INSERT INTO oalias_identities "
            f"({', '.join(chr(34) + c + chr(34) for c in columns)}) "
            f"VALUES ({vals});"
        )
    lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")
    return str(out)


MAX_HTML = 2_000


def _save_html(identities: list[dict],
               locale_name: str, ts: str) -> str:
    """One self-contained page with a card per identity."""
    if len(identities) > MAX_HTML:
        raise ValueError(f"an HTML page holds up to {MAX_HTML:,} identities; "
                         "use CSV or JSON for more")
    out  = _report_path("html")
    body = html_tiles([
        ("Identities", f"{len(identities):,}", "all of them invented"),
        ("Fields", len(identities[0]) if identities else 0, "per identity"),
        ("Seed", constants.ACTIVE_SEED, "gives the same set again"),
    ]) + "<h2>Identities</h2>" + html_search("Filter by any value…")
    for i, ident in enumerate(identities, 1):
        name = ident.get("Full Name") or next(iter(ident.values()), "")
        body += (f'<details class="find"{" open" if i <= 3 else ""}><summary>#{i} — {html.escape(str(name))}'
                 "</summary>" + html_table(["Field", "Value"], [
                     [k, (html.escape(str(v)), "b")] for k, v in ident.items()]) + "</details>\n")
    out.write_text(html_page(
        TOOL, VERSION, f"{DEV} · {SITE}", "test identities",
        [("Locale", locale_name), ("Generated", ts)], body,
        "invented data for authorised testing"), encoding="utf-8")
    return str(out)


# ── Format dispatcher ────────────────────────────────────────────────

FMT_MAP: dict[str, tuple[str, Any]] = {
    "1": ("TXT",  _save_txt),
    "2": ("JSON", _save_json),
    "3": ("CSV",  _save_csv),
    "4": ("XML",  _save_xml),
    "5": ("YAML", _save_yaml),
    "6": ("SQL",  _save_sql),
    "7": ("ALL",  None),
    "8": ("HTML", _save_html),
}


def _export(identities: list[dict],
            locale_name: str, ts: str,
            fmt: str) -> bool:
    """Dispatch export by format code. True when every requested file was written."""
    saved: list[tuple[str, str]] = []
    fmt_str = fmt.strip().lower()

    # Normalise string format names
    str_map = {name.lower(): code for code, (name, _) in FMT_MAP.items()}
    fmt = str_map.get(fmt_str, fmt_str)
    if fmt not in FMT_MAP:
        _err(f"Unknown export format '{fmt}' — nothing was saved.")
        return False

    def _do(code: str, label: str, fn: Any) -> None:
        if fmt != code and (fmt != "7" or code == "8"):   # ALL = the data formats
            return
        try:
            if fn == _save_csv:
                path = fn(identities, ts)
            elif fn in (_save_txt, _save_json, _save_xml,
                        _save_yaml, _save_sql, _save_html):
                path = fn(identities, locale_name, ts)
            else:
                return
            if path:
                saved.append((label, path))
        except Exception as exc:
            _err(f"Export {label} failed: {exc}")
            _logger().error("Export %s failed: %s", label, exc)

    _do("1", "TXT ", _save_txt)
    _do("2", "JSON", _save_json)
    _do("3", "CSV ", _save_csv)
    _do("4", "XML ", _save_xml)
    _do("5", "YAML", _save_yaml)
    _do("6", "SQL ", _save_sql)
    _do("8", "HTML", _save_html)

    for label, path in saved:
        _ok(f"{label}  →  {color(path, C.LIME)}")
    return len(saved) == (6 if fmt == "7" else 1)


def _fmt_name(code: str) -> str:
    """'2' or 'JSON' -> 'json', as stored in the history."""
    code = code.strip()
    return FMT_MAP.get(code, (code, None))[0].lower()


def _fmt_menu() -> None:
    print()
    parts = [
        ("[1]","TXT"), ("[2]","JSON"), ("[3]","CSV"),
        ("[4]","XML"), ("[5]","YAML"), ("[6]","SQL"), ("[7]","ALL"), ("[8]","HTML"),
    ]
    line = "  "
    for k, n in parts:
        line += color(k, C.GREEN) + " " + color(n, C.WHITE) + "  "
    print(line)


