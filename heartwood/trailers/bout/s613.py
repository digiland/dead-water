from bout import *; from phys import *; from view import strip
P=np.pi; T=6.0
def sole(m,i,w,high,steps,way=None):
    """foot `i` flat on the ground by `w`, heel and all; the ball of it stays where it is. `high`: ankle over the ground; `steps`: from, to, how high, when it is lifted; `way`: where it points"""
    w=np.broadcast_to(np.asarray(w,float),(m.n,)); q='LR'[i]; B=m.fk()['B'+q].copy(); A=m.fk()['A'+q].copy(); up=sum(h*np.sin(np.pi*np.clip((m.t-a)/(b-a),0,1)) for a,b,h in steps); C=A.copy(); C[:,1]=high+up
    for _ in range(4):
        m.leg(i,A*(1-w)[:,None]+C*w[:,None],w); m.flat(i,w); way is None or point(m,i,w,way); o=m.fk(); C[:,0]+=B[:,0]-o['B'+q][:,0]; C[:,2]+=B[:,2]-o['B'+q][:,2]
    o=m.fk(); print('foot',q,'ball off by',round(float(np.abs((o['B'+q]-B)[w>.95][:,[0,2]]).max()),3),'ankle',round(float((o['A'+q][:,1]-up)[w>.95].max()),3))
def point(m,i,w,way):
    for j in(11+8*i,12+8*i): m.R[:,j]=tmix(m.R[:,j],ry(np.broadcast_to(np.asarray(way,float),(m.n,))),w)
