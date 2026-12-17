"""kit.py: a faster way to write a model's build.py.

    from kit import Builder, F, B, L, R
    k = Builder("Castle Dragon", __file__)
    k.step("Base", "Start with the big plate.")
    k.put("91405", DBG, 0, 0, 0)
    ...
    k.finish()

Builder.put places a part by its stud grid, not its outline: (u, v) is the min-corner stud cell
the part's holes sit on, w is the height of its underside in plates. A tooth plate, a plant or a
round brick lands on the stud you name, whatever its outline does. face is the way the part's
front points (a slope's low side, a tooth, side studs): F (-v), B (+v), L (-u) or R (+u).

Steps longer than Builder.max_step parts split into continuation steps on their own. finish()
writes model.ldr and steps.json, then (fix_order=True) moves any part the order check rejects:
one that is not attached yet goes to the next step, one with no clear way in goes earlier.

shape.py fills sculpted shapes with bricks; parts.py holds ready-made pieces (towers, spikes,
ground cover). Both place through a Builder.
"""
import json, os, re, subprocess, sys
from functools import lru_cache
import numpy as np
import _env
import lego
from lego import Model, Frame, world, P, F, B, L, R  # noqa: F401 (re-exported for build.py)

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = {F: np.array([0, 0, -1.]), B: np.array([0, 0, 1.]), L: np.array([-1., 0, 0]), R: np.array([1., 0, 0])}
UP = np.array([0, -1., 0])


def rot(face):
    """Rotation that turns a part's local -z (its front) towards face, studs up."""
    f = DIR[face]
    return np.column_stack([np.cross(UP, f), -UP, -f])


@lru_cache(None)
def grid(part):
    """The part's stud grid in its own frame: (cell centres (x, z) of its holes, underside y),
    from its connection data. None when it has no downward holes (then outline placement is used)."""
    from brickscape.core.snaps import part_snaps, _axis
    try:
        S = part_snaps(part)[0]
    except Exception:
        return None
    holes = [s for s in S if s.kind == "cyl" and s.secs and abs(s.secs[0][1] - 6) < .75
             and s.gender == "F" and abs(_axis(s)[0][1]) > .99]
    if not holes:
        return None
    xz = np.unique(np.round([(s.pos[0], s.pos[2]) for s in holes], 1), axis=0)
    return xz, max(float(s.pos[1]) for s in holes)


def cells(part, face, u, v):
    """The stud cells (u, v) a part's holes sit on when placed at (u, v) facing face."""
    g = grid(part)
    if g is None:
        return [(u, v)]
    M = rot(face); xz = np.array([M[[0, 2]][:, [0, 2]] @ c for c in g[0]])
    lo = xz.min(axis=0)
    return [(u + int(round((x - lo[0]) / 20)), v + int(round((z - lo[1]) / 20))) for x, z in xz]


