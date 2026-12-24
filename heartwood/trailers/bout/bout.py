"""Puts recorded fighting together into the bouts of NINE BELLS: cuts, turns and joins the recordings, keeps feet where they stand, and makes hands, arms and shins meet."""
import numpy as np
from body import *
HZ=60; PRE=1.1
def pchip(x,y,t):
    x=np.asarray(x,float);y=np.asarray(y,float); one=y.ndim==1
    if one: y=y[:,None]
    t=np.asarray(t,float)
    if len(x)==1: r=np.repeat(y,len(t),0); return r[:,0] if one else r
    h=np.diff(x)[:,None]; d=np.diff(y,axis=0)/h; m=np.zeros_like(y)
    s=d[:-1]*d[1:]; w=np.where(s>0,2*s/np.where(d[:-1]+d[1:]==0,1,d[:-1]+d[1:]),0); m[1:-1]=w; m[0]=d[0];m[-1]=d[-1]
    i=np.clip(np.searchsorted(x,t,'right')-1,0,len(x)-2); u=((t-x[i])/h[i,0])[:,None]; H=h[i]
    r=y[i]*(1+2*u)*(1-u)**2+y[i+1]*(3-2*u)*u*u+H*(m[i]*u*(1-u)**2-m[i+1]*u*u*(1-u))
    lo=t<x[0]; hi=t>x[-1]; r[lo]=y[0]+(t[lo]-x[0])[:,None]*m[0]; r[hi]=y[-1]+(t[hi]-x[-1])[:,None]*m[-1]
    return r[:,0] if one else r
def cur(k,t,flat=True):
    """a smooth curve through (time, value) pairs, still outside them"""
    x=[a[0] for a in k]; y=[a[1] for a in k]; return pchip(x,y,np.clip(t,x[0],x[-1]))
def sm(a,b,x): u=np.clip((x-a)/(b-a),0,1); return u*u*(3-2*u)
def bump(t,at,rise,fall,hold=0.): return sm(at-rise,at,t)*(1-sm(at+hold,at+hold+fall,t))
def gauss(x,s,ax=0):
    r=int(3*s)+1; k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); k/=k.sum(); p=np.concatenate([np.repeat(x[:1],r,0),x,np.repeat(x[-1:],r,0)],0); return np.apply_along_axis(lambda v:np.convolve(v,k,'valid'),0,p)
def mirror(q,h):
    """the other way round: left for right"""
    o=[0,1,2,3,4,13,14,15,16,17,18,19,20,5,6,7,8,9,10,11,12]; q=q[:,o]*np.array([1,-1,-1,1.]); return q,h*np.array([-1,1,1.])
class Seg:
    def __init__(s,clip,pace,to=None,ref=None,face='head',yaw=0.,flip=False,lift=0.):
        """pace: (time in the shot, time in the recording). Takes over at the first time and until `to`. `face`: what points at the opponent at `ref`."""
        s.clip,s.pace,s.ref,s.face,s.yaw,s.flip,s.lift=clip,pace,ref,face,yaw,flip,lift
