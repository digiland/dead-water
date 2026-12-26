# Cuts the people's bodies and clothes and puts real hands on them: web/folk.bin. `ONLY="14 15" ./folkcast.sh` renews only those and leaves the others as they are.
cd "$(dirname "${BASH_SOURCE[0]}")"; export PATH=$HOME/.blood/toolchains/v0.0.23:$PATH:/opt/bloodtc BLOOD_TOOLCHAIN_AUTO=0 BLOOD_CC=clang-20; set -e
(cd folkcast; [ -f package.lock ] || blood pkg lock | tail -1; blood build --release folkcast.main -o ../out/folkcast 2>&1 | head -${1:-40})
T=$(mktemp -d); mkdir $T/web; ln -s "$PWD/data" $T/data; (cd $T; "$OLDPWD/out/folkcast")
python3 cast/real_hands.py $T/web/folk.bin $T/hands.bin > $T/log; python3 cast/even_hands.py $T/hands.bin >> $T/log
if [ -n "$ONLY" ]; then python3 cast/only.py web/folk.bin $T/hands.bin $ONLY; else cp $T/hands.bin web/folk.bin; fi
rm -r $T; ls -l web/folk.bin
