"""studmap.py MODEL.ldr W [W2 ...]: top-down map of upward studs whose base is at height W (plates).
   Each stud shows the number of the part it belongs to, then + if a part above is joined to it.
   u runs across (-13 to 13), v down the page (front at the top)."""
import sys, collections, numpy as np, check, security as S
from brickscape.core.snaps import _axis
b = check.load(sys.argv[1]); snaps, J = S.all_joints(b)
used = collections.defaultdict(set)
for i, a, j, c, t in J: used[i].add(a); used[j].add(c)
U = range(-13, 14)
for W in map(float, sys.argv[2:]):
    g = {}
    for i, Sn in enumerate(snaps):
        for a, s in enumerate(Sn):
            d, _ = _axis(s)
            if s.gender == "M" and S.studlike(s) and d[1] < -.99 and abs(-s.pos[1] / 8 - W) < .3:
                k = (int(np.floor(s.pos[0] / 20)), int(np.floor(s.pos[2] / 20)))
                g[k] = f"{i:3d}" + ("+" if a in used[i] else " ")
    rows = [v for v in range(-18, 15) if any((u, v) in g for u in U)]
    print(f"\nw={W:g}      " + "".join(f"{u:4d}" for u in U))
    for v in rows: print(f"v={v:4d}   " + "".join(g.get((u, v), "   .") for u in U))
