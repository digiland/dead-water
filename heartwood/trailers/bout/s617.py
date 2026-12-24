from bout import *; from view import strip
P=np.pi; T=6.0
def done():
    C=loop('round','09_05',.30,1.05,16); 
    def runner(way,first,beat,x0,x1,z,flip):
        # one round of the recording is two steps; quicker and longer as they come
        r=C/(2*beat); go=[(-1.1,.05),(first-.25,.10),(first+.2,.10+.45*r*.8),(6.4,.10+.36*r+(6.2-first)*r)]
        s=1 if x1>x0 else -1
        m=Man(T,[(-2,0,Seg('14_03',[(-1.1,9.8),(.6,10.2)],ref=0.,flip=flip)),(first-.02,.16,Seg('round',go,ref=2.,face='hip',flip=flip))],way,(x0,z)); 
        # speed up over the first second and hold; the last stride gathers for the leap
        t=np.arange(-1.1,6.41,.25); v=sm(first-.15,first+1.3,t); X=np.concatenate([[0],np.cumsum((v[1:]+v[:-1])/2*.25)]); k=np.interp(5.72,t,X); X=x0+(x1-x0)*X/k; m.path([(a,b,0,z*(1-sm(1,5,a))) for a,b in zip(t,X)])
        m.lean([0,0,1],-s*(.20*bump(m.t,first+.45,.5,1.4,.2)+.08*sm(1.,2.,m.t)))
        m.feet(speed=2.6,high=.075,least=.045,hop=0.); return m
    N=runner(P/2,.40,.235,-25.,-2.2,.25,False); R=runner(-P/2,.50,.245,25.,2.2,-.25,True)
    N.look(R.fk()['head']); R.look(N.fk()['head']); men={'ninja':N,'rival':R}; print(report(men,T))
    for m in(N,R): print(' '.join('%s%.2f'%('LR'[p[0]],p[1]) for p in sorted(m.plants,key=lambda p:p[1]) if p[1]>0))
    return men
if __name__=='__main__':
    men=done(); o=men['ninja'].fk()
    def cam(t): x=o['hips'][men['ninja'].i(t),0]; return ((x+.6,1.1,4.6),(x,1.,0),30)
    strip(OUT+'s617.png',{'ninja':men['ninja']},cam,[0,.3,.4,.5,.6,.7,.8,.9,1.0,1.2]+list(np.arange(3,3.5,.05)),cell=(300,220),per=5)
