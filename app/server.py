"""server.py [PORT]: the web app. Upload a Studio .io file, then step through it in the 3D viewer.

  GET  /                 upload page (web/index.html)
  GET  /view?m=ID        the viewer (viewer/index.html) for a demo or an upload
  GET  /model/ID.json    a model's data: demos/ID/model.json, else uploads/ID/model.json
  GET  /api/demos        the demo models: [{id, title, subtitle}]
  POST /api/convert      body: the .io file; ?name=FILE.io gives the title. Returns {id, title, pieces, steps, warnings}

Uploads are stored by content hash (uploads/ID/model.json), so the same file is converted once
and every link to it keeps working. Uploading it again after the converter changes converts it again. Listens on 127.0.0.1 unless HOST is set (HOST=0.0.0.0 to share).
"""
import hashlib, json, os, re, sys, threading, traceback
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs, unquote

import convert

ROOT = Path(__file__).resolve().parent.parent
DEMOS, UPLOADS = ROOT / "demos", ROOT / "uploads"
PAGES = {"/": ROOT / "web" / "index.html", "/view": ROOT / "viewer" / "index.html"}
MAX_UPLOAD = 100 << 20
ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
lock = threading.Lock()          # one conversion at a time: they share the part cache


def model_file(mid):
    if not ID.match(mid): return None
    for base in (DEMOS, UPLOADS):
        f = base / mid / "model.json"
        if f.is_file(): return f
    return None


class Handler(BaseHTTPRequestHandler):
    server_version = "BuildViewer"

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

    def do_GET(self):
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path in PAGES:
            return self.send(200, PAGES[path].read_bytes(), "text/html; charset=utf-8")
        if path == "/figure.json":
            return self.send(200, (ROOT / "viewer" / "figure.json").read_bytes(), cache="public, max-age=3600")
        if path == "/api/demos":
            out = []
            for d in sorted(DEMOS.iterdir()) if DEMOS.is_dir() else []:
                if (d / "model.json").is_file():
                    meta = json.loads((d / "meta.json").read_text()) if (d / "meta.json").is_file() else {}
                    out.append({"id": d.name, "title": meta.get("title", d.name), "subtitle": meta.get("subtitle", "")})
            return self.send(200, out)
        m = re.match(r"^/model/([^/]+)\.json$", path)
        if m and (f := model_file(m.group(1))):
            return self.send(200, f.read_bytes(), cache="public, max-age=3600")
        self.send(404, {"error": "Not found"})

    do_HEAD = do_GET

    def do_POST(self):
        url = urlparse(self.path)
        if url.path != "/api/convert": return self.send(404, {"error": "Not found"})
        try: size = int(self.headers.get("Content-Length", ""))
        except ValueError: return self.send(411, {"error": "The upload had no size."})
        if size <= 0: return self.send(400, {"error": "The file is empty."})
        if size > MAX_UPLOAD: return self.send(413, {"error": f"The file is larger than {MAX_UPLOAD >> 20} MB."})
        data = self.rfile.read(size)
        name = unquote(parse_qs(url.query).get("name", ["Model"])[0])
        title = re.sub(r"\.io$", "", os.path.basename(name), flags=re.I).strip()[:80] or "Model"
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


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", 8973))
    host = os.environ.get("HOST", "127.0.0.1")
    convert.library(); convert.colors(); convert.names()        # load the part library before the first upload
    print(f"Build viewer on http://{'localhost' if host == '127.0.0.1' else host}:{port}", flush=True)
    ThreadingHTTPServer((host, port), Handler).serve_forever()
