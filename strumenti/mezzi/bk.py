# Attrezzi per i battelli: x verso prua, z verso dritta, y 0 = pelo dell'acqua, metri
import numpy as np, json, struct, cv2
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon, box as sbox, MultiPolygon, Point, LineString
from shapely import affinity
from shapely.ops import unary_union
import mapbox_earcut as earcut
A3=lambda *v:np.array(v,float)
def nrm(v): v=np.asarray(v,float);return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
TEX=2048
# ---------- raccolta delle superfici ----------
class G:
    def __init__(s): s.d={}
    def add(s,key,P,N,UV,I):
        P=np.asarray(P,float).reshape(-1,3)
        if len(I)==0:return
        s.d.setdefault(key,[]).append((P,np.asarray(N,float).reshape(-1,3),np.asarray(UV,float).reshape(-1,2),np.asarray(I,int).reshape(-1,3)))
g=G(); NODE='corpo'; LOD=False
class nodo:
    def __init__(s,n): s.n=n
    def __enter__(s):
        global NODE; s.o=NODE; NODE=s.n
    def __exit__(s,*a):
        global NODE; NODE=s.o
# ---------- atlante ----------
SW={}   # nome -> uv centro
REG={}  # nome -> (u0,v0,u1,v1)
X0,X1,Y0,Y1,ZM=-16,16,-1.2,8,3
def setta(x0,x1,y0,y1,zm):
    global X0,X1,Y0,Y1,ZM; X0,X1,Y0,Y1,ZM=x0,x1,y0,y1,zm
def uv(P,m):
    P=np.asarray(P,float).reshape(-1,3)
    if m=='lato': a=(P[:,0]-X0)/(X1-X0);b=1-(P[:,1]-Y0)/(Y1-Y0)
    elif m in('tetto','ponte'): a=(P[:,0]-X0)/(X1-X0);b=(P[:,2]/ZM+1)/2
    else: return np.tile(SW[m],(len(P),1))
    r=REG[m];return np.c_[r[0]+np.clip(a,.001,.999)*(r[2]-r[0]),r[1]+np.clip(b,.004,.996)*(r[3]-r[1])]
MAT={'scritte':'scritte','vetro':'vetro','inox':'metallo','allu':'metallo','luce':'luce'}
def mat(m): return MAT.get(m,'vernice')
DEC={'numero','nome','targa','targaS'}
def tri(P,N,I,m,UV=None): g.add((NODE,mat(m)),P,N,uv(P,m) if UV is None else UV,I)
# ---------- forme ----------
def grid(P,m,ref=None,flip=None,UV=None,sm=True):
    P=np.asarray(P,float);n,k=P.shape[:2]
    du=np.gradient(P,axis=0);dv=np.gradient(P,axis=1);N=np.cross(du,dv);L=np.linalg.norm(N,axis=2)
    bad=L<1e-7
    N=nrm(N)
    if bad.any():
        for i,j in np.argwhere(bad):
            c=[N[a,b] for a in range(max(0,i-1),min(n,i+2)) for b in range(max(0,j-1),min(k,j+2)) if not bad[a,b]]
            N[i,j]=nrm(np.sum(c,0)) if c else (0,1,0)
    idx=np.arange(n*k).reshape(n,k);a,b,c,d=idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]
    I=np.r_[np.c_[a.ravel(),b.ravel(),c.ravel()],np.c_[a.ravel(),c.ravel(),d.ravel()]]
    if ref is not None:
        r=ref(P) if callable(ref) else np.broadcast_to(np.asarray(ref,float),P.shape)
        flip=(N*r).sum()<0
    if flip:N=-N;I=I[:,::-1]
    tri(P,N,I,m,UV)
def quad(a,b,c,d,m,ref=None,UV=None):
    P=np.array([a,b,c,d],float);n=nrm(np.cross(P[1]-P[0],P[3]-P[0]));I=[[0,1,2],[0,2,3]]
    if ref is not None and n.dot(ref)<0:n=-n;I=[[0,2,1],[0,3,2]]
    tri(P,[n]*4,I,m,UV)
def rot(ry=0,rz=0,rx=0):
    c,s=np.cos,np.sin
    Y=np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]);Z=np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]]);X=np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]])
    return Y@Z@X
