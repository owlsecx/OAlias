from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from .datadir import _template_dir
from .palette import C, _info, _section, _tip, _warn, color, pause
from .locales import LOCALES
from .fields import FIELD_MAP
from .banner import show_banner
from .inputs import _ask, _ask_int
from .generator import _gen_batch
from .display import _print_identity
from .save import _export, _fmt_menu
from .pickers import _announce_seed, _ask_seed, _pick_fake

# ═══════════════════════════════════════════════════════════════════════
#  TEMPLATE SYSTEM
# ═══════════════════════════════════════════════════════════════════════

def _list_templates() -> list[Path]:
    return sorted(_template_dir().glob("*.json"))


def _template_path(name: str) -> Path:
    return _template_dir() / (re.sub(r"[^\w\-]", "_", name) + ".json")


def _save_template(name: str, fields: list[str],
                   locale_code: str, profile_name: str) -> str:
    out  = _template_path(name)
    data = {
        "name":    name,
        "locale":  locale_code,
        "profile": profile_name,
        "fields":  fields,
        "saved":   datetime.now().isoformat(),
    }
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return str(out)


def _load_template(path: Path) -> Optional[dict]:
    """Template content, or None when the file is damaged."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    fields = data.get("fields")
    if not isinstance(fields, list) or not any(k in FIELD_MAP for k in fields):
        return None
    return data


def action_templates() -> None:
    show_banner()
    _section("TEMPLATE MANAGER")

    templates = _list_templates()
    if not templates:
        _warn("No templates saved yet.")
        _tip("Create a template via Generate → save as template.")
        pause(); return

    for i, t in enumerate(templates, 1):
        data = _load_template(t)
        if data is None:
            _warn(f"[{i}]  {t.name} is damaged and cannot be loaded.")
            continue
        n_fields = len(data.get("fields", []))
        print(
            color(f"  [{i}]", C.MAGENTA) +
            color(f"  {data.get('name','?'):<24}", C.WHITE) +
            color(f"  locale:{data.get('locale','?'):<10}", C.CYAN) +
            color(f"  {n_fields} fields", C.DIM)
        )

    print()
    raw = _ask("Load template number (or Enter to skip)", "")
    if not raw:
        pause(); return

    try:
        idx = int(raw) - 1
        if idx < 0:
            raise IndexError
        t   = templates[idx]
    except (ValueError, IndexError):
        _warn("Invalid selection."); pause(); return

    data = _load_template(t)
    if data is None:
        _warn("This template is damaged."); pause(); return
    _info(f"Template loaded: {data.get('name','?')}")

    loc_code  = data.get("locale", "en_US")
    fields    = data.get("fields", ["name","email","phone"])
    names     = {code: name for name, code in LOCALES.values()}
    if loc_code not in names:
        _warn(f"Unknown locale '{loc_code}' in template — using en_US")
        loc_code = "en_US"
    loc_name  = names[loc_code]

    fake  = _pick_fake(loc_code, _ask_seed())
    _announce_seed()
    count = _ask_int("Number of identities", 5, 1, 500)
    ts    = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    identities = _gen_batch(fake, fields, count)
    for i, ident in enumerate(identities, 1):
        _print_identity(ident, i, count)

    _fmt_menu()
    fc = _ask("Export format", "").strip()
    if fc:
        _export(identities, loc_name, ts, fc)

    pause()


