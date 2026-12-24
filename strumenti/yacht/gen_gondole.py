import numpy as np,cv2,json,struct,re
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'gen_bricole.py')).read()
rs=np.random.default_rng(5);S=1024
exec(src[src.index('def noise'):src.index('W=640')]);exec(src[src.index('def lerp'):src.index("yy=np.linspace")]);exec(src[src.index('class M:'):src.index('# pali:')])
def R(x,y,w,h,i=4): return((x+i)/S,(y+i)/S,(x+w-i)/S,(y+h-i)/S)
at=np.full((S,S,3),20,np.float32)
def put(r,im): x,y,w,h=r;at[y:y+h,x:x+w]=im
def one(w,h): return np.ones((h,w),np.float32)
def V(h,w): return np.linspace(0,1,h,dtype=np.float32)[:,None]*one(w,1)
# scafo: nero lucido con il riflesso dell'acqua
r=(0,0,1024,200);v=V(200,1024);n=noise(1024,200,18,5,4);st=noise(1024,200,9,26,3)
im=lerp(c(15,15,18)*one(1024,200)[...,None],c(74,82,90),np.exp(-((v-.2-(n-.5)*.10)/.075)**2)*.75);im=lerp(im,c(66,84,80),ss(.52,.74,st)*ss(.42,.95,v)*.55);im=lerp(im,c(38,46,32),ss(.86,1,v)*.6);im[:5]=c(70,72,76);put(r,im);HULL=R(*r)
# ponte di prua: cornice nera e pannello lucido
def deck(w,h,fore):
    X,Y=np.meshgrid(np.linspace(0,1,w,dtype=np.float32),np.linspace(-1,1,h,dtype=np.float32));n=noise(w,h,10,5,4);s=noise(w,h,4,40,3)
    a=lerp(c(26,24,24)*one(w,h)[...,None],c(64,64,66),n*.5)
    b=lerp(c(112,96,70),c(176,162,132),ss(.3,.7,n*.6+s*.4)) if fore else lerp(c(66,70,76),c(104,110,118),ss(.3,.7,n*.7+s*.3))
    x0,x1=(.06,.8) if fore else(.2,.93);m=((X>x0)&(X<x1)&(np.abs(Y)<.74)).astype(np.float32);a=lerp(a,b,m)
    e=((np.abs(np.abs(Y)-.74)<.03)&(X>x0)&(X<x1))|((np.minimum(np.abs(X-x0),np.abs(X-x1))<.006)&(np.abs(Y)<.75));a[e]=c(196,170,104) if fore else c(24,24,26)
    q=(np.abs(Y)<.015)&(m>0);a[q]*=.6
    if fore: a[(np.abs(X-.42)<.005)&(m>0)]*=.55
    else:
        for k in(.42,.66):a[(np.abs(X-k)<.006)&(m>0)]*=.5
    return a
DF=(0,208,512,208);put(DF,deck(512,208,1));DFU=R(*DF);DA=(512,208,512,208);put(DA,deck(512,208,0));DAU=R(*DA)
# damasco
D=512;mk=np.zeros((D,D),np.float32)
def motif(cx,cy,k):
    def e(x,y,a,b,an,v=1.):
        for sx in((1,-1) if abs(x)>1e-6 or an else(1,)):
            for ox in(-D,0,D):
                for oy in(-D,0,D):cv2.ellipse(mk,(int(cx+sx*x*k+ox),int(cy+y*k+oy)),(max(1,int(a*k)),max(1,int(b*k))),sx*an,0,360,v,-1,cv2.LINE_AA)
    e(0,-52,9,26,0);e(17,-42,8,23,28);e(32,-24,7,22,55);e(38,0,6,20,85);e(0,-6,13,20,0);e(0,-6,6,11,0,0);e(18,16,6,20,-45);e(30,32,6,15,-75);e(0,38,8,26,0);e(13,56,5,15,-30);e(22,-8,5,8,20)
for x,y in((128,128),(384,128),(0,384),(256,384)):motif(x,y,1.75)
t=np.arange(D);
for ph in(0,1):
    for j in range(-1,3):
        P=np.stack([(j*256+(128 if ph else 0)+(1 if ph else -1)*66*np.sin(2*np.pi*(t-128)/512)*1.0)+0,t],1).astype(np.int32);cv2.polylines(mk,[P],False,.8,5,cv2.LINE_AA)
