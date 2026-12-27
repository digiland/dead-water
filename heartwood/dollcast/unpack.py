"""First step of three. python3 -I dollcast/unpack.py MODEL.glb FOLDER : takes the ready-made figure apart; then in that folder
    npm install meshoptimizer; cp …/dollcast/fewer.mjs .; node fewer.mjs 110000     (fewer faces, except on face and hands)
and last dollcast.py FOLDER."""
import json,struct,sys,os,numpy as np
b=open(sys.argv[1],'rb').read(); os.chdir(sys.argv[2]); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=b[28+n:]
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; d=np.dtype(CT[a['componentType']]); c=NC[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride') or d.itemsize*c
    x=np.ndarray((a['count'],c),d,B,o,(s,d.itemsize)).copy()
    return x/np.iinfo(d).max if a.get('normalized') else x
p=j['meshes'][0]['primitives'][0]; A={k:acc(v) for k,v in p['attributes'].items()}
np.savez('raw.npz',tri=acc(p['indices']).reshape(-1,3),inv=acc(j['skins'][0]['inverseBindMatrices']),**A)
for im in j['images']: v=j['bufferViews'][im['bufferView']]; open(im['name'].replace('/','_')+'.jpg','wb').write(B[v['byteOffset']:v['byteOffset']+v['byteLength']]); print(im['name'],v['byteLength'])
json.dump({'names':[j['nodes'][x]['name'] for x in j['skins'][0]['joints']],'nodes':j['nodes'],'joints':j['skins'][0]['joints']},open('rig.json','w'))
for k,v in A.items(): print(k,v.shape,v.dtype,v.min(0),v.max(0))
P=A['POSITION'].astype('<f4'); P.tofile('p.f32'); np.concatenate([A['NORMAL']*.5,A['TEXCOORD_0']*2.],1).astype('<f4').tofile('a.f32'); acc(p['indices']).reshape(-1,3).astype('<u4').tofile('t.u32')
face=(P[:,2]>.035)&(np.abs(P[:,0])<.07)&(P[:,1]>.615)&(P[:,1]<.745); hand=(np.abs(P[:,0])>.205)&(P[:,1]<.415); (face|hand).astype('u1').tofile('lock.u8')   # these stay as they are
