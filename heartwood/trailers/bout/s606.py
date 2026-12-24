from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0
# Heads of posts over water, a long step apart. He sets each foot down when the sound does, and does not hurry.
POSTS=[(-1.68,-.10),(-1.12,.10),(-.56,-.10),(.0,.10),(.56,-.10),(1.12,.10),(1.68,-.10)]
def done():
    st=[-.65,.70,2.05,3.40,4.75,6.1]; N=Man(T,[(-2,0,Seg('12_03',[(-.65,.38),(.70,1.12),(2.05,1.88),(3.40,2.62),(4.75,3.38),(6.1,4.13),(6.4,4.3)],ref=2.,face='hip'))],P/2,(0,0))
    # which foot comes down at .70 in the recording
    o=N.fk(); j=N.i(.70); first=0 if o['BL'][j,0]>o['BR'][j,0] else 1; pin={}; X={}
    for n,t in enumerate(st): i=(first+n+1)%2; p=POSTS[n]; s=1 if first==0 else -1; pin[(i,t,min(t+1.35+.22,6.4))]=(p[0],p[1]*s)
    pin[((first)%2,-1.1,.70+.22-1.35+1.35)]=(-2.24,.10*(1 if first==0 else -1))
    k=[(-1.1,-2.75)]+[(t+.62,POSTS[n][0]+.02) for n,t in enumerate(st) if t+.62<6.4]; k=[(-1.1,-2.02)]+[q for n in range(len(st)-1) for q in((st[n],POSTS[n][0]-.25),(st[n]+.55,POSTS[n][0]-.05),(st[n]+.95,POSTS[n][0]+.06))]+[(6.1,POSTS[5][0]-.25),(6.4,POSTS[5][0]-.12)]; N.hip[:,0]=cur(k,N.t); one=[sum(1. for t in st if 0) for _ in ()]
    side=np.zeros(N.n)
    for n,t in enumerate(st): side+=(1 if first==0 else -1)*POSTS[n][1]*.55*sm(t-.1,t+.4,N.t)*(1-sm(t+1.25,t+1.75,N.t))
    N.hip[:,2]=side; N.low(.07,.05); N.lean([1,0,0],-.05*np.sin(N.t*2.3)*sm(0,.5,N.t)); o=N.fk()
    for i in(0,1):
        q='LR'[i]; z=-1 if i==0 else 1; sw=.10*np.sin(N.t*2.3+.6); N.arm(i,o['S'+q]+np.stack([.10+0*sw,-.10+z*sw,.44*z+0*sw],-1),o['S'+q]+np.array([-.10,-.18,.4*z]),.85)
    N.look(np.array([5.,1.2,0]),.6); N.feet(speed=.0001,pin=pin,hop=.14); N.grip[:]=.9; m={'ninja':N}; print(report(m,T)); N.floor=[(t,np.array([POSTS[n][0],.0,0.]),np.array([0.,-20.,0])) for n,t in enumerate(st) if t>0]; return m
if __name__=='__main__': strip(OUT+'s606.png',done(),((.3,1.2,6.),(-.2,.9,0),32),list(np.arange(0,6,.34)),cell=(300,200),per=6)
