import numpy as np, math, struct, json, io
import mapbox_earcut as ec
from skimage import measure
import fast_simplification
A=lambda a:np.asarray(a,float)
class Kit:
    def __init__(s,tile): s.P={}; s.tile=tile; s.xf=None
    def add(s,m,V,F,UV=None,N=None,size=None,crease=38,to=None):
        V=A(V).reshape(-1,3);F=np.asarray(F,int).reshape(-1,3).copy()
        if to is not None and len(F):
            q=V[F];b=((np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]))*(A(to)-q.mean(1))).sum(1)<0;F[b]=F[b][:,::-1]
        if not len(F): return
        n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);ok=np.linalg.norm(n,axis=1)>1e-9;F=F[ok]
        if s.xf is not None:
            M=s.xf;V=V@M[:3,:3].T+M[:3,3]
            if N is not None:N=A(N)@M[:3,:3].T
            if np.linalg.det(M[:3,:3])<0:F=F[:,::-1]
        # vertici separati per faccia
        v=V[F];uv=None if UV is None else A(UV).reshape(-1,2)[F]
        nn=None if N is None else A(N)[F]
        if uv is None:
            t=s.tile.get(m,2.);fn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);ax=np.abs(fn).argmax(1);uv=np.zeros((len(v),3,2))
            for a,(i,j) in enumerate([(2,1),(0,2),(0,1)]):
                k=ax==a;uv[k,:,0]=v[k][:,:,i]/t;uv[k,:,1]=-v[k][:,:,j]/t
        s.P.setdefault(m,[]).append([v,uv,nn,size,crease])
    def mirror(s,f):   # f due volte: normale e specchiata in x
        o=s.xf;f(1);M=np.diag([-1.,1,1,1]);s.xf=M if o is None else o@M;f(-1);s.xf=o
    amico=None
    def at(s,M,f):
        o=s.xf;s.xf=M if o is None else o@M;a=s.amico;oa=a.xf if a else None
        if a:a.xf=s.xf
        f();s.xf=o
        if a:a.xf=oa
    # --- forme
    def box(s,m,x0,x1,y0,y1,z0,z1,skip='',size=None):
        c=[[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]]
        f={'b':(0,3,2,1),'f':(4,5,6,7),'d':(0,1,5,4),'u':(3,7,6,2),'l':(0,4,7,3),'r':(1,2,6,5)};F=[]
        for k,q in f.items():
            if k not in skip:F+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
        s.add(m,c,F,size=size)
    def quad(s,m,a,b,c,d,uv=((0,1),(1,1),(1,0),(0,0)),size=None,to=None): s.add(m,[a,b,c,d],[(0,1,2),(0,2,3)],uv,size=size,to=to)
    def grid(s,m,P,UV=None,N=None,flip=False,size=None,crease=38,to=None):
        P=A(P);r,c=P.shape[:2];i=np.arange(r*c).reshape(r,c);a,b,d,e=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel()
        F=np.concatenate([np.c_[a,b,d],np.c_[a,d,e]]);F=F[:,::-1] if flip else F
        s.add(m,P.reshape(-1,3),F,None if UV is None else A(UV).reshape(-1,2),None if N is None else A(N).reshape(-1,3),size=size,crease=crease,to=to)
    def lathe(s,m,x,z,prof,n=16,a0=0,a1=2*math.pi,uvs=None,twist=None,crease=38):
        p=A(prof);t=np.linspace(a0,a1,n+1);T=s.tile.get(m,2.)
        P=np.zeros((len(p),n+1,3));P[:,:,0]=x+p[:,0:1]*np.sin(t);P[:,:,2]=z+p[:,0:1]*np.cos(t);P[:,:,1]=p[:,1:2]
        r=p[:,0].max();k=max(1,round(2*math.pi*r/T)) if uvs is None else uvs[0]
        UV=np.zeros((len(p),n+1,2));UV[:,:,0]=t/(2*math.pi)*k;UV[:,:,1]=-p[:,1:2]/(T if uvs is None else uvs[1])
        s.grid(m,P,UV,flip=False,crease=crease)
    def poly(s,m,ext,holes=(),fr=lambda u,v:(u,v,0),flip=False,size=None,uv=None,cell=None,to=None):
        if cell:
            from shapely.geometry import Polygon,box
            from shapely.ops import triangulate
            import shapely
            Q=Polygon(ext,[h for h in holes]).buffer(0);a0,b0,a1,b1=Q.bounds;nx=max(1,round((a1-a0)/cell));ny=max(1,round((b1-b0)/cell));VV=[];FF=[]
            for i in range(nx):
                for j in range(ny):
                    c=Q.intersection(box(a0+(a1-a0)*i/nx,b0+(b1-b0)*j/ny,a0+(a1-a0)*(i+1)/nx,b0+(b1-b0)*(j+1)/ny))
                    for p in getattr(c,'geoms',[c]):
                        if p.geom_type!='Polygon' or p.area<1e-6:continue
                        r=A(p.exterior.coords)[:-1];
                        if not p.exterior.is_ccw:r=r[::-1]
                        hs=[A(h.coords)[:-1] for h in p.interiors];pp=np.concatenate([r]+hs);e=np.cumsum([len(r)]+[len(h) for h in hs]).astype(np.uint32);f=ec.triangulate_float64(pp,e).reshape(-1,3).astype(int)
                        t=pp[f];u1,u2=t[:,1]-t[:,0],t[:,2]-t[:,0];ar=u1[:,0]*u2[:,1]-u1[:,1]*u2[:,0];f[ar<0]=f[ar<0][:,::-1];FF.append(f+sum(map(len,VV)));VV.append(pp)
            P=np.concatenate(VV);F=np.concatenate(FF);s.add(m,A([fr(*p) for p in P]),F[:,::-1] if flip else F,None if uv is None else A([uv(*p) for p in P]),size=size,to=to);return
        rings=[A(ext)]+[A(h) for h in holes];P=np.concatenate(rings);e=np.cumsum([len(r) for r in rings]).astype(np.uint32)
        F=ec.triangulate_float64(P,e).reshape(-1,3)
        q=P[F];e1,e2=q[:,1]-q[:,0],q[:,2]-q[:,0];ar=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];F[ar<0]=F[ar<0][:,::-1]
        V=A([fr(*p) for p in P]);s.add(m,V,F[:,::-1] if flip else F,None if uv is None else A([uv(*p) for p in P]),size=size,to=to)
    def sweep(s,m,path,prof,closed=False,ends=True,size=None,uvt=None,flip=False):
        """path in pianta (x,z), percorso con l'esterno a DESTRA nel verso di marcia visto dall'alto (x a destra, z verso chi guarda = giu); prof (fuori,y) dal basso in alto"""
        p=A(path);n=len(p);q=A(prof)
        d=np.roll(p,-1,0)-p
        if not closed:d=d[:-1]
        d/=np.linalg.norm(d,axis=1)[:,None]+1e-12;nr=np.c_[-d[:,1],d[:,0]]
        M=np.zeros((n,2))
        for i in range(n):
            a=nr[i-1] if (i>0 or closed) else None;b=nr[i] if (i<len(nr)) else (nr[0] if closed else None)
            if a is None:M[i]=b
            elif b is None:M[i]=a
            else:
                k=a+b;M[i]=k/max(.35,1+a@b)
        idx=list(range(n))+([0] if closed else [])
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[idx],axis=0),axis=1))]
        T=uvt or s.tile.get(m,2.);pl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        for j in range(len(idx)-1):
            a,b=idx[j],idx[j+1]
            P=np.zeros((len(q),2,3))
            for c,k in enumerate((a,b)):
                P[:,c,0]=p[k,0]+q[:,0]*M[k,0];P[:,c,2]=p[k,1]+q[:,0]*M[k,1];P[:,c,1]=q[:,1]
            UV=np.zeros((len(q),2,2));UV[:,0,0]=L[j]/T;UV[:,1,0]=L[j+1]/T;UV[:,:,1]=-pl[:,None]/T
            s.grid(m,P,UV,size=size,flip=flip)
        if ends and not closed:
            for k,fl in((0,False),(n-1,True)):
                s.poly(m,[(o,y) for o,y in q],fr=lambda o,y:(p[k,0]+o*M[k,0],y,p[k,1]+o*M[k,1]),flip=fl!=flip)
    def tube(s,m,pts,r,n=6):
        P=A(pts);r=np.broadcast_to(r,len(P));G=np.zeros((len(P),n+1,3))
        for i in range(len(P)):
            d=P[min(i+1,len(P)-1)]-P[max(i-1,0)];d/=np.linalg.norm(d)+1e-9;u=np.cross(d,[0,1,0.01]);
            if np.linalg.norm(u)<.05:u=np.cross(d,[1,0,0])
            u/=np.linalg.norm(u);w=np.cross(d,u)
            for j in range(n+1):
                a=2*math.pi*j/n;G[i,j]=P[i]+r[i]*(math.cos(a)*u+math.sin(a)*w)
        s.grid(m,G,crease=80)
