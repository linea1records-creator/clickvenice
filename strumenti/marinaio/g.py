import json,struct,numpy as np
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class G:
    def __init__(s,f):
        b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+n]);s.b=bytearray(b[28+n:])
    def raw(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];t=np.dtype(CT[a['componentType']]);c=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',t.itemsize*c)
        r=np.ndarray((a['count'],c),t,bytes(s.b),o,(st,t.itemsize)).copy();return r
    def acc(s,i):
        a=s.j['accessors'][i];r=s.raw(i)
        if a.get('normalized'): r=np.maximum(r/float(np.iinfo(r.dtype).max),-1)
        return r
    def world(s,anim=None):
        N=s.j['nodes'];W=[None]*len(N)
        def loc(k,n):
            if 'matrix' in n:return np.array(n['matrix']).reshape(4,4).T
            M=np.eye(4);x,y,z,w=n.get('rotation',[0,0,0,1]);R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
            M[:3,:3]=R*np.array(n.get('scale',[1,1,1]));M[:3,3]=n.get('translation',[0,0,0]);return M
        def go(k,P):
            W[k]=P@loc(k,N[k]);[go(c,W[k]) for c in N[k].get('children',[])]
        for r in s.j['scenes'][0]['nodes']:go(r,np.eye(4))
        return W
    def mesh(s,mi,node):
        p=s.j['meshes'][mi]['primitives'][0];A=p['attributes'];o={k:s.acc(v) for k,v in A.items()};o['I']=s.raw(p['indices']).reshape(-1,3).astype(int);o['p']=p
        sk=s.j['skins'][s.j['nodes'][node]['skin']];ib=s.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);o['jn']=sk['joints'];o['ib']=ib
        if 'WEIGHTS_0' in o:o['JOINTS_0']=s.raw(A['JOINTS_0']).astype(int)
        return o
def skin(m,W):
    M=np.array([W[j]@b for j,b in zip(m['jn'],m['ib'])]);w=m['WEIGHTS_0'];w=w/w.sum(1,keepdims=True);T=np.einsum('vk,vkij->vij',w,M[m['JOINTS_0']])
    P=np.c_[m['POSITION'],np.ones(len(m['POSITION']))];return np.einsum('vij,vj->vi',T,P)[:,:3],T