def poly2tri(pg):
    pg=pg if pg.geom_type!='Polygon' else MultiPolygon([pg]);Vs=[];Is=[];k=0
    for p in getattr(pg,'geoms',[]):
        if p.geom_type!='Polygon' or p.area<1e-7:continue
        rs=[np.array(p.exterior.coords)[:-1,:2]]+[np.array(r.coords)[:-1,:2] for r in p.interiors]
        V=np.vstack(rs);e=np.cumsum([len(r) for r in rs]).astype(np.uint32);t=earcut.triangulate_float64(V,e).reshape(-1,3).astype(int)
        a,b,c=V[t[:,0]],V[t[:,1]],V[t[:,2]];cr=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]);t=t[np.abs(cr)>1e-9];cr=cr[np.abs(cr)>1e-9];t[cr<0]=t[cr<0][:,::-1]
        Vs.append(V);Is.append(t+k);k+=len(V)
    if not Vs:return np.zeros((0,2)),np.zeros((0,3),int)
    return np.vstack(Vs),np.vstack(Is)
def extr(pg,o,X,Y,t,m,bev=0.,m2=None):
    """poligono 2D estruso lungo X×Y (spessore t, dal piano o verso +n), con smusso davanti"""
    o,X,Y=map(lambda v:np.asarray(v,float),(o,X,Y));n=nrm(np.cross(X,Y))
    if LOD:bev=0
    f=pg.buffer(-bev,join_style=2) if bev else pg
    V,I=poly2tri(f);W=lambda q,h:o+q[:,:1]*X+q[:,1:2]*Y+n*h
    tri(W(V,t),np.tile(n,(len(V),1)),I,m);V2,I2=poly2tri(pg);tri(W(V2,0),np.tile(-n,(len(V2),1)),I2[:,::-1],m2 or m)
    for p in getattr(pg,'geoms',[pg]):
        for ir,r in enumerate([p.exterior]+list(p.interiors)):
            c=np.array(r.coords)[:,:2]
            if (np.cross(np.c_[c[:-1],np.zeros(len(c)-1)],np.c_[c[1:],np.zeros(len(c)-1)])[:,2].sum()<0)!=(ir>0):c=c[::-1]
            lv=[(c,0),(c,t-bev)]
            for (c0,h0),(c1,h1) in zip(lv,lv[1:]):
                a,b=W(c0[:-1],h0),W(c0[1:],h0);d,e=W(c1[:-1],h1),W(c1[1:],h1);N=nrm(np.cross(b-a,d-a));k=len(a);P=np.r_[a,b,e,d];j=np.arange(k)
                tri(P,np.r_[N,N,N,N],np.r_[np.c_[j,j+k,j+2*k],np.c_[j,j+2*k,j+3*k]],m)
            if bev:
                import shapely
                nn=nrm(np.c_[np.diff(c,axis=0)[:,1],-np.diff(c,axis=0)[:,0]]);nv=np.vstack([nn,nn[:1]]);pv=np.vstack([nn[-1:],nn]);q=nv+pv;q=q/np.maximum(1e-6,(q*nv).sum(1,keepdims=True)*1.)
                c1=c-q*bev;a,b=W(c[:-1],t-bev),W(c[1:],t-bev);d,e=W(c1[:-1],t),W(c1[1:],t);N=nrm(np.cross(b-a,d-a));k=len(a);j=np.arange(k)
                tri(np.r_[a,b,e,d],np.r_[N,N,N,N],np.r_[np.c_[j,j+k,j+2*k],np.c_[j,j+2*k,j+3*k]],m)
def box(c,h,m,R=None,faces='xXyYzZ'):
    c=np.asarray(c,float);R=np.eye(3) if R is None else R;E=[R[:,0]*h[0],R[:,1]*h[1],R[:,2]*h[2]]
    for nm,(a,b,k,sg) in dict(X=(1,2,0,1),x=(1,2,0,-1),Y=(2,0,1,1),y=(2,0,1,-1),Z=(0,1,2,1),z=(0,1,2,-1)).items():
        if nm in faces:A,B,C=E[a],E[b],E[k]*sg;quad(c-A-B+C,c+A-B+C,c+A+B+C,c-A+B+C,m,C)
def rr(w,h,r,cx=0,cy=0,q=4): # rettangolo stondato
    r=min(r,w/2-.001,h/2-.001);return sbox(cx-w/2+r,cy-h/2+r,cx+w/2-r,cy+h/2-r).buffer(r,quad_segs=1 if LOD else q)
def rbox(c,h,m,R=None,r=.03,bev=.015):   # scatola con spigoli verticali stondati e smusso sopra
    R=np.eye(3) if R is None else R;extr(rr(2*h[2],2*h[0],r,q=2),np.asarray(c,float)-R[:,1]*h[1],R[:,2],R[:,0],2*h[1],m,bev)
