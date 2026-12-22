from __future__ import annotations

from typing import Optional
from typing import TYPE_CHECKING as _TYPE_CHECKING

from .datadir import _logger
from .helpers import _age_from_dob, _gender
from .fields import FIELD_MAP

if _TYPE_CHECKING:
    from faker import Faker

# ═══════════════════════════════════════════════════════════════════════
#  IDENTITY GENERATOR
# ═══════════════════════════════════════════════════════════════════════

def _person_names(fake: "Faker", gender: Optional[str]) -> dict[str, str]:
    """One person: first, last, and full name agree."""
    first = ""
    try:
        if gender == "Male":
            first = fake.first_name_male()
        elif gender == "Female":
            first = fake.first_name_female()
    except Exception:
        first = ""
    if not first:
        first = fake.first_name()
    last = fake.last_name()
    return {
        "first_name": first,
        "last_name": last,
        "name": f"{first} {last}",
    }


def _apply_coherence(result: dict[str, str], fields: list[str]) -> None:
    """Keep age tied to the date of birth, and the full name tied to its parts."""
    if "dob" in fields and "age" in fields:
        dob = result.get("Date of Birth", "")
        result["Age"] = _age_from_dob(dob) if dob and dob != "N/A" else "N/A"
    if all(k in fields for k in ("name", "first_name", "last_name")):
        first = result.get("First Name", "")
        last = result.get("Last Name", "")
        if first and last and first != "N/A" and last != "N/A":
            result["Full Name"] = f"{first} {last}"


def _gen_one(fake: "Faker", fields: list[str]) -> dict[str, str]:
    """Generate one identity dict from a list of field keys."""
    wanted = [key for key in fields if key in FIELD_MAP]
    for key in fields:
        if key not in FIELD_MAP:
            _logger().warning("Unknown field key: %s", key)

    preset: dict[str, str] = {}
    if "gender" in wanted:
        preset["gender"] = _gender(fake)
    if any(key in wanted for key in ("name", "first_name", "last_name")):
        preset.update(_person_names(fake, preset.get("gender")))

    result: dict[str, str] = {}
    for key in wanted:
        _, label, gen, _ = FIELD_MAP[key]
        if key in preset:
            result[label] = preset[key]
            continue
        if key == "age" and "dob" in wanted:
            result[label] = ""
            continue
        try:
            result[label] = str(gen(fake))
        except Exception as exc:
            _logger().debug("Field '%s' generation failed: %s", key, exc)
            result[label] = "N/A"
    _apply_coherence(result, wanted)
    return result


def _gen_batch(fake: "Faker", fields: list[str],
               count: int, callback=None) -> list[dict]:
    """Generate multiple identities with optional progress callback."""
    result = []
    for i in range(1, count + 1):
        result.append(_gen_one(fake, fields))
        if callback:
            callback(i, count)
    return result


