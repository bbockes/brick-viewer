The cleaned-up Falcon (`../falcon-75192`) placed inside the hangar MOC (`hangar-source.io`, converted with `./rb convert`).

`merge.py YAW X Z OUT` does the merge: it turns the Falcon about its centre by YAW degrees, centres it at (X, Z), lowers it
so its feet rest on the hangar floor (y = -16), and appends its steps after the hangar's. This demo used `0 -150 -700` (nose straight at the window, as in the film).
It reads the converted hangar and the Falcon's scratch files, so like `../falcon-75192/fix.py` it is a record, not a one-command rebuild.
