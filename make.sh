#!/usr/bin/env bash
# ./make.sh film | sound | page | frames [workers] | video
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
if [[ -z "${BLOOD_CC:-}" ]]; then
  if command -v clang-20 >/dev/null 2>&1; then BLOOD_CC=clang-20
  elif [[ -x /opt/homebrew/opt/llvm/bin/clang ]]; then BLOOD_CC=/opt/homebrew/opt/llvm/bin/clang
  else BLOOD_CC=clang; fi
fi
if [[ -z "${BLOOD_WASM_LD:-}" ]]; then
  if command -v wasm-ld-20 >/dev/null 2>&1; then BLOOD_WASM_LD=$(command -v wasm-ld-20)
  elif [[ -x /opt/homebrew/opt/llvm/bin/wasm-ld ]]; then BLOOD_WASM_LD=/opt/homebrew/opt/llvm/bin/wasm-ld
  else BLOOD_WASM_LD=$(command -v wasm-ld || true); fi
fi
export BLOOD_CC BLOOD_WASM_LD
export NODE_PATH=${NODE_PATH:-$(npm root -g 2>/dev/null || true)}
mkdir -p out
case "${1:-}" in
film) # The Blood program, as WebAssembly.
  blood build film --target wasm32-unknown-unknown --emit cdylib --release -o web/film.wasm ;;
sound) # The score is timed from the director's own shot list, so it builds with a copy of it.
  cp src/director.blood soundtrack/src/
  (cd soundtrack && blood build --release film.main -o ../out/soundtrack)
  ./out/soundtrack ;;
page) # Everything the web page needs, in dist/.
  mkdir -p dist
  video_src="dead-water.mp4"
  if [[ -f out/dead-water.mp4 ]]; then video_src="out/dead-water.mp4"; fi
  cp web/index.html web/shell.js web/anton.woff2 web/poster.jpg "$video_src" dist/
  printf 'export const film = "%s";\n' "$(base64 < web/film.wasm | tr -d '\n')" > dist/film-code.js
  ffmpeg -loglevel error -y -i out/soundtrack.wav -b:a 256k dist/soundtrack.mp3
  echo "Serve it with: python3 -m http.server -d dist" ;;
frames) # Every frame at full quality. Frames already in frames/ are kept, so it can resume.
  n=${2:-2}; mkdir -p frames; pids=()
  cleanup() { for p in "${pids[@]}"; do kill "$p" 2>/dev/null || true; done; }
  trap cleanup EXIT INT TERM
  for ((i = 0; i < n; i++)); do node tools/farm.js 1280 536 4 20 4096 "$i" "$n" & pids+=($!); done
  for p in "${pids[@]}"; do wait "$p"; done
  trap - EXIT INT TERM ;;
video)
  ffmpeg -loglevel error -y -framerate 24 -i frames/%05d.jpg -i out/soundtrack.wav -t 61 -c:v libx264 -crf 18 -maxrate 6M -bufsize 12M \
    -vf "scale=out_color_matrix=bt709:out_range=tv" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -pix_fmt yuv420p \
    -c:a aac -b:a 256k -movflags +faststart out/dead-water.mp4 ;;
*) sed -n 2p "$0"; exit 2 ;;
esac
