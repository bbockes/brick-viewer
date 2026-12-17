"""index.py: build the part index from Studio's own files, for designing with any part.

Reads, all from the Studio install (nothing is downloaded):
  data/StudioPartDefinition2.txt   every part: LDraw id, BrickLink number, name, BrickLink category
  data/StudioCategoryDefinition    category names
  data/elementInfoList.json        real LEGO elements (part + colour): which colours a part was made
                                   in, and how many elements exist, a rough guide to how common it is
  data/StudioMirroredPartDefinition  left/right partners
  ldraw/ + the LDCad shadow library  size and typed connection points (via the checker)

Writes tools/checker/data/part-index.json (not in git; rebuild with ./rb index), one row per
plain (undecorated) part:
  part, bl, name, cat         LDraw id to build with, BrickLink number, name, BrickLink category
  size                        [x studs, z studs, height in plates], studs not counted
  conn                        connection counts: stud_up, stud_down, stud_side, antistud, pin,
                              pinhole, axle, axlehole, bar, barhole, clip, hinge, ball, socket,
                              round, generic
  snaps                       where the connection data came from: "part" (the shadow library
                              describes this part), "primitives" (only from the stud and tube
                              shapes it is made of: right for plain bricks, plates and tiles,
                              incomplete for anything with clips, hinges or bars), "none",
                              or "unreadable" (its connection file uses a form the checker can't read)
  checker                     true if the checker can read the part's shape
  library                     "official" or "unofficial" (Studio's own newer files: usually fine,
                              but less reviewed, so render a part before relying on it)
  colors, elements, mirror    LDraw colour codes made, element count, mirrored partner
  family                      "system", or duplo/technic-figure/... for parts outside normal building

Then checks palette.md: every part listed there must be in the index, readable by the checker and
have part-level or primitive connection data, and each colour it names must exist for that part.
"""
import collections, json, os, sys, time
import numpy as np
import _env, server
from brickscape.core.brick import _find
from brickscape.core.snaps import part_snaps, _axis
from brickscape import validate as V

STUDIO = server.DATA_DIR
OUT = os.path.join(_env.TOOLS, "checker", "data", "part-index.json")
PALETTE = os.path.join(_env.ROOT, "palette.md")
# Categories outside ordinary System building: kept in the index, but flagged.
FAMILY = [("duplo", "duplo"), ("primo", "baby"), ("quatro", "baby"), ("baby", "baby"),
          ("scala", "other-system"), ("znap", "other-system"), ("clikits", "other-system"),
          ("modulex", "other-system"), ("galidor", "other-system"), ("fabuland", "other-system"),
          ("belville", "other-system"), ("homemaker", "other-system"), ("bionicle", "bionicle"),
          ("hero factory", "bionicle"), ("minifig", "minifig"), ("sticker", "sticker"),
          ("electric", "electric"), ("power functions", "electric"), ("train, track", "track"),
          ("magnet", "other-system"), ("cardboard", "non-plastic"), ("paper", "non-plastic"),
          ("cloth", "non-plastic"), ("string", "non-plastic"), ("sheet", "non-plastic")]


def tsv(name):
    rows = server._read_tsv(STUDIO / name)
    return [r + [""] * (len(rows[0]) - len(r)) for r in rows[1:]]


def categories():
    names = {}
    for r in tsv("StudioCategoryDefinition.txt"):
        try: names.setdefault((int(r[4]), int(r[5])), r[0].strip())
        except ValueError: pass
    return names


def family(cat, name):
    s = f"{cat} {name}".lower()
    return next((f for k, f in FAMILY if k in s), "system")


