#!/usr/bin/env bash
# ./make.sh check | eyes FILM|video [SHOT …] | films | cast | film | sound | effects | frames [workers] | video | trailers [workers] | clips [workers]
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
export BLOOD_CC=${BLOOD_CC:-clang-20} BLOOD_WASM_LD=${BLOOD_WASM_LD:-$(command -v wasm-ld-20 || true)}
export NODE_PATH=${NODE_PATH:-$(npm root -g 2>/dev/null || true)}
mkdir -p out
# The program comes built (web/ready.wasm). One built here is used instead, until a newer one arrives.
if [ -f web/ready.wasm ] && { [ ! -f web/wood.wasm ] || [ web/ready.wasm -nt web/wood.wasm ]; }; then cp web/ready.wasm web/wood.wasm; fi
# Before hours of drawing: everybody in the film is looked over first, which takes seconds. Anything new that no body does stops it; SKIP_CHECK=1 draws all the same.
gate() { [ -z "${SKIP_CHECK:-}" ] || return 0; case "$1" in savannah|city|desert|extratime|presentation) node check/watch.js "$1" --gate ;; esac; }
# After drawing: the finished frames are looked at one after another, for what only shows in motion (check/eyes.js). It tells, and stops nothing. SKIP_CHECK=1 leaves it out.
eyes() { [ -z "${SKIP_CHECK:-}" ] || return 0; local film=$1; shift; echo "== looking at the finished frames of $film"; node check/eyes.js "$film" "$@" || true; }
case "${1:-}" in
eyes) shift; node check/eyes.js "$@" ;;
check) # Looks everything over before a render: movement in the test set and the films, then the test pictures against the approved ones. PICTURES=0 leaves those out.
  bad=0; pids=(); for f in proof savannah city desert extratime presentation; do node check/watch.js "$f" --gate & pids+=($!); done; for p in "${pids[@]}"; do wait "$p" || bad=1; done
  node check/floats.js || bad=1
  node check/eyes.js --test || bad=1
  if [ "${PICTURES:-1}" != 0 ]; then node check/bench.js || bad=1; node check/order.js || bad=1; node check/fur.js || bad=1; fi
  exit "$bad" ;;
cast) # Two invented people. Needs data/ict-facekit (see the README).
  (cd cast && blood build --release casting.main -o ../out/cast)
  ./out/cast ;;
films) # The films written as text (films/*.txt): packs them, and lets their walkers walk. Needed after a change to one; the program itself is not built again.
  node cast/film.js && node cast/play.js film ;;
film) # The Blood program, as WebAssembly.
  blood build wood --target wasm32-unknown-unknown --emit cdylib --release -o web/wood.wasm ;;
sound)
  (cd soundtrack && blood build --release wood.main -o ../out/sound)
  ./out/sound ;;
effects) # the sound effects of the five trailers, then their finished sound
  (cd soundtrack && blood build --release wood.main -o ../out/sound)
  for n in heartwood ninja city desert savannah; do ./out/sound $n; done
  python3 trailers/mix.py ;;
