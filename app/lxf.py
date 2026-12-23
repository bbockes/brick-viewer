"""lxf.py: a LEGO Digital Designer .lxf file -> LDraw model text, for convert.py.

An .lxf is a zip holding an .lxfml (XML) model: each part has an LDD design ID, LDD material IDs (colours) and a
4x3 transformation in LDD units, with y up. app/ldraw.xml (the community LDD <-> LDraw mapping, maintained by
Sylvain Sauvage, https://gitlab.com/sylvainls/lxf2ldr) gives each design ID its LDraw part file, each material its
LDraw colour, and each LDraw file a turn T and move t: where LDD's origin for the part sits in LDraw's part, in LDD
axes and units (a 1 x 1 plate's t is (0, -0.32, 0): LDD's origin is at the bottom of the part, LDraw's on top).

So the LDraw part goes where LDD's would, undone by that: rotation F (R T') F and position F (p - R T' t) * 25,
where R and p are the part's LDD rotation and position, T' is T inverted, F flips y and z (LDD's y is up, LDraw's
down) and 25 LDraw units make one LDD unit (a stud is 0.8 LDD units, 20 LDraw units). Checked on real LDD models:
read this way, no two plain plates, bricks or tiles overlap.

Steps come from the file's building instructions when it has them (LDD's building guide); otherwise there are none
and convert.py builds the model from the bottom up. Prints (decorations) are left out, as for other files.
Uses only numpy and the standard library, so it also runs in the browser.
"""
import io, re, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np

import convert

MAPPING = Path(__file__).resolve().parent / "ldraw.xml"
F = np.diag([1.0, -1.0, -1.0])
SCALE = 25.0
_map = None


def turn(axis, angle):
    """Rotation matrix for `angle` radians about `axis` (right-handed)."""
    k = np.asarray(axis, float); n = np.linalg.norm(k)
    if n < 1e-9 or abs(angle) < 1e-12: return np.eye(3)
    k /= n; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * (K @ K)


def mapping():
    """(materials {LDD id: LDraw colour}, parts {LDD id: [LDraw file, ...]}, moves {LDraw file: (T, t)}) from ldraw.xml.
    Where an LDD id is listed more than once, the last entry the LDraw library has wins (the file's own rule for import)."""
    global _map
    if _map is None:
        root = ET.parse(MAPPING).getroot()
        known_colors, known_parts = convert.colors(), convert.library()
        def last(pairs, known):
            out = {}
            for lego, ldraw in pairs:
                if lego is None or ldraw is None: continue
                if lego not in out or ldraw in known or out[lego] not in known: out[lego] = ldraw
            return out
        mats = last(((m.get("lego"), int(m.get("ldraw"))) for m in root.iter("Material") if (m.get("ldraw") or "").lstrip("-").isdigit()), known_colors)
        parts = {k: [v] for k, v in last(((b.get("lego"), convert.norm(b.get("ldraw") or "")) for b in root.iter("Brick")), known_parts).items()}
        for a in root.iter("Assembly"):
            files = [convert.norm(p.get("ldraw") or "") for p in a.iter("Part") if p.get("ldraw")]
            if a.get("lego") and files: parts[a.get("lego")] = files
        moves = {}
        for t in root.iter("Transformation"):
            try:
                f = convert.norm(t.get("ldraw") or "")
                moves[f] = (turn([float(t.get(k)) for k in ("ax", "ay", "az")], float(t.get("angle"))),
                            np.array([float(t.get(k)) for k in ("tx", "ty", "tz")]))
            except (TypeError, ValueError):
                continue
        _map = mats, parts, moves
    return _map


def read(data):
    """.lxf bytes -> LDraw model text (one line per part, 0 STEP between the building guide's steps)."""
    z = zipfile.ZipFile(io.BytesIO(data))
    info = next((i for i in z.infolist() if i.filename.lower().endswith(".lxfml")), None)
    if info is None: raise convert.BadFile("This .lxf file has no model inside.")
    if info.file_size > convert.MAX_LDR: raise convert.BadFile("The model inside this file is too large.")
    try: root = ET.fromstring(z.read(info))
    except ET.ParseError: raise convert.BadFile("The model inside this .lxf file couldn't be read.")
    mats, parts, moves = mapping()
    I3, Z3 = np.eye(3), np.zeros(3)
    lines = {}                      # part refID -> its LDraw lines, in file order
    for p in root.iter("Part"):
        bone = p.find("Bone")
        if bone is None: continue
        try:
            m = [float(v) for v in (bone.get("transformation") or "").split(",")]
            if len(m) != 12: continue
        except ValueError:
            continue
        R = np.array(m[:9]).reshape(3, 3).T; pos = np.array(m[9:12])       # LXFML lists the rotation column by column
        design = re.split(r"[;,]", p.get("designID") or "")[0].strip()
        first = re.split(r"[,:]", p.get("materials") or "")[0].strip()
        col = mats.get(first, 16)
        out = []
        for f in parts.get(design, [design + ".dat"]):
            T, t = moves.get(f, (I3, Z3))
            Rl = R @ T.T
            L = F @ Rl @ F; o = F @ (pos - Rl @ t) * SCALE
            num = lambda v: "0" if abs(v) < 1e-6 else f"{v:.6g}"
            out.append(f"1 {col} " + " ".join(num(v) for v in (*o, *L.ravel())) + f" {f}")
        lines[p.get("refID") or p.get("uuid") or str(len(lines))] = out
    if not lines: raise convert.BadFile("The model in this file is empty.")
    steps, used = [], set()
    guide = root.find("BuildingInstructions/BuildingInstruction")
    if guide is not None:
        for st in guide.iter("Step"):
            refs = [r.get("partRefID") or r.get("partRef") for r in st.findall("PartRef")]
            step = [ln for r in refs if r in lines and r not in used for ln in lines[r]]
            used.update(refs)
            if step: steps.append(step)
    rest = [ln for r, ls in lines.items() if r not in used for ln in ls]
    if rest: steps.append(rest)
    name = re.sub(r"\s+", " ", root.get("name") or "").strip() or "model"
    return f"0 {name}\n" + "\n0 STEP\n".join("\n".join(s) for s in steps) + "\n"
