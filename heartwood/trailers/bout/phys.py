"""What recordings of people who never touched each other lack: weight. Blows push whoever takes them from the moment they land,
through limb, trunk and head in turn; whoever is in the air falls as everything falls; feet that land give way. All of it is
worked out here once and laid over the recorded movement."""
import numpy as np
from body import *
G=9.81; HZ=60; MASS={'ninja':68.,'rival':62.,'master':64.}
# The body as points that carry its weight, by the usual shares of each part.
def points(o):
    P=[];W=[]
    def seg(a,b,m,c,r=.30):
        A,B=o[a],o[b]; mid=A+(B-A)*c; P.extend([mid-(B-A)*r,mid+(B-A)*r]); W.extend([m/2,m/2])
    P.append(o['head']);W.append(.081); seg('hips','belly',.139,.45); P+= [(o['HL']*2+o['HR'])/3*.5+o['hips']*.5,(o['HR']*2+o['HL'])/3*.5+o['hips']*.5]; W+=[.0,.0]
    seg('belly','neck',.216,.55); P+=[o['SL'],o['SR']]; W+=[.07,.07]
    for k in 'LR':
        seg('S'+k,'E'+k,.028,.44); seg('E'+k,'W'+k,.016,.43); P.append(o['F'+k]);W.append(.006); seg('H'+k,'K'+k,.100,.43); seg('K'+k,'A'+k,.0465,.43); P.append((o['A'+k]+o['B'+k])/2);W.append(.0145)
    W=np.array(W); return np.stack(P,1),W/W.sum()
def com(m,o=None):
    P,W=points(o or m.fk()); return (P*W[None,:,None]).sum(1)
def spin_of(m):
    """turning about his own middle: momentum and inertia for a mass of one"""
    P,W=points(m.fk()); c=(P*W[None,:,None]).sum(1); r=P-c[:,None]; v=np.gradient(r,axis=0)*HZ; L=(np.cross(r,v)*W[None,:,None]).sum(1); rr=(r*r).sum(-1); I=(W[None]*rr).sum(1)[:,None,None]*np.eye(3)-np.einsum('p,npi,npj->nij',W,r,r)+.0025*np.eye(3); return L,I
def ease(dv,tau,t0): return np.where(tau[:,None]>0,1,0)*0
def fall(m,t0,t1,push=.10,give=.13,ends=True):
    """from t0 to t1 he is in the air: his middle goes as a thrown stone does. Before, the legs drive him to that speed; after, they take it up."""
    a,b=m.i(t0),m.i(t1); b=min(b,m.n-1); old=m.hip.copy(); v0=np.gradient(gauss1(old,1.5),axis=0)*HZ
    for _ in range(3):
        c=com(m); T=(b-a)/HZ; u=np.arange(b-a+1)/HZ; p0,p1=c[a],c[b]; v=(p1-p0)/T; v[1]+=G*T/2; want=p0+u[:,None]*v; want[:,1]-=G/2*u*u; m.hip[a:b+1]+=want-c[a:b+1]
    for j,side,s in((a,-1,push),(b,1,give)):
        if side>0 and not ends: continue
        if j<3 or j>m.n-4: continue
        w=(m.hip[a+2]-m.hip[a])/2*HZ if side<0 else (m.hip[b]-m.hip[b-2])/2*HZ
        dv=w-(v0[a-1] if side<0 else v0[min(b+2,m.n-1)]); tau=(np.arange(m.n)-j)/HZ
        k=(tau<0) if side<0 else (tau>0); m.hip[k]+=dv*(tau*np.exp(-np.abs(tau)/s))[k][:,None]
    m.air=getattr(m,'air',[])+[(t0,t1)]; return m
def gauss1(x,s):
    r=int(3*s)+1; k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); k/=k.sum(); p=np.concatenate([np.repeat(x[:1],r,0),x,np.repeat(x[-1:],r,0)],0); return np.apply_along_axis(lambda v:np.convolve(v,k,'valid'),0,p)
