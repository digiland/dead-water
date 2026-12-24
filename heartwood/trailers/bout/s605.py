from bout import *; from phys import *; from view import strip
P=np.pi; T=2.95+.6
# in the story's own time: slow from 1.0 to 3.9 on the screen; the kick lands at 4.4 there, 1.97 here, the foot is down at 5.0, 2.57 here; the shot ends at 3.57
HIT=1.97
def done():
    N=Man(T,[(-2,0,Seg('14_03',[(-1.1,9.9),(.5,10.4)],ref=0.)),(.62,.25,Seg('135_04',[(.3,2.45),(1.0,2.74),(1.45,2.86),(1.72,2.95),(HIT,3.11),(2.12,3.18),(2.57,3.50),(3.2,3.75),(4.2,3.9)],ref=HIT,face='AR'))],P/2,(-.9,0))
    N.hip[:,0]=cur([(-1.1,-1.25),(.4,-1.15),(1.3,-.95),(HIT,-.80),(2.6,-.95),(4.2,-1.0)],N.t); N.hip[:,2]=0; k=bump(N.t,HIT,.7,.45); N.low(.10-.07*k+.05*bump(N.t,.8,.4,.4),.10); N.flat(0,k); N.lean([0,0,1],.34*k); N.look(np.array([0,1.3,0])); N.ward(.8*(1-k),0); N.feet(spread=(.05,.10))
    o=N.fk(); v=np.linalg.norm(gauss1(o['AR'],1.)[N.i(HIT)-1]-gauss1(o['AR'],1.)[N.i(HIT)-4])*20; N.leg(1,np.array([-.18,1.36,.0]),bump(N.t,HIT,.16,.12,.02)); b=dict(t=HIT,limb='AR',p=np.array([-.13,1.36,0]),d=np.array([1.,0,0]),J=8*v,v=v,m=8.); shake(N,b,1,back=True); recoil(N,b,.2)
    o=N.fk()
    for i in(0,1):
        q='LR'[i]; z=-1 if i==0 else 1; N.arm(i,o['S'+q]+(np.array([.26,-.02,-.10]) if i==0 else np.array([-.32,-.12,.26])),o['S'+q]+np.array([0,-.35,.2*z]),.9*k)
    N.blows=[b]; scuff(N,HIT+.02,np.array([-40.,0,0]),0); scuff(N,2.57,np.array([50.,0,0]),1,.03); scuff(N,1.0,np.array([-35.,0,10.]),0); N.grip[:]=.1; m={'ninja':N}; print('kick',round(v,1),'m/s',report(m,T)); return m
if __name__=='__main__': strip(OUT+'s605.png',done(),((1.2,.6,4.4),(-.4,1.05,0),32),[0,.4,.7,.9,1.0,1.15,1.3,1.45,1.6,1.7,1.8,1.9,1.97,2.05,2.2,2.4,2.57,3.0],cell=(300,200),per=6)