def tube(P,r,m,n=8,close=False,cap=True,r2=None):
    P=np.asarray(P,float);k=len(P);n=max(3,n//2) if LOD else n
    T=nrm(np.gradient(P,axis=0)) if not close else nrm(np.roll(P,-1,0)-np.roll(P,1,0));u=nrm(np.cross(T[0],(0,1,0) if abs(T[0][1])<.9 else (1,0,0)));R_=[]
    rad=np.broadcast_to(r,(k,)) if r2 is None else np.linspace(r,r2,k);NN=[]
    for i in range(k):
        u=nrm(u-T[i]*u.dot(T[i]));v=np.cross(T[i],u);a=np.linspace(0,2*np.pi,n+1);d=np.cos(a)[:,None]*u+np.sin(a)[:,None]*v;NN.append(d);R_.append(P[i]+d*rad[i])
    R_=np.array(R_);NN=np.array(NN)
    if close:R_=np.vstack([R_,R_[:1]]);NN=np.vstack([NN,NN[:1]]);k+=1
    ix=np.arange(k*(n+1)).reshape(k,n+1);a,b,c,d=ix[:-1,:-1],ix[1:,:-1],ix[1:,1:],ix[:-1,1:];I=np.r_[np.c_[a.ravel(),c.ravel(),b.ravel()],np.c_[a.ravel(),d.ravel(),c.ravel()]]
    q=R_.reshape(-1,3);f=q[I[0]];
    nn=np.cross(q[I[:,1]]-q[I[:,0]],q[I[:,2]]-q[I[:,0]]);
    if (nn*NN.reshape(-1,3)[I[:,0]]).sum()<0:I=I[:,::-1]
    tri(q,NN.reshape(-1,3),I,m)
    if cap and not close and not LOD:
        for e,s in((0,-1),(k-1,1)):
            p=R_[e][:-1];j=np.arange(1,n-1);nT=T[e]*s;I=np.c_[np.zeros(n-2,int),j,j+1]
            if np.cross(p[1]-p[0],p[2]-p[0]).dot(nT)<0:I=I[:,::-1]
            tri(p,np.tile(nT,(n,1)),I,m)
def curva(P,n=8,close=False):  # spline morbida
    from scipy.interpolate import CubicSpline
    P=np.asarray(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return CubicSpline(t,P)(np.linspace(0,t[-1],n))
def torus(c,ax,R,r,m,n=20,k=7,m2=None,bands=4,bw=.32):
    ax=nrm(ax);u=nrm(np.cross(ax,(0,1,0) if abs(ax[1])<.9 else (1,0,0)));v=np.cross(ax,u);c=np.asarray(c,float)
    if LOD:n=8;k=4;m2=None
    f=lambda a:c+R*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)
    tube(f(np.linspace(0,2*np.pi,n,endpoint=False)),r,m,k,close=True)
    if m2:
        for b in range(bands):
            a0=np.pi/4+b*2*np.pi/bands;tube(f(np.linspace(a0-bw/2,a0+bw/2,4)),r*1.06,m2,k,cap=False)
def disco(c,ax,r,m,n=16,UV=None):
    ax=nrm(ax);u=nrm(np.cross((0,1,0) if abs(ax[1])<.9 else (1,0,0),ax));v=np.cross(ax,u);a=np.linspace(0,2*np.pi,n,endpoint=False);P=np.asarray(c)+r*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v)
    tri(P,np.tile(ax,(n,1)),np.c_[np.zeros(n-2,int),np.arange(1,n-1),np.arange(2,n)],m,UV)
# ---------- contorni ----------
def sag(u,a,pa,b,qb,pb=2.):   # larghezza relativa lungo u 0..1: poppa tonda (a), prua (b)
    k=np.clip((a-u)/a,0,1);w=np.maximum(0,1-k**pa)**(1/pa);f=np.clip((u-b)/(1-b),0,1);return w*np.maximum(0,1-f**pb)**(1/qb)
def staz(n=44,ap=.5):
    u=np.linspace(0,1,n);c=(1-np.cos(np.pi*u))/2;return ap*c+(1-ap)*u
class Contorno:
    """contorno in pianta: stazioni x, mezza larghezza w"""
    def __init__(s,x,w): s.x=np.asarray(x,float);s.w=np.asarray(w,float)
    def loop(s,ins=0.):
        x,w=s.x,s.w;P=np.r_[np.c_[x,w],np.c_[x[::-1],-w[::-1]]];keep=np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>1e-6]
        Q=P[keep];T=nrm(np.roll(Q,-1,0)-np.roll(Q,1,0));n=np.c_[-T[:,1],T[:,0]]
        N=np.zeros_like(P);j=np.cumsum(keep)-1;N=n[j%len(n)]
        return P-N*ins,N
    def wx(s,x): return np.interp(x,s.x,s.w)
