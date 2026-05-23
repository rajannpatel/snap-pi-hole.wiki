import os
import re

# Defined products and their homepages
PRODUCTS = [
    # Order from most specific to least specific
    ("Ubuntu Core", "https://ubuntu.com/core"),
    ("Ubuntu Server", "https://ubuntu.com/"),
    ("Ubuntu LTS", "https://ubuntu.com/"),
    ("Ubuntu", "https://ubuntu.com/"),
    ("Snapcraft", "https://snapcraft.io/"),
    ("snapd", "https://snapcraft.io/"),
    ("snap", "https://snapcraft.io/store"),
    ("snaps", "https://snapcraft.io/store"),
    ("Multipass", "https://multipass.run/"),
    ("LXD", "https://canonical.com/lxd"),
    ("cloud-init", "https://canonical.com/cloud-init"),
]

# We will skip linking these products completely (as requested by user)
SKIPPED_PRODUCTS = {"snapd"}

def check_already_linked(content, product_name, homepage):
    homepage_clean = homepage.rstrip('/')
    pattern_md_url = rf'\[[^\]]+\]\({re.escape(homepage_clean)}/?\)'
    if re.search(pattern_md_url, content, re.IGNORECASE):
        return True
    return False

def clean_links(content):
    temp = content
    for product_name, homepage in PRODUCTS:
        homepage_clean = homepage.rstrip('/')
        pattern = rf'\[([^\]]+)\]\({re.escape(homepage_clean)}/?\)'
        temp = re.sub(pattern, r'\1', temp, flags=re.IGNORECASE)
    return temp

def process_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        original_content = f.read()

    # Step 1: Revert previously added links
    cleaned_content = clean_links(original_content)
    
    # Step 2: Identify already linked products in the cleaned file
    replaced_products = set()
    for product_name in SKIPPED_PRODUCTS:
        replaced_products.add(product_name)
        
    for product_name, homepage in PRODUCTS:
        if product_name in replaced_products:
            continue
        if check_already_linked(cleaned_content, product_name, homepage):
            replaced_products.add(product_name)
            # Mark related forms as replaced
            if product_name == "Ubuntu Core":
                replaced_products.add("Ubuntu")
            elif product_name == "Ubuntu Server":
                replaced_products.add("Ubuntu")
            elif product_name == "Ubuntu LTS":
                replaced_products.add("Ubuntu")
            elif product_name == "snap":
                replaced_products.add("snaps")
            elif product_name == "snaps":
                replaced_products.add("snap")

    lines = cleaned_content.split('\n')
    in_code_block = False
    
    # --- PASS 1: Identify and link definitions like * **Product** ---
    new_lines = []
    for line in lines:
        if line.strip().startswith('```'):
            in_code_block = not in_code_block
            new_lines.append(line)
            continue
            
        if in_code_block or line.strip().startswith('#'):
            new_lines.append(line)
            continue
            
        # Check if line matches definition list item like: * **Product**
        updated_line = line
        for product_name, homepage in PRODUCTS:
            if product_name in replaced_products:
                continue
                
            # Match '* **Product**' or '  * **Product**'
            pattern_key_term = rf'^(\s*\*\s+\*\*)({re.escape(product_name)})(\*\*)\s*$'
            compiled_pattern = re.compile(pattern_key_term, re.IGNORECASE)
            match = compiled_pattern.match(updated_line)
            
            if match:
                prefix = match.group(1)
                matched_text = match.group(2)
                suffix = match.group(3)
                
                updated_line = f"{prefix}[{matched_text}]({homepage}){suffix}"
                
                # Mark as replaced
                replaced_products.add(product_name)
                if product_name == "Ubuntu Core":
                    replaced_products.add("Ubuntu")
                elif product_name == "Ubuntu Server":
                    replaced_products.add("Ubuntu")
                elif product_name == "Ubuntu LTS":
                    replaced_products.add("Ubuntu")
                elif product_name == "snap":
                    replaced_products.add("snaps")
                elif product_name == "snaps":
                    replaced_products.add("snap")
                    
        new_lines.append(updated_line)
        
    lines = new_lines
    in_code_block = False
    new_lines = []
    
    # --- PASS 2: Link first mention on the remaining plain text ---
    for line in lines:
        if line.strip().startswith('```'):
            in_code_block = not in_code_block
            new_lines.append(line)
            continue
            
        if in_code_block or line.strip().startswith('#'):
            new_lines.append(line)
            continue
            
        # Protect existing links, inline code, and HTML tags
        placeholders = []
        
        def add_placeholder(match):
            placeholder = f"___PROT_PH_{len(placeholders)}___"
            placeholders.append((placeholder, match.group(0)))
            return placeholder
            
        protected_patterns = [
            r'`[^`]+`',
            r'\[[^\]]+\]\([^)]+\)',
            r'\[\[[^\]]+\]\]',
            r'<[^>]+>'
        ]
        
        temp_line = line
        for pattern in protected_patterns:
            temp_line = re.sub(pattern, add_placeholder, temp_line)
            
        # Perform replacements for remaining products
        for product_name, homepage in PRODUCTS:
            if product_name in replaced_products:
                continue
                
            pattern = rf'\b({re.escape(product_name)})\b'
            compiled_pattern = re.compile(pattern, re.IGNORECASE)
            match = compiled_pattern.search(temp_line)
            
            if match:
                matched_text = match.group(1)
                replacement = f"[{matched_text}]({homepage})"
                
                def repl_func(m):
                    placeholder = f"___PROT_PH_{len(placeholders)}___"
                    placeholders.append((placeholder, replacement))
                    return placeholder
                
                temp_line = compiled_pattern.sub(repl_func, temp_line, count=1)
                
                # Mark as replaced
                replaced_products.add(product_name)
                if product_name == "Ubuntu Core":
                    replaced_products.add("Ubuntu")
                elif product_name == "Ubuntu Server":
                    replaced_products.add("Ubuntu")
                elif product_name == "Ubuntu LTS":
                    replaced_products.add("Ubuntu")
                elif product_name == "snap":
                    replaced_products.add("snaps")
                elif product_name == "snaps":
                    replaced_products.add("snap")
                    
        # Restore placeholders
        for placeholder, original in reversed(placeholders):
            temp_line = temp_line.replace(placeholder, original)
            
        new_lines.append(temp_line)
        
    new_content = '\n'.join(new_lines)
    if new_content != original_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Updated: {os.path.basename(filepath)}")

def main():
    wiki_dir = "/home/rajan/Projects/snap-pi-hole.wiki"
    for filename in os.listdir(wiki_dir):
        if filename.endswith(".md") and filename != "_Sidebar.md" and filename != "clean_and_relink.py":
            process_file(os.path.join(wiki_dir, filename))

if __name__ == "__main__":
    main()
