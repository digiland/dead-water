import numpy as np
from PIL import Image,ImageDraw
from body import nz
BON=[('hips','belly',.13),('belly','chest',.13),('chest','neck',.10),('neck','head',.05)]
for k in 'LR': BON+=[('neck','S'+k,.055),('S'+k,'E'+k,.05),('E'+k,'W'+k,.042),('W'+k,'F'+k,.045),('hips','H'+k,.10),('H'+k,'K'+k,.075),('K'+k,'A'+k,.055),('Q'+k,'T'+k,.04)]
def frame(d,box,poses,cam,ex=()):
    x0,y0,w,h=box; eye,aim,fov=cam; eye=np.array(eye,float);aim=np.array(aim,float); z=nz(aim-eye); r=nz(np.cross(z,[0,1.,0])); u=np.cross(r,z); f=h/2/np.tan(np.radians(fov)/2)
    pr=lambda p:((p-eye)@r/max((p-eye)@z,.05)*f+x0+w/2, y0+h/2-(p-eye)@u/max((p-eye)@z,.05)*f,max((p-eye)@z,.05))
    for g in np.arange(-6,6.1,1):
        for a,b in(((g,0,-6),(g,0,6)),((-6,0,g),(6,0,g))):
            a,b=np.array(a,float),np.array(b,float)
            if (a-eye)@z>.1 and (b-eye)@z>.1: A,B=pr(a),pr(b); d.line([A[:2],B[:2]],fill=(48,50,56))
    L=[]
    for o,col in poses:
        for a,b,rad in BON:
            A,B=o[a],o[b]; L.append((((A+B)/2-eye)@z,A,B,rad,col,a[-1] if len(a)==2 else '-'))
        L.append(((o['head']-eye)@z,o['head'],o['head']+np.array([0,.03,0]),.105,col,'h'))
    L.sort(key=lambda v:-v[0])
    for dz,A,B,rad,col,s in L:
        if dz<.1: continue
        a,b=pr(A),pr(B); q=rad*f/dz; c=np.array(col,float)*(1.25 if s=='L' else .8 if s=='R' else 1.); c=tuple(int(min(v,255)) for v in c)
        for e,cc in((1.5,(8,8,10)),(0,c)):
            d.line([a[:2],b[:2]],fill=cc,width=int(max(2*q+e*2,1)))
            for p in(a,b): d.ellipse([p[0]-q-e,p[1]-q-e,p[0]+q+e,p[1]+q+e],fill=cc)
    for p,c in ex:
        a=pr(np.array(p)); d.ellipse([a[0]-3,a[1]-3,a[0]+3,a[1]+3],fill=c)
def strip(out,men,cam,times,cell=(300,126),per=6,cols=None,ex=None):
    cols=cols or {'ninja':(95,120,170),'rival':(190,60,55),'master':(160,150,130)}; rows=(len(times)+per-1)//per; im=Image.new('RGB',(per*cell[0],rows*cell[1]),(24,25,30)); O={k:m.fk() for k,m in men.items()}
    for q,t in enumerate(times):
        b=Image.new('RGB',cell,(24,25,30)); d=ImageDraw.Draw(b); c=cam(t) if callable(cam) else cam
        frame(d,(0,0)+cell,[({a:v[men[k].i(t)] for a,v in o.items()},cols[k]) for k,o in O.items()],c,ex(t) if ex else ()); d.text((3,2),'%.2f'%t,fill=(255,230,120)); im.paste(b,(q%per*cell[0],q//per*cell[1])); ImageDraw.Draw(im).rectangle([q%per*cell[0],q//per*cell[1],(q%per+1)*cell[0]-1,(q//per+1)*cell[1]-1],outline=(60,60,60))
    im.save(out)
