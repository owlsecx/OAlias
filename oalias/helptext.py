from __future__ import annotations

from .palette import C, WIDTH, color, pause
from .constants import MAX_BULK, TOOL, VERSION
from .locales import LOCALES
from .fields import ALL_FIELDS
from .profiles import PROFILES
from .banner import show_banner

# ═══════════════════════════════════════════════════════════════════════
#  HELP
# ═══════════════════════════════════════════════════════════════════════

def show_help() -> None:
    show_banner()
    nf   = len(ALL_FIELDS)
    nloc = len(LOCALES)
    npro = len(PROFILES) - 1

    print(color(f"""
  ╔{'═'*WIDTH}╗
  ║{f' {TOOL} {VERSION}  —  HELP & REFERENCE':^{WIDTH}}║
  ╠{'═'*WIDTH}╣
  ║                                                                        ║
  ║  ┌─ PURPOSE                                                            ║
  ║  │  Generate realistic fake identities for authorised pen-testing,     ║
  ║  │  red team ops, security awareness training, and QA data seeding.    ║
  ║                                                                        ║
  ║  ┌─ MODULES                                                            ║
  ║  │  1  Generate        locale + profile + seed + count + export        ║
  ║  │  2  Quick           one full identity instantly                     ║
  ║  │  3  Bulk Export     up to {MAX_BULK:,} identities silently             ║
  ║  │  4  Field Browser   list all {nf} fields in groups                    ║
  ║  │  5  Compare         side-by-side identity table (up to 6)           ║
  ║  │  6  Inspector       completeness + realism score                    ║
  ║  │  7  Mutator         base identity + N variants                      ║
  ║  │  8  Templates       save / load custom field configurations         ║
  ║  │  9  History         last 20 sessions from SQLite log                ║
  ║  │  S  Statistics      aggregate stats from history DB                 ║
  ║                                                                        ║
  ║  ┌─ PROFILES  ({npro} presets + Custom)                                   ║
  ║  │  Basic    · Full     · Online    · Corporate  · Financial           ║
  ║  │  Document · RedTeam  · Physical  · Social     · Custom              ║
  ║                                                                        ║
  ║  ┌─ LOCALES  ({nloc} supported)                                           ║
  ║  │  en_US en_GB ar_EG ar_SA fr_FR de_DE es_ES es_MX it_IT             ║
  ║  │  ja_JP zh_CN ru_RU pt_BR nl_NL tr_TR pl_PL ko_KR sv_SE no_NO hi_IN ║
  ║                                                                        ║
  ║  ┌─ EXPORT FORMATS                                                     ║
  ║  │  TXT   human-readable report                                        ║
  ║  │  JSON  structured data                                              ║
  ║  │  CSV   spreadsheet-compatible (UTF-8 BOM)                           ║
  ║  │  XML   machine-readable tree                                        ║
  ║  │  YAML  human/machine-friendly (requires pyyaml)                    ║
  ║  │  SQL   INSERT statements for SQLite / PostgreSQL / MySQL            ║
  ║                                                                        ║
  ║  ┌─ CLI USAGE                                                          ║
  ║  │  python OAlias.py --quick --locale en_US --seed 42                  ║
  ║  │  python OAlias.py --bulk 500 --locale fr_FR --fmt csv               ║
  ║  │  python OAlias.py --bulk 1000 --profile redteam --fmt json          ║
  ║  │  python OAlias.py --fields name,email,dob,age --seed 7              ║
  ║  │  python OAlias.py --no-color --bulk 200 --fmt sql                   ║
  ║                                                                        ║
  ║  ┌─ SEED LOCK                                                          ║
  ║  │  The same seed, locale, and fields rebuild the same identities.    ║
  ║  │  Age is computed from the date of birth and today's date.          ║
  ║                                                                        ║
  ║  ┌─ REQUIREMENTS                                                       ║
  ║  │  pip install faker                                                  ║
  ║  │  pip install pyyaml   (optional, YAML export)                       ║
  ║                                                                        ║
  ║  ┌─ OUTPUT  →  ~/.local/share/oalias/reports/                          ║
  ║  ┌─ HISTORY →  ~/.local/share/oalias/history.db                        ║
  ║  ┌─ LOGS    →  ~/.local/share/oalias/logs/oalias.log                   ║
  ╚{'═'*WIDTH}╝
""", C.CYAN))
    pause()


