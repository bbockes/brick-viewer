"""shape.py: sculpt a shape, then fill it with bricks.

A Shape is a set of brick-sized cells (u, v, course): u, v in studs, course = 3 plates up from
the shape's base height w0. Build it from solids, in studs (a course is 1.2 studs tall):

    body = Shape(w0=40)
    body.tube([(10, 8, 0), (9, 8, 6), (6, 8, 9)], [2.5, 2, 1.5])   # points (u, v, height), radii
    body.ball((10, 8, 3), (3, 2.5, 3))                             # centre, radii
    body.box((0, 0, 0), (4, 2, 2))                                 # min corner, size
    body.cut(other)                                                # remove another shape's cells
    fill(k, body, RED, belly=lambda u, v, c: DKRED if v < 6 else None)

fill() lays bricks course by course, from the bottom. Every brick must sit fully on the course
below (or the ground), or be fully covered by the course above, which is what the seating check
asks; cells that can't be held either way are dropped. Courses alternate direction so joints
overlap. cap() then rounds the top: a 1x1 cheese slope on each exposed edge stud, facing out.
"""
import collections, random
import numpy as np
from kit import F, B, L, R

COURSE = 1.2          # a brick is 1.2 studs tall
SIZES = [("3007", 2, 8), ("2456", 2, 6), ("3001", 2, 4), ("3008", 1, 8), ("3009", 1, 6),
         ("3002", 2, 3), ("3010", 1, 4), ("3003", 2, 2), ("3622", 1, 3), ("3004", 1, 2)]
# No 1x1 bricks: a column of them hangs on single studs, which the strength check rightly fails.
# A cell only a 1x1 could fill is left empty.


class Shape:
    def __init__(self, w0=0, cells=None):
        self.w0 = w0
        self.cells = set(cells or ())

    def _add(self, lo, hi, inside):
        for u in range(int(np.floor(lo[0])), int(np.ceil(hi[0])) + 1):
            for v in range(int(np.floor(lo[1])), int(np.ceil(hi[1])) + 1):
                for c in range(max(0, int(np.floor(lo[2] / COURSE))), int(np.ceil(hi[2] / COURSE)) + 1):
                    if inside(np.array([u + .5, v + .5, (c + .5) * COURSE])):
                        self.cells.add((u, v, c))
        return self

    def ball(self, centre, radii):
        """Ellipsoid. centre (u, v, h) and radii in studs (h measured up from w0)."""
        c, r = np.array(centre, float), np.array(radii, float)
        return self._add(c - r, c + r, lambda p: (((p - c) / r) ** 2).sum() <= 1)

    def box(self, lo, size):
        lo, size = np.array(lo, float), np.array(size, float)
        return self._add(lo, lo + size, lambda p: np.all(p >= lo) and np.all(p <= lo + size))

    def tube(self, points, radii, squash=(1, 1, 1)):
        """A rounded tube through points, radius changing linearly from point to point. squash
        scales the cross-section per axis (u, v, h), e.g. (1, .6, 1) for a body flatter side to side."""
        pts, rad, sq = np.array(points, float), np.array(radii, float), np.array(squash, float)
        for a in range(len(pts) - 1):
            p0, p1, r0, r1 = pts[a], pts[a + 1], rad[a], rad[a + 1]
            n = max(2, int(np.linalg.norm(p1 - p0) * 2) + 1)
            for t in np.linspace(0, 1, n):
                self.ball(p0 + (p1 - p0) * t, (r0 + (r1 - r0) * t) * sq)
        return self

    def cut(self, other):
        self.cells -= other.cells if isinstance(other, Shape) else set(other)
        return self

    def union(self, other):
        self.cells |= other.cells
        return self

    def top(self):
        """Cells with nothing above them in this shape."""
        return {(u, v, c) for u, v, c in self.cells if (u, v, c + 1) not in self.cells}


