import os, glob, re

target_dir = '/home/rajan/Projects/snap-pi-hole.wiki'
md_files = glob.glob(os.path.join(target_dir, '*.md'))

# Pattern 1: Colon outside the bold
# Example: * **Web server**: Serves the dashboard
# Match: ^(\s*[-*]\s+\*\*(?:(?!\*\*).)+\*\*)\s*:\s*(.*)$
pattern_out = re.compile(r'^(\s*[-*]\s+\*\*(?:(?!\*\*).)+\*\*)\s*:\s*(.*)$')

# Pattern 2: Colon inside the bold
# Example: * **Web server:** Serves the dashboard
# Match: ^(\s*[-*]\s+\*\*(?:(?!\*\*).)+):\*\*\s*(.*)$
pattern_in = re.compile(r'^(\s*[-*]\s+\*\*(?:(?!\*\*).)+):\*\*\s*(.*)$')

for fpath in md_files:
    with open(fpath, 'r') as f:
        lines = f.readlines()
    
    modified = False
    
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # Check pattern 1
        match1 = pattern_out.match(line)
        if match1:
            prefix = match1.group(1)
            rest = match1.group(2).strip()
            # The user might have manually left a colon in Home.md? Wait, this only matches if the rest is on the same line.
            # But the user also did manual changes. Let's not worry about multi-line manual changes for now, we'll fix what's requested.
            if rest:
                lines[i] = f"{prefix}\n\n   {rest}\n"
                modified = True
            
        # Check pattern 2
        match2 = pattern_in.match(line)
        if match2:
            prefix = match2.group(1) + "**"
            rest = match2.group(2).strip()
            if rest:
                lines[i] = f"{prefix}\n\n   {rest}\n"
                modified = True
            
        i += 1
            
    if modified:
        with open(fpath, 'w') as f:
            f.writelines(lines)
        print(f"Modified {os.path.basename(fpath)}")
