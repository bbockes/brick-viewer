"""convert.py FILE [OUT.json]: a model file -> the viewer's model.json. FILE is a BrickLink Studio .io, an
LDraw .ldr or .mpd, or a LEGO Digital Designer .lxf.

Reads the model (inside the .io, a zip; an .ldr or .mpd is the same LDraw text on its own; app/lxf.py turns an .lxf
into LDraw text, with app/ldraw.xml mapping LDD's parts and colours to LDraw's), expands submodels into
the main model, keeps the file's step order, and packs each part's 3D shape from the official LDraw Parts Library
(CC BY 4.0, ldraw.org). Parts packed in the file (a .io's CustomParts, an .mpd's part sections) are used too.
Nothing is read from a Studio installation.

Submodels are built in place: a submodel's steps come just before the step that adds it, and
copies of one submodel added in the same step are built together. A step with more than
SPLIT_OVER parts (or a model saved without steps) is split into smaller steps: lowest layer first,
up to STEP_SIZE neighbouring parts at a time. Smaller steps stay as they were set in Studio, unless
most of the model's parts are in steps that need splitting; then the whole model is built from the bottom up.

Where things live (override with environment variables):
  LDRAW_DIR   ldraw/ in this project     the LDraw library; `./rb library` downloads it
  app/colors.json                         colour names and shades that replace LDraw's
  app/library_fixes.json                  parts whose LDraw origin differs from the one Studio places them by
  app/ldraw.xml                           LDD <-> LDraw parts, colours and origins, for .lxf files

The static copy of the site runs this file and app/lxf.py in the browser (Pyodide, through app/browser.py), which
fills in _index and swaps read_model: keep those names, and keep to numpy and the standard library.
"""
import base64, collections, io, json, os, re, sys, zipfile
from pathlib import Path
import numpy as np

APP = Path(__file__).resolve().parent
LDRAW = Path(os.environ.get("LDRAW_DIR", APP.parent / "ldraw"))
IO_PASSWORD = b"soho0909"          # older Studio versions encrypt the zip with this
MAX_LDR = 64 << 20                 # refuse a model file bigger than this once unzipped
MAX_DEPTH = 40
VERSION = 5                        # raise when the output changes: the server re-converts older uploads


class BadFile(ValueError):
    """The upload is not a model this converter can read. The message is shown to the user."""


def norm(ref):
    return ref.strip().replace("\\", "/").lower()


# ---------------------------------------------------------------- library: files, colours, names
_index = _colors = _fixes = None
_info = {}


def library():
    """'name.dat', 's/name.dat', '48/name.dat' -> file, from the library's part and primitive folders."""
    global _index
    if _index is None:
        _index = {}
        for root in (LDRAW / "parts", LDRAW / "p"):           # earlier folders win
            for dp, dn, fn in os.walk(root):
                if "textures" in dn: dn.remove("textures")
                rel = os.path.relpath(dp, root).replace("\\", "/").lower()
                pre = "" if rel == "." else rel + "/"
                for f in fn:
                    if f.lower().endswith(".dat"): _index.setdefault(pre + f.lower(), Path(dp) / f)
        if not _index:
            raise RuntimeError(f"No LDraw part library under {LDRAW}. Run ./rb library, or set LDRAW_DIR.")
    return _index


def colors():
    """LDraw colour code -> (name, (r, g, b, a)). LDConfig.ldr, then app/colors.json over it."""
    global _colors
    if _colors is None:
        _colors = {}
        cfg = LDRAW / "LDConfig.ldr"
        if cfg.exists():
            for ln in cfg.read_text(encoding="utf-8-sig", errors="replace").splitlines():
                t = ln.split()
                if len(t) > 6 and t[1] == "!COLOUR" and "CODE" in t and "VALUE" in t:
                    try:
                        h = t[t.index("VALUE") + 1].lstrip("#")
                        a = int(t[t.index("ALPHA") + 1]) if "ALPHA" in t else 255
                        _colors[int(t[t.index("CODE") + 1])] = [t[2].replace("_", " "), (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)]
                    except (ValueError, IndexError):
                        pass
        for code, c in json.loads((APP / "colors.json").read_text()).items():
            _colors[int(code)] = [c["name"], tuple(c["rgba"])]
    return _colors