def T3(x=0,y=0,z=0,ry=0,s=1,rz=0,rx=0,sx=1):
    c,k=math.cos(ry),math.sin(ry);R=np.array([[c,0,k],[0,1,0],[-k,0,c]]);c,k=math.cos(rz),math.sin(rz);R=R@np.array([[c,-k,0],[k,c,0],[0,0,1]]);c,k=math.cos(rx),math.sin(rx);R=R@np.array([[1,0,0],[0,c,-k],[0,k,c]])
    M=np.eye(4);M[:3,:3]=R@np.diag([s*sx,s,s]);M[:3,3]=(x,y,z);return M
def split(v,uv,nn,mx):
    """divide i lati lunghi in modo conforme"""
    for _ in range(9):
        e=np.linalg.norm(v-np.roll(v,-1,1),axis=2);L=e>mx  # lato i: i->i+1
        if not L.any():break
        c=L.sum(1);out=[[v[c==0],uv[c==0],None if nn is None else nn[c==0]]]
        X=lambda a,i:a[:,i%3];
        def cut(sel,k):  # ruota
            i=np.arange(3);r=(i+k)%3;return v[sel][:,r],uv[sel][:,r],None if nn is None else nn[sel][:,r]
        def emit(T,comb):
            for q in comb:
                def g(a):
                    return np.stack([a[:,p] if isinstance(p,int) else (a[:,p[0]]+a[:,p[1]])/2 for p in q],1)
                out.append([g(T[0]),g(T[1]),None if T[2] is None else g(T[2])])
        for k in range(3):
            s=(c==1)&L[:,k]
            if s.any():emit(cut(s,k),[(0,(0,1),2),((0,1),1,2)])
            s=(c==2)&~L[:,(k+2)%3]
            if s.any():emit(cut(s,k),[(0,(0,1),(1,2)),(0,(1,2),2),((0,1),1,(1,2))])
        s=c==3
        if s.any():emit(cut(s,0),[(0,(0,1),(2,0)),((0,1),1,(1,2)),((2,0),(1,2),2),((0,1),(1,2),(2,0))])
        v=np.concatenate([o[0] for o in out]);uv=np.concatenate([o[1] for o in out]);nn=None if nn is None else np.concatenate([o[2] for o in out])
    return v,uv,nn
