#!/usr/bin/env bash
set -euo pipefail

# Devilium bootstrap: sets up depot_tools + brave/brave-browser source tree on NVMe
DEVILIUM_ROOT="${DEVILIUM_ROOT:-/home/mates/devilium}"
WORKSPACE="${DEVILIUM_ROOT}/workspace"
mkdir -p "${WORKSPACE}"

echo "[Devilium] Checking free disk space on ${WORKSPACE}..."
df -h "${WORKSPACE}"

# Ensure yarn is available via corepack or npm if missing
if ! command -v yarn >/dev/null 2>&1; then
  echo "[Devilium] Installing yarn globally via npm (user prefix if needed)..."
  mkdir -p "${HOME}/.local"
  npm install -g --prefix "${HOME}/.local" yarn
  export PATH="${HOME}/.local/bin:${PATH}"
fi

# Clone depot_tools if missing
if [ ! -d "${WORKSPACE}/depot_tools" ]; then
  echo "[Devilium] Cloning Chromium depot_tools..."
  git clone --depth=1 https://chromium.googlesource.com/chromium/tools/depot_tools.git "${WORKSPACE}/depot_tools"
fi
export PATH="${WORKSPACE}/depot_tools:${PATH}"

# Clone brave-browser wrapper repo if missing
if [ ! -d "${WORKSPACE}/brave-browser" ]; then
  echo "[Devilium] Cloning brave/brave-browser (shallow)..."
  git clone --depth=1 https://github.com/brave/brave-browser.git "${WORKSPACE}/brave-browser"
fi

cd "${WORKSPACE}/brave-browser"
echo "[Devilium] Installing brave-browser npm dependencies..."
npm install

echo "[Devilium] NOTE: 'npm run init' downloads Chromium + brave-core + rust toolchain (~40-60 GB)."
echo "[Devilium] Run with: npm run init (Linux) and npm run init -- --target_os=android --target_arch=arm64 (Android)"
