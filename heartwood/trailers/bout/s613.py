from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0
def done():
    N=Man(T,[(-2,0,Seg('14_03',[(-1.1,9.9),(.3,10.9)],ref=0.)),
      (.42,.12,Seg('135_07',[(.2,.42),(.5,.60),(.93,.77),(1.06,.88),(1.15,.965),(1.35,.985),(2.3,.99),(3.3,.985),(3.62,1.02)],ref=1.15,face='AR')),
      (3.66,.10,Seg('76_11',[(3.4,1.45),(3.80,1.70),(4.5,2.45),(5.0,2.95),(5.6,3.45),(6.4,3.7)],ref=4.2,face='chest'))],P/2,(-.95,0))
    R=Man(T,[(-2,0,Seg('14_03',[(-1.1,9.95),(1.1,11.1)],ref=.6,flip=True)),
      (1.0,.25,Seg('14_03',[(.8,10.96),(1.4,11.06),(2.2,11.0),(3.4,11.08)],ref=1.0,flip=True)),
      (3.12,.12,Seg('13_17',[(2.9,2.85),(3.25,3.0),(3.60,3.25),(3.8,3.27),(4.2,3.33),(4.4,3.35)],ref=3.6,face='FR')),
      (4.5,.35,Seg('14_03',[(4.0,10.0),(6.4,11.2)],ref=5.2,flip=True))],-P/2,(.55,0))
    # she keeps her ground, he comes to her; after the blow he goes where it sends him
    nx=cur([(-1.1,-1.45),(.3,-1.10),(.8,-.84),(1.15,-.66),(1.65,-.52),(2.15,-.52),(2.7,-.56),(3.2,-.58),(3.6,-.60)],N.t)
    # thrown at 2.0 m/s, he loses it over the steps he takes
    q=np.maximum(N.t-3.6,0); nx=nx-2.0*(1-np.exp(-q/1.0))*(1-.04*sm(5.2,6.2,N.t))
    # his weight sends her back a step; there she stands, and holds
    rx=cur([(-1.1,.60),(1.0,.55),(1.15,.55),(1.6,.60),(2.15,.60),(2.7,.57),(3.1,.52),(3.45,.42),(3.7,.24),(4.4,.22),(5.1,.32),(6.4,.36)],R.t)
    N.hip[:,0]=nx; N.hip[:,2]=cur([(-1.1,.05),(1.1,.0),(3.6,0),(4.6,.12),(6.4,.10)],N.t); R.hip[:,0]=rx; R.hip[:,2]=0
    hold=sm(1.0,1.2,N.t)*(1-sm(3.40,3.62,N.t)); pull=sm(1.15,1.65,N.t)
    # caught, he sits back against the pull, the knee under him bent; thrown, the chest goes first and he fights for his balance
    N.low(.05+.10*hold*pull+.05*sm(5.0,5.7,N.t)+.09*bump(N.t,4.2,.5,.9),0); # (her knees stay soft; when he has gone she comes up out of it, slowly)
    R.low(.05-.05*bump(R.t,3.70,.40,.8)-.05*sm(4.3,5.6,R.t)+.006*np.sin(R.t*2.1)*sm(4.6,5.2,R.t),.14)
    N.lean([0,0,1],.30*hold*pull+.05*np.sin(N.t*7)*bump(N.t,2.0,.5,.6)+.34*bump(N.t,4.05,.40,.6)+.20*bump(N.t,4.75,.45,.6)); R.lean([0,0,1],-.14*hold*pull*(1-sm(2.9,3.2,R.t)))
    for m,o in((N,R),(R,N)): m.look(o.fk()['head'])
    R.ward(.9*(1-sm(.80,1.05,R.t)*(1-sm(4.35,5.75,R.t))),1); N.flat(0,hold)
    k1=blow(N,R,1.15,'AR'); shove(R,k1,62.,N)
    N.feet(free=[(.55,3.95)],pin={(0,.62,3.70):(-.78,-.05)}); R.feet(spread=(.10,.16),pin={(1,-1.1,1.20):(.90,-.25),(1,1.46,3.28):(1.03,-.27),(0,-1.1,1.42):(.32,.27),(0,1.72,3.10):(.46,.27),(0,3.40,6.4):(.12,.27),(1,3.62,4.62):(.78,-.27),(1,4.98,6.4):(.66,-.25)}); R.flat(1,sm(.0,.2,R.t))
    # the kick lands in her hands at her chest; she draws it down to her ribs and locks it there until she lets it go
    held=sm(1.06,1.16,N.t)*(1-sm(3.66,3.86,N.t)); r=R.fk()
    f=sm(1.15,1.65,N.t); C=r['chest']*(1-f)[:,None]+(r['chest']*.35+r['belly']*.65)*f[:,None]+np.stack([-.42+.10*f,.12-.04*f,.12-.04*f],-1)+np.stack([0*f,.03*np.sin(N.t*5.),.02*np.sin(N.t*7.3)],-1)*bump(N.t,2.,.5,.6)[:,None]
    # she casts it off, down and away from her
    z=sm(3.22,3.62,N.t)[:,None]; C=C*(1-z)+(N.fk()['hips']+np.array([.30,-.64,.34]))*z+np.array([0,0,.16])*np.sin(np.pi*z)
    N.leg(1,C,held)
    # then she turns the foot over, and his leg and hips have to follow
    roll=.62*sm(2.15,2.95,N.t)*(1-sm(3.22,3.60,N.t)); o=N.fk(); ax=nz(o['AR']-o['HR'])[N.i(2.1)]
    N.turn([17,18,19,20],ax,roll); N.lean([1,0,0],.34*roll+.04*np.sin(N.t*9)*bump(N.t,1.75,.3,.6))
    # the ankle bends no further than an ankle does
    o=N.fk(); y=nz(o['KR']-o['AR']); z0=N.R[:,19][:,:,2]; x0=N.R[:,19][:,:,0]; c=(z0*y).sum(-1); c1=np.minimum(c,.22); p=nz(z0-y*c[:,None]); z1=y*c1[:,None]+p*np.sqrt(1-c1**2)[:,None]; x1=nz(x0-z1*(x0*z1).sum(-1)[:,None]); F=np.stack([x1,np.cross(z1,x1),z1],-1); w=sm(.95,1.12,N.t)*(1-sm(3.5,3.75,N.t)); N.R[:,19]=tmix(N.R[:,19],F,w); N.R[:,20]=tmix(N.R[:,20],F,w)
    # he stands on one leg and keeps his balance with his arms, held away from him
    o=N.fk(); w=sm(1.10,1.60,N.t)*(1-sm(3.42,3.60,N.t)); sway=.035*np.sin(N.t*6.2); tip=roll/.62
    N.arm(0,o['SL']+np.stack([.10+0*w,-.02+sway+.16*tip,-.46+0*w],-1),o['SL']+np.array([-.10,-.25,-.25]),w)
    N.arm(1,o['SR']+np.stack([-.12+.05*tip,-.16-sway-.10*tip,.42+0*w],-1),o['SR']+np.array([-.25,-.22,.20]),w); N.grip[:,0]=N.grip[:,1]=.25*w
    o=N.fk(); a=o['AR']; k=nz(a-o['KR'])
    # near hand laid round the heel, far hand over the top of the shin
    for i,W,pole in((0,a+k*.05+np.array([.03,.03,.095]),r['SL']+np.array([.10,-.36,.16])),(1,a-k*.09+np.array([.05,.085,-.045]),r['SR']+np.array([.05,-.30,-.22]))):
        g=sm(.80,1.12,R.t)*(1-(sm(3.30,3.50,R.t) if i==0 else sm(3.12,3.30,R.t))); R.arm(i,W,pole,g); R.grip[:,i]=.55*g
    # her open hand meets his chest at the blow
    oN=N.fk(); oR=R.fk(); hit=bump(R.t,3.60,.20,.25,.05); tgt=oN['chest']+np.array([.20,.02,.0]); R.arm(1,tgt,oR['ER'],hit); R.grip[:,1]=np.maximum(R.grip[:,1],1.6*bump(R.t,3.5,.3,.6))
    # his arms fly out, then come back up into his guard
    o=N.fk(); out=bump(N.t,3.92,.32,.55,.05); up=sm(5.1,5.8,N.t)
    for i in(0,1):
        q='LR'[i]; z=-1 if i==0 else 1; N.arm(i,o['S'+q]+np.array([.30,.16,.34*z]),o['S'+q]+np.array([-.1,.0,.4*z]),out*(N.t>3.6))
        o2=N.fk(); N.arm(i,o2['S'+q]+np.array([.36-.12*i,-.10+.06*i,-.10*z]),o2['S'+q]+np.array([.05,-.4,.12*z]),up)
    N.grip[:,0]=N.grip[:,1]=np.maximum(N.grip[:,0],1.1*bump(N.t,4.2,.5,1.2))
    k2=dict(t=3.6,limb='FR',p=oN['chest'][N.i(3.6)]+np.array([.10,.03,.02]),d=np.array([-.98,.18,0]),J=68*2.0,v=5.,m=27.)
    watch(R,k1,N); shake(R,k1,1,(0,1),gain=.8); shake(N,k1,1,back=True); shake(N,k2,1,(),gain=1.); shake(R,k2,1,back=True,gain=.7); k1['p']=N.fk()['AR'][N.i(1.15)]
    print('through: %.1f cm left'%(100*apart(N,R,18,share=.8))); N.blows=[k1,k2]; scuff(R,1.16,k1['d']*[1,0,1]*50.); [scuff(N,t,np.array([-30.,0,0]),after=.03) for t in(3.62,4.02,4.46)]
    men={'ninja':N,'rival':R}; print(report(men,T)); oN,oR=N.fk(),R.fk()
    for t in(1.15,1.6,2.0,2.4,3.0): j=N.i(t); print(t,'ankle to wrists',[round(float(np.linalg.norm(oN['AR'][j]-oR['W'+k][j])),3) for k in 'LR'])
    j=N.i(3.6); print('palm to chest',np.linalg.norm(oR['FR'][j]-oN['chest'][j]).round(3),oN['chest'][j],oR['FR'][j])
    return men
if __name__=='__main__':
    men=done(); from check import tell; tell('613',men,T); strip(OUT+'s613.png',men,((1.6,.75,4.6),(-.25,1.0,0),30),[0,.4,.7,.95,1.15,1.5,2.0,2.4,3.0,3.3,3.45,3.6,3.75,3.9,4.2,4.5,4.8,5.1,5.4,5.8],cell=(380,200),per=5)
