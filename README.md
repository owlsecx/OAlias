<h1 align="center">🦉 OAlias</h1>

<p align="center"><b>Reproducible Fake-Identity Generator</b><br/>
20 locales · Preset profiles · Seeded replay · TXT/JSON/CSV/XML/YAML/SQL export</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Category-ORecon-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Python-3.9%2B-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000"/>
  <img src="https://img.shields.io/badge/Version-2.0.0-0a0a0a?style=flat-square&labelColor=b30000"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OAlias/releases/tag/v2.0.0"><b>⬇️ Download v2.0.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED TESTING AND TEST DATA ONLY** — Generate identities only for
> security testing, awareness training and QA you are authorised to run. Using
> fabricated identities for fraud or identity theft is illegal.

---

> ⚠️ **AUTHORISED USE ONLY** — Use only on systems and data you own or have
> explicit written permission to assess. Unauthorised use is illegal.

## 📌 Overview

> 🔓 **OAlias is fully open source.** The complete source code is published in
> this repository under the GNU GPL-3.0. Nothing is hidden: read it, build it, audit it.

OAlias generates realistic but entirely fake identities for authorised
penetration testing, security-awareness training, red-team exercises and QA
test-data seeding. It builds on [Faker](https://github.com/joke2k/faker) and
adds a menu-driven workflow: pick a locale and a field profile, generate one or
thousands of identities, and export them as TXT, JSON, CSV, XML, YAML or SQL.
A seed lock makes any run reproducible — the same seed, locale and fields
rebuild the exact same identities.

---

## 💭 Why I built this

I needed believable test data — names, addresses, documents, online handles —
for assessments and lab environments, and I wanted it to be *reproducible* so a
teammate could regenerate the exact same dataset from a seed. Raw Faker calls
scattered across scripts did not cut it, so I wrapped it in one tool with
profiles, bulk export, a history log and a replay seed. That is OAlias.

— Khaled.s.Haddad

---

## ✨ Features

- **Interactive TUI** with a generate / export / inspect workflow
- **20 locales** — generate identities localised per region
- **72 fields** across names, contact, address, documents, finance, online and crypto
- **9 preset profiles** (basic, full, online, corporate, financial, document, redteam, physical, social) plus custom field selection
- **Seeded replay** — the same seed + locale + fields reproduce the same identities (only the age follows today's date)
- **Bulk export** of up to 50,000 identities with a live progress bar
- **Export** as TXT, JSON, CSV, XML, YAML, SQL or a self-contained HTML page — to any
  file or folder, or straight to a pipe with `--output -`
- **No repeats** — user names, emails, phone numbers, card and document numbers are unique
  inside one data set
- **Compare** several identities side by side
- **Inspector** — completeness scoring for a profile
- **Mutator** — generate variants of a base identity
- **Templates** — save and reload generation configurations, in the menu and on the command line
- **History** of past sessions (SQLite)
- **Statistics** across generated data
- Hash helpers and non-interactive CLI flags for scripting

---

## ⚙️ Requirements

- **Linux**
- [Faker](https://github.com/joke2k/faker) — `pip install faker` (required for generation)
- Optional: [PyYAML](https://pyyaml.org/) — `pip install pyyaml` (YAML export)
- From source: Python 3.9+

---

## 📥 Install / Download

**Prebuilt Linux x86-64 binary** — download `OAlias` from the
[v2.0.0 release](https://github.com/owlsecx/OAlias/releases/tag/v2.0.0):

```bash
chmod +x OAlias
./OAlias --version
```

**From source:**

```bash
git clone https://github.com/owlsecx/OAlias.git
cd OAlias
pip install .          # installs the `OAlias` command (pulls in faker)
# or run it without installing:
pip install faker
python3 -m oalias
```

---

## 🚀 Usage

OAlias is menu-driven — launch it and work from the menu:

```
[1]  Generate        locale · profile · seed · export
[2]  Quick Identity  one full identity instantly
[3]  Bulk Export     up to 50,000 identities to file
[4]  Field Browser   fields & profiles
[5]  Compare         side-by-side identity table
[6]  Inspector       completeness scoring
[7]  Mutator         base identity + variants
[8]  Templates       save / load configurations
[9]  History         session log (SQLite)
[O]  Output Folder   where exports are saved
[S]  Statistics      [H]  Help      [X]  Exit
```

Command-line flags (non-interactive):

```bash
OAlias --quick --locale en_US --seed 42
OAlias --bulk 1000 --locale fr_FR --fmt csv
OAlias --bulk 500  --profile redteam --fmt json --seed 7
OAlias --fields name,email,dob,age --locale de_DE --fmt txt
OAlias --bulk 500 --output ./data/users.csv          # format from the file name
OAlias --bulk 20 --profile online --save-template web-users
OAlias --bulk 100 --template web-users --output - | jq .identities
OAlias --list-templates
OAlias --list-fields          # all available field keys
OAlias --list-locales         # all supported locales
OAlias --version
OAlias --help
```

---

## 🗂️ Project layout

```
oalias/
  cli.py          entry point & interactive/CLI dispatch
  parser.py       argument parser
  clirun.py       non-interactive CLI runner
  menu.py         main menu
  actions.py      menu actions (generate, quick, bulk, browse, compare, inspect, mutate)
  generator.py    identity generator
  pickers.py      locale/profile pickers & seed control
  save.py         export formats (txt/json/csv/xml/yaml/sql/html)
  htmlkit.py      HTML page parts
  templates.py    template system
  history.py      SQLite history database
  stats.py        statistics engine
  fields.py       field definitions
  profiles.py     preset profiles
  groups.py       field-group browser
  locales.py      locale table
  helpers.py      field value generators
  banner.py       banner
  helptext.py     help system
  display.py      identity display
  progress.py     progress bar
  inputs.py       input helpers
  palette.py      terminal colours
  datadir.py      data dir & logging
  constants.py    tool constants & seed state
  signals.py      signal handling
  deps_compat.py  optional-dependency shim (faker, pyyaml)
```

---

## 🔍 Transparency

OAlias is fully open source: the complete code is in this repository, so you
can read exactly what it does. **No telemetry, no analytics, no licence
check-in.** All generated data is fabricated locally. Verify it yourself:

```bash
python3 -m oalias --list-fields
```

Release signing, GPL compliance and vulnerability reporting:
[**TRUST.md**](https://github.com/owlsecx/owl-os/blob/main/TRUST.md)

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OAlias/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
