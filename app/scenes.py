"""A scene is several models on one canvas: scenes/ID/scene.json lists the models and where each sits.

    {"title": "...", "models": [{"id": "falcon-75192", "x": 0, "y": 0, "z": 0, "yaw": 0}, ...]}

x, y, z are shifts in LDraw units (y points down) and yaw is degrees about the model's own centre.
build() returns one model.json in the viewer's format with every model's pieces moved into place, each piece tagged
with its model number (`g`) and meta.groups saying where each model is. A model's y may be null: the viewer then
rests it on the floor itself and saves the result.
"""
import json, math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENES = ROOT / "scenes"
ID = re.compile(r"^s-[A-Za-z0-9_-]{1,40}$")
GAP = 120      # space between models when one is added, in LDraw units


def scene_file(sid):
    f = SCENES / sid / "scene.json" if ID.match(sid or "") else None
    return f if f and f.is_file() else None


def read(sid):
    return json.loads(scene_file(sid).read_text())


def write(sid, s):
    f = SCENES / sid / "scene.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(s, indent=1))
    tmp.replace(f)


def centre(d):
    xs = [p["m"][0] for p in d["pieces"]]; zs = [p["m"][2] for p in d["pieces"]]
    return (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2


def extent(d):
    xs = [p["m"][0] for p in d["pieces"]]; zs = [p["m"][2] for p in d["pieces"]]
    return min(xs), max(xs), min(zs), max(zs)


def place(d, c, t, yaw):
    """The pieces of model d turned `yaw` degrees about its centre c and shifted by t = (x, y, z)."""
    a = math.radians(yaw); co, si = math.cos(a), math.sin(a)
    R = ((co, 0, si), (0, 1, 0), (-si, 0, co))
    out = []
    for p in d["pieces"]:
        m = p["m"]; v = (m[0] - c[0], m[1], m[2] - c[1])
        pos = [sum(R[i][j] * v[j] for j in range(3)) for i in range(3)]
        pos = [round(pos[0] + c[0] + t[0], 3), round(pos[1] + t[1], 3), round(pos[2] + c[1] + t[2], 3)]
        mat = [round(sum(R[i][k] * m[3 + k * 3 + j] for k in range(3)), 4) for i in range(3) for j in range(3)]
        q = dict(p); q["m"] = pos + mat
        out.append(q)
    return out


def build(s, load):
    """Merge the scene's models. load(id) returns a model dict, or None if it is gone."""
    meshes, colors, lots, idx, pieces, groups = {}, {}, [], {}, [], []
    step0 = 0
    for g, e in enumerate(s["models"]):
        d = load(e["id"])
        if d is None: continue
        c = centre(d)
        y = e.get("y")
        for k, v in d["meshes"].items(): meshes.setdefault(k, v)
        for k, v in d["colors"].items(): colors.setdefault(k, v)
        lm = {}
        for i, l in enumerate(d["lots"]):
            k = (l["part"], l["color"])
            if k in idx: lots[idx[k]]["qty"] += l["qty"]
            else: idx[k] = len(lots); lots.append(dict(l))
            lm[i] = idx[k]
        base = len(pieces)
        for q in place(d, c, (e.get("x", 0), y or 0, e.get("z", 0)), e.get("yaw", 0)):
            q["l"] = lm[q["l"]]; q["s"] += step0; q["u"] = [u + base for u in q.get("u", [])]; q["g"] = g
            pieces.append(q)
        step0 = 1 + max(p["s"] for p in pieces)
        groups.append({"id": e["id"], "title": d["meta"].get("title", e["id"]), "x": e.get("x", 0), "y": y, "z": e.get("z", 0),
                       "yaw": e.get("yaw", 0), "c": list(c), "n": len(d["pieces"])})
    first = load(s["models"][0]["id"]) if s["models"] else {"scale": 50}
    return {"meta": {"title": s.get("title", "Scene"), "subtitle": f"{len(pieces)} pieces, {len(groups)} models",
                     "key": s.get("key", ""), "scene": s.get("key", ""), "groups": groups},
            "scale": first["scale"], "meshes": meshes, "colors": colors, "lots": lots, "pieces": pieces}


def beside(s, load):
    """x and z for a model about to be added: just right of everything already on the canvas, centred in depth."""
    x1 = z0 = z1 = None
    for e in s["models"]:
        d = load(e["id"])
        if d is None: continue
        a, b, c0, c1 = extent(d)
        cx, cz = centre(d)
        hi = b + e.get("x", 0)
        x1 = hi if x1 is None else max(x1, hi)
        z0 = c0 + e.get("z", 0) if z0 is None else min(z0, c0 + e.get("z", 0))
        z1 = c1 + e.get("z", 0) if z1 is None else max(z1, c1 + e.get("z", 0))
    return x1, (z0 + z1) / 2 if z0 is not None else 0
