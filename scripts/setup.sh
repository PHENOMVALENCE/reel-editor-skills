#!/usr/bin/env bash
# reel-editor-skills setup: python deps, fonts, ffmpeg check.
#   bash scripts/setup.sh          install deps + download fonts into ./fonts
#   bash scripts/setup.sh --check  only report what's missing
set -u
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FONTS="$REPO/fonts"
CHECK_ONLY=0; [ "${1:-}" = "--check" ] && CHECK_ONLY=1
ok(){ printf "  \033[32m✔\033[0m %s\n" "$1"; }
bad(){ printf "  \033[31m✘\033[0m %s\n" "$1"; MISSING=1; }
MISSING=0

echo "reel-editor-skills setup  ($REPO)"
echo "1) ffmpeg"
if command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null; then ok "$(ffmpeg -version | head -1 | cut -c1-40)"
else bad "ffmpeg not found → macOS: brew install ffmpeg | Ubuntu: sudo apt install ffmpeg | Windows: winget install ffmpeg"; fi

echo "2) python packages"
PY=$(command -v python3 || command -v python)
if [ -z "$PY" ]; then bad "python3 not found (need 3.10+)"; else
  for m in numpy PIL cv2; do
    if $PY -c "import $m" 2>/dev/null; then ok "$m"; else
      if [ $CHECK_ONLY = 1 ]; then bad "$m missing"; else
        $PY -m pip install -q -r "$REPO/engine/requirements.txt" 2>/dev/null || \
        $PY -m pip install -q --break-system-packages -r "$REPO/engine/requirements.txt" && ok "$m installed"; fi
    fi
  done
  $PY -c "import faster_whisper" 2>/dev/null && ok "faster-whisper (transcription)" || \
    echo "  · optional: pip install faster-whisper   (word-timed captions from speech)"
fi

echo "3) fonts → $FONTS"
mkdir -p "$FONTS"
BASE="https://github.com/google/fonts/raw/main/ofl"
declare -a LIST=(
  "archivoblack/ArchivoBlack-Regular.ttf|ArchivoBlack-Regular.ttf"
  "montserrat/Montserrat%5Bwght%5D.ttf|Montserrat[wght].ttf"
  "lora/Lora-Italic%5Bwght%5D.ttf|Lora-Italic-Variable.ttf"
  "anton/Anton-Regular.ttf|Anton-Regular.ttf"
  "bebasneue/BebasNeue-Regular.ttf|BebasNeue-Regular.ttf"
  "inter/Inter%5Bopsz,wght%5D.ttf|Inter-Bold.otf"
)
for item in "${LIST[@]}"; do
  url="${item%%|*}"; name="${item##*|}"
  if [ -s "$FONTS/$name" ]; then ok "$name"; continue; fi
  [ "$name" = "Inter-Bold.otf" ] && name="Inter[opsz,wght].ttf" && [ -s "$FONTS/$name" ] && { ok "$name"; continue; }
  if [ $CHECK_ONLY = 1 ]; then
    if [ "$name" = "BebasNeue-Regular.ttf" ]; then echo "  · optional: $name (Anton is used instead; run setup to download)"; else bad "$name missing (run without --check to download)"; fi
    continue; fi
  if curl -fsSL "$BASE/$url" -o "$FONTS/$name"; then ok "$name downloaded"; else bad "$name download failed ($BASE/$url)"; fi
done

echo "4) engine"
if PYTHONPATH="$REPO/engine" $PY -c "import reelkit, reelkit.render" 2>/dev/null; then ok "reelkit importable (export PYTHONPATH=$REPO/engine)"
else bad "reelkit import failed"; fi

[ $MISSING = 0 ] && echo "Ready. Try: PYTHONPATH=$REPO/engine python3 -m reelkit --help" || echo "Some items missing (see above)."
