import os
import re

def search():
    wiki_dir = "/home/rajan/Projects/snap-pi-hole.wiki"
    patterns = [
        re.compile(r'LTS', re.IGNORECASE),
        re.compile(r'Server', re.IGNORECASE),
    ]
    for filename in os.listdir(wiki_dir):
        if filename.endswith(".md"):
            filepath = os.path.join(wiki_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    if any(p.search(line) for p in patterns):
                        # print if both LTS and Server are in the line (in some form)
                        # or if we want to see lines matching either/both
                        if 'lts' in line.lower() or 'server' in line.lower():
                            print(f"{filename}:{line_num}: {line.strip()}")

if __name__ == "__main__":
    search()
