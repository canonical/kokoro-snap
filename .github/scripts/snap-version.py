#!/usr/bin/env python3
"""Read or SemVer-bump the top-level snap version in snap/snapcraft.yaml."""

import argparse
import re
from pathlib import Path

MANIFEST = Path("snap/snapcraft.yaml")
VERSION_LINE = re.compile(r"^version:\s*['\"]?(\d+\.\d+\.\d+)['\"]?\s*$", re.MULTILINE)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("get", "bump"))
    parser.add_argument("--kind", choices=("patch", "minor", "major"))
    parser.add_argument("--expected", help="require the current version to match before bumping")
    args = parser.parse_args()

    text = MANIFEST.read_text()
    match = VERSION_LINE.search(text)
    if not match:
        parser.error(f"expected one top-level numeric X.Y.Z version in {MANIFEST}")
    current = match.group(1)

    if args.command == "get":
        print(current)
        return

    if not args.expected:
        parser.error("bump requires --expected")
    if not args.kind:
        parser.error("bump requires --kind patch|minor|major")
    if current != args.expected:
        raise SystemExit(f"refusing {args.kind} bump: manifest is {current}, expected {args.expected}")

    major, minor, patch = (int(part) for part in current.split("."))
    if args.kind == "major":
        updated = f"{major + 1}.0.0"
    elif args.kind == "minor":
        updated = f"{major}.{minor + 1}.0"
    else:
        updated = f"{major}.{minor}.{patch + 1}"
    MANIFEST.write_text(text[:match.start(1)] + updated + text[match.end(1):])
    print(updated)


if __name__ == "__main__":
    main()
