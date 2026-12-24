from bout import *; from phys import *; from view import strip
# in the story's own time: the end, six seconds on the screen, is 1.74 here, when he is highest. He leaves the ground at 1.12 and would be down at 2.22
P=np.pi; T=2.6
def done():
    N=Man(T,[(-2,0,Seg('49_04',[(-1.1,-.05),(0,.24),(1.05,1.21),(1.30,1.40),(1.55,1.50),(1.80,1.56),(3.0,1.60)],ref=.9,face='hip')),
       (1.70,.14,Seg('75_16',[(1.3,1.82),(1.6,1.92),(1.85,1.99),(2.05,2.04),(3.0,2.07)],ref=2.0,face='AR'))],P/2,(-3.9,0))
    R=Man(T,[(-2,0,Seg('14_03',[(-1.1,9.9),(3.0,11.6)],ref=.6,flip=True))],-P/2,(1.55,0))
    N.path([(-1.1,-6.6,0,.1),(-.4,-5.15,0,.06),(.3,-3.70,0,.02),(1.10,-2.05,0,0),(1.6,-.90,0,0),(2.22,.50,0,0),(3.0,1.2,0,0)])
    N.fly(1.12,2.22,N.hip[N.i(1.10),1],.92,1.45)
    R.hip[:,0]=cur([(-1.1,1.5),(.6,1.5),(1.2,1.62),(2.0,1.50),(3.0,1.5)],R.t); R.hip[:,2]=0
    # she sinks under him, the rear foot far back, and turns her face and guard up to him
    R.low(.14+.11*sm(.9,1.6,R.t),.10); R.lean([0,0,1],-.24*sm(1.1,1.6,R.t)); R.ward(.9*(1-sm(1.15,1.6,R.t)),1)
    # he leans back over the leg that comes first, and is long from the heel to the hand behind him
    N.lean([0,0,1],.16*bump(N.t,1.5,.3,.4,.3))
    N.look(R.fk()['head']); R.look(N.fk()['head'])
    f=dict(free=[(1.12,3.)],speed=1.7,high=.09,least=.05); N.feet(**f); R.feet(spread=(.10,.18))
    # arms: the wings of the cape at the top, then one fist drawn back
    o=N.fk(); top=bump(N.t,1.48,.26,.34,.16); 
    for i in(0,1):
        q='LR'[i]; z=-1 if i==0 else 1; N.arm(i,o['S'+q]+np.array([.05-.10*i,.18,.50*z]),o['S'+q]+np.array([-.15,-.1,.4*z]),top)
    # she raises both arms to meet what comes
    o=R.fk(); up=sm(1.25,1.70,R.t); 
    for i in(0,1):
        q='LR'[i]; z=1 if i==0 else -1; R.arm(i,o['neck']+np.array([-.36+.12*i,.26-.10*i,.07*z]),o['S'+q]+np.array([-.16,-.38,.10*z]),up)
    print('turned back by at most %.0f degrees'%np.degrees(coast(N,1.12,2.22))); fall(N,1.12,2.22,push=.09,ends=False); fall(N,1.12,2.22,push=.0001,ends=False); stand_=N.feet(**f); fall(N,1.12,2.22,push=.0001,ends=False)
    N.look(R.fk()['head'],.6); N.grip[:]=.9*top[:,None]; N.jumps=[(1.12,2.20)]; scuff(N,1.11,np.array([-70.,0,0]),after=-.03)
    men={'ninja':N,'rival':R}; print(report(men,T)); o=N.fk(); print('hip y',[(round(t,2),round(o['hips'][N.i(t),1],2)) for t in np.arange(0,2.2,.15)]); j=N.i(1.74); print('foot',o['AR'][j],o['AL'][j],'her neck',R.fk()['neck'][j])
    return men
if __name__=='__main__':
    men=done(); from check import tell; tell('614',men,1.75); strip(OUT+'s614.png',men,((3.3,.34,2.75),(-.2,1.75,0),44),[0,.2,.4,.6,.8,1.0,1.1,1.2,1.3,1.4,1.5,1.55,1.6,1.65,1.7,1.74],cell=(380,200),per=5)
