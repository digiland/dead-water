"""The football match (shot 592): recorded runs, a pass, a strike, a stop and a lunge, joined where their poses agree. The goal line is z = 0 and they play towards +z.
`python3 football.py` writes the players into web/leaps.bin; `python3 football.py look` draws them."""
import sys
from bout import *
import export
T=6.4; PASS=1.15; SHOT=2.50
class Folk(Body):
    """a body out of web/folk.bin, brought to a height"""
    def __init__(s,who,tall):
        a=np.fromfile(ROOT+'web/folk.bin',np.float32).astype(float); d=a[int(a[1+who-2]):int(a[2+who-2])]; s.k=tall/(d[8+76]+.115); s.j=d[8:8+75].reshape(-1,3)*s.k; j=s.j
        s.leg=np.linalg.norm(j[12]-j[13])+np.linalg.norm(j[13]-j[14]); s.L1=[np.linalg.norm(j[9+9*i]-j[8+9*i]) for i in(0,1)]; s.L2=[np.linalg.norm(j[10+9*i]-j[9+9*i]) for i in(0,1)]
        s.l1=np.linalg.norm(j[12]-j[13]); s.l2=np.linalg.norm(j[13]-j[14]); s.out=[nz(np.array([g*.99,-.14,0])) for g in(1,-1)]
FATHER=6
def level(q):
    """turns, seen from the way the hips face"""
    R=q2m(q); f=R[:,0]@np.array([0,0,1.]); return m2q(ry(-np.arctan2(f[:,0],f[:,2]))[:,None]@R)
def joins(a,ta,b,lo,hi):
    """the moment of recording b between lo and hi that is most like recording a at ta, movement and all"""
    qa=level(rec(a)[0]); qb=level(rec(b)[0]); i=int(ta*120); best=(9e9,0)
    for j in range(int(lo*120),min(int(hi*120),len(qb)-9)):
        c=sum(((1-(qa[min(i+k,len(qa)-1)]*qb[j+k]).sum(-1)**2)*W).sum() for k in(0,4,8)); best=min(best,(c,j/120))
    return best
W=np.ones(21); W[[8,16,3,4]]=.2; W[[9,10,17,18]]=2.5
def rounds(name,clip,near):
    n=len(rec(clip)[0])/120; c,a,b=best_round(clip,.05,n-near*.8-.05,near); L=loop(name,clip,a,b,14); q,h=rec(name); v=np.linalg.norm((h[-1]-h[0])[[0,2]])/(len(q)/120); return L,v
RUN,VR=rounds('run_a','16_48',.68); JOG,VJ=rounds('run_b','09_01',.70)
def into(run,L,clip,at,t):
    """a run that is, at time t, in the pose clip has at `at`: gives the run's own time then"""
    c,x=joins(clip,at,run,8*L,9*L); return x
def onto(clip,at,run,L): return joins(clip,at,run,2*L,3*L)[1]
def heading(m,t0,t1): d=m.hip[m.i(t1)]-m.hip[m.i(t0)]; return np.arctan2(d[0],d[2])
def aim(m,t0,t1,way,at,t):
    """turns the whole of it so that he runs along `way` from t0 to t1, and is at `at` at time t"""
    a=way-heading(m,t0,t1); m.spin(np.full(m.n,a)); m.hip=m.hip@ry(np.array(a)).T; o=m.hip[m.i(t)].copy(); m.hip+=np.array([at[0]-o[0],0,at[1]-o[2]])
def ankles(m,sp=1.1): m.feet(speed=sp,high=.085,least=.05)
def striker():
    a=SHOT-.66; x=into('run_a',RUN,'11_01',2.72,a); b=SHOT+.62; y=onto('11_01',3.98,'run_b',JOG)
    m=Man(T,[(-2,0,Seg('run_a',[(a-3.4,x-3.4),(a,x)],face='hip')),(a,.10,Seg('11_01',[(a,2.72),(SHOT,3.367),(b,3.98),(b+.5,4.4)],ref=a,face='hip')),(b,.18,Seg('run_b',[(b,y),(b+4,y+4*.80)],ref=b,face='hip'))],0,(0,0),body=Folk(FATHER,1.75))
    aim(m,.6,SHOT-.1,-.16,(1.0,-9.4),SHOT); return m
def winger():
    a=PASS-.62; x=into('run_a',RUN,'10_03',.52,a); b=PASS+.55; y=onto('10_03',1.70,'run_b',JOG)
    m=Man(T,[(-2,0,Seg('run_a',[(a-3.4,x-3.4),(a,x)],face='hip')),(a,.10,Seg('10_03',[(a,.52),(PASS,1.133),(b,1.70),(b+.5,2.1)],ref=a,face='hip')),(b,.18,Seg('run_b',[(b,y),(b+5,y+5*.85)],ref=b,face='hip'))],0,(0,0),body=Folk(FATHER,1.78))
    aim(m,.0,PASS-.1,-.55,(6.6,-13.4),PASS); return m
def defender():
    a=SHOT-.35; x=into('run_a',RUN,'127_05',.12,a)
    m=Man(T,[(-2,0,Seg('run_a',[(a-3.4,x-3.4),(a,x)],face='hip')),(a,.10,Seg('127_05',[(a,.12),(a+3.0,3.10),(T+1,3.12)],ref=a,face='hip'))],0,(0,0),body=Folk(FATHER,1.72))
    aim(m,.6,a,.10,(-1.15,-10.6),SHOT); return m
def back():
    m=Man(T,[(-2,0,Seg('83_05',[(SHOT-.9,1.0),(SHOT+.12,1.95),(SHOT+2.2,3.9),(T+1,3.95)],face='hip'))],np.pi,(0,0),body=Folk(FATHER,1.80))
    o=m.hip[m.i(SHOT)].copy(); m.hip+=np.array([-1.35,0,-4.9])-o*[1,0,1]; return m