def color(code):
    if code >= 0x2000000:                                     # LDraw direct colour 0x2RRGGBB
        return [f"#{code & 0xFFFFFF:06X}", ((code >> 16) & 255, (code >> 8) & 255, code & 255, 255)]
    return colors().get(code, [f"Colour {code}", (128, 128, 128, 255)])


def info(key):
    """A part file's name -> (description, BrickLink number or ""), from the header of its library file."""
    if key not in _info:
        desc, bl, p = "", "", library().get(key)
        if p:
            lines = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
            desc = lines[0][1:].strip() if lines and lines[0].startswith("0") else ""
            moved = re.match(r"~Moved to (\S+)", desc)
            if moved and norm(moved[1]) + ".dat" != key:
                _info[key] = ("", "")                                   # guards against a loop of moves
                desc, bl = info(norm(moved[1]).removesuffix(".dat") + ".dat")
            for ln in lines[:40]:
                if ln.startswith("0 !KEYWORDS"):
                    m = re.search(r"bricklink\s+([\w.-]+)", ln, re.I)
                    if m: bl = m[1]
        _info[key] = (re.sub(r"\s+", " ", desc).lstrip("~=_ "), bl)
    return _info[key]


def fixes():
    """Part file name -> 4x4 matrix that moves LDraw's shape to where a .io file's placement expects it."""
    global _fixes
    if _fixes is None:
        _fixes = {}
        for k, v in json.loads((APP / "library_fixes.json").read_text()).items():
            M = np.eye(4); M[:3, 3] = v[:3]; M[:3, :3] = np.array(v[3:]).reshape(3, 3)
            _fixes[k] = M
    return _fixes


# ---------------------------------------------------------------- part shapes
class Shapes:
    """Flattens LDraw part files into triangles (with colours), hard edges and curve outlines.
    Custom parts packed inside the .io are found before the library's."""

    def __init__(self, custom=None, studio=True):
        self.custom = custom or {}
        self.studio = studio          # placed by Studio's part origins (a .io): apply fixes()
        self.memo = {}

    def text(self, key):
        if key in self.custom: return self.custom[key]
        p = library().get(key)
        if p is None and "/" in key: p = library().get(key.split("/", 1)[1])
        return p.read_text(encoding="utf-8-sig", errors="replace") if p else None

    def placed(self, ref):
        """flat() for a part placed by the model: with its correction from fixes(), if it has one."""
        key = norm(ref)
        M = None if key in self.custom or not self.studio else fixes().get(key)
        if M is None: return self.flat(key)
        if ("placed", key) not in self.memo:
            sh = self.flat(key)
            move = lambda a: a @ M[:3, :3].T + M[:3, 3]
            self.memo[("placed", key)] = sh and (move(sh[0]), sh[1], move(sh[2]), move(sh[3]))
        return self.memo[("placed", key)]

    def flat(self, ref, depth=0):
        """(triangles (n,3,3), colour per triangle (n,), edges (m,2,3), outlines (k,4,3)); None if the file is missing."""
        key = norm(ref)
        if key in self.memo: return self.memo[key]
        text = self.text(key) if depth <= MAX_DEPTH else None
        if text is None:
            self.memo[key] = None
            return None
        T, C, E, K = [], [], [], []
        own_t, own_c, own_e, own_k = [], [], [], []
        for ln in text.splitlines():
            t = ln.split()
            if not t: continue
            try:
                if t[0] == "3" and len(t) >= 11:
                    own_t.append([float(x) for x in t[2:11]]); own_c.append(int(t[1], 0))
                elif t[0] == "4" and len(t) >= 14:
                    q = [float(x) for x in t[2:14]]; c = int(t[1], 0)
                    own_t += [q[0:9], q[0:3] + q[6:12]]; own_c += [c, c]
                elif t[0] == "2" and len(t) >= 8:
                    own_e.append([float(x) for x in t[2:8]])
                elif t[0] == "5" and len(t) >= 14:
                    own_k.append([float(x) for x in t[2:14]])
                elif t[0] == "1" and len(t) >= 15:
                    v = [float(x) for x in t[2:14]]; c = int(t[1], 0)
                    sub = self.flat(" ".join(t[14:]), depth + 1)
                    if sub is None: continue
                    R = np.array(v[3:12]).reshape(3, 3); o = np.array(v[0:3])
                    st, sc, se, sk = sub
                    if len(st): T.append(st @ R.T + o); C.append(sc if c == 16 else np.where(sc == 16, c, sc))
                    if len(se): E.append(se @ R.T + o)
                    if len(sk): K.append(sk @ R.T + o)
            except ValueError:
                continue
        if own_t: T.append(np.array(own_t).reshape(-1, 3, 3)); C.append(np.array(own_c, dtype=np.int64))
        if own_e: E.append(np.array(own_e).reshape(-1, 2, 3))
        if own_k: K.append(np.array(own_k).reshape(-1, 4, 3))
        cat = lambda a, shape, dt=float: np.concatenate(a) if a else np.zeros(shape, dt)
        res = (cat(T, (0, 3, 3)), cat(C, (0,), np.int64), cat(E, (0, 2, 3)), cat(K, (0, 4, 3)))
        self.memo[key] = res
        return res

    def name(self, ref):
        """A part's description: from the library's file, else the first line of the one in the .io."""
        key = norm(ref)
        if key in self.custom:
            first = next((ln[1:].strip() for ln in self.custom[key].splitlines() if ln.startswith("0")), "")
        else:
            first = info(key)[0]
        return re.sub(r"\s+", " ", first).lstrip("~=_ ") or key.removesuffix(".dat")


