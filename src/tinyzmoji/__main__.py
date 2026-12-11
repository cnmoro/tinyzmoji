"""Command-line interface for UTF-8 files and standard input."""

import argparse
from pathlib import Path
import sys

from . import repair


def main() -> int:
    parser = argparse.ArgumentParser(description="Repair reversible UTF-8 mojibake.")
    parser.add_argument("file", nargs="?", type=Path, help="UTF-8 file (default: stdin)")
    args = parser.parse_args()
    try:
        data = sys.stdin.buffer.read() if args.file is None else args.file.read_bytes()
        result = repair(data.decode("utf-8")).encode("utf-8")
    except (OSError, UnicodeError) as error:
        parser.exit(1, f"tinyzmoji: {error}\n")
    sys.stdout.buffer.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
