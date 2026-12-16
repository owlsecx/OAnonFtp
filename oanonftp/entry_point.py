from __future__ import annotations

import argparse
import sys

from .config import APP_NAME, VERSION
from .ftp_core import parse_port, run_check
from .gui import OAnonFtpApp

# ═══════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="OAnonFtp",
        description=f"{APP_NAME} {VERSION} — authorised anonymous FTP audit",
    )
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {VERSION}")
    parser.add_argument("--check", metavar="HOST", help="Audit one host and save an access card")
    parser.add_argument("--port", default="21", help="FTP port (default 21)")
    args = parser.parse_args(argv)
    if args.check:
        try:
            port = parse_port(args.port)
        except ValueError:
            print("Port must be a number from 1 to 65535.", file=sys.stderr)
            return 1
        return run_check(args.check, port)
    app = OAnonFtpApp()
    app.mainloop()
    return 0
