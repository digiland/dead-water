#!/usr/bin/env bash
# ./make.sh film | sound | page | frames [workers] | video
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
export BLOOD_CC=${BLOOD_CC:-clang-20} BLOOD_WASM_LD=${BLOOD_WASM_LD:-$(command -v wasm-ld-20 || true)}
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
  cp web/index.html web/shell.js web/anton.woff2 web/poster.jpg dead-water.mp4 dist/
  printf 'export const film = "%s";\n' "$(base64 -w0 web/film.wasm)" > dist/film-code.js
  ffmpeg -loglevel error -y -i out/soundtrack.wav -b:a 256k dist/soundtrack.mp3
  echo "Serve it with: python3 -m http.server -d dist" ;;
frames) # Every frame at full quality. Frames already in frames/ are kept, so it can resume.
  n=${2:-2}; mkdir -p frames; pids=()
  for ((i = 0; i < n; i++)); do node tools/farm.js 1280 536 4 20 4096 "$i" "$n" & pids+=($!); done
  for p in "${pids[@]}"; do wait "$p"; done ;;
video)
  ffmpeg -loglevel error -y -framerate 24 -i frames/%05d.jpg -i out/soundtrack.wav -t 61 -c:v libx264 -crf 18 -maxrate 6M -bufsize 12M \
    -vf "scale=out_color_matrix=bt709:out_range=tv" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -pix_fmt yuv420p \
    -c:a aac -b:a 256k -movflags +faststart out/dead-water.mp4 ;;
*) sed -n 2p "$0"; exit 2 ;;
esac
