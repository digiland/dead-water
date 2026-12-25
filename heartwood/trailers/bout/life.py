"""How people move while they only stand: two of them recorded in talk, one mostly listening, one explaining with his hands. Kept as shot 9000 of web/leaps.bin,
twenty rows a second: part 0 and 1 are the two, 10 and 11 how each stands on average. src/eng_life.blood lays the difference over anybody.
`python3 life.py` writes them."""
import numpy as np
from body import *
import export
from bout import gauss
RATE=20
class Clip:
    def __init__(s,name,a,b):
        q,h=rec(name); R=q2m(q); f=R[:,0]@np.array([0,0,1.]); i,j=int(a*120),int(b*120); m=f[i:j].mean(0); turn=ry(-np.arctan2(m[0],m[2])); R=turn@R; h=h@turn.T*NIN.leg
        q=gauss(m2q(R),3); q/=np.linalg.norm(q,axis=-1,keepdims=True); R=q2m(q); h=gauss(h,3); k=np.arange(i,j,120//RATE); s.R=R[k]; s.hip=h[k]; s.t=(k-i)/120; s.grip=np.zeros((len(k),2)); s.b=NIN; s.rate=RATE
        o=s.fk(); mid=np.median((o['AL']+o['AR'])/2,0); s.hip=s.hip-mid*[1,0,1]
    def fk(s): return s.b.fk(s.R,s.hip)
class Mean:
    def __init__(s,c):
        q=m2q(c.R); q*=np.where((q*q[:1]).sum(-1,keepdims=True)<0,-1,1); q=q.mean(0); q/=np.linalg.norm(q,axis=-1,keepdims=True); s.R=np.repeat(q2m(q)[None],2,0); s.hip=np.repeat(c.hip.mean(0)[None],2,0); s.t=np.array([0,1/RATE]); s.grip=np.zeros((2,2)); s.b=NIN; s.rate=RATE
    fk=Clip.fk
if __name__=='__main__':
    A,B=Clip('18_08',2.7,17.2),Clip('19_08',2.4,14.)
    for c in(A,B): o=c.fk(); print('hips wander %.1f x %.1f cm, sink %.1f'%(*(np.ptp(c.hip,0)[[0,2]]*100),np.ptp(c.hip[:,1])*100),'feet move %.1f cm'%(max(np.ptp(o[k],0).max() for k in('AL','AR'))*100),'wrists',np.ptp(o['WL'],0).round(2),np.ptp(o['WR'],0).round(2))
    export.WHO.update(listen=0,tell=1,listen_mean=10,tell_mean=11); export.write({9000:dict(listen=A,tell=B,listen_mean=Mean(A),tell_mean=Mean(B))})
