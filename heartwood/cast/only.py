"""Takes some bodies out of a newly cut file and leaves all the others exactly as they are.
Usage: python3 cast/only.py web/folk.bin new.bin 14 15      (the numbers are those of folkface.blood; new ones are added at the end)"""
import sys
import numpy as np
old, new = (np.fromfile(p, '<f4') for p in sys.argv[1:3])
take = {int(x) - 2 for x in sys.argv[3:]}
part = lambda f, i: f[int(f[1 + i]):int(f[2 + i])]
n = int(new[0])
parts = [part(new if i in take or i >= int(old[0]) else old, i) for i in range(n)]
at, head = n + 2, [n]
for p in parts:
    head.append(at)
    at += len(p)
np.concatenate([np.array(head + [at], '<f4')] + parts).astype('<f4').tofile(sys.argv[1])
