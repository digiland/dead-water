from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0
# Both spent. What holds them up is that the other still stands. She will not show it: upright, fists where they belong.
def done():
    def one(way,x,flip,ph,lead,up=0.):
        m=Man(T,[(-2,0,Seg('14_03',[(-1.1,9.9),(6.4,11.1)],ref=1.,flip=flip))],way,(x,0)); m.hip[:,0]=x+.02*np.sin(m.t*.9+ph); b=np.sin((m.t-.2)*2*P/2.36+ph); m.low(.13-.07*up+.010*b*(1-.4*up),.20); f,l=axes(m); m.lean(l,(.05*b+.03*np.sin(m.t*1.3))*(1-.6*up)+.05*up*(1-2*(way>0))); m.ward(np.full(m.n,.75+.15*up),lead,high=-.16+.12*up,reach=.36+.03*up); m.feet(speed=1.0,spread=(.08,.16)); m.grip[:]=.35*(1-up); return m
    N=one(P/2,-1.35,False,0.,0); R=one(-P/2,1.35,True,1.2,1,1.)
    for m,o in((N,R),(R,N)): m.look(o.fk()['head'],.95)
    men={'ninja':N,'rival':R}; print(report(men,T)); return men
if __name__=='__main__': strip(OUT+'s616.png',done(),((.3,1.2,5.2),(0,1.,0),32),[0,1,2,3,4,5],cell=(300,200),per=6)
