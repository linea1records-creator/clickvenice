from g import *
import cv2
from scipy.spatial import cKDTree
import os
QUI=os.path.dirname(os.path.abspath(__file__));SRC=QUI+'/avatar-base.glb'
g=G(SRC);B0=g.mesh(0,6)['ib'];S=.538;O=np.array([-.004,-1,-.048])
def load(mi):
    m=g.mesh(mi,6+mi);D=np.linalg.inv(B0[3])@m['ib'][3];m['D']=D;m['P']=((m['POSITION']*D[0,0]+D[:3,3])-O)*S
    m['W']=m['WEIGHTS_0']/m['WEIGHTS_0'].sum(1,keepdims=True);return m
nm=[g.j['nodes'][k]['name'].replace('Gangsta2_HIK:CC_Base_','') for k in g.mesh(0,6)['jn']]
def ws(m,pat):
    import re;ok=np.array([bool(re.search(pat,n)) for n in nm]);return (m['W']*ok[m['JOINTS_0']]).sum(1)
def rast(uv,I,A,H,Wd):
    """attributi per vertice -> immagine nello spazio UV; ritorna (img, maschera)"""
    out=np.zeros((H,Wd,A.shape[1]),np.float32);k=np.zeros((H,Wd),bool);p=uv*[Wd,H]-.5
    for t in I:
        a,b,c=p[t];x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int);x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,Wd-1);y1=min(y1,H-1)
        if x1<x0 or y1<y0:continue
        d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9:continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d
        e=-.02;q=(u>=e)&(v>=e)&(u+v<=1-e)
        if q.any():
            yy,xx=Y[q],X[q];out[yy,xx]=A[t[0]]+u[q][:,None]*(A[t[1]]-A[t[0]])+v[q][:,None]*(A[t[2]]-A[t[0]]);k[yy,xx]=True
    return out,k
def tex(i):
    v=g.j['bufferViews'][g.j['images'][i]['bufferView']];o=v.get('byteOffset',0);return cv2.cvtColor(cv2.imdecode(np.frombuffer(bytes(g.b[o:o+v['byteLength']]),np.uint8),1),cv2.COLOR_BGR2RGB).astype(np.float32)/255
