from bout import *; from phys import *; from view import strip
# story time: -.36 at the start, .14 after five seconds, .44 at the end, when the picture is cut. Both are up for as long as a leap that high lasts: 1.05 s
P=np.pi; T=1.3
def done():
    N=Man(T,[(-2,0,Seg('49_05',[(-1.1,-.45),(-.45,.18),(-.27,.36),(-.09,.50),(.11,.60),(1.3,.70)],ref=-.2,face='hip')),
       (.13,.14,Seg('75_16',[(-.2,1.78),(.07,1.90),(.37,1.99),(.51,2.05),(1.8,2.07)],ref=.47,face='AR'))],P/2,(-2.6,.0))
    R=Man(T,[(-2,0,Seg('49_04',[(-1.1,.45),(-.45,1.10),(-.26,1.27),(-.09,1.42),(.14,1.54),(.37,1.62),(1.8,1.66)],ref=-.2,face='hip')),
       (.27,.16,Seg('14_02',[(-.2,5.0),(.21,5.36),(.47,5.66),(1.8,5.70)],ref=.47,face='FR'))],-P/2,(2.6,0))
    N.path([(-1.1,-4.6,0,-.05),(-.3,-2.35,0,-.05),(.44,-.72,0,-.05),(1.0,.45,0,0)]); R.path([(-1.1,4.6,0,.05),(-.3,2.35,0,.05),(.44,.49,0,.05),(1.0,-.75,0,0)])
    N.fly(-.28,.77,N.hip[N.i(-.28),1],1.35,1.36); R.fly(-.24,.76,R.hip[R.i(-.24),1],1.35,1.22)
    N.feet(free=[(-.28,3.)],speed=1.7,high=.09,least=.05); R.feet(free=[(-.24,3.)],speed=1.7,high=.09,least=.05)
    k=sm(.08,.40,N.t); up_=np.array([0,1.,0])
    # He is one line from the heel that comes first to the hand behind him: the chest laid back and turned side on, the other leg folded under.
    N.lean([0,0,1],.80*k-.10*bump(N.t,-.09,.2,.2)); N.twist(-.35*k); o=N.fk(); h=o['hips']
    N.leg(1,h+np.array([.90,.26,.02]),k,o['HR']+np.array([.45,.12,.10])); N.leg(0,h+np.array([-.24,-.50,-.10]),k,o['HL']+np.array([.36,-.36,-.10])); 
    # toes drawn back, the edge of the foot leading
    for j in(19,20): N.R[:,j]=axr([0,0,1.],.35*k+0*N.t)@N.R[:,j]
    o=N.fk(); top=bump(N.t,-.03,.22,.22,.06)
    for i in(0,1):
        q='LR'[i]; z=-1 if i==0 else 1; N.arm(i,o['S'+q]+np.array([.08-.16*i,.16,.46*z]),o['S'+q]+np.array([-.15,-.1,.4*z]),top)
    o=N.fk(); N.arm(0,o['SL']+np.array([-.40,.24,-.16]),o['SL']+np.array([-.2,-.05,-.3]),k); N.arm(1,o['SR']+np.array([.36,.04,.08]),o['SR']+np.array([.15,-.35,.2]),k)
    # She is wound the other way: near arm out across his shin, far fist drawn back behind the ear, front knee up, rear leg long behind.
    g=sm(-.03,.36,R.t); R.lean([0,0,1],.10*g); R.twist(-1.05*g); o=R.fk(); h=o['hips']
    R.leg(1,h+np.array([.02,-.40,-.14]),g,o['HR']+np.array([-.50,.22,-.10])); R.leg(0,h+np.array([.52,-.50,.12]),g,o['HL']+np.array([.02,-.50,.10]))
    foot=N.fk()['AR']; o=R.fk(); near=o['neck']+np.array([-.36,.02,.14]); over=foot+np.array([-.07,.17,.06]); far=np.linalg.norm(over-o['SL'],axis=1); z=sm(.80,.55,far); z=1-sm(.52,.80,far)
    R.arm(0,near*(1-z)[:,None]+over*z[:,None],o['SL']+np.array([-.12,-.05,.40]),g); R.arm(1,o['neck']+np.array([.26,.06,-.30]),o['SR']+np.array([.45,.10,-.05]),g)
    R.grip[:,0]=1.2*g
    print('turned back by at most %.0f and %.0f degrees'%tuple(np.degrees([coast(N,-.28,.46),coast(R,-.24,.46)])))
    ff=dict(free=[(-.28,3.)],speed=1.7,high=.09,least=.05)
    for r in range(3):
        for m,a_,b_ in((N,-.28,.77),(R,-.24,.76)): fall(m,a_,b_,push=.09 if r==0 else .0001,ends=False)
        if r==0: N.feet(**ff); R.feet(**dict(ff,free=[(-.24,3.)]))
    scuff(N,-.29,np.array([-75.,0,0]),after=-.02); scuff(R,-.25,np.array([75.,0,0]),after=-.02); N.jumps=[(-.28,.6)]; R.jumps=[(-.24,.6)]
    for m,q in((N,R),(R,N)): m.look(q.fk()['head'],.95)
    men={'ninja':N,'rival':R}; print(report(men,T)); o=N.fk(); r=R.fk(); j=N.i(.44); print('foot to forearm',np.linalg.norm(seg_near(o['KR'],o['BR'],r['EL'],r['WL'])[0]-seg_near(o['KR'],o['BR'],r['EL'],r['WL'])[1],axis=1)[j].round(3),'foot',o['AR'][j].round(2),'her fist',r['FR'][j].round(2),'her neck',r['neck'][j].round(2),'his neck',o['neck'][j].round(2)); print([(round(t,2),round(o['hips'][N.i(t),1],2),round(r['hips'][N.i(t),1],2)) for t in np.arange(-.3,.5,.1)])
    return men
if __name__=='__main__':
    men=done(); from check import tell; tell('618',men,.45); strip(OUT+'s618.png',men,(lambda t:((.3,.25,5.),(0,.15+.8*men['ninja'].fk()['hips'][men['ninja'].i(t),1]*.5+men['rival'].fk()['hips'][men['rival'].i(t),1]*.5,0),27)),[-.34,-.3,-.28,-.22,-.16,-.1,-.04,.02,.08,.14,.2,.26,.32,.38,.44],cell=(520,218),per=4)
