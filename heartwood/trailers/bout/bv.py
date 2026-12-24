"""Reads recordings of movement (BVH)."""
import numpy as np, sys, os
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/'; D=ROOT+'data/cmu/'; OUT=ROOT+'out/'; os.makedirs(OUT,exist_ok=True)
def rot(ax,a):
    c,s=np.cos(a),np.sin(a); o=np.zeros_like(a); l=np.ones_like(a)
    if ax=='X': m=[[l,o,o],[o,c,-s],[o,s,c]]
    elif ax=='Y': m=[[c,o,s],[o,l,o],[-s,o,c]]
    else: m=[[c,-s,o],[s,c,o],[o,o,l]]
    return np.moveaxis(np.array(m),2,0)
def load(name):
    J=[];st=[];rows=[];mv=False
    for line in open(D+name+'.bvh'):
        w=line.split()
        if not w: continue
        if mv:
            if len(w)>20: rows.append(line)
            continue
        if w[0] in('ROOT','JOINT','End'): J.append([w[1] if w[0]!='End' else 'end',st[-1] if st else -1,None,[],False])
        elif w[0]=='{': st.append(len(J)-1)
        elif w[0]=='}': st.pop()
        elif w[0]=='OFFSET': J[st[-1]][2]=np.array([float(x) for x in w[1:4]])
        elif w[0]=='CHANNELS':
            for c in w[2:]:
                if c.endswith('position'): J[st[-1]][4]=True
                else: J[st[-1]][3].append(c[0])
        elif w[0]=='MOTION': mv=True
    M=np.array([np.fromstring(r,sep=' ') for r in rows]); k=0; P=[];R=[]; n=len(M)
    for nm,up,off,ch,m in J:
        o=np.repeat(off[None],n,0)
        if m: o=M[:,k:k+3]; k+=3
        r=np.repeat(np.eye(3)[None],n,0)
        for c in ch: r=r@rot(c,np.radians(M[:,k])); k+=1
        if up<0: P.append(o);R.append(r)
        else: P.append(P[up]+np.einsum('nij,nj->ni',R[up],o)); R.append(R[up]@r)
    names=[j[0] for j in J]; P=np.array(P).swapaxes(0,1); 
    ix={}
    for i,nm in enumerate(names):
        if nm not in ix: ix[nm]=i
    leg=np.linalg.norm(P[0,ix['LeftUpLeg']]-P[0,ix['LeftLeg']])+np.linalg.norm(P[0,ix['LeftLeg']]-P[0,ix['LeftFoot']])
    return P/leg, [j[1] for j in J], names, ix
