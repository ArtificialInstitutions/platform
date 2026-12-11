#!/bin/bash
# Double-click this file on a Mac to play the escalation wargame at home with your own AI (LM Studio or Ollama).
# A page opens in your browser: pick your AI, play against seven house AIs or let your AI lead all eight nations.
# The first time, it may set up what the game needs (Python with numpy, about 30 MB) in the hidden folder
# .runtime beside this file. Nothing is installed anywhere else. Keep this window open while you play.
cd "$(dirname "$0")" || exit 1
HERE="$(pwd)"
RT="$HERE/.runtime"
CANDIDATES="python3.13 python3.12 python3.11 python3.10 python3.9 python3"

has_numpy() { "$1" -c 'import sys, numpy; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1; }
usable() {   # a Python 3.9 or newer that runs without asking to install Apple's developer tools
  local p
  p="$(command -v "$1" 2>/dev/null)" || return 1
  if [ "$p" = /usr/bin/python3 ] && ! xcode-select -p >/dev/null 2>&1; then return 1; fi
  "$p" -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1
}

PY=""
if [ -x "$RT/venv/bin/python" ] && has_numpy "$RT/venv/bin/python"; then PY="$RT/venv/bin/python"; fi
if [ -z "$PY" ]; then
  for c in $CANDIDATES; do
    if usable "$c" && has_numpy "$c"; then PY="$(command -v "$c")"; break; fi
  done
fi
if [ -z "$PY" ]; then
  echo "Getting ready, once: setting up what the game needs (about 30 MB)..."
  rm -rf "$RT/venv"
  for c in $CANDIDATES; do
    if usable "$c" && "$c" -m venv "$RT/venv" >/dev/null 2>&1; then
      "$RT/venv/bin/python" -m pip install -q --disable-pip-version-check numpy && PY="$RT/venv/bin/python"
      break
    fi
  done
fi
if [ -z "$PY" ]; then   # no Python on this Mac: uv (astral.sh) brings its own, into .runtime only
  rm -rf "$RT/venv"
  UV="$(command -v uv 2>/dev/null)"
  if [ -z "$UV" ] && [ -x "$RT/uv/uv" ]; then UV="$RT/uv/uv"; fi
  if [ -z "$UV" ]; then
    curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR="$RT/uv" UV_NO_MODIFY_PATH=1 INSTALLER_NO_MODIFY_PATH=1 sh >/dev/null 2>&1
    UV="$RT/uv/uv"
  fi
  if [ -x "$UV" ] && "$UV" venv -q --python 3.12 "$RT/venv" && "$UV" pip install -q --python "$RT/venv/bin/python" numpy; then
    PY="$RT/venv/bin/python"
  fi
fi
if [ -z "$PY" ]; then
  echo "The game could not set up Python on this Mac. Install Python from https://www.python.org/downloads/"
  echo "and double-click this file again."
  read -r -p "Press Enter to close. "
  exit 1
fi
exec "$PY" -u client/home.py "$@"
