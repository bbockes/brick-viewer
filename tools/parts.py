"""parts.py: ready-made pieces of a model, all placed through a kit.Builder and all checked.

    ring_wall(k, u, v, n, w, course, colors)   square hollow wall, one course of 1-wide bricks
    rock_block(k, u, v, n, courses, w, ...)     hollow rock: an outer ring of mixed greys, inner ring
    round_tower(k, u, v, w, courses, color)     8x8 round tower of 4x4 quarter bricks, locked by plates
    battlements(k, u, v, w, color, skip=())     1x2 bricks on a round tower's joint plates
    rubble(k, cells, w, rnd, ...)               loose rock and moss, one stud each, facing outwards
    ground(k, area, w, rnd, ...)                moss plates, boulders and plants on open base studs
    spikes(k, cells, w, color, face)            a row of tooth plates pointing one way
    upright_wing(k, ...)                        two stacked wedge plates on a row of side studs

Each returns what it placed or the cells it used, so a model can build on it.
"""
import random
import numpy as np
from kit import F, B, L, R, P

RED, DKRED, LBG, DBG, DKGREEN, TAN = 4, 320, 71, 72, 288, 19
OUT = {F: (0, -1), B: (0, 1), L: (-1, 0), R: (1, 0)}


def ring_wall(k, u0, v0, n, w, course, colors):
    """One course of a square ring of 1-wide bricks, n studs a side (n = 8 or 10). The corners
    alternate with course, so each course overlaps the joints below. colors: 4, one per wall."""
    long_, short = {10: ("6111", "3008"), 8: ("3008", "3009")}[n]
    c = colors
    if course % 2 == 0:
        k.put(long_, c[0], u0, v0, w, F); k.put(long_, c[1], u0, v0 + n - 1, w, F)
        k.put(short, c[2], u0, v0 + 1, w, R); k.put(short, c[3], u0 + n - 1, v0 + 1, w, R)
    else:
        k.put(long_, c[0], u0, v0, w, R); k.put(long_, c[1], u0 + n - 1, v0, w, R)
        k.put(short, c[2], u0 + 1, v0, w, F); k.put(short, c[3], u0 + 1, v0 + n - 1, w, F)


def rock_block(k, u0, v0, n, courses, w, rnd, greys=(DBG, DBG, LBG), inner=DBG, section="Cliff"):
    """A hollow block of rock n studs square (10), walls two studs thick: an outer ring in a random
    mix of greys and an inner ring behind it. Put a plate under the hollow first if it needs one."""
    for c in range(courses):
        k.step(section, "The first course of rock: an outer wall, and an inner wall right behind it."
               if c == 0 else "Build up the rock: outer wall and inner wall, joints crossing the course below.")
        ring_wall(k, u0, v0, n, w + 3 * c, c, [rnd.choice(greys) for _ in range(4)])
        ring_wall(k, u0 + 1, v0 + 1, n - 2, w + 3 * c, c + 1, (inner,) * 4)
    return w + 3 * courses


def round_tower(k, u0, v0, w, courses, color=LBG, section="Tower"):
    """An 8x8 round tower: per course four 4x4 quarter bricks (48092), then a plate layer that locks
    them: a 1x2 across each joint and a round 1x1 on each quarter's middle stud. Returns the top w."""
    for c in range(courses):
        k.step(section, "Four curved quarter bricks make a round course." if c == 0 else "Another round course.")
        for (du, dv), face in (((0, 0), L), ((4, 0), F), ((0, 4), B), ((4, 4), R)):
            k.put("48092", color, u0 + du, v0 + dv, w + 4 * c, face)
        k.step(section, "Lock the course: a 1x2 plate across each joint, a round plate on each middle stud.")
        wp = w + 4 * c + 3
        k.put("3023", color, u0 + 3, v0, wp, F); k.put("3023", color, u0 + 3, v0 + 7, wp, F)
        k.put("3023", color, u0, v0 + 3, wp, R); k.put("3023", color, u0 + 7, v0 + 3, wp, R)
        for du, dv in ((1, 1), (6, 1), (1, 6), (6, 6)):
            k.put("6141", color, u0 + du, v0 + dv, wp)
    return w + 4 * courses


TOWER_JOINTS = {F: (3, 0, F), B: (3, 7, F), L: (0, 3, R), R: (7, 3, R)}   # joint plates of a round tower