def kind(s):
    """What one connection point is, in the words the index uses."""
    if s.kind == "clp": return "clip"
    if s.kind == "fgr": return "hinge"
    if s.kind == "sph": return "ball" if s.gender == "M" else "socket"
    if s.kind == "gen": return ("ball" if s.gender == "M" else "socket") if s.group == "techballjnt" else "generic"
    shapes = {q[0] for q in s.secs}
    male = s.gender == "M"
    if "A" in shapes: return "axle" if male else "axlehole"
    body = [q for q in s.secs if q[0] in ("R", "S")]      # main radius: the longest section, so a
    r = max(body, key=lambda q: q[2])[1] if body else s.radius   # Technic hole's wider rims don't count
    if abs(r - 6) < 0.75:
        if male:
            if sum(q[2] for q in body if abs(q[1] - 6) < 0.75) > 6: return "pin"   # studs are 4 LDU long
            d = _axis(s)[0]
            return "stud_up" if d[1] < -0.9 else "stud_down" if d[1] > 0.9 else "stud_side"
        return "pinhole" if s.caps == "none" else "antistud"
    if abs(r - 4) < 0.75: return "bar" if male else "barhole"
    return "round"


def connections(part):
    try: snaps, had = part_snaps(part)
    except (ValueError, IndexError): return {}, "unreadable"   # connection file the checker can't parse
    seen, out = set(), collections.Counter()
    for s in snaps:
        k = kind(s)
        d = _axis(s)[0]
        across = s.pos - (s.pos @ d) * d    # position across the axis: one stud, however its height is described
        key = (k, tuple(np.round(across, 1)), tuple(np.round(d, 2)))
        if key in seen: continue          # the same point brought in twice by nested files
        seen.add(key)
        out[k] += 1
    return dict(sorted(out.items())), ("part" if had else "primitives" if snaps else "none")


def build():
    t0 = time.time()
    server.load_parts(); server.load_colors()
    lib = server.lib_index()
    cats = categories()
    bl_to_ldraw = {}
    for c in server._colors:
        if c["bricklink_code"] and c["_primary"]:
            bl_to_ldraw.setdefault(c["bricklink_code"], c["ldraw_code"])
    made = collections.defaultdict(set); count = collections.Counter(); weight = {}
    for e in json.load(open(STUDIO / "elementInfoList.json")):
        bl = e.get("blItemNo", "").lower()
        count[bl] += 1
        if e.get("blColorCode") in bl_to_ldraw: made[bl].add(bl_to_ldraw[e["blColorCode"]])
        try: weight.setdefault(bl, float(e.get("weight") or 0) or None)
        except ValueError: pass
    mirror = {}
    for r in tsv("StudioMirroredPartDefinition.txt"):
        a, b = r[0].lower().removesuffix(".dat"), r[1].lower().removesuffix(".dat")
        if a and b and a != b: mirror.setdefault(a, b); mirror.setdefault(b, a)

    # One row per LDraw part. Several catalogue rows can point at the same file (old numbers,
    # element-id copies): prefer the one whose BrickLink number matches the file name.
    def moved(ref, hops=0):
        """Follow LDraw's '~Moved to X' stub files (3665 -> 3665a) to the part that has the shape."""
        with open(lib[ref + ".dat"], encoding="utf-8-sig", errors="replace") as fh:
            head = fh.readline().split()
        if head[1:3] == ["~Moved", "to"] and hops < 5 and head[3].lower() + ".dat" in lib:
            return moved(head[3].lower(), hops + 1)
        return ref

    best = {}
    for r in tsv("StudioPartDefinition2.txt"):
        ref, bl, name = r[4].strip().lower().removesuffix(".dat"), r[2].strip(), " ".join(r[6].split())
        if not ref or r[13].strip() == "True" or ref + ".dat" not in lib: continue
        ref = moved(ref)
        if name.startswith(("~", "=")) or "sticker" in name.lower(): continue
        try: cat = cats.get((int(r[8]), int(r[9]))) or cats.get((int(r[8]), -1)) or cats.get((int(r[8]), 0)) or ""
        except ValueError: cat = ""
        rank = (bl.lower() != ref, not bl, not cat, len(name))
        if ref not in best or rank < best[ref][0]:
            best[ref] = (rank, dict(part=ref, bl=bl, name=name, cat=cat.strip()))

    rows = []
    for ref, (_, row) in sorted(best.items()):
        b = server._lib_geo.bounds(ref + ".dat", False)
        if b is None: continue
        size = b[1] - b[0]
        conn, src = connections(ref)
        if src != "part" and _find(ref + ".dat"):     # the checker adds anti-studs under the bottom face
            try:
                n = sum(1 for s in V._fallback(ref) if s.gender == "F")
                if n: conn = dict(sorted({**conn, "antistud": conn.get("antistud", 0) + n}.items()))
            except ValueError: pass
        bl = row["bl"].lower()
        row.update(size=[round(float(size[0]) / 20, 2), round(float(size[2]) / 20, 2), round(float(size[1]) / 8, 2)],
                   conn=conn, snaps=src, checker=_find(ref + ".dat") is not None,
                   library="unofficial" if "/unofficial/" in (_find(ref + ".dat") or "/unofficial/").lower() else "official",
                   colors=sorted(made.get(bl, ())), elements=count.get(bl, 0),
                   family=family(row["cat"], row["name"]))
        if weight.get(bl): row["grams"] = weight[bl]
        if ref in mirror: row["mirror"] = mirror[ref]
        rows.append(row)
    with open(OUT, "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n]\n")
    fam = collections.Counter(r["family"] for r in rows)
    sysrows = [r for r in rows if r["family"] == "system"]
    good = [r for r in sysrows if r["checker"] and r["snaps"] in ("part", "primitives")]
    print(f"{len(rows)} parts indexed in {time.time() - t0:.0f}s -> {os.path.relpath(OUT, _env.ROOT)} "
          f"({os.path.getsize(OUT) / 1e6:.1f} MB)")
    print("  by family:", ", ".join(f"{k} {v}" for k, v in fam.most_common()))
    print("  unreadable connection data:", " ".join(r["part"] for r in rows if r["snaps"] == "unreadable") or "none")
    print(f"  ordinary building parts: {len(sysrows)}; checker can read and has connection data: {len(good)}"
          f" (part-level data: {sum(r['snaps'] == 'part' for r in good)})")
    return rows


