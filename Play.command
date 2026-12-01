#!/bin/bash
# Double-click this file on a Mac to open the game in your browser.
cd "$(dirname "$0")" || exit 1
for python in python3.14 python3.13 python3.12 python3.11 python3; do
  if command -v "$python" >/dev/null 2>&1 && "$python" -c 'import sys; sys.exit(sys.version_info < (3, 11))'; then
    exec "$python" client/app.py
  fi
done
echo "Python 3.11 or newer was not found. Install it from https://www.python.org/downloads/ and double-click this file again."
read -r -p "Press Enter to close. "
