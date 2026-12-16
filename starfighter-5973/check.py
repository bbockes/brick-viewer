"""check.py MODEL.ldr [--no-budget]: parts budget, collisions, connections, build order."""
import collections, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["LDRAW_LIBRARY_PATH"] = "/Applications/Studio 2.0/ldraw"
os.environ["BRICKSCAPE_DATA"] = os.path.join(HERE, "checker", "data")
sys.path.insert(0, os.path.join(HERE, "checker"))
from brickscape.core.brick import Build
from brickscape import validate as V

def load(path):
    b, step = Build("m"), 0
    for ln in open(path, encoding="utf-8-sig"):
        t = ln.split()
        if t[:2] == ["0", "STEP"]: step += 1
        elif len(t) >= 15 and t[0] == "1":
            p = b.raw(t[14].lower().removesuffix(".dat"), int(t[1]), tuple(map(float, t[2:14]))); p.step = step
    return b

def budget(b):
    inv = {(i["part"], i["color"]): i["qty"] for i in json.load(open(os.path.join(HERE, "inventory.json")))}
    used = collections.Counter((p.part, p.color) for p in b.pieces)
    return [f"{k[0]} colour {k[1]}: used {n}, have {inv.get(k, 0)}" for k, n in used.items() if n > inv.get(k, 0)]

def recess_fit(b, i, j):
    """Round 2x2 plate seated in the open front of a 30360 cylinder. The checker's ray-cast fills that
    hollow by mistake; the real mesh is empty to radius 25.9 there (plate radius 20; 1x1 rounds on it reach 24.2), studs aside."""
    import numpy as np
    a, c = b.pieces[i], b.pieces[j]
    if a.part != "30360": a, c = c, a
    if a.part != "30360" or c.part not in ("4032a", "6141"): return False
    R = np.array(a.M[3:]).reshape(3, 3); d = R.T @ (np.array(c.M[:3]) - np.array(a.M[:3]))
    axis = R.T @ np.array(c.M[3:]).reshape(3, 3)[:, 1]          # plate's down axis points into the engine
    return bool(np.hypot(d[0], d[1]) < (.1 if c.part == "4032a" else 14.2) and axis[2] > .999 and d[2] <= -43.9)

def report(path, use_budget=True):
    b = load(path); r = V.validate(b, source=None); edges, _ = V.connections(b)
    joined = {e for e, t in edges.items() if t != "stud"}
    r["checks"]["collisions"] = [f"{b.pieces[i].part}#{i} x {b.pieces[j].part}#{j}" for i, j in V.collisions(b, joined) if not recess_fit(b, i, j)]
    deg = collections.Counter(i for e in edges for i in e)
    out = {"pieces": len(b.pieces), **r["checks"], "connections": r["connections"], "no_data": r["no_connection_data"]}
    if use_budget: out["over_budget"] = budget(b)
    out["single_joint"] = sum(1 for i in range(len(b.pieces)) if deg[i] == 1)
    return b, edges, out

if __name__ == "__main__":
    b, edges, r = report(sys.argv[1], "--no-budget" not in sys.argv)
    for k, v in r.items(): print(f"{k}: {v}")
    bad = sum(len(r.get(k, [])) for k in ("parts", "rotations", "duplicates", "collisions", "not_connected", "over_budget"))
    print("PASS" if not bad else f"FAIL ({bad})"); sys.exit(bool(bad))
