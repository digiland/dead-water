# tails.sh : the hips of both, at three moments -> out/t.jpg
export NODE_PATH=$(npm root -g); rm -f out/t[123].png
for a in "t1 40 0.918" "t2 40 2.0" "t3 42 1.2"; do set -- $a; timeout 55 node crop.js $1 1280 536 0 0 1280 536 "film.frame($2,$3,2)" & done; wait
python3 -I - <<'P'
from PIL import Image
B={'t1':[(400,240),(700,220)],'t2':[(390,280),(720,240)],'t3':[(360,200),(680,180)]}
w=Image.new('RGB',(1440,960))
for i,n in enumerate(B):
    im=Image.open(f'out/{n}.png').convert('RGB')
    for j,(x,y) in enumerate(B[n]): w.paste(im.crop((x,y,x+200,y+200)).resize((480,480),3),(480*i,480*j))
w.save('out/t.jpg',quality=93)
P
