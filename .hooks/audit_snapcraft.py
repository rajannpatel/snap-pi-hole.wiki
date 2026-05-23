#!/usr/bin/env python3
import sys
import re

# Regex to find markdown links to snapcraft.io followed by dangling .io
# Group 1: link text, Group 2: URL, Group 3: dangling .io
link_re = re.compile(r'(\[snapcraft\]\((https?://[^\)]*?snapcraft\.io[^\)]*?)\))\s*(\.io)', re.IGNORECASE)

def check_file(filepath):
    if not filepath.endswith('.md'):
        return True

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return False

    violations = []
    for match in link_re.finditer(content):
        full_match = match.group(1) + match.group(3)
        url = match.group(2)
        violations.append((full_match, f"[snapcraft.io]({url})"))

    if violations:
        print(f"\n[FAIL] {filepath} has invalid snapcraft links:")
        for original, suggestion in violations:
            print(f"  - '{original}' should be '{suggestion}'")
        return False
    return True

if __name__ == "__main__":
    success = True
    for arg in sys.argv[1:]:
        if not check_file(arg):
            success = False
    sys.exit(0 if success else 1)