def _plan(S, w0, ground, support, color, belly, fixed=(), variant=(0, 0)):
    """Bricks for the cells S, bottom up: [(course, part, color, u, v, face, cells)]. fixed: bricks
    given in advance (same form), built in their course before the filler's own.

    Each free cell takes the best brick that fits, judged like a bricklayer: two-wide before
    one-wide, bigger before smaller, and most bricks bridged in the course below. Odd courses are
    laid from the opposite corner, so their joints fall away from the course below. variant
    (parity, order) shifts which courses flip and whether rows or columns are scanned first."""
    out, done, owner = list(fixed), set(), {}
    for i, f in enumerate(fixed):
        for u, v in f[6]: done.add((u, v, f[0])); owner[(u, v, f[0])] = i
    rng = random.Random(variant) if isinstance(variant, int) else None
    for c in sorted({c for _, _, c in S} | {f[0] for f in fixed}):
        if rng: flip, rows = rng.choice((1, -1)), rng.random() < .5
        else: flip, rows = (-1 if (c + variant[0]) % 2 else 1), variant[1] == 0
        order = (lambda t: (flip * t[1], flip * t[0])) if rows else (lambda t: (flip * t[0], flip * t[1]))
        layer = sorted(((u, v) for u, v, cc in S if cc == c and (u, v, c) not in done), key=order)
        free = set(layer)

        def held(cs):
            below = all((c == 0 and ground) or (u, v, c - 1) in done or (u, v, c - 1) in support for u, v in cs)
            return below or all((u, v, c + 1) in S for u, v in cs)

        for u, v in layer:
            if (u, v) not in free: continue
            best = None
            for part, a, b in SIZES:
                for du, dv in {(a, b), (b, a)}:
                    cs = [(u + flip * i, v + flip * j) for i in range(du) for j in range(dv)]
                    if not all(x in free for x in cs) or not held(cs): continue
                    below = {owner[(x, y, c - 1)] for x, y in cs if (x, y, c - 1) in owner}
                    stacked = len(below) == 1 and sorted(out[next(iter(below))][6]) == sorted(cs)   # same footprint as the brick below
                    score = (min(du, dv), not stacked, len(below), du * dv)
                    if best is None or score > best[0]: best = (score, part, du, dv, cs)
            if best:
                _, part, du, dv, cs = best
                u0, v0 = min(x for x, _ in cs), min(y for _, y in cs)
                col = (belly(u0, v0, c) if belly else None) or color
                out.append((c, part, col, u0, v0, F if du >= dv else R, cs))
                free -= set(cs)
                for x, y in cs: done.add((x, y, c)); owner[(x, y, c)] = len(out) - 1
    return out, done


def _grounded(plan, ground, support):
    """Cells of the planned bricks that connect, brick to brick through studs, down to the ground
    or to the support cells; a brick hanging only from other unsupported bricks is left out."""
    at = {}
    for i, p in enumerate(plan):
        for u, v in p[6]: at[(u, v, p[0])] = i
    keep = {i for i, p in enumerate(plan) if (p[0] == 0 and ground) or any((u, v, p[0] - 1) in support for u, v in p[6])}
    todo = list(keep)
    while todo:
        p = plan[todo.pop()]
        for u, v in p[6]:
            for dc in (-1, 1):
                j = at.get((u, v, p[0] + dc))
                if j is not None and j not in keep: keep.add(j); todo.append(j)
    return {(u, v, plan[i][0]) for i in keep for u, v in plan[i][6]}


