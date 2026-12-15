#!/usr/bin/env python3
"""Turn Scamora database query files into the website's data files.

Usage: python3 scripts/export.py <collection>=<query file> [...]
Collections: scenarios, signals, places, meta, resolutions, raids.
Each query file holds one JSON object per line (id, data, version, updatedAt),
possibly with a short notice before the JSON on each line.
Writes data/<collection>.json; meta is written as a single object.
Private collections (tips, tipstate) are refused so they never reach the public site.
"""
import json, os, sys

PUBLIC = {"scenarios", "signals", "places", "meta", "resolutions", "raids"}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def rows(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            i = line.find("{")
            if i < 0:
                continue
            try:
                o = json.loads(line[i:])
            except json.JSONDecodeError:
                continue
            d = o.get("data") if isinstance(o, dict) else None
            if isinstance(d, dict):
                out.append(d)
    return out

for arg in sys.argv[1:]:
    name, path = arg.split("=", 1)
    if name not in PUBLIC:
        sys.exit(f"refusing to export '{name}': only {sorted(PUBLIC)} are public")
    docs = rows(path)
    if name == "meta":
        docs = next((d for d in docs if "lastRefresh" in d), {})
    elif name == "signals":
        docs.sort(key=lambda d: (d.get("date", ""), d.get("id", "")), reverse=True)
    elif name == "scenarios":
        docs.sort(key=lambda d: d.get("order", 99))
    if name != "meta" and not docs:
        sys.exit(f"no documents found for {name} in {path}; nothing written")
    with open(os.path.join(here, "data", name + ".json"), "w", encoding="utf-8") as f:
        json.dump(docs, f, ensure_ascii=False, indent=0)
    print(name, len(docs) if isinstance(docs, list) else 1)
