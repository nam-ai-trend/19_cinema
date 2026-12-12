#!/usr/bin/env bash
# HappyWan 45s One-Pass Block Runner (16:9 · 720p · Native Audio · Pure R2V)
#
# Safety default: runs in --dry-run mode unless --execute is explicitly passed.
# Validates Entity Budget & <=40 Reference Chips, verifies Blender 45s blocking
# video exists, and assembles the exact `higgsfield generate create happy_wan` call.

set -euo pipefail

PROJECT_DIR="${1:-projects/signal_zero}"
EXECUTE=false
for arg in "$@"; do
  if [[ "$arg" == "--execute" ]]; then
    EXECUTE=true
  fi
done

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PROJ_ABS="$ROOT_DIR/$PROJECT_DIR"
CHIPS_DIR="$PROJ_ABS/assets/chips"
BLOCKING_MP4="$PROJ_ABS/assets/blocking/signal_zero_blocking_45s.mp4"
PROMPT_FILE="$PROJ_ABS/prompt_onepass.txt"

echo "=== [1/4] Validating Entity Budget & Reference Chip Cap (<=40) ==="
python3 "$ROOT_DIR/scripts/validate_budget.py" --project-dir "$PROJ_ABS"

echo "=== [2/4] Verifying 45s Blender Capsule Proxy Blocking Video ==="
if [[ ! -f "$BLOCKING_MP4" ]]; then
  echo "ERROR: Blocking video not found: $BLOCKING_MP4" >&2
  echo "Run Blender blocking script first." >&2
  exit 1
fi
ls -lh "$BLOCKING_MP4"

echo "=== [3/4] Collecting Reference Chips (Pure R2V, no start_image/end_image) ==="
CHIP_ARGS=()
CHIP_COUNT=0
while IFS= read -r chip; do
  CHIP_ARGS+=(--image-references "$chip")
  CHIP_COUNT=$((CHIP_COUNT + 1))
done < <(find "$CHIPS_DIR" -type f -name "*.png" | sort)

if [[ "$CHIP_COUNT" -eq 0 ]]; then
  echo "ERROR: No Reference Chips found in $CHIPS_DIR" >&2
  exit 1
fi
if [[ "$CHIP_COUNT" -gt 40 ]]; then
  echo "ERROR: Reference Chip count ($CHIP_COUNT) exceeds 40-chip cap!" >&2
  exit 1
fi
echo "Loaded $CHIP_COUNT Reference Chips + 1 Blender 45s blocking MP4."

# Extract clean one-pass prompt from storyboard.md if prompt_onepass.txt is missing
if [[ ! -f "$PROMPT_FILE" ]]; then
  python3 - "$PROJ_ABS/storyboard.md" "$PROMPT_FILE" <<'PY'
import re, sys
from pathlib import Path
md = Path(sys.argv[1]).read_text(encoding="utf-8")
m = re.search(r"```text\n(.*?)\n```", md, re.S)
if not m:
    raise SystemExit("ERROR: Could not find ```text prompt block in storyboard.md")
Path(sys.argv[2]).write_text(m.group(1).strip() + "\n", encoding="utf-8")
PY
  echo "Extracted One-Pass prompt -> $PROMPT_FILE"
fi

PROMPT_TEXT="$(cat "$PROMPT_FILE")"

CMD=(
  higgsfield generate create happy_wan
  --mode generate
  --duration 45
  --aspect_ratio 16:9
  --resolution 720p
  --generate_audio true
  --prompt "$PROMPT_TEXT"
  "${CHIP_ARGS[@]}"
  --video-references "$BLOCKING_MP4"
  --json
)

echo "=== [4/4] HappyWan Dispatch ==="
if [[ "$EXECUTE" == "false" ]]; then
  echo "[DRY-RUN] Ready to invoke HappyWan (credits NOT spent)."
  echo "  Model      : happy_wan (mode=generate, 45s, 16:9, 720p, generate_audio=true)"
  echo "  Image Refs : $CHIP_COUNT chips"
  echo "  Video Ref  : $BLOCKING_MP4"
  echo "  Prompt len : ${#PROMPT_TEXT} chars"
  echo ""
  echo "To run for real (after replacing placeholder Master Sheets with final art):"
  echo "  bash scripts/run_happywan.sh $PROJECT_DIR --execute"
  exit 0
fi

echo "[EXECUTE] Submitting 45s One-Pass Block to HappyWan..."
"${CMD[@]}"

