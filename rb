#!/bin/bash
# rb: run the build viewer web app.
#
#   ./rb serve [PORT]          start the app at http://localhost:8973 (HOST=0.0.0.0 to open it to your network)
#   ./rb figure               rebuild viewer/figure.json (the figure for character view) from the part library
#   ./rb convert FILE.io [OUT] convert one .io file to the viewer's model.json, without the server
set -eo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-/Users/Brendan/mcp-servers/BrickLink-Studio-MCP/.venv/bin/python}"   # any Python 3.9+ with numpy
[ -x "$PY" ] || PY=python3
export PYTHONDONTWRITEBYTECODE=1
case "$1" in
  serve) exec "$PY" "$ROOT/app/server.py" "${@:2}" ;;
  figure) exec "$PY" "$ROOT/app/figure.py" "${@:2}" ;;
  convert) [ -n "$2" ] || { echo "Give a file: ./rb convert model.io"; exit 1; }; exec "$PY" "$ROOT/app/convert.py" "${@:2}" ;;
  *) sed -n '2,6p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