def done():
    N=Man(T,[(-2,0,Seg('14_03',[(-1.1,9.9),(.3,10.9)],ref=0.)),
      (.42,.12,Seg('135_07',[(.2,.42),(.5,.60),(.93,.77),(1.06,.88),(1.15,.965),(1.35,.985),(2.1,.99),(2.9,.985),(3.22,1.02)],ref=1.15,face='AR')),
      (3.26,.10,Seg('76_11',[(3.0,1.45),(3.40,1.70),(4.1,2.45),(4.7,2.95),(5.4,3.45),(6.4,3.7)],ref=3.8,face='chest'))],P/2,(-.95,0))
    R=Man(T,[(-2,0,Seg('14_03',[(-1.1,9.95),(1.1,11.1)],ref=.6,flip=True)),
      (1.0,.25,Seg('14_03',[(.8,10.96),(1.4,11.06),(2.2,11.0),(3.4,11.08)],ref=1.0,flip=True)),
      (2.72,.12,Seg('13_17',[(2.5,2.85),(2.85,3.0),(3.20,3.25),(3.4,3.27),(3.8,3.33),(4.2,3.35)],ref=3.2,face='FR')),
      (4.1,.45,Seg('14_03',[(3.7,10.0),(6.4,11.2)],ref=5.2,flip=True))],-P/2,(.55,0))
    # she keeps her ground, he comes to her; after the blow he goes where it sends him
    nx=cur([(-1.1,-1.45),(.3,-1.10),(.8,-.84),(1.15,-.66),(1.60,-.53),(1.80,-.53),(1.98,-.60),(2.12,-.58),(2.4,-.56),(2.8,-.58),(3.2,-.60)],N.t)
    # thrown at 2.6 m/s, he loses it over the three steps he takes
    q=np.maximum(N.t-3.2,0); nx=nx-2.15*(1-np.exp(-q/.82))+.10*sm(5.0,5.9,N.t)
    # his weight sends her back a step; there she stands, and holds
    rx=cur([(-1.1,.60),(1.0,.55),(1.15,.55),(1.6,.61),(1.95,.60),(2.12,.57),(2.4,.58),(2.72,.56),(2.98,.50),(3.2,.20),(3.36,.10),(3.9,.12),(4.9,.24),(6.4,.28)],R.t)
    N.hip[:,0]=nx; N.hip[:,2]=cur([(-1.1,.05),(1.1,.0),(3.2,0),(4.4,.12),(6.4,.10)],N.t); R.hip[:,0]=rx; R.hip[:,2]=0
    hold=sm(1.0,1.2,N.t)*(1-sm(3.00,3.22,N.t)); pull=sm(1.15,1.65,N.t)
    # caught, he sits back against the pull, the knee under him bent; thrown, the chest goes first and he fights for his balance
    hop=bump(N.t,2.02,.14,.14); N.low(.07+.11*hold*pull-.075*hop+.05*sm(4.7,5.4,N.t)+.09*bump(N.t,3.7,.4,.9),0); # (her knees stay soft; when he has gone she comes up out of it, slowly)
    R.low(.05+.085*bump(R.t,.95,.45,.45,.1)-.04*bump(R.t,3.30,.40,.8)-.05*sm(3.9,5.3,R.t)+.006*np.sin(R.t*2.1)*sm(4.6,5.2,R.t),.14)
    N.lean([0,0,1],.30*hold*pull+.05*np.sin(N.t*7)*bump(N.t,2.0,.5,.6)+.36*bump(N.t,3.62,.38,.55)+.16*bump(N.t,4.25,.40,.5)-.14*bump(N.t,4.95,.45,.7)); R.lean([0,0,1],-.14*hold*pull*(1-sm(2.5,2.8,R.t))-.17*bump(R.t,3.22,.22,.55)+.05*bump(R.t,1.99,.14,.2))
    for m,o in((N,R),(R,N)): m.look(o.fk()['head'])
    R.ward(.9*(1-sm(.80,1.05,R.t)*(1-sm(3.95,5.40,R.t))),1)
    k1=blow(N,R,1.15,'AR'); shove(R,k1,62.,N)
    N.feet(free=[(.55,3.35)],hop=.06,pin={(0,.62,1.94):(-.61,-.05),(0,2.10,3.26):(-.54,-.05),(1,3.44,3.86):(-1.42,.16),(0,3.78,4.26):(-1.98,-.10),(1,4.20,4.90):(-2.44,.24),(0,4.66,6.4):(-2.42,-.12),(1,5.22,6.4):(-2.70,.18)}); R.feet(spread=(.10,.16),pin={(1,-1.1,1.20):(.90,-.25),(1,1.46,2.88):(1.03,-.27),(0,-1.1,1.42):(.32,.27),(0,1.72,2.74):(.46,.27),(0,3.04,6.4):(.02,.27),(1,3.30,4.30):(.66,-.27),(1,4.68,6.4):(.56,-.25)}); sole(R,0,1.,.094,[(1.42,1.72,.035),(2.74,3.04,.05)]); sole(R,1,1.,.090,[(1.20,1.46,.035),(2.88,3.30,.05),(4.30,4.68,.04)])
    # the kick lands in her hands at her chest; she draws it down to her ribs and locks it there until she lets it go
    held=sm(1.06,1.16,N.t)*(1-sm(3.26,3.46,N.t)); r=R.fk()
    f=sm(1.15,1.65,N.t); C=r['chest']*(1-f)[:,None]+(r['chest']*.35+r['belly']*.65)*f[:,None]+np.stack([-.42+.10*f,.12-.04*f,.12-.04*f],-1)+np.stack([0*f,.03*np.sin(N.t*5.),.02*np.sin(N.t*7.3)],-1)*bump(N.t,2.,.5,.6)[:,None]
    # her elbows give under the blow, and come back; he hops once, and tugs at it
    C=C+np.array([1.,-.12,0])*(.10*bump(N.t,1.29,.14,.32)-.055*bump(N.t,1.99,.13,.20)+.02*bump(N.t,2.22,.12,.2))[:,None]
    # she casts it off, down and away from her
    z=sm(2.82,3.22,N.t)[:,None]; C=C*(1-z)+(N.fk()['hips']+np.array([.30,-.64,.34]))*z+np.array([0,0,.16])*np.sin(np.pi*z)
    # the knee comes up first, the shin folded under it; then the foot goes out from there
    ch=N.fk()['hips']+np.array([.22,-.30,.13]); s=sm(.985,1.15,N.t)[:,None]; N.leg(1,ch*(1-s)+C*s,np.maximum(held,sm(.66,.88,N.t)*(N.t<1.2)))
    # then she turns the foot over, and his leg and hips have to follow
    roll=.62*sm(1.95,2.60,N.t)*(1-sm(2.82,3.20,N.t)); o=N.fk(); ax=nz(o['AR']-o['HR'])[N.i(1.9)]
    N.turn([17,18,19,20],ax,roll); N.lean([1,0,0],.34*roll+.04*np.sin(N.t*9)*bump(N.t,1.75,.3,.6))
    # the ankle bends no further than an ankle does
    o=N.fk(); y=nz(o['KR']-o['AR']); z0=N.R[:,19][:,:,2]; x0=N.R[:,19][:,:,0]; c=(z0*y).sum(-1); c1=np.minimum(c,.22); p=nz(z0-y*c[:,None]); z1=y*c1[:,None]+p*np.sqrt(1-c1**2)[:,None]; x1=nz(x0-z1*(x0*z1).sum(-1)[:,None]); F=np.stack([x1,np.cross(z1,x1),z1],-1); w=sm(.95,1.12,N.t)*(1-sm(3.1,3.35,N.t)); N.R[:,19]=tmix(N.R[:,19],F,w); N.R[:,20]=tmix(N.R[:,20],F,w)
    # he stands on one leg and keeps his balance with his arms, held away from him
    o=N.fk(); w=sm(1.10,1.60,N.t)*(1-sm(3.02,3.20,N.t)); sway=.035*np.sin(N.t*6.2); tip=roll/.62
    N.arm(0,o['SL']+np.stack([.10+0*w,-.02+sway+.16*tip,-.46+0*w],-1),o['SL']+np.array([-.10,-.25,-.25]),w)
    N.arm(1,o['SR']+np.stack([-.12+.05*tip,-.16-sway-.10*tip,.42+0*w],-1),o['SR']+np.array([-.25,-.22,.20]),w); N.grip[:,0]=N.grip[:,1]=.25*w
    o=N.fk(); a=o['AR']; k=nz(a-o['KR'])
    # near hand laid round the heel, far hand over the top of the shin
    for i,W,pole in((0,a+k*.05+np.array([.03,.03,.095]),r['SL']+np.array([.10,-.36,.16])),(1,a-k*.09+np.array([.05,.085,-.045]),r['SR']+np.array([.05,-.30,-.22]))):
        g=sm(.80,1.12,R.t)*(1-(sm(2.90,3.10,R.t) if i==0 else sm(2.72,2.90,R.t))); R.arm(i,W,pole,g); R.grip[:,i]=.55*g
    # her open hand meets his chest at the blow
    oN=N.fk(); oR=R.fk(); hit=bump(R.t,3.20,.20,.30,.08); tgt=oN['chest']+np.array([.20,.02,.0]); R.arm(1,tgt,oR['ER'],hit); R.grip[:,1]=np.maximum(R.grip[:,1],1.6*bump(R.t,3.1,.3,.6))
    # his arms fly out, then come back up into his guard
    o=N.fk(); out=bump(N.t,3.55,.32,1.75,.12); up=sm(4.45,5.5,N.t)
    for i in(0,1):
        q='LR'[i]; z=-1 if i==0 else 1; N.arm(i,o['S'+q]+np.array([.30,.16,.34*z]),o['S'+q]+np.array([-.1,.0,.4*z]),out*(N.t>3.2))
        o2=N.fk(); N.arm(i,o2['S'+q]+np.array([.36-.12*i,-.10+.06*i,-.10*z]),o2['S'+q]+np.array([.05,-.4,.12*z]),up)
    N.grip[:,0]=N.grip[:,1]=np.maximum(N.grip[:,0],1.1*bump(N.t,3.8,.5,1.2))
    k2=dict(t=3.2,limb='FR',p=oN['chest'][N.i(3.2)]+np.array([.10,.03,.02]),d=np.array([-.98,.18,0]),J=68*2.4,v=5.,m=27.)
    watch(R,k1,N); shake(R,k1,1,(0,1),gain=.8); shake(N,k1,1,back=True); shake(N,k2,1,(),gain=1.); shake(R,k2,1,back=True,gain=.7); k1['p']=N.fk()['AR'][N.i(1.15)]
    print('through: %.1f cm left'%(100*apart(N,R,18,share=.8))); N.blows=[k1,k2]; scuff(R,1.16,k1['d']*[1,0,1]*50.); [scuff(N,t,np.array([-30.,0,0]),after=.03) for t in(3.44,3.78,4.20,4.66)]
    # the foot he stands on lies flat, heel and all, and points the way the knee goes
    sole(N,0,sm(.66,.80,N.t)*(1-sm(3.10,3.26,N.t)),.097,[(1.94,2.10,.05)],2.0+.36*sm(.95,1.18,N.t))
    men={'ninja':N,'rival':R}; print(report(men,T)); oN,oR=N.fk(),R.fk()
    for t in(1.15,1.6,2.0,2.4,2.7): j=N.i(t); print(t,'ankle to wrists',[round(float(np.linalg.norm(oN['AR'][j]-oR['W'+k][j])),3) for k in 'LR'])
    j=N.i(3.2); print('palm to chest',np.linalg.norm(oR['FR'][j]-oN['chest'][j]).round(3),oN['chest'][j],oR['FR'][j])
    return men
if __name__=='__main__':
    men=done(); from check import tell; tell('613',men,T); strip(OUT+'s613.png',men,((1.6,.75,4.6),(-.25,1.0,0),30),[0,.4,.7,.95,1.15,1.5,2.0,2.4,3.0,3.3,3.45,3.6,3.75,3.9,4.2,4.5,4.8,5.1,5.4,5.8],cell=(380,200),per=5)
