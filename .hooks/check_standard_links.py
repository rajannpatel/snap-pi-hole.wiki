#!/usr/bin/env python3
import re
import sys

wiki_link_re = re.compile(r"\[\[[^\]]+\]\]")


def check_file(filepath):
    if not filepath.endswith(".md"):
        return True

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return False

    violations = []
    for line_number, line in enumerate(lines, start=1):
        if wiki_link_re.search(line):
            violations.append((line_number, line.strip()))

    if violations:
        print(f"\n[FAIL] {filepath} has wiki-style links.")
        print("  Use standard Markdown links: [label](./Page-name)")
        for line_number, line in violations:
            print(f"  - line {line_number}: {line}")
        return False

    return True


if __name__ == "__main__":
    success = True
    for arg in sys.argv[1:]:
        if not check_file(arg):
            success = False
    sys.exit(0 if success else 1)
