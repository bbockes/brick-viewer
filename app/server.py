"""server.py [PORT]: the web app. Upload a model file (.io, .ldr, .mpd, .lxf), then step through it in the 3D viewer.

  GET  /                 upload page (index.html)
  GET  /viewer/?m=ID     the viewer (viewer/index.html) for a demo, an upload or a scene; /view?m=ID (old links) goes there
  GET  /model/ID.json    a model's data: demos/ID/model.json, else uploads/ID/model.json, or a scene's models merged
  GET  /demos/...        demos/shown.json (the demos the home page lists) and each demo's meta.json and model.json, as files
  GET  /favicon.png      the site's icon, and /apple-touch-icon.png for iPhone home screens
  GET  /api/models       every demo and upload: [{id, title, subtitle}]
  POST /api/convert      body: the model file; ?name=FILE.io (or .ldr, .mpd, .lxf) gives the title. Returns {id, title, pieces, steps, warnings}

The pages use relative paths and the server's paths match the repo's files, so a static copy of the repo
(GitHub Pages) shows the home page and opens the demos; uploads and scenes need this server.

Uploads are stored by content hash (uploads/ID/model.json), so the same file is converted once
and every link to it keeps working. Uploading it again after the converter changes converts it again. Listens on 127.0.0.1 unless HOST is set (HOST=0.0.0.0 to share).
"""
import hashlib, json, os, re, secrets, sys, threading, traceback
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote

import convert, scenes

ROOT = Path(__file__).resolve().parent.parent
DEMOS, UPLOADS = ROOT / "demos", ROOT / "uploads"
PAGES = {"/": ROOT / "index.html", "/index.html": ROOT / "index.html",
         "/viewer/": ROOT / "viewer" / "index.html", "/viewer/index.html": ROOT / "viewer" / "index.html"}
FILES = {"/viewer/figure.json": ROOT / "viewer" / "figure.json", "/demos/shown.json": DEMOS / "shown.json",
         "/favicon.png": ROOT / "favicon.png", "/apple-touch-icon.png": ROOT / "apple-touch-icon.png"}
MAX_UPLOAD = 100 << 20
ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
lock = threading.Lock()          # one conversion at a time: they share the part cache


def model_file(mid):
    if not ID.match(mid): return None
    for base in (DEMOS, UPLOADS):
        f = base / mid / "model.json"
        if f.is_file(): return f
    return None


_cache = {}
def load_model(mid):
    """A demo or upload's model.json as a dict (kept in memory while unchanged, since scenes load several at once)."""
    f = model_file(mid)
    if not f: return None
    key = (str(f), f.stat().st_mtime_ns)
    if key not in _cache:
        _cache.clear() if len(_cache) > 6 else None
        _cache[key] = json.loads(f.read_text())
    return _cache[key]


def model_title(f):
    """Title and subtitle from the start of a model.json without parsing the whole file."""
    try:
        head = f.open("rb").read(3000).decode("utf-8", "ignore")
        t = re.search(r'"title":\s*"((?:[^"\\]|\\.)*)"', head); u = re.search(r'"subtitle":\s*"((?:[^"\\]|\\.)*)"', head)
        return (json.loads('"' + t.group(1) + '"') if t else f.parent.name), (json.loads('"' + u.group(1) + '"') if u else "")
    except Exception:
        return f.parent.name, ""


def all_models():
    out = []
    for base in (DEMOS, UPLOADS):
        for d in sorted(base.iterdir()) if base.is_dir() else []:
            if (d / "model.json").is_file():
                meta = json.loads((d / "meta.json").read_text()) if (d / "meta.json").is_file() else None
                t, u = (meta.get("title", d.name), meta.get("subtitle", "")) if meta else model_title(d / "model.json")
                out.append({"id": d.name, "title": t, "subtitle": u})
    return out


