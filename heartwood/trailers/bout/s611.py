from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0
# Round each other, a step at a time, each foot down when it is heard.
def done():
    def one(way,a0,first,flip,off):
        m=Man(T,[(-2,0,Seg('14_03',[(-1.1,9.9),(6.4,11.5)],ref=1.,flip=flip))],way,(0,0)); g=cur([(-1.1,-.15),(.3,0),(5.7,.95),(6.4,1.02)],m.t); r=1.42-.05*m.t; an=a0+g; m.hip[:,0]=np.sin(an)*r; m.hip[:,2]=np.cos(an)*r; m.spin(g); m.ways=way+g; m.hip[:,1]+=.012*np.cos((m.t-first)*2*P/.86); m.low(.15,.16); return m
    N=one(P/2,-P/2,.3,False,0); R=one(-P/2,P/2,.7,True,0)
    for m,o in((N,R),(R,N)): m.look(o.fk()['head'],.95)
    for m,first,lead in((N,.3,0),(R,.7,1)):
        m.ward(np.full(m.n,.9),lead); when=[(first+.86*k,(k+(0 if m is N else 1))%2) for k in range(-1,8)]; off=[(.26,.13),(-.24,-.13)] if lead==0 else [(-.24,.13),(.26,-.13)]; pin=m.walk([w for w in when if w[0]>-.8],off,dur=.34); m.feet(speed=.0001,pin=pin,hop=.05); m.grip[:]=.25
    men={'ninja':N,'rival':R}; print(report(men,T)); return men
if __name__=='__main__': strip(OUT+'s611.png',done(),((1.6,1.0,5.2),(0,1.,0),32),list(np.arange(0,6,.34)),cell=(300,200),per=6)
