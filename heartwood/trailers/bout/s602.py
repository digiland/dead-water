from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0
# The post stands at 0. Each blow lands on its near side when the sound says so.
HITS=[(.35,'FR',1.28,.06),(.69,'FL',1.22,-.03),(.97,'FR',1.30,.04),(1.65,'FL',1.20,-.05),(1.93,'FR',1.26,.05),(2.19,'FL',1.28,-.02),(2.90,'AR',1.02,.0),(3.60,'FR',1.26,.04),(3.85,'FL',1.30,-.04),(4.09,'FR',1.20,.03),(5.05,'AR',1.16,.0)]
TOUCH=[-9, 0, 44, 2, -8, 0, 43, -7, 2, -3, 43]
RAD=.125
def done():
    N=Man(T,[(-2,0,Seg('14_02',[(-1.1,4.6),(.05,5.35),(.35,5.68),(.69,5.97),(.97,6.29),(1.4,6.7)],ref=.35,face='FR')),
      (1.36,.14,Seg('14_02',[(1.2,20.55),(1.65,21.00),(1.93,21.19),(2.19,21.39),(2.5,21.6)],ref=1.65,face='FR',flip=True)),
      (2.50,.12,Seg('135_04',[(2.3,2.70),(2.6,2.88),(2.90,3.11),(3.06,3.17),(3.4,3.45)],ref=2.9,face='AR')),
      (3.26,.12,Seg('14_02',[(3.1,20.55),(3.60,21.00),(3.85,21.19),(4.09,21.39),(4.4,21.6)],ref=3.6,face='FR')),
      (4.58,.14,Seg('135_04',[(4.3,2.62),(4.72,2.85),(5.05,3.11),(5.22,3.17),(5.6,3.4),(6.4,3.45)],ref=5.05,face='AR'))],P/2,(-.62,0))
    N.hip[:,0]=cur([(-1.1,-.86),(.35,-.81),(.69,-.72),(.97,-.70),(1.5,-.80),(2.2,-.78),(2.9,-.92),(3.5,-.82),(4.1,-.78),(5.05,-.96),(5.7,-.92),(6.4,-.92)],N.t); N.hip[:,2]=cur([(-1.1,.02),(2.9,-.02),(3.6,.02),(6.4,0)],N.t)
    kick=np.maximum(bump(N.t,2.9,.25,.3),bump(N.t,5.05,.28,.35)); N.low(.10-.05*kick,.12); N.look(np.array([0,1.25,0])); N.ward(.8*(1-np.max([bump(N.t,h[0],.16,.16) for h in HITS],0)),0); N.lean([0,0,1],.22*kick); N.flat(0,kick); N.feet(spread=(.05,.12)); B=[]
    for t,l,y,z in HITS:
        i='LR'.index(l[1]); o=N.fk(); j=N.i(t); S=o[('S' if l[0]=='F' else 'H')+l[1]][j]; R=.125+(.10 if l[0]=='F' else .055); at=np.array([-R,y,z]); v=np.linalg.norm(o[l][j-1]-o[l][j-4])*20; w=bump(N.t,t,.12 if l[0]=='F' else .16,.10,.015)
        if l[0]=='F': N.arm(i,at,o['E'+l[1]],w)
        else: N.leg(i,at+np.array([0,0,.02]),w)
        m=3. if l[0]=='F' else 8.; B.append(dict(t=t,limb=l,p=np.array([-.13,y,z]),d=np.array([1.,0,0]),J=m*max(v,3.5),v=v,m=m))
    for b in B: shake(N,b,1,back=True,gain=1.); recoil(N,b,.18)
    N.blows=B; 
    # nothing of him goes into the wood
    for _ in range(8):
        o=N.fk(); mv={}
        for a,b_,p,q,r in parts(o,trunk=False):
            x,y,_,_=near(p,q,np.broadcast_to([0,0,0.],p.shape),np.broadcast_to([0,1.8,0],p.shape)); v=x-y; v[:,0]=np.minimum(v[:,0],-.04); l=np.linalg.norm(v,axis=1); e=np.maximum(r+.125-l,0)*(1.5 if b_[0] in 'EK' else 1.); u=nz(v)*e[:,None]; k=(b_[0] in 'KAT',b_[1]); w=mv.setdefault(k,np.zeros((N.n,3))); mv[k]=np.where((np.linalg.norm(u,axis=1)>np.linalg.norm(w,axis=1))[:,None],u,w)
        for (lg,k),v in mv.items():
            i='LR'.index(k); v=np.minimum(gauss1(v,1.),v) if 0 else v+.0; o=N.fk()
            if lg: N.leg(i,o['A'+k]+v,1.*(o['A'+k][:,1]>.16))
            else: N.arm(i,o['W'+k]+v,o['E'+k]+v,1.)
    # the last bit, found on the figure as it is drawn: knuckles and sole on the rope, and there for a moment
    for (t,l,y,z),x in zip(HITS,TOUCH):
        i='LR'.index(l[1]); o=N.fk(); w=bump(N.t,t-.008,.075,.10,.035)[:,None]; v=np.array([x/1e3,0,0]); on=1.*(np.abs(N.t-t)<.3)
        if l[0]=='F': N.arm(i,o['W'+l[1]]+v*w,o['E'+l[1]]+v*w*.6,on)
        else: N.leg(i,o['A'+l[1]]+v*w,on)
    N.grip[:]=.08
    for t in(2.92,5.07): scuff(N,t,np.array([-45.,0,0]),0)
    o=N.fk(); d=-9
    for a,b_,p,q,r in parts(o): 
        x,y,_,_=near(p,q,np.broadcast_to([0,0,0.],p.shape),np.broadcast_to([0,1.8,0],p.shape)); e=(r+.125-np.linalg.norm(x-y,axis=1))[N.i(0):N.i(6)]
        if e.max()>.01: print('in the post',b_,(e.max()*100).round(1),'cm at',(np.argmax(e)/60).round(2))
    print('speeds',[round(b['v'],1) for b in B]); print(report({'ninja':N},T)); return {'ninja':N}
if __name__=='__main__': strip(OUT+'s602.png',done(),((1.7,1.0,4.),(-.3,1.,0),30),[h[0] for h in HITS]+[0,1.3,2.6,2.75,3.2,4.6,4.9,5.5,5.9],cell=(300,200),per=7)
