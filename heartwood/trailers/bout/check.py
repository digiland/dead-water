"""Says in numbers how a bout holds: how deep anyone is in the other, how feet stand, how the middle flies."""
import numpy as np
from phys import *
def tell(name,men,T,out=None):
    N,R=men['ninja'],men.get('rival'); L=[]; w=(N.t>=0)&(N.t<=T)
    if R is not None:
        d,who=depth(N,R); j=np.where(w,d,-9).argmax(); L.append(f"deepest any part is in the other: {max(d[j],0)*100:.1f} cm (at {N.t[j]:.2f} s, {who[j]})")
        for b in getattr(N,'blows',[]): k=N.i(b['t']); L.append(f"  {b['t']:.2f} s: {b['limb']} at {b['v']:.1f} m/s, {b['m']:.0f} kg, push {b['J']:.0f} N s; depth from 0.1 s before to 0.2 s after {max(d[k-6:k+13].max(),0)*100:.1f} cm, nearest at the blow {max(-d[k-1:k+3].max(),0)*100:.1f} cm apart"+(f"; carries the other {b['slide']*100:.0f} cm" if 'slide' in b else ''))
    for n,m in men.items():
        s,big=slips(m,T); L.append(f"{n}: standing feet creep at most {s:.1f} cm; pushed over the stone: {big or 'none'}")
        for a,b in getattr(m,'jumps',[]): q=arc(m,a,min(b,T)); L.append(f"  in the air {a:.2f} to {min(b,T):.2f} s: middle off its true arc by at most {q['err']:.2f} cm, falls at {q['g']:.2f} m/s2, turning momentum strays {q['turn']:.3f} m2/s")
    print(name+'\n'+'\n'.join(L)); return L
