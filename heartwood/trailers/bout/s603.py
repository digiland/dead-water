from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0
# He kicks high, the wet stone takes the foot he stands on, and he comes down flat. He lies, gets his breath, and looks up at who is coming.
def done():
    N=Man(T,[(-2,0,Seg('135_04',[(-1.1,2.1),(0,2.80),(.36,3.08),(.7,3.2)],ref=.36,face='AR')),(.50,.12,Seg('90_18',[(.2,.50),(.55,.66),(.80,.86),(1.0,1.06),(1.35,1.35),(2.1,1.60),(3.,1.62)],ref=.5,face='hip')),
      (3.4,.5,Seg('140_08',[(2.8,.9),(3.6,1.3),(4.6,2.0),(5.4,2.5),(6.4,2.7)],ref=5.2,face='hip'))],P/2,(-.3,0))
    # he stands beside the post, on the lens's side, so that the leg goes past it (its stone reaches .34 m)
    SIDE=.70; N.path([(a,b,0,SIDE) for a,b in((-1.1,-.5),(.3,-.38),(.55,-.42),(1.0,-.95),(1.5,-1.22),(6.4,-1.26))]); y=N.hip[:,1].copy(); o=N.fk(); fling=bump(N.t,.85,.3,.3)
    for i in(0,1):
        q='LR'[i]; z=-1 if i==0 else 1; N.arm(i,o['S'+q]+np.array([.30,.22,.34*z]),o['S'+q]+np.array([.1,-.05,.4*z]),fling)
    N.clear(); f=dict(free=[(.50,3.2)],speed=.9); N.feet(**f); coast(N,.55,1.0)
    for r in(1,.001): fall(N,.55,1.0,push=.09*r,give=.045,ends=r==1)
    # the ground takes his back: head and heels go on, and come down after
    hit=dict(t=1.0,limb='FR',p=N.fk()['chest'][N.i(1.)]+[0,0,.02],d=nz(np.array([-1,-.3,0])),J=95.,v=3.8,m=25); shake(N,hit,1,gain=.5); N.clear(); fall(N,.55,1.0,push=.0001,ends=False); N.feet(**f); breath=.012*np.sin((N.t-1.12)*4.2)*sm(1.1,1.4,N.t); N.hip[:,1]+=breath*.6; N.lean([0,0,1],-breath*2.)
    N.look(np.array([3.2,1.5,.4]),.8*sm(4.3,5.0,N.t)); N.clear(); N.jumps=[(.55,.99)]; hp=N.hip[N.i(1.0)]; N.floor=[(1.0,np.array([hp[0]-.35,.02,SIDE]),np.array([-60.,0,30])),(1.01,np.array([hp[0],.02,SIDE]),np.array([80.,0,-30])),(1.06,np.array([hp[0]-.5,.02,SIDE+.3]),np.array([-40.,0,60]))]; N.grip[:]=.7
    # he lies on the stone, not over it
    N.hip[:,1]-=cur([(-1.1,0),(.97,0),(1.02,.036),(1.1,.055),(1.4,.018),(2.8,.008),(3.4,.085),(3.8,.058),(4.2,.044),(4.6,.054),(5.,.052),(6.4,.05)],N.t); stand(N); o=N.fk()
    for q in(0,1): N.leg(q,o['A'+'LR'[q]]+np.array([0,1.,0])*cur([(-1.1,0),(1.12,0),(1.4,.027),(2.0,.028),(2.8,.019),(3.2,.014),(3.4,.010),(3.8,.021),(4.2,.019),(4.6,.018),(5.,.015),(6.4,.015)],N.t)[:,None],np.ones(N.n))
    from s604 import elder; M=elder(T,-.60,[(4.92,0,1.45,-2.10),(5.60,1,1.36,-1.97)],(-1.6,.5,0.),.60)
    m={'ninja':N,'master':M}; print(report(m,T)); return m
if __name__=='__main__':
    from check import tell; m=done(); tell('603',m,T); strip(OUT+'s603.png',m,((-.2,.7,5.),(-.6,.7,0),30),[0,.2,.36,.45,.55,.65,.75,.85,.95,1.0,1.1,1.3,2,3,3.6,4.2,4.8,5.4],cell=(300,200),per=6)
