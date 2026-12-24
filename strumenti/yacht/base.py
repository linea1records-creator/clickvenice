import numpy as np,cv2,json,struct
from scipy.interpolate import PchipInterpolator as PC
from PIL import Image,ImageDraw,ImageFont
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'gen_bricole.py')).read();gs=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'gen_gondole.py')).read()
S=1;rs=np.random.default_rng(6)
exec(src[src.index('def noise'):src.index('W=640')]);exec(src[src.index('def lerp'):src.index("yy=np.linspace")]);exec(src[src.index('class M:'):src.index('# pali:')]);exec(gs[gs.index('class G(M):'):gs.index('X0=5.25')])
def mid(r): return((r[0]+r[2])/2,(r[1]+r[3])/2)
class Y(G):
    def q(s,a,b,c_,d,uv,ref):   # quadrilatero orientato verso ref; a-b in basso, d-c in alto
        a,b,c_,d=[np.array(v,float) for v in(a,b,c_,d)];n=np.cross(b-a,d-a);n/=np.linalg.norm(n)+1e-12
        if n.dot(ref)<0:n=-n
        u0,v0,u1,v1=uv;s.raw([a,b,c_,d],[n]*4,[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],[0,1,2,0,2,3],True)
    def bx(s,c_,h,uv,ry=0,faces='xXyYzZ'):   # scatola centro, mezze misure, rotazione attorno a y
        c_=np.array(c_,float);k,t=np.cos(ry),np.sin(ry);X=np.array((k,0,-t))*h[0];Yy=np.array((0,h[1],0.));Z=np.array((t,0,k))*h[2]
        for nm,A,B,C in(('Z',X,Yy,Z),('z',X,Yy,-Z),('X',Z,Yy,X),('x',Z,Yy,-X),('Y',X,Z,Yy),('y',X,Z,-Yy)):
            if nm in faces:s.q(c_-A-B+C,c_+A-B+C,c_+A+B+C,c_-A+B+C,uv,C)
    def floor(s,x,wf,y,uvf,up=1,nz=5):   # piano fra -w e +w; wf dà la mezza larghezza (o due funzioni)
        w=np.maximum(wf(x),.001);y=np.broadcast_to(y,x.shape);P=np.array([np.c_[x,y,w*k] for k in np.linspace(-1,1,nz)]);s.surf(P,np.array([uvf(p) for p in P]),(0,up,0))
def outline(xa,xf,hw,ra=1.,fl=4.,p=2.4):
    def w(x):
        x=np.asarray(x,float);o=np.full(x.shape,float(hw));a=np.clip(x-xa,0,ra);o=np.where(x<xa+ra,hw-ra+np.sqrt(np.maximum(0,ra**2-(ra-a)**2)),o)
        f=np.clip((x-(xf-fl))/fl,0,1);return np.where(x>xf-fl,hw*np.maximum(0,1-f**p)**(1/p),o)
    return w
def loop(xa,xf,w,step=None,n=60):
    x=np.r_[xa+(1-np.cos(np.linspace(0,np.pi/2,8)))*1.2,np.linspace(xa+1.3,xf-4,14),xf-4+4*np.sin(np.linspace(0,np.pi/2,16))];x=np.unique(np.clip(x,xa,xf));z=w(x);R_=np.r_[np.c_[x,z],np.c_[x[::-1],-z[::-1]]];R_=np.vstack([[xa,0],R_,[xa,0]]);d=np.r_[True,np.linalg.norm(np.diff(R_,axis=0),axis=1)>1e-6];R_=R_[d]
    if step:
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R_,axis=0),axis=1))];k=max(8,int(round(s[-1]/step)));t=np.linspace(0,s[-1],k+1);R_=np.c_[np.interp(t,s,R_[:,0]),np.interp(t,s,R_[:,1])]
    return R_
