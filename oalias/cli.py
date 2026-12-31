from __future__ import annotations

import signal
import sys

from .datadir import _logger
from .palette import C
from .constants import MAX_BULK
from .locales import LOCALES
from .fields import ALL_FIELDS
from .menu import main_menu
from .clirun import cli_main, cli_templates
from .signals import _sigint_handler
from .parser import build_parser

# ═══════════════════════════════════════════════════════════════════════

def main() -> None:
    signal.signal(signal.SIGINT, _sigint_handler)

    parser = build_parser()

    if len(sys.argv) == 1:
        # Interactive mode
        try:
            _logger().info("Interactive session started.")
            main_menu()
        except KeyboardInterrupt:
            _sigint_handler(None, None)
    else:
        args = parser.parse_args()

        if args.no_color:
            C.disable()

        # ── Informational flags ──
        if args.list_fields:
            for key, label, _, _ in ALL_FIELDS:
                print(f"  {key:<22} {label}")
            sys.exit(0)

        if args.list_locales:
            for num, (name, code) in LOCALES.items():
                print(f"  {num:>3}  {code:<18} {name}")
            sys.exit(0)

        if cli_templates(args):
            sys.exit(0)

        if args.bulk is not None and args.bulk < 1:
            parser.error("--bulk must be at least 1")
        if args.bulk is not None and args.bulk > MAX_BULK:
            parser.error(f"--bulk maximum is {MAX_BULK:,}")

        try:
            _logger().info("CLI session started: %s", vars(args))
            cli_main(args)
        except KeyboardInterrupt:
            _sigint_handler(None, None)