def anello(cs,ys,m,inv=False,UVm=None):
    """fascia tra contorni successivi: cs=[(Contorno,rientro)], ys=[numero o f(x)]"""
    R=[]
    for (c,i),y in zip(cs,ys):
        L,_=c.loop(i);L=np.vstack([L,L[:1]]);yy=y(L[:,0]) if callable(y) else np.full(len(L),float(y));R.append(np.c_[L[:,0],yy,L[:,1]])
    grid(np.array(R),m,flip=not inv)
def tappo(c,ins,y,m,up=1,bomb=0.,nz=7,zf=None):
    """chiude un contorno (ponte, tetto) con bombatura"""
    L,_=c.loop(ins);n=len(c.x);S,Q=L[:n],L[n:][::-1];k=np.linspace(-1,1,3 if LOD else nz);P=[]
    for t in k:
        xz=(S+Q)/2+(S-Q)/2*t;yy=y(xz[:,0]) if callable(y) else np.full(n,float(y));wr=np.clip((S[:,1]-Q[:,1])/2/np.max(c.w),0,1);P.append(np.c_[xz[:,0],yy+bomb*(1-t*t)*wr**1.5,xz[:,1]])
    grid(np.array(P),m,ref=(0,up,0))
def tetto(c,y,m='tetto',mb='lato',sotto='soffitto',sp=.1,bomb=.12,r=.04):
    """tetto stondato: y(x) = quota del bordo di sotto"""
    f=y if callable(y) else (lambda x:np.full(np.shape(x),float(y)))
    lv=[(.05,0),(.0,.02),(0,sp-.02),(.02,sp),(.09,sp+.022)]
    if LOD:lv=[(0,0),(0,sp),(.09,sp+.02)]
    anello([(c,i) for i,_ in lv],[(lambda x,d=d:f(x)+d) for _,d in lv],mb)
    tappo(c,.09,lambda x:f(x)+sp+.022,m,1,bomb);tappo(c,.05,f,sotto,-1)
# ---------- pareti con finestre ----------
class Fianco:
    """parete lungo x sul lato sg (+1 dritta, -1 sinistra); q = sg*x cresce da sinistra a destra guardando da fuori"""
    def __init__(s,wf,sg,lean=None): s.wf=wf;s.sg=sg;s.lean=lean or (lambda y:np.zeros_like(y))
    def q(s,x): return s.sg*np.asarray(x,float)
    def P(s,q,y,off=0.):
        q,y=np.broadcast_arrays(np.asarray(q,float),np.asarray(y,float));x=s.sg*q;w=s.wf(x)-s.lean(y);N=s.N(q,y);return np.c_[x,y,s.sg*w]+N*(np.asarray(off)[...,None] if np.ndim(off) else off)
    def N(s,q,y):
        x=s.sg*np.asarray(q,float);y=np.asarray(y,float);e=.05;dw=(s.wf(x+e)-s.wf(x-e))/(2*e);dl=(s.lean(y+e)-s.lean(y-e))/(2*e);return nrm(np.c_[-dw,dl*np.ones_like(x),s.sg*np.ones_like(x)])
class Curva:
    """parete lungo un percorso in pianta (punti xz, da sinistra a destra guardando da fuori); q = lunghezza, 0 nel mezzo"""
    def __init__(s,pts,lean=None,mezzo=None,spig=False):
        s.p=np.asarray(pts,float);d=np.linalg.norm(np.diff(s.p,axis=0),axis=1);s.t=np.r_[0,np.cumsum(d)];s.t-=s.t[-1]/2 if mezzo is None else mezzo;s.lean=lean or (lambda y:np.zeros_like(y));s.spig=spig
        T=nrm(np.gradient(s.p,axis=0));s.nv=np.c_[-T[:,1],T[:,0]]
        s.sn=nrm(np.diff(s.p,axis=0));s.sn=np.c_[-s.sn[:,1],s.sn[:,0]]
    def N2(s,q):
        return nrm(np.c_[np.interp(q,s.t,s.nv[:,0]),np.interp(q,s.t,s.nv[:,1])])
    def P(s,q,y,off=0.):
        q,y=np.broadcast_arrays(np.asarray(q,float),np.asarray(y,float));q=q.ravel();y=y.ravel();n=s.N2(q);o=off-s.lean(y);return np.c_[np.interp(q,s.t,s.p[:,0])+n[:,0]*o,y,np.interp(q,s.t,s.p[:,1])+n[:,1]*o]
    def N(s,q,y): n=s.N2(np.ravel(q));y=np.ravel(y);dl=(s.lean(y+.05)-s.lean(y-.05))/.1;return nrm(np.c_[n[:,0],dl*np.ones(len(n)),n[:,1]])