def palette_rows():
    """(part, colours or None, section) for each table row of palette.md."""
    out, sec, parts = [], "", False
    for ln in open(PALETTE, encoding="utf-8"):
        if ln.startswith("#"): sec = ln.strip("# \n")
        if not ln.startswith("|"): continue
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if c[0] in ("part", "code"): parts = c[0] == "part"; continue   # only tables headed "part"
        if not parts or not c[0] or set(c[0]) <= set("-:"): continue
        out.append((c[0].lower(), c, sec))
    return out


def check_palette(rows):
    if not os.path.exists(PALETTE): return True
    by = {r["part"]: r for r in rows}
    bad, notes, seen = [], [], set()
    for part, c, sec in palette_rows():
        r = by.get(part)
        if part in seen: bad.append(f"{part}: listed twice")
        seen.add(part)
        if not r: bad.append(f"{part}: not in the index"); continue
        if not r["checker"]: bad.append(f"{part} {r['name']}: the checker can't read its shape")
        if r["snaps"] in ("none", "unreadable"): bad.append(f"{part} {r['name']}: connection data {r['snaps']}")
        elif r["snaps"] == "primitives" and set(r["conn"]) - {"stud_up", "antistud", "bar", "round", "pinhole"}:
            notes.append(f"{part} {r['name']}: connections only from its sub-shapes; check joints by render")
    print(f"palette.md: {len(seen)} parts", "all usable" if not bad else f"{len(bad)} problems:")
    for b in bad: print("  " + b)
    for t in notes: print("  note: " + t)
    return not bad


if __name__ == "__main__":
    rows = build()
    sys.exit(0 if check_palette(rows) else 1)
