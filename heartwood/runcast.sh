cd "$(dirname "${BASH_SOURCE[0]}")"; export PATH=$HOME/.blood/toolchains/v0.0.23:$PATH:/opt/bloodtc BLOOD_TOOLCHAIN_AUTO=0 BLOOD_CC=clang-20
(cd runcast; [ -f package.lock ] || blood pkg lock | tail -1; blood build --release runcast.main -o ../out/runcast 2>&1 | head -${1:-40}); ./out/runcast