w=noise(D,D,120,120,2);dm=lerp(lerp(c(120,24,18),c(158,40,28),w),lerp(c(196,138,62),c(236,190,104),w),mk);dm=np.tile(cv2.resize(dm,(128,128),interpolation=cv2.INTER_AREA),(2,2,1))
r=(0,424,256,256);put(r,dm);DAM=R(*r)
r=(264,424,200,256);f=noise(200,256,60,70,2);n=noise(200,256,5,6,3);put(r,lerp(lerp(c(150,16,24),c(206,40,46),ss(.3,.7,n)),c(232,84,84),ss(.62,.8,f)*.35));RED=R(*r)
r=(472,424,128,128);n=noise(128,128,6,8,4);put(r,lerp(c(120,78,20),c(255,222,120),ss(.28,.72,n*.55+V(128,128)[::-1]*.45)));GOLD=R(*r)
r=(608,424,128,256);n=noise(128,256,5,9,4);put(r,lerp(c(138,144,150),c(236,238,240),ss(.25,.7,n)));STEEL=R(*r)
r=(744,424,120,256);n=noise(120,256,28,4,4);put(r,lerp(c(92,52,26),c(168,108,60),ss(.3,.7,n)));WOOD=R(*r)
r=(872,424,152,200);n=noise(152,200,50,60,2);a=lerp(c(96,14,18),c(140,28,30),n);a[8:14]=a[-14:-8]=c(190,146,70);a[:,8:14]=a[:,-14:-8]=c(190,146,70);put(r,a);CARP=R(*r,0)
r=(472,560,128,120);put(r,lerp(c(14,14,16),c(62,64,70),ss(.55,.85,noise(128,120,5,5,3))));BLK=R(*r)
r=(0,688,512,104);v=V(104,512);a=lerp(c(56,30,18),c(104,62,36),ss(.3,.7,noise(512,104,60,5,3)));a[6:12]=c(184,146,74);a[-14:]*=.5;a[:,::64]*=.5;put(r,a);INN=R(*r)
def flat(x,y,w,h,a,b,f=8): put((x,y,w,h),lerp(c(*a),c(*b),noise(w,h,f,f,3)));return R(x,y,w,h)
WHI=flat(0,800,64,64,(214,214,206),(255,255,250));LEAF=flat(72,800,64,64,(30,66,22),(84,130,46));ROS=flat(144,800,64,64,(176,16,30),(236,60,66))
r=(216,800,256,200);n=noise(256,200,5,9,4);X=np.linspace(0,1,256);a=lerp(c(18,48,112),c(48,96,176),ss(.25,.75,n));a[4:9]=a[-9:-4]=c(220,222,226);put(r,a);TARP=R(*r,1)
PIL=flat(480,800,128,128,(206,78,80),(240,132,126),6);TRIM=flat(616,800,128,64,(150,140,112),(226,214,180),10);NAVY=flat(752,800,64,64,(20,22,30),(40,44,54))
at=np.clip(at,0,255).astype(np.uint8);cv2.imwrite('atlas.png',at[...,::-1]);wb=cv2.imencode('.webp',at[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,86])[1].tobytes()
# ---------- funzioni di forma
class G(M):
    def surf(s,P,UV,hint):   # hint: direzione verso cui guarda, oppure punto interno (tupla 'c',p)
        P=np.asarray(P,float);du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0)
        if np.allclose(P[:,0],P[:,-1]):x=(P[:,1]-P[:,-2])/2;du[:,0]=du[:,-1]=x
        n=np.cross(dv,du);L=np.linalg.norm(n,axis=2,keepdims=True);n=n/(L+1e-12)
        ref=(P-np.asarray(hint[1])) if isinstance(hint[0],str) else np.broadcast_to(np.asarray(hint,float),P.shape)
        if ((n*ref).sum(2)*L[...,0]).sum()<0:n=-n
        bad=L[...,0]<1e-9;rf=ref/(np.linalg.norm(ref,axis=2,keepdims=True)+1e-9);n[bad]=rf[bad]
        a,b=P.shape[:2];I=np.array([q for i in range(a-1) for j in range(b-1) for q in(i*b+j,i*b+j+1,(i+1)*b+j,i*b+j+1,(i+1)*b+j+1,(i+1)*b+j)]).reshape(-1,3);p=P.reshape(-1,3)
        ar=np.linalg.norm(np.cross(p[I[:,1]]-p[I[:,0]],p[I[:,2]]-p[I[:,0]]),axis=1);I=I[ar>1e-9]
        s.raw(p,n.reshape(-1,3),np.asarray(UV,float).reshape(-1,2),I,True)
    def uvg(s,a,b,uv,ru=1): 
        u=np.linspace(uv[0],uv[2],b)[None,:]*np.ones((a,1));v=np.linspace(uv[1],uv[3],a)[:,None]*np.ones((1,b));return np.dstack([u,v])
    def sweep(s,pts,rad,uv,n=6,cap=True,flat=1.):
        P=np.array(pts,float);rad=np.broadcast_to(rad,(len(P),)).astype(float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12
        q=np.cross(T[0],[0,0,1] if abs(T[0][2])<.8 else[1,0,0]);q/=np.linalg.norm(q);O=[];N=[];t=np.linspace(0,2*np.pi,n+1)
        for k in range(len(P)):
            q=q-T[k]*q.dot(T[k]);q/=np.linalg.norm(q);w=np.cross(T[k],q);d=np.cos(t)[:,None]*q+np.sin(t)[:,None]*w*flat;O.append(P[k]+rad[k]*d);N.append(np.cos(t)[:,None]*q+np.sin(t)[:,None]*w)
        a,b=len(P),n+1;U=s.uvg(a,b,uv);I=[q_ for i in range(a-1) for j in range(n) for q_ in(i*b+j,i*b+j+1,(i+1)*b+j,i*b+j+1,(i+1)*b+j+1,(i+1)*b+j)]
        s.raw(np.array(O).reshape(-1,3),np.array(N).reshape(-1,3),U.reshape(-1,2),I,True)
        if cap:
            for k,sg in((0,-1),(-1,1)):
                if rad[k]>.012:
                    s.raw(np.vstack([P[k],O[k][:-1]]),[T[k]*sg]*(n+1),[((uv[0]+uv[2])/2,(uv[1]+uv[3])/2)]*(n+1),[z for j in range(n) for z in(0,1+j,1+(j+1)%n)],True)
    def cush(s,o,sz,uv,nu=12,nv=6,e=.55,rot=None,rep=1):  # cuscino: superellissoide
        t=np.linspace(0,2*np.pi,nu+1);f=np.linspace(-np.pi/2,np.pi/2,nv+1);sp=lambda x,k:np.sign(x)*np.abs(x)**k
        P=np.array([[(sp(np.cos(b),.7)*sp(np.cos(a),e),sp(np.sin(b),.8),sp(np.cos(b),.7)*sp(np.sin(a),e)) for a in t] for b in f]);nn=P/np.array(1.);P=P*np.array(sz)/2
        if rot is not None:P=P@np.array(rot).T
        o=np.array(o,float);P=P+o;U=np.dstack([uv[0]+(uv[2]-uv[0])*(.5+.48*np.clip((P[...,2]-o[2])/max(sz),-1,1)),uv[1]+(uv[3]-uv[1])*(.5+.48*np.clip((P[...,0]-o[0]+(P[...,1]-o[1]))/max(sz),-1,1))]);s.surf(P,U,('c',o))
    def poly(s,Q,z,th,uv):  # sagoma piatta nel piano x,y, spessore th
        Q=[tuple(q) for q in Q];A=sum(Q[i][0]*Q[(i+1)%len(Q)][1]-Q[(i+1)%len(Q)][0]*Q[i][1] for i in range(len(Q)))
        if A<0:Q=Q[::-1]
        idx=list(range(len(Q)));T=[];cr=lambda a,b,c_:(b[0]-a[0])*(c_[1]-a[1])-(b[1]-a[1])*(c_[0]-a[0])
        while len(idx)>3:
            for k in range(len(idx)):
                i,j,l=idx[k-1],idx[k],idx[(k+1)%len(idx)]
                if cr(Q[i],Q[j],Q[l])<=1e-12:continue
                if any(cr(Q[i],Q[j],Q[m])>=0 and cr(Q[j],Q[l],Q[m])>=0 and cr(Q[l],Q[i],Q[m])>=0 for m in idx if m not in(i,j,l)):continue
                T+=[i,j,l];idx.pop(k);break
            else: raise Exception('ear')
        T+=idx;Q=np.array(Q);lo=Q.min(0);sp=(Q.max(0)-lo).max();U=np.c_[uv[0]+(uv[2]-uv[0])*(Q[:,0]-lo[0])/sp,uv[1]+(uv[3]-uv[1])*(Q[:,1]-lo[1])/sp]
        for sg in(1,-1):s.raw(np.c_[Q,np.full(len(Q),z+sg*th/2)],[(0,0,sg)]*len(Q),U,T,True)
        for i in range(len(Q)):
            a,b=Q[i],Q[(i+1)%len(Q)];d=b-a;n=np.array([d[1],-d[0],0])/(np.linalg.norm(d)+1e-9)
            s.raw([(*a,z-th/2),(*b,z-th/2),(*b,z+th/2),(*a,z+th/2)],[n]*4,[U[i]]*2+[U[(i+1)%len(Q)]]*2,[0,1,2,0,2,3],True)
X0=5.25;SX=lambda x:np.clip(np.abs(np.asarray(x,float))/X0,0,1)
def half(x,sd): return(.64 if sd>0 else .76)*(1-SX(x)**2.4)**.75+.022
def sheer(x): x=np.asarray(x,float);return .5+np.where(x>0,.85,1.05)*SX(x)**3.2
def keel(x): x=np.asarray(x,float);return -.14+np.where(x>0,1.2,1.4)*SX(x)**4.6
CB,CS=1.75,-2.45  # pozzetto: da poppa a prua
def xs(a,b,n): return np.linspace(a,b,n)
def hull(m,nx,rows,trim=True):
    x=X0*np.sin(np.linspace(-np.pi/2,np.pi/2,nx))*.35+np.linspace(-X0,X0,nx)*.65
    for sd in(1,-1):
        h=half(x,sd);y1=sheer(x);y0=keel(x);bt=h*.64*(1-SX(x)**5);P=[];U=[]
        for k in np.linspace(0,1,rows):
            z=bt+(h-bt)*(k**.8);P.append(np.c_[x,y0+(y1-y0)*k,sd*z]);U.append(np.c_[HULL[0]+(HULL[2]-HULL[0])*(x+X0)/(2*X0),np.full(nx,HULL[3]+(HULL[1]-HULL[3])*k)])
        m.surf(P,np.array(U),(0,-.15,sd))
        m.surf([np.c_[x,y0,0*x],np.c_[x,y0,sd*bt]],m.uvg(2,nx,BLK),(0,-1,0))
        if trim: m.sweep(np.c_[x,y1+.004,sd*(h+.004)],.017,TRIM,5)
def deckS(m,a,b,n,uv,crown,cols):
    x=xs(a,b,n);P=[]
    for q in np.linspace(-1,1,cols):P.append(np.c_[x,sheer(x)-.012+crown*(1-q*q)*(1-SX(x)**3),np.where(q>0,q*half(x,1),q*half(x,-1))])
    f=(x-min(a,b))/abs(b-a);U=[np.c_[uv[0]+(uv[2]-uv[0])*f,np.full(n,uv[1]+(uv[3]-uv[1])*(q+1)/2)] for q in np.linspace(-1,1,cols)];m.surf(P,np.array(U),(0,1,0))
FL=.1
def pit(m,n):
    x=xs(CS,CB,n);IN=.1
    for sd in(1,-1):
        h=half(x,sd);y=sheer(x);top=y+.045
        m.surf([np.c_[x,y-.012,sd*h],np.c_[x,top,sd*(h-.03)],np.c_[x,top,sd*(h-IN)]],m.uvg(3,n,BLK),(0,1,.2*sd))
        m.surf([np.c_[x,top,sd*(h-IN)],np.c_[x,np.full(n,FL),sd*(h-IN-.08)]],m.uvg(2,n,INN),(0,0,-sd))
    m.surf([np.c_[x,np.full(n,FL),half(x,1)-IN-.08],np.c_[x,np.full(n,FL),-(half(x,-1)-IN-.08)]],m.uvg(2,n,CARP),(0,1,0))
    for X,dx in((CB,-1),(CS,1)):
        z1,z0=half(X,1),-half(X,-1);y=float(sheer(X))
        m.surf([[(X,FL,z0),(X,FL,z1)],[(X,y+.09,z0),(X,y+.09,z1)]],m.uvg(2,2,(INN[0],INN[3],INN[2],INN[1])),(dx,0,0))
        m.box((X-dx*.03,y+.045,(z0+z1)/2),(.03,0,0),(0,.05,0),(0,0,(z1-z0)/2-.02),BLK)
def ferro(m):
    T=[];y=1.5
    for i in range(6):T+=[(5.235,y),(5.43-.006*i,y+.008),(5.43-.006*i,y-.038),(5.235,y-.045)];y-=.083
    x=np.linspace(5.2,3.9,12);k=keel(x);tp=np.linspace(1,.15,12)
    front=[(5.03,2.1),(5.13,2.08),(5.25,1.99),(5.33,1.87),(5.35,1.74),(5.32,1.63),(5.25,1.55)]
    low=[(5.255,.98)]+[(a+.03*t,b-.035*t) for a,b,t in zip(x,k,tp)];up=[(a-.01,b+.02) for a,b in zip(x[::-1],k[::-1])][:-1]
    back=[(5.19,1.0),(5.195,1.38),(5.0,1.375),(5.0,1.42),(5.195,1.43),(5.18,1.56),(5.13,1.7),(5.06,1.86),(5.01,2.0)]
    m.poly(front+T+low+up+back,0,.028,STEEL)
def riccio(m):
    a=np.linspace(0,1,9);m.sweep([(-5.16-.16*np.sin(q*2.2),1.42+.34*q,0) for q in a]+[(-5.2,1.8,0),(-5.12,1.79,0)],list(.055-.02*a)+[.032,.02],BLK,7)
    m.poly([(-5.27,1.3),(-5.23,1.3),(-5.27,1.62),(-5.345,1.62)],0,.075,STEEL)
def horse(m,o,sd,k=1.):   # cavalluccio d'ottone
    o=np.array(o,float);f=lambda L:[o+np.array((a*k,b*k,z*k*sd)) for a,b,z in L]
    m.sweep(f([(-.05,.0,0),(-.085,.035,0),(-.06,.075,0),(-.01,.09,0),(.035,.13,0),(.04,.19,0),(.02,.24,0),(.035,.285,0),(.075,.285,0),(.115,.262,0)]),np.array([.012,.018,.026,.034,.04,.036,.025,.026,.022,.011])*k,GOLD,7)
    m.sweep(f([(.0,.15,0),(-.01,.215,0),(-.005,.275,0),(.02,.325,0)]),np.array([.014,.02,.02,.006])*k,GOLD,5,flat=.5)
    for z in(.022,-.022):m.sweep(f([(.05,.15,z),(.105,.17,z),(.12,.13,z)]),np.array([.014,.011,.007])*k,GOLD,5)
    m.tube(o-[0,.02,0],o+[0,.012,0],.06*k,.05*k,GOLD,10);m.disc(o+[0,.012,0],.05*k,GOLD,1,10)
def putto(m,o):   # figura d'ottone con la fiaccola sul ponte di prua
    o=np.array(o,float);f=lambda L:[o+np.array(p) for p in L]
    m.tube(o,o+[0,.03,0],.075,.055,GOLD,10);m.disc(o+[0,.03,0],.055,GOLD,1,10)
    m.sweep(f([(0,.03,.018),(.01,.1,.02),(0,.17,.014)]),[.015,.02,.026],GOLD,6);m.sweep(f([(0,.03,-.018),(-.012,.1,-.02),(0,.17,-.014)]),[.015,.02,.026],GOLD,6)
    m.sweep(f([(0,.16,0),(0,.2,0),(.004,.25,0),(0,.285,0),(0,.3,0)]),[.034,.036,.042,.032,.014],GOLD,8);m.cush(o+[.004,.33,0],(.056,.066,.056),GOLD,8,6,1)
    m.sweep(f([(0,.275,.035),(.02,.31,.07),(.02,.38,.075)]),[.014,.012,.01],GOLD,5);m.sweep(f([(.02,.33,.075),(.02,.44,.075),(.02,.47,.075),(.02,.52,.075)]),[.008,.009,.02,.004],GOLD,6)
    m.sweep(f([(0,.275,-.035),(.02,.22,-.07),(.03,.19,-.03)]),[.014,.012,.01],GOLD,5);m.sweep(f([(-.03,.27,0),(-.05,.2,.02),(-.045,.11,.0)]),[.01,.03,.02],GOLD,5,flat=.4)
def forcola(m):
    o=np.array((-3.05,float(sheer(-3.05))-.12,float(half(-3.05,1))-.05));f=lambda L:[o+np.array(p) for p in L]
    m.sweep(f([(0,0,0),(.01,.16,.0),(.05,.28,.015),(.1,.37,.03),(.085,.45,.045),(.02,.485,.05),(-.03,.54,.055),(-.02,.61,.06)]),[.05,.05,.052,.05,.042,.034,.03,.014],WOOD,8,flat=.6)
    m.sweep(f([(.08,.4,.035),(.15,.45,.045),(.165,.5,.05)]),[.036,.026,.01],WOOD,7,flat=.6);m.box(o+[0,.13,0],(.13,0,0),(0,.025,0),(0,0,.06),BLK);return o+[.05,.5,.05]
def scafo():
    m=G();hull(m,41,6);deckS(m,CB,X0-.02,14,DFU,.05,7);deckS(m,-X0+.02,CS,14,DAU,.04,7);pit(m,14);ferro(m);riccio(m);fp=forcola(m)
    # corde lente sulle fiancate e parabordi
    for sd in(1,-1):
        for a,b in((-2.2,-.4),(-.4,1.6),(1.6,3.3)):
            x=np.linspace(a,b,9);q=np.linspace(-1,1,9);y=sheer(x)-.06-.12*(1-q*q);m.sweep(np.c_[x,y,sd*(half(x,sd)-(sheer(x)-y)*.18+.02)],.011,NAVY,4,False)
        for X in(-2.2,-.4,1.6):h=float(half(X,sd));y=float(sheer(X));m.sweep([(X,y+.03,sd*(h-.0)),(X,y-.02,sd*(h+.03)),(X,y-.34,sd*(h-.02))],[.02,.034,.034],NAVY,6)
    for sd in(1,-1):
        X=-.62;z=sd*(float(half(X,sd))-.07);y=float(sheer(X))+.04;m.box((X,y+.05,z),(.07,0,0),(0,.05,0),(0,0,.05),BLK);horse(m,(X,y+.12,z),sd,1.15)
        X=1.42;z=sd*(float(half(X,sd))-.07);y=float(sheer(X))+.04;horse(m,(X,y+.02,z),sd,.8)
    putto(m,(2.35,float(sheer(2.35))+.03,0))
    # pedana del gondoliere
    X=-3.95;sl=float(sheer(X+.3)-sheer(X-.3))/.6;m.box((X,float(sheer(X))+.05,-.04),(.4,.4*sl,0),(-.02*sl,.02,0),(0,0,.25),CARP);
    return m,fp
def back(m,z0,w,h,uv,top,x0,edge,re,ruf=0,na=15,nb=8):   # schienale imbottito visto da prua
    A=np.sin(np.linspace(-1,1,na)*np.pi/2);B=np.linspace(0,1,nb);y0=.3;til=.2
    H=np.array([top(a) for a in A])*h
    P=np.array([[(x0-til*b*H[j]+.10*(1-abs(a)**4)*(np.sin(np.pi*min(1,b*.93+.06))**.5),y0+b*H[j],z0+a*w/2*(1-.16*(1-b)**1.5)) for j,a in enumerate(A)] for b in B])
    U=np.dstack([uv[0]+(uv[2]-uv[0])*(P[...,2]-z0+w/2)/w,uv[3]-(uv[3]-uv[1])*np.clip((P[...,1]-y0)/max(w,h),0,1)]);m.surf(P,U,(1,.1,0))
    K=P.copy();K[...,0]=np.array([[x0-til*b*H[j]-.05 for j in range(na)] for b in B]);m.surf(K[[0,-1]],m.uvg(2,na,BLK),(-1,0,0))
    # giro del bordo
    E=[K[i,0]+[.05,0,0] for i in range(nb)]+[K[-1,j]+[.05,0,0] for j in range(1,na-1)]+[K[i,-1]+[.05,0,0] for i in range(nb-1,-1,-1)];E=np.array(E)
    if ruf:
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))];q=np.linspace(0,s[-1],56);E=np.stack([np.interp(q,s,E[:,k]) for k in range(3)],1);r=re*(1+.35*np.cos(np.arange(56)*np.pi))
    else:r=re
    m.sweep(E,r,edge,6)
