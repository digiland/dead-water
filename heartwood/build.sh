#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
mkdir -p out

if [ -z "${BLOOD_CC:-}" ]; then
  if command -v clang-20 >/dev/null 2>&1; then export BLOOD_CC="$(command -v clang-20)"
  elif [ -x /opt/homebrew/opt/llvm/bin/clang ]; then export BLOOD_CC=/opt/homebrew/opt/llvm/bin/clang
  elif command -v clang >/dev/null 2>&1; then export BLOOD_CC="$(command -v clang)"
  fi
fi
if [ -z "${BLOOD_WASM_LD:-}" ]; then
  if command -v wasm-ld-20 >/dev/null 2>&1; then export BLOOD_WASM_LD="$(command -v wasm-ld-20)"
  elif [ -x /opt/homebrew/opt/llvm/bin/wasm-ld ]; then export BLOOD_WASM_LD=/opt/homebrew/opt/llvm/bin/wasm-ld
  elif command -v wasm-ld >/dev/null 2>&1; then export BLOOD_WASM_LD="$(command -v wasm-ld)"
  fi
fi

[ -f package.lock ] || blood pkg lock
blood build wood --target wasm32-unknown-unknown --emit cdylib --release -o web/wood.wasm