def taglia(pg,passo,yb=()):
    a,b,c,d=pg.bounds;xs=np.linspace(a,c,max(1,int(np.ceil((c-a)/passo)))+1);ys=[b]+[y for y in yb if b<y<d]+[d];o=[]
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            r=pg.intersection(sbox(xs[i],ys[j],xs[i+1],ys[j+1]))
            if not r.is_empty:o.append(r)
    return o
def _polys(r): return [p for p in getattr(r,'geoms',[r]) if p.geom_type=='Polygon' and p.area>1e-6]
def lamina(W,pg,m,off=0.,passo=.7,yb=(),dentro=False,UV=None):
    if LOD:passo=max(passo,2.5)
    for r in taglia(pg,passo,yb):
        for p in _polys(r):
            V,I=poly2tri(p);P=W.P(V[:,0],V[:,1],off);N=W.N(V[:,0],V[:,1])
            fn=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]).sum(0);out=N.mean(0)
            if fn.dot(out)<0:I=I[:,::-1]
            if dentro:N=-N;I=I[:,::-1]
            tri(P,N,I,m,None if UV is None else UV(V))
def bordi(W,pg,m,o0,o1,passo=.7,solo_fori=False):
    if LOD:return
    for p in _polys(pg):
        for r in ([] if solo_fori else [p.exterior])+list(p.interiors):
            r=LineString(r.coords).segmentize(passo) if hasattr(LineString(r.coords),'segmentize') else r
            c=np.array(r.coords)[:,:2];a,b=W.P(c[:,0],c[:,1],o0),W.P(c[:,0],c[:,1],o1);cw=Polygon(c).exterior.is_ccw;ext=(not solo_fori and np.allclose(c[0],p.exterior.coords[0][:2]))
            A,B,C,D=a[:-1],a[1:],b[1:],b[:-1];N=nrm(np.cross(B-A,D-A))
            # verso: per l'esterno verso fuori dal poligono, per i fori verso il centro del foro
            t=np.diff(c,axis=0);n2=np.c_[t[:,1],-t[:,0]]*(1 if cw else -1)*(1 if ext else -1);mid=(c[:-1]+c[1:])/2;e=W.P(mid[:,0]+n2[:,0]*.01,mid[:,1]+n2[:,1]*.01)-W.P(mid[:,0],mid[:,1])
            fl=(N*e).sum(1)<0;N[fl]*=-1;k=len(A);j=np.arange(k);I=np.r_[np.c_[j,j+k,j+2*k],np.c_[j,j+2*k,j+3*k]];f2=np.r_[fl,fl];I[f2]=I[f2][:,::-1];tri(np.r_[A,B,C,D],np.r_[N,N,N,N],I,m)
def parete(W,pg,fin=(),m='lato',mi='interno',sp=.06,passo=.7,yb=(),guarn='gomma',barre=(),fori=(),vetro=True,tel='bianco'):
    """pg in (q,y); fin = finestre (poligoni in q,y); barre = frazioni di altezza dei montanti orizzontali"""
    if LOD:
        lamina(W,pg.difference(unary_union(list(fori))) if fori else pg,m,0,passo,yb)
        lamina(W,pg.difference(unary_union(list(fori))) if fori else pg,mi,-.03,passo,yb,True)
        for f in fin:lamina(W,f,'scuro',.02,5)
        return
    h=pg.difference(unary_union(list(fin)+list(fori))) if (len(fin)+len(fori)) else pg
    lamina(W,h,m,0,passo,yb);lamina(W,h,mi,-sp,passo,yb,True);bordi(W,h,m,-sp,0,passo)
    for f in fin:
        if vetro:lamina(W,f,'vetro',-.028,1.4)
        a=f.buffer(.032,join_style=1,quad_segs=3).difference(f.buffer(-.022,join_style=1,quad_segs=3));lamina(W,a,guarn,.012,1.4);bordi(W,a,guarn,-.03,.012,1.4)
        x0,y0,x1,y1=f.bounds
        for b in barre:
            yy=y0+(y1-y0)*b;B=sbox(x0-.1,yy-.022,x1+.1,yy+.022).intersection(f)
            for p in _polys(B):lamina(W,p,tel,-.012,2);bordi(W,p,tel,-.03,-.012,2)
def targa(W,q0,q1,y0,y1,reg,off=.012,m='bianco'):
    """decalcomania: rettangolo con l'immagine reg dell'atlante"""
    r=REG[reg];off=off+(.02 if LOD else 0);q=np.linspace(q0,q1,max(2,int((q1-q0)/(.4 if LOD else .2))+2));P=np.array([W.P(q,np.full(len(q),y),off) for y in(y0,y1)]);U=np.array([np.c_[r[0]+(q-q0)/(q1-q0)*(r[2]-r[0]),np.full(len(q),v)] for v in(r[3],r[1])])
    n=W.N([(q0+q1)/2],[(y0+y1)/2])[0];grid(P,'scritte' if reg in DEC else m,ref=n,UV=U.reshape(-1,2))