def battlements(k, u0, v0, w, color=LBG, skip=(), section="Tower"):
    """A 1x2 brick on each joint plate of a round tower, except the sides in skip."""
    k.step(section, "Battlements: a 1x2 brick on each joint plate round the top.")
    for side, (du, dv, face) in TOWER_JOINTS.items():
        if side not in skip:
            k.put("3004", color, u0 + du, v0 + dv, w, face)


def rubble(k, cells, w, rnd, out=None, section="Rocks", note="Loose rock and moss along the edge."):
    """One loose piece on each (u, v): a cheese slope facing out (out(u, v) gives the side), a green
    1x1 plate, or a round grey brick."""
    k.step(section, note)
    for u, v in cells:
        r = rnd.random()
        if r < .45 and out: k.put("54200", rnd.choice((DBG, LBG)), u, v, w, out(u, v))
        elif r < .8: k.put("3024", DKGREEN, u, v, w)
        else: k.put("3062b", DBG, u, v, w)


def edge_cells(u0, v0, n):
    """The outer ring of studs of an n x n square, with the side each one faces."""
    out = {}
    for x in range(u0, u0 + n):
        out[(x, v0)] = F; out[(x, v0 + n - 1)] = B
    for y in range(v0 + 1, v0 + n - 1):
        out[(u0, y)] = L; out[(u0 + n - 1, y)] = R
    return out


def ground(k, area, w, rnd, colors=(DKGREEN, DKGREEN, DBG), boulders=(DBG, LBG), plants=.5, section="Ground"):
    """Cover the open studs in area (u0, v0, u1, v1) at height w: 2x2 plates, then 1x2 and 1x1 in
    the gaps; boulders (2x2 slopes) on the grey 2x2s and leafy plants on some green ones."""
    bare = k.open_studs(area, w); patches = []; open_ = set(bare)
    k.step(section, "Moss and rock patches on the open base: 2x2 plates first.")
    for y in range(area[1], area[3]):
        for x in range(area[0], area[2]):
            sq = {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
            if sq <= bare:
                bare -= sq; c = rnd.choice(colors); k.put("3022", c, x, y, w); patches.append((x, y, c))
    k.step(section, "Then 1x2 and 1x1 plates in the gaps.")
    for y in range(area[1], area[3]):
        for x in range(area[0], area[2]):
            if (x, y) not in bare: continue
            if (x + 1, y) in bare: bare -= {(x, y), (x + 1, y)}; k.put("3023", rnd.choice(colors[:2]), x, y, w, F)
            elif (x, y + 1) in bare: bare -= {(x, y), (x, y + 1)}; k.put("3023", rnd.choice(colors[:2]), x, y, w, R)
            else: bare.discard((x, y)); k.put("3024", colors[0], x, y, w)
    k.step(section, "Boulders on the grey patches, leafy plants on some green ones.")
    for x, y, c in patches:
        if c not in colors[:2]:
            k.put("3039", rnd.choice(boulders), x, y, w + 1, rnd.choice((F, B, L, R)))
        elif rnd.random() < plants:      # a plant's leaves spread a stud each way: keep them clear
            x1, y1 = x + rnd.randint(0, 1), y + rnd.randint(0, 1)
            if all((x1 + a, y1 + b) in open_ for a in (-1, 0, 1) for b in (-1, 0, 1)):
                k.put("32607", colors[0], x1, y1, w + 1)


def spikes(k, cells, w, color, face, part="49668"):
    """Tooth plates on the given studs, all pointing face (along a back, a tail, a jaw)."""
    for u, v in cells:
        k.put(part, color, u, v, w, face)


def upright_wing(k, side, x0, z_face, stud_y, colors=(RED, DKRED), parts=("30355", "30356")):
    """A wing standing upright on a row of four side studs (a 30414 brick facing side, F or B).
    x0: the side studs' first column (studs); z_face: the face the studs stand on (LDU);
    stud_y: the studs' height above the ground (LDU, positive up). Two wedge plates stacked."""
    n = (0, 0, -1) if side == F else (0, 0, 1)
    fr = k.frame(P(0, stud_y - 10 - 19 * 20, z_face), (1, 0, 0), (0, -1, 0), n)
    part = parts[0] if side == F else parts[1]
    fr.put(part, colors[0], x0, 19, 0, "+v"); fr.put(part, colors[1], x0, 19, 1, "+v")
