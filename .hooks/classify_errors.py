#!/usr/bin/env python3
import json
import re
import sys

data = json.load(sys.stdin)
fp = 0
real = 0
for f, v in data.items():
    if ".venv" in f or "_dev" in f:
        continue
    for a in v:
        if a["Severity"] != "error":
            continue
        ln = a["Line"]
        try:
            with open(f) as fh:
                lines = fh.readlines()
            line = lines[ln - 1].strip()
            if re.search(r"\bi\.e\.", line):
                fp += 1
                tag = "i.e."
            elif re.match(r"\(.*\)\s*=", line):
                fp += 1
                tag = "anchor"
            elif "```" in line or line.startswith("$"):
                fp += 1
                tag = "code"
            else:
                real += 1
                tag = "REAL"
            print(f"{tag:12s} {f}:{ln}  {line[:80]}")
        except Exception as e:
            print(f"ERROR      {f}:{ln}  {e}")
total = sum(
    1
    for f, v in data.items()
    for a in v
    if a.get("Severity") == "error" and ".venv" not in f and "_dev" not in f
)
print(f"\nTotal: {total} | False positives: {fp} | Real: {real}")
