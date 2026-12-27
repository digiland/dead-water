# Makes the things of our films out of props/*.txt: web/props.bin. `./propcast.sh toycar` only looks at one of them and says what is wrong with it.
cd "$(dirname "${BASH_SOURCE[0]}")"; export PATH=$HOME/.blood/toolchains/v0.0.25:$PATH:/opt/bloodtc BLOOD_TOOLCHAIN_AUTO=0 BLOOD_CC=clang-20
if [ out/propcast -nt propcast/src/propcast.blood ] && [ out/propcast -nt propcast/src/solid.blood ] && [ out/propcast -nt propcast/src/shapes.blood ]; then :; else
  mkdir -p out; (cd propcast; [ -f package.lock ] || blood pkg lock | tail -1; blood build --release propcast.main -o ../out/propcast 2>&1 | head -${LINES_:-40}; [ "${PIPESTATUS[0]}" = 0 ]) || exit 1
fi
./out/propcast "$@"
