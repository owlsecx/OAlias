from __future__ import annotations

import base64
import random
import uuid
from typing import Optional

# ═══════════════════════════════════════════════════════════════════════
#  IDENTITY CONSTANTS
# ═══════════════════════════════════════════════════════════════════════

TOOL    = "OAlias"
VERSION = "v2.1.1"
DEV     = "khaled.s.haddad"
SITE    = "owlsec.org"
YEAR    = "2026"
MAX_BULK = 50_000

# Active replay lock. None until a Faker instance is prepared.
ACTIVE_SEED: Optional[int] = None
_rng = random.Random()


def _token_hex(nbytes: int) -> str:
    """Seeded stand-in for secrets.token_hex."""
    return _rng.getrandbits(nbytes * 8).to_bytes(nbytes, "big").hex()


def _token_urlsafe(nbytes: int) -> str:
    """Seeded stand-in for secrets.token_urlsafe."""
    raw = _rng.getrandbits(nbytes * 8).to_bytes(nbytes, "big")
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _seeded_uuid() -> str:
    """RFC 4122 UUID4 drawn from the locked RNG."""
    n = _rng.getrandbits(128)
    n &= ~(0xF << 76)
    n |= 0x4 << 76
    n &= ~(0x3 << 62)
    n |= 0x2 << 62
    return str(uuid.UUID(int=n))


