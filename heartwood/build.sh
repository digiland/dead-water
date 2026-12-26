cd "$(dirname "${BASH_SOURCE[0]}")"; export PATH=$HOME/.blood/toolchains/v0.0.23:$PATH:/opt/bloodtc BLOOD_TOOLCHAIN_AUTO=0 BLOOD_CC=clang-20 BLOOD_WASM_LD=/usr/bin/wasm-ld-20; [ -f package.lock ] || blood pkg lock | tail -1
blood build wood --target wasm32-unknown-unknown --emit cdylib --release -o web/wood.wasm 2>&1 | head -${1:-40}; [ "${PIPESTATUS[0]}" = 0 ]