def pack(shape, scale):
    """One part's shape for the viewer: positions, smoothed normals, triangle indices, edges, outlines (base64)."""
    V, _, E, K = shape
    n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); a = np.linalg.norm(n, axis=1); keep = a > 1e-6
    V, n, a = V[keep], n[keep], a[keep]; u = n / a[:, None]
    q = np.round(V * scale).astype(np.int64).reshape(-1, 3)          # one row per triangle corner
    tri = np.repeat(np.arange(len(V)), 3)
    # smooth each corner's normal over the triangles meeting at that point whose faces lie within 32 degrees
    _, gid = np.unique(q, axis=0, return_inverse=True); gid = gid.ravel()
    order = np.argsort(gid, kind="stable"); cnt = np.bincount(gid); start = np.concatenate([[0], np.cumsum(cnt)[:-1]])
    nc = cnt[gid]                                                     # corners sharing each corner's point
    A = np.repeat(np.arange(len(q)), nc)
    off = np.arange(len(A)) - np.repeat(np.cumsum(nc) - nc, nc)
    B = order[np.repeat(start[gid], nc) + off]
    d = np.einsum("ij,ij->i", u[tri[A]], u[tri[B]])
    w = (np.abs(d) > .848) * np.sign(d) * a[tri[B]]
    s = np.zeros((len(q), 3)); np.add.at(s, A, u[tri[B]] * w[:, None])
    s = np.round(s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-12) * 120).astype(np.int64)
    rows, idx = np.unique(np.hstack([q, s]), axis=0, return_inverse=True)
    idx = idx.ravel()
    b64 = lambda x: base64.b64encode(np.ascontiguousarray(x).tobytes()).decode()
    big = len(rows) >= 65536
    out = {"p": b64(rows[:, :3].astype("<i2")), "n": b64(rows[:, 3:].astype("i1")),
           "i": b64(idx.astype("<u4" if big else "<u2")),
           "e": b64(np.round(E.reshape(-1, 3) * scale).astype("<i2")), "k": b64(np.round(K.reshape(-1, 3) * scale).astype("<i2"))}
    if big: out["w"] = 1                                              # 32-bit indices
    return out


