#!/usr/bin/env bash
# ./make.sh cast | film | sound | frames [workers] | video
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
export BLOOD_CC=${BLOOD_CC:-clang-20} BLOOD_WASM_LD=${BLOOD_WASM_LD:-$(command -v wasm-ld-20 || true)}
export NODE_PATH=${NODE_PATH:-$(npm root -g 2>/dev/null || true)}
mkdir -p out
case "${1:-}" in
cast) # Two invented people. Needs data/ict-facekit (see the README).
  (cd cast && blood build --release casting.main -o ../out/cast)
  ./out/cast ;;
film) # The Blood program, as WebAssembly.
  blood build wood --target wasm32-unknown-unknown --emit cdylib --release -o web/wood.wasm ;;
sound)
  (cd soundtrack && blood build --release wood.main -o ../out/sound)
  ./out/sound ;;
frames) # Every frame at full quality. Frames already in frames/ are kept, so it can resume. GPU=1 uses the graphics card; EXPOSURES=16 is smoother.
  n=${2:-2}; pids=()
  for ((i = 0; i < n; i++)); do node farm.js "${WIDTH:-1280}" "${HEIGHT:-536}" "${EXPOSURES:-6}" "$i" "$n" & pids+=($!); done
  for p in "${pids[@]}"; do wait "$p"; done ;;
video)
  ffmpeg -loglevel error -y -framerate 24 -i frames/%05d.jpg -i out/soundtrack.wav -t 106.25 -c:v libx264 -preset medium -crf 18 -maxrate 6500k -bufsize 13M \
    -vf "scale=out_color_matrix=bt709:out_range=tv" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -pix_fmt yuv420p \
    -c:a aac -b:a 256k -movflags +faststart out/heartwood.mp4 ;;
*) sed -n 2p "$0"; exit 2 ;;
esac
