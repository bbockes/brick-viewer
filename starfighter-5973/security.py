"""security.py MODEL.ldr: is every part, and every group of parts, held firmly?

The basic checker only asks whether a part touches at least one connection. That passed parts
that were half off their support. This adds two stricter rules:

  seating   Each part needs one fully used face: all its studs on top, all its holes underneath
            (at any height), or all the studs on one side, are joined to other parts.
            Large faces may leave a third unused if at least 4 are joined. A 2x2 plate held by
            2 of its 4 studs fails, and so does a 1x3 slope held at one end.
  strength  Splitting the model anywhere must break enough joints for the weight of the piece
            that comes off: 1 for a part with a single stud, 2 up to the volume of three 1x1
            bricks, 3 up to twelve, and 4 for anything heavier. Studs count 1, pins and axles 2, clips
            and bars 1. Every possible split is checked with a Gomory-Hu cut tree.
"""
import collections, sys
import numpy as np
import check
from brickscape import validate as V
from brickscape.core.snaps import match, _axis
from brickscape.core import geom

WEIGHT = {"stud": 1, "pin": 2, "hinge": 2, "clip": 1, "bar": 1, "round": 1, "generic": 1, "ball": 1}


def studlike(s):
    """A stud, or the hole a stud goes into: the joints that seating counts."""
    return s.kind == "cyl" and s.secs and abs(s.secs[0][1] - 6) < 0.75


