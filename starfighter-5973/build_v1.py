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
step("Body", "These plates clamp the wings to the body.")
W.put("3795", DBG, -3, 0, 2, F); W.put("3795", DBG, -3, 4, 2, F); W.put("3034", WHT, -4, -2, 2, F)

step("Belly", "Turn the model over.")
W.put("60219", BLK, -2, 1, -3, F); both("3660", BLK, 0, -1, -3, 2, F); both("3660", BLK, 0, -10, -3, 2, F)
step("Belly", "Landing feet.")
for z in (2, 4): both("2654", DBG, 0, z, -4, 2)
both("2654", DBG, 0, -9, -4, 2)

step("Nose", "Turn it right side up. The white plates form the fork.")
W.put("3034", WHT, 1, -16, 1, R, sym=True); both("3009", DBG, 2, -8, 2, 1, R)
step("Nose", "Push the curved black wedges up from below, then add the long plates on top of them.")
W.put("41765", BLK, 3, -6, -1, F, sym=True); W.put("3666", BLK, 3, -8, 2, R, sym=True)
step("Nose", "The four studs at the back of the two center wedges will hold the canopy.")
W.put("41748", WHT, 0, -14, 2, F, sym=True); W.put("41748", BLK, 2, -14, 2, F, sym=True)
step("Nose")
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
    G.put("3024", TRD, o, -1.5, 0); G.put("6141", TRD, i, -1.5, 0)

step("Spine", "Technic bricks run along the back, red bricks outside them.")
W.put("2730", WHT, 1, -2, 3, R, sym=True); both("3008", RED, 2, 0, 3, 1, R)
step("Spine")
W.put("3795", DBG, -3, -2, 6, F); W.put("3020", YEL, -2, 0, 6, F); W.put("3020", YEL, -2, 4, 6, F)
step("Spine")
W.put("3021", RED, -3, -2, 7, F); W.put("3021", RED, 0, -2, 7, F)
both("3010", BLK, 3, 0, 2, 1, R); both("3010", BLK, 3, 4, 2, 1, R)
step("Spine", "Press the canopy down at the front and the back. The front rests on only four studs, so lift the ship by its body, not the canopy.")
W.put("45705", TDB, -3, -10, 5, F); both("2412b", RED, 0, -1, 11, 2, F)
step("Spine")
W.put("44126", BLK, -2, 0, 7, B); W.put("44126", BLK, 0, 0, 7, B)
for z in (0, 3): both("50950", WHT, 2, z, 6, 1, B)
step("Spine")
for z in (2, 4): both("3039", WHT, 3, z, 5, 2, R)
for z in (0, 1): both("54200", BLK, 3, z, 5, 1, R)
step("Spine", "Tail block.")
both("3003", DBG, 0, 6, 6, 2)
for s in (1, -1): W.put("44728", DBG, s - 1, 7, 5, B)
step("Spine", "Thrusters and tail lights.")
for s in (1, -1):
    back(20 * s, 80 - 20, 164).put("4150", BLK, -1, -1, 0)
    for u in (0, 1): W.put("6141", TNO, u if s > 0 else -u - 1, 7, 10)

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
step("Wings", "Tail fins work the same way: axle first, then fin.")
for s in (1, -1):
    W.put("32064b", BLU, 8 if s > 0 else -10, 5, 3, F)
    m.add("32062", RED, P(s * 180, 38, 120), [[0, 1, 0], [0, 0, 1], [1, 0, 0]])
    m.add("61800", BLK, P(s * 180, 38, 120), [[1, 0, 0], [0, 1, 0], [0, 0, 1]])
step("Wings")
for u in (8, 9): both("50950", BLK, u, 2, 3, 1, F)
both("3023", BLK, 8, 5, 6, 2, F)
step("Wings")
both("54200", BLK, 10, 5, 3, 1, R); both("3069b", TRD, 10, 3, 3, 2, F); both("54200", RED, 12, 3, 3, 1, F)
step("Wings", "These brackets hang under the front edge of the wings.")
for s in (1, -1): W.put("44728", DBG, 12 * s - 1, 2.8, -4, F)
step("Wings", "Wing guns.")
for s in (1, -1):
    G = front(240 * s, -2, 56); o, i = (0, -1) if s > 0 else (-1, 0)
    G.put("4589", TNG, o, -.5, 0); G.put("59900", BLK, i, -.5, 0)
    for u in (0, -1): G.put("6141", DBG, u, -1.5, 0)

step("Engines", "Engine rails. Press these down hard: each engine is held by this single row of studs. The small side lips face the body.")
for z in (1, 3): both("32028", BLK, 6, z, 2, 1, L)
step("Engines")
both("3460", WHT, 6, 1, 3, 1, R)
step("Engines", "Build two engines off the model. Start each one by stacking three round plates in the open end of a white cylinder.")
for s in (1, -1):
    W.put("30360", WHT, 5 if s > 0 else -8, 1, 4, F); E = front(s * 130, 66, 44)
    for k in range(3): E.put("4032a", DBG, -1, -1, k)
step("Engines", "Add the cone and the orange brick, then press each finished engine down onto its rail.")
for s in (1, -1):
    E = front(s * 130, 66, 44); E.put("3943b", BLK, -2, -2, 3); E.put("3941", TNO, -1, -1, 9)
step("Engines", "Exhausts: the open end faces backwards.")
for s in (1, -1):
    W.put("30360", BLK, 5 if s > 0 else -8, 7, 4, B); back(s * 130, 66, 236).put("4032a", RED, -1, -1, 0)
step("Engines", "Orange glow: four in each exhaust.")
for s in (1, -1):
    for u in (0, -1):
        for v in (0, -1): back(s * 130, 66, 236).put("6141", TNO, u, v, 1)
top = (66 + 6) / 8
step("Engines", "Fill the dips on top of the white cylinders.")
for s in (1, -1):
    W.put("3004", WHT, 6 if s > 0 else -7, 3, top, R)
    for z in (3, 4): W.put("54200", WHT, 7 if s > 0 else -8, z, top, R if s > 0 else L)
step("Engines", "The black 1x4 plates clamp each pair of cylinders together.")
for s in (1, -1):
    for z in (3, 4): W.put("54200", BLK, 5 if s > 0 else -6, z, top, L if s > 0 else R)
both("3710", BLK, 6, 5, (66 + 30) / 8, 1, R)
step("Engines", "Vents.")
for s in (1, -1):
    for u in (5, 6, 7): W.put("61409", DBG, u if s > 0 else -u - 1, 9, top, B)
m.write(os.path.join(HERE, "starfighter.ldr"))
json.dump(STEPS, open(os.path.join(HERE, "steps.json"), "w"), indent=1)
