from bout import *; from phys import *; from view import strip
P=np.pi; T=5.0
def elder(T,way,steps,look,gaze):
    """The old man: upright, one hand laid in the other before him, in no hurry. steps: (time, foot, x, z); before the first he stands `gaze` metres short of the last."""
    x0=[s for s in steps]; end=x0[-1]; f=np.array([np.sin(way),np.cos(way)]); l=np.array([f[1],-f[0]])
    M=Man(T,[(-2,0,Seg('90_06',[(-1.1,.15),(T+.4,1.85)],ref=0.,face='hip'))],way,(0,0)); pin={}; at={}
    for i in(0,1):
        mine=[s for s in steps if s[1]==i]; at=[(-1.1,)+tuple(np.array([end[2],end[3]])-f*gaze+l*(.10-.20*i))]+[(s[0],s[2]+l[0]*(.10-.20*i),s[3]+l[1]*(.10-.20*i)) for s in mine]
        for k,a in enumerate(at): b=at[k+1][0]-.42 if k+1<len(at) else T+.4; pin[(i,a[0],b)]=(a[1],a[2])
    k=[(-1.1,end[2]-f[0]*gaze,end[3]-f[1]*gaze),(steps[0][0]-.55,end[2]-f[0]*gaze,end[3]-f[1]*gaze)]+[(s[0]+.12,s[2]-f[0]*.06,s[3]-f[1]*.06) for s in steps[:-1]]+[(end[0]+.35,end[2],end[3]),(T+.4,end[2],end[3])]
    k=[q for i,q in enumerate(k) if i==0 or q[0]>k[i-1][0]+.01]; M.hip[:,0]=cur([(q[0],q[1]) for q in k],M.t); M.hip[:,2]=cur([(q[0],q[2]) for q in k],M.t)
    M.low(.03+.004*np.sin(M.t*1.5),.05); fw,lf=axes(M); M.lean(lf,.05+.010*np.sin(M.t*1.5)); o=M.fk()
    for i in(0,1):
        g=1-2*i; q='LR'[i]; M.arm(i,o['hips']+fw*(.215+.045*i)+lf*g*.045+np.array([0,.085-.02*i,0]),o['S'+q]-fw*.02+lf*g*.36+np.array([0,-.28,0]),1.)
    M.look(np.asarray(look,float)[None],.95)
    for i in(0,1): M.flat(i,sum(sm(a-.03,a+.08,M.t)*(1-sm(b-.12,b,M.t)) for (q,a,b) in pin if q==i))
    M.feet(speed=.0001,pin=pin,hop=.07); M.grip[:]=.45; return M
# He has walked over to look at him, and says the rest of it standing.
def done():
    M=elder(T,-.30,[(.10,1,-.403,-1.153),(.75,0,-.45,-1.)],(-.80,.55,.9),.55); m={'master':M}; print(report(m,T)); return m
if __name__=='__main__': strip(OUT+'s604.png',done(),((2.4,.9,3.2),(-.4,.95,-1.),34),[0,.3,.6,.9,2,4],cell=(300,220),per=6)
