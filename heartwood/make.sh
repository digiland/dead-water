#!/usr/bin/env bash
# ./make.sh cast | runcast | movecast | film | sound | frames [workers] | video
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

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
export NODE_PATH="${NODE_PATH:-$(npm root -g 2>/dev/null || true)}"
mkdir -p out

case "${1:-}" in
cast) # Two invented people. Needs data/ict-facekit (see the README).
  (cd cast && blood build --release casting.main -o ../out/cast)
  ./out/cast ;;
runcast) # Dresses and rigs the running hunter for web/runner.bin.
  (cd runcast && blood build --release runcast.main -o ../out/runcast)
  ./out/runcast ;;
movecast) # Packs motion-capture strides for web/moves.bin and web/leaps.bin.
  (cd movecast && blood build --release movecast.main -o ../out/movecast)
  ./out/movecast ;;
film) # The Blood program, as WebAssembly.
  blood build wood --target wasm32-unknown-unknown --emit cdylib --release -o web/wood.wasm ;;
sound)
  (cd soundtrack && blood build --release wood.main -o ../out/sound)
  ./out/sound ;;
frames) # Every frame at full quality. Frames already in frames/ are kept, so it can resume. GPU=1 uses the graphics card, and takes 24 exposures a frame.
  n=${2:-2}; pids=(); subs=6; if [ -n "${GPU:-}" ]; then subs=24; fi
  cleanup() {
    for p in ${pids[@]+"${pids[@]}"}; do kill "$p" 2>/dev/null || true; done
  }
  trap cleanup INT TERM EXIT
  for ((i = 0; i < n; i++)); do node farm.js "${WIDTH:-1280}" "${HEIGHT:-536}" "${EXPOSURES:-$subs}" "$i" "$n" & pids+=($!); done
  status=0
  for p in ${pids[@]+"${pids[@]}"}; do wait "$p" || status=$?; done
  trap - INT TERM EXIT
  exit "$status" ;;
video) # CUT=ninja makes the ninja's clip, over the storm from the film's soundtrack.
  frames=frames from=0 long=106.25 expected=2550 to=out/heartwood.mp4
  audio_filter=()
  if [ "${CUT:-}" = ninja ]; then
    frames=frames-ninja from=57 long=11.8 expected=283 to=out/ninja.mp4
    audio_filter=(-af "afade=t=in:st=0:d=0.35,afade=t=out:st=11.3:d=0.5")
  fi
  missing=()
  for ((k = 0; k < expected; k++)); do
    f=$(printf "%s/%05d.jpg" "$frames" "$k")
    if [ ! -s "$f" ]; then
      missing+=("$f")
      if [ "${#missing[@]}" -ge 10 ]; then break; fi
    fi
  done
  if [ "${#missing[@]}" -gt 0 ]; then
    echo "error: missing or empty frames in $frames/ (expected 0..$((expected - 1))): ${missing[*]}" >&2
    exit 1
  fi
  ffmpeg -loglevel error -y -framerate 24 -i "$frames/%05d.jpg" -ss "$from" -i out/soundtrack.wav -t "$long" \
    ${audio_filter[@]+"${audio_filter[@]}"} \
    -c:v libx264 -preset medium -crf 18 -maxrate 6500k -bufsize 13M \
    -vf "scale=out_color_matrix=bt709:out_range=tv" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -pix_fmt yuv420p \
    -c:a aac -b:a 256k -movflags +faststart "$to" ;;
*) sed -n 2p "$0"; exit 2 ;;
esac
