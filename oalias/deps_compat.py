from __future__ import annotations

try:
    from faker import Faker
    HAVE_FAKER = True
except ImportError:
    HAVE_FAKER = False

try:
    import yaml
    HAVE_YAML = True
except ImportError:
    HAVE_YAML = False
