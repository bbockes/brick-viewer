"""Builds viewer/figure.json: a standard figure (cap, smiling head, red torso, blue legs) for the viewer's
character view, from the part library. Run once: ./rb figure (the result is checked in).

Unlike model parts, each part keeps its printed colours (the face), so a part may have several meshes."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from convert import Shapes, color, pack  # noqa: E402

YELLOW, RED, BLUE = 14, 4, 1
I = (1, 0, 0, 0, 1, 0, 0, 0, 1)
# LDraw placements (x y z, then the 3x3 rotation), relative to the top of the torso; y points down
PARTS = [
    ("3626bp01", YELLOW, (0, -24, 0), I),                                                  # head, smiling
    ("4485", BLUE, (0, -24, 0), I),                                                        # cap
    ("973", RED, (0, 0, 0), I),                                                            # torso
    ("3818", RED, (-15.57, 8.91, 0), (0.9855, -0.1697, 0, 0.1697, 0.9855, 0, 0, 0, 1)),   # right arm
    ("3819", RED, (15.48, 8.88, 0), (0.9853, 0.1707, 0, -0.1707, 0.9853, 0, 0, 0, 1)),    # left arm
    ("3820", YELLOW, (-23.73, 26.78, -9.5), (0.9916, 0.049, 0.12, 0.049, 0.7155, -0.6969, -0.12, 0.6969, 0.7071)),
    ("3820", YELLOW, (23.64, 26.74, -10), (0.9915, 0.049, -0.1207, -0.1197, 0.7073, -0.6967, 0.0512, 0.7052, 0.7071)),
    ("3815", BLUE, (0, 32, 0), I),                                                         # hips
    ("3816", BLUE, (0, 44, 0), I),                                                         # right leg
    ("3817", BLUE, (0, 44, 0), I),                                                         # left leg
]
SCALE = 50


def main(out):
    shapes, meshes, items, used = Shapes(), {}, [], set()
    for part, col, pos, rot in PARTS:
        T, C, E, K = shapes.flat(part + ".dat")
        C = np.where(C == 16, col, C)
        for i, c in enumerate(sorted(set(C.tolist()))):
            key = f"{part}-{c}"
            if key not in meshes:
                none = np.zeros((0, 2, 3)), np.zeros((0, 4, 3))
                meshes[key] = pack((T[C == c], None, *((E, K) if i == 0 else none)), SCALE)
            items.append({"mesh": key, "color": int(c), "m": [*pos, *rot]})
            used.add(int(c))
    d = {"scale": SCALE, "meshes": meshes, "colors": {c: list(color(c)[1]) for c in sorted(used)}, "items": items}
    Path(out).write_text(json.dumps(d, separators=(",", ":")))
    print(f"{out}: {len(items)} meshes, {Path(out).stat().st_size // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "viewer" / "figure.json")
