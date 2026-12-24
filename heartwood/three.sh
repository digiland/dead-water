# three.sh : him from behind, him, her; the same three views each time
cd "$(dirname "$0")"; export NODE_PATH=$(npm root -g)
(timeout 100 node crop.js c1 1000 1000 300 150 500 500 "film.frame(44,3.1,2)" & timeout 100 node crop.js c2 1000 1000 200 0 600 600 "film.frame(44,0.4,3)" &  timeout 100 node crop.js c3 1000 1000 350 200 600 600 "film.frame(45,0.9,3)" & wait); python3 -I -c "
from PIL import Image
w=Image.new('RGB',(2100,700))
for i in (1,2,3): w.paste(Image.open(f'out/c{i}.png').convert('RGB').resize((700,700),3),((i-1)*700,0))
w.save('out/c.jpg',quality=93)"
