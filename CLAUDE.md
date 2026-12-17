# LEGO rebuilds: how to make a new one

The user gives a LEGO set number. Design something new (not the set's own model) from that set's
parts, using as many of them as practical, built securely, and publish it in the shared guide.
Only `models/<name>/` changes per model; `viewer/index.html` and `tools/` are shared. If a tool
needs changing for a new model, keep the change general and re-run `./rb all starfighter-5973` to
confirm earlier models still pass and export unchanged.

## 1. Parts budget
- Folder name: `<short-name>-<set number>`, like `starfighter-5973`. `./rb new <name>`.
- Get the set's name and its BrickLink inventory (`bricklink.com/catalogItemInv.asp?S=<set>-1`).
  Copy only the **regular items** into `inventory-source.md` as `| qty | name | color | part |`.
  Leave out extras, counterparts, alternates, minifigures and stickers.
- `./rb inventory <name>`. For each part it can't match, find Studio's part with the Studio MCP
  `search_parts` tool and add it to `aliases.json`. Skip parts that can't be built with (stickers,
  printed minifig parts).

## 2. Concept
- Study the inventory: the large and distinctive parts, colour counts, what can be mirrored
  (left/right pairs), and the special parts (hinges, clips, wheels, canopies).
- Propose two or three concepts that suit those parts, each with a rough share of the set it would
  use, and let the user pick before designing. A new model, not a copy of the set's own build.

## 3. Design (`build.py`)
- Start from the template; `models/starfighter-5973/build.py` shows the full pattern (`W.put`,
  `Frame`, mirrored pairs, `step()` notes).
- Build the core structure first, then render (`./rb render <name> shape-1`) and show the user
  before adding detail.
- Aim for the most parts used, without decoration that isn't attached properly. `./rb export`
  reports the share of the set used.

### Faster: shape first (new models)
- Write `build.py` with `tools/kit.py` (`Builder.put` places by stud grid: no outline guesswork for
  teeth, plants or round bricks; long steps split themselves; `finish()` fixes build order).
- Sculpt organic forms (creatures, rock, hulls) with `tools/shape.py`: `Shape().tube/ball/box/cut`,
  then `fill()` lays bonded bricks, drops what can't be held and tests strength itself; `cap()`
  rounds the top. Put special bricks (side studs for wings) inside a shape with `fixed=`.
- Reuse `tools/parts.py` (rock blocks, round towers, battlements, rubble, ground cover, spikes,
  upright wings) before writing new placement code. `models/castle-dragon/build.py` shows it all.
- Iterate live: `./rb serve` and `./rb dev <name>`, then open
  `/viewer/live.html?m=<name>`. Every save rebuilds, checks and reloads the 3D view.

## 4. Rules (all must pass: `./rb check <name>`)
- **Budget**: never more of a part and colour than the set has.
- **Fit**: no collisions; every part connected into one model.
- **Seating** (`tools/security.py`): every part has one fully used face (all top studs, all
  bottom holes, or all side studs joined); large faces may leave a third unused if 4+ are joined.
- **Strength**: any split of the model must break enough joints for the weight that comes off
  (1 for single-stud parts, 2 up to three 1x1 bricks' volume, 3 up to twelve, 4 above).
- **Order** (`tools/check_order.py`): each step's parts attach to what's built and slide in from
  a clear direction.
- **Steps**: about 3-8 parts each, grouped into sections, each with a short plain instruction.
- Software can't feel grip: check clips, hinges and long overhangs by render, and say so.

## 5. Export and check in Studio
- Fill in `meta.json` (title, subtitle "Built from LEGO set N", key = folder
  name). `./rb all <name>`.
- Ask the user to open `models/<name>/<name>.io` in Studio and confirm it looks right.

## 6. Publish the guide
- Each model gets its own artifact: publish `viewer/index.html` as `index.html` and
  `models/<name>/model.json` as `model.json`, titled "<Title> Build Guide".
- Before publishing, preview it: `./rb serve`, then `/viewer/?m=<name>` at desktop and phone sizes.
- Save the artifact link in `meta.json`. When the shared page changes, republish every model's
  artifact (links are in each meta.json).

## Free builds (an idea, no set)
When the user gives an idea instead of a set number, everything above applies except step 1:
- Folder name: `<short-name>` (no set number). `./rb new <name> --free` writes a `meta.json` with
  `"free": true`; there is no inventory to fetch.
- Parts: any part in `palette.md`, in any colour LEGO made it in (`tools/budget.py` checks both).
  Pick 3-5 colours with the user and list them in `meta.json` `colors`. For a part outside the
  palette, search the index (`tools/checker/data/part-index.json`, built by `./rb index`): use only
  parts with `"checker": true` and `snaps` "part" or "primitives", and add them to `extra_parts`.
  Render parts marked unofficial before relying on them. Studio's colour list misses some older
  colours: after checking BrickLink sells it, allow one with `"part:colour"` in `extra_parts`.
- Concepts: propose two or three with a rough size and piece count, instead of a share of a set.
- Aim for a sturdy, good-looking model with sensible part choices, not the most parts.
- `./rb export` also writes `bricklink-wanted-list.xml` (upload at BrickLink: Want > Upload) and
  `parts-list.md`. Point the user to them when the model is done.