class Handler(BaseHTTPRequestHandler):
    server_version = "BrickViewer"

    def send(self, code, body, kind="application/json", cache="no-cache"):
        if isinstance(body, (dict, list)): body = json.dumps(body).encode()
        elif isinstance(body, str): body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if self.command != "HEAD": self.wfile.write(body)

    def redirect(self, to):
        self.send_response(302)
        self.send_header("Location", to)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in ("/view", "/view/", "/viewer"):      # old links, and the viewer without its slash (its paths are relative to /viewer/)
            return self.redirect("/viewer/" + ("?" + url.query if url.query else ""))
        if url.path in PAGES:
            return self.send(200, PAGES[url.path].read_bytes(), "text/html; charset=utf-8")
        d = re.match(r"^/demos/([^/]+)/(meta|model)\.json$", url.path)
        f = FILES.get(url.path) or (DEMOS / d.group(1) / f"{d.group(2)}.json" if d and ID.match(d.group(1)) else None)
        if f and f.is_file():
            png = f.suffix == ".png"
            return self.send(200, f.read_bytes(), "image/png" if png else "application/json",
                             cache="public, max-age=3600" if png or f.name in ("model.json", "figure.json") else "no-cache")
        path = url.path.rstrip("/") or "/"
        if path == "/api/models":
            return self.send(200, all_models())
        m = re.match(r"^/model/([^/]+)\.json$", path)
        if m and scenes.scene_file(m.group(1)):
            sid = m.group(1); sc = scenes.read(sid); sc["key"] = sid
            return self.send(200, json.dumps(scenes.build(sc, load_model), separators=(",", ":")))
        if m and (f := model_file(m.group(1))):
            return self.send(200, f.read_bytes(), cache="public, max-age=3600")
        self.send(404, {"error": "Not found"})

    do_HEAD = do_GET

    def do_POST(self):
        url = urlparse(self.path)
        if url.path.startswith("/api/scene"): return self.scene_post(url.path)
        if url.path != "/api/convert": return self.send(404, {"error": "Not found"})
        try: size = int(self.headers.get("Content-Length", ""))
        except ValueError: return self.send(411, {"error": "The upload had no size."})
        if size <= 0: return self.send(400, {"error": "The file is empty."})
        if size > MAX_UPLOAD: return self.send(413, {"error": f"The file is larger than {MAX_UPLOAD >> 20} MB."})
        data = self.rfile.read(size)
        name = unquote(parse_qs(url.query).get("name", ["Model"])[0])
        title = re.sub(r"\.(io|ldr|mpd|lxf)$", "", os.path.basename(name), flags=re.I).strip()[:80] or "Model"
        mid = hashlib.sha256(data).hexdigest()[:16]
        out = UPLOADS / mid / "model.json"
        try:
            with lock:
                old = json.loads(out.read_text())["meta"].get("converter") if out.is_file() else None
                if old != convert.VERSION:
                    d = convert.convert(data, title)
                    d["meta"]["key"] = mid
                    out.parent.mkdir(parents=True, exist_ok=True)
                    tmp = out.with_suffix(".tmp")
                    tmp.write_text(json.dumps(d, separators=(",", ":")))
                    tmp.replace(out)
            d = json.loads(out.read_text())
        except convert.BadFile as e:
            return self.send(400, {"error": str(e)})
        except Exception:
            traceback.print_exc()
            return self.send(500, {"error": "Something went wrong reading this file."})
        self.send(200, {"id": mid, "title": d["meta"]["title"], "pieces": len(d["pieces"]),
                        "steps": 1 + max(p["s"] for p in d["pieces"]), "warnings": d["meta"].get("warnings", [])})

    def scene_post(self, path):
        """POST /api/scene {models: [ids]} makes a scene; /api/scene/ID/add {model}, /layout {models: [{x,y,z,yaw}]}, /remove {index} change one."""
        try: body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        except ValueError: return self.send(400, {"error": "Bad request."})
        parts = path.strip("/").split("/")
        def add(sc, mid):
            d = load_model(mid)
            if d is None: raise KeyError(mid)
            e = {"id": mid, "x": 0, "y": 0 if not sc["models"] else None, "z": 0, "yaw": 0}
            if sc["models"]:
                x1, zc = scenes.beside(sc, load_model); a, b, c0, c1 = scenes.extent(d); cx, cz = scenes.centre(d)
                e["x"] = round(x1 + scenes.GAP - a); e["z"] = round(zc - cz)
            sc["models"].append(e)
        try:
            with lock:
                if parts == ["api", "scene"]:
                    sc = {"title": body.get("title") or "New scene", "models": []}
                    for mid in body.get("models", []): add(sc, mid)
                    sid = "s-" + secrets.token_hex(4); scenes.write(sid, sc)
                    return self.send(200, {"id": sid})
                if len(parts) == 4 and scenes.scene_file(parts[2]):
                    sid, op = parts[2], parts[3]; sc = scenes.read(sid)
                    if op == "add": add(sc, body.get("model", ""))
                    elif op == "layout":
                        for e, n in zip(sc["models"], body.get("models", [])):
                            for k in ("x", "y", "z", "yaw"):
                                if isinstance(n.get(k), (int, float)): e[k] = round(n[k], 3)
                    elif op == "remove":
                        i = body.get("index")
                        if isinstance(i, int) and 0 <= i < len(sc["models"]): sc["models"].pop(i)
                    elif op == "title": sc["title"] = str(body.get("title", ""))[:80] or sc["title"]
                    else: return self.send(404, {"error": "Not found"})
                    scenes.write(sid, sc)
                    return self.send(200, {"id": sid})
        except KeyError:
            return self.send(404, {"error": "That model is gone."})
        self.send(404, {"error": "Not found"})


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", 8973))
    host = os.environ.get("HOST", "127.0.0.1")
    convert.library(); convert.colors(); convert.fixes()        # load the part library before the first upload
    print(f"Brick Viewer on http://{'localhost' if host == '127.0.0.1' else host}:{port}", flush=True)
    ThreadingHTTPServer((host, port), Handler).serve_forever()
