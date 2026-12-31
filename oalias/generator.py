from __future__ import annotations

from typing import Optional
from typing import TYPE_CHECKING as _TYPE_CHECKING

from .datadir import _logger
from .helpers import _age_from_dob, _gender
from .fields import FIELD_MAP
from .palette import _warn

if _TYPE_CHECKING:
    from faker import Faker

# ═══════════════════════════════════════════════════════════════════════
#  IDENTITY GENERATOR
# ═══════════════════════════════════════════════════════════════════════

def _full_name(fake: "Faker", first: str, last: str) -> str:
    """Join the parts in the order the locale uses."""
    lang = str(fake.locales[0])[:2]
    if lang in ("zh", "ko"):
        return f"{last}{first}"
    if lang == "ja":
        return f"{last} {first}"
    return f"{first} {last}"


def _person_names(fake: "Faker", gender: Optional[str]) -> dict[str, str]:
    """One person: first, last, and full name agree, also in grammatical gender."""
    if gender not in ("Male", "Female"):
        gender = fake.random_element(["Male", "Female"])
    suffix = gender.lower()

    def part(kind: str) -> str:
        gendered = getattr(fake, f"{kind}_name_{suffix}", None)
        return (gendered() if gendered else "") or getattr(fake, f"{kind}_name")()

    first, last = part("first"), part("last")
    return {
        "first_name": first,
        "last_name": last,
        "name": _full_name(fake, first, last),
    }


_CARD_KEYS = ("cc_num", "cc_exp", "cc_cvv", "cc_type")


def _payment_card(fake: "Faker") -> dict[str, str]:
    """One card: number, type and security code belong together."""
    # some locales only know their own card types
    known = next(list(p.credit_card_types) for p in fake.get_providers()
                 if hasattr(p, "credit_card_types"))
    kinds = [k for k in ("visa", "mastercard", "amex") if k in known]
    kind  = fake.random_element(kinds or known)
    return {
        "cc_num":  fake.credit_card_number(card_type=kind),
        "cc_type": fake.credit_card_provider(card_type=kind),
        "cc_cvv":  fake.credit_card_security_code(card_type=kind),
        "cc_exp":  fake.credit_card_expire(),
    }


def _apply_coherence(fake: "Faker", result: dict[str, str],
                     fields: list[str]) -> None:
    """Keep age tied to the date of birth, and the full name tied to its parts."""
    if "dob" in fields and "age" in fields:
        dob = result.get("Date of Birth", "")
        result["Age"] = _age_from_dob(dob) if dob and dob != "N/A" else "N/A"
    if all(k in fields for k in ("name", "first_name", "last_name")):
        first = result.get("First Name", "")
        last = result.get("Last Name", "")
        if first and last and first != "N/A" and last != "N/A":
            result["Full Name"] = _full_name(fake, first, last)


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
    if any(key in wanted for key in _CARD_KEYS):
        preset.update(_payment_card(fake))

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
    _apply_coherence(fake, result, wanted)
    return result


# Fields that belong to one person only, so a data set must not repeat them
UNIQUE_FIELDS = (
    "username", "email", "email2", "phone", "ssn", "passport", "license",
    "employee_id", "cc_num", "iban", "uuid", "imei", "iccid", "mac",
)


class UniqueValues:
    """Redraws personal identifiers that already occur in the data set."""

    def __init__(self, fake: "Faker", fields: list[str]):
        self.fake  = fake
        self.keys  = [k for k in UNIQUE_FIELDS if k in fields and k in FIELD_MAP]
        self.seen: dict[str, set] = {k: set() for k in self.keys}
        self.repeated: dict[str, int] = {}

    def _redraw(self, key: str, value: str) -> str:
        for _ in range(50):
            new = (_payment_card(self.fake)["cc_num"] if key == "cc_num"
                   else str(FIELD_MAP[key][2](self.fake)))
            if new not in self.seen[key]:
                return new
        if key in ("username", "email", "email2"):
            # The locale has run out of names: number them
            name, at, domain = value.partition("@")
            n = 2
            while f"{name}{n}{at}{domain}" in self.seen[key]:
                n += 1
            return f"{name}{n}{at}{domain}"
        return value

    def apply(self, identity: dict[str, str]) -> dict[str, str]:
        for key in self.keys:
            label = FIELD_MAP[key][1]
            value = identity.get(label, "N/A")
            if value == "N/A":
                continue
            if value in self.seen[key]:
                if key == "cc_num" and "cc_type" in self.wanted(identity):
                    card = self._new_card()
                    for part, text in card.items():
                        if FIELD_MAP[part][1] in identity:
                            identity[FIELD_MAP[part][1]] = text
                    value = card["cc_num"]
                else:
                    value = identity[label] = self._redraw(key, value)
            if value in self.seen[key]:
                self.repeated[label] = self.repeated.get(label, 0) + 1
            self.seen[key].add(value)
        return identity

    def wanted(self, identity: dict[str, str]) -> list[str]:
        return [k for k in _CARD_KEYS if FIELD_MAP[k][1] in identity]

    def _new_card(self) -> dict[str, str]:
        """A whole new card: number, type and code must keep fitting together."""
        card = _payment_card(self.fake)
        for _ in range(50):
            if card["cc_num"] not in self.seen["cc_num"]:
                break
            card = _payment_card(self.fake)
        return card


def _gen_batch(fake: "Faker", fields: list[str],
               count: int, callback=None) -> list[dict]:
    """Generate multiple identities with optional progress callback."""
    result = []
    unique = UniqueValues(fake, fields)
    for i in range(1, count + 1):
        result.append(unique.apply(_gen_one(fake, fields)))
        if callback:
            callback(i, count)
    for label, n in unique.repeated.items():
        _warn(f"{label}: {n} value(s) repeat — this locale has no more variety.")
    return result


