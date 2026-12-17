"""export.py MODEL: MODEL/model.ldr -> MODEL/<name>.io for Studio, then that .io -> MODEL/model.json for the guide.

Reading the guide's data back from the .io file keeps the guide and the Studio file identical. Every
check runs again first (parts budget, build order, seating and strength); nothing is written if one fails.
A free model (no set: see budget.py) also gets a shopping list: bricklink-wanted-list.xml, to upload
to a BrickLink wanted list, and parts-list.md.
"""
import base64, collections, json, os, sys
import _env
D = _env.model_dir(sys.argv[1]); NAME = os.path.basename(D); os.chdir(D)
PREVIEW = "--preview" in sys.argv   # dev loop: model.json straight from model.ldr, no .io, failures reported not fatal
import numpy as np, server, check, check_order, budget
meta = json.load(open("meta.json"))
if PREVIEW:
    class _P:
        def __init__(s, q): s.ref, s.color, s.pos, s.rot, s.step = q.part, q.color, np.array(q.M[:3]), np.array(q.M[3:]).reshape(3, 3), q.step
    pl = [_P(q) for q in check.load("model.ldr").pieces]
else:
    server.convert_model("model.ldr", NAME + ".io", overwrite=True)
    io = server.Model.load(NAME + ".io"); pl = io.subs[0].placements()
BUD = budget.Budget(D)
key = lambda p: (p.ref.lower().removesuffix(".dat"), p.color)
used = collections.Counter(map(key, pl))
over = BUD.over(used)
assert PREVIEW or not over, over
inv = {k: BUD.lot(*k) for k in used}
bad, dirs, b = check_order.run("model.ldr"); assert PREVIEW or not bad, bad
from brickscape import validate as V
nbr = collections.defaultdict(set)
for i, j in V.connections(b)[0]: nbr[i].add(j); nbr[j].add(i)
import security
_, seat, weak = security.run("model.ldr"); assert PREVIEW or (not seat and not weak), (seat, weak)
steps = json.load(open("steps.json")); order = sorted({p.step for p in pl})
assert len(order) == len(steps) and len(pl) == len(b.pieces), (len(order), len(steps))
assert all(key(p) == (q.part, q.color) and np.allclose(p.pos, q.M[:3], atol=.01) for p, q in zip(pl, b.pieces))

def lines(ref, M=np.eye(4), depth=0, cond=None):
    """Hard edges (LDraw type 2 lines) of a part; outline lines of curved faces (type 5) go in cond."""
    f = server.lib_index().get(server.norm_ref(ref)); out = []
    if f is None or depth > 14: return out
    for ln in open(f, encoding="utf-8-sig", errors="replace"):
        t = ln.split()
        if not t: continue
        if t[0] == "1" and len(t) >= 15:
            v = list(map(float, t[2:14])); S = np.eye(4); S[:3, :3] = np.array(v[3:]).reshape(3, 3); S[:3, 3] = v[:3]
            out += lines(" ".join(t[14:]), M @ S, depth + 1, cond)
        elif t[0] == "2" and len(t) >= 8:
            out.append(np.array(list(map(float, t[2:8]))).reshape(2, 3) @ M[:3, :3].T + M[:3, 3])
        elif t[0] == "5" and len(t) >= 14 and cond is not None:
            cond.append(np.array(list(map(float, t[2:14]))).reshape(4, 3) @ M[:3, :3].T + M[:3, 3])
    return out
def b64(a): return base64.b64encode(a.tobytes()).decode()
def mesh(ref):
    V, _ = server._lib_geo.tris(ref, True); V = V.astype(float)
    n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); a = np.linalg.norm(n, axis=1); V, n, a = V[a > 1e-6], n[a > 1e-6], a[a > 1e-6]
    u = n / a[:, None]; q = np.round(V * 50).astype(int)
    at = collections.defaultdict(list)
    for t in range(len(V)):
        for c in range(3): at[tuple(q[t, c])].append(t)
    verts, idx = {}, []
    for t in range(len(V)):           # smooth normals inside a 32 degree crease
        for c in range(3):
            k = tuple(q[t, c]); ts = np.array(at[k]); d = u[ts] @ u[t]; w = (np.abs(d) > .848) * np.sign(d) * a[ts]
            s = (u[ts] * w[:, None]).sum(0); s = np.round(s / np.linalg.norm(s) * 120).astype(int)
            idx.append(verts.setdefault((*k, *s), len(verts)))
    C = []; A = np.array(list(verts)); E = np.array(lines(ref, cond=C)).reshape(-1, 3); C = np.array(C).reshape(-1, 3)
    assert len(A) < 65536 and abs(A[:, :3]).max() < 32767
    return {"p": b64(A[:, :3].astype("<i2")), "n": b64(A[:, 3:].astype("i1")), "i": b64(np.array(idx, "<u2")), "e": b64(np.round(E * 50).astype("<i2")), "k": b64(np.round(C * 50).astype("<i2"))}