# ---------------------------------------------------------------- the .io file
def read_io(data):
    """.io bytes -> (model text, {custom part key: text})."""
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise BadFile("This isn't a Studio .io file (it isn't a zip archive).")
    def read(info):
        if info.file_size > MAX_LDR: raise BadFile("The model inside this file is too large.")
        try: b = z.read(info)
        except RuntimeError: b = z.read(info, pwd=IO_PASSWORD)
        return b.decode("utf-8-sig", errors="replace")
    infos = {i.filename: i for i in z.infolist()}
    main = next((infos[n] for n in ("model.ldr", "model2.ldr", "modelv2.ldr") if n in infos), None)
    if main is None: raise BadFile("This .io file has no model inside (no model.ldr).")
    custom = {}
    for n, i in infos.items():
        if n.startswith("CustomParts/") and n.lower().endswith(".dat"):
            custom[norm(n[len("CustomParts/"):])] = read(i)
    for k in list(custom):                                            # CustomParts/parts/x.dat is referenced as x.dat
        for pre in ("parts/", "p/"):
            if k.startswith(pre): custom.setdefault(k[len(pre):], custom[k])
    return read(main), custom


PART_TYPE = re.compile(r"\s*0\s+!LDRAW_ORG\s+(Unofficial_)?(Part|Subpart|Primitive|8_Primitive|48_Primitive|Shortcut|Helper)\b", re.I)
DRAWS = re.compile(r"\s*[2-5]\s")


def read_ldraw(data):
    """.ldr / .mpd bytes -> (model text, {embedded part key: text}). An .mpd's first section is the main model;
    a later section is a part packed with the model (an !LDRAW_ORG part type, or lines that draw) or else a submodel."""
    if len(data) > MAX_LDR: raise BadFile("This model file is too large.")
    text = data.decode("utf-8-sig", errors="replace")
    if not re.search(r"(?m)^\s*1\s", text):
        raise BadFile("This file isn't a model this app can read. Choose a .io, .ldr, .mpd or .lxf file.")
    keep, custom = [], {}
    for i, (name, lines) in enumerate(submodels(text).items()):
        if i and any(PART_TYPE.match(ln) or DRAWS.match(ln) for ln in lines): custom[name] = "\n".join(lines[1:])   # without its 0 FILE line, so the first line is its description
        else: keep += lines
    return "\n".join(keep), custom


def read_model(data):
    """Upload bytes -> (model text, {custom part key: text}, studio). A zip is a Studio .io or an LDD .lxf (whose
    model lxf.py turns into LDraw text); anything else is an LDraw .ldr or .mpd. studio: placements follow Studio's
    part origins, so fixes() apply."""
    if data[:2] != b"PK": return (*read_ldraw(data), False)
    try: names = zipfile.ZipFile(io.BytesIO(data)).namelist()
    except zipfile.BadZipFile: names = []                             # read_io says what's wrong
    studio_model = any(n in names for n in ("model.ldr", "model2.ldr", "modelv2.ldr"))   # a .io can carry a model.lxfml too
    if not studio_model and any(n.lower().endswith(".lxfml") for n in names):
        import lxf
        return lxf.read(data), {}, False
    return (*read_io(data), True)


def submodels(text):
    """Model text -> ordered {name: [lines]}; the first is the main model."""
    subs, cur = {}, None
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("0 FILE "):
            cur = subs.setdefault(norm(s[7:]), [])
        elif s == "0 NOFILE":
            cur = None
        elif cur is None:
            if s: cur = subs.setdefault("", [])
            else: continue
        if cur is not None: cur.append(ln)
    return subs


def steps_of(lines):
    """A model's lines -> list of steps, each a list of (colour, 4x4 matrix, ref)."""
    steps, cur = [], []
    for ln in lines:
        t = ln.split(None, 14)
        if not t: continue
        if t[0] == "0" and len(t) > 1 and t[1] in ("STEP", "ROTSTEP"):
            steps.append(cur); cur = []
        elif t[0] == "1" and len(t) == 15:
            try: v = [float(x) for x in t[2:14]]; c = int(t[1], 0)
            except ValueError: continue
            M = np.eye(4); M[:3, :3] = np.array(v[3:12]).reshape(3, 3); M[:3, 3] = v[0:3]
            cur.append((c, M, t[14].strip()))
    steps.append(cur)
    return [s for s in steps if s]


