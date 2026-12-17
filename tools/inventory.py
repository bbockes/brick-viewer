"""inventory.py MODEL: turn a set's published parts list into MODEL/inventory.json, the parts budget.

Input: MODEL/inventory-source.md, the set's BrickLink inventory as a table with one row per lot:
    | qty | name | color | BrickLink part no. |
Only the set's regular items belong in it: no extras, counterparts, minifigures or stickers.

Optional MODEL/aliases.json fixes what Studio cannot map by itself:
    {"part": {"57796": "57029c01"},     BrickLink number -> Studio's LDraw part id
     "skip": ["3626b"]}                 parts never to build with (stickers, minifig heads, wrong colours)

Colours are matched by name against Studio's colour table, and parts by their LDraw id or
BrickLink number. Anything still unmatched is listed, and nothing is written until it is fixed.
"""
import json, os, sys
import _env, server

d = _env.model_dir(sys.argv[1])
if json.load(open(os.path.join(d, "meta.json"))).get("free"):
    print("Free build: no set inventory. It may use palette.md parts (see tools/budget.py)."); sys.exit(0)
src = os.path.join(d, "inventory-source.md")
fix = json.load(open(os.path.join(d, "aliases.json"))) if os.path.exists(os.path.join(d, "aliases.json")) else {}
alias, skip = fix.get("part", {}), set(fix.get("skip", []))

server.load_parts()
lib = server.lib_index()
by_bl = {}
for ref, c in server._parts_by_ldraw.items():
    if c["bl"]: by_bl.setdefault(c["bl"].lower(), []).append(ref.removesuffix(".dat"))


def moved(ref, hops=0):
    """Follow LDraw's '~Moved to X' stub files (3069 -> 3069b) to the part that has the shape."""
    with open(lib[ref + ".dat"], encoding="utf-8-sig", errors="replace") as fh:
        head = fh.readline().split()
    if head[1:3] == ["~Moved", "to"] and hops < 5 and head[3].lower() + ".dat" in lib:
        return moved(head[3].lower(), hops + 1)
    return ref


def ldraw_id(part):
    if part in alias: return alias[part]
    if part + ".dat" in lib: return moved(part)
    cands = [r for r in by_bl.get(part.lower(), []) if r + ".dat" in lib]
    # prefer the plain catalogue number over Studio's element-id copies (like 4211385 for 3001)
    return min(cands, key=lambda r: (not r.lower().startswith(part.lower()), len(r))) if cands else None


rows, out, skipped, problems = {}, [], [], []
for ln in open(src, encoding="utf-8"):
    c = [x.strip() for x in ln.strip().strip("|").split("|")]
    if len(c) < 4 or not c[0].isdigit(): continue
    q, name, col, part = int(c[0]), c[1], c[2], c[3]
    if part in skip: skipped.append(f"{q}x {part} {col}"); continue
    ref = ldraw_id(part)
    try: code = server.resolve_color(col)
    except ValueError: problems.append(f"unknown colour {col!r} for {part}"); continue
    if ref is None: problems.append(f"no Studio part for BrickLink {part} ({name}): add it to aliases.json"); continue
    k = (ref, code)
    if k in rows: rows[k]["qty"] += q; continue       # same part listed twice (e.g. two print variants)
    i = server.get_part_info(ref)
    rows[k] = dict(part=ref, color=code, color_name=server.color_name(code), qty=q,
                   name=i.get("description") or name, bricklink=part)
if problems:
    print(*problems, sep="\n"); sys.exit(1)
if not rows:   # never replace a working budget with an empty one (an unfilled inventory-source.md)
    print("inventory-source.md has no parts rows: inventory.json left as it is"); sys.exit(1)
out = sorted(rows.values(), key=lambda r: (r["part"], r["color"]))
json.dump(out, open(os.path.join(d, "inventory.json"), "w"), indent=0)
print(len(out), "lots,", sum(o["qty"] for o in out), "pieces;", "left out:", skipped or "nothing")
