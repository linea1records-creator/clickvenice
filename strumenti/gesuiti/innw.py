import numpy as np,os,cv2
from gk import glb
import tex
R=np.load('inn_R.npy',allow_pickle=True)[0];Q=np.load('inn_Q.npy',allow_pickle=True)[0]
def squame():
    N=256;Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N;a=np.ones((N,N,3),np.float32)*(222,218,206);u,v=X*8,Y*8;d=np.minimum(np.abs(((u+v)%1)-.5),np.abs(((u-v)%1)-.5));k=np.clip((.5-d)*0+ (d>.27)*1.,0,1);k=tex.blur(k.astype(np.float32),1.2);return tex.mix(a,np.ones_like(a)*(112,112,104),k)
def attico():
    # pannelli: vasi e foglie di stucco bianco su oro (1 m)
    N=256
    def f(c):
        c.set_line_cap(1);c.set_line_width(5);c.rectangle(34,26,188,204);c.stroke()
        tex.leaf(c,128,206,-1.57,150,30,0)
        for S,o in((1,0),(-1,3.14)):tex.spiral(c,128+S*42,96,30,S,9,4,1.2,o);tex.leaf(c,128,190,-1.57+S*.75,90,24,.5*S);tex.leaf(c,128,120,-1.57+S*1.1,70,18,.5*S)
    m=tex.cv(N,N,f);h=tex.blur(m,2)*7;g=np.ones((N,N,1),np.float32)*np.array((196,138,56),np.float32);w=np.ones((N,N,1),np.float32)*np.array((238,230,208),np.float32);return tex.relief(h,tex.mix(g,w,m),.6,6,.6)
def quadri():
    a=np.concatenate([tex.painting(256,512,9+i) for i in range(3)]+[np.ones((512,256,3),np.float32)*(24,22,20)],1);a[60:452:36,768+40:768+216]=(190,160,90);return a
one=lambda c:np.ones((8,8,3),np.float32)*c
fas=tex.strip()
TX=dict(bianco=(tex.white(),80),damasco=(tex.damask(),82),frangia=(tex.fringe(),84),pavimento=(tex.floor(),84),oro=(tex.gold(),82),orol=(tex.goldplain(),80),fascia=(cv2.resize(fas,(1024,256)),82),attico=(attico(),84),verde=(cv2.resize(tex.green(),(256,256)),80),legno=(tex.wood(256),80),quadri=(quadri(),80),affresco=(tex.fresco(512,3),84),cupola=(tex.frescofoto(512),86),squame=(squame(),82))
im=list(TX);ms=list(R);col=dict(scuro=(.02,.018,.016),luce=(1,1,1),velluto=(.26,.02,.03),cera=(.85,.8,.68));U=dict(KHR_materials_unlit={})
mats=[(m,im.index('fascia' if m=='fascia2' else m) if (m in TX or m=='fascia2') else None,col.get(m,(1,1,1)),dict(extensions=U)) for m in ms]
EX=float(os.environ.get('EX','2.4'));P=[]
H=[];a0,a1,b0,b1,c0,c1=-13.2,13.2,-.3,24,-57,-.4
for i,m in enumerate(ms):
    e=Q[m]*EX;e=e+.02*np.array((1,.9,.8));l=e.mean(1,keepdims=True);c=e/l*(1-np.exp(-l));c=np.clip(c,0,1)**1.12
    if m=='legno':c=.10+c*.9
    if m=='luce':c=np.ones_like(c)
    u=R[m]['U'];
    if m=='fascia2':u=np.c_[u[:,0],.25+u[:,1]*0+.1]
    P.append((i,R[m]['V'],None,u,(c*65535).astype(np.uint16),R[m]['F']))
V=np.array([[x,y,z] for x in(a0,a1) for y in(b0,b1) for z in(c0,c1)],float);F=np.array([(0,1,3),(0,3,2),(4,6,7),(4,7,5),(0,4,5),(0,5,1),(2,3,7),(2,7,6),(0,2,6),(0,6,4),(1,5,7),(1,7,3)])
q=V[F];n=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);f=(n*(np.array((0,10,-28))-q.mean(1))).sum(1)<0;F[f]=F[f][:,::-1]
mats.append(('guscio',None,(.20,.11,.03),dict(extensions=U)));P.append((len(ms),V,None,None,np.full((8,3),65535,np.uint16),F))
glb('gesuiti-dentro.glb',[('dentro',P)],mats,[tex.webp(*TX[k]) for k in im]);print(os.path.getsize('gesuiti-dentro.glb')/1e6,'MB')
