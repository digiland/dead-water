cd "$(dirname "${BASH_SOURCE[0]}")"; export PATH=$HOME/.blood/toolchains/v0.0.23:$PATH:/opt/bloodtc BLOOD_TOOLCHAIN_AUTO=0 BLOOD_CC=clang-20
(cd movecast; [ -f package.lock ] || blood pkg lock | tail -1; blood build --release movecast.main -o ../out/movecast 2>&1 | head -${1:-40}); ./out/movecast
# The bouts of NINE BELLS go behind the takes.
python3 -W ignore trailers/bout/export.py