def finish(K,mx,mxm={}):
    """-> dict mat: V,N,UV,F"""
    R={}
    for m,L in K.P.items():
        Vs,Ns,Us=[],[],[]
        for v,uv,nn,size,cr in L:
            v,uv,nn=split(v,uv,nn,size or mxm.get(m,mx));fn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);ar=np.linalg.norm(fn,axis=1);ok=ar>1e-9;v,uv,fn,ar=v[ok],uv[ok],fn[ok],ar[ok];nn=None if nn is None else nn[ok]
            if nn is None:
                key=np.round(v.reshape(-1,3)*2000).astype(np.int64);_,g=np.unique(key,axis=0,return_inverse=True);g=g.ravel();u=fn/ar[:,None];nn=np.repeat(u[:,None],3,1).reshape(-1,3).copy()
                o=np.argsort(g,kind='stable');gs=g[o];st=np.r_[0,np.flatnonzero(np.diff(gs))+1,len(gs)];cc=math.cos(math.radians(cr));wf=np.repeat(fn,3,0);uf=np.repeat(u,3,0)
                cnt=np.diff(st)
                for sz in np.unique(cnt):
                    if sz==1:continue
                    ii=o[st[:-1][cnt==sz][:,None]+np.arange(sz)];a=uf[ii];w=wf[ii];W=(np.einsum('nid,njd->nij',a,a)>cc).astype(float);r=np.einsum('nij,njd->nid',W,w);r/=np.linalg.norm(r,axis=2)[:,:,None]+1e-12;nn[ii.ravel()]=r.reshape(-1,3)
                nn=nn.reshape(-1,3,3)
            Vs.append(v);Ns.append(nn);Us.append(uv)
        v=np.concatenate(Vs).reshape(-1,3);n=np.concatenate(Ns).reshape(-1,3);u=np.concatenate(Us).reshape(-1,2)
        key=np.c_[np.round(v*2000),np.round(n*60),np.round(u*1000)].astype(np.int64);_,i,g=np.unique(key,axis=0,return_index=True,return_inverse=True)
        R[m]=dict(V=v[i],N=n[i]/(np.linalg.norm(n[i],axis=1)[:,None]+1e-9),U=u[i],F=g.ravel().reshape(-1,3));F=R[m]['F'];R[m]['F']=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])]
    return R
