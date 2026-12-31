from __future__ import annotations

import random
import time
from datetime import datetime

from . import deps_compat
from .datadir import _logger
from .palette import (
    C,
    SEP,
    _err,
    _hit,
    _info,
    _ok,
    _section,
    _tip,
    _warn,
    color,
    pause,
)
from .constants import MAX_BULK
from .locales import LOCALES
from .fields import ALL_FIELDS, FIELD_MAP, _LABEL_COLOUR
from .profiles import PROFILES, _profile_name
from .groups import FIELD_GROUPS
from .history import _db_log_identities, _db_log_session, _init_db
from .banner import show_banner
from .inputs import _ask, _ask_int, _ask_yes_no
from .generator import (
    _CARD_KEYS,
    _apply_coherence,
    _gen_batch,
    _gen_one,
    _payment_card,
    _person_names,
)
from .display import _print_identity
from .progress import _progress
from .save import _export, _fmt_menu, _fmt_name, _stamp
from .templates import _save_template, _template_path
from .pickers import _announce_seed, _ask_seed, _pick_fake, _pick_locale, _pick_profile

# ═══════════════════════════════════════════════════════════════════════
#  ACTION 1 — GENERATE IDENTITIES
# ═══════════════════════════════════════════════════════════════════════

def action_generate() -> None:
    show_banner()
    print(color("  ┌─ GENERATE IDENTITIES", C.YELLOW + C.BOLD))
    print()

    if not deps_compat.HAVE_FAKER:
        _err("faker not installed.  Run:  pip install faker")
        pause(); return

    loc_name, loc_code = _pick_locale()
    count              = _ask_int("Number of identities", 5, 1, 500)
    chosen             = _pick_profile()
    fake               = _pick_fake(loc_code, _ask_seed())
    _announce_seed()
    ts                 = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print()
    _info(f"Generating {color(str(count), C.WHITE)} "
          f"{color(loc_name, C.CYAN)} identities …")
    print()

    identities = _gen_batch(fake, chosen, count)
    for i, ident in enumerate(identities, 1):
        _print_identity(ident, i, count)

    print()
    print(SEP)
    _ok(f"Generated {color(str(count), C.WHITE)} identities  ·  "
        f"{color(loc_name, C.DIM)}")

    # ── Optional: save as template ──
    if _ask_yes_no("Save this configuration as a template?", "n"):
        tpl_name = _ask("Template name", f"template_{_stamp()}")
        if (not _template_path(tpl_name).exists()
                or _ask_yes_no("A template with this name exists. Replace it?", "n")):
            path = _save_template(
                tpl_name, chosen, loc_code,
                _profile_name(chosen)
            )
            _ok(f"Template saved → {color(path, C.LIME)}")

    # ── Export ──
    _fmt_menu()
    print(color("  [Enter]  Skip export", C.DIM))
    fc = _ask("Export format", "").strip()

    if fc and _export(identities, loc_name, ts, fc):
        # Log to history
        try:
            conn = _init_db()
            sid  = _db_log_session(conn, loc_name,
                                   _profile_name(chosen), count, _fmt_name(fc))
            _db_log_identities(conn, sid, identities)
            conn.close()
        except Exception as exc:
            _logger().warning("History DB write failed: %s", exc)

    print(SEP)
    pause()


# ═══════════════════════════════════════════════════════════════════════
#  ACTION 2 — QUICK SINGLE IDENTITY
# ═══════════════════════════════════════════════════════════════════════

def action_quick() -> None:
    show_banner()
    print(color("  ┌─ QUICK IDENTITY", C.YELLOW + C.BOLD))
    print()
    _info("One full identity — no questions asked.")
    print()

    if not deps_compat.HAVE_FAKER:
        _err("pip install faker"); pause(); return

    loc_name, loc_code = _pick_locale()
    fake   = _pick_fake(loc_code)
    _announce_seed()
    chosen = PROFILES["2"][1]
    ident  = _gen_one(fake, chosen)
    ts     = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    _print_identity(ident, 1, 1)
    print(SEP)

    if _ask_yes_no("Save to file?", "y"):
        _fmt_menu()
        fc = _ask("Format", "2")
        _export([ident], loc_name, ts, fc)

    print(SEP)
    pause()


# ═══════════════════════════════════════════════════════════════════════
#  ACTION 3 — BULK EXPORT  (silent, progress bar)
# ═══════════════════════════════════════════════════════════════════════

