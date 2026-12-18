Millennium Falcon (75192), built from a community LDD file (Miguel's, Brickshelf) imported by Studio.

- `falcon-75192-source.io`: the Studio file, untouched (7,586 parts, includes minifigs, poles and loose display items).
- `model.json`: what the viewer loads. The source with the loose items removed (7,173 parts): minifigs,
  creature, cockpit assembly, satellite dish and panel, escape pod, side rails, and floating rods and hoses.
- `fix.py` + `cfg.json` + `comps.json`: how that list was made. `comps.json` holds the detached groups of the
  source as piece indices; `cfg.json` says which to drop. fix.py needs the unedited model.json converted from the
  source `.io` (`./rb convert`) and `B.npy` (world boxes), so it is a record, not a one-command rebuild.