# ---- forme organiche (SDF)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def cap(P,a,b,r0,r1=None):
    a,b=A(a),A(b);r1=r0 if r1 is None else r1;ba=b-a;t=np.clip(((P-a)@ba)/(ba@ba+1e-9),0,1);return np.linalg.norm(P-a-t[...,None]*ba,axis=-1)-(r0+(r1-r0)*t)
def ell(P,c,r): q=(P-A(c))/A(r);k=np.linalg.norm(q,axis=-1);return (k-1)*min(r)
def sdfmesh(fn,lo,hi,res,tris):
    lo,hi=A(lo),A(hi);n=np.ceil((hi-lo)/res).astype(int)+1;g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*res for i in range(3)],indexing='ij'),-1).astype(np.float32)
    D=fn(g).astype(np.float32);D[0]=D[-1]=1;D[:,0]=D[:,-1]=1;D[:,:,0]=D[:,:,-1]=1
    v,f,_,_=measure.marching_cubes(D,0,spacing=(res,)*3)
    if len(f)>tris: v,f=fast_simplification.simplify(v.astype(np.float32),f.astype(np.int32),target_count=tris)
    from scipy.ndimage import map_coordinates as mc
    G=np.gradient(D,res);N=np.stack([mc(q,(v/res).T,order=1) for q in G],-1);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9;v=v+lo
    fn_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (fn_*N[f[:,0]]).sum()<0:f=f[:,::-1]
    return v,f,N
