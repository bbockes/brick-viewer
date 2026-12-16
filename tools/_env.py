"""Shared setup for every tool and model script: where Studio, its MCP server and the checker live.

Override with environment variables if anything moves: STUDIO_DIR, STUDIO_MCP.
"""
import os, sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
MODELS = os.path.join(ROOT, "models")
STUDIO_MCP = os.environ.setdefault("STUDIO_MCP", "/Users/Brendan/mcp-servers/BrickLink-Studio-MCP")
os.environ.setdefault("STUDIO_DIR", "/Applications/Studio 2.0")
os.environ.setdefault("LDRAW_LIBRARY_PATH", os.path.join(os.environ["STUDIO_DIR"], "ldraw"))
os.environ["BRICKSCAPE_DATA"] = os.path.join(TOOLS, "checker", "data")
for p in (os.path.join(STUDIO_MCP, "skills", "lego-studio-design", "scripts"), STUDIO_MCP,
          os.path.join(TOOLS, "checker"), TOOLS):
    if p not in sys.path: sys.path.insert(0, p)


def model_dir(arg):
    """A model's folder, given its name (starfighter-5973) or any path to it or a file inside it."""
    p = arg if os.path.exists(arg) else os.path.join(MODELS, arg)
    p = os.path.abspath(p)
    return p if os.path.isdir(p) else os.path.dirname(p)
