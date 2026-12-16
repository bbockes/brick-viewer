"""render.py OUT.png [MODEL.ldr]: four views of the model (main, top, side, rear)."""
import sys; sys.path.insert(0, "/Users/Brendan/mcp-servers/BrickLink-Studio-MCP/skills/lego-studio-design/scripts")
import viz
viz.render_sheet(sys.argv[2] if len(sys.argv) > 2 else "starfighter.ldr", sys.argv[1], [(35, 32), (0, 60), (90, 8), (205, 28)], W=1000, H=760, cols=2)
