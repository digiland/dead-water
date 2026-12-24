import numpy as np
from bv import load, D, ROOT, OUT
USED=["Hips","LowerBack","Spine1","Neck","Head","LeftShoulder","LeftArm","LeftForeArm","LeftHand","LeftUpLeg","LeftLeg","LeftFoot","LeftToeBase","RightShoulder","RightArm","RightForeArm","RightHand","RightUpLeg","RightLeg","RightFoot","RightToeBase"]
def nz(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def m2q(m):
    m=np.asarray(m); sh=m.shape[:-2]; m=m.reshape(-1,3,3); q=np.zeros((len(m),4))
    d=np.stack([m[:,0,0],m[:,1,1],m[:,2,2],m[:,0,0]+m[:,1,1]+m[:,2,2]],1); k=d.argmax(1)
    for c in range(4):
        i=np.where(k==c)[0]
        if not len(i): continue
        M=m[i]
        if c==3: q[i]=np.stack([M[:,2,1]-M[:,1,2],M[:,0,2]-M[:,2,0],M[:,1,0]-M[:,0,1],1+d[i,3]],1)
        else:
            a,b,e=c,(c+1)%3,(c+2)%3; v=np.zeros((len(i),4)); v[:,a]=1-d[i,3]+2*M[:,a,a]; v[:,b]=M[:,b,a]+M[:,a,b]; v[:,e]=M[:,e,a]+M[:,a,e]; v[:,3]=M[:,e,b]-M[:,b,e]; q[i]=v
    return nz(q).reshape(sh+(4,))
def q2m(q):
    x,y,z,w=np.moveaxis(nz(np.asarray(q,float)),-1,0)
    return np.moveaxis(np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]]),(0,1),(-2,-1))
def qmix(a,b,k):
    k=np.asarray(k); k=k.reshape(k.shape+(1,)*(a.ndim-k.ndim)) if k.ndim else k
    s=np.where((a*b).sum(-1,keepdims=True)<0,-1.,1.); return nz(a+(b*s-a)*k)
def tmix(a,b,k): return q2m(qmix(m2q(a),m2q(b),k))
def ry(a): a=np.asarray(a,float); c,s,o,l=np.cos(a),np.sin(a),np.zeros_like(a),np.ones_like(a); return np.moveaxis(np.array([[c,o,s],[o,l,o],[-s,o,c]]),(0,1),(-2,-1))
def axr(ax,a):
    ax=nz(np.asarray(ax,float)); a=np.asarray(a,float)
    if ax.ndim==1 and a.ndim: ax=np.repeat(ax[None],len(a),0)
    h=a/2; return q2m(np.concatenate([ax*np.sin(h)[...,None],np.cos(h)[...,None]],-1))
def between(u,v):
    """least turn taking u to v"""
    u,v=nz(u),nz(v); c=np.cross(u,v); w=1+(u*v).sum(-1,keepdims=True); w=np.maximum(w,1e-4); return q2m(np.concatenate([c,w],-1))
