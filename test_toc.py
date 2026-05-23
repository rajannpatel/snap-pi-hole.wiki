import glob, re

for f in glob.glob('*.md'):
    with open(f, 'r') as file:
        content = file.read()
    
    # Extract TOC entries: - **[Title](#anchor)**
    toc_entries = []
    for match in re.finditer(r'- \*\*\[(.*?)\]\(#(.*?)\)\*\*', content):
        toc_entries.append((match.group(1).strip(), match.group(2).strip()))
    
    # Extract Headers: <a name="anchor"></a>\n## Title
    headers = {}
    for match in re.finditer(r'<a name="(.*?)"></a>\s*#+\s*(.*?)(?=\n|$)', content):
        headers[match.group(1).strip()] = match.group(2).strip()
    
    if not toc_entries:
        continue
        
    for title, anchor in toc_entries:
        if anchor not in headers:
            print(f'{f}: TOC anchor "{anchor}" not found in page headers!')
        elif headers[anchor] != title:
            print(f'{f}: Mismatch!\n  TOC Title: "{title}"\n  Header   : "{headers[anchor]}"')