def coast(m,t0,t1,part=1.):
    """in the air nothing can turn him but himself: what he throws out one way turns the rest of him the other. He arrives turned as he was made."""
    a,b=m.i(t0),min(m.i(t1),m.n-1); most=0
    for _ in range(3):
        L,I=spin_of(m); L=gauss1(L,1.0)[a:b+1]; J=np.linalg.inv(I[a:b+1]); L0=np.linalg.solve(J.sum(0),np.einsum('nij,nj->i',J,L)); w=np.einsum('nij,nj->ni',J,L0-L)*part; th=np.concatenate([[np.zeros(3)],np.cumsum((w[1:]+w[:-1])/2/HZ,0)]); th-=np.linspace(0,1,len(th))[:,None]*th[-1]; an=np.linalg.norm(th,axis=1); most=max(most,an.max()); M=axr(np.where(an[:,None]>1e-6,th,[0,1.,0]),an); c=com(m)[a:b+1]; m.R[a:b+1]=M[:,None]@m.R[a:b+1]; h=np.array([0,m.b.j[15][1]-.006,0]); m.hip[a:b+1]=c+ein(M,m.hip[a:b+1]+h-c)-h
    return most
def arc(m,t0,t1):
    """how far his middle is from the true arc between two moments, at most, and what pull it shows"""
    a,b=m.i(t0),min(m.i(t1),m.n-1); c=com(m)[a:b+1]; u=np.arange(b-a+1)/HZ; A=np.stack([np.ones_like(u),u],1); y=c[:,1]+G/2*u*u; e=y-A@np.linalg.lstsq(A,y,rcond=None)[0]; ex=c[:,[0,2]]-A@np.linalg.lstsq(A,c[:,[0,2]],rcond=None)[0]; g=-2*np.polyfit(u,c[:,1],2)[0]
    L,_=spin_of(m); L=gauss1(L,1.)[a+3:b-2]; return dict(err=float(np.sqrt(e*e+(ex**2).sum(1)).max()*100),g=float(g),turn=float(np.linalg.norm(L-L.mean(0),axis=1).max() if len(L) else 0))
def ring(tau,w,z,late=0.):
    """what a push does to something held by a spring: starts when it is pushed, goes past once, comes to rest. For a speed of one."""
    x=np.maximum(tau-late,0); d=w*np.sqrt(1-z*z); return np.exp(-z*w*x)*np.sin(d*x)/d
def cap(x,m): return m*np.tanh(x/m)
WEIGHT={'F':3.,'W':3.,'A':8.,'B':8.}
def blow(A,B,t,limb,mass=None,most=None):
    """one blow: where, which way and how hard, from how fast the limb comes just before it lands"""
    o=A.fk(); j=A.i(t); p=gauss1(o[limb],.8); q=gauss1(com(B),1.); v=(p[j-1]-p[j-4])*HZ/3-(q[j-1]-q[j-4])*HZ/3; m=mass or WEIGHT[limb[0]]; s=np.linalg.norm(v); to=nz(B.fk()['chest'][j]-o['chest'][j]); d=nz(nz(v)+.6*to); close=max(float(v@d),.4*s); J=m*close
    if most: J=min(J,most)
    return dict(t=t,limb=limb,p=o[limb][j].copy(),d=d,J=J,v=s,m=m)
def slide(J,M,mu=.25):
    """how far and how long a push carries him over wet stone"""
    v=J/M; T=v/(mu*G); return v,T,v*T/2
HARD=34.
def shove(m,b,M,foe=None):
    """the push on the whole of him: weak ones rock him, hard ones move his feet over the stone; whoever struck follows him"""
    tau=m.t-b['t']; d=b['d']*np.array([1,0,1.]); d=nz(d); v,T,D=slide(b['J'],M); w=np.zeros(m.n)
    if b['J']>HARD:
        x=np.clip(tau,0,T); s=v*x-v/T/2*x*x; m.hip+=d*s[:,None]; m.slides=getattr(m,'slides',[])+[(b['t'],T,d,s)]; m.hip[:,1]-=.5*b['J']/M*ring(tau,11.,.5,.015); b['slide']=D
        if foe is not None: foe.hip+=d*(D*sm_(b['t']+.18,b['t']+.62,m.t))[:,None]
    else: m.hip+=(d*v)[None]*ring(tau,10.,.45,.02)[:,None]; m.hip[:,1]-=.35*v*ring(tau,12.,.5,.02)
