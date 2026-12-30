#!/usr/bin/env bash
set -euo pipefail

DEVILIUM_ROOT="${DEVILIUM_ROOT:-/home/mates/devilium}"
BRAVE_CORE="${DEVILIUM_ROOT}/workspace/src/brave"

export PATH="${DEVILIUM_ROOT}/workspace/node26/bin:${DEVILIUM_ROOT}/workspace/depot_tools:${HOME}/.local/bin:${PATH}"

cd "${BRAVE_CORE}"
echo "[Devilium] Applying branding, devil icons, anime theme & quotes..."
python3 "${DEVILIUM_ROOT}/scripts/apply_branding.py" "${DEVILIUM_ROOT}/workspace/src"

echo "[Devilium] Building Devilium Android arm64 Release APK..."
pnpm run build -- Release \
  --target_os=android \
  --target_arch=arm64 \
  --target_android_output_format=apk \
  -- \
  is_debug=false \
  symbol_level=0 \
  blink_symbol_level=0 \
  dcheck_always_on=false

echo "[Devilium] Android APK build complete!"
