from __future__ import annotations

from typing import Any, Optional

from .palette import C
from .helpers import (
    _age,
    _annual_income,
    _api_key,
    _aws_key,
    _credit_score,
    _crypto_wallet,
    _docker_image,
    _education,
    _eth_wallet,
    _gender,
    _hobbies,
    _imei,
    _jwt_token,
    _language,
    _marital_status,
    _md5_uid,
    _nationality,
    _onion_address,
    _pgp_fingerprint,
    _pin,
    _political_view,
    _religion,
    _security_question,
    _sha256_uid,
    _sim_iccid,
    _social_media,
    _ssh_pub_key,
    _timezone,
    _totp_secret,
    _uuid4,
    _vehicle_plate,
    _vehicle_vin,
)

# ═══════════════════════════════════════════════════════════════════════
#  FIELD DEFINITIONS  (60 fields)
# ═══════════════════════════════════════════════════════════════════════

ALL_FIELDS: list[tuple[str, str, Any, Optional[str]]] = [
    # ── Personal ──────────────────────────────────────────────────────
    ("name",         "Full Name",           lambda f: f.name(),                         C.WHITE + C.BOLD),
    ("first_name",   "First Name",          lambda f: f.first_name(),                   C.WHITE),
    ("last_name",    "Last Name",           lambda f: f.last_name(),                    C.WHITE),
    ("gender",       "Gender",              _gender,                                    None),
    ("dob",          "Date of Birth",       lambda f: f.date_of_birth(
                                                minimum_age=18,
                                                maximum_age=80).strftime("%Y-%m-%d"),   None),
    ("age",          "Age",                 _age,                                       None),
    ("nationality",  "Nationality",         _nationality,                               None),
    ("language",     "Native Language",     _language,                                  None),
    ("timezone",     "Timezone",            _timezone,                                  C.DIM),
    ("marital",      "Marital Status",      _marital_status,                            None),
    ("religion",     "Religion",            _religion,                                  C.DIM),
    ("politics",     "Political View",      _political_view,                            C.DIM),
    ("education",    "Education",           _education,                                 None),
    ("hobbies",      "Hobbies",             _hobbies,                                   C.DIM),
    ("bio",          "Short Bio",           lambda f: f.sentence(nb_words=14),          C.DIM),
    # ── Physical ──────────────────────────────────────────────────────
    ("blood",        "Blood Type",          lambda f: f.random_element(
                                                ["A+","A-","B+","B-",
                                                 "AB+","AB-","O+","O-"]),               None),
    ("height",       "Height",              lambda f: f"{f.random_int(150, 200)} cm",   None),
    ("weight",       "Weight",              lambda f: f"{f.random_int(45, 120)} kg",    None),
    ("eye_color",    "Eye Color",           lambda f: f.random_element(
                                                ["Brown","Blue","Green",
                                                 "Hazel","Gray","Amber"]),              None),
    ("hair_color",   "Hair Color",          lambda f: f.random_element(
                                                ["Black","Brown","Blonde",
                                                 "Red","Gray","White"]),                None),
    # ── Contact ───────────────────────────────────────────────────────
    ("email",        "Email (Personal)",    lambda f: f.email(),                        C.CYAN),
    ("email2",       "Email (Company)",     lambda f: f.company_email(),                C.CYAN),
    ("phone",        "Phone Number",        lambda f: f.phone_number(),                 None),
    ("phone2",       "Mobile Number",       lambda f: f.phone_number(),                 None),
    # ── Address ───────────────────────────────────────────────────────
    ("address",      "Full Address",        lambda f: f.address().replace("\n", ", "),  None),
    ("street",       "Street Address",      lambda f: f.street_address(),               None),
    ("city",         "City",                lambda f: f.city(),                         None),
    ("state",        "State / Region",      lambda f: f.state()
                                                if hasattr(f, "state") else f.city(),  None),
    ("country",      "Country",             lambda f: f.country(),                      None),
    ("postcode",     "Post Code",           lambda f: f.postcode(),                     None),
    # ── Professional ──────────────────────────────────────────────────
    ("job",          "Job Title",           lambda f: f.job(),                          None),
    ("company",      "Company",             lambda f: f.company(),                      None),
    ("dept",         "Department",          lambda f: f.random_element(
                                                ["IT","HR","Finance","Sales","Legal",
                                                 "Marketing","Operations","R&D",
                                                 "Product","Customer Success",
                                                 "Security","DevOps","Compliance"]),   None),
    ("employee_id",  "Employee ID",         lambda f: f.bothify(text="EMP-#####"),      C.DIM),
    ("annual_income","Annual Income",        _annual_income,                             C.ORANGE),
    # ── Online ────────────────────────────────────────────────────────
    ("username",     "Username",            lambda f: f.user_name(),                    C.LIME),
    ("password",     "Password",            lambda f: f.password(
                                                length=20, special_chars=True),        C.RED),
    ("pin",          "PIN",                 _pin,                                       C.RED),
    ("security_q",   "Security Q & A",      _security_question,                         C.DIM),
    ("domain",       "Domain",              lambda f: f.domain_name(),                  None),
    ("url",          "Website URL",         lambda f: f.url(),                          C.BLUE),
    ("ip4",          "IPv4 Address",        lambda f: f.ipv4_public(),                  C.BLUE),
    ("ip6",          "IPv6 Address",        lambda f: f.ipv6(),                         C.BLUE),
    ("mac",          "MAC Address",         lambda f: f.mac_address(),                  C.BLUE),
    ("ua",           "User-Agent",          lambda f: f.user_agent(),                   C.DIM),
    ("uuid",         "UUID",                _uuid4,                                     C.DIM),
    ("sha_uid",      "SHA-256 UID",         _sha256_uid,                                C.DIM),
    ("md5_uid",      "MD5 UID",             _md5_uid,                                   C.DIM),
    ("totp",         "TOTP Secret",         _totp_secret,                               C.PINK),
    ("api_key",      "API Key",             _api_key,                                   C.PINK),
    ("jwt",          "JWT Token",           _jwt_token,                                 C.DIM),
    ("ssh_key",      "SSH Pub Key",         _ssh_pub_key,                               C.DIM),
    ("aws_key",      "AWS Access Key",      _aws_key,                                   C.PINK),
    ("social_media", "Social Media",        _social_media,                              C.CYAN),
    ("onion",        "Onion Address",       _onion_address,                             C.PURPLE),
    # ── Financial ─────────────────────────────────────────────────────
    ("cc_num",       "Credit Card #",       lambda f: f.credit_card_number(),           C.ORANGE),
    ("cc_exp",       "CC Expiry",           lambda f: f.credit_card_expire(),           C.ORANGE),
    ("cc_cvv",       "CC CVV",              lambda f: f.credit_card_security_code(),    C.ORANGE),
    ("cc_type",      "CC Type",             lambda f: f.credit_card_provider(),         None),
    ("iban",         "IBAN",                lambda f: f.iban(),                         C.ORANGE),
    ("crypto_btc",   "BTC Wallet",          _crypto_wallet,                             C.ORANGE),
    ("crypto_eth",   "ETH Wallet",          _eth_wallet,                                C.ORANGE),
    ("credit_score", "Credit Score",        _credit_score,                              C.ORANGE),
    # ── Identity Documents ────────────────────────────────────────────
    ("ssn",          "SSN / NIN",           lambda f: f.ssn(),                          C.ORANGE),
    ("passport",     "Passport No",         lambda f: f.bothify(text="??#######").upper(), C.ORANGE),
    ("license",      "Driver License",      lambda f: f.bothify(text="?#-######-?").upper(), C.ORANGE),
    # ── Device / Tech ─────────────────────────────────────────────────
    ("imei",         "IMEI",                _imei,                                      C.DIM),
    ("iccid",        "SIM ICCID",           _sim_iccid,                                 C.DIM),
    ("vehicle_plate","Vehicle Plate",       _vehicle_plate,                             None),
    ("vehicle_vin",  "Vehicle VIN",         _vehicle_vin,                               None),
    ("pgp",          "PGP Fingerprint",     _pgp_fingerprint,                           C.TEAL),
    ("docker_image", "Docker Image",        _docker_image,                              C.TEAL),
]

FIELD_MAP: dict[str, tuple] = {f[0]: f for f in ALL_FIELDS}

_LABEL_COLOUR: dict[str, str] = {
    f[1]: f[3] for f in ALL_FIELDS if f[3]
}


