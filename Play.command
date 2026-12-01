#!/bin/bash
# Double-click this file on a Mac to open the game in your browser.
cd "$(dirname "$0")" || exit 1
exec python3 client/app.py
