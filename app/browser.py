"""browser.py: convert.py in the browser, for the static copy of the site (GitHub Pages), which has no server.

app/worker.js runs this in Pyodide. The part library is the site's library/ folder (made by app/site.py): index.json
names every file, and convert.py reads them as it would from ldraw/. Before a conversion, the files the model needs
are fetched in a few rounds (each part's file names the files it is built from), many at a time; a file found
missing later is fetched then, on its own. The conversion itself is convert.convert(), unchanged, on the model
convert.read_model() read for the fetching (.io, .ldr, .mpd or .lxf). For an .lxf, app/ldraw.xml (LDD's parts in
LDraw terms, 1.6 MB) is fetched first, beside lxf.py.
"""
import gzip, io, json, os, zipfile

import convert
from pyodide.ffi import to_js
import js

LIB = "/lib/"                      # where fetched files go in Pyodide's file system
_fetch_now = None


class LibFile:
    """One file of the library, as convert.library() hands it out (convert.py only calls read_text)."""
    __slots__ = ("key",)

    def __init__(self, key):
        self.key = key

    def read_text(self, encoding="utf-8", errors="strict"):
        return read(self.key).decode(encoding, errors)


def read(key):
    path = LIB + key
    if not os.path.exists(path): _fetch_now(key)
    with open(path, "rb") as f: b = f.read()
    if b[:2] == b"\x1f\x8b":                                          # still gzipped (the site stores them so)
        b = gzip.decompress(b)
        with open(path, "wb") as f: f.write(b)
    return b


def setup(keys, fetch_now):
    """keys: the library's file names, one per line. fetch_now(key) fetches one file into LIB before returning."""
    global _fetch_now
    _fetch_now = fetch_now
    convert._index = {k: LibFile(k) for k in keys.split("\n") if k}


def is_lxf(data):
    """An LDD file (a zip with an .lxfml), which needs app/ldraw.xml. A .io holding one as well is let through too."""
    if data[:2] != b"PK": return False
    try: return any(n.lower().endswith(".lxfml") for n in zipfile.ZipFile(io.BytesIO(data)).namelist())
    except zipfile.BadZipFile: return False


async def prefetch(data, fetch_many, fetch_app):
    """Read the model, and fetch every library file its parts are built from, the way convert.Shapes finds them."""
    if is_lxf(data) and not os.path.exists("/app/ldraw.xml"): await fetch_app("ldraw.xml")
    text, custom, studio = convert.read_model(data)
    subs = convert.submodels(text)
    index = convert.library()

    def where(key):
        if key in custom: return None
        if key in index: return key
        if "/" in key and key.split("/", 1)[1] in index: return key.split("/", 1)[1]
        return None

    todo, seen = set(), set()
    for lines in subs.values():
        for ln in lines:
            t = ln.split(None, 14)
            if len(t) == 15 and t[0] == "1":
                r = convert.norm(t[14])
                if r not in subs: todo |= {r, r + ".dat"}
    while todo:
        seen |= todo
        keys = {where(k) for k in todo} - {None}
        await fetch_many("\n".join(sorted(k for k in keys if not os.path.exists(LIB + k))))
        nxt = set()
        for k in todo:
            src = custom.get(k) if k in custom else (read(where(k)).decode("utf-8-sig", "replace") if where(k) else "")
            for ln in src.splitlines():
                t = ln.split()
                if len(t) >= 15 and t[0] == "1": nxt.add(convert.norm(" ".join(t[14:])))
        todo = nxt - seen
    return text, custom, studio


def result(d):
    return to_js(d, dict_converter=js.Object.fromEntries)


async def convert_file(data, title, key, fetch_many, fetch_app):
    """Model file bytes (a Uint8Array) -> {json, title, pieces, steps, warnings}, the model.json the server would make,
    or {error}. fetch_app(name) fetches one of the app's files (beside convert.py) into /app."""
    data = data.to_bytes()
    try:
        parsed = await prefetch(data, fetch_many, fetch_app)
        read_model, convert.read_model = convert.read_model, lambda _: parsed   # the file is already read
        try: d = convert.convert(data, title)
        finally: convert.read_model = read_model
    except convert.BadFile as e:
        return result({"error": str(e)})
    d["meta"]["key"] = key
    return result({"json": json.dumps(d, separators=(",", ":")), "title": d["meta"]["title"], "pieces": len(d["pieces"]),
                   "steps": 1 + max(p["s"] for p in d["pieces"]), "warnings": d["meta"].get("warnings", [])})