def sm_(a,b,x): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
UP=np.array([0,1.,0])
def shake(m,b,M,arms=(),gain=1.,back=False):
    """the push through him: the arm that took it, then the trunk, the head last. `back`: he is the one who struck, and feels it turned round and weaker"""
    tau=m.t-b['t']; s=-.45 if back else 1.; d=b['d']; J=b['J']*gain; ax=np.cross(UP,d); n=np.linalg.norm(ax); o=m.fk(); j=m.i(b['t']); hold={}
    for i in arms: hold[i]=(o['W'+'LR'[i]].copy(),o['E'+'LR'[i]].copy())
    if n>1e-3:
        ax=ax/n; a=cap(J*n*.36/5.2,3.2)*s; f=lambda late,k=1.,w=11.5: a*k*ring(tau,w,.42,late)
        m.turn([1],ax,f(.012),.55); m.turn([2,5,13],ax,f(.020)); m.turn([6,7,8,14,15,16],ax,f(.026)); m.turn([3],ax,f(.038,1.1)); m.turn([4],ax,f(.048,1.45,10.))
    arm_=np.cross(b['p']-o['chest'][j],d*J)[1]; y=cap(arm_/2.4,2.6)*s; g=lambda late,k=1.: y*k*ring(tau,12.,.42,late); m.turn([1],UP,g(.012),.5); m.turn([2,5,6,7,8,13,14,15,16],UP,g(.018)); m.turn([3,4],UP,g(.045,1.1))
    # The arms that were in the way are driven back toward him and return.
    for i in arms:
        W,E=hold[i]; x=cap(J/len(arms)/7.5,3.4); q=(d*x)[None]*ring(tau,19.,.40)[:,None]; w=(1-sm_(.32,.62,tau))*(tau>0); m.arm(i,W+q,E+q*.7,w)
def recoil(m,b,share=.28):
    """the limb that struck comes back off what it struck"""
    i='LR'.index(b['limb'][1]); tau=m.t-b['t']; o=m.fk(); q=-(b['d']*b['v']*share)[None]*ring(tau,16.,.55)[:,None]; w=1.*(tau>0)*(1-sm_(.30,.5,tau)); k='LR'[i]
    if b['limb'][0] in 'FW': m.arm(i,o['W'+k]+q,o['E'+k],w)
    else: m.leg(i,o['A'+k]+q,w)
def stand(m):
    """feet back where they belong, after the hips have moved"""
    for i in(0,1): m.leg(i,m.ank[i],np.ones(m.n))
def watch(m,b,foe,k=.55):
    """eyes to what is coming, just before it comes"""
    o=foe.fk()[b['limb']]; w=k*sm_(b['t']-.16,b['t']-.05,m.t)*(1-sm_(b['t']+.06,b['t']+.22,m.t)); h=m.fk()['head']; z=nz(o-h); x=nz(np.cross(UP,z)); L=np.stack([x,np.cross(z,x),z],-1); m.R[:,4]=tmix(m.R[:,4],L,w); m.R[:,3]=tmix(m.R[:,3],L,.35*w)
# How thick the parts are, cloth and all.
THICK=[('S','E',.052),('E','W',.044),('W','F',.040),('H','K',.075),('K','A',.054),('Q','T',.045)]
BODY=[('hips','belly',.125),('belly','chest',.12),('chest','neck',.10),('head','head',.10)]
def near(a,b,c,d):
    u=b-a;v=d-c;w=a-c;A=(u*u).sum(-1);B=(u*v).sum(-1);C=(v*v).sum(-1);Dd=(u*w).sum(-1);E=(v*w).sum(-1);den=np.maximum(A*C-B*B,1e-9); x=np.clip((B*E-C*Dd)/den,0,1); y=np.clip((B*x+E)/np.maximum(C,1e-9),0,1); x=np.clip((B*y-Dd)/np.maximum(A,1e-9),0,1); return a+u*x[...,None],c+v*y[...,None],x,y
def parts(o,limbs=True,trunk=True):
    r=[]
    if limbs: r+=[(a+k,b+k,q) for k in 'LR' for a,b,q in THICK]
    if trunk: r+=BODY
    return [(a,b,o[a],o[b],q) for a,b,q in r]
