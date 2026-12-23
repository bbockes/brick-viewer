# Brick Viewer

A small web app: upload a model file and step through the build in 3D: a BrickLink Studio `.io`, an LDraw `.ldr`
or `.mpd`, or a LEGO Digital Designer `.lxf`. Turn the model around, follow its building steps, pull it apart layer
by layer, and tick parts off a checklist.

**PDF instructions** (the page button) makes a printable booklet in the browser: a cover, every step
with its parts and a picture, and a parts list. The camera is either automatic, with the model
centred and as large as fits (moving in when the new parts are small, with two close-ups and arrows when they
go on opposite ends), or your own: press **Use this view in PDF** on any step (or on the finished build, for the cover).
Steps without a saved view use the automatic one. Each step's new parts have one yellow line around them, as in LEGO's booklets. Saved views are kept in the browser, per model. On a canvas with several models, the PDF covers the model you have selected.

**Full screen** (the F key, or the row in Settings) hides the browser around the canvas; Esc leaves it.

**Screenshot** (the camera button, or the P key) saves a PNG of what is on screen, including in character
view, in HD or 4K, in screen, square, tall or wide shapes, with the scene or a transparent background.

**Character** in the display menu puts a figure on the build at true scale. Click it and the
camera flies down into its eyes; then walk around with the arrow keys (Shift to run, Space to
jump, drag to look, Esc to leave). On touch screens there's an arrow pad. The figure is built
from the part library by `./rb figure` into `viewer/figure.json`.

The plan for where this goes next is in [NEXT-STEPS.md](NEXT-STEPS.md).

## Run it

```bash
./rb serve
```

Then open http://localhost:8973, drop in a model file, and the viewer opens on the finished model.
`HOST=0.0.0.0 ./rb serve` opens it to other devices on your network.

### On GitHub Pages

https://bbockes.github.io/brick-viewer/ is a static copy of the site, with no server. On each push to `main` the
workflow in `.github/workflows/pages.yml` downloads the LDraw library and runs `./rb site`, which copies the repo's
files and adds `library/`: every part file, gzipped, and an index of their names (about 100 MB). Pages must be set to
deploy from GitHub Actions (Settings → Pages → Source). The pages use relative paths that match the repo's files, so
the home page lists the demos and the viewer opens them (`viewer/?m=ID` reads `demos/ID/model.json`).

There, a dropped model file is converted in the browser: `app/worker.js` runs `app/convert.py` itself in
[Pyodide](https://pyodide.org) (Python in WebAssembly, about 9 MB from jsDelivr the first time), through
`app/browser.py`, which fetches only the part files the model needs. The output is the server's. The model.json is
kept in the browser (IndexedDB, the 8 most recent), so its link works only there. The Falcon (7,500 parts) takes
about 11 seconds, small models a few, plus Pyodide's download the first time. Saving canvases of several models needs
`./rb serve`; on the static site the viewer hides those controls.

To try the static copy locally: `./rb site .site/brick-viewer`, then the "static" preview in `.claude/launch.json`
serves it at http://localhost:8975/brick-viewer/.

## Layout

```
rb                   ./rb serve (the app), ./rb convert FILE (one file, no server), ./rb site OUT (the static copy)
app/convert.py       model file (.io, .ldr, .mpd, .lxf) -> the viewer's model.json
app/lxf.py           LEGO Digital Designer .lxf -> LDraw text, for convert.py; app/ldraw.xml maps LDD's parts and colours
app/server.py        web server: upload page, viewer, conversions, demo list
app/site.py          the static copy for GitHub Pages: the repo's files and the part library, gzipped (library/)
app/worker.js        on the static copy: converts a model file in the browser with convert.py in Pyodide (app/browser.py)
index.html           home page: upload, recent uploads, demos
viewer/index.html    3D viewer; everything model-specific comes from model.json
demos/               demo models (each folder's model.json and meta.json); demos/shown.json picks the ones the home page lists
scenes/              saved canvases of several models (scenes/ID/scene.json: which models, and x/y/z/yaw for each; app/scenes.py merges them)
uploads/             converted uploads, one folder per file (by content hash); not in git
```

## How a file is converted

- The model is read with its steps in the file's order: the LDraw model inside a `.io` (a zip), an `.ldr` or `.mpd`
  as it is, or an `.lxf` (a zip of LDD's XML) turned into LDraw by `app/lxf.py`, which takes each LDD part and
  colour's LDraw counterpart from `app/ldraw.xml`, and steps from LDD's building guide when the file has one.
- Submodels are built in place: their steps come just before the step that adds them, and
  copies of one submodel added in the same step are built together.
- Any step with more than 15 parts (including a whole model saved without steps) is split into
  smaller steps: lowest layer first, up to 10 neighbouring parts a step. Smaller steps stay as
  they were set in Studio. Change `SPLIT_OVER` and `STEP_SIZE` in `app/convert.py` to adjust.
- Each part's 3D shape comes from the official LDraw Parts Library, not from BrickLink Studio.
  Names and BrickLink numbers come from the headers of those files, and parts packed in the file
  (a `.io`'s custom parts, an `.mpd`'s part sections) are used too. `app/colors.json` replaces some of LDraw's colour shades, and
  `app/library_fixes.json` realigns the few parts whose origin differs from Studio's.
- For pulling apart, each part slides off the earlier parts it touches. This is worked out from
  the parts' boxes, so a few parts on side studs or hinges may slide an unexpected way.

Not shown: parts with no shape in the library (the viewer lists them when it opens), prints and
stickers (parts show in their base colour), and flexible parts like hoses keep their unbent shape.

## Requirements

Python 3.9+ with numpy (`PY` picks the Python; see `requirements.txt`) and the LDraw library:
run `./rb library` once to download it into `ldraw/`, or set `LDRAW_DIR`. BrickLink Studio is not needed.

## Credits

Part shapes are from the [LDraw Parts Library](https://www.ldraw.org), licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (some older parts CC BY 2.0; each file says which).

The LDD to LDraw mapping (`app/ldraw.xml`) is maintained by Sylvain Sauvage, https://gitlab.com/sylvainls/lxf2ldr; it
has no explicit licence and is shared as free to use and modify.
