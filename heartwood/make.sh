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
frames) # Every frame at full quality. Frames already in frames/ are kept, so it can resume. GPU=1 uses the graphics card, and takes 24 exposures a frame.
  n=${2:-2}; pids=(); subs=6; if [ -n "${GPU:-}" ]; then subs=24; fi
  for ((i = 0; i < n; i++)); do node farm.js "${WIDTH:-1280}" "${HEIGHT:-536}" "${EXPOSURES:-$subs}" "$i" "$n" & pids+=($!); done
  for p in "${pids[@]}"; do wait "$p"; done ;;
video) # CUT=ninja makes the ninja's clip, over the storm from the film's soundtrack.
  frames=frames from=0 long=106.25 to=out/heartwood.mp4
  if [ "${CUT:-}" = ninja ]; then frames=frames-ninja from=57 long=11.8 to=out/ninja.mp4; fi
  ffmpeg -loglevel error -y -framerate 24 -i "$frames/%05d.jpg" -ss "$from" -i out/soundtrack.wav -t "$long" -c:v libx264 -preset medium -crf 18 -maxrate 6500k -bufsize 13M \
    -vf "scale=out_color_matrix=bt709:out_range=tv" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -pix_fmt yuv420p \
    -c:a aac -b:a 256k -movflags +faststart "$to" ;;
*) sed -n 2p "$0"; exit 2 ;;
esac