def depth(A,B,skip=()):
    """for each moment how deep any part of one is in the other, and which"""
    oa,ob=A.fk(),B.fk(); best=np.full(A.n,-9.); who=[None]*A.n
    for a in parts(oa):
        for b in parts(ob):
            if (a[1],b[1]) in skip: continue
            p,q,_,_=near(a[2],a[3],b[2],b[3]); e=a[4]+b[4]-np.linalg.norm(p-q,axis=1)
            for j in np.where(e>best)[0]: who[j]=(a[1],b[1])
            best=np.maximum(best,e)
    return best,who
def apart(A,B,rounds=6,when=None,share=.5):
    """nothing goes through anything: limbs that would are moved out along the shortest way"""
    for r in range(rounds):
        oa,ob=A.fk(),B.fk(); mv={}; worst=0
        for a in parts(oa):
            for b in parts(ob):
                p,q,x,y=near(a[2],a[3],b[2],b[3]); v=p-q; l=np.linalg.norm(v,axis=1); e=np.maximum(a[4]+b[4]-l,0)
                if when is not None: e=e*when
                if e.max()<=.001: continue
                worst=max(worst,e.max()); n=np.where(l[:,None]>.005,v/np.maximum(l,1e-6)[:,None],nz(oa['hips']-ob['hips'])); la=a[1][0] in 'EWFAKT' and len(a[1])==2; lb=b[1][0] in 'EWFAKT' and len(b[1])==2
                ga,gb=(share,1-share) if la and lb else (1.,0) if la else (0,1.) if lb else (0,0)
                for m,s,g,prt in((A,1,ga,a),(B,-1,gb,b)):
                    if g==0: continue
                    leg_=prt[1][0] in 'KAT'; key=(id(m),leg_,prt[1][1]); f=1.6 if prt[1][0] in 'EK' else 1.; mv.setdefault(key,np.zeros((A.n,3))); new=n*s*(e*g*f)[:,None]; old=mv[key]; mv[key]=np.where((np.linalg.norm(new,axis=1)>np.linalg.norm(old,axis=1))[:,None],new,old)
        if not mv: break
        for (m_,leg_,k),v in mv.items():
            m=A if m_==id(A) else B; i='LR'.index(k); v=np.maximum(gauss1(np.maximum(v,0),1.),np.maximum(v,0)*.9)-np.maximum(gauss1(np.maximum(-v,0),1.),np.maximum(-v,0)*.9); o=m.fk(); w=np.ones(m.n)
            if leg_:
                on=np.zeros(m.n,bool)
                for q in getattr(m,'plants',[]):
                    if q[0]==i: on|=(m.t>=q[1]-.02)&(m.t<=q[2]+.02)
                w=1.*(~on); m.leg(i,o['A'+k]+v*1.05,w); 
            else: m.arm(i,o['W'+k]+v*1.05,o['E'+k]+v*.9,w)
    return worst
def slips(m,T):
    """feet that stand: how far they creep, slides from a blow left out and given apart"""
    o=m.fk(); out=0; big=[]
    for i,a,e,x,z in m.plants:
        j0,j1=max(m.i(a),m.i(0)),min(m.i(e),m.i(T))
        if j1-j0<2: continue
        B=o['B'+'LR'[i]][j0:j1+1][:,[0,2]].copy(); s=np.zeros((m.n,3))
        for t,TT,d,k in getattr(m,'slides',[]):
            if a<t+TT and e>t: s+=d*k[:,None]; big.append(('LR'[i],round(t,2),round(float(k.max())*100,1)))
        B-=s[j0:j1+1][:,[0,2]]; out=max(out,np.abs(B-B[:1]).max())
    return out*100,big

def scuff(m,t,push,side=None,after=.0):
    """a foot, or two, that shoves the ground at a moment: `push` in newton seconds"""
    o=m.fk(); j=m.i(t+after); m.floor=getattr(m,'floor',[])
    for i in ((0,1) if side is None else (side,)):
        p=o['B'+'LR'[i]][j].copy(); 
        if p[1]<.16: p[1]=.02; m.floor.append((t,p,np.asarray(push,float)))
