"""site.py OUT: the static copy of the site (GitHub Pages), where model files are converted in the browser.

OUT gets the repo's files (those git tracks, plus new ones it doesn't ignore) and library/, the LDraw part library
for app/worker.js: index.json lists every file convert.library() finds, by the same names, and each one is
gzipped at library/NAME.gz (library/3001.dat.gz, library/s/3001s01.dat.gz, library/48/4-4cyli.dat.gz).
LDConfig.ldr (colours) and LDraw's licence files are copied as they are. The workflow in .github/workflows/pages.yml
runs this; locally, `./rb site .site/brick-viewer` and the "static" preview serve it at /brick-viewer/.
"""
import gzip, json, os, shutil, subprocess, sys, time
from pathlib import Path

import convert

ROOT = Path(__file__).resolve().parent.parent
LICENCE = ("CAreadme.txt", "CAlicense.txt", "CAlicense4.txt")


def repo_files(out):
    """The repo's files as the working tree has them: tracked ones and new ones not ignored, not under OUT."""
    ls = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                        cwd=ROOT, check=True, capture_output=True).stdout.decode().split("\0")
    for rel in sorted(set(filter(None, ls))):
        f = ROOT / rel
        if f.is_file() and not f.resolve().is_relative_to(out): yield rel, f


def build(out):
    out = Path(out).resolve()
    if out == ROOT or ROOT.is_relative_to(out): sys.exit("OUT must be a new folder, not the repo or one around it.")
    if out.exists(): shutil.rmtree(out)
    t = time.time(); n = 0
    for rel, f in repo_files(out):
        (out / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, out / rel); n += 1
    lib = out / "library"; lib.mkdir()
    index = convert.library(); size = 0
    for key, path in sorted(index.items()):
        dest = lib / (key + ".gz"); dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(z := gzip.compress(path.read_bytes(), 9, mtime=0)); size += len(z)
    (lib / "index.json").write_text(json.dumps(sorted(index), separators=(",", ":")))
    for name in ("LDConfig.ldr",) + LICENCE:
        if (convert.LDRAW / name).is_file(): shutil.copy2(convert.LDRAW / name, lib / name)
    print(f"{out}: {n} site files, {len(index)} library files ({size / 1e6:.0f} MB gzipped) in {time.time() - t:.0f}s")


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    build(sys.argv[1])
