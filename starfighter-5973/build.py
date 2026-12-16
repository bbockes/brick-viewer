"""Starfighter from LEGO set 5973. Units: studs across (u = right, v = back), plates up (w)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STUDIO_DIR", "/Applications/Studio 2.0")
sys.path.insert(0, "/Users/Brendan/mcp-servers/BrickLink-Studio-MCP/skills/lego-studio-design/scripts")
import lego
from lego import Model, Frame, world, P, F, B, L, R
for a, b in (("41747", "41748"), ("41764", "41765"), ("30355", "30356")): lego.MIRROR_PART.update({a: b, b: a})
lego.NOMINAL["3943b"] = ((-40, 0, -40), (40, 48, 40))
lego.NOMINAL["32028"] = ((-20, 0, -10), (20, 8, 10))  # ignore the side rail
lego.NOMINAL["6141"] = ((-10, 0, -10), (10, 8, 10))
BLK, WHT, RED, DBG, YEL, BLU = 0, 15, 4, 72, 14, 1
TDB, TNG, TNO, TRD = 33, 42, 38, 36

m = Model("Starfighter 5973"); W = world(m); STEPS = []
def step(section, note=""):
    """Start a building step."""
    m.step(); STEPS.append({"section": section, "note": note})
def front(x, Y, z):  # surface facing forwards; LDU, Y up; u = right, v = up
    return Frame(m, P(x, Y, z), (1, 0, 0), (0, -1, 0), (0, 0, -1))
def back(x, Y, z):
    return Frame(m, P(x, Y, z), (1, 0, 0), (0, -1, 0), (0, 0, 1))
def both(part, color, u, v, w, width, face=F):
    """Same part left and right (for parts whose mirror image is themselves)."""
    W.put(part, color, u, v, w, face); W.put(part, color, -u - width, v, w, {"+u": "-u", "-u": "+u"}.get(face, face))

step("Body", "Lay the 6x10 and 4x8 plates end to end, then lock them together with the 6x8 plate. The narrow end is the nose.")
W.put("3033", BLK, -3, -3, 0, R); W.put("3036", BLK, -3, -8, 1, R); W.put("3035", BLK, -2, -11, 0, R)
W.put("3795", DBG, -1, 0, 1, R)
step("Body", "Wings: straight edge to the back, slanted edge to the front.")
W.put("30356", WHT, 1, 0, 1, R, sym=True)
step("Body", "These plates clamp the wings to the body. The white and blue plates fill the gap between the gray ones, so the spine sits flat later.")
W.put("3795", DBG, -3, 0, 2, F); W.put("3795", DBG, -3, 4, 2, F); W.put("3034", WHT, -4, -2, 2, F)
W.put("3021", WHT, -3, 2, 2, F); W.put("3623", BLU, 0, 2, 2, F); W.put("3623", BLU, 0, 3, 2, F)

step("Belly", "Turn the model over. The red brick gives the front landing feet a full 2x2 of studs.")
W.put("60219", BLK, -2, 1, -3, F); both("3660", BLK, 0, -1, -3, 2, F); both("3660", BLK, 0, -11, -3, 2, F)
W.put("3001", RED, -2, -9, -3, F)
step("Belly", "Landing feet. Each one should cover four studs.")
for z in (2, 4): both("2654", DBG, 0, z, -4, 2)
both("2654", DBG, 0, -9, -4, 2)

step("Nose", "Turn it right side up. The white plates form the fork.")
W.put("3034", WHT, 1, -16, 1, R, sym=True); both("3009", DBG, 2, -8, 2, 1, R)
step("Nose", "Push the curved black wedges up from below, then add the long plates on top of them.")
W.put("41765", BLK, 3, -6, -1, F, sym=True); W.put("3666", BLK, 3, -8, 2, R, sym=True)
step("Nose", "The four studs at the back of the two center wedges will hold the canopy.")
W.put("41748", WHT, 0, -14, 2, F, sym=True); W.put("41748", BLK, 2, -14, 2, F, sym=True)
step("Nose", "White wedges on the sides of the nose, with red slopes in front of them.")
W.put("41748", WHT, 3, -6, 3, F, sym=True)
both("54200", TRD, 3, -8, 3, 1, F); both("54200", TRD, 3, -7, 3, 1, F)
step("Nose", "Brackets for the nose guns.")
for s in (1, -1):
    W.put("44728", DBG, 2 * s - 1, -16.2, -2, F)
    for u in (1, 2): W.put("6141", DBG, u if s > 0 else -u - 1, -15, 2, F)
step("Nose", "Nose guns.")
for s in (1, -1):
    G = front(40 * s, 14, -324); o, i = (0, -1) if s > 0 else (-1, 0)
    G.put("4589", TNG, o, -.5, 0); G.put("59900", BLK, i, -.5, 0)
    G.put("54200", 47, o, -1.5, 0); G.put("6141", TRD, i, -1.5, 0)

step("Spine", "Technic bricks run along the back, red bricks outside them.")
W.put("2730", WHT, 1, -2, 3, R, sym=True); both("3008", RED, 2, -2, 3, 1, R)
step("Spine", "Plates across the tops of the spine bricks. The yellow ones end up hidden.")
W.put("3795", DBG, -3, -2, 6, F); W.put("3020", YEL, -2, 0, 6, F); W.put("3020", YEL, -2, 4, 6, F)
step("Spine", "Two red 2x3 plates side by side.")
W.put("3021", RED, -3, -2, 7, F); W.put("3021", RED, 0, -2, 7, F)
step("Spine", "Press the canopy down at the front and the back. The front rests on only four studs, so lift the ship by its body, not the canopy.")
W.put("45705", TDB, -3, -10, 5, F); both("2412b", RED, 0, -1, 11, 2, F)
step("Spine", "Black curved slopes down the back of the spine.")
W.put("44126", BLK, -2, 0, 7, B); W.put("44126", BLK, 0, 0, 7, B)
step("Spine", "The thin end of each white curved slope sits one plate higher than its thick end, so it needs a 1x1 plate under it. Put the 1x1 plates down first, then press each slope onto them and the red brick.")
both("3024", TRD, 2, 0, 6, 1); both("3024", TDB, 2, 3, 6, 1)
for z in (0, 3): both("50950", WHT, 2, z, 6, 1, B)
step("Spine", "Slopes down the sides, straight onto the wing.")
for z in (2, 4): both("3039", WHT, 3, z, 2, 2, R)
for z in (0, 1): both("54200", BLK, 3, z, 2, 1, R)
step("Spine", "Tail lights on the ends of the white Technic bricks.")
for z in (6, 7): both("6141", TNO, 1, z, 6, 1)

step("Wings", "Black plates over the outer wings.")
for r in (3, 4, 5): W.put("3666", BLK, 7, r, 2, F, sym=True)
step("Wings", "Swept wingtips: push a red axle halfway into the red brick, then the blade onto the axle.")
for s in (1, -1):
    both("32064b", RED, 12, 4, 3, 1, R) if s > 0 else None
    m.add("32062", RED, P(260 * s, 38, 100), [[1, 0, 0], [0, 1, 0], [0, 0, 1]])
    # blade: local z -> outwards, local -y -> backwards
    c2, c1 = (s, 0, 0), (0, 0, -1)
    c0 = (c1[1]*c2[2]-c1[2]*c2[1], c1[2]*c2[0]-c1[0]*c2[2], c1[0]*c2[1]-c1[1]*c2[0])
    m.add("61800", BLK, P(260 * s, 38, 100), [[c0[k], c1[k], c2[k]] for k in range(3)])
step("Wings", "Wingtip blocks: the black round plate ties each red brick to the white one beside it.")
both("3004", WHT, 11, 4, 3, 1, R); both("4032a", BLK, 11, 4, 6, 2)
step("Wings", "Red and black details on the wings.")
both("54200", BLK, 10, 5, 3, 1, R); both("3069b", TRD, 10, 3, 3, 2, F); both("54200", RED, 12, 3, 3, 1, F)
both("3023", RED, 7, 2, 2, 2, F)
step("Wings", "These brackets hang under the front edge of the wings.")
for s in (1, -1): W.put("44728", DBG, 12 * s - 1, 2.8, -4, F)
step("Wings", "Wing guns.")
for s in (1, -1):
    G = front(240 * s, -2, 56); o, i = (0, -1) if s > 0 else (-1, 0)
    G.put("4589", TNG, o, -.5, 0); G.put("59900", BLK, i, -.5, 0)
    for u in (0, -1): G.put("6141", DBG, u, -1.5, 0)

step("Engines", "Engine rails. Press these down hard: each engine is held by this single row of studs. The small side lips face the body.")
for z in (1, 3): both("32028", BLK, 6, z, 2, 1, L)
step("Engines", "A long white plate on each pair of rails.")
both("3460", WHT, 6, 1, 3, 1, R)
step("Engines", "Build two engines off the model. Start each one by stacking three round plates in the open end of a white cylinder.")
for s in (1, -1):
    W.put("30360", WHT, 5 if s > 0 else -8, 1, 4, F); E = front(s * 130, 66, 44)
    for k in range(3): E.put("4032a", DBG, -1, -1, k)
step("Engines", "Add the cone and the orange brick, then press each finished engine down onto its rail.")
for s in (1, -1):
    E = front(s * 130, 66, 44); E.put("3943b", BLK, -2, -2, 3); E.put("3941", TNO, -1, -1, 9)
step("Engines", "Grilles on the rail ends behind each engine.")
both("61409", DBG, 6, 7, 4, 1, B)
top = (66 + 6) / 8
step("Engines", "Fill the dip in the top of each cylinder: a tile with a bar handle in the middle, white slopes on the outside.")
tiles = []
for s in (1, -1):
    W.put("2432", DBG, 6 if s > 0 else -7, 3, top, R); tiles.append(m.items[-1])
    for z in (3, 4): W.put("54200", WHT, 7 if s > 0 else -8, z, top, R if s > 0 else L)
step("Engines", "Black slopes on the inside of each dip.")
for s in (1, -1):
    for z in (3, 4): W.put("54200", BLK, 5 if s > 0 else -6, z, top, L if s > 0 else R)
step("Engines", "Tail fins: clip each black flag onto the bar, then swing it upright.")
import numpy as np
for _, pos, M, _ in tiles:
    bar = pos + M @ np.array([0, 4, 6.]); ey = M @ np.array([1, 0, 0.]); ez = np.array([0, -1, 0.])
    Rf = np.column_stack([np.cross(ey, ez), ey, ez])     # flag: clips along the bar, flag upright
    m.add("44676", BLK, bar - Rf @ np.array([0, 20, 0.]), Rf)
m.write(os.path.join(HERE, "starfighter.ldr"))
json.dump(STEPS, open(os.path.join(HERE, "steps.json"), "w"), indent=1)
