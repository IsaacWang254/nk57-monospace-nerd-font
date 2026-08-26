#!/usr/bin/env bash
#
# Rebuild the patched fonts from the upstream NK57 Monospace OTFs.
#
# Only the four normal-width ("No") faces are patched — those are the ones
# that back the `NK57 Monospace` typographic family's RIBBI set, so they are
# what a terminal actually resolves for regular/bold/italic/bold-italic.
# NK57 ships 60 static faces across 5 widths; patching all of them would take
# an hour and produce nothing a terminal would ever select.
#
# Requires: fontforge, and the Nerd Fonts FontPatcher release unpacked
# somewhere (pass its path as $1, or set PATCHER_DIR).
#
set -euo pipefail

PATCHER_DIR="${1:-${PATCHER_DIR:-}}"
SRC_DIR="${SRC_DIR:-$HOME/Library/Fonts}"
OUT_DIR="${OUT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/fonts}"

if [[ -z "$PATCHER_DIR" || ! -f "$PATCHER_DIR/font-patcher" ]]; then
  echo "usage: $0 /path/to/FontPatcher   (dir containing font-patcher + src/glyphs)" >&2
  echo "get it: https://github.com/ryanoasis/nerd-fonts/releases/latest/download/FontPatcher.zip" >&2
  exit 1
fi

command -v fontforge >/dev/null || { echo "fontforge not found: brew install fontforge" >&2; exit 1; }

mkdir -p "$OUT_DIR"

# --name forces a single shared family across all four faces. Note that a
# concrete name-string REPLACES the family outright rather than appending
# "Nerd Font Mono" to it, so the full target name is spelled out here. Using
# just "NK57 Monospace" would collide with the unpatched font.
#
# Without --name at all, the patcher derives the family from each file's own
# name-table family ("NK57 Monospace Rg", "NK57 Monospace Bd", ...), which
# emits four SEPARATE one-face families and breaks bold/italic selection.
for face in "No Rg" "No Bd" "No Rg It" "No Bd It"; do
  src="$SRC_DIR/NK57 Monospace $face.otf"
  [[ -f "$src" ]] || { echo "missing source: $src" >&2; exit 1; }
  echo "==> patching $face"
  fontforge -script "$PATCHER_DIR/font-patcher" "$src" \
    --complete --mono --name "NK57 Monospace Nerd Font Mono" \
    --no-progressbars --quiet --outputdir "$OUT_DIR"
done

echo
echo "==> built:"
ls -1 "$OUT_DIR"
