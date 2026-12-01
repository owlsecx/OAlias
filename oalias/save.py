from __future__ import annotations

import csv
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Any

from . import deps_compat
from . import constants
from .datadir import _ensure_dir, _logger
from .palette import C, WIDTH, _err, _ok, _warn, color
from .constants import DEV, SITE, TOOL, VERSION

# ═══════════════════════════════════════════════════════════════════════
#  SAVE FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════

def _stamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _save_txt(identities: list[dict],
              locale_name: str, ts: str) -> str:
    out   = _ensure_dir() / f"oalias_{_stamp()}.txt"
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
    out  = _ensure_dir() / f"oalias_{_stamp()}.json"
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
    out    = _ensure_dir() / f"oalias_{_stamp()}.csv"
    fields = list(identities[0].keys())
    with open(out, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(identities)
    return str(out)


def _save_xml(identities: list[dict],
              locale_name: str, ts: str) -> str:
    out  = _ensure_dir() / f"oalias_{_stamp()}.xml"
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
    tree.write(str(out), encoding="unicode", xml_declaration=False)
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
    out  = _ensure_dir() / f"oalias_{_stamp()}.yaml"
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
    out     = _ensure_dir() / f"oalias_{_stamp()}.sql"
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


# ── Format dispatcher ────────────────────────────────────────────────

FMT_MAP: dict[str, tuple[str, Any]] = {
    "1": ("TXT",  _save_txt),
    "2": ("JSON", _save_json),
    "3": ("CSV",  _save_csv),
    "4": ("XML",  _save_xml),
    "5": ("YAML", _save_yaml),
    "6": ("SQL",  _save_sql),
    "7": ("ALL",  None),
}


def _export(identities: list[dict],
            locale_name: str, ts: str,
            fmt: str) -> None:
    """Dispatch export by format code."""
    saved: list[tuple[str, str]] = []
    fmt_str = fmt.strip().lower()

    # Normalise string format names
    str_map = {"txt":"1","json":"2","csv":"3",
               "xml":"4","yaml":"5","sql":"6","all":"7"}
    fmt = str_map.get(fmt_str, fmt_str)

    def _do(code: str, label: str, fn: Any) -> None:
        if fmt not in (code, "7"):
            return
        try:
            if fn == _save_csv:
                path = fn(identities, ts)
            elif fn in (_save_txt, _save_json, _save_xml,
                        _save_yaml, _save_sql):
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

    for label, path in saved:
        _ok(f"{label}  →  {color(path, C.LIME)}")


def _fmt_menu() -> None:
    print()
    parts = [
        ("[1]","TXT"), ("[2]","JSON"), ("[3]","CSV"),
        ("[4]","XML"), ("[5]","YAML"), ("[6]","SQL"), ("[7]","ALL"),
    ]
    line = "  "
    for k, n in parts:
        line += color(k, C.GREEN) + " " + color(n, C.WHITE) + "  "
    print(line)