def expand(subs, name, M, col, depth=0, instances=None):
    """Steps of submodel `name` placed at each of `instances` [(matrix, colour)], as world-space parts.
    Copies built together share steps. Returns a list of steps, each a list of (colour, matrix, ref)."""
    instances = instances or [(M, col)]
    out = []
    for step in steps_of(subs[name]):
        groups, direct = collections.OrderedDict(), []
        for c, L, ref in step:
            key = norm(ref)
            for W, wc in instances:
                cc = wc if c == 16 else c
                if key in subs and key != name and depth < 12: groups.setdefault(key, []).append((W @ L, cc))
                else: direct.append((cc, W @ L, ref))
        for key, inst in groups.items():
            out += expand(subs, key, None, None, depth + 1, inst)
        if direct: out.append(direct)
    return out


# ---------------------------------------------------------------- splitting big steps
STEP_SIZE = 10                     # parts in each step made by splitting
SPLIT_OVER = 15                    # split any step with more parts than this


def world_box(shape, M):
    pts = shape[0].reshape(-1, 3); lo, hi = pts.min(0), pts.max(0)
    corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    w = corners @ M[:3, :3].T + M[:3, 3]
    return w.min(0), w.max(0)


def layers(parts, shapes):
    """Parts [(colour, matrix, key)] -> steps: grouped by the height of their bottom (LDraw y points down,
    so the lowest bottom is the largest y), lowest layer first, each layer cut into runs of up to
    STEP_SIZE neighbouring parts, row by row across the layer."""
    if not parts: return []
    boxes = [world_box(shapes.placed(k), M) for _, M, k in parts]
    bottom = np.array([b[1][1] for b in boxes]); mid = np.array([(b[0] + b[1]) / 2 for b in boxes])
    order = sorted(range(len(parts)), key=lambda i: (-round(bottom[i] / 8), round(mid[i][2] / 40), mid[i][0]))
    out, cur, layer = [], [], None
    for i in order:
        h = round(bottom[i] / 8)                                        # one plate is 8 LDU
        if cur and (len(cur) >= STEP_SIZE or (h != layer and not (len(cur) < 3 and abs(h - layer) <= 1))):
            out.append(cur); cur = []                                   # a new layer starts a new step, unless the last step has only a part or two
        cur.append(parts[i]); layer = h
    out.append(cur)
    return out


# ---------------------------------------------------------------- pull-apart: how each part comes off
DIRS = {"above": (1, -1), "below": (1, 1), "left": (0, -1), "right": (0, 1), "front": (2, -1), "back": (2, 1)}


def ways_in(boxes, step):
    """For each part: the side it is added from, and the earlier parts it sits on (from that side).
    Parts touch when their boxes meet; the axis where they overlap least is the one they meet along.
    The viewer slides parts out this way when the model is pulled apart."""
    lo, hi = boxes[:, 0], boxes[:, 1]; mid = (lo + hi) / 2; n = len(boxes)
    way, under = [], []
    for i in range(n):
        ov = np.minimum(hi[i], hi) - np.maximum(lo[i], lo)              # overlap on each axis
        touch = (ov > -1).all(axis=1) & ((step < step[i]) | ((step == step[i]) & (np.arange(n) < i)))
        touch[i] = False
        js = np.nonzero(touch)[0]
        found = collections.defaultdict(list)
        for j in js:
            o = ov[j]; ax = int(np.argmin(o / np.maximum(np.minimum(hi[i] - lo[i], hi[j] - lo[j]), 1)))
            side = np.sign(mid[i][ax] - mid[j][ax]) or -1
            name = next(k for k, (a, s) in DIRS.items() if a == ax and s == side)
            found[name].append(int(j))
        pick = next((k for k in ("above", "below") if found[k]), None) or max(found, key=lambda k: len(found[k]), default="above")
        way.append(pick); under.append(sorted(found.get(pick, [])))
    return way, under


