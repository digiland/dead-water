from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0
def make():
    N=Man(T,[(-2,0,Seg('14_02',[(-1.1,4.75),(.15,5.42),(.45,5.68),(.72,5.97),(.93,6.29),(1.12,6.60),(1.6,6.95)],ref=.45,face='FR')),
      (1.36,.12,Seg('14_03',[(1.3,10.2),(2.2,10.9)],ref=1.6)),
      (2.16,.10,Seg('135_04',[(2.0,2.78),(2.2,2.86),(2.50,3.11),(2.66,3.17),(3.0,3.45)],ref=2.5,face='AR')),
      (2.88,.10,Seg('14_03',[(2.8,10.45),(4.1,11.35)],ref=3.2)),
      (4.14,.09,Seg('14_02',[(4.0,20.80),(4.35,21.00),(4.52,21.19),(4.70,21.39),(5.0,21.6)],ref=4.35,face='FR')),
      (4.96,.10,Seg('13_17',[(4.85,2.90),(5.12,3.01),(5.30,3.245),(5.36,3.27),(6.4,3.34)],ref=5.3,face='FR'))],P/2,(-.75,0))
    R=Man(T,[(-2,0,Seg('14_03',[(-1.1,9.95),(1.4,11.25)],ref=.6,flip=True)),
      (1.42,.09,Seg('14_03',[(1.3,3.42),(1.62,3.67),(1.80,3.88),(1.97,4.08),(2.4,4.4)],ref=1.62,face='FL',flip=True)),
      (2.22,.10,Seg('14_03',[(2.1,10.3),(2.8,10.8)],ref=2.5,flip=True)),
      (2.76,.08,Seg('14_02',[(2.6,5.35),(2.95,5.68),(3.10,5.97),(3.26,6.29),(3.42,6.60),(3.7,6.9)],ref=2.95,face='FL',flip=True)),
      (3.56,.09,Seg('135_07',[(3.4,.58),(3.6,.74),(3.90,.965),(4.02,1.03),(4.4,1.36)],ref=3.9,face='AL',flip=True)),
      (4.34,.10,Seg('14_03',[(4.2,10.3),(5.2,10.95),(6.4,11.1)],ref=5.0,flip=True))],-P/2,(.75,0))
    men={'ninja':N,'rival':R}
    hits=[(.45,'N','FR','L',.24),(.72,'N','FR','L',.29),(.93,'N','FL','R',.29),(1.12,'N','FR','L',.29),(1.62,'R','FL','R',.29),(1.80,'R','FR','L',.29),(1.97,'R','FL','R',.29),(2.50,'N','AR','LR',.14),
      (2.95,'R','FL','R',.29),(3.10,'R','FL','R',.29),(3.26,'R','FR','L',.29),(3.42,'R','FL','R',.29),(3.90,'R','AL','RL',.29),(4.35,'N','FR','L',.29),(4.52,'N','FL','R',.29),(4.70,'N','FR','L',.29),(5.30,'N','WR','LR',.29)]
    mid=cur([(-1.1,-.15),(.3,0),(1.12,.35),(1.5,.35),(1.97,.10),(2.5,.25),(3.0,.35),(3.42,0),(3.9,-.25),(4.4,-.25),(4.7,0),(5.3,.25),(6.4,.32)],N.t)
    on,orr=N.fk(),R.fk(); ks=[]
    for t,a,l,_,g in hits:
        j=N.i(t); A,D,s=(on,orr,1) if a=='N' else (orr,on,-1); ks.append((t,g-(D['neck'][j,0]-A[l][j,0])*s, D['neck'][j,2]-A[l][j,2]))
    # both keep their share of closing the distance
    ks=[(-1.1,ks[0][1]-.25,0)]+ks+[(6.4,ks[-1][1],ks[-1][2])]
    gap=pchip([k[0] for k in ks],[k[1] for k in ks],N.t); m=(N.hip[:,0]+R.hip[:,0])/2; e=mid-m
    N.hip[:,0]+=e-gap/2; R.hip[:,0]+=e+gap/2
    return men,hits