def finx(sg,x0,x1,y0,y1,r=.07,sk0=0,sk1=0):
    """finestra in x -> coordinate della parete; sk = inclinazione dei lati (spostamento in alto)"""
    p=Polygon([(x0,y0),(x1,y0),(x1+sk1,y1),(x0+sk0,y1)]);p=p.buffer(-r,join_style=2).buffer(r,quad_segs=1 if LOD else 3);return affinity.scale(p,sg,1,origin=(0,0))
def px(sg,pts): return Polygon([(sg*a,b) for a,b in pts]).buffer(0)
# ---------- ombra nei vertici ----------
def saldatura(L):
    P=np.vstack([a[0] for a in L]);N=np.vstack([a[1] for a in L]);U=np.vstack([a[2] for a in L]);o=np.cumsum([0]+[len(a[0]) for a in L]);I=np.vstack([a[3]+k for a,k in zip(L,o)])
    k=np.c_[np.round(P*2000),np.round(N*60),np.round(U*8192)].astype(np.int64);_,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();I=inv[I];I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])]
    return P[i],N[i],U[i],I
def fitto(P,N,U,I,mx):
    """divide i triangoli grandi per avere ombre morbide"""
    P,N,U=list(P),list(N),list(U);I=[tuple(t) for t in I];out=[]
    A=np.array
    mid={}
    def m(a,b):
        k=(a,b) if a<b else (b,a)
        if k not in mid:mid[k]=len(P);P.append((P[a]+P[b])/2);N.append(nrm(N[a]+N[b]));U.append((U[a]+U[b])/2)
        return mid[k]
    st=I
    while st:
        t=st.pop();l=[np.linalg.norm(P[t[i]]-P[t[(i+1)%3]]) for i in range(3)];k=int(np.argmax(l))
        if l[k]<mx:out.append(t);continue
        a,b,c=t[k],t[(k+1)%3],t[(k+2)%3];q=m(a,b);st+=[(a,q,c),(q,b,c)]
    return A(P),A(N),A(U),np.array(out)
def ao(parti,tutti,rays=56,dist=3.2,forza=.8):
    import trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    V=np.vstack([p[0] for p in tutti]);o=np.cumsum([0]+[len(p[0]) for p in tutti]);F=np.vstack([p[3]+k for p,k in zip(tutti,o)]);R=RayMeshIntersector(trimesh.Trimesh(V,F,process=False),scale_to_box=False);r=np.random.default_rng(3);out=[]
    for P,N,U,I in parti:
        h=np.zeros(len(P))
        for a in range(rays):
            d=r.normal(size=P.shape);d=nrm(nrm(d)+N*1.01);t=R._scene.run((P+N*.02).astype(np.float32),d.astype(np.float32),query='DISTANCE');h+=np.clip(1-np.minimum(t,1e3)/dist,0,1)**.8
        out.append(1-forza*h/rays)
    return out
