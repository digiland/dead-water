from bout import *
# He stands before the bell with his back to us, and his head follows the lanterns as they die.
P=np.pi; T=6.0
def done():
    N=Man(T,[(-2,0,Seg('90_06',[(-1.1,.15),(6.4,1.85)],ref=0.,face='hip'))],P,(.35,2.4))
    x=cur([(-1.1,-6),(.55,-15),(1.2,-12),(1.6,-9.5),(2.2,-6),(2.65,-2.4),(3.3,3),(3.75,9),(4.4,13),(4.8,17),(5.6,2),(6.4,0)],N.t); at=np.stack([x,2.4+0*x,-13+0*x],-1); N.look(at,.8); N.feet(speed=1.2)
    N.twist(.10*np.sin(N.t*.9)*.2); N.grip[:]=.15
    men={'ninja':N}; print(report(men,T)); return men
if __name__=='__main__':
    from view import strip
    strip(OUT+'s609.png',done(),((.4,1.3,6),(.4,1,2.4),30),[0,1,2,3,4,5],cell=(300,220))
