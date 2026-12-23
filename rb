#!/bin/bash
# rb: run the Brick Viewer web app.
#
#   ./rb serve [PORT]          start the app at http://localhost:8973 (HOST=0.0.0.0 to open it to your network)
#   ./rb library              download the LDraw part library into ldraw/ (once; about 140 MB)
#   ./rb figure               rebuild viewer/figure.json (the figure for character view) from the part library
#   ./rb convert FILE [OUT]    convert one model file (.io, .ldr, .mpd, .lxf) to the viewer's model.json, no server
#   ./rb site OUT             build the static copy of the site (GitHub Pages) into OUT, part library included
set -eo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-/Users/Brendan/mcp-servers/BrickLink-Studio-MCP/.venv/bin/python}"   # any Python 3.9+ with numpy
[ -x "$PY" ] || PY=python3
export PYTHONDONTWRITEBYTECODE=1
case "$1" in
  serve) exec "$PY" "$ROOT/app/server.py" "${@:2}" ;;
  library)
    [ ! -e "$ROOT/ldraw" ] || { echo "ldraw/ is already there. Delete it to download again."; exit 1; }
    tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
    curl -fL -o "$tmp/complete.zip" https://library.ldraw.org/library/updates/complete.zip
    "$PY" -I -m zipfile -e "$tmp/complete.zip" "$tmp/x"
    mv "$tmp/x/ldraw" "$ROOT/ldraw" ;;
  figure) exec "$PY" "$ROOT/app/figure.py" "${@:2}" ;;
  site) [ -n "$2" ] || { echo "Give a folder: ./rb site .site/brick-viewer"; exit 1; }; exec "$PY" "$ROOT/app/site.py" "${@:2}" ;;
  convert) [ -n "$2" ] || { echo "Give a file: ./rb convert model.io (or .ldr, .mpd, .lxf)"; exit 1; }; exec "$PY" "$ROOT/app/convert.py" "${@:2}" ;;
  *) sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