ein=lambda m,v: np.einsum('...ij,...j->...i',m,v)
class Body:
    def __init__(s,f):
        d=np.fromfile(f,np.float32).astype(float); s.j=d[8:8+75].reshape(-1,3); j=s.j
        s.leg=np.linalg.norm(j[12]-j[13])+np.linalg.norm(j[13]-j[14])
        s.L1=[np.linalg.norm(j[9+9*i]-j[8+9*i]) for i in(0,1)]; s.L2=[np.linalg.norm(j[10+9*i]-j[9+9*i]) for i in(0,1)]
        s.l1=np.linalg.norm(j[12]-j[13]); s.l2=np.linalg.norm(j[13]-j[14])
        s.out=[nz(np.array([g*.99,-.14,0])) for g in(1,-1)]
    def fk(s,R,hip,lift=True):
        """R (n,21,3,3), hip (n,3) metres: hip joints' middle above the lowest ball."""
        j=s.j; n=len(R); o={}
        ph=hip+np.array([0,j[15][1]-.006,0]); mid=(j[12]+j[21])/2
        m0=lambda p: ph+ein(R[:,0],np.broadcast_to(p-mid,(n,3)))
        pel=R[:,0]; low=tmix(pel,R[:,1],.9); chest=R[:,2]
        back=[tmix(pel,low,.6),low,tmix(low,chest,.5),tmix(low,chest,.85),chest]; at=m0(j[0]); o['hips']=ph
        for b in range(5):
            base=at; at=base+ein(back[b],np.broadcast_to(j[b+1]-j[b],(n,3)))
            if b==4: m5=lambda p,base=base: base+ein(chest,np.broadcast_to(p-j[4],(n,3)))
        o['neck']=at; o['head']=at+ein(tmix(chest,R[:,4],.7),np.broadcast_to(np.array([0,.17,.03]),(n,3))); o['belly']=m0(j[1]); o['chest']=m5(np.array([0,1.36,.10]))
        for i in(0,1):
            sg=1-2*i; q=9*i; g=5+8*i; k='LR'[i]
            e=axr([0,0,1.],-sg*.12); clav=tmix(chest,R[:,g],.45)@e; pc=m5(j[7+q]); S=pc+ein(clav,np.broadcast_to(j[8+q]-j[7+q],(n,3)))
            E=S+ein(R[:,g+1],np.broadcast_to(s.out[i],(n,3)))*s.L1[i]; W=E+ein(R[:,g+2],np.broadcast_to(s.out[i],(n,3)))*s.L2[i]
            ha=tmix(R[:,g+2],R[:,g+3],.5); o['S'+k],o['E'+k],o['W'+k]=S,E,W; o['F'+k]=W+ein(ha,np.broadcast_to(s.out[i],(n,3)))*.085
            c=9+8*i; H=m0(j[12+q]); dn=np.broadcast_to(np.array([0,-1.,0]),(n,3)); K=H+ein(R[:,c],dn)*s.l1; A=K+ein(R[:,c+1],dn)*s.l2
            ft=R[:,c+2]; o['H'+k],o['K'+k],o['A'+k]=H,K,A; o['B'+k]=A+ein(ft,np.broadcast_to(j[15+q]-j[14+q],(n,3))); o['T'+k]=A+ein(ft,np.broadcast_to(np.array([0,-j[14+q][1]+.0,.20]),(n,3))); o['Q'+k]=A+ein(ft,np.broadcast_to(np.array([0,-j[14+q][1],-.055]),(n,3)))
        return o
    def ik(s,R,root,end,mid,b0,b1,ax,l1,l2):
        """turns joints b0,b1 so that the chain from `root` ends at `end`, bending as towards `mid`"""
        to=end-root; L=np.linalg.norm(to,axis=-1,keepdims=True); l=np.clip(L,abs(l1-l2)+.02,(l1+l2)*.999); ax_=to/np.maximum(L,1e-6)
        p=mid-root; p=nz(p-ax_*(p*ax_).sum(-1,keepdims=True)); ca=np.clip((l1*l1+l*l-l2*l2)/(2*l1*l),-1,1); d1=ax_*ca+p*np.sqrt(1-ca*ca); K=root+d1*l1; d2=nz(root+ax_*l-K)
        a=np.broadcast_to(ax,to.shape); R[:,b0]=between(ein(R[:,b0],a),d1)@R[:,b0]; R[:,b1]=between(ein(R[:,b1],a),d2)@R[:,b1]
        return K,root+ax_*l
NIN=Body(ROOT+'web/ninja.bin')
# The recordings are kept only as far as they are used; how much higher the ground lies by the whole of each.
SOLE={'127_24':-0.0002765,'135_04':0.019283,'13_17':0.0053052,'140_08':-5.91e-05,'14_02':-0.0049639,'14_03':-0.0024417,'49_05':0.0022375,'75_16':-0.0002967,'90_06':0.0289517,'90_18':-9.55e-05}
_c={}
def rec(name):
    """a recording: turns (n,21,3,3) from rest, hips (n,3) in legs above the lowest ball, 120 a second"""
    if name in _c: return _c[name]
    import os; f=OUT+'cache_'+name+'.npz'
    if os.path.exists(f): z=np.load(f); _c[name]=(z['q'],z['h']); return _c[name]
    P,up,N,ix=load(name); import bv
    # turns again, from the file
    from bv import rot
    R=turns(name,ix); R=np.stack([R[ix[u]] for u in USED],1); R=R@np.swapaxes(R[:1],-1,-2)
    h=(P[:,ix['LeftUpLeg']]+P[:,ix['RightUpLeg']])/2; low=min(np.percentile(P[1:,ix[a],1],2) for a in('LeftToeBase','RightToeBase')); h=h-np.array([0,low-SOLE.get(name,0),0])
    q=m2q(R[1:]); np.savez(f,q=q,h=h[1:]); _c[name]=(q,h[1:]); return _c[name]
def turns(name,ix):
    J=[];st=[];rows=[];mv=False
    from bv import rot
    for line in open(D+name+'.bvh'):
        w=line.split()
        if not w: continue
        if mv:
            if len(w)>20: rows.append(line)
            continue
        if w[0] in('ROOT','JOINT','End'): J.append([st[-1] if st else -1,[],False])
        elif w[0]=='{': st.append(len(J)-1)
        elif w[0]=='}': st.pop()
        elif w[0]=='CHANNELS':
            for c in w[2:]:
                if c.endswith('position'): J[st[-1]][2]=True
                else: J[st[-1]][1].append(c[0])
        elif w[0]=='MOTION': mv=True
    M=np.array([np.fromstring(r,sep=' ') for r in rows]); k=0;R=[];n=len(M)
    for up,ch,m in J:
        if m:k+=3
        r=np.repeat(np.eye(3)[None],n,0)
        for c in ch: r=r@rot(c,np.radians(M[:,k])); k+=1
        R.append(r if up<0 else R[up]@r)
    return R