def fig(seed=0,armL=((-.19,.62,.05),(-.06,.60,.15)),armR=((.19,.60,.05),(.10,.52,.17)),wings=0,beard=1,turn=.2,lean=.02,seat=0,kid=0,tris=1300,attr=None):
    """figura drappeggiata alta 1, piedi a y 0, guarda +z"""
    R=np.random.RandomState(seed);ph=R.uniform(0,6.28,8)
    def f(P):
        x,y,z=P[...,0],P[...,1],P[...,2];sx=lean*np.sin((y-.1)*5);Q=np.stack([x-sx,y,z],-1)
        th=np.arctan2(Q[...,0],Q[...,2]);
        if seat:   # seduto/inginocchiato: gambe piegate avanti
            b=smin(cap(Q,(-.06,.42,0),(-.09,.36,.24),.1,.075),cap(Q,(.06,.42,0),(.1,.30,.22),.1,.075),.07);b=smin(b,cap(Q,(-.09,.36,.24),(-.08,.04,.20),.07,.05),.05);b=smin(b,cap(Q,(.1,.30,.22),(.13,.03,.08),.07,.05),.05);b=smin(b,cap(Q,(0,.40,-.03),(0,.1,-.06),.13,.16),.1)
            fold=.012*np.sin(26*Q[...,1]+5*Q[...,0]+ph[0]+2*np.sin(9*Q[...,2]))+.008*np.sin(40*Q[...,0]+12*Q[...,1]+ph[1])
        else:
            h=np.clip(y/.5,0,1);r=.155-.045*h;d2=np.sqrt((Q[...,0]/1.12)**2+(Q[...,2]/.86)**2)
            amp=.032*(1-.7*h);fo=amp*(np.sin(7*th+ph[0]+3.5*y+1.2*np.sin(6*y+ph[1]))+.6*np.sin(12*th+ph[2]-5*y))
            b=np.maximum((d2-r-fo)*.75,np.maximum(y-.55,-y+.012));b=smin(b,cap(Q,(.055,.46,.05),(.065,.22,.115),.05,.045),.05)   # ginocchio avanti
            b=np.minimum(b,ell(Q,(.07,.02,.13),(.035,.022,.07)));b=np.minimum(b,ell(Q,(-.06,.02,.10),(.035,.022,.07)))
            fold=.011*np.sin(34*(y+.55*Q[...,0])+ph[3]+2*np.sin(8*Q[...,0]))
        t=smin(ell(Q,(0,.66,0),(.115,.15,.078)),ell(Q,(0,.50,0),(.105,.1,.08)),.08);t=smin(t,cap(Q,(-.105,.765,0),(.105,.765,0),.045),.05)
        b=smin(b+fold*(.6 if not seat else 1),t+fold,.05)
        sash=np.abs(y-.60+.75*Q[...,0]+.02*np.sin(18*Q[...,0]+ph[4]))-.045;s1=np.maximum(t-.028+.011*np.sin(62*(y+.75*Q[...,0])),sash*.7);b=smin(b,s1,.02)
        if not seat: cl=np.maximum(np.sqrt((Q[...,0]/1.05)**2+((Q[...,2]+.03)/.9)**2)-(.165-.02*np.clip(y/.7,0,1)+.024*np.sin(9*th+ph[5]+4*y)),np.maximum(y-.76,.10-y+.10*np.cos(th*1.5+ph[6])));cl=np.maximum(cl,-(np.cos(th+1.9)*-1+.05)*.12);b=smin(b,np.maximum(cl,-(cl+.03)),.02) if R is None else smin(b,cl,.015)
        for S,(e,h_) in((-1,armL),(1,armR)):
            sh=(S*.125,.765,0);b=smin(b,cap(Q,sh,e,.048,.045)+.006*np.sin(60*y+ph[1]),.03);b=smin(b,cap(Q,e,h_,.042,.026),.015);b=np.minimum(b,ell(Q,h_,(.03,.035,.03)))
        hx=.012*math.sin(turn*3);b=smin(b,cap(Q,(0,.80,0),(hx,.87,.012),.036),.02);c=(hx,.925,.018);ct,st=math.cos(turn),math.sin(turn)
        H=np.stack([(Q[...,0]-c[0])*ct-(Q[...,2]-c[2])*st,y-c[1],(Q[...,0]-c[0])*st+(Q[...,2]-c[2])*ct],-1)
        hd=ell(H,(0,0,0),(.046,.062,.054));hd=smin(hd,ell(H,(0,-.005,.052),(.010,.018,.014)),.01);hd=np.maximum(hd,-ell(H,(-.018,.008,.056),(.011,.007,.01)));hd=np.maximum(hd,-ell(H,(.018,.008,.056),(.011,.007,.01)))
        cur=.007*np.sin(120*H[...,0]+ph[1])*np.sin(110*H[...,1]);hd=smin(hd,ell(H,(0,.022,-.014),(.056,.058,.056))+cur,.008)
        if beard:hd=smin(hd,ell(H,(0,-.05,.036),(.03,.042,.024))+cur,.01)
        b=np.minimum(b,hd)
        if wings:
            for S in(-1,1):
                w=np.stack([Q[...,0]*S,y,Q[...,2]],-1);u=(w[...,0]-.04);cz=-.09-.35*np.clip(u,0,1)*wings;sp=np.clip(u/.36,0,1);top=.76+.40*np.sin(sp*1.75)**.9;bot=.60-.55*sp*(1-sp)+.42*sp**1.6
                fe=.010*np.abs(np.sin(44*(w[...,0]*.95-.38*y)));ww=np.maximum(np.maximum(np.abs(w[...,2]-cz)-.012-fe*1.1,np.maximum(y-top,bot-y+fe*2.2)*.7),np.maximum(-u,u-.37));b=np.minimum(b,ww)
        if attr:b=np.minimum(b,attr(Q))
        return b
    W=.5 if wings else .30;mx=max([W]+[abs(q[0])+.08 for a in(armL,armR) for q in a]);my=max([1.0]+[q[1]+.07 for a in(armL,armR) for q in a]);mz=max([.24]+[abs(q[2])+.08 for a in(armL,armR) for q in a]+([.34] if seat or wings else []))
    if attr:mx,my,mz=max(mx,.4),max(my,1.12),max(mz,.3)
    return sdfmesh(f,(-mx,-.02,-mz),(mx,my+(.12 if wings else .03),mz),.0085,tris)
