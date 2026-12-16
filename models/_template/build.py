"""MODEL NAME from LEGO set 0000. Units: studs across (u = right, v = back), plates up (w).

Run with ./rb build FOLDER. Writes model.ldr and steps.json beside this file.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE[:HERE.rindex(os.sep + "models" + os.sep)]
sys.path.insert(0, os.path.join(ROOT, "tools")); import _env
import lego
from lego import Model, Frame, world, P, F, B, L, R

m = Model("MODEL NAME"); W = world(m); STEPS = []
def step(section, note=""):
    """Start a building step. section groups steps in the guide; note is the instruction shown."""
    m.step(); STEPS.append({"section": section, "note": note})

step("Base", "First step's instruction.")
# W.put(part, color, u, v, w, facing)   e.g. W.put("3001", 4, 0, 0, 0, F)

m.write(os.path.join(HERE, "model.ldr"))
json.dump(STEPS, open(os.path.join(HERE, "steps.json"), "w"), indent=1)
