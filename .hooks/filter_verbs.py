#!/usr/bin/env python3
import json
import sys

data = json.load(sys.stdin)
for f, v in data.items():
    if ".venv" in f or "_dev" in f:
        continue
    for a in v:
        if a["Check"] == "Custom.LivepatchVerbMisuse":
            print(f"{f}:{a['Line']}:{a['Match']}")