LR,LC=6,5
def leafcap(K,m,F,r,h,y0,flat=None,n=8,mv=None):
    """capitello corinzio; flat=(mezza larghezza,sporgenza): da lesena (solo davanti e ai lati)"""
    def leaf(c,out,ri,yb,ht,w,cur):
        T=np.linspace(0,1,LR);P=np.zeros((LR,LC,3));side=np.array([out[2],0,-out[0]])
        for i,t in enumerate(T):
            o=ri+.02+cur*(max(0,t-.45)/.55)**2.0*1.3+.02*math.sin(t*3);y=yb+ht*(t if t<.86 else .86-(t-.86)*.9);ww=w*(math.sin(min(1,t*1.15+.22)*2.6)**.7 if t<.99 else .25)*(1+.16*(i%2))
            for j,q in enumerate(np.linspace(-1,1,LC)): P[i,j]=c+out*(o-.10*h*q*q*.5+.03*h*(1-abs(q)))+side*(q*ww);P[i,j,1]=y-.05*ht*q*q
        K.grid(m,P,flip=False,crease=70);(K.grid(m,P-out*.012,flip=True,crease=70) if LR>5 else None)
    def vol(c,out,y,s):
        side=np.array([out[2],0,-out[0]]);pts=[]
        for t in np.linspace(0,1,11 if LR>5 else 7):
            a=2.2-t*(7.2 if LR>5 else 5.6);rr=s*(1-t*.78);pts.append(c+out*(rr*math.cos(a))+np.array([0,y+rr*math.sin(a),0]))
        K.tube(m,pts,np.linspace(.2,.1,len(pts))*s*1.5,4 if LR>5 else 3)
    if flat is None:
        x,z=F
        K.lathe(m,x,z,[(r*1.02,y0-.03*h),(r*1.12,y0),(r*1.02,y0+.05*h),(r*.98,y0+.55*h),(r*1.2,y0+.84*h),(r*1.32,y0+.88*h)],16)
        c=A((x,0,z))
        for row,(yb,ht,cu,off) in enumerate([(.03,.42,.30,0),(.25,.50,.34,.5)]):
            for i in range(n):
                a=2*math.pi*(i+off)/n;leaf(c,A((math.sin(a),0,math.cos(a))),r*.98,y0+yb*h,ht*h,r*.36,cu*h*.55)
        a_=r*1.42;P=[]
        for i in range(4):
            a=math.pi/4+i*math.pi/2;d=A((math.sin(a),0,math.cos(a)));vol(c+d*(r*1.22),d,y0+.74*h,.15*h)
            b=a+math.pi/2;p0=A((math.sin(a),math.cos(a)))*a_*1.30;p1=A((math.sin(b),math.cos(b)))*a_*1.30;mid=(p0+p1)/2
            for t in(.06,.3,.5,.7,.94):
                q=p0+(p1-p0)*t;q=q-mid/np.linalg.norm(mid)*.20*r*math.sin(t*math.pi);P.append((x+q[0],z+q[1]))
            f=A((math.sin(a+math.pi/4),0,math.cos(a+math.pi/4)));K.lathe(m,x+f[0]*r*1.3,z+f[2]*r*1.3,[(0,y0+.86*h),(.13*r,y0+.89*h),(.16*r,y0+.95*h),(0,y0+1.0*h)],6)
        K.sweep(m,P,[(-.06*r,y0+.88*h),(0,y0+.9*h),(.02,y0+.95*h),(.05*r,y0+h)],closed=True);K.poly(m,P,fr=lambda u,v:(u,y0+.885*h,v))
    else:
        w,p=flat;x,z=F
        K.box(m,x-w,x+w,y0,y0+.9*h,z-.05,z+p,skip='b')
        c=A((x,0,z+p));o=A((0,0,1));ru=[(-.66,0),(0,0),(.66,0)];
        for u,_ in ru:leaf(c+A((u*w,0,0)),o,-.02,y0+.02*h,.42*h,w*.36,.17*h)
        for u in(-1,-.33,.33,1):leaf(c+A((u*w*.98,0,0)),o,-.02,y0+.26*h,.48*h,w*.36,.19*h)
        for S in(-1,1):
            d=A((S*.72,0,.72));vol(A((x+S*w*.95,0,z+p)),d,y0+.74*h,.16*h)
            leaf(A((x+S*w,0,z+p*.5)),A((S*1.,0,0)),-.02,y0+.03*h,.45*h,p*.4,.13*h)
        K.sweep(m,[(x-w,z-.05),(x-w,z+p),(x+w,z+p),(x+w,z-.05)],[(.0,y0+.88*h),(.05*h,y0+.9*h),(.07*h,y0+.95*h),(.13*h,y0+h)],ends=False)
        K.lathe(m,x,z+p+.08*h,[(0,y0+.86*h),(.07*h,y0+.89*h),(.08*h,y0+.95*h),(0,y0+h)],6)