DIVE=SHOT+.42
def keeper():
    """up on his toes, down, and off sideways after it; from DIVE on weight has him (src/match.blood)"""
    m=Man(T,[(-2,0,Seg('14_03',[(-1.2,5.6),(SHOT+.05,5.6+SHOT+1.25),(SHOT+.6,5.6+SHOT+1.5),(T+1,5.6+SHOT+1.6)],ref=.5,face='chest'))],np.pi,(0,0),body=Folk(FATHER,1.80))
    t=m.t; f=sm(SHOT+.08,SHOT+.40,t); go=t>=SHOT+.05
    m.hip[:,0]=.25*(m.hip[:,0]-m.hip[m.i(1.),0])-.02; m.hip[:,2]=.25*(m.hip[:,2]-m.hip[m.i(1.),2])-.75
    m.hip[:,0]+=cur([(SHOT+.02,0),(SHOT+.16,.10),(SHOT+.28,.42),(SHOT+.42,.98),(SHOT+.62,1.75)],t); m.low(.10+.13*bump(t,SHOT+.17,.17,.14),.10)
    # hands ready, out at the sides
    o=m.fk()
    for i in(0,1):
        g=-1 if i==0 else 1; k='LR'[i]; W_=o['neck']+np.array([g*.40,-.42,-.30]); m.arm(i,W_,o['S'+k]+np.array([g*.45,-.35,.05]),(1-f)*.9)
    m.feet(speed=.9,free=[(SHOT+.27,99)])
    ang=cur([(SHOT+.08,0),(SHOT+.26,.55),(SHOT+.42,1.18),(SHOT+.62,1.45)],t); m.R=axr([0,0,1.],-ang)[:,None]@m.R
    m.hip[:,1]=m.hip[:,1]*(1-f)+f*cur([(SHOT+.2,.72),(SHOT+.42,.98),(SHOT+.62,.80)],t)
    o=m.fk()
    for i in(0,1):
        k='LR'[i]; W_=np.array([1.95,1.30,-.42])+np.array([0,.09-.18*i,0]); m.arm(i,W_,o['S'+k]+np.array([.2,-.1 if i else .25,-.3]),f)
    m.look(np.array([1.6,1.1,-.6]),.7); m.grip[:]=1.6; m.plants=[p for p in m.plants if p[2]<=SHOT+.27]; return m
def cheer(m,t0,t1=99,up=.60,wide=.34,w=.95):
    """both arms up over the head"""
    a=sm(t0,t0+.32,m.t)*(1-sm(t1,t1+.4,m.t))*w; o=m.fk()
    ways=np.arctan2(*(m.R[:,2]@np.array([0,0,1.]))[:,[0,2]].T)
    for i in(0,1):
        k='LR'[i]; g=1-2*i; l=np.stack([np.cos(ways),0*ways,-np.sin(ways)],-1); beat=.05*np.sin(m.t*11+i)
        m.arm(i,o['S'+k]+l*g*wide*.7+np.array([0,up*.86,0])+np.stack([0*beat,beat,0*beat],-1),o['S'+k]+l*g*.5+np.array([0,.1,0]),a)
    m.grip[:]=np.maximum(m.grip,(1.3*a)[:,None])
def done():
    M={'striker':striker(),'winger':winger(),'defender':defender(),'back':back()}
    for m in M.values(): ankles(m)
    cheer(M['striker'],SHOT+1.05); cheer(M['winger'],SHOT+.75,up=.56)
    M['keeper']=keeper()
    # He cannot believe it: hands to his head.
    d=M['defender']; o=d.fk(); a=sm(SHOT+1.35,SHOT+1.95,d.t); z=nz((o['TL']+o['TR']-o['BL']-o['BR'])*[1,0,1]); x=np.cross([0,1.,0],z)
    for i in(0,1): g=1-2*i; d.arm(i,o['head']+x*g*.135+np.array([0,.07,0])-z*.02,o['head']+x*g*.55+np.array([0,.02,0])+z*.12,a)
    return M
NAMES=dict(striker=0,winger=1,defender=2,back=3,keeper=4)
if __name__=='__main__':
    print('run %.2f s %.1f m/s, jog %.2f s %.1f m/s (legs)'%(RUN,VR,JOG,VJ)); M=done(); print(report(M,T).replace('; ','\n'))
    s=M['striker'].fk(); w=M['winger'].fk()
    print('striker foot',s['TR'][M['striker'].i(SHOT)],'winger foot',w['TR'][M['winger'].i(PASS)])
    for n,m in M.items(): v=np.linalg.norm(np.gradient(m.hip[:,[0,2]],axis=0),axis=1)*60; print(n,'speed each .4 s',np.round(v[m.i(0)::24],1))
    export.WHO.update(NAMES); export.write({592:M})
    if 'look' in sys.argv:
        from view import strip
        strip(OUT+'keeper.png',{'keeper':M['keeper']},((.5,1.2,-5.5),(.8,.8,0),40),[SHOT+x for x in(-1.,-.6,-.3,0,.1,.17,.22,.27,.32,.37,.42,.5)],cell=(300,230),per=6,cols=dict(keeper=(190,180,70)))
        strip(OUT+'football.png',M,((-3.4,1.5,-15.5),(1.2,.7,-4),44),[.2,.6,.9,1.05,1.15,1.3,1.6,1.9,2.1,2.3,2.4,2.5,2.6,2.75,2.95,3.2,3.5,3.9,4.4,5.0],cell=(420,230),per=4,cols=dict(striker=(200,60,50),winger=(200,60,50),defender=(80,120,190),back=(80,120,190),keeper=(190,180,70)))
