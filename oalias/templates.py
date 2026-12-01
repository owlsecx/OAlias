from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

from .datadir import _template_dir
from .palette import C, _info, _section, _tip, _warn, color, pause
from .locales import LOCALES
from .banner import show_banner
from .inputs import _ask, _ask_int
from .generator import _gen_one
from .display import _print_identity
from .save import _export, _fmt_menu
from .pickers import _announce_seed, _ask_seed, _pick_fake

# ═══════════════════════════════════════════════════════════════════════
#  TEMPLATE SYSTEM
# ═══════════════════════════════════════════════════════════════════════

def _list_templates() -> list[Path]:
    return sorted(_template_dir().glob("*.json"))


def _save_template(name: str, fields: list[str],
                   locale_code: str, profile_name: str) -> str:
    safe = re.sub(r"[^a-zA-Z0-9_\-]", "_", name)
    out  = _template_dir() / f"{safe}.json"
    data = {
        "name":    name,
        "locale":  locale_code,
        "profile": profile_name,
        "fields":  fields,
        "saved":   datetime.now().isoformat(),
    }
    out.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return str(out)


def _load_template(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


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
        t   = templates[idx]
    except (ValueError, IndexError):
        _warn("Invalid selection."); pause(); return

    data = _load_template(t)
    _info(f"Template loaded: {data.get('name','?')}")

    loc_code  = data.get("locale", "en_US")
    fields    = data.get("fields", ["name","email","phone"])
    loc_name  = loc_code   # fallback display

    for _, (name, code) in LOCALES.items():
        if code == loc_code:
            loc_name = name
            break

    fake  = _pick_fake(loc_code, _ask_seed())
    _announce_seed()
    count = _ask_int("Number of identities", 5, 1, 500)
    ts    = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    identities: list[dict] = []
    for i in range(1, count + 1):
        ident = _gen_one(fake, fields)
        identities.append(ident)
        _print_identity(ident, i, count)

    _fmt_menu()
    fc = _ask("Export format", "").strip()
    if fc:
        _export(identities, loc_name, ts, fc)

    pause()


