"""Castle Dragon: an original LEGO design. Units: studs across (u = right, v = back), plates up (w).

A red dragon on a round castle tower that stands on a rocky cliff. The dragon is sculpted as one
tube (shape.py): its tail curls along the front of the base, its body climbs the cliff's right
side, the chest rests on the tower top and the neck arches over it to the head.

Run with ./rb build castle-dragon (or ./rb dev castle-dragon to rebuild on every save).
"""
import os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE[:HERE.rindex(os.sep + "models" + os.sep)], "tools"))
from kit import Builder, F, B, L, R
from shape import Shape, fill, cap
from parts import RED, DKRED, LBG, DBG, DKGREEN, TAN, rock_block, round_tower, battlements, rubble, edge_cells, ground, upright_wing

k = Builder("Castle Dragon", __file__)
rnd = random.Random(7)

# Layout (studs): base u 0..16, v 0..16, front is v 0.
CLIFF = (1, 3, 10)                # min corner and size; 12 courses tall
TOWER = (2, 4)                    # 8x8 round tower on the cliff cap

k.step("Base", "Start with the big grey 16x16 plate.")
k.put("91405", DBG, 0, 0, 0)
k.step("Base", "Grass along the back edge.")
for u in (0, 8): k.put("3034", DKGREEN, u, 13, 1); k.put("3460", DKGREEN, u, 15, 1)

u0, v0, n = CLIFF
k.step("Cliff", "A 6x6 plate in the middle of the base, under where the rock goes.")
k.put("3958", DBG, u0 + 2, v0 + 2, 1)
CAP = rock_block(k, u0, v0, n, 12, 1, rnd)
k.step("Cliff", "Cap the rock: a 4x10 plate down each side and a 2x2 plate front and back.")
k.put("3030", DBG, u0, v0, CAP, R); k.put("3030", DBG, u0 + 6, v0, CAP, R)
k.put("3022", DBG, u0 + 4, v0, CAP); k.put("3022", DBG, u0 + 4, v0 + 8, CAP)
edge = edge_cells(u0, v0, n)
rubble(k, list(edge), CAP + 1, rnd, out=lambda u, v: edge[(u, v)], section="Cliff top")
TOP = round_tower(k, *TOWER, CAP + 1, 3)
battlements(k, *TOWER, TOP, skip=(R,))

# The dragon: one tube from tail tip to head. Points are (u, v, height in studs above w1).
W0 = 1
dragon = Shape(W0).tube(
    [(3, 1.2, .6), (8, 1.2, .6), (13, 2.5, 1), (13.8, 7, 3), (14, 8, 10), (13.5, 8, 16),
     (11.5, 8, 20), (9.5, 8, 23), (7.5, 8, 24.5), (5.5, 8, 25.3)],
    [.8, 1.1, 1.5, 2.1, 2.6, 2.6, 2.4, 2.2, 2.0, 1.8], squash=(1, .9, 1))
dragon.cut({c for c in dragon.cells if c[0] < 12 and 3 <= c[1] < 13 and c[2] < 14})   # not inside the rock (12 courses, cap, loose rock)
dragon.cut({c for c in dragon.cells if 2 <= c[0] < 10 and 4 <= c[1] < 12 and c[2] < 18})  # nor the tower and battlements
belly = lambda u, v, c: DKRED if (u, v, c - 1) not in dragon.cells and c > 0 else None   # underside
# Shoulders: a brick with side studs on the front and back of the body, for the wings.
SC = 15                                                   # shoulder course
shoulders = [(SC, "30414", RED, 10, 6, F, [(u, 6) for u in range(10, 14)]),
             (SC, "30414", RED, 10, 9, B, [(u, 9) for u in range(10, 14)])]
done = fill(k, dragon, RED, belly=belly, section="Dragon", fixed=shoulders)

# Head: two tan horns on the back of the head's top, sweeping back.
hc = max(c for u, v, c in done if u <= 6)
horns = sorted((c for c in done if c[2] == hc and c[0] <= 7), key=lambda c: -c[0])[:2]
k.step("Head", "Two tan horns on top of the head, sweeping back.")
for u, v, c in horns: k.put("49668", TAN, u, v, W0 + 3 * c + 3, R)
cap(k, done, RED, W0, section="Dragon", skip=horns + [(u + 1, v, c) for u, v, c in horns])   # horns point over the next stud

stud_y = 8 * (W0 + 3 * SC) + 14
k.step("Wings", "The front wing: a red wedge plate on the shoulder studs, a dark red one on top.")
upright_wing(k, F, 10, 120, stud_y)
k.step("Wings", "The back wing, the same way on the other shoulder.")
upright_wing(k, B, 10, 200, stud_y)

ground(k, (0, 0, 16, 16), 1, random.Random(3))
k.finish()
