"""Writes the bouts after the takes in web/leaps.bin: `python3 export.py` for all of them, or `python3 export.py 612 613`."""
import numpy as np,sys,os,glob,importlib
from body import *
F=ROOT+'web/leaps.bin'
WHO={'ninja':0,'rival':1,'master':2}
def rows(m):
    o=m.fk(); q=m2q(m.R)
    for i in range(1,len(q)): q[i]*=np.where((q[i]*q[i-1]).sum(-1,keepdims=True)<0,-1,1)
    return np.concatenate([q.reshape(len(q),84),m.hip,o['WL'],o['WR'],o['AL'],o['AR'],m.grip],1).astype(np.float32)
def write(shots):
    """shots: {number: {name: Man}}. Keeps those already there that are not given."""
    a=np.fromfile(F,np.float32); have={}
    if a[3]>0:
        E=int(a[3])
        for i in range(int(a[E])):
            s,w,t0,r,n,o=a[E+1+i*6:E+7+i*6]; have[int(s),int(w)]=(t0,int(r),a[E+int(o):E+int(o)+int(n)*101].reshape(-1,101).copy())
        a=a[:E].copy()
    for s,men in shots.items():
        for k in [k for k in have if k[0]==s]: del have[k]
        for nm,m in men.items(): have[s,WHO[nm]]=(m.t[0],getattr(m,'rate',60),rows(m))
        ev=[(b['t'],*b['p'],*(b['d']*b['J']),0.) for m in men.values() for b in getattr(m,'blows',[])]+[(t,*p,*j,1.) for m in men.values() for t,p,j in getattr(m,'floor',[])]
        if ev: ev=np.array(sorted(ev),np.float32); e=np.zeros((len(ev),101),np.float32); e[:,:8]=ev; have[s,8]=(0.,60,e)
    a[3]=len(a); K=sorted(have); head=[len(K)]; at=1+6*len(K); body=[]
    for k in K: t0,hz,r=have[k]; head+=[k[0],k[1],t0,hz,len(r),at]; at+=r.size; body.append(r.ravel())
    np.concatenate([a,np.array(head,np.float32)]+body).tofile(F); print(K,'%.1f MB'%((len(a)+at)*4/1e6))
if __name__=='__main__':
    out={}
    for n in sys.argv[1:] or sorted(os.path.basename(f)[1:4] for f in glob.glob(os.path.dirname(os.path.abspath(__file__))+'/s6*.py')): M=importlib.import_module('s'+n); out[int(n)]=M.done()
    write(out)
