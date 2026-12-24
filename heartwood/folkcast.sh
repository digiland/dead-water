cd "$(dirname "${BASH_SOURCE[0]}")"; export PATH=/opt/bloodtc:$PATH BLOOD_CC=clang-20
(cd folkcast; [ -f package.lock ] || blood pkg lock | tail -1; blood build --release folkcast.main -o ../out/folkcast 2>&1 | head -${1:-40}); ./out/folkcast