# ---------- scrittura ----------
def scrivi(nome,G_,atlas,punti={},pivot={},mx=.6,q=88,tex=1024):
    nodi={};
    for (n,m),L in G_.d.items():nodi.setdefault(n,{})[m]=saldatura(L)
    opachi=[v for n,d in nodi.items() if not n.endswith('_lontano') for m,v in d.items() if m!='vetro'];bin_=bytearray();bv=[];ac=[];me=[];no=[];mats=[];mi={};rep={}
    def add(b,t=None,st=None):
        while len(bin_)%4:bin_.append(0)
        d=dict(buffer=0,byteOffset=len(bin_),byteLength=len(b));
        if t:d['target']=t
        if st:d['byteStride']=st
        bv.append(d);bin_.extend(b);return len(bv)-1
    T=dict(baseColorTexture=dict(index=0));DEF=dict(vernice=dict(name='vernice',pbrMetallicRoughness=dict(T,metallicFactor=0.,roughnessFactor=.48)),metallo=dict(name='metallo',pbrMetallicRoughness=dict(T,metallicFactor=.75,roughnessFactor=.34)),
        scritte=dict(name='scritte',pbrMetallicRoughness=dict(T,metallicFactor=0.,roughnessFactor=.5),alphaMode='MASK',alphaCutoff=.45),
        vetro=dict(name='vetro',pbrMetallicRoughness=dict(baseColorFactor=[.035,.055,.06,.62],metallicFactor=0.,roughnessFactor=.06),alphaMode='BLEND',doubleSided=True),luce=dict(name='luce',pbrMetallicRoughness=dict(T,metallicFactor=0.,roughnessFactor=.3),emissiveTexture=dict(index=0),emissiveFactor=[.9,.9,.9]))
    for n,d in nodi.items():
        pr=[];pv=np.array(pivot.get(n,(0,0,0)),float);c=0
        for m,(P,N,U,I) in d.items():
            lod=n.endswith('_lontano')
            if m!='vetro':
                if not lod:P,N,U,I=fitto(P,N,U,I,mx)
                C=ao([(P,N,U,I)],opachi if not lod else [v for mm,v in d.items() if mm!='vetro'],rays=56 if not lod else 40)[0]
            else:C=None
            if m not in mi:mi[m]=len(mats);mats.append(DEF[m])
            Q=(P-pv).astype('<f4');A={};A['POSITION']=len(ac);ac.append(dict(bufferView=add(Q.tobytes(),34962,12),componentType=5126,count=len(P),type='VEC3',min=[float(a) for a in Q.min(0)],max=[float(a) for a in Q.max(0)]))
            N=nrm(N);N[np.linalg.norm(N,axis=1)<.5]=(0,1,0);nn=np.c_[np.round(N*127),np.zeros(len(N))].astype(np.int8);A['NORMAL']=len(ac);ac.append(dict(bufferView=add(nn.tobytes(),34962,4),componentType=5120,normalized=True,count=len(P),type='VEC3'))
            if m!='vetro':
                A['TEXCOORD_0']=len(ac);ac.append(dict(bufferView=add(np.round(np.clip(U,0,1)*65535).astype('<u2').tobytes(),34962,4),componentType=5123,normalized=True,count=len(P),type='VEC2'))
                c8=np.clip(C*255,0,255).astype(np.uint8);A['COLOR_0']=len(ac);ac.append(dict(bufferView=add(np.c_[c8,c8,c8,np.full(len(c8),255,np.uint8)].tobytes(),34962,4),componentType=5121,normalized=True,count=len(P),type='VEC4'))
            big=len(P)>65535;ii=len(ac);ac.append(dict(bufferView=add(I.astype('<u4' if big else '<u2').tobytes(),34963),componentType=5125 if big else 5123,count=int(I.size),type='SCALAR'));pr.append(dict(attributes=A,indices=ii,material=mi[m]));c+=len(I)
        me.append(dict(name=n,primitives=pr));e=dict(name=n,mesh=len(me)-1)
        if n in pivot:e['translation']=[float(a) for a in pv]
        no.append(e);rep[n]=c
    no+=[dict(name=k,translation=[float(a) for a in v]) for k,v in punti.items()]
    im=add(cv2.imencode('.webp',cv2.resize(np.asarray(atlas),(tex,tex),interpolation=cv2.INTER_AREA)[...,[2,1,0,3]],[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes())
    while len(bin_)%4:bin_.append(0)
    j=dict(asset=dict(version='2.0',generator='clickVenice mezzi'),extensionsUsed=['EXT_texture_webp','KHR_mesh_quantization'],extensionsRequired=['EXT_texture_webp','KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=list(range(len(no))))],nodes=no,meshes=me,accessors=ac,bufferViews=bv,materials=mats,
        images=[dict(bufferView=im,mimeType='image/webp',name='atlante')],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],textures=[dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=0)))],buffers=[dict(byteLength=len(bin_))])
    J=json.dumps(j,separators=(',',':')).encode();J+=b' '*(-len(J)%4);open(nome,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(bin_))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(bin_),0x4E4942)+bytes(bin_))
    print(nome,round((28+len(J)+len(bin_))/1024),'KB',rep)
