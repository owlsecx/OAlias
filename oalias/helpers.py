from __future__ import annotations

import hashlib
import random
from typing import TYPE_CHECKING as _TYPE_CHECKING
from datetime import datetime

from .constants import _rng, _seeded_uuid, _token_hex, _token_urlsafe

if _TYPE_CHECKING:
    from faker import Faker

# ═══════════════════════════════════════════════════════════════════════
#  HELPER GENERATORS
# ═══════════════════════════════════════════════════════════════════════

def _gender(f: "Faker") -> str:
    return f.random_element(["Male", "Female", "Non-binary"])


def _age(f: "Faker") -> str:
    return str(f.random_int(18, 80))


def _age_from_dob(dob: str) -> str:
    """Whole years between a YYYY-MM-DD date and today."""
    try:
        born = datetime.strptime(dob, "%Y-%m-%d").date()
    except ValueError:
        return "N/A"
    today = datetime.now().date()
    years = today.year - born.year - (
        (today.month, today.day) < (born.month, born.day)
    )
    return str(max(years, 0))


def _pick(alphabet: str, length: int) -> str:
    return "".join(_rng.choice(alphabet) for _ in range(length))


def _luhn_digit(digits: str) -> str:
    """Check digit used by IMEI, ICCID and Swedish identity numbers."""
    total = 0
    for i, ch in enumerate(reversed(digits)):
        d = int(ch) * (2 if i % 2 == 0 else 1)
        total += d - 9 if d > 9 else d
    return str((10 - total % 10) % 10)


def _crypto_wallet(f: "Faker") -> str:
    """BTC-style address with the real alphabet (fake, invalid checksum)."""
    prefix = f.random_element(["1", "3", "bc1"])
    if prefix == "bc1":
        return prefix + "q" + _pick("023456789acdefghjklmnpqrstuvwxyz", 38)
    return prefix + _pick(
        "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz", 33)


def _eth_wallet(_f: "Faker") -> str:
    """Ethereum-style address (fake)."""
    return "0x" + _token_hex(20)


def _totp_secret(_f: "Faker") -> str:
    """Base32-like TOTP seed (32 chars)."""
    alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
    return "".join(random.choices(alpha, k=32))


def _uuid4(_f: "Faker") -> str:
    return _seeded_uuid()


def _sha256_uid(f: "Faker") -> str:
    raw = f.email() + f.date_time().isoformat() + _token_hex(8)
    return hashlib.sha256(raw.encode()).hexdigest()


def _md5_uid(f: "Faker") -> str:
    raw = f.user_name() + str(_rng.getrandbits(64))
    return hashlib.md5(raw.encode()).hexdigest()  # noqa: S324 — fake data


def _timezone(f: "Faker") -> str:
    return f.timezone()


def _language(f: "Faker") -> str:
    return f.language_name()


def _pin(_f: "Faker") -> str:
    return str(random.randint(1000, 9999))


def _security_question(f: "Faker") -> str:
    questions = [
        "What was your first pet's name?",
        "What city were you born in?",
        "What is your mother's maiden name?",
        "What was the name of your first school?",
        "What was the make of your first car?",
    ]
    return f.random_element(questions) + " / " + f.word().capitalize()


def _pgp_fingerprint(_f: "Faker") -> str:
    """Fake PGP-style fingerprint."""
    blocks = [_token_hex(2).upper() for _ in range(10)]
    return " ".join(blocks[i] + " " + blocks[i+1] for i in range(0, 10, 2))


def _sim_iccid(_f: "Faker") -> str:
    base = "89" + "".join([str(random.randint(0, 9)) for _ in range(16)])
    return base + _luhn_digit(base)


def _imei(_f: "Faker") -> str:
    base = [random.randint(0, 9) for _ in range(14)]
    total = 0
    for i, d in enumerate(base):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    check = (10 - (total % 10)) % 10
    return "".join(map(str, base)) + str(check)


def _vehicle_plate(f: "Faker") -> str:
    return f.bothify(text="??-####-??").upper()


def _vehicle_vin(f: "Faker") -> str:
    chars = "ABCDEFGHJKLMNPRSTUVWXYZ0123456789"
    return "".join(random.choices(chars, k=17))


def _nationality(f: "Faker") -> str:
    return f.country()


def _education(f: "Faker") -> str:
    degrees = ["High School Diploma", "Associate's Degree", "Bachelor's Degree",
               "Master's Degree", "PhD", "MBA", "Professional Certificate"]
    fields  = ["Computer Science", "Engineering", "Business", "Medicine",
               "Law", "Arts", "Psychology", "Finance", "Biology"]
    return f.random_element(degrees) + " in " + f.random_element(fields)


def _marital_status(f: "Faker") -> str:
    return f.random_element(["Single", "Married", "Divorced",
                              "Widowed", "Separated", "In a Relationship"])


def _religion(f: "Faker") -> str:
    return f.random_element(["Islam", "Christianity", "Judaism", "Buddhism",
                              "Hinduism", "Atheism", "Agnosticism", "Other"])


def _political_view(f: "Faker") -> str:
    return f.random_element(["Liberal", "Conservative", "Moderate",
                              "Progressive", "Libertarian", "Apolitical"])


def _hobbies(f: "Faker") -> str:
    all_h = ["Reading", "Gaming", "Hiking", "Photography", "Cooking",
             "Traveling", "Cycling", "Swimming", "Painting", "Music",
             "Yoga", "Coding", "Gardening", "Chess", "Movies"]
    return ", ".join(random.sample(all_h, k=random.randint(2, 4)))


def _annual_income(f: "Faker") -> str:
    base = random.choice([25, 35, 45, 55, 65, 80, 100, 120, 150, 200])
    return f"${base:,},000"


def _credit_score(_f: "Faker") -> str:
    score = random.randint(300, 850)
    if   score >= 800: band = "Exceptional"
    elif score >= 740: band = "Very Good"
    elif score >= 670: band = "Good"
    elif score >= 580: band = "Fair"
    else:              band = "Poor"
    return f"{score} ({band})"


def _social_media(f: "Faker") -> str:
    platforms = ["Twitter", "Instagram", "LinkedIn", "TikTok",
                 "Facebook", "Reddit", "GitHub", "Discord"]
    chosen = random.sample(platforms, k=random.randint(2, 4))
    return " · ".join(f"@{f.user_name()}" + f"[{p}]" for p in chosen)


def _ssh_pub_key(_f: "Faker") -> str:
    key_data = _token_hex(46)
    return f"ssh-rsa AAAAB3NzaC1yc2E{key_data[:40]}… (truncated)"


def _api_key(_f: "Faker") -> str:
    return "sk-" + _token_urlsafe(32)


def _jwt_token(_f: "Faker") -> str:
    header  = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
    payload = _token_urlsafe(36)
    sig     = _token_urlsafe(28)
    return f"{header}.{payload}.{sig}"


def _docker_image(f: "Faker") -> str:
    tags = ["latest", "stable", "1.0", "2.1", "alpine", "slim"]
    name = f.user_name().replace("_", "-")
    return f"{name}/{f.word()}:{f.random_element(tags)}"


def _aws_key(_f: "Faker") -> str:
    return "AKIA" + _pick("ABCDEFGHIJKLMNOPQRSTUVWXYZ234567", 16)


def _onion_address(_f: "Faker") -> str:
    """Version 3 style: 56 base32 characters ending in 'd'."""
    return _pick("abcdefghijklmnopqrstuvwxyz234567", 55) + "d.onion"