class Builder:
    def __init__(self, title, build_file, max_step=8):
        self.title, self.here = title, os.path.dirname(os.path.abspath(build_file))
        self.parts = []      # [part, color, pos, M, step]
        self.steps = []      # [{"section", "note"}]
        self.max_step = max_step
        self.m = Model(title)          # for lego.Frame placements (Builder.frame)
        self._in_step = 0

    # -- steps ---------------------------------------------------------------------------------
    def step(self, section, note=""):
        """Start a building step. section groups steps in the guide; note is the instruction shown."""
        self.steps.append({"section": section, "note": note}); self._in_step = 0

    def _count(self):
        if not self.steps:
            self.step("Build")
        if self._in_step >= self.max_step:
            s = self.steps[-1]
            note = s["note"] if s["note"].startswith("More: ") else "More: " + s["note"]
            self.steps.append({"section": s["section"], "note": note}); self._in_step = 0
        self._in_step += 1
        return len(self.steps) - 1

    # -- placing -------------------------------------------------------------------------------
    def put(self, part, color, u, v, w=0, face=F):
        """Place part with its holes' min-corner cell at stud (u, v), underside at w plates."""
        M = rot(face); g = grid(part)
        if g is None:                              # no hole data: fall back to the outline
            fr = world(Model("tmp")); fr.put(part, color, u, v, w, face)
            _, pos, M, _ = fr.m.items[-1]
        else:
            xz = np.array([M[[0, 2]][:, [0, 2]] @ c for c in g[0]]); lo = xz.min(axis=0)
            pos = np.array([u * 20 + 10 - lo[0], -8 * w - g[1], v * 20 + 10 - lo[1]])
        self.parts.append([part, color, np.asarray(pos, float), np.asarray(M, float), self._count()])
        return self

    def put_raw(self, part, color, pos, M):
        """Place by LDraw position and rotation matrix."""
        self.parts.append([part, color, np.asarray(pos, float), np.asarray(M, float), self._count()])

    def frame(self, O, U, V, N):
        """A lego.Frame (for parts on side studs) whose placements land in this build."""
        me = self

        class _F(Frame):
            def put(fr, part, color, u0, v0, w=0.0, face="-v", sym=False):
                n = len(fr.m.items); du = Frame.put(fr, part, color, u0, v0, w, face, sym)
                for it in fr.m.items[n:]:
                    if it != "STEP": me.put_raw(it[3], it[0], it[1], it[2])
                del fr.m.items[n:]
                return du
        return _F(self.m, O, U, V, N)

    # -- space ---------------------------------------------------------------------------------
    def boxes(self):
        """World bounding boxes (lo, hi) of every part placed so far, studs left out."""
        out = []
        for part, _, pos, M, _ in self.parts:
            lo, hi = lego.body_bounds(part)
            pts = (lo + lego.CORNERS * (hi - lo)) @ M.T + pos
            out.append((pts.min(axis=0), pts.max(axis=0)))
        return out

    def open_studs(self, area, w, reach=25):
        """Cells (u, v) in area (u0, v0, u1, v1) with nothing built at height w plates or above
        it within reach plates, so a part can still be pushed down onto them."""
        u0, v0, u1, v1 = area; used = set()
        for lo, hi in self.boxes():
            if lo[1] < -8 * w - 1 and hi[1] > -8 * (w + reach):
                for x in range(int(lo[0] // 20), int(-(-hi[0] // 20))):
                    for z in range(int(lo[2] // 20), int(-(-hi[2] // 20))):
                        if lo[0] < x * 20 + 10 < hi[0] and lo[2] < z * 20 + 10 < hi[2]:
                            used.add((x, z))
        return {(x, y) for x in range(u0, u1) for y in range(v0, v1)} - used

    # -- output --------------------------------------------------------------------------------
    def write(self):
        """model.ldr and steps.json, steps in order, empty steps dropped."""
        used = sorted({p[4] for p in self.parts})
        renum = {s: i for i, s in enumerate(used)}
        m = Model(self.title)
        for s in used:
            m.step()
            for p in self.parts:
                if p[4] == s:
                    m.add(p[0], p[1], p[2], p[3])
        m.items = m.items[1:] if m.items and m.items[0] == "STEP" else m.items
        m.write(os.path.join(self.here, "model.ldr"))
        json.dump([self.steps[s] for s in used], open(os.path.join(self.here, "steps.json"), "w"), indent=1)
        for p in self.parts:
            p[4] = renum[p[4]]
        self.steps = [self.steps[s] for s in used]

    def finish(self, fix_order=True, rounds=8):
        """Write the model; then let the order check move parts it rejects, and write again."""
        self.write()
        if not fix_order:
            return
        import check_order
        for _ in range(rounds):
            bad = check_order.run(os.path.join(self.here, "model.ldr"))[0]
            if not bad:
                break
            moved = False
            for msg in bad:
                mm = re.match(r"step (\d+): \S+#(\d+) (.*)", msg)
                if not mm: continue
                s, i, why = int(mm[1]), int(mm[2]), mm[3]
                p = self.parts[i]                       # parts are written in step order
                if "not attached" in why and s + 1 < len(self.steps):
                    p[4] = s + 1; moved = True
                elif "no clear way" in why and s > 0:
                    p[4] = s - 1; moved = True
            if not moved:
                break
            self._reorder(); self.write()
        print(f"{len(self.parts)} parts in {len(self.steps)} steps")

    def _reorder(self):
        """Keep self.parts in the order write() emits them, so check indices match."""
        self.parts.sort(key=lambda p: p[4])