# ---- glb
def glb(path,nodes,mats,imgs):
    """nodes: [(nome,[(mat,V,N|None,U,C uint8 rgb,F)])]; mats: [(nome,img|None,colore,opz)]; imgs:[bytes webp]"""
    B=bytearray();bv=[];ac=[]
    def view(b,t=None,st=None):
        while len(B)%4:B.append(0)
        o=len(B);B.extend(b);d=dict(buffer=0,byteOffset=o,byteLength=len(b));
        if t:d['target']=t
        if st:d['byteStride']=st
        bv.append(d);return len(bv)-1
    def acc(b,ct,n,ty,norm=False,mn=None,mx=None,t=34962,st=None):
        d=dict(bufferView=view(b,t,st),componentType=ct,count=n,type=ty)
        if norm:d['normalized']=True
        if mn is not None:d['min'],d['max']=mn,mx
        ac.append(d);return len(ac)-1
    J=dict(asset=dict(version='2.0'),extensionsUsed=['EXT_texture_webp','KHR_mesh_quantization','KHR_materials_unlit'],extensionsRequired=['EXT_texture_webp','KHR_mesh_quantization'],scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)])
    for i in imgs:J['images'].append(dict(mimeType='image/webp',bufferView=view(i)));J['textures'].append(dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=len(J['images'])-1))))
    for nm,im,co,op in mats:
        p=dict(baseColorFactor=list(co)+[1],metallicFactor=0,roughnessFactor=.8)
        if im is not None:p['baseColorTexture']=dict(index=im)
        d=dict(name=nm,pbrMetallicRoughness=p);d.update(op);J['materials'].append(d)
    for nm,prs in nodes:
        allv=np.concatenate([p[1] for p in prs]);lo=allv.min(0);sc=float((allv.max(0)-lo).max())/65535;pr=[]
        PR=[]
        for m,V,N,U,C,F in prs:
            if len(V)<=65535:PR.append((m,V,N,U,C,F));continue
            o=np.argsort(V[F[:,0],2]+V[F[:,0],0]*.3,kind='stable');F=F[o];i=0
            while i<len(F):
                k=min(len(F),i+21000)
                while k<len(F) and len(np.unique(F[i:min(len(F),k+6000)]))<65000:k=min(len(F),k+6000)
                q,inv=np.unique(F[i:k],return_inverse=True);PR.append((m,V[q],None if N is None else N[q],None if U is None else U[q],C[q],inv.reshape(-1,3)));i=k
        for m,V,N,U,C,F in PR:
            n=len(V);q=np.zeros((n,4),np.uint16);q[:,:3]=np.round((V-lo)/sc);at=dict(POSITION=acc(q.tobytes(),5123,n,'VEC3',mn=q[:,:3].min(0).tolist(),mx=q[:,:3].max(0).tolist(),st=8))
            if N is not None:k=np.zeros((n,4),np.int8);k[:,:3]=np.round(N*127);at['NORMAL']=acc(k.tobytes(),5120,n,'VEC3',True,st=4)
            if U is not None:at['TEXCOORD_0']=acc(U.astype(np.float32).tobytes(),5126,n,'VEC2')
            c=np.full((n,4),np.iinfo(C.dtype).max,C.dtype);c[:,:3]=C;at['COLOR_0']=acc(c.tobytes(),5121 if C.dtype==np.uint8 else 5123,n,'VEC4',True)
            big=n>65535;pr.append(dict(attributes=at,indices=acc(F.astype(np.uint32 if big else np.uint16).tobytes(),5125 if big else 5123,F.size,'SCALAR',t=34963),material=m))
        J['meshes'].append(dict(name=nm,primitives=pr));J['nodes'].append(dict(name=nm,mesh=len(J['meshes'])-1,translation=lo.tolist(),scale=[sc]*3));J['scenes'][0]['nodes'].append(len(J['nodes'])-1)
    J['bufferViews'],J['accessors'],J['buffers']=bv,ac,[dict(byteLength=len(B))]
    while len(B)%4:B.append(0)
    J['buffers'][0]['byteLength']=len(B);j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
    open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+bytes(B))
