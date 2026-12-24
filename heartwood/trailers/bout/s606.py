from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0
# Heads of posts over water, a long step apart. He sets each foot down when the sound does, and does not hurry.
POSTS=[(-2.24,.10),(-1.68,-.10),(-1.12,.10),(-.56,-.10),(.0,.10),(.56,-.10),(1.12,.10),(1.68,-.10)]
st=[-2.,-.65,.70,2.05,3.40,4.75,6.1,7.4]
def done():
    def man(flip): return Man(T,[(-2,0,Seg('12_03',[(-.65,.38),(.70,1.12),(2.05,1.88),(3.40,2.62),(4.75,3.38),(6.1,4.13),(6.4,4.3)],ref=2.,face='hip',flip=flip))],P/2,(0,0))
    # The right foot is the one that comes down at .70.
    N=man(False); o=N.fk(); j=N.i(.70); N=N if o['BR'][j,0]>o['BL'][j,0] else man(True); pin={}
    for n,t in enumerate(st[:-1]):
        a,b=max(t,-1.1),min(st[n+1]+.24,6.4)
        if a<b: pin[(1-n%2,a,b)]=POSTS[n]
    k=[]
    for n,t in enumerate(st[:-1]):
        for dt,dx in((0.,-.27),(.50,-.06),(.95,.05)): k.append((t+dt,POSTS[n][0]+dx))
    N.hip[:,0]=cur(k,N.t); z=np.zeros(N.n)
    for n,t in enumerate(st[:-1]): z+=POSTS[n][1]*.80*sm(t-.05,t+.45,N.t)*(1-sm(t+1.30,t+1.80,N.t))
    N.hip[:,2]=z; N.low(.05,.03)
    # The body answers: over each new post a small sway that dies out, arms against it.
    sway=sum(np.where(N.t>t,np.exp(-(np.maximum(N.t-t,0))*2.4)*np.sin(np.maximum(N.t-t,0)*6.3)*(1 if n%2 else -1),0) for n,t in enumerate(st)); N.lean([1,0,0],.075*sway); o=N.fk()
    for i in(0,1):
        q='LR'[i]; g=-1 if i==0 else 1; N.arm(i,o['S'+q]+np.stack([.10+0*sway,-.06+g*.16*sway,.46*g+0*sway],-1),o['S'+q]+np.array([-.10,-.18,.4*g]),.88)
    for i in(0,1): N.flat(i,sum(sm(a-.02,a+.06,N.t)*(1-sm(b-.25,b,N.t)) for (q,a,b) in pin if q==i))
    N.look(np.array([5.,1.0,0]),.6); N.feet(speed=.0001,pin=pin,hop=.16)
    N.grip[:]=.9; m={'ninja':N}; N.floor=[(t,np.array([POSTS[n][0],.0,POSTS[n][1]]),np.array([0.,-20.,0])) for n,t in enumerate(st) if 0<t<6]
    from s604 import elder; m['master']=elder(T,.55,[(-1.0,0,1.75,2.5),(-.9,1,1.75,2.5)],(3.9,1.40,6.4),.0); print(report(m,T)); return m
if __name__=='__main__': strip(OUT+'s606.png',done(),((.3,1.2,6.),(-.2,.9,0),32),list(np.arange(0,6,.34)),cell=(300,200),per=6)
