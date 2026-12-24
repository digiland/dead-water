from bout import *; from view import strip
# Only his eyes: the head comes up out of the dark, and stays.
P=np.pi; T=5.0
def done():
    N=Man(T,[(-2,0,Seg('90_06',[(-1.1,.15),(5.4,1.6)],ref=0.,face='hip'))],0.,(0,0)); u=sm(.35,1.75,N.t); at=np.stack([.9-.72*u+.02*np.sin(N.t*.8),.55+1.0*u,1.6+0*u],-1); b=np.sin((N.t-.5)*2*P/4.1)
    N.lean([1,0,0],-.010*b); N.look(at,.95); N.feet(speed=1.2); N.grip[:]=.2; m={'ninja':N}; print(report(m,T)); return m
if __name__=='__main__': strip(OUT+'s601.png',done(),((.5,1.5,2.0),(0,1.3,0),36),[0,1,2,4],cell=(300,220),per=4)
