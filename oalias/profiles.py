from __future__ import annotations

from .fields import ALL_FIELDS

# ═══════════════════════════════════════════════════════════════════════
#  PRESET PROFILES
# ═══════════════════════════════════════════════════════════════════════

PROFILES: dict[str, tuple[str, list[str]]] = {
    "1": ("Basic",       ["name","email","phone","address","dob","age"]),
    "2": ("Full",        [f[0] for f in ALL_FIELDS]),
    "3": ("Online",      ["name","username","email","password","pin",
                          "ip4","mac","ua","uuid","totp","api_key","social_media"]),
    "4": ("Corporate",   ["name","job","company","dept","employee_id",
                          "email2","phone","address","annual_income","education"]),
    "5": ("Financial",   ["name","dob","ssn","cc_num","cc_exp","cc_cvv",
                          "cc_type","iban","crypto_btc","crypto_eth","credit_score"]),
    "6": ("Document",    ["name","dob","nationality","passport","license",
                          "ssn","blood","eye_color","height","weight"]),
    "7": ("RedTeam",     ["name","username","email","password","ip4","ip6",
                          "mac","ua","totp","jwt","api_key","aws_key",
                          "ssh_key","onion","pgp","uuid","sha_uid"]),
    "8": ("Physical",    ["name","gender","dob","age","blood","height",
                          "weight","eye_color","hair_color","marital","nationality"]),
    "9": ("Social",      ["name","gender","dob","age","marital","education",
                          "religion","politics","hobbies","bio",
                          "social_media","email","phone"]),
    "10": ("Custom",     []),
}


def _profile_name(fields: list[str]) -> str:
    """Name of the preset with exactly these fields, else Custom."""
    for name, preset in PROFILES.values():
        if preset and preset == list(fields):
            return name
    return "Custom"


