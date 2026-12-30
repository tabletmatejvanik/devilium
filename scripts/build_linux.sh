#!/usr/bin/env bash
set -euo pipefail

DEVILIUM_ROOT="${DEVILIUM_ROOT:-/home/mates/devilium}"
BRAVE_CORE="${DEVILIUM_ROOT}/workspace/src/brave"

export PATH="${DEVILIUM_ROOT}/workspace/node26/bin:${DEVILIUM_ROOT}/workspace/src/brave/vendor/depot_tools:${HOME}/.local/bin:${PATH}"

cd "${BRAVE_CORE}"
echo "[Devilium] Applying branding, devil icons, anime theme & quotes..."
python3 "${DEVILIUM_ROOT}/scripts/apply_branding.py" "${DEVILIUM_ROOT}/workspace/src"

echo "[Devilium] Building Devilium Linux x64 Release (Siso + symbol_level=0)..."
node ./build/commands/scripts/build.ts Release \
  --use_remoteexec false \
  --gn is_debug:false \
  --gn is_component_build:false \
  --gn symbol_level:0 \
  --gn blink_symbol_level:0 \
  --gn dcheck_always_on:false \
  --gn use_siso:true \
  --gn 'brave_services_key:"devilium-local-build"' \
  --gn 'service_key_stt:"devilium-local-stt"' \
  --gn 'service_key_aichat:"devilium-local-ai"' \
  --gn 'service_key_search:"devilium-local-search"'

echo "[Devilium] Linux build complete!"
