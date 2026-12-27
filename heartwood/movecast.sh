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

(cd movecast && { [ -f package.lock ] || blood pkg lock; } && blood build --release movecast.main -o ../out/movecast)
./out/movecast
