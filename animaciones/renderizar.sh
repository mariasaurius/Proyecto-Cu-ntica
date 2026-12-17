#!/usr/bin/env bash
# uso: bash renderizar.sh [l|h] [Escena ...]    (l: prueba rápida, h: calidad final 1080p en videos/)
cd "$(dirname "$0")"
PY="../../Entrega-3-No-Lineal/Video/.venv/Scripts/python.exe"   # entorno que ya tiene Manim
q="${1:-h}"; shift
[ $# -eq 0 ] && set -- $(grep -oE '^class E[0-9]+_[A-Za-z]+' escenas.py | cut -d' ' -f2)
"$PY" -m manim render -q"$q" --progress_bar none -v WARNING escenas.py "$@" || exit 1
[ "$q" = h ] && mkdir -p videos && for e in "$@"; do cp "media/videos/escenas/1080p60/$e.mp4" videos/; done
exit 0
