#!/bin/bash
# rb: run one stage of the pipeline for a model in models/.
#
#   ./rb new MODEL [--free]  start models/MODEL from the template files (--free: no set, palette parts)
#   ./rb inventory MODEL     inventory-source.md (+ aliases.json) -> inventory.json
#   ./rb build MODEL         run MODEL/build.py -> model.ldr + steps.json
#   ./rb check MODEL         parts budget, collisions, connections, seating, strength, build order
#   ./rb render MODEL [NAME] four views -> MODEL/renders/NAME.png (default: latest)
#   ./rb export MODEL        re-check, then write MODEL/MODEL.io (Studio) and MODEL/model.json (guide)
#   ./rb all MODEL           build, check and export
#   ./rb serve               preview every guide at http://localhost:8973/viewer/?m=MODEL
#   ./rb index               rebuild the part index from Studio's files and check palette.md
#   ./rb dev MODEL           watch build.py: on every save rebuild, check and refresh the live viewer
#                            (http://localhost:8973/viewer/live.html?m=MODEL, with ./rb serve running)
set -eo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
PY="${PY:-/Users/Brendan/mcp-servers/BrickLink-Studio-MCP/.venv/bin/python}"
export PYTHONDONTWRITEBYTECODE=1
cmd="$1"; m="$2"; D="$ROOT/models/$m"
need() { [ -n "$m" ] && [ -d "$D" ] || { echo "No model folder models/$m"; exit 1; }; }
check() {
  local ok=0
  echo "== fit, collisions, connections, budget"; "$PY" "$ROOT/tools/check.py" "$D/model.ldr" | tail -1 || ok=1
  echo "== seating and strength"; "$PY" "$ROOT/tools/security.py" "$D/model.ldr" | tail -1 || ok=1
  echo "== build order"; "$PY" "$ROOT/tools/check_order.py" "$D/model.ldr" | tail -1 || ok=1
  return $ok
}
case "$cmd" in
  new)
    [ -n "$m" ] && [ ! -e "$D" ] || { echo "Give a new model name, like ./rb new hovercraft-6000"; exit 1; }
    cp -R "$ROOT/models/_template" "$D"
    if [ "$3" = "--free" ]; then
      rm "$D/inventory-source.md" "$D/aliases.json"
      printf '{\n  "title": "Model name",\n  "subtitle": "An original LEGO design",\n  "key": "%s",\n  "free": true,\n  "colors": [],\n  "extra_parts": [],\n  "artifact": ""\n}\n' "$m" > "$D/meta.json"
      echo "Created free build models/$m. Next: fill in meta.json (title; colors to limit colours; extra_parts beyond palette.md)."
    else echo "Created models/$m. Next: fill in inventory-source.md and meta.json."; fi ;;
  inventory) need; "$PY" "$ROOT/tools/inventory.py" "$D" ;;
  build) need; "$PY" "$D/build.py" ;;
  check) need; check ;;
  render) need; mkdir -p "$D/renders"; "$PY" "$ROOT/tools/render.py" "$D/renders/${3:-latest}.png" "$D/model.ldr"; echo "$D/renders/${3:-latest}.png" ;;
  export) need; "$PY" "$ROOT/tools/export.py" "$D" ;;
  all) need; "$PY" "$D/build.py"; check; "$PY" "$ROOT/tools/export.py" "$D" ;;
  index) "$PY" "$ROOT/tools/index.py" ;;
  dev)
    need; echo "Watching models/$m (Ctrl-C to stop). Live view: http://localhost:8973/viewer/live.html?m=$m"
    last=""
    while true; do
      now=$(stat -f %m "$D/build.py" "$D/meta.json" "$ROOT"/tools/{kit,shape,parts}.py 2>/dev/null | tr '\n' ' ')
      if [ "$now" != "$last" ]; then
        last="$now"; echo "== $(date +%H:%M:%S) rebuilding"
        if "$PY" "$D/build.py" && "$PY" "$ROOT/tools/export.py" "$D" --preview | grep -v "^ways in\|^parts per step"; then :; else echo "build failed"; fi
      fi
      sleep 1
    done ;;
  serve)
    echo "Open http://localhost:8973/viewer/?m=MODEL  (models: $(ls "$ROOT/models" | grep -v '^_' | tr '\n' ' '))"
    exec python3 -m http.server 8973 --bind 127.0.0.1 --directory "$ROOT" ;;
  *) sed -n '2,14p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
