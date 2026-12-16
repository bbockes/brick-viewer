"""Twin-Boom Pulse from LEGO set 5973. Units: studs across (u = right, v = back), plates up (w)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE[:HERE.rindex(os.sep + "models" + os.sep)]
sys.path.insert(0, os.path.join(ROOT, "tools")); import _env
import lego
import numpy as np
from lego import Model, Frame, world, P, F, B, L, R
for a, b in (("41747", "41748"), ("41764", "41765"), ("30355", "30356")): lego.MIRROR_PART.update({a: b, b: a})
lego.NOMINAL["3943b"] = ((-40, 0, -40), (40, 48, 40))
lego.NOMINAL["32028"] = ((-20, 0, -10), (20, 8, 10))
lego.NOMINAL["6141"] = ((-10, 0, -10), (10, 8, 10))
BLK, WHT, RED, DBG, YEL, BLU = 0, 15, 4, 72, 14, 1
TDB, TNG, TNO, TRD = 33, 42, 38, 36

m = Model("Twin-Boom Pulse 5973"); W = world(m); STEPS = []
def step(section, note=""):
    m.step(); STEPS.append({"section": section, "note": note})
def front(x, Y, z):  # surface facing forwards; LDU, Y up; u = right, v = up
    return Frame(m, P(x, Y, z), (1, 0, 0), (0, -1, 0), (0, 0, -1))
def back(x, Y, z):  # surface facing backwards
    return Frame(m, P(x, Y, z), (1, 0, 0), (0, -1, 0), (0, 0, 1))
def both(part, color, u, v, w, width, face=F):
    W.put(part, color, u, v, w, face); W.put(part, color, -u - width, v, w, {"+u": "-u", "-u": "+u"}.get(face, face))

step("Pod", "Lay the 6x10 and 4x8 plates end to end, then lock them together with the 6x8 plate. The narrow end is the nose. Two 1x4 plates go on the tip of the nose.")
W.put("3033", BLK, -3, -3, 0, R); W.put("3035", BLK, -2, -11, 0, R); W.put("3036", BLK, -3, -8, 1, R)
for r in (-10, -9): W.put("3710", BLK, -2, r, 1, F)
step("Wings", "Wings: straight edge to the back, slanted edge to the front.")
W.put("30356", WHT, 1, 0, 1, R, sym=True)
step("Wings", "Gray plates clamp each wing root to the body, and black plates cover the rest of each wing up to the boom.")
both("3795", DBG, 1, 2, 2, 6, F)
for r in (4, 5): both("3666", BLK, 1, r, 2, 6, F)
step("Wings", "A blue 1x3 plate on each wingtip, outside where the boom will go, with three orange lights on it.")
both("3623", BLU, 10, 3, 2, 1, R)
for r in (3, 4, 5): both("6141", TNO, 10, r, 3, 1)
step("Booms", "Each boom stands on the deepest part of the wing it can reach: a white Technic brick inside, a red brick outside.")
both("2730", WHT, 8, -2, 2, 1, R); both("3008", RED, 9, 0, 2, 1, R)
step("Booms", "A white 2x8 plate locks the pair together, and two red 1x2 plates finish the back.")
both("3034", WHT, 8, -2, 5, 2, R)
for u in (8, 9): both("3023", RED, u, 6, 5, 1, R)
step("Boom sensors", "Push half pins into the holes on the inside of each white boom brick: three at the front, one at the back.")
pins = []
for s_ in (1, -1):
    Rp = np.array([[-s_, 0, 0], [0, 1, 0], [0, 0, -s_]], float)
    for z in (-20, 0, 20, 140):
        m.add("4274", 71, np.array([s_ * 150, -30, z], float), Rp); pins.append((s_, z))
step("Boom sensors", "Black cones on the front pins, gray round plates on the others.")
for s_, z in pins:
    Rc = np.array([[0, s_, 0], [-s_, 0, 0], [0, 0, 1]], float)
    if z <= 0: m.add("59900", BLK, np.array([s_ * 126, -30, z], float), Rc)
    else: m.add("6141", DBG, np.array([s_ * 142, -30, z], float), Rc)
step("Wings", "Orange running lights along each wing's front edge, and a gray stud cap beside each.")
for u in range(3, 7): both("6141", TNO, u, 1, 2, 1)
both("6141", DBG, 3, 0, 2, 1)
step("Canopy", "A small plate and a few bricks at the back of the cockpit give the windscreen something to grip.")
W.put("3023", BLK, -1, 1, 1, F)
W.put("3010", BLK, -2, 1, 2, F); W.put("3004", WHT, -3, 0, 2, R); W.put("3004", WHT, 2, 0, 2, R)
step("Canopy", "The cockpit inside: two consoles and a round floor tile.")
W.put("4865a", DBG, -2, -4, 2, L); W.put("4865a", DBG, 1, -4, 2, R)
W.put("4150", BLK, -1, -5, 2, F)
step("Canopy", "Press the windscreen down onto the 6x8 plate at the front and the bricks at the back.")
W.put("45705", TDB, -3, -8, 2, F)


# Engines sit on top of each boom, centred on the outer column (u 9), cylinder spanning u 8..11.
step("Booms", "A red round plate on the front of each boom, and two gray clip tiles on the inside behind where the engine rails go.")
both("4032a", RED, 8, -2, 6, 2)
for v in (4, 5): both("2555", DBG, 8, v, 6, 1)
step("Engines", "Engine rails on top of each boom. Press these down hard: each engine is held by this row of studs. The small side lips face the body.")
for z in (0, 2): both("32028", BLK, 9, z, 6, 1, L)
step("Engines", "A long white plate on each pair of rails.")
both("3460", WHT, 9, 0, 7, 1, R)
step("Engines", "Build two engines off the model. Start each one by stacking three round plates in the open end of a black cylinder.")
for s in (1, -1):
    W.put("30360", BLK, 8 if s > 0 else -11, 0, 8, F); E = front(s * 190, 98, 24)
    for k in range(3): E.put("4032a", DBG, -1, -1, k)
step("Engines", "Add the cone and the orange brick, then press each finished engine down onto its rail.")
for s in (1, -1):
    E = front(s * 190, 98, 24); E.put("3943b", BLK, -2, -2, 3); E.put("3941", TNO, -1, -1, 9)
step("Engines", "Grilles on the rail ends behind each engine.")
both("61409", DBG, 9, 6, 8, 1, B)
top = (98 + 6) / 8
step("Engines", "Fill the dip in the top of each cylinder: a tile with a bar handle in the middle, white slopes on the outside.")
tiles = []
for s in (1, -1):
    W.put("2432", DBG, 9 if s > 0 else -10, 2, top, R); tiles.append(m.items[-1])
    for z in (2, 3): W.put("54200", WHT, 10 if s > 0 else -11, z, top, R if s > 0 else L)
step("Engines", "Black slopes on the inside of each dip.")
for s in (1, -1):
    for z in (2, 3): W.put("54200", BLK, 8 if s > 0 else -9, z, top, L if s > 0 else R)
step("Engines", "Tail fins: clip each black flag onto the bar, then swing it upright.")
for _, pos, M, _ in tiles:
    bar = pos + M @ np.array([0, 4, 6.]); ey = M @ np.array([1, 0, 0.]); ez = np.array([0, -1, 0.])
    Rf = np.column_stack([np.cross(ey, ez), ey, ez])
    m.add("44676", BLK, bar - Rf @ np.array([0, 20, 0.]), Rf)


step("Tail", "A black 1x6 plate across the back edge of the pod, with red tail lights in the middle and blue tiles at the ends.")
W.put("3666", BLK, -3, 6, 1, F)
W.put("3024", 36, -1, 6, 2); W.put("3024", 36, 0, 6, 2)
W.put("3069b", 33, -3, 6, 2, F); W.put("3069b", 33, 1, 6, 2, F)
step("Spine", "Two gray 2x2 bricks behind the cockpit start the spine, then a black curved slope sloping down to the back, and a white sensor fin on top.")
for v in (2, 4): W.put("3003", DBG, -1, v, 1, F)
W.put("44126", BLK, -1, 2, 4, B)
W.put("3678b", WHT, -1, 2, 7, B)
step("Spine", "Black curved slopes along each side of the spine. The thin end of each sits one plate higher, so put an orange 1x1 round plate down first and press the slope onto it.")
for u in (1, 2): both("6141", TNO, u, 2, 3, 1); both("50950", BLK, u, 2, 3, 1, B)
step("Spine", "Grille tiles and red tiles on the top of the windscreen.")
for u in (-2, 0): W.put("2412b", RED, u, 0, 8, F); W.put("3069b", TRD, u, 1, 8, F)

step("Deck", "White slopes as air intakes, then gray grilles beside them.")
both("3039", WHT, 3, 2, 3, 2, F)
for u in (5, 6): both("61409", DBG, u, 2, 3, 1, F)
for r in (4, 5):
    step("Deck", "A row of small gray tiles across the deck behind them." if r == 4 else "A second row of gray tiles.")
    for u in range(3, 7): both("2555", DBG, u, r, 3, 1)
step("Wings", "White slopes on each wingtip, angled outwards.")
both("3039", WHT, 11, 4, 2, 2, R); both("3040b", WHT, 11, 3, 2, 2, R)


step("Nose", "Turn the model over. A gray 2x6 plate under each side of the cockpit floor makes a ledge.")
both("3795", DBG, 2, -9, 0, 2, R)
step("Nose", "Turn it right side up. A row of small slopes along the right ledge, angled outwards: black at the front, clear and red behind.")
for s_ in (1, -1):
    if s_ < 0: step("Nose", "The same row of slopes on the other ledge.")
    for v, c in zip(range(-9, -3), (BLK, BLK, BLK, 47, 47, RED)):
        W.put("54200", c, 3 if s_ > 0 else -4, v, 1, R if s_ > 0 else L)
step("Nose", "On the nose tip: black slopes on the outside, gold tiles between them, red slopes along the very front.")
W.put("3040b", BLK, -2, -10, 2, F); W.put("3040b", BLK, 1, -10, 2, F)
W.put("3069b", 82, -1, -10, 2, R); W.put("3069b", 82, 0, -10, 2, R)
for u in range(-2, 2): W.put("54200", TRD, u, -11, 1, F)

step("Lights", "A black 1x4 tile in the gap between the deck and each boom.")
both("2431", BLK, 7, 2, 2, 1, R)
step("Lights", "Gray caps behind the spine slopes.")
for u in (1, 2): both("6141", DBG, u, 5, 3, 1)
step("Lights", "Red lights on the nose slopes, black spikes on the wingtips.")
W.put("6141", TRD, -2, -9, 5); W.put("6141", TRD, 1, -9, 5)
for r in (3, 4, 5): W.put("59900", BLK, 11, r, 5); W.put("59900", BLK, -12, r, 5)
step("Booms", "Orange exhaust lights behind each engine.")
for v in (6, 7): both("6141", TNO, 8, v, 6, 1)
step("Belly", "Turn the model over. Red and gray round plates under the middle of the pod.")
for (u, v), c in zip(((-2, 2), (0, 2), (-2, 4), (0, 4)), (RED, RED, RED, DBG)): W.put("4032a", c, u, v, -1)
step("Belly", "The red brick gives the front landing feet a full 2x2 of studs.")
W.put("60219", BLK, -2, 1, -3, F); both("3660", BLK, 0, -1, -3, 2, F); both("3660", BLK, 0, -11, -3, 2, F)
W.put("3001", RED, -2, -9, -3, F)
step("Belly", "Landing feet. Each one should cover four studs.")
for z in (2, 4): both("2654", DBG, 0, z, -4, 2)
both("2654", DBG, 0, -9, -4, 2)

step("Pulse cannons", "Still upside down: a red Technic brick fills the front of each boom; then a bracket goes under it's outer column.")
both("32064b", RED, 9, -2, 2, 1, R)
both("44728", DBG, 8, -2.2, -3, 2, F)
step("Pulse cannons", "Green cones on top, black cones below: the pulse emitters.")
for s in (1, -1):
    G = front(160 if s > 0 else -200, -24, -44)
    for u in (0, 1): G.put("4589", TNG, u, 1, 0); G.put("59900", BLK, u, 0, 0)

step("Thrusters", "A bracket under the back of each boom, its flat face pointing backwards.")
both("44728", DBG, 8, 7, -3, 2, B)
step("Thrusters", "Gray cones on top, green cones below: the rear thrusters.")
for s_ in (1, -1):
    G = back(160 if s_ > 0 else -200, -24, 164)
    for u in (0, 1): G.put("4589", DBG, u, 1, 0); G.put("4589", 34, u, 0, 0)


step("Weapon pods", "Under each wing, between the body and the boom: a black 1x4 brick and a gray 1x6 brick side by side.")
both("3010", BLK, 5, 2, -2, 1, R); both("3009", DBG, 6, 1, -2, 1, R)
step("Weapon pods", "A red plate across the bottom of each pair locks them together.")
both("3021", RED, 5, 2, -3, 2, R)


step("Weapon pods", "Yellow 2x4 plates under each wing beside the body.")
both("3020", YEL, 3, 1, 0, 2, R)


step("Belly", "Four black round plates under the nose, a white plate under them, and two blue lights in front.")
for u in (-2, 0):
    for v in (-7, -5): W.put("4032a", BLK, u, v, -1)


W.put("3021", WHT, -1, -7, -2, R)
W.put("3024", TDB, -1, -4, -2); W.put("3024", TDB, 0, -4, -2)
step("Weapon pods", "Blue Technic bricks under each red pod plate, holes facing out: missile ports.")
both("32064b", BLU, 5, 2, -6, 1, R)



step("Wing guns", "A gray Technic brick under each wing, outside the weapon pod.")
both("3701", DBG, 9, 5, -2, 4, F)
Rz = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]], float)      # pin pointing forwards
Rc = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)      # cone pointing forwards
step("Wing guns", "Half pins in the middle and outer holes, pointing forwards.")
for s_ in (1, -1):
    for x in (220, 240): m.add("4274", 71, np.array([s_ * x, 2, 90], float), Rz)
step("Wing guns", "Gray cones on the half pins: the gun barrels.")
for s_ in (1, -1):
    for x in (220, 240): m.add("4589", DBG, np.array([s_ * x, 2, 66], float), Rc)


step("Wing guns", "Gray handle plates under each gun brick and each blue missile brick, and a black round plate under each wing.")
both("2540", DBG, 10, 4.2, -3, 2, F)
both("2540", DBG, 5, 2, -7, 1.8, R)
both("4032a", BLK, 7, 3, 0, 2)

step("Wing guns", "A gray handle brick under each black round plate beneath the wings.")
both("30236", DBG, 7, 2.2, -3, 2, F)

m.write(os.path.join(HERE, "model.ldr"))
json.dump(STEPS, open(os.path.join(HERE, "steps.json"), "w"), indent=1)