def arms(m,z0,w,edge):
    for sd in(1,-1):
        z=z0+sd*w/2;m.sweep([(-1.28,.78,z),(-1.05,.74,z),(-.82,.62,z),(-.66,.6,z),(-.6,.55,z),(-.64,.5,z)],[.03,.032,.03,.03,.026,.014],BLK,7);m.sweep([(-.72,.12,z),(-.7,.36,z),(-.7,.6,z)],[.022,.026,.02],BLK,6)
        m.surf([[(-1.3,.12,z),(-.74,.12,z)],[(-1.34,.7,z),(-.74,.58,z)]],m.uvg(2,2,edge),(0,0,-sd));m.surf([[(-1.3,.12,z+sd*.012),(-.74,.12,z+sd*.012)],[(-1.34,.7,z+sd*.012),(-.74,.58,z+sd*.012)]],m.uvg(2,2,BLK),(0,0,sd))
        m.cush((-.6,.62,z),(.05,.05,.05),GOLD,8,6,1)
def stool(m,x,z,uv,edge):
    m.cush((x,.37,z),(.36,.13,.32),uv,14,6,.6);t=np.linspace(0,2*np.pi,29);m.sweep(np.c_[x+.18*np.sign(np.cos(t))*abs(np.cos(t))**.6,.33+0*t,z+.16*np.sign(np.sin(t))*abs(np.sin(t))**.6],.024*(1+.3*np.cos(np.arange(29)*np.pi)),edge,5,False)
    for a in(-.12,.12):
        for b in(-.1,.1):m.tube((x+a,FL,z+b),(x+a*.9,.33,z+b*.9),.012,.018,BLK,5)
