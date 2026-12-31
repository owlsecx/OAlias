from __future__ import annotations

import random
import secrets
from datetime import date, datetime, timedelta
from typing import Optional
from typing import TYPE_CHECKING as _TYPE_CHECKING

from . import deps_compat
from . import constants
from .palette import C, _info, _section, _warn, color
from .constants import REPLAY_YEAR, _rng
from .helpers import _luhn_digit
from .locales import LOCALES
from .fields import ALL_FIELDS, FIELD_MAP
from .profiles import PROFILES
from .inputs import _ask

if _TYPE_CHECKING:
    from faker import Faker

# ═══════════════════════════════════════════════════════════════════════
#  LOCALE / PROFILE PICKERS  (shared)
# ═══════════════════════════════════════════════════════════════════════

def _pick_locale() -> tuple[str, str]:
    _section("SELECT LOCALE")
    # Display in 2-column grid
    items = list(LOCALES.items())
    mid   = (len(items) + 1) // 2
    for i in range(mid):
        left  = items[i]
        right = items[i + mid] if i + mid < len(items) else None
        l_str = (color(f"  {left[0]:>3}", C.DIM) +
                 color(f"  {left[1][0]:<22}", C.WHITE) +
                 color(f"{left[1][1]:<12}", C.DIM))
        if right:
            r_str = (color(f"  {right[0]:>3}", C.DIM) +
                     color(f"  {right[1][0]:<22}", C.WHITE) +
                     color(f"{right[1][1]}", C.DIM))
        else:
            r_str = ""
        print(l_str + r_str)
    print()
    lc = _ask("Locale number or code", "1")
    # Accept code or number
    for k, v in LOCALES.items():
        if lc == k or lc.lower() == v[1].lower():
            return v
    return LOCALES["1"]


def _pick_profile() -> list[str]:
    _section("DATA PROFILE")
    for k, (name, fields) in PROFILES.items():
        n = str(len(fields)) if fields else "interactive"
        print(f"  {color(f'[{k:>2}]', C.MAGENTA)}"
              f"  {color(f'{name:<11}', C.WHITE)}"
              f"  {color(n + ' fields', C.DIM)}")
    print()
    pc = _ask("Profile", "1")

    if pc == "10":
        # Custom field picker
        _section("AVAILABLE FIELDS")
        for i, (key, label, _, col) in enumerate(ALL_FIELDS, 1):
            c = col or C.WHITE
            print(f"  {color(f'{i:<4}', C.DIM)}"
                  f"{color(f'{key:<16}', C.MAGENTA)}"
                  f"{color(label, c)}")
        print()
        raw = _ask(
            "Field keys comma-separated  (e.g. name,email,phone,ip4)",
            "name,email,phone,address"
        )
        chosen = [f.strip() for f in raw.split(",")
                  if f.strip() in FIELD_MAP]
        return chosen if chosen else ["name", "email", "phone"]

    _, chosen = PROFILES.get(pc, PROFILES["1"])
    return list(chosen)   # return a copy


def _ask_seed() -> Optional[int]:
    """Blank keeps a fresh seed. Any integer locks the next run."""
    raw = _ask("Seed lock (blank = random)", "")
    if not raw:
        return None
    try:
        return int(raw)
    except ValueError:
        _warn("Seed must be an integer — picking a random seed.")
        return None


def _announce_seed() -> None:
    _info(
        f"Seed lock {color(str(constants.ACTIVE_SEED), C.GOLD)}"
        f"  ·  replay with {color('--seed ' + str(constants.ACTIVE_SEED), C.WHITE)}"
    )


def _replay_provider(loc_code: str) -> type:
    """Faker provider that makes a seed give the same result on any day.

    Faker counts its dates back from today, so the same seed would give another
    birth date tomorrow. These ranges are counted from REPLAY_YEAR instead."""
    from faker.providers import BaseProvider

    class ReplayProvider(BaseProvider):
        def date_of_birth(self, tzinfo=None, minimum_age=0, maximum_age=115):
            start = date(REPLAY_YEAR - maximum_age, 1, 1)
            end   = date(REPLAY_YEAR - minimum_age, 1, 1)
            return start + timedelta(
                days=self.generator.random.randint(0, (end - start).days))

        def date_time(self, tzinfo=None, end_datetime=None):
            start = datetime(1970, 1, 1, tzinfo=tzinfo)
            span  = datetime(REPLAY_YEAR, 1, 1, tzinfo=tzinfo) - start
            return start + timedelta(
                seconds=self.generator.random.randint(0, int(span.total_seconds()) - 1))

        def year(self):
            return str(self.date_time().year)

        def credit_card_expire(self, start="now", end="+10y", date_format="%m/%y"):
            rnd = self.generator.random
            return date(REPLAY_YEAR + rnd.randint(2, 9),
                        rnd.randint(1, 12), 1).strftime(date_format)

    if loc_code == "sv_SE":
        def ssn(self, *_args, **_kwargs):
            born   = self.date_of_birth(minimum_age=18, maximum_age=90)
            digits = f"{born:%y%m%d}{self.generator.random.randint(1, 999):03d}"
            return f"{digits[:6]}-{digits[6:]}{_luhn_digit(digits)}"
        ReplayProvider.ssn = ssn
    elif loc_code == "no_NO":
        from faker.providers.ssn.no_NO import Provider as Norwegian

        def ssn(self, *_args, **_kwargs):
            born = self.date_of_birth(minimum_age=18, maximum_age=90)
            return Norwegian(self.generator).ssn(dob=f"{born:%Y%m%d}")
        ReplayProvider.ssn = ssn
    elif loc_code == "it_IT":
        # Faker keeps these cities in an order that changes on every start
        from faker.providers.address.it_IT import Provider as Italian
        cities = sorted(Italian.cities)
        ReplayProvider.city = lambda self: self.random_element(cities)
    return ReplayProvider


def _pick_fake(loc_code: str, seed: Optional[int] = None) -> "Faker":
    """Build one Faker and lock every RNG this tool draws from."""
    if seed is None:
        seed = secrets.randbelow(2 ** 32)
    constants.ACTIVE_SEED = int(seed)
    fake = deps_compat.Faker(loc_code)
    if hasattr(fake, "seed_instance"):
        fake.seed_instance(constants.ACTIVE_SEED)
    else:
        deps_compat.Faker.seed(constants.ACTIVE_SEED)
        fake = deps_compat.Faker(loc_code)
    fake.add_provider(_replay_provider(loc_code))
    _rng.seed(constants.ACTIVE_SEED)
    random.seed(constants.ACTIVE_SEED)
    return fake


