from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0; BEAT=.29
# Along the ridge of a roof, over the gap to the next one, and on.
def done():
    C=loop('round','09_05',.30,1.05,16); r=C/(2*BEAT); a=.2; V=4.7; e=.085 # the round is set so that his own footfalls are the ones that are heard
    N=Man(T,[(-2,0,Seg('round',[(-1.1,2.0+e),(6.4,2.0+e+7.5*r)],ref=0.,face='hip')),(2.62,.16,Seg('49_04',[(2.3,1.10),(2.52,1.30),(2.9,1.50),(3.2,1.58),(3.6,1.62)],ref=2.52,face='hip',flip=True)),(3.30,.14,Seg('round',[(3.0,2.0+e+4.1*r),(6.4,2.0+e+7.5*r)],ref=4.,face='hip'))],P/2,(0,0))
    N.path([(-1.1,-V*3.6,0,0),(2.5,0,0,0),(3.39,4.4,0,0),(3.8,6.0,0,0),(6.4,6.0+V*2.6,0,0)]); N.lean([0,0,1],-.24)
    # steps set down when they are heard, one foot and then the other
    pin={}; q=0; sd=0; 
    for q in range(-4,22):
        t=a+BEAT*q; 
        if 2.53<t<3.38: continue
        j=min(max(N.i(t+.05),0),N.n-1); pin[(1-q%2,t,t+.16)]=(N.hip[j,0]+.08,.055*(1 if q%2 else -1))
    pin={k:v for k,v in pin.items() if k[0] in(0,1)}; f=dict(speed=.0001,pin=pin,hop=.05); N.feet(**f); o=N.fk(); top=bump(N.t,2.95,.3,.3)
    for i in(0,1):
        k='LR'[i]; z=-1 if i==0 else 1; N.arm(i,o['S'+k]+np.array([.0,.12,.46*z]),o['S'+k]+np.array([-.1,-.1,.4*z]),.8*top)
    last=max(k[2] for k in pin if k[1]<2.6); land=min(k[1] for k in pin if k[1]>2.6); own=N.R[:,9:13].copy(); 
    for r_ in(1,.001): fall(N,last,land,push=.07*r_,give=.055,ends=r_==1)
    N.feet(**f); fall(N,last,land,push=.0001,ends=False); g=sm(last+.02,last+.16,N.t)*(1-sm(land-.18,land-.02,N.t)); h=N.fk()['hips']; N.leg(0,h+np.array([.52,-.50,-.02]),g); N.leg(1,h+np.array([-.46,-.52,.02]),g); fall(N,last,land,push=.0001,ends=False)
    print('stands at',sorted(round(v[0],2) for v in pin.values())); N.jumps=[(last,land)]; N.look(np.array([60.,1.6,0]),.5); m={'ninja':N}; print('off',last,'down',land,report(m,T)); return m
if __name__=='__main__':
    from check import tell; m=done(); tell('608',m,T); N=m['ninja']; strip(OUT+'s608.png',m,lambda t:((N.hip[N.i(t),0]+.6,1.2,4.8),(N.hip[N.i(t),0],1.,0),32),[0,.1,.2,.3,.4,.5,2.2,2.35,2.5,2.6,2.7,2.85,3.0,3.15,3.3,3.4,3.5,3.7],cell=(300,200),per=6)