frames) # Every frame at full quality. Frames already in frames/ are kept, so it can resume. GPU=1 uses the graphics card, and takes 24 exposures a frame.
  n=${2:-2}; pids=(); subs=6; if [ -n "${GPU:-}" ]; then subs=24; fi
  # REDO=1 with SHOTS draws those shots again even where they are finished.
  if [ -n "${REDO:-}" ]; then node farm.js clear; fi
  # Marks left by a run that was cut off would make frames look taken.
  rm -f "${OUT:-frames${CUT:+-$CUT}}"/*.claim "${OUT:-frames${CUT:+-$CUT}}"/*.part
  one() { for try in 1 2 3 4; do node farm.js "${WIDTH:-1280}" "${HEIGHT:-536}" "${EXPOSURES:-$subs}" "$1" "$n" && return 0; [ $? = 4 ] && return 1; echo "worker $1 stopped, starting it again"; sleep 3; done; return 1; }
  for ((i = 0; i < n; i++)); do one "$i" & pids+=($!); done
  bad=0; for p in "${pids[@]}"; do wait "$p" || bad=1; done
  if [ -z "${SHOTS:-}${EVERY:-}" ]; then node farm.js check || { echo "run the same command again to draw them"; exit 1; }; fi
  exit "$bad" ;;
video) # CUT=ninja makes the ninja's clip, over the storm from the film's soundtrack.
  frames=frames from=0 long=106.25 to=out/heartwood.mp4
  if [ "${CUT:-}" = ninja ]; then frames=frames-ninja from=57 long=14.1 to=out/ninja.mp4; fi
  if [ "${CUT:-}" = talk ]; then frames=frames-talk from=0 long=13.4 to=out/talk.mp4; fi
  for n in city desert savannah bells stag; do if [ "${CUT:-}" = "$n" ]; then frames=frames-$n from=0 long=120 to=out/$n.mp4; fi; done
  case "${CUT:-}" in extratime|presentation) frames=frames-$CUT from=0 long=$(node farm.js long) to=out/$CUT.mp4 ;; esac
  node farm.js check || { echo "draw them first: ./make.sh frames"; exit 1; }
  sound=out/soundtrack.wav
  case "${CUT:-}" in city|desert|savannah|extratime|presentation) sound=trailers/mix/$CUT.m4a ;; bells) sound=trailers/mix/ninja.m4a ;; stag) sound=trailers/mix/heartwood.m4a ;; esac
  [ -f "$sound" ] || { echo "make the sound first: ./make.sh sound"; exit 1; }
  # The two spoken lines, each at the start of its shot, over the rain from behind her close-up.
  if [ "${CUT:-}" = talk ]; then
    sound=out/talk.wav
    ffmpeg -loglevel error -y -ss 72.4 -t 13.4 -stream_loop 1 -i out/nature.wav -i speech/voice/7.wav -i speech/voice/8.wav -filter_complex \
      "[0]volume=0.35[r];[1]aresample=48000,pan=stereo|c0=c0|c1=c0[a];[2]aresample=48000,adelay=5100:all=1,pan=stereo|c0=c0|c1=c0[b];[r][a][b]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.9[o]" -map "[o]" "$sound"
  fi
  ffmpeg -loglevel error -y -framerate 24 -i "$frames/%05d.jpg" -ss "$from" -i "$sound" -t "$long" -c:v libx264 -preset medium -crf 17 -maxrate 25M -bufsize 50M \
    -vf "scale=out_color_matrix=bt709:out_range=tv" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -pix_fmt yuv420p \
    -c:a aac -b:a 256k -movflags +faststart "$to" ;;
clips) # What the engine can do, a short clip each. ONLY="bikes crash" makes just those. A Mac or a machine without a big card: WIDTH=960 HEIGHT=402 EXPOSURES=8.
  for c in ${ONLY:-typing mug crash spill trip football chat day evening bikes walkers street fur leopard strider ride bike toycar}; do
    echo "== $c"; CUT=$c bash ./make.sh frames "${2:-2}" || exit 1; eyes "$c"
    sound=(); if [ -f "trailers/mix/$c.m4a" ]; then sound=(-i "trailers/mix/$c.m4a" -c:a copy); fi
    ffmpeg -loglevel error -y -framerate 24 -i "frames-$c/%05d.jpg" ${sound[@]+"${sound[@]}"} -c:v libx264 -crf 17 -pix_fmt yuv420p -movflags +faststart "out/$c.mp4"; echo "out/$c.mp4"
  done ;;
extratime|presentation) # The ten-minute film, or the short one that shows the engine: frames and video. SHOTS=1000,1001 draws just those.
  gate "$1" && CUT=$1 bash ./make.sh frames "${2:-2}" && { eyes "$1" ${SHOTS:+${SHOTS//,/ }}; [ -n "${SHOTS:-}" ] || CUT=$1 bash ./make.sh video; } ;;
trailers) # The five trailers one after another, frames and video. ONLY="city bells" makes just those. A trailer that fails does not stop the others.
  failed=
  for c in ${ONLY:-city desert savannah bells stag}; do
    echo "== $c"
    if gate "$c" && CUT=$c bash ./make.sh frames "${2:-2}" && { eyes "$c" ${SHOTS:+${SHOTS//,/ }}; [ -n "${SHOTS:-}" ] || CUT=$c bash ./make.sh video; }; then echo "== $c done"; else failed="$failed $c"; fi
  done
  [ -z "$failed" ] || { echo "not finished:$failed (run the same command again, finished frames are kept)"; exit 1; } ;;
portrait) # The portrait, one picture: out/portrait/00000.jpg. With a graphics card: GPU=1. WIDTH=2496 HEIGHT=3328 draws it twice as large.
  node look.js 960 0 0.04 out/portrait "${WIDTH:-1248}" "${HEIGHT:-1664}" "${EXPOSURES:-24}" && echo out/portrait/00000.jpg ;;
*) sed -n 2p "$0"; exit 2 ;;
esac