# ---------- pittura ----------
F='/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf'
rng=np.random.default_rng(11)
def rumore(h,w,sc,seed=0):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1.
    for k in range(4):
        q=max(2,int(h/sc*2**k)),max(2,int(w/sc*2**k));o+=a*cv2.resize(r.random(q).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a*=.5
    return (o-o.min())/(o.max()-o.min())
def hexc(s): return np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)
class Atlante:
    def __init__(s): s.a=np.full((TEX,TEX,3),200,np.float32);s.al=np.full((TEX,TEX),255,np.uint8);s.sx=8;s.sy=TEX-72
    def reg(s,n,x,y,w,h): REG[n]=(x/TEX,y/TEX,(x+w)/TEX,(y+h)/TEX);return s.a[y:y+h,x:x+w]
    def tinte(s,d):
        for n,c in d.items():
            s.a[s.sy:s.sy+32,s.sx:s.sx+32]=hexc(c);SW[n]=((s.sx+16)/TEX,(s.sy+16)/TEX);s.sx+=36
            if s.sx>TEX-40:s.sx=8;s.sy+=34
    def scritta(s,n,x,y,w,h,t,bg,fg,size,font='Bold',fn=None,sk=0):
        k=2;im=Image.new('RGB',(w*k,h*k),tuple(int(v) for v in hexc(bg)));d=ImageDraw.Draw(im)
        if fn:fn(d,w*k,h*k)
        if t:
            f=ImageFont.truetype(F%font,int(size*k));b=d.textbbox((0,0),t,font=f)
            if b[2]-b[0]>w*k*.94:f=ImageFont.truetype(F%font,int(size*k*w*k*.94/(b[2]-b[0])));b=d.textbbox((0,0),t,font=f)
            d.text((w*k/2-(b[0]+b[2])/2,h*k/2-(b[1]+b[3])/2),t,font=f,fill=tuple(int(v) for v in hexc(fg)))
        o=np.asarray(im.resize((w,h),Image.LANCZOS),np.float32);R_=s.reg(n,x,y,w,h)
        if n in DEC:
            b_,f_=hexc(bg),hexc(fg);s.al[y:y+h,x:x+w]=np.clip(((o-b_)@(f_-b_))/((f_-b_)@(f_-b_))*255,0,255);o=f_;s.al[max(0,y-5):y+5,x:x+w]=0;s.al[y+h-5:y+h+5,x:x+w]=0;s.al[y:y+h,max(0,x-5):x+5]=0;s.al[y:y+h,x+w-5:x+w+5]=0
        R_[:]=o
    def img(s): return np.dstack([np.clip(s.a,0,255).astype(np.uint8),s.al])
def dipingi_lato(A,h,bande,sheer,sporco=1.,cole=(),ruggine=(),chiaro='#f1f1ec',y_acq=.0,seed=0):
    """bande=[(funzione quota superiore(x), colore)] dal basso verso l'alto"""
    a=A.reg('lato',0,0,TEX,h);x=X0+(np.arange(TEX)+.5)/TEX*(X1-X0);y=Y1-(np.arange(h)+.5)/h*(Y1-Y0);XX,YY=np.meshgrid(x,y);a[:]=hexc(chiaro)
    
    for f,c in bande[::-1]:k=np.clip((f(XX)-YY)*h/(Y1-Y0)+.5,0,1)[...,None];a[:]=a*(1-k)+hexc(c)*k
    n1=rumore(h,TEX,60,seed+1);n2=rumore(h,TEX,9,seed+2);st=cv2.resize(np.random.default_rng(seed+5).random((6,TEX//3)).astype(np.float32),(TEX,h),interpolation=cv2.INTER_LINEAR)
    a*=(1-.07*sporco*(n1-.3)-.05*sporco*(n2-.5))[...,None]
    ss=sheer(XX);k=np.clip(1-(YY-ss)/.7,0,1)*(YY>ss)*np.clip(st*1.7-.75,0,1)*.32*sporco*np.clip((X1*.8-XX)/2,.12,1);a[:]=a*(1-k[...,None])+hexc('#8d7a55')*k[...,None]      # colature sopra il bottazzo
    k=np.clip(1-np.abs(YY-y_acq-.12)/.22,0,1)*(.35+.5*n2)*sporco;a[:]=a*(1-k[...,None])+hexc('#3c4231')*k[...,None]        # alghe al galleggiamento
    k=np.clip((n2-.62)*5,0,1)*np.clip(1-np.abs(YY-.22)/.45,0,1)*(YY<ss)*.55*sporco;a[:]=a*(1-k[...,None])+hexc('#6b3a26')*k[...,None]
    r=np.random.default_rng(seed+9)
    for (rx,ry,l,w,f) in ruggine:
        j=np.clip(1-np.abs(XX-rx-.03*np.sin(YY*9))/w,0,1)*np.clip((ry-YY)/.05,0,1)*np.clip(1-(ry-YY)/l,0,1)*f;a[:]=a*(1-j[...,None])+hexc('#b26a1f')*j[...,None]
    for lx in cole:a[:,int((lx-X0)/(X1-X0)*TEX)]*=.93
    return a,XX,YY
def dipingi_piano(A,n,y,h,col,righe=0,seed=0,sporco=1.):
    a=A.reg(n,0,y,TEX,h);a[:]=hexc(col);a*=(1-.16*sporco*(rumore(h,TEX,70,seed)-.35)-.08*(rumore(h,TEX,6,seed+1)-.5))[...,None]
    if righe:
        for i in range(0,TEX,righe):a[:,i:i+1]*=.86
    return a
