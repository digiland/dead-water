from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0
# She waits. Nothing of her moves but her breath and her eyes.
def done():
    R=Man(T,[(-2,0,Seg('90_06',[(-1.1,.15),(6.4,1.85)],ref=0.,face='hip'))],0.,(1.3,-5.2)); R.low(.09+.006*np.sin(R.t*1.9),.06); R.twist(np.full(R.n,.42)); f,l=axes(R); R.lean(l,-.05+.012*np.sin(R.t*1.9)); o=R.fk()
    for i in(0,1): z=1-2*i; q='LR'[i]; R.arm(i,o['S'+q]+f*(.14 if i==0 else -.02)+l*z*.075+np.array([0,-.50,0]),o['S'+q]-f*.2+l*z*.16+np.array([0,-.3,0]),.92)
    t=np.array([0.,1.5,8.])[None]; R.look(t,.95); R.flat(0,1.); R.flat(1,1.); R.feet(speed=1.2,spread=(.10,.18)); R.grip[:]=.35; m={'rival':R}; print(report(m,T)); return m
if __name__=='__main__': strip(OUT+'s610.png',done(),((1.6,1.4,-2.0),(1.3,1.1,-5.2),40),[0,2,5],cell=(300,300),per=3)
