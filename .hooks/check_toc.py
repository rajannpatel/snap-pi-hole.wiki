#!/usr/bin/env python3
import sys
import re
import os

def check_file(filepath):
    # Only check markdown files
    if not filepath.endswith('.md'):
        return True

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return False
    
    filename = os.path.basename(filepath)
    if filename == '_Sidebar.md':
        return True
    
    # Check if the page starts with an H1 header
    lines = content.splitlines()
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith('#') and not stripped.startswith('##'):
            print(f"\n[FAIL] {filepath}")
            print(f"  - Page begins with an H1 header: '{stripped}'. Pages must not start with an H1 header.")
            return False
        break  # Only check the first non-empty line
    
    # Extract TOC entries
    # The TOC entries look like: - **[Title](#anchor)**
    # Search inside the <details> block with TABLE OF CONTENTS
    toc_match = re.search(r'<summary>.*?TABLE OF CONTENTS.*?</summary>(.*?)</details>', content, re.DOTALL | re.IGNORECASE)
    if not toc_match:
        print(f"\n[FAIL] {filepath}")
        print("  - Table of Contents (TOC) is missing. All documentation pages must contain a Table of Contents block.")
        return False
        
    toc_text = toc_match.group(1)
    toc_entries = []
    for match in re.finditer(r'\[(.*?)\]\(#(.*?)\)', toc_text):
        toc_entries.append((match.group(1).strip(), match.group(2).strip()))
    
    # Extract headers that have an anchor
    headers = {}
    for match in re.finditer(r'<a name="(.*?)"></a>\s*#+\s*(.*?)(?=\n|$)', content):
        headers[match.group(1).strip()] = match.group(2).strip()
        
    errors = []
    for title, anchor in toc_entries:
        if title.isupper() and len(title) > 3:
            errors.append(f"TOC title is ALL UPPERCASE: '{title}'")
            
        if anchor not in headers:
            errors.append(f"TOC anchor '{anchor}' not found in page headers")
        elif headers[anchor] != title:
            errors.append(f"TOC title mismatch!\n    TOC    : '{title}'\n    Header : '{headers[anchor]}'")
            
    if errors:
        print(f"\n[FAIL] {filepath}")
        for e in errors:
            print(f"  - {e}")
        return False
    return True

if __name__ == "__main__":
    success = True
    for arg in sys.argv[1:]:
        if not check_file(arg):
            success = False
    sys.exit(0 if success else 1)
