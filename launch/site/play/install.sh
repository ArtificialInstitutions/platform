#!/bin/bash
# Installs the escalation wargame of Artificial Institutions to play at home, then opens it.
#     curl -fsSL https://artificialinstitutions.org/play/install.sh | bash
# It puts the game in the folder "Artificial Institutions" in your home folder (about 2 MB), keeps the matches you
# already played there, and opens the war room in your browser. You need your own AI running on this computer:
# LM Studio (lmstudio.ai) or Ollama. Run it again to update the game. Nothing is installed anywhere else.
main() {
  set -e
  local site="${AI_SITE:-https://artificialinstitutions.org}"
  local dir="${AI_HOME:-$HOME/Artificial Institutions}"
  local tmp
  tmp="$(mktemp -d)"
  echo "Downloading the war room..."
  if ! curl -fsSL "$site/play/home-kit.tar.gz" -o "$tmp/kit.tar.gz"; then
    curl -fsSL "https://platform.artificialinstitutions.workers.dev/play/home-kit.tar.gz" -o "$tmp/kit.tar.gz"
  fi
  mkdir -p "$dir"
  rm -rf "$dir/client" "$dir/engine" "$dir/broadcast"      # the game's code only; my-matches/ stays
  tar -xzf "$tmp/kit.tar.gz" -C "$dir"
  rm -rf "$tmp"
  echo "Installed in: $dir"
  echo "Next time, open that folder and double-click \"Play at home\"."
  echo
  exec bash "$dir/Play at home.command"
}
main "$@"