# when, who strikes, with which side, arm or shin, on which arm, and how far apart they were, in millimetres
TOUCH=[(0.45,'N',1,'F',0,(37,-16,42)),(0.72,'N',1,'F',0,(31,3,53)),(0.93,'N',0,'F',0,(25,-52,-30)),(1.12,'N',1,'F',0,(69,-64,31)),(1.62,'R',0,'F',0,(-14,11,58)),(1.80,'R',1,'F',0,(-22,13,-37)),(1.97,'R',0,'F',0,(-33,7,46)),(2.50,'N',1,'A',0,(4,-76,-42)),(2.95,'R',0,'F',0,(-28,-14,75)),(3.10,'R',0,'F',1,(-11,25,46)),(3.26,'R',1,'F',1,(-31,-42,-36)),(3.42,'R',0,'F',1,(-40,-11,75)),(3.90,'R',0,'A',1,(-27,-36,-2)),(4.35,'N',1,'F',0,(32,0,48)),(4.52,'N',0,'F',1,(25,-44,-6)),(4.70,'N',1,'F',1,(24,-5,51)),(5.30,'N',1,'F',1,(47,-40,61))]
MASS_={'N':68.,'R':62.}
def done():
    men,hits=make(); N,R=men['ninja'],men['rival']; W={'N':N,'R':R}; other={'N':'R','R':'N'}
    quiet=lambda m,who: 1-np.max([bump(m.t,h[0],.20,.29) for h in hits if h[1]==who],0)
    # she is lower and wider than he is, and never upright; he sinks into his kicks
    R.low(.13+.03*bump(R.t,2.5,.25,.35)-.06*bump(R.t,3.9,.25,.3),.17); N.low(.08-.05*bump(N.t,2.5,.3,.3),.12)
    for m,o in((N,R),(R,N)): m.look(o.fk()['head'])
    N.ward(.75*quiet(N,'N'),0); R.ward(.85*quiet(R,'R'),1)
    N.flat(0,bump(N.t,2.5,.25,.3)); R.flat(1,bump(R.t,3.9,.25,.3))
    N.lean([0,0,1],.16*bump(N.t,2.5,.20,.35)); R.lean([0,0,1],-.12*bump(R.t,3.9,.20,.35))
    # what each blow weighs, and what it does to the whole of whoever takes it
    B=[]
    for t,a,l,d,g in hits: x=blow(W[a],W[other[a]],t,l if l[0]=='A' else 'F'+l[1],mass=8. if t==5.30 else None); x['by']=a; B.append(x)
    for x in B:
        # he gathers himself a moment before it lands
        D=W[other[x['by']]]; D.low(.018*bump(D.t,x['t'],.14,.10),.10); shove(D,x,MASS_[other[x['by']]],W[x['by']])
    x0=R.hip[R.i(2.48)]; y0=N.hip[N.i(3.88)]; R.flat(0,bump(R.t,2.5,.2,.35,.2)); R.flat(1,bump(R.t,2.5,.2,.35,.2)); R.twist(.38*bump(R.t,2.5,.25,.4,.1)); R.lean([0,0,1],-.13*bump(R.t,2.5,.2,.4,.15))
    N.flat(0,bump(N.t,3.9,.2,.35,.2)); N.flat(1,bump(N.t,3.9,.2,.35,.2)); N.lean([0,0,1],.10*bump(N.t,3.9,.2,.4,.15))
    N.feet(spread=(.05,.12)); R.feet(spread=(.08,.17),pin={(1,2.34,2.80):(x0[0]-.30,x0[2]-.16),(0,2.38,2.86):(x0[0]+.42,x0[2]+.18)})
    print(report(men,T)); lim=lambda l:'W'+l[1] if l[0] in 'FW' else l; used={}
    for w,A,D in(('N',N,R),('R',R,N)):
        H=[(t,lim(l),.86 if l[0]!='A' else .50,('?' if len(d)==1 or l[0]=='W' else d),dict(span=(.45,.92))) for t,a,l,d,g in hits if a==w]
        G=[Guard(D,0),Guard(D,1)]; used.update(parry(A,D,H,G,rad=.092,log=False)); [g.lay() for g in G]; print(meet(A,D,H))
    for x in B:
        A,D=W[x['by']],W[other[x['by']]]; watch(D,x,A); shake(D,x,1,used[x['t']]); shake(A,x,1,back=True); recoil(A,x)
    print('through: %.1f cm left'%(100*apart(N,R,10)))
    # the last bit, found on the figures as they are drawn: both limbs come on until sleeve lies on sleeve, and stay a moment
    for t,a,i,l,k,v in TOUCH:
        A,D=W[a],W[other[a]]; v=np.array(v)/1e3; w=bump(A.t,t-.012,.085,.13,.05)
        o=A.fk(); on=1.*(np.abs(A.t-t)<.35)
        if l=='F': A.arm(i,o['W'+'LR'[i]]+v*w[:,None]*.5,o['E'+'LR'[i]]+v*w[:,None]*.4,on)
        else: A.leg(i,o['A'+'LR'[i]]+v*w[:,None]*.5,on)
        o=D.fk(); D.arm(k,o['W'+'LR'[k]]-v*w[:,None]*.5,o['E'+'LR'[k]]-v*w[:,None]*.5,on)
    for m in(N,R): m.grip[:]=.10
    N.blows=B
    for x in B:
        if x['J']>HARD: scuff(W[other[x['by']]],x['t']+.01,x['d']*[1,0,1]*x['J']*.8)
    return men
if __name__=='__main__':
    men=done(); N,R=men['ninja'],men['rival']; hits=make()[1]
    cam=((-2.0,1.0,4.3),(.05,1.0,0),28)
    strip(OUT+'s612.png',men,cam,[h[0] for h in hits]+[1.3],cell=(420,220),per=5)
    from check import tell; tell('612',men,T)
    if 0:
     for m,nm in((N,'N'),(R,'R')): print(nm,'hip x',' '.join('%.2f:%.2f'%(t,m.hip[m.i(t),0]) for t in np.arange(-.0,6.1,.3))); print('  plants',' '.join('%s%.2f-%.2f@%.2f,%.2f'%('LR'[p[0]],p[1],p[2],p[3],p[4]) for p in m.plants))
