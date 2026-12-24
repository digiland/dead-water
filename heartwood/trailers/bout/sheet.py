import sys; from bv import *; from PIL import Image,ImageDraw
def draw(names,out,per=26,every=None,a=0,b=None,view=0.0,cell=(74,120)):
    im=Image.new('RGB',(per*cell[0],cell[1]*len(names)),(20,20,24)); d=ImageDraw.Draw(im)
    for r,nm in enumerate(names):
        t0,t1=a,b
        if ':' in nm: nm,t0,t1=nm.split(':'); t0=float(t0);t1=float(t1)
        P,up,N,ix=load(nm); n=len(P); i0=int(t0*120)+1; i1=min(int(t1*120),n-1) if t1 else n-1
        fw=np.cross(P[i0,ix['LeftUpLeg']]-P[i0,ix['RightUpLeg']],[0,1,0]); ang=np.arctan2(fw[0],fw[2])+view
        side=np.array([np.cos(ang-np.pi/2),0,-np.sin(ang-np.pi/2)])*-1  # look from his left: forward to the right
        low=np.min(P[i0:i1+1,[ix['LeftToeBase'],ix['RightToeBase']],1])
        for c,i in enumerate(np.linspace(i0,i1,per).astype(int)):
            h=P[i,0]; X=(P[i]-h)@side; Y=P[i,:,1]-low; s=48
            q=[(c*cell[0]+cell[0]/2+x*s,(r+1)*cell[1]-8-y*s) for x,y in zip(X,Y)]
            for j,u in enumerate(up):
                if u<0: continue
                col=(255,150,90) if 'Left' in N[j] or 'Left' in N[u] else (90,170,255) if 'Right' in N[j] or 'Right' in N[u] else (230,230,230)
                d.line([q[u],q[j]],fill=col,width=2)
            d.text((c*cell[0]+2,r*cell[1]+1),'%.2f'%((i-1)/120),fill=(150,150,150))
            d.line([(c*cell[0],(r+1)*cell[1]-8),((c+1)*cell[0],(r+1)*cell[1]-8)],fill=(70,70,70))
        d.text((2,r*cell[1]+12),nm,fill=(255,255,0))
    im.save(out)
if __name__=='__main__': draw(sys.argv[2:],sys.argv[1])