ZC=-.06
def damasco():
    m=G();w=1.04;top=lambda a:.52+.40*max(0,1-abs(a)**3)**.5+.08*np.cos(a*np.pi/2)**2
    back(m,ZC,w*1.06,.88,DAM,top,-1.18,GOLD,.02,0,21,9);m.cush((-.98,.36,ZC),(.56,.2,w*.97),DAM,20,8,.35);m.box((-1.0,.2,ZC),(.24,0,0),(0,.1,0),(0,0,w/2-.03),BLK);arms(m,ZC,w,DAM)
    x,y=-1.33,1.17   # stemma dorato
    m.cush((x+.03,y+.06,ZC),(.05,.2,.17),GOLD,12,8,1);m.cush((x+.055,y+.06,ZC),(.03,.12,.1),STEEL,10,6,1);m.sweep([(x+.03,y+.17,ZC),(x+.03,y+.2,ZC),(x+.03,y+.24,ZC)],[.05,.045,.01],GOLD,8)
    for sd in(1,-1):
        m.sweep([(x+.02,y+.02,ZC+sd*.07),(x+.02,y+.045,ZC+sd*.16),(x+.02,y+.0,ZC+sd*.25),(x+.02,y-.03,ZC+sd*.32),(x+.02,y+.01,ZC+sd*.345)],[.03,.028,.022,.016,.008],GOLD,6)
        m.cush((x+.03,y+.05,ZC+sd*.13),(.07,.07,.07),ROS,8,5,1)
        stool(m,.55,ZC+sd*.33,DAM,GOLD);m.cush((-.86,.52,ZC+sd*.4),(.2,.1,.1),ROS,8,5,1)
    return m
