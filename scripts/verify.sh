#!/usr/bin/env bash
# Automated verification: JS syntax, bash syntax, timeline/GLSL sanity, and Blood package builds.
# Pass --skip-blood to run only JS, shell, timeline, and GLSL checks.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

SKIP_BLOOD=0
for arg in "$@"; do
  case "$arg" in
    --skip-blood) SKIP_BLOOD=1 ;;
    *) echo "usage: $0 [--skip-blood]" >&2; exit 2 ;;
  esac
done

echo "==> Checking JS syntax"
js_count=0
while IFS= read -r f; do
  node --check "$f"
  js_count=$((js_count + 1))
done < <(find . -maxdepth 3 -name "*.js" -not -path '*/node_modules/*' -not -path '*/.blood/*' | sort)
echo "    OK ($js_count JS files)"

echo "==> Checking shell script syntax"
sh_count=0
while IFS= read -r f; do
  bash -n "$f"
  sh_count=$((sh_count + 1))
done < <(find . -maxdepth 3 -name "*.sh" -not -path '*/node_modules/*' -not -path '*/.blood/*' | sort)
echo "    OK ($sh_count shell scripts)"

echo "==> Checking timeline & GLSL sanity"
node - <<'EOF'
const fs = require('fs');
const path = require('path');
const { pathToFileURL } = require('url');

(async () => {
  const editPath = path.resolve('heartwood/web/edit.js');
  const scorePath = path.resolve('heartwood/soundtrack/src/score.blood');
  const makePath = path.resolve('heartwood/make.sh');

  // 1. Load film duration from edit.js
  delete globalThis.CUT;
  const editFilm = await import(pathToFileURL(editPath).href + '?check=film');
  const filmLen = editFilm.length;

  // Also check ninja cut duration
  globalThis.CUT = 'ninja';
  const editNinja = await import(pathToFileURL(editPath).href + '?check=ninja');
  const ninjaLen = editNinja.length;

  // 2. Parse shot timeline constants from heartwood/soundtrack/src/score.blood
  const scoreSrc = fs.readFileSync(scorePath, 'utf8');
  const env = {};
  for (const line of scoreSrc.split('\n')) {
    const m = line.match(/^const\s+([A-Z0-9_]+)\s*:\s*f32\s*=\s*([^/]+)/);
    if (!m) continue;
    const [, name, exprRaw] = m;
    const expr = exprRaw.trim();
    if (/^[0-9.]+$/.test(expr)) {
      env[name] = parseFloat(expr);
    } else {
      const add = expr.match(/^([A-Z0-9_]+)\s*\+\s*([0-9.]+)$/);
      if (add && Object.prototype.hasOwnProperty.call(env, add[1])) {
        env[name] = env[add[1]] + parseFloat(add[2]);
      }
    }
  }
  if (!Number.isFinite(env.LENGTH)) {
    throw new Error('Could not parse LENGTH from heartwood/soundtrack/src/score.blood');
  }
  if (Math.abs(env.LENGTH - filmLen) > 1e-4) {
    throw new Error(`Timeline mismatch: edit.js length=${filmLen} vs score.blood LENGTH=${env.LENGTH}`);
  }

  // 3. Verify heartwood/make.sh video durations and expected frame counts match edit.js
  const makeSrc = fs.readFileSync(makePath, 'utf8');
  const filmMake = makeSrc.match(/frames=frames\s+from=\S+\s+long=([0-9.]+)\s+expected=([0-9]+)/);
  if (!filmMake) throw new Error('Could not find film duration/expected frame count in heartwood/make.sh');
  if (Math.abs(parseFloat(filmMake[1]) - filmLen) > 1e-4) {
    throw new Error(`heartwood/make.sh film long=${filmMake[1]} != edit.js length=${filmLen}`);
  }
  if (parseInt(filmMake[2], 10) !== Math.round(filmLen * 24)) {
    throw new Error(`heartwood/make.sh film expected=${filmMake[2]} != ${Math.round(filmLen * 24)}`);
  }

  const ninjaMake = makeSrc.match(/frames=frames-ninja\s+from=\S+\s+long=([0-9.]+)\s+expected=([0-9]+)/);
  if (!ninjaMake) throw new Error('Could not find ninja duration/expected frame count in heartwood/make.sh');
  if (Math.abs(parseFloat(ninjaMake[1]) - ninjaLen) > 1e-4) {
    throw new Error(`heartwood/make.sh ninja long=${ninjaMake[1]} != edit.js ninja length=${ninjaLen}`);
  }
  if (parseInt(ninjaMake[2], 10) !== Math.round(ninjaLen * 24)) {
    throw new Error(`heartwood/make.sh ninja expected=${ninjaMake[2]} != ${Math.round(ninjaLen * 24)}`);
  }

  // 4. GLSL header sanity checks
  for (const glFile of ['src/gl.blood', 'heartwood/src/gl.blood']) {
    const src = fs.readFileSync(glFile, 'utf8');
    if (!src.includes('#version 300 es')) {
      throw new Error(`Missing #version 300 es header in ${glFile}`);
    }
  }

  console.log(`    OK (film=${filmLen.toFixed(2)}s/${Math.round(filmLen * 24)}f, ninja=${ninjaLen.toFixed(2)}s/${Math.round(ninjaLen * 24)}f, GLSL headers OK)`);
})().catch(err => {
  console.error('FAIL:', err.message);
  process.exit(1);
});
EOF

if [ "$SKIP_BLOOD" -eq 1 ]; then
  echo "==> Skipping Blood builds (--skip-blood)"
  exit 0
fi

if ! command -v blood >/dev/null 2>&1; then
  echo "==> blood not found in PATH; skipping Blood package builds"
  exit 0
fi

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

tmp="$(mktemp -d)"
copied_director=0
cleanup() {
  rm -rf "$tmp"
  if [ "$copied_director" -eq 1 ]; then
    rm -f "$ROOT/soundtrack/src/director.blood"
  fi
}
trap cleanup EXIT

echo "==> Building Blood packages into $tmp"
echo "  - film (wasm32)"
blood build film --target wasm32-unknown-unknown --emit cdylib --release -o "$tmp/film.wasm"

echo "  - soundtrack"
if [ ! -f "$ROOT/soundtrack/src/director.blood" ]; then
  cp "$ROOT/src/director.blood" "$ROOT/soundtrack/src/director.blood"
  copied_director=1
fi
(cd soundtrack && blood build --release film.main -o "$tmp/soundtrack")

echo "  - heartwood/wood (wasm32)"
(cd heartwood && blood build wood --target wasm32-unknown-unknown --emit cdylib --release -o "$tmp/wood.wasm")

echo "  - heartwood/soundtrack"
(cd heartwood/soundtrack && blood build --release wood.main -o "$tmp/wood-sound")

echo "  - heartwood/cast"
(cd heartwood/cast && blood build --release casting.main -o "$tmp/cast")

echo "  - heartwood/runcast"
(cd heartwood/runcast && blood build --release runcast.main -o "$tmp/runcast")

echo "  - heartwood/movecast"
(cd heartwood/movecast && blood build --release movecast.main -o "$tmp/movecast")

echo "==> All verification checks passed!"
