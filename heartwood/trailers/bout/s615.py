from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0
def done():
    # He is thrown the way he came, turns in the air, goes over his shoulder and is on his feet; low, he comes round to face her, and rises.
    N=Man(T,[(-2,0,Seg('75_16',[(-1.1,1.90),(0,1.99),(.30,2.05),(.6,2.10)],ref=.1,face='AR')),
      (.50,.20,Seg('127_24',[(.2,.36),(.75,.66),(1.10,.93),(1.45,1.14),(1.75,1.32),(2.15,1.50),(2.7,1.545),(3.7,1.57),(4.6,1.70)],ref=.75,face='hip')),
      (4.15,.55,Seg('14_03',[(3.5,10.0),(6.4,11.4)],ref=5.6))],P/2,(.3,0))
    R=Man(T,[(-2,0,Seg('14_03',[(-1.1,9.9),(.6,10.5)],ref=.1,flip=True)),
      (.42,.14,Seg('90_18',[(.2,.50),(.62,.66),(.90,.86),(1.22,1.06),(1.6,1.35),(2.3,1.62)],ref=.2,face='hip')),
      (2.25,.30,Seg('140_08',[(1.9,1.0),(2.5,2.3),(3.1,3.4),(3.65,4.40),(4.05,4.85),(4.6,5.35),(5.4,5.6),(6.4,6.0)],ref=5.,face='hip',flip=True)),
      (4.95,.40,Seg('14_03',[(4.5,10.0),(6.4,11.2)],ref=5.6,flip=True))],-P/2,(1.55,0))
    N.spin(P*sm(.34,.86,N.t)+P*sm(2.0,3.25,N.t))
    N.path([(-1.1,-1.8,0,0),(.0,-.10,0,0),(.30,.50,0,0),(.8,-.80,0,.05),(1.1,-1.45,0,.08),(1.5,-2.10,0,.08),(2.0,-2.78,0,.06),(2.6,-3.02,0,.05),(3.6,-3.0,0,.05),(4.4,-2.80,0,.04),(5.2,-2.45,0,.02),(6.4,-2.35,0,0)])
    N.fly(-.4,.30,1.55,1.22,.45); N.fly(.30,1.06,1.22,.60,.45)
    R.path([(-1.1,1.5,0,0),(.30,1.50,0,0),(.62,2.00,0,-.02),(1.22,3.02,0,-.04),(1.5,3.38,0,-.05),(2.05,3.60,0,-.05),(3.4,3.56,0,-.05),(4.2,3.40,0,-.05),(5.0,3.00,0,-.03),(5.7,2.75,0,0),(6.4,2.70,0,0)]); R.fly(.62,1.22,.80,.14,.10)
    # the blow goes through her: head and arms last
    o=R.fk(); up=1-sm(.30,.52,R.t)
    for i in(0,1):
        q='LR'[i]; z=1 if i==0 else -1; R.arm(i,o['S'+q]+np.array([-.34+.05*i,.16+.05*i,-.13*z]),o['S'+q]+np.array([-.10,-.35,.18*z]),up)
    o=R.fk(); fling=bump(R.t,.80,.30,.35)
    for i in(0,1):
        q='LR'[i]; z=1 if i==0 else -1; R.arm(i,o['S'+q]+np.array([-.38,.20,.22*z]),o['S'+q]+np.array([-.2,-.05,.3*z]),fling)
    print('turned back by at most %.0f degrees'%np.degrees(max(coast(N,.31,1.06),coast(R,.62,1.22))))
    # she crosses her forearms in front of her chest, where his foot comes
    f=N.fk()['AR'][N.i(.30)]; g=sm(-.2,.18,R.t)*(1-sm(.34,.62,R.t))
    for i in(0,1): z=1 if i==0 else -1; o=R.fk(); R.arm(i,np.broadcast_to(np.array([f[0]+.155+.03*i,f[1]+.13,f[2]-.09*z*-1*-1]),(R.n,3)),o['S'+'LR'[i]]+np.array([-.10,-.40,.12*z]),g)
    N.clear(); R.clear(); hit=blow(N,R,.30,'AR',mass=30.,most=150.); hit['d']=nz(np.array([1,-.15,0.])); shake(R,hit,1,(0,1)); shake(N,hit,1,back=True)
    for r in(1,.0002): fall(N,-.6,.30,push=.0001,ends=False); fall(N,.31,1.06,push=.0001,give=.10,ends=r==1); fall(R,.62,1.22,push=.09*r,give=.05,ends=r==1)
    N.clear(); R.clear()
    eyes=N.fk()['head']; w=sm(3.0,3.8,N.t); N.look(R.fk()['head'],1.) if 0 else None
    N.feet(free=[(-1.1,1.98)],speed=.9,hop=.07); R.feet(free=[(.62,2.75)],speed=.9,hop=.07)
    # once round, his eyes do not leave her
    h=N.fk()['head']; z=nz(R.fk()['head']-h); up_=np.array([0,1.,0]); x=nz(np.cross(up_,z)); L=np.stack([x,np.cross(z,x),z],-1); g=.85*sm(2.7,3.4,N.t); N.R[:,4]=tmix(N.R[:,4],L,g)
    h=R.fk()['head']; z=nz(N.fk()['head']-h); x=nz(np.cross(up_,z)); L=np.stack([x,np.cross(z,x),z],-1); g=.85*sm(3.3,4.2,R.t); R.R[:,4]=tmix(R.R[:,4],L,g)
    N.grip[:]=(.9*bump(N.t,1.5,.5,.8))[:,None]; R.grip[:]=(1.0*bump(R.t,1.2,.4,1.5))[:,None]
    for r in(0,1): fall(N,.31,1.06,push=.0001,ends=False); fall(R,.62,1.22,push=.0001,ends=False)
    print('through: %.1f cm left'%(100*apart(N,R,14,share=.9))); N.jumps=[(0,.29),(.31,1.05)]; R.jumps=[(.62,1.21)]; hit['p']=N.fk()['AR'][N.i(.30)]; N.blows=[hit]; hip=lambda m,t: m.hip[m.i(t)]*[1,0,1]+[0,.02,0]; R.floor=[(1.20,hip(R,1.2),np.array([95.,0,0])),(1.34,hip(R,1.34)+[.45,0,0],np.array([70.,0,0]))]; N.floor=[(1.07,hip(N,1.07),np.array([-40.,0,0]))]; scuff(R,.32,np.array([60.,0,0]))
    men={'ninja':N,'rival':R}; print(report(men,T)); o,r=N.fk(),R.fk(); print('lowest parts',min(min(v[N.i(0):N.i(6),1].min() for k,v in q.items() if k[0] in 'SEWhc') for q in(o,r)))
    print('hips',[(round(t,1),round(o['hips'][N.i(t),1],2),round(r['hips'][N.i(t),1],2)) for t in np.arange(0,6,.3)])
    return men
if __name__=='__main__':
    men=done(); from check import tell; tell('615',men,T); strip(OUT+'s615.png',men,((.3,1.0,7.),(.3,.95,0),30),[0,.2,.3,.4,.5,.6,.7,.8,.9,1.0,1.1,1.25,1.4,1.55,1.7,1.85,2.0,2.2,2.5,2.8,3.1,3.4,3.7,4.0,4.3,4.6,4.9,5.2,5.5,5.9],cell=(380,170),per=6)