def rosso():
    m=G();w=.52;top=lambda a:.66+.34*(max(0,1-abs(a)**2.6))**.6
    for sd in(1,-1):
        back(m,ZC+sd*w/2,w,.84,RED,top,-1.18,RED,.034,1,11,7);m.cush((-.97,.36,ZC+sd*w/2),(.56,.2,w*.98),RED,16,7,.4);stool(m,.5,ZC+sd*.33,RED,RED)
    m.box((-1.0,.2,ZC),(.24,0,0),(0,.1,0),(0,0,w-.03),BLK);arms(m,ZC,w*2,RED)
    a=.35;m.cush((-1.05,.6,ZC+.27),(.1,.32,.36),PIL,12,6,.5,[[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]);m.cush((-.98,.5,ZC-.27),(.24,.09,.34),PIL,12,6,.5)
    # vaso di fiori sul bordo del ponte
    X,y=1.95,float(sheer(1.95))+.04;m.sweep([(X,y,0),(X,y+.02,0),(X,y+.08,0),(X,y+.17,0),(X,y+.2,0)],[.05,.02,.03,.045,.05],GOLD,9);q=np.random.default_rng(3)
    for i in range(15):
        a=i*2.4;r=.035+.09*np.sqrt(i/15);p=(X+r*np.cos(a),y+.34-.9*r+q.uniform(-.02,.02),r*np.sin(a)*1.2);k=q.uniform(.065,.09);m.cush(p,(k,k*.8,k),ROS if i%4==1 else WHI,6,4,1)
    for i in range(9):
        a=i*.7;b=np.array((np.cos(a),0,np.sin(a)));m.sweep([(X,y+.19,0),np.array((X,y+.26,0))+b*.09,np.array((X,y+.24,0))+b*.19],[.008,.035,.004],LEAF,4,flat=.25)
    return m
def telo():
    m=G();n=13;x=xs(CS-.15,CB+.15,n);P=[];q=np.linspace(-1,1,11)
    bump=.42*np.exp(-((x+1.2)/.45)**2)+.1
    for k in q:P.append(np.c_[x,sheer(x)+.06+bump*(1-abs(k)**2.2)-.1*(abs(k)>.99),np.where(k>0,k*(half(x,1)+.035),k*(half(x,-1)+.035))])
    m.surf(P,m.uvg(11,n,TARP),(0,1,0))
    m.surf([[(x[0],float(sheer(x[0]))-.02,a*float(half(x[0],1 if a>0 else -1))) for a in q],P_:=[p[0] for p in P]],m.uvg(2,11,TARP),(-1,0,0));m.surf([[(x[-1],float(sheer(x[-1]))-.02,a*float(half(x[-1],1 if a>0 else -1))) for a in q],[p[-1] for p in P]],m.uvg(2,11,TARP),(1,0,0));return m
def remo():   # origine = appoggio sulla forcola; manico verso +x, pala verso −x
    m=G();m.sweep([(1.35,0,0),(1.2,0,0),(0,0,0),(-1.4,0,0)],[.02,.024,.028,.026],WOOD,7);m.sweep([(-1.4,0,0),(-1.6,0,0),(-2.3,0,0),(-2.85,0,0),(-2.9,0,0)],[.026,.05,.075,.085,.06],WOOD,8,flat=.2);return m
def lontana(c_):
    m=G();hull(m,13,3,False);deckS(m,CB,X0-.02,5,DFU,.05,3);deckS(m,-X0+.02,CS,5,DAU,.04,3);pit(m,3)
    m.poly([(5.03,2.1),(5.25,1.99),(5.35,1.74),(5.25,1.55),(5.38,1.5),(5.38,1.06),(5.2,.98),(5.19,1.5),(5.06,1.86)],0,.03,STEEL);m.poly([(-5.15,1.4),(-5.27,1.4),(-5.3,1.8),(-5.2,1.8)],0,.05,BLK)
    uv=DAM if c_ else RED;m.box((-1.28,.72,ZC),(.05,0,0),(-.07,.42,0),(0,0,.5),uv);m.box((-.97,.29,ZC),(.27,0,0),(0,.16,0),(0,0,.5),uv)
    for sd in(1,-1):
        m.box((.53,.3,ZC+sd*.33),(.16,0,0),(0,.12,0),(0,0,.15),uv);m.box((-.62,.72,sd*(float(half(-.62,sd))-.07)),(.03,0,0),(0,.17,0),(0,0,.02),GOLD)
    m.box((2.35,float(sheer(2.35))+.22,0),(.03,0,0),(0,.2,0),(0,0,.03),GOLD);return m
sc,fp=scafo();GP=(-3.95,float(sheer(-3.95))+.065,-.04)
Ms=[('gondola_scafo',sc),('arredo_damasco',damasco()),('arredo_rosso',rosso()),('telo_blu',telo()),('remo',remo()),('gondola_lontana_damasco',lontana(1)),('gondola_lontana_rossa',lontana(0))]
t=src[src.index("bin_=b''"):src.index("for nm,m,mt in Ms:")];exec(t)
for nm,m in Ms:
    p,n,t,i=m.out();assert np.isfinite(n).all() and np.isfinite(p).all() and len(p)<65535
    A=len(ac);v=[add(q.tobytes(),34962) for q in(p,n,t)]
    ac+=[dict(bufferView=v[0],componentType=5126,count=len(p),type='VEC3',min=p.min(0).tolist(),max=p.max(0).tolist()),dict(bufferView=v[1],componentType=5126,count=len(n),type='VEC3'),dict(bufferView=v[2],componentType=5126,count=len(t),type='VEC2'),dict(bufferView=add(i.tobytes(),34963),componentType=5123,count=len(i),type='SCALAR')]
    me.append(dict(name=nm,primitives=[dict(attributes=dict(POSITION=A,NORMAL=A+1,TEXCOORD_0=A+2),indices=A+3,material=0)]));no.append(dict(name=nm,mesh=len(me)-1));print(nm,len(i)//3,p.min(0).round(2),p.max(0).round(2))
no+=[dict(name='punto_forcola',translation=[float(q) for q in fp]),dict(name='punto_gondoliere',translation=list(GP))];print('forcola',fp.round(2),'gondoliere',np.round(GP,2))
iv=add(wb)
while len(bin_)%4:bin_+=b'\0'
j=dict(asset=dict(version='2.0',generator='gondole GTVenice'),scene=0,scenes=[dict(nodes=list(range(len(no))))],nodes=no,meshes=me,accessors=ac,bufferViews=bv,materials=[dict(name='gondola',doubleSided=False,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.45))],textures=[dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=0)))],images=[dict(bufferView=iv,mimeType='image/webp',name='gondole')],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],extensionsUsed=['EXT_texture_webp'],extensionsRequired=['EXT_texture_webp'],buffers=[dict(byteLength=len(bin_))])
J=json.dumps(j,separators=(',',':')).encode();J+=b' '*(-len(J)%4);open('gondole.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(bin_))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(bin_),0x4E4942)+bin_);print(28+len(J)+len(bin_))
