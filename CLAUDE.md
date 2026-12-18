# Build viewer

A web app: users upload a BrickLink Studio `.io` file and step through the build in the 3D viewer.
See README.md for the layout and how a file is converted, and NEXT-STEPS.md for the product
plan (an instructions tool for MOC designers, with licence keys for buyers) and build order.

- Run: `./rb serve` (preview config "app" in `.claude/launch.json`), then http://localhost:8973.
- Test the converter without the server: `./rb convert path/to/file.io /tmp/out.json`.
- `demos/starfighter-5973` and `demos/pulse-5973` are the user's own designs, kept for demos.
  Don't delete or regenerate their files; their `model.json` came from the old design pipeline
  and has step notes the viewer no longer shows.
- The viewer (`viewer/index.html`) reads one `model.json`: `meshes`, `colors`, `lots`, `pieces`
  (`l` lot, `s` step, `d` way in, `u` parts it sits on, `m` position and rotation). Keep the
  converter's output and the demo files in that same format.
- After changing the converter, convert both demo `.io` files and check parts, steps and
  positions still match their `model.json`.