refs = sorted({key(p)[0] for p in pl}); lots = sorted(used, key=lambda k: (k[1], k[0]))
col = {k[1]: {"name": inv[k]["color_name"], "rgba": server.color_rgba(k[1])} for k in lots}
PREF = ("above", "below", "front", "back", "right", "left")
DV = {"above": (0, -1, 0), "below": (0, 1, 0), "front": (0, 0, -1), "back": (0, 0, 1), "right": (1, 0, 0), "left": (-1, 0, 0)}
way = [next((d for d in PREF if d in dirs[i]), "above") for i in range(len(pl))]
def under(i):
    """Earlier parts this one attaches to, on the far side of its way in (what it is pulled away from)."""
    o = np.array(b.pieces[i].M[:3]); v = np.array(DV[way[i]])
    earlier = [j for j in nbr[i] if (b.pieces[j].step, j) < (b.pieces[i].step, i)]
    return sorted(j for j in earlier if (np.array(b.pieces[j].M[:3]) - o) @ v < -1) or sorted(earlier)
data = {"meta": {k: meta[k] for k in ("title", "subtitle", "key") if k in meta}, "scale": 50, "meshes": {r: mesh(r + ".dat") for r in refs}, "colors": col, "steps": steps,
        "lots": [{"part": k[0], "color": k[1], "qty": used[k], **({"have": inv[k]["have"]} if inv[k]["have"] is not None else {}),
                  "name": inv[k]["name"], "bl": inv[k]["bricklink"]} for k in lots],
        "pieces": [{"l": lots.index(key(p)), "s": order.index(p.step), "d": way[i], "u": under(i),
                    "m": [round(float(v), 4) for v in (*p.pos, *p.rot.flatten())]} for i, p in enumerate(pl)]}
json.dump(data, open("model.json", "w"), separators=(",", ":"))
print("pieces", len(pl), "lots", len(lots), "steps", len(steps), "model.json KB", os.path.getsize("model.json") // 1024)
if PREVIEW:
    nm = lambda i: f"{b.pieces[i].part}#{i}(step {b.pieces[i].step + 1})"
    _, _, r = check.report("model.ldr", False)
    probs = (list(over) + ["collision " + c for c in r["collisions"]] + ["not connected " + c for c in r["not_connected"]] + bad
             + [f"seating: {nm(i)} {why}" for i, why in sorted(seat.items())]
             + [f"strength: {x} joint(s) hold " + ", ".join(map(nm, side[:6])) for x, side in weak])
    print("preview:", "all checks pass" if not probs else f"{len(probs)} problem(s)", *probs[:12], sep="\n  ")
    sys.exit(0)
if BUD.free:
    xml, md, nocol = BUD.wanted_list(used)
    open("bricklink-wanted-list.xml", "w").write(xml)
    open("parts-list.md", "w").write(f"# {meta.get('title', NAME)}: parts list\n\n{len(pl)} pieces in {len(lots)} kinds.\n\n" + md)
    print(f"free build: {len(pl)} pieces in {len(lots)} kinds -> bricklink-wanted-list.xml, parts-list.md")
    if nocol: print("no BrickLink colour for:", nocol)
else:
    total = sum(i["qty"] for i in BUD.inv.values()); print(f"uses {len(pl)} of the set's {total} pieces ({len(pl) / total:.0%}), {len(lots)} of {len(BUD.inv)} lots")
print("over budget (recounted from .io):", over); print("ways in:", collections.Counter(p["d"] for p in data["pieces"]))
print("parts per step:", [sum(p["s"] == s for p in data["pieces"]) for s in range(len(steps))])
