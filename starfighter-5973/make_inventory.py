"""Turn the published set 5973 inventory into inventory.json (LDraw part ids and colours)."""
import json, os, re, sys
os.environ.setdefault("STUDIO_DIR", "/Applications/Studio 2.0")
sys.path.insert(0, "/Users/Brendan/mcp-servers/BrickLink-Studio-MCP")
import server
COL = {"Red": 4, "Black": 0, "Dark Bluish Gray": 72, "Light Bluish Gray": 71, "White": 15, "Yellow": 14, "Blue": 1,
       "Trans-Dark Blue": 33, "Trans-Red": 36, "Trans-Clear": 47, "Trans-Green": 34, "Trans-Neon Green": 42,
       "Trans-Neon Orange": 38, "Metallic Gold": 82, "Copper": 134}
ALIAS = {"57796": "57029c01", "57028c01": "57028a", "85959pat0001": "85959"}
# BrickLink and Rebrickable disagree on these colours, or they are stickers: never use them
SKIP = {"30367b", "3794a", "3626b", "86906"}
out, skipped = [], []
for ln in open(sys.argv[1], encoding="utf-8"):
    c = [x.strip() for x in ln.strip().strip("|").split("|")]
    if len(c) < 4 or not c[0].isdigit(): continue
    q, name, col, part = int(c[0]), c[1], c[2], c[3]
    if part in SKIP: skipped.append((part, col, q)); continue
    part = ALIAS.get(part, part)
    ok = part + ".dat" in server.lib_index()
    i = server.get_part_info(part) if ok else {}
    out.append(dict(part=part, color=COL[col], color_name=col, qty=q, name=i.get("description") or name, bricklink=i.get("bricklink") or part))
    if not ok: print("NOT IN LIBRARY", part)
json.dump(out, open(sys.argv[2], "w"), indent=0)
print(len(out), "lots", sum(o["qty"] for o in out), "pieces; left out", skipped)