def _weak(plan, ground, support):
    """How badly the planned bricks fail the strength rule on their own (security.py's rule:
    a piece of v 1x1-brick volumes must be held by 2 joints up to 3, 3 up to 12, 4 above).
    Node 0 stands for the ground and everything already built."""
    import security
    at = {}
    for i, p in enumerate(plan):
        for u, v in p[6]: at[(u, v, p[0])] = i + 1
    w = collections.Counter()
    for i, p in enumerate(plan):
        for u, v in p[6]:
            j = at.get((u, v, p[0] - 1))
            if j: w[(j, i + 1)] += 1
            elif (p[0] == 0 and ground) or (u, v, p[0] - 1) in support: w[(0, i + 1)] += 1
    n = len(plan) + 1
    parent, fl = security.gomory_hu(n, w)
    kids = collections.defaultdict(list)
    for x in range(1, n): kids[parent[x]].append(x)
    vol = [10 ** 6] + [len(p[6]) for p in plan]
    total = sum(vol); bad = 0
    for x in range(1, n):
        sub, todo = set(), [x]
        while todo: y = todo.pop(); sub.add(y); todo += kids[y]
        v = sum(vol[y] for y in sub); v = min(v, total - v)
        req = 2 if v <= 3 else 3 if v <= 12 else 4
        bad += max(0, req - fl[x])
    return bad


def fill(k, shape, color, belly=None, section="Body", notes=None, taken=(), ground=True, fixed=(), tries=60):
    """Lay bricks through the shape, course by course. color is the default; belly(u, v, course)
    may return another colour for a cell (a brick takes its first cell's colour). taken: cells
    (u, v, course) already built by other parts, which count as support. notes(course) gives the
    step note. ground: course 0 rests on something solid (a base plate). fixed: special bricks
    placed by hand inside the shape, as (course, part, color, u, v, face, cells), e.g. a brick with
    side studs for a wing; the filler builds round them.

    Planning repeats until stable: a brick held only by the course above stays only if the
    course above really gets built. Returns the set of cells filled."""
    sup = set(taken); best = None
    # Try laying orders, four regular ones then random ones, and keep the best: most cells held,
    # then fewest strength failures, then fewest bricks. Stop early once one is fully strong.
    for variant in [(0, 0), (1, 0), (0, 1), (1, 1)] + list(range(tries)):
        S = set(shape.cells)
        for _ in range(12):
            plan, done = _plan(S, shape.w0, ground, sup, color, belly, fixed, variant)
            done = _grounded(plan, ground, sup)
            if done == S: break
            S = done
        key = (len(done), -_weak(plan, ground, sup), -len(plan))
        if best is None or key > best[0]: best = (key, plan, done)
        if best[0][1] == 0 and isinstance(variant, int) and len(done) >= len(shape.cells) * .97: break
    _, plan, done = best
    if best[0][1]: print(f"shape.fill: {section}: by its own estimate the best laying is {-best[0][1]} joint(s) short; ./rb check has the final say")
    courses = sorted({p[0] for p in plan})
    for c in courses:
        k.step(section, notes(c) if notes else
               f"Course {courses.index(c) + 1} of the {section.lower()}: bricks, longest first.")
        for cc, part, col, u, v, face, _ in plan:
            if cc == c: k.put(part, col, u, v, shape.w0 + 3 * c, face)
    return done


def cap(k, done, color, w0, section="Body", note="Round off the top edges with small slopes.", inner=None, skip=()):
    """On every stud left open on top of the filled cells: a cheese slope facing out at an edge,
    or inner (a part number, e.g. "3070b" tile) inside, if given. Returns the capped cells."""
    top = {(u, v, c) for u, v, c in done if (u, v, c + 1) not in done}
    k.step(section, note); out = set()
    over = {(u, v) for u, v, c in done}
    for u, v, c in sorted(top - set(skip), key=lambda t: (t[2], t[1], t[0])):
        if any((u, v, cc) in done for cc in range(c + 2, c + 12)): continue   # something arches over it
        side = [f for f, (du, dv) in ((F, (0, -1)), (B, (0, 1)), (L, (-1, 0)), (R, (1, 0)))
                if (u + du, v + dv, c) not in done and (u + du, v + dv, c + 1) not in done]
        if side:
            k.put("54200", color, u, v, w0 + 3 * c + 3, side[0]); out.add((u, v, c))
        elif inner:
            k.put(inner, color, u, v, w0 + 3 * c + 3); out.add((u, v, c))
    return out
