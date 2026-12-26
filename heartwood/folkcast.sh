cd "$(dirname "${BASH_SOURCE[0]}")"; export PATH=$HOME/.blood/toolchains/v0.0.23:$PATH:/opt/bloodtc BLOOD_TOOLCHAIN_AUTO=0 BLOOD_CC=clang-20
(cd folkcast; [ -f package.lock ] || blood pkg lock | tail -1; blood build --release folkcast.main -o ../out/folkcast 2>&1 | head -${1:-40}); ./out/folkcast