def ao(parts,dist=9.,rays=40):   # ombra morbida nei vertici, calcolata sul tutto
    import trimesh
    V=[];F=[];k=0
    for p,n,t,i in parts:V.append(p);F.append(i.reshape(-1,3).astype(int)+k);k+=len(p)
    T=trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False);r=np.random.default_rng(1);out=[]
    for p,n,t,i in parts:
        h=np.zeros(len(p));q=0
        for a in range(rays):
            d=r.normal(size=(len(p),3));d/=np.linalg.norm(d,axis=1,keepdims=True);d=d+n*1.02;d/=np.linalg.norm(d,axis=1,keepdims=True)
            loc,ir,_=T.ray.intersects_location(p+n*.03,d,multiple_hits=False);l=np.linalg.norm(loc-(p+n*.03)[ir],axis=1);h[ir]+=np.clip(1-l/dist,0,1)
        out.append(1-.72*h/rays)
    return out
def scrivi(nome,Ms,mats,texs,nodi=(),pos={},col=None,gen='yacht GTVenice'):
    bin_=b'';bv=[];ac=[];me=[];no=[]
    def add(b,tgt=None):
        nonlocal bin_
        while len(bin_)%4:bin_+=b'\0'
        d=dict(buffer=0,byteOffset=len(bin_),byteLength=len(b))
        if tgt:d['target']=tgt
        bv.append(d);bin_+=b;return len(bv)-1
    tot=0
    for nm,(p,n,t,i),mt in Ms:
        ln=np.linalg.norm(n,axis=1);n=n.copy();n[ln<.5]=(0,1,0);assert np.isfinite(p).all() and np.isfinite(n).all(),nm
        big=len(p)>65535;A=len(ac);ns=np.round(np.c_[n/np.linalg.norm(n,axis=1,keepdims=True),np.zeros(len(n))]*127).astype(np.int8)
        v=[add(p.astype('<f4').tobytes(),34962),add(ns.tobytes(),34962),add(t.astype('<f4').tobytes(),34962)];at_=dict(POSITION=A,NORMAL=A+1,TEXCOORD_0=A+2)
        bv[v[1]]['byteStride']=4
        ac+=[dict(bufferView=v[0],componentType=5126,count=len(p),type='VEC3',min=p.min(0).tolist(),max=p.max(0).tolist()),dict(bufferView=v[1],componentType=5120,normalized=True,count=len(n),type='VEC3'),dict(bufferView=v[2],componentType=5126,count=len(t),type='VEC2')]
        if col and nm in col:
            c8=np.clip(col[nm]*255,0,255).astype(np.uint8);at_['COLOR_0']=len(ac);ac.append(dict(bufferView=add(np.c_[c8,c8,c8,np.full(len(c8),255,np.uint8)].tobytes(),34962),componentType=5121,normalized=True,count=len(p),type='VEC4'))
        ii=len(ac);ac.append(dict(bufferView=add(i.astype('<u4' if big else '<u2').tobytes(),34963),componentType=5125 if big else 5123,count=len(i),type='SCALAR'))
        me.append(dict(name=nm,primitives=[dict(attributes=at_,indices=ii,material=mt)]));q=dict(name=nm,mesh=len(me)-1)
        if nm in pos:q['translation']=[float(a) for a in pos[nm]]
        no.append(q);tot+=len(i)//3;print(f'{nm:22s}',len(i)//3,p.min(0).round(1),p.max(0).round(1))
    no+=[dict(name=a,translation=[float(x) for x in b]) for a,b in nodi]
    im=[dict(bufferView=add(b),mimeType='image/webp',name='t%d'%k) for k,(b,_) in enumerate(texs)]
    while len(bin_)%4:bin_+=b'\0'
    j=dict(asset=dict(version='2.0',generator=gen),scene=0,scenes=[dict(nodes=list(range(len(no))))],nodes=no,meshes=me,accessors=ac,bufferViews=bv,materials=mats,textures=[dict(sampler=int(w),extensions=dict(EXT_texture_webp=dict(source=k))) for k,(_,w) in enumerate(texs)],images=im,samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071),dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)],extensionsUsed=['EXT_texture_webp'],extensionsRequired=['EXT_texture_webp'],buffers=[dict(byteLength=len(bin_))])
    J=json.dumps(j,separators=(',',':')).encode();J+=b' '*(-len(J)%4);open(nome,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(bin_))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(bin_),0x4E4942)+bin_);print(nome,tot,'triangoli',28+len(J)+len(bin_),'byte')
def webp(im,q=86): return cv2.imencode('.webp',np.asarray(im)[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes()