def action_bulk() -> None:
    show_banner()
    print(color("  ┌─ BULK EXPORT", C.YELLOW + C.BOLD))
    print()
    _info(f"Generate a large dataset silently and export to file.  "
          f"(max {MAX_BULK:,})")
    print()

    if not deps_compat.HAVE_FAKER:
        _err("pip install faker"); pause(); return

    loc_name, loc_code = _pick_locale()
    count              = _ask_int(f"Count (max {MAX_BULK:,})", 1000,
                                  1, MAX_BULK)
    chosen             = _pick_profile()

    _fmt_menu()
    fc = _ask("Export format", "3")

    print()
    _info(f"Generating {color(str(count), C.WHITE)} identities …")
    print()

    fake        = _pick_fake(loc_code, _ask_seed())
    _announce_seed()
    ts          = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    t_start     = time.time()
    step        = max(1, count // 200)
    identities  = _gen_batch(
        fake, chosen, count,
        lambda i, n: _progress(i, n, t_start) if i % step == 0 or i == n else None)

    elapsed = time.time() - t_start
    rate    = count / elapsed if elapsed > 0 else 0
    print()
    print()
    print(SEP)
    _ok(f"{count:,} identities in "
        f"{color(f'{elapsed:.2f}s', C.CYAN)}"
        f"  ·  {color(f'{rate:.0f}/s', C.TEAL)}")

    if _export(identities, loc_name, ts, fc):
        # Log to history
        try:
            conn = _init_db()
            _db_log_session(conn, loc_name, _profile_name(chosen),
                            count, _fmt_name(fc))
            conn.close()
        except Exception as exc:
            _logger().warning("History DB write failed: %s", exc)

    print(SEP)
    pause()


# ═══════════════════════════════════════════════════════════════════════
#  ACTION 4 — FIELD BROWSER
# ═══════════════════════════════════════════════════════════════════════

def action_fields() -> None:
    show_banner()
    print(color("  ┌─ FIELD BROWSER", C.YELLOW + C.BOLD))
    print()
    print(color(
        f"  {len(ALL_FIELDS)} fields  ·  "
        f"{len(LOCALES)} locales  ·  "
        f"{len(PROFILES) - 1} preset profiles  ·  "
        f"{len(FIELD_GROUPS)} groups",
        C.WHITE))

    for grp, keys in FIELD_GROUPS.items():
        _section(grp.upper())
        for key in keys:
            entry = FIELD_MAP.get(key)
            if entry:
                _, label, _, col = entry
                c_col = col or C.WHITE
                print(f"  {color(f'{key:<18}', C.MAGENTA)}"
                      f"{color(label, c_col)}")

    _section("PRESET PROFILES")
    for k, (name, fields) in PROFILES.items():
        if k == "10":
            print(f"  {color('[10]', C.MAGENTA)}"
                  f"  {color(f'{name:<11}', C.WHITE)}"
                  f"  {color('interactive field picker', C.DIM)}")
            continue
        preview = ", ".join(fields[:7]) + \
                  (f"  +{len(fields)-7}" if len(fields) > 7 else "")
        print(f"  {color(f'[{k}] ', C.MAGENTA)}"
              f"  {color(f'{name:<11}', C.WHITE)}"
              f"  {color(preview, C.DIM)}")

    pause()


# ═══════════════════════════════════════════════════════════════════════
#  ACTION 5 — COMPARE IDENTITIES
# ═══════════════════════════════════════════════════════════════════════

def action_compare() -> None:
    show_banner()
    print(color("  ┌─ COMPARE IDENTITIES", C.YELLOW + C.BOLD))
    print()
    _info("Generate 2–6 identities side-by-side for comparison.")
    print()

    if not deps_compat.HAVE_FAKER:
        _err("pip install faker"); pause(); return

    loc_name, loc_code = _pick_locale()
    n      = _ask_int("How many identities to compare (2-6)", 3, 2, 6)
    chosen = _pick_profile()
    fake   = _pick_fake(loc_code, _ask_seed())
    _announce_seed()

    identities = [_gen_one(fake, chosen) for _ in range(n)]
    if not identities:
        pause(); return

    labels = list(identities[0].keys())
    COL_W  = max(18, 72 // (n + 1))

    print()
    header = color(f"  {'Field':<26}", C.YELLOW + C.BOLD)
    for idx in range(n):
        header += color(f"  {'ID #' + str(idx+1):<{COL_W}}", C.MAGENTA + C.BOLD)
    print(header)
    print(color("  " + "─" * (26 + n * (COL_W + 2)), C.DIM))

    for lbl in labels:
        row = color(f"  {lbl:<26}", C.DIM)
        for ident in identities:
            val = ident.get(lbl, "")
            col = _LABEL_COLOUR.get(lbl, C.WHITE)
            row += color(f"  {str(val)[:COL_W-1]:<{COL_W}}", col)
        print(row)

    print()
    print(SEP)

    # Export option
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if _ask_yes_no("Export comparison table to file?", "n"):
        _fmt_menu()
        fc = _ask("Format", "3")
        _export(identities, loc_name, ts, fc)

    pause()


# ═══════════════════════════════════════════════════════════════════════
#  ACTION 6 — IDENTITY INSPECTOR  (validate/score a profile)
# ═══════════════════════════════════════════════════════════════════════

def action_inspector() -> None:
    """Generate one identity and provide a completeness score."""
    show_banner()
    print(color("  ┌─ IDENTITY INSPECTOR", C.YELLOW + C.BOLD))
    print()
    _info("Generate an identity and score its completeness.")
    print()

    if not deps_compat.HAVE_FAKER:
        _err("pip install faker"); pause(); return

    loc_name, loc_code = _pick_locale()
    chosen = _pick_profile()
    fake   = _pick_fake(loc_code, _ask_seed())
    _announce_seed()
    ident  = _gen_one(fake, chosen)

    _print_identity(ident, 1, 1)

    # ── Scoring ──
    print()
    _section("INSPECTION REPORT")

    total   = len(chosen)
    filled  = sum(1 for v in ident.values() if v and v != "N/A")
    na_cnt  = sum(1 for v in ident.values() if v == "N/A")
    score   = int((filled / total) * 100) if total else 0

    _hit("Fields Requested",  total,   C.WHITE)
    _hit("Fields Generated",  filled,  C.LIME)
    _hit("Failures (N/A)",    na_cnt,  C.RED if na_cnt else C.DIM)
    _hit("Completeness",      f"{score}%", C.GOLD if score == 100 else C.ORANGE)

    # ── Colour bar ──
    bar_n = score // 2
    bar   = (color("█" * bar_n, C.LIME) +
             color("░" * (50 - bar_n), C.DIM))
    print(f"\n  [{bar}] {color(str(score) + '%', C.GOLD)}")

    if na_cnt:
        print()
        _warn(f"{na_cnt} field(s) failed — may not be supported by '{loc_name}' locale.")

    print()
    _tip("Tip: some fields (state, SSN) are locale-specific.")
    print(SEP)
    pause()


# ═══════════════════════════════════════════════════════════════════════
#  ACTION 7 — DIFF / MUTATE  (generate variants of an identity)
# ═══════════════════════════════════════════════════════════════════════

def action_mutate() -> None:
    """Generate a base identity and N mutations of it."""
    show_banner()
    print(color("  ┌─ IDENTITY MUTATOR", C.YELLOW + C.BOLD))
    print()
    _info("Generate a base identity, then produce N variants with partial changes.")
    print()

    if not deps_compat.HAVE_FAKER:
        _err("pip install faker"); pause(); return

    loc_name, loc_code = _pick_locale()
    chosen = _pick_profile()
    fake   = _pick_fake(loc_code, _ask_seed())
    _announce_seed()
    base   = _gen_one(fake, chosen)
    n      = _ask_int("Number of mutations", 3, 1, 20)
    pct_s  = _ask("% of fields to mutate per variant (10-80)", "30")
    try:
        pct = max(10, min(80, int(pct_s)))
    except ValueError:
        pct = 30

    print()
    _info(f"Base identity:")
    _print_identity(base, 0, n + 1)

    mutable = list(chosen)
    if "dob" in chosen and "age" in chosen:
        mutable = [key for key in mutable if key != "age"]
    if all(key in chosen for key in ("name", "first_name", "last_name")):
        mutable = [key for key in mutable if key != "name"]
    if not mutable:
        mutable = list(chosen)

    mutations: list[dict] = []
    for m in range(1, n + 1):
        variant = dict(base)
        k_mutate = max(1, int(len(mutable) * pct / 100))
        keys_to_change = random.sample(mutable, k=min(k_mutate, len(mutable)))
        for key in keys_to_change:
            entry = FIELD_MAP.get(key)
            if entry:
                _, label, gen, _ = entry
                try:
                    variant[label] = str(gen(fake))
                except Exception:
                    pass
        linked: dict[str, str] = {}
        name_keys = ("name", "first_name", "last_name")
        if any(key in keys_to_change for key in ("gender",) + name_keys):
            linked.update(_person_names(fake, variant.get("Gender")))
            if not {"gender", "name", "first_name"} & set(keys_to_change):
                del linked["first_name"]    # only the family name changes
        if any(key in keys_to_change for key in _CARD_KEYS):
            linked.update(_payment_card(fake))
        for key, value in linked.items():
            if key in chosen:
                variant[FIELD_MAP[key][1]] = value
        _apply_coherence(fake, variant, chosen)
        mutations.append(variant)
        _print_identity(variant, m, n)

    print(SEP)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if _ask_yes_no("Export all variants to file?", "n"):
        _fmt_menu()
        fc = _ask("Format", "3")
        _export([base] + mutations, loc_name, ts, fc)

    pause()


