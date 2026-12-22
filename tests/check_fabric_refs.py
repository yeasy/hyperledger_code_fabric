"""Check source references against the Fabric release named on each page.

Usage: python3 tests/check_fabric_refs.py --fabric /path/to/fabric [page.md ...]

Only pages that name an exact release, such as "Fabric v3.1.5", are checked.
The Fabric checkout must contain that tag. Its working tree is not touched.
The check covers names, not behavior: read the code before updating a page.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERSION = re.compile(r"^> (?:源码版本：|Source version: )Fabric (v\d+\.\d+\.\d+)$", re.M)
FILE_REF = re.compile(r"([\w./-]+\.go)(?:#([\w.]+)(?:\(\))?)?")
CALL_REF = re.compile(r"([A-Za-z_][\w.]*)\(\)")
PATH_REF = re.compile(r"([\w.-]+)(?:/[\w.-]+)+")


def git(fabric, *args):
    return subprocess.run(["git", "-C", str(fabric), *args], capture_output=True, text=True)


def declaration(symbol):
    """Return a pattern for the declaration of a function, method or type."""
    receiver, _, name = symbol.rpartition(".")
    if receiver:
        return rf"^func \(([A-Za-z0-9_]+ )?\*?{receiver}\) {name}\("
    return rf"^(func (\([^)]*\) )?{name}\(|type {name} )"


def check_page(text, fabric):
    """Return (release, number of references, errors), or None if no release is named."""
    match = VERSION.search(text)
    if not match:
        return None
    tag = match[1]
    if git(fabric, "rev-parse", "--verify", "--quiet", f"refs/tags/{tag}").returncode:
        return tag, 0, [f"tag {tag} is missing from {fabric}"]

    errors = []
    prose = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
    refs = list(dict.fromkeys(re.findall(r"`([^`\n]+)`", prose)))
    top_level = git(fabric, "ls-tree", "--name-only", tag).stdout.split("\n")
    checked = 0
    for ref in refs:
        if file_ref := FILE_REF.fullmatch(ref):
            path, symbol = file_ref.groups()
            paths = [path]
            if git(fabric, "cat-file", "-e", f"{tag}:{path}").returncode:
                errors.append(f"{ref}: no such file in {tag}")
                checked += 1
                continue
        elif call_ref := CALL_REF.fullmatch(ref):
            symbol = call_ref[1]
            paths = ["*.go", ":!vendor", ":!*_test.go"]
        elif (path_ref := PATH_REF.fullmatch(ref)) and path_ref[1] in top_level:
            checked += 1
            if git(fabric, "cat-file", "-e", f"{tag}:{ref}").returncode:
                errors.append(f"{ref}: no such path in {tag}")
            continue
        else:
            continue
        checked += 1
        if symbol:
            found = git(fabric, "grep", "-qE", declaration(symbol), tag, "--", *paths)
            if found.returncode > 1:
                errors.append(f"{ref}: {found.stderr.strip()}")
            elif found.returncode:
                errors.append(f"{ref}: not declared in {tag}")
    if not checked:
        errors.append("no source references found")
    return tag, checked, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fabric", required=True, type=Path, help="path to a Fabric git checkout")
    parser.add_argument("pages", nargs="*", type=Path, help="pages to check (default: all)")
    args = parser.parse_args()

    failed = pages = 0
    for page in args.pages or sorted(ROOT.rglob("*.md")):
        result = check_page(page.read_text(encoding="utf-8"), args.fabric)
        if result is None:
            if args.pages:
                print(f"SKIP {page}: names no exact Fabric release")
            continue
        tag, checked, errors = result
        pages += 1
        failed += bool(errors)
        name = page.resolve().relative_to(ROOT) if page.resolve().is_relative_to(ROOT) else page
        print(f"{'FAIL' if errors else 'OK'} {name}: {checked} references, {tag}")
        for error in errors:
            print(f"  {error}")
    if not pages:
        print("No page names an exact Fabric release.")
    return 1 if failed or not pages else 0


if __name__ == "__main__":
    sys.exit(main())