# ---------------------------------------------------------------- convert
def convert(data, title="Model"):
    """Model file bytes (.io, .ldr, .mpd, .lxf) -> the viewer's model data (a dict). Raises BadFile for files it can't read."""
    text, custom, studio = read_model(data)
    subs = submodels(text)
    if not subs: raise BadFile("The model in this file is empty.")
    main = next(iter(subs))
    steps = expand(subs, main, np.eye(4), 16)
    shapes = Shapes(custom, studio)
    pieces, missing, s = [], collections.Counter(), 0
    found_steps = []
    for step in steps:
        found = []
        for c, M, ref in step:
            key = norm(ref)
            if not key.endswith(".dat"): key += ".dat" if key + ".dat" in library() or key + ".dat" in custom else ""
            sh = shapes.placed(key)
            if sh is None or not len(sh[0]):
                missing[ref] += 1; continue
            found.append((c, M, key))
        if found: found_steps.append(found)
    total = sum(map(len, found_steps)); big = sum(len(f) for f in found_steps if len(f) > SPLIT_OVER)
    if big * 2 > total:
        # Mostly one big pile of parts with no real steps (or steps in an odd order, such as a submodel's tower built
        # before the base under it): build the whole model from the bottom up, as a person would.
        groups = layers([x for f in found_steps for x in f], shapes)
    else:
        groups = [g for f in found_steps for g in (layers(f, shapes) if len(f) > SPLIT_OVER else [f])]
    for group in groups:
        pieces += [(s, c, M, key) for c, M, key in group]; s += 1
    if not pieces: raise BadFile("None of the parts in this file could be found in the part library.")
    used = sorted({p[3] for p in pieces})
    reach = max(np.abs(shapes.placed(k)[0]).max() for k in used)
    scale = min(50, int(32000 / max(reach, 1)))                        # positions are stored as 16-bit integers
    lots = sorted({(p[3], p[1]) for p in pieces}, key=lambda k: (k[1], k[0]))
    lot_of = {k: i for i, k in enumerate(lots)}
    qty = collections.Counter((p[3], p[1]) for p in pieces)
    order = sorted({p[0] for p in pieces}); step_no = {s: i for i, s in enumerate(order)}
    # world boxes of every part, for the pull-apart directions
    boxes = [world_box(shapes.placed(key), M) for _, _, M, key in pieces]
    way, under = ways_in(np.array(boxes), np.array([step_no[p[0]] for p in pieces]))
    bl = lambda k: info(k)[1] or k.removesuffix(".dat")
    warn = []
    if missing:
        n = sum(missing.values())
        warn.append(f"{n} part{'s' if n > 1 else ''} not shown (no 3D shape in the part library): "
                    + ", ".join(f"{r.removesuffix('.dat')}" + (f" ×{q}" if q > 1 else "") for r, q in missing.most_common(6))
                    + ("…" if len(missing) > 6 else ""))
    return {
        "meta": {"title": title, "subtitle": f"{len(pieces)} pieces", "converter": VERSION, **({"warnings": warn} if warn else {})},
        "scale": scale,
        "meshes": {k.removesuffix(".dat"): pack(shapes.placed(k), scale) for k in used},
        "colors": {c: {"name": color(c)[0], "rgba": list(color(c)[1])} for c in sorted({k[1] for k in lots})},
        "lots": [{"part": k.removesuffix(".dat"), "color": c, "qty": qty[(k, c)], "name": shapes.name(k), "bl": bl(k)} for k, c in lots],
        "pieces": [{"l": lot_of[(key, c)], "s": step_no[s], "d": way[i], "u": under[i],
                    "m": [round(float(v), 4) for v in (*M[:3, 3], *M[:3, :3].ravel())]}
                   for i, (s, c, M, key) in enumerate(pieces)],
    }


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    src = Path(sys.argv[1]); out = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix(".json")
    d = convert(src.read_bytes(), src.stem)
    out.write_text(json.dumps(d, separators=(",", ":")))
    print(f"{src.name}: {len(d['pieces'])} pieces, {len(d['lots'])} kinds, {1 + max(p['s'] for p in d['pieces'])} steps -> {out}")
    for w in d["meta"].get("warnings", []): print("warning:", w)
