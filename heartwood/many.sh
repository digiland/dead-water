# many.sh W H SUBS OUT shot:t ... : draws the stills in two browsers at once and tiles them
cd "$(dirname "${BASH_SOURCE[0]}")"; W=$1 H=$2 N=$3 O=$4; shift 4; export NODE_PATH=$(npm root -g); A=(); B=(); i=0
for s in "$@"; do e="film.frame(${s%%:*},${s##*:},$N)"; if [ $((i%2)) = 0 ]; then A+=("$e"); else B+=("$e"); fi; i=$((i+1)); done
COLS=1 OUT=ma timeout 115 node run.js $W $H "${A[@]}" | grep -v -E 'boot|gl 0' & [ ${#B[@]} = 0 ] || COLS=1 OUT=mb timeout 115 node run.js $W $H "${B[@]}" | grep -v -E 'boot|gl 0' & wait
python3 -c "
from PIL import Image
n=$i;c=min(n,${COLS:-3});a=[Image.open('out/ma.jpg')]+([Image.open('out/mb.jpg')] if n>1 else []);w=Image.new('RGB',($W*c,$H*((n+c-1)//c)))
for k in range(n): w.paste(a[k%2].crop((0,k//2*$H,$W,(k//2+1)*$H)),(k%c*$W,k//c*$H))
w.save('out/$O.jpg',quality=93)"