class Man:
    def __init__(s,T,segs,way,at,steer=None,body=NIN,cross=.10):
        """way: the direction, as an angle about y, in which the opponent is (0 is +z). segs: (from, crossfade half, Seg)"""
        s.b=body; s.T=T; s.t=np.arange(-int(PRE*HZ),int((T+.4)*HZ)+1)/HZ; n=len(s.t); s.n=n; s.way=way
        Q=np.zeros((n,21,4)); V=np.zeros((n,3)); Y=np.zeros(n); W=np.zeros(n)
        for i,(a,c,g) in enumerate(segs):
            q,h=rec(g.clip); 
            if g.flip: q,h=mirror(q,h)
            src=pchip([p[0] for p in g.pace],[p[1] for p in g.pace],s.t); x=np.clip(src*120,0,len(q)-1.001); k=x.astype(int); f=x-k
            qq=qmix(q[k],q[k+1],f); hh=h[k]+(h[k+1]-h[k])*f[:,None]; hh=hh*body.leg
            R=q2m(qq); r=g.pace[len(g.pace)//2][0] if g.ref is None else g.ref; j=int(round((r+PRE)*HZ)); j=min(max(j,0),n-1)
            if g.face=='head': d=R[j,4]@[0,0,1.]
            elif g.face=='hip': d=R[j,0]@[0,0,1.]
            elif g.face=='chest': d=R[j,2]@[0,0,1.]
            else: o=body.fk(R[j:j+1],hh[j:j+1]); d=(o[g.face]-o['neck' if g.face[0] in 'WF' else 'hips'])[0]
            sp=ry(way+g.yaw-np.arctan2(d[0],d[2])); qs=m2q(sp@R); hh=hh@sp.T
            w=np.ones(n) if i==0 else sm(a-c,a+c,s.t); v=np.gradient(hh,axis=0); 
            if i==0: Q[:]=qs; V[:]=v; Y[:]=hh[:,1]+g.lift
            else: Q=qmix(Q,qs,w); V=V*(1-w[:,None])+v*w[:,None]; Y=Y*(1-w)+(hh[:,1]+g.lift)*w
        s.R=q2m(Q); p=np.cumsum(V,0); j=int(PRE*HZ); p=p-p[j]+np.array([at[0],0,at[1]]); p[:,1]=Y; s.hip=p; s.off=np.zeros((n,3))
        if steer is not None: s.steer(steer)
        s.touch=[]; s.grip=np.zeros((n,2)); s.free=[]
    def i(s,t): return int(round((t+PRE)*HZ))
    def fk(s): return s.b.fk(s.R,s.hip)
    def steer(s,keys):
        """moves him so that his hips are at (x,z) at these times"""
        t=[k[0] for k in keys]; d=np.array([[k[1]-s.hip[s.i(k[0]),0],0,k[2]-s.hip[s.i(k[0]),2]] for k in keys]); s.hip=s.hip+pchip(t,d,np.clip(s.t,t[0],t[-1]))
    def turn(s,js,ax,ang,part=1.):
        """turns joints about an axis in the room; `ang` is a curve over time"""
        M=axr(ax,ang*part)
        for j in js: s.R[:,j]=M@s.R[:,j]
    def twist(s,ang): s.turn([1],[0,1,0],ang,.5); s.turn([2,5,6,7,8,13,14,15,16],[0,1,0],ang)
    def lean(s,ax,ang): s.turn([1],ax,ang,.6); s.turn([2,3,4,5,6,7,8,13,14,15,16],ax,ang)
    def look(s,at,k=.85):
        o=s.fk(); z=nz(at-o['head']); up=np.array([0,1.,0]); x=nz(np.cross(up,z)); L=np.stack([x,np.cross(z,x),z],-1); s.R[:,4]=tmix(s.R[:,4],L,k*np.ones(s.n)); s.R[:,3]=tmix(s.R[:,3],L,.4*k*np.ones(s.n))
    def feet(s,speed=.75,high=.075,least=.07,pin=None,ground=None,smooth=1.2,free=(),hop=0.,spread=None):
        """finds when each foot stands and keeps it there. pin: {(side,t0,t1):(x,z)} for places given by hand; free: times when nothing stands. `ground(x,z)` gives heights."""
        b=s.b; s.plants=[]; tgt={}; g=ground or (lambda x,z: np.zeros_like(x))
        o=s.fk(); 
        for i in(0,1):
            k='LR'[i]; B=o['B'+k]; Q=o['Q'+k]; best=None
            sp=np.minimum(np.linalg.norm(np.gradient(gauss(B,1.),axis=0)[:,[0,2]],axis=1),9)*HZ; hg=np.minimum(B[:,1]-g(B[:,0],B[:,2]),Q[:,1]-g(Q[:,0],Q[:,2])+.03)
            D=np.zeros((s.n,3))
            for t_,T_,d_,k_ in getattr(s,'slides',[]): D+=d_*k_[:,None]
            sq=np.minimum(np.linalg.norm(np.gradient(gauss(B-D,1.),axis=0)[:,[0,2]],axis=1),9)*HZ
            c=(np.minimum(sp,sq)<speed)&(hg<high)
            for a,e in free: c&=~((s.t>a)&(s.t<e))
            runs=[]; j=0
            while j<s.n:
                if c[j]:
                    e=j
                    while e+1<s.n and c[e+1]: e+=1
                    runs.append([j,e]); j=e+1
                else: j+=1
            m=[]
            for r in runs:
                if m and r[0]-m[-1][1]<=3 and np.linalg.norm(B[r[0],[0,2]]-B[m[-1][1],[0,2]])<.06: m[-1][1]=r[1]
                else: m.append(r)
            m=[r for r in m if (r[1]-r[0])/HZ>=least]; fix=[]
            for a,e in m:
                w=(B-D)[a:e+1]+D[a]; p=np.median(w,0); fix.append((a,e,p[0],p[2]))
            if spread:
                for q,(a,e,x,z) in enumerate(fix):
                    m_=(max(a,0)+min(e,s.n-1))//2; w_=getattr(s,'ways',np.full(s.n,s.way))[m_]; f_=np.array([np.sin(w_),np.cos(w_)]); v_=np.array([x,z])-s.hip[m_,[0,2]]; c_=spread(s.t[m_]) if callable(spread) else spread; k_=np.clip((v_@f_)/.12,-1,1); x,z=np.array([x,z])+f_*k_*(c_[0] if k_>0 else c_[1]); fix[q]=(a,e,x,z)
            if pin:
                for (sd,t0,t1),(x,z) in pin.items():
                    if sd!=i: continue
                    a,e=s.i(t0),s.i(t1); fix=[f for f in fix if f[1]<a-1 or f[0]>e+1]; fix.append((a,e,x,z))
                fix.sort()
            d=np.zeros((s.n,3)); have=np.zeros(s.n,bool)
            fix=[f for f in fix if f[0]<s.n-1 and f[1]>f[0]]
            for a,e,x,z in fix:
                a,e=max(a,0),min(e,s.n-1); go=D[a:e+1]-D[a]; d[a:e+1,0]=x+go[:,0]-B[a:e+1,0]; d[a:e+1,2]=z+go[:,2]-B[a:e+1,2]; lowest=np.minimum(B[a:e+1,1]-b.j[15][1]*.9,Q[a:e+1,1])-g(np.array([x]),np.array([z]))[0]; d[a:e+1,1]=-lowest; have[a:e+1]=True; s.plants.append((i,s.t[a],s.t[e],x,z))
            ix=np.where(have)[0]
            if len(ix):
                d[:ix[0]]=d[ix[0]]; d[ix[-1]+1:]=d[ix[-1]]
                for a,e in zip(ix[:-1],ix[1:]):
                    if e-a>1:
                        u=sm(0,1,np.arange(1,e-a)/(e-a))[:,None]
                        da=(d[a]-d[a-1]) if a>0 and have[a-1] else 0*d[a]; d[a+1:e]=d[a]*(1-u)+d[e]*u
                for a in range(len(ix)): pass
            if hop>0 and len(ix):
                for a,e in zip(ix[:-1],ix[1:]):
                    if e-a<4: continue
                    far=np.linalg.norm((B[e]+d[e]-B[a]-d[a])[[0,2]]); have_=(B[a:e+1,1]+d[a:e+1,1]).max()-b.j[15][1]; add=max(min(hop,far*.45)-have_,0); u=np.linspace(0,1,e-a+1); d[a:e+1,1]+=add*np.sin(np.pi*u**.8)
            A=o['A'+k]+d; Bn=B+d; Qn=Q+d; under=np.minimum(Bn[:,1]-b.j[15][1]*.9-g(Bn[:,0],Bn[:,2]),Qn[:,1]-g(Qn[:,0],Qn[:,2])); under=np.minimum(under,o['T'+k][:,1]+d[:,1]-g(Bn[:,0],Bn[:,2])); A[:,1]-=np.minimum(under,0); tgt[i]=A
        # hips come down where a leg would not reach
        need=np.zeros(s.n)
        for i in(0,1):
            H=o['H'+'LR'[i]]; v=tgt[i]-H; r=(b.l1+b.l2)*.992; flat=np.linalg.norm(v[:,[0,2]],axis=1); up=np.sqrt(np.maximum(r*r-flat*flat,.05)); need=np.maximum(need,-v[:,1]-up)
        need=np.maximum(gauss(need,3.),0)*(need.max()>0); s.hip[:,1]-=need; s.drop=need.max()
        o=s.fk()
        for i in(0,1):
            k='LR'[i]; pole=o['H'+k]+ein(s.R[:,9+8*i],np.broadcast_to(np.array([0,-.4,.35]),(s.n,3))); b.ik(s.R,o['H'+k],tgt[i],pole,9+8*i,10+8*i,np.array([0,-1.,0]),b.l1,b.l2)
        s.ank=tgt; return s
    def arm(s,i,W,pole,w):
        """brings the wrist to W, elbow towards `pole`, `w` of the way"""
        o=s.fk(); k='LR'[i]; w=(np.asarray(w)*np.ones(s.n))[:,None]; e=o['W'+k]*(1-w)+W*w; p=o['E'+k]*(1-w)+pole*w; s.b.ik(s.R,o['S'+k],e,p,6+8*i,7+8*i,s.b.out[i],s.b.L1[i],s.b.L2[i])
def leg(s,i,A,w,pole=None):
    """brings an ankle to A, `w` of the way"""
    o=s.fk(); k='LR'[i]; w=np.asarray(w)[:,None]; e=o['A'+k]*(1-w)+np.asarray(A)*w; p=o['K'+k] if pole is None else o['K'+k]*(1-w)+pole*w; s.b.ik(s.R,o['H'+k],e,p,9+8*i,10+8*i,np.array([0,-1.,0]),s.b.l1,s.b.l2)
def path(s,keys):
    """puts his hips on this path: (time, x, y or None, z), smooth between"""
    t=[k[0] for k in keys]; u=np.clip(s.t,t[0],t[-1]); w=sm(t[0]-.12,t[0],s.t)*(1-sm(t[-1],t[-1]+.12,s.t))
    for a,c in((1,0),(3,2)): s.hip[:,c]=s.hip[:,c]*(1-w)+pchip(t,[k[a] for k in keys],u)*w
def fly(s,t0,t1,y0,y1,h,k=1.):
    """off the ground from t0 to t1, `h` higher at the top than the straight line between: the body rises and falls as a thrown thing does"""
    u=np.clip((s.t-t0)/(t1-t0),0,1); y=y0+(y1-y0)*u+4*h*u*(1-u); w=sm(t0-.10,t0+.03,s.t)*(1-sm(t1-.03,t1+.12,s.t))*k; s.hip[:,1]=s.hip[:,1]*(1-w)+y*w
def clear(s,pad=.0,soft=2.):
    """lifts him where a part of him would be in the ground"""
    o=s.fk(); R={'head':.115,'chest':.13,'hips':.125,'belly':.11,'neck':.08}; 
    for k in 'LR': R.update({'S'+k:.07,'E'+k:.05,'W'+k:.045,'F'+k:.035,'H'+k:.115,'K'+k:.07,'Q'+k:.0,'T'+k:.0})
    low=np.min([o[k][:,1]-r-pad for k,r in R.items()],0); up=np.maximum(-low,0); n=max(int(soft*3),1)
    w=np.max([np.roll(up,i) for i in range(-n,n+1)],0); w=gauss(w,soft); s.hip[:,1]+=np.maximum(w,up); return up.max()
def walk(s,when,off,lead=.0,dur=.36):
    """places for feet that step in turn. when: [(time, foot)]; off: per foot, how far ahead and how far to the left of him it stands. The way he faces is `s.way`, or `s.ways` when it changes."""
    ways=getattr(s,'ways',np.full(s.n,s.way)); pin={}; last=[-PRE,-PRE]; pos=[None,None]
    def at(i,t):
        j=min(max(s.i(t),0),s.n-1); a=ways[j]; f=np.array([np.sin(a),np.cos(a)]); l=np.array([f[1],-f[0]]); return tuple(s.hip[j,[0,2]]+f*off[i][0]+l*off[i][1])
    for i in(0,1): 
        mine=[t for t,f in when if f==i]; ends=mine+[s.T+.4+dur]; a=-PRE
        for k,t in enumerate([None]+mine): 
            nxt=ends[k]; mid=((a if t is not None else 0)+nxt-dur)/2; pin[i,a,nxt-dur]=at(i,mid+lead); a=nxt
    return pin
def loop(name,clip,a,b,n,mix=.22):
    """makes a round of steps, from second a to second b of a recording, into a recording of n rounds"""
    q,h=rec(clip); i,j=int(a*120),int(b*120); L=j-i; m=int(mix*L); Q=q[i:j].copy(); H=h[i:j].copy(); w=sm(0,1,(np.arange(m)+.5)/m)
    if i-m>=0: Q[-m:]=qmix(q[j-m:j],q[i-m:i],w); go=(h[j]-h[i]); H[-m:]=h[j-m:j]*(1-w[:,None])+(h[i-m:i]+go)*w[:,None]
    else: Q[:m]=qmix(q[j:j+m],q[i:i+m],w); go=(h[j]-h[i]); H[:m]=(h[j:j+m]-go)*(1-w[:,None])+h[i:i+m]*w[:,None]
    go=go*np.array([1,0,1.]); import body; body._c[name]=(np.concatenate([Q]*n),np.concatenate([H+go*k for k in range(n)])); return L/120.
def best_round(clip,lo,hi,near):
    """the two moments most alike about `near` seconds apart"""
    q,h=rec(clip); b=(9,)
    for i in range(int(lo*120),int(hi*120)):
        for L in range(int(near*120*.8),int(near*120*1.2)):
            if i+L+2>=len(q): break
            c=(1-np.abs((q[i]*q[i+L]).sum(-1))).sum()+(1-np.abs((q[i+2]*q[i+L+2]).sum(-1))).sum()
            if c<b[0]: b=(c,i/120,(i+L)/120)
    return b
def axes(s):
    w=getattr(s,'ways',np.full(s.n,s.way)); f=np.stack([np.sin(w),0*w,np.cos(w)],-1); return f,np.stack([f[:,2],0*w,-f[:,0]],-1)
def low(s,a,bow=.16):
    """down into the knees by `a` metres, the chest over them"""
    a=np.broadcast_to(np.asarray(a,float),(s.n,)); s.hip[:,1]-=a; f,l=axes(s); s.lean(l,bow*a/.15)
def ward(s,w,lead=0,high=0.,reach=.42):
    """both hands up between him and the other, elbows in. `lead`: the hand that is further out"""
    f,l=axes(s); w=np.broadcast_to(np.asarray(w,float),(s.n,))
    for i in(0,1):
        o=s.fk(); g=1-2*i; S=o['S'+'LR'[i]]; first=i==lead; W=o['neck']+f*(reach if first else .23)+l*g*(.05 if first else .07)+np.array([0,(-.06 if first else -.13)+high,0]); own=o['W'+'LR'[i]]-o['neck']; W=W+.12*(own-own.mean(0)); s.arm(i,W,S+f*.10-l*g*.02+np.array([0,-.45,0]),w)
def flat(s,i,w):
    """sole on the ground"""
    for j in(11+8*i,12+8*i): z=s.R[:,j]@np.array([0,0,1.]); Y=ry(np.arctan2(z[:,0],z[:,2])); s.R[:,j]=tmix(s.R[:,j],Y,np.asarray(w)*np.ones(s.n))
def spin(s,ang):
    """turns all of him about the upright"""
    M=ry(ang)[:,None]; s.R=M@s.R
Man.spin=spin; Man.low=low; Man.ward=ward; Man.flat=flat; Man.clear=clear; Man.walk=walk; Man.leg=leg; Man.path=path; Man.fly=fly
def seg_near(a,b,c,d):
    """closest points of two line pieces, per frame"""
    u=b-a;v=d-c;w=a-c;A=(u*u).sum(-1);B=(u*v).sum(-1);C=(v*v).sum(-1);Dd=(u*w).sum(-1);E=(v*w).sum(-1);den=np.maximum(A*C-B*B,1e-9); x=np.clip((B*E-C*Dd)/den,0,1); y=np.clip((B*x+E)/np.maximum(C,1e-9),0,1); x=np.clip((B*y-Dd)/np.maximum(A,1e-9),0,1)
    p=a+u*x[...,None]; q=c+v*y[...,None]; return p,q,x,y
rng=np.random.default_rng(5); SPH=nz(rng.normal(size=(4000,3)))
class Guard:
    """Sets one man's forearm in the way of the other's limb at given moments."""
    def __init__(s,man,i): s.m=man; s.i=i; s.k=[]  # (t, E dir, F dir)
    def block(s,t,at,line,hold=.05,want=(0,.92,.25),rad=.078,span=(.35,.95),keep=.15,side=None):
        """at: point of the attacking limb's middle line; line: its direction. The forearm lies across it, `rad` this side."""
        m=s.m; o=m.fk(); j=m.i(t); k='LR'[s.i]; S=o['S'+k][j]; L1,L2=m.b.L1[s.i],m.b.L2[s.i]; f=np.array([np.sin(m.way),0,np.cos(m.way)]); rt=np.array([f[2],0,-f[0]]); sg=1-2*s.i
        want=nz(np.array(want)[0]*rt*sg+np.array(want)[1]*np.array([0,1.,0])+np.array(want)[2]*f); line=nz(np.asarray(line)); best=(1e9,)
        E=S+SPH*L1
        for fr in np.linspace(span[0],span[1],7):
            # the way from the attacking limb to the blocking one: square to both, on his own side
            for q in ((-f*.6+rt*sg*.6*(1 if side is None else side)),-f):
                n=nz(q-line*(q@line)); T=np.asarray(at)+n*rad; v=T-E; l=np.linalg.norm(v,axis=1); w=v/l[:,None]; W=E+w*L2
                c=60*(l-fr*L2)**2*10+.9*(1-w@want)+.5*np.maximum(E[:,1]-S[1]+.02,0)*4+.5*np.maximum(-(SPH@f)-.2,0)+.4*np.maximum(-(SPH@rt)*sg-.25,0)*2+.25*np.linalg.norm(W-o['W'+k][j],axis=1)*keep+.6*abs(w@line)
                b=c.argmin()
                if c[b]<best[0]: best=(c[b],SPH[b],w[b],np.linalg.norm(l[b]-fr*L2),fr)
        s.k.append((t,hold,best[1],best[2],best[3])); return best
    def set(s,t,E,F,hold=.0): s.k.append((t,hold,nz(np.array(E,float)),nz(np.array(F,float)),0))
    def lay(s,out=.22,into=.16):
        """moves the arm through all those places, and lets it go back to its own movement between them when there is time"""
        m=s.m; s.k.sort(key=lambda k:k[0]); K=s.k
        if not K: return
        t=m.t; n=m.n; j6,j7=6+8*s.i,7+8*s.i; a=m.b.out[s.i]; e0=ein(m.R[:,j6],np.broadcast_to(a,(n,3))); f0=ein(m.R[:,j7],np.broadcast_to(a,(n,3))); e=e0.copy(); f=f0.copy()
        for x in range(n):
            T=t[x]; p=[k for k in K if k[0]-0.0<=T]; q=[k for k in K if k[0]>T]
            A=p[-1] if p else None; B=q[0] if q else None
            wa=0 if A is None else 1-sm(A[0]+A[1],A[0]+A[1]+out,T); wb=0 if B is None else sm(B[0]-into,B[0],T)**1.0
            if A is not None and B is not None and B[0]-A[0]-A[1]<into+out*.6:
                u=sm(A[0]+A[1],B[0],T); wt=1.; ev=nz(A[2]*(1-u)+B[2]*u); fv=nz(A[3]*(1-u)+B[3]*u)
            elif wb>=wa and B is not None: ev,fv,wt=B[2],B[3],wb
            elif A is not None: ev,fv,wt=A[2],A[3],wa
            else: continue
            e[x]=nz(e0[x]*(1-wt)+ev*wt); f[x]=nz(f0[x]*(1-wt)+fv*wt)
        m.R[:,j6]=between(e0,e)@m.R[:,j6]; Q=between(f0,f); m.R[:,j7]=Q@m.R[:,j7]; m.R[:,j7+1]=Q@m.R[:,j7+1]
def report(men,T):
    out=[]
    for nm,m in men.items():
        o=m.fk(); sl=[]
        for i,a,e,x,z in m.plants:
            j0,j1=max(m.i(a),m.i(0)),min(m.i(e),m.i(T))
            if j1-j0<2: continue
            B=o['B'+'LR'[i]][j0:j1+1]; sl.append(np.abs(B[:,[0,2]]-B[:1,[0,2]]).max())
        lo=min(o['T'+k][m.i(0):m.i(T),1].min() for k in 'LR'); out.append(f"{nm}: {len(m.plants)} stands, worst slip {max(sl or [0])*100:.1f} cm, hips down {m.drop*100:.0f} cm, lowest toe {lo*100:.1f} cm")
    return '; '.join(out)
def parry(att,dfn,hits,guards,rad=.080,log=True):
    """hits: (time, attacking limb, part of the way along it, blocking arms). Fills the guards, gives which arms they are."""
    used={}
    for t,limb,part,arms,kw in hits:
        o=att.fk(); j=att.i(t); a,b={'W':('E','W'),'A':('K','A'),'F':('W','F')}[limb[0]]; a,b=o[a+limb[1]][j],o[b+limb[1]][j]; at=a+(b-a)*part; line=b-a
        if arms=='?':
            best=None
            for i in(0,1):
                r=guards[i].block(t,at,line,rad=rad,**kw); guards[i].k.pop()
                if best is None or r[0]<best[0]: best=(r[0],i)
            arms='LR'[best[1]]
        used[t]=['LR'.index(c) for c in arms]
        for c in arms:
            i='LR'.index(c); p=at if len(arms)==1 else at+nz(line)*(.05 if c==arms[0] else -.05); r=guards[i].block(t,p,line,rad=rad,**kw)
            if log: print('  %.2f %s on %s miss %.1f cm at %.2f'%(t,limb,c,r[3]*100,r[4]))
    return used
def meet(att,dfn,hits):
    """how near the limbs really come, middle line to middle line, at each hit"""
    A,D=att.fk(),dfn.fk(); out=[]
    for t,limb,*_ in hits:
        a,b={'W':('E','W'),'A':('K','A'),'F':('W','F')}[limb[0]]; best=9
        for dt in(-1,0,1):
            j=att.i(t)+dt
            for k in 'LR':
                p,q,x,y=seg_near(A[a+limb[1]][j],A[b+limb[1]][j],D['E'+k][j],D['W'+k][j]); best=min(best,np.linalg.norm(p-q))
        out.append('%.2f:%.0fcm'%(t,best*100))
    return ' '.join(out)