def all_joints(b):
    """Every pair of matched connection points: [(i, a, j, c, type)], a and c index snaps[i], snaps[j]."""
    snaps = []
    for p in b.pieces:
        S, had = V._world_snaps(p)
        if not had:                  # no shadow data: the outline-based guess can put some studs of
            planes = collections.defaultdict(list)   # one face at two heights (3660), so line them up
            for s in S:
                if s.gender == "M" and studlike(s): planes[tuple(np.round(_axis(s)[0], 2))].append(s)
            for d, ss in planes.items():
                d = np.array(d); lo = max(float(s.pos @ d) for s in ss)   # outermost
                for s in ss: s.pos = s.pos - d * (float(s.pos @ d) - lo)
        snaps.append(S)
    cell = collections.defaultdict(list)
    for i, S in enumerate(snaps):
        for a, s in enumerate(S):
            d, (u0, u1) = _axis(s)
            for q in np.linspace(u0, u1, max(2, int((u1 - u0) / 4) + 1)):
                cell[tuple(((s.pos + d * q) // 10).astype(int))].append((i, a))
    out, seen = [], set()
    for c, ks in cell.items():
        near = [k for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for k in cell.get((c[0] + dx, c[1] + dy, c[2] + dz), ())]
        for i, a in ks:
            for j, c2 in near:
                if j <= i or (i, a, j, c2) in seen: continue
                seen.add((i, a, j, c2))
                t = match(snaps[i][a], snaps[j][c2])
                if t: out.append((i, a, j, c2, t))
    return snaps, out


def seating(b, snaps, joints):
    """-> {part index: best face text} for parts without one fully used face."""
    used = collections.defaultdict(set); other = collections.Counter()
    for i, a, j, c, t in joints:
        if t == "stud": used[i].add(a); used[j].add(c)
        else: other[i] += WEIGHT[t]; other[j] += WEIGHT[t]
    bad = {}
    for i, S in enumerate(snaps):
        faces = collections.defaultdict(list)
        for a, s in enumerate(S):
            if studlike(s):
                d, _ = _axis(s)
                # holes underneath count together whatever their height (a part whose underside
                # steps up a plate is not resting there); studs count per level
                faces[(s.gender, *np.round(d, 2), 0 if s.gender == "F" else round(float(s.pos @ d)))].append(a)
        if other[i] >= 2 or not faces: continue        # held by pins or axles, or has no studs
        best = (0, 1)
        for f in faces.values():
            spots = {tuple(np.round(snaps[i][a].pos, 1)) for a in f}
            e = len({tuple(np.round(snaps[i][a].pos, 1)) for a in f if a in used[i]}); t = len(spots)
            ok = e == t or (e >= 4 and e * 3 >= t * 2)
            if ok: break
            if e / t > best[0] / best[1]: best = (e, t)
        else:
            bad[i] = f"{best[0]} of {best[1]} on its best face"
    return bad


def gomory_hu(n, w):
    """Gusfield: cut tree as (parent, weight) for nodes 1..n-1."""
    adj = [dict() for _ in range(n)]
    for (i, j), x in w.items(): adj[i][j] = adj[i].get(j, 0) + x; adj[j][i] = adj[j].get(i, 0) + x
    def maxflow(s, t):
        F = collections.defaultdict(int); total = 0
        while True:
            prev, q = {s: None}, [s]
            for u in q:
                for v, cap in adj[u].items():
                    if v not in prev and cap - F[(u, v)] > 0: prev[v] = u; q.append(v)
                if t in prev: break
            if t not in prev:
                return total, set(prev)
            path, v = [], t
            while prev[v] is not None: path.append((prev[v], v)); v = prev[v]
            f = min(adj[u][v] - F[(u, v)] for u, v in path)
            for u, v in path: F[(u, v)] += f; F[(v, u)] -= f
            total += f
    parent, fl = [0] * n, [0] * n
    for s in range(1, n):
        t = parent[s]; fl[s], side = maxflow(s, t)
        for k in range(s + 1, n):
            if k in side and parent[k] == t: parent[k] = s
    return parent, fl


def volume(i, b, cache={}):
    """Solid volume of a part in 1x1-brick units (20 x 20 x 24 LDU), from the collision boxes."""
    p = b.pieces[i]
    if p.part not in cache:
        c, h, R = geom.world_boxes(p.part, p.M)
        cache[p.part] = float(np.sum(8 * np.prod(np.asarray(h), axis=1))) / 9600 if len(h) else 0.1
    return cache[p.part]


def need(parts, b, snaps):
    """Joints a piece needs: more for heavier pieces, since they lever harder on their joints."""
    if len(parts) == 1:
        i = next(iter(parts)); faces = collections.Counter()
        for s in snaps[i]:
            if studlike(s): d, _ = _axis(s); faces[(s.gender, *np.round(d, 2), round(float(s.pos @ d)))] += 1
        if max(faces.values(), default=1) == 1: return 1
    v = sum(volume(i, b) for i in parts)
    return 2 if v <= 3 else 3 if v <= 12 else 4


def strength(b, snaps, joints):
    n = len(b.pieces); w = collections.Counter()
    for i, a, j, c, t in joints: w[(i, j)] += WEIGHT[t]
    parent, fl = gomory_hu(n, w)
    kids = collections.defaultdict(list)
    for s in range(1, n): kids[parent[s]].append(s)
    def sub(s):
        out, todo = set(), [s]
        while todo: x = todo.pop(); out.add(x); todo += kids[x]
        return out
    bad = []
    for s in range(1, n):
        a = sub(s); side = a if len(a) * 2 <= n else set(range(n)) - a
        if fl[s] < need(side, b, snaps): bad.append((fl[s], sorted(side)))
    return w, sorted(bad, key=lambda x: (len(x[1]), x[0]))


def run(path):
    b = check.load(path); snaps, joints = all_joints(b)
    return b, seating(b, snaps, joints), strength(b, snaps, joints)[1]


if __name__ == "__main__":
    b, seat, weak = run(sys.argv[1])
    name = lambda i: f"{b.pieces[i].part}#{i}(step {b.pieces[i].step + 1})"
    for i, why in sorted(seat.items()): print("seating:", name(i), why)
    for x, side in weak:
        print(f"strength: {x} joint(s) hold", ", ".join(map(name, side[:8])) + (f" +{len(side) - 8} more" if len(side) > 8 else ""))
    print("PASS" if not seat and not weak else f"FAIL (seating {len(seat)}, strength {len(weak)})")
    sys.exit(bool(seat or weak))
