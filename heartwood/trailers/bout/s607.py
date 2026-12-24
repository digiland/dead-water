from bout import *; from view import strip
# He winds the strip round his left wrist and hand: three turns, each pulled tight when it is heard, then the last pull with the end.
P=np.pi; T=5.0; TURN=[.30,1.35,2.40,3.45]
def done():
    N=Man(T,[(-2,0,Seg('90_06',[(-1.1,.15),(5.4,1.6)],ref=0.,face='hip'))],0.,(0,0)); N.low(.05,.06); N.lean([1,0,0],.10+.008*np.sin(N.t*1.7)); o=N.fk(); c=o['neck']
    tight=sum(bump(N.t,t+.62,.22,.30) for t in TURN)
    # the left forearm stands up before him, the fist at the height of his heart, and gives a little when it is pulled
    WL=c+np.stack([.075-.022*tight,-.215-.006*tight,.335+0*tight],-1); N.arm(0,WL,o['SL']+np.array([.16,-.42,.12]),1.); o=N.fk(); W=o['WL']; ax=nz(o['WL']-o['EL'])
    a=np.zeros(N.n)
    for k,t in enumerate(TURN): a+=2*P*sm(t,t+.62,N.t)
    up=np.array([0,1.,0]); u=nz(up-ax*(ax@up)[:,None]); v=np.cross(ax,u); r=.105+.15*tight; ang=a+2.2; at=W-ax*.035+(u*np.cos(ang)[:,None]+v*np.sin(ang)[:,None])*(r*np.where(np.sin(ang)>0,1.,1.))[:,None]
    at=at+np.stack([-.045+0*r,-.01+.0*r,-.01+0*r],-1)
    N.arm(1,at,o['SR']+np.array([-.26,-.34,.06]),1.); N.look(np.array([.06,1.17,.36])[None],.9); N.feet(speed=1.2); N.grip[:,0]=.75-.5*sm(3.4,4.2,N.t); N.grip[:,1]=.12; N.wind=a; m={'ninja':N}; print(report(m,T)); return m
if __name__=='__main__': strip(OUT+'s607.png',done(),((.5,1.5,1.5),(0,1.2,.2),40),[0,.3,.45,.6,.75,.92,1.1,1.35,1.5,1.66,1.8,2,3,4.,4.5],cell=(300,220),per=5)
