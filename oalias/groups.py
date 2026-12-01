from __future__ import annotations


# ═══════════════════════════════════════════════════════════════════════
#  FIELD GROUP BROWSER
# ═══════════════════════════════════════════════════════════════════════

FIELD_GROUPS: dict[str, list[str]] = {
    "Personal":     ["name","first_name","last_name","gender","dob","age",
                     "nationality","language","timezone","marital","religion",
                     "politics","education","hobbies","bio"],
    "Physical":     ["blood","height","weight","eye_color","hair_color"],
    "Contact":      ["email","email2","phone","phone2"],
    "Address":      ["address","street","city","state","country","postcode"],
    "Professional": ["job","company","dept","employee_id","annual_income"],
    "Online":       ["username","password","pin","security_q","domain","url",
                     "ip4","ip6","mac","ua","uuid","sha_uid","md5_uid","totp",
                     "api_key","jwt","ssh_key","aws_key","social_media","onion"],
    "Financial":    ["cc_num","cc_exp","cc_cvv","cc_type","iban",
                     "crypto_btc","crypto_eth","credit_score"],
    "Documents":    ["ssn","passport","license"],
    "Device/Tech":  ["imei","iccid","vehicle_plate","vehicle_vin","pgp","docker_image"],
}


