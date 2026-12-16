"""render.py OUT.png MODEL.ldr: four views of the model (main, top, side, rear)."""
import sys, _env, viz
viz.render_sheet(sys.argv[2], sys.argv[1], [(35, 32), (0, 60), (90, 8), (205, 28)], W=1000, H=760, cols=2)
