"""Every step: parts attach to what is already built, and each part can slide into place from some side."""
import sys, numpy as np, check
from brickscape import validate as V
from brickscape.core import geom
DIRS = {"above": (0,-1,0), "below": (0,1,0), "front": (0,0,-1), "back": (0,0,1), "right": (1,0,0), "left": (-1,0,0)}
SLIDERS = {"32062", "4274", "2780", "32002", "6558"}   # axles and pins whose length runs along local x
REACH = 190   # how far a part travels to be clear: about ten studs, room for a hand
def along_axle(b, i, j, d, joined):
    """Axle or pin sliding along its own hole (either part may be the one that moves)."""
    if (min(i, j), max(i, j)) not in joined: return False
    for k in (i, j):
        if b.pieces[k].part in SLIDERS: return abs(np.array(b.pieces[k].M[3:]).reshape(3, 3)[:, 0] @ d) > .999
    return False
clipped = set()
def path_free(b, i, placed, d, boxes, joined):
    c, h, R = boxes[i]; d = np.array(d, float)
    for t in (5, 9, 14, 20, 28, 40, 55, 75, 100, 140, REACH):
        for j in placed:
            q, p = b.pieces[j], b.pieces[i]
            lo, hi = np.array(p.lo) + d*t, np.array(p.hi) + d*t
            if not all(lo[k] + 1 < q.hi[k] and q.lo[k] + 1 < hi[k] for k in range(3)): continue
            if check.recess_fit(b, i, j) and abs(d[2]) == 1: continue
            if along_axle(b, i, j, d, joined) or (min(i, j), max(i, j)) in clipped: continue
            if geom.collide((c + d*t, h, R), boxes[j]): return False
    return True
def joint_axes(b, i, others):
    """Axes of the studs, pins and axles that join part i to parts already placed."""
    from brickscape.core.snaps import match, _axis
    mine, out = V._world_snaps(b.pieces[i])[0], []
    for j in others:
        for s2 in V._world_snaps(b.pieces[j])[0]:
            for s in mine:
                if np.abs(s.pos - s2.pos).max() < 130 and match(s, s2) in ("stud", "pin"): out.append(_axis(s)[0])
    return out
def run(path):
    b = check.load(path); edges, _ = V.connections(b); n = len(b.pieces)
    adj = {i: set() for i in range(n)}
    for i, j in edges: adj[i].add(j); adj[j].add(i)
    joined = {e for e, t in edges.items() if t == 'pin'}
    clipped.clear(); clipped.update(e for e, t in edges.items() if t in ("clip", "bar"))   # clips snap on from the side
    boxes = [geom.world_boxes(p.part, p.M) for p in b.pieces]
    bad, dirs, placed = [], {}, []
    for s in sorted({p.step for p in b.pieces}):
        new = [i for i in range(n) if b.pieces[i].step == s]
        grp = set(placed) or {new[0]}; todo = list(grp)
        ok = set(placed) | set(new)
        while todo:
            for k in adj[todo.pop()]:
                if k in ok and k not in grp: grp.add(k); todo.append(k)
        bad += [f"step {s}: {b.pieces[i].part}#{i} not attached yet" for i in new if i not in grp]
        for i in new:
            free = [k for k, d in DIRS.items() if path_free(b, i, placed, d, boxes, joined)]
            ax = joint_axes(b, i, [j for j in adj[i] if j in placed])
            if ax: free = [k for k in free if all(abs(np.array(DIRS[k]) @ a) > .99 for a in ax)]
            if not free: bad.append(f"step {s}: {b.pieces[i].part}#{i} has no clear way in")
            dirs[i] = free; placed.append(i)
    return bad, dirs, b
if __name__ == "__main__":
    bad, dirs, b = run(sys.argv[1])
    print(*bad, sep="\n"); print("steps", len({p.step for p in b.pieces}), "parts", len(b.pieces)); print("PASS" if not bad else f"FAIL ({len(bad)})")
