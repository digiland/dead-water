"""The ways of getting about that eng_way.blood chooses from: recordings of people who walk, run, set off, stop and turn. Kept as shot 9100 of web/leaps.bin, thirty rows
a second, one part a recording. Where other parts have wrists, these have the body's own place on the ground (x, z, without the sway of the hips), which way it heads, how fast it
goes, and whether the left and the right foot stand (0 to 1). Soles are brought to the ground while they stand.
`python3 ways.py` writes them."""
import numpy as np
from body import *
import export
from bout import gauss,sm
RATE=30
# recording, from, to (seconds; 0 is the end)
USE=[('69_01',.5,0),('69_06',.3,22),('69_12',.3,21),('69_13',.3,21),('69_14',0,21),('69_16',0,0),('69_18',.5,0),('69_20',0,0),('69_24',0,0),('69_28',0,0),('69_31',0,0),
     ('16_11',0,0),('16_13',0,0),('16_15',0,0),('16_17',0,0),('16_19',0,0),('16_33',0,0),('16_34',0,0),('08_01',0,0),('35_01',0,0),
     ('16_35',0,0),('16_37',0,0),('16_39',0,0),('16_41',0,0),('16_43',0,0),('16_57',0,0),('16_08',0,0),('09_01',0,0),
     ('07_01',0,0),('08_02',0,0),('08_04',0,0),('08_06',0,0),('35_02',0,0),('16_21',0,0),('16_47',0,0),('16_23',0,0),('16_25',0,0),('16_27',0,0),('16_29',0,0),('16_45',0,0),
     ('69_34',0,14),('69_36',0,14),('69_42',0,14)]
class Way:
    def __init__(s,name,a,b):
        q,h=rec(name); i,j=int(a*120),int(b*120) or len(q); j=min(j,len(q))
        q=gauss(q*np.where(np.cumprod(np.concatenate([np.ones((1,)+q.shape[1:2]+(1,)),np.where((q[1:]*q[:-1]).sum(-1,keepdims=True)<0,-1.,1.)]),0)<0,-1,1),2); q/=np.linalg.norm(q,axis=-1,keepdims=True)
        R=q2m(q); h=gauss(h*NIN.leg,2)
        f=(R[:,0]+R[:,2])@np.array([0,0,1.]); yaw=gauss(np.unwrap(np.arctan2(f[:,0],f[:,2])),22); g=gauss(h,22); v=np.gradient(g,1/120,axis=0)
        k=np.arange(i,j,120//RATE); s.b=NIN; s.rate=RATE
        o=NIN.fk(R,h); fast=np.hypot(v[:,0],v[:,2]); foot=[]
        for q_,c in((0,11),(1,19)):
            A=o['A'+'LR'[q_]]; pts=[A+ein(R[:,c],np.broadcast_to(np.array([0,-NIN.j[14][1],z]),A.shape)) for z in(-.055,.14)]
            foot.append((A,pts))
        low=np.min([p[:,1] for _,ps in foot for p in ps],0)
        # How high the floor lies: under whichever foot is lowest, except in flight.
        lift=-(np.median(low) if fast.max()<2 else np.percentile(low,25)); h=h+np.array([0,lift,0]); s.stand=[]; s.ankle=[]
        for A,ps in foot:
            A=A+np.array([0,lift,0]); y=[p[:,1]+lift for p in ps]; w=[np.linalg.norm(np.gradient(gauss(p,3),1/120,axis=0),axis=1) for p in ps]
            on=np.maximum(*[sm(.75,.35,w[n])*sm(.075,.045,y[n]) for n in(0,1)]); on=gauss(on,4); c=np.minimum(*y)
            A=A+np.stack([0*c,gauss(np.maximum(c,0)*(1-on)-c,3),0*c],1); s.stand.append(on[k]); s.ankle.append(A[k]-h[i]*[1,0,1])
        s.R=R[k]; s.hip=h[k]-h[i]*[1,0,1]; s.t=(k-i)/120; s.grip=np.zeros((len(k),2)); s.root=(g-h[i])[k]; s.yaw=yaw[k]; s.fast=fast[k]
    def fk(s):
        o=s.b.fk(s.R,s.hip); o['WL']=np.stack([s.root[:,0],s.root[:,2],s.yaw],1); o['WR']=np.stack([s.fast,*s.stand],1); o['AL'],o['AR']=s.ankle; return o
if __name__=='__main__':
    all={}
    for i,(n,a,b) in enumerate(USE):
        w=Way(n,a,b); o=w.fk(); all['way%d'%i]=w; export.WHO['way%d'%i]=i
        print(n,'%.1f s'%w.t[-1],'%.2f to %.2f m/s'%(w.fast.min(),w.fast.max()),'turns %d'%np.degrees(np.ptp(w.yaw)),'hip %.3f..%.3f'%(w.hip[:,1].min(),w.hip[:,1].max()),'stands %.2f %.2f'%tuple(x.mean() for x in w.stand),'ankles from %.3f %.3f'%tuple(x[:,1].min() for x in w.ankle))
    export.write({9100:all})
