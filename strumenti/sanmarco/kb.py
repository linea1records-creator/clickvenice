"""Attrezzi comuni ai modelli della Basilica di San Marco (fuori.py, dentro.py): forme, texture disegnate, ombra coi raggi, scrittura glb."""
import numpy as np,cv2,json,struct,io,math
from PIL import Image
pi=math.pi;B={};TINT=[1,1,1];TILE={}
def tri(nd,m,p,uv=None,n=None,ns=None):
    p=np.asarray(p,float);nn=np.cross(p[1]-p[0],p[2]-p[0]);l=np.linalg.norm(nn)
    if l<1e-9:return
    nn=nn/l;
    if ns is not None:ns=np.asarray(ns,float)
    if n is not None and nn@np.asarray(n,float)<0:
        p=p[::-1];nn=-nn;uv=None if uv is None else uv[::-1];ns=None if ns is None else ns[::-1]
    if uv is None:
        k=np.argmax(abs(nn)*[1,1.0001,1]);s=TILE.get(m,2.);uv=[(q[2]/s,-q[1]/s) if k==0 else (q[0]/s,-q[1]/s) if k==2 else (q[0]/s,q[2]/s) for q in p]
    B.setdefault(nd,{}).setdefault(m,[]).append((p,np.array([nn]*3) if ns is None else ns,np.array(uv,float),tuple(TINT)))
def quad(nd,m,a,b,c,d,n=None,uv=None,ns=None):
    for t in((0,1,2),(0,2,3)):q=[a,b,c,d];tri(nd,m,[q[i] for i in t],None if uv is None else [uv[i] for i in t],n,None if ns is None else [ns[i] for i in t])
def griglia(nd,m,P,U=None,verso=None,liscio=True):
    """superficie da una griglia di punti; verso = punto (o funzione) verso cui guardano le facce"""
    P=np.asarray(P,float);r,c=P.shape[:2];du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0);N=np.cross(du,dv);L=np.linalg.norm(N,axis=2,keepdims=True)
    bad=L[...,0]<1e-9
    N=N/np.maximum(L,1e-9)
    if verso is not None:
        V=np.asarray(verso,float) if not callable(verso) else np.array([[verso(q) for q in w] for w in P]);s=np.sign((N*(V-P)).sum(2));s[s==0]=1;N=N*(1 if s.sum()>=0 else -1)
    if bad.any():
        for i,j in zip(*np.where(bad)):
            for a,b in((1,0),(-1,0),(0,1),(0,-1)):
                x,y=i+a,j+b
                if 0<=x<r and 0<=y<c and not bad[x,y]:N[i,j]=N[x,y];break
    for i in range(r-1):
        for j in range(c-1):
            I=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)];q=[P[a] for a in I];ns=[N[a] for a in I] if liscio else None;nm=sum(N[a] for a in I)
            quad(nd,m,*q,nm,None if U is None else [U[a[0]][a[1]] for a in I],ns)
class F:   # riferimento: s lungo la parete, y su, n verso fuori
    def __init__(s,o,ds,dn):s.o=np.array(o,float);s.s=np.array(ds,float);s.n=np.array(dn,float)
    def __call__(s,a,y,d=0):return s.o+s.s*a+s.n*d+[0,y,0]
def box(nd,m,f,a0,a1,y0,y1,d0,d1,facce='abufr',yb=None):
    q0,q1=(y0,y1) if yb is None else yb;v=lambda i,j,k:f([a0,a1][i],([y0,q0],[y1,q1])[j][i],[d0,d1][k]);S,N,U=f.s,f.n,np.array([0,1.,0])
    for k,(a,n) in dict(f=(((0,0,1),(1,0,1),(1,1,1),(0,1,1)),N),r=(((0,0,0),(1,0,0),(1,1,0),(0,1,0)),-N),u=(((0,1,0),(1,1,0),(1,1,1),(0,1,1)),U),d=(((0,0,0),(1,0,0),(1,0,1),(0,0,1)),-U),a=(((0,0,0),(0,0,1),(0,1,1),(0,1,0)),-S),b=(((1,0,0),(1,0,1),(1,1,1),(1,1,0)),S)).items():
        if k in facce:quad(nd,m,*[v(*i) for i in a],n)
def giro(nd,m,c,prof,n=8,k=None,a0=0,a1=2*pi,ku=1,fuori=1):
    """solido di rotazione liscio; prof = [(r, y)…]; k(a) = costole"""
    A=np.linspace(a0,a1,n+1);g=k or (lambda a:1);P=[[[c[0]+r*g(a)*math.sin(a),c[1]+y,c[2]+r*g(a)*math.cos(a)] for a in A] for r,y in prof];S=TILE.get(m,2.);h=[0]
    for (r0,y0),(r1,y1) in zip(prof,prof[1:]):h.append(h[-1]+math.hypot(r1-r0,y1-y0))
    U=[[(ku*(a-a0)/(2*pi)*(1 if ku!=1 else max(1,round(2*pi*max(p[0] for p in prof)/S))),-t/S) for a in A] for t in h]
    for j in range(len(prof)-1):
        r0,y0=prof[j];r1,y1=prof[j+1];l=math.hypot(r1-r0,y1-y0)
        if l<1e-6:continue
        ny=(r0-r1)/l;nr=(y1-y0)/l
        def nv(jj):   # normale lisciata tra i due pezzi se l'angolo è piccolo
            v=np.array([nr,ny])
            for q in(jj-1,jj):
                if 0<=q<len(prof)-1 and q!=j:
                    a,b=prof[q],prof[q+1];L=math.hypot(b[0]-a[0],b[1]-a[1])
                    if L>1e-6:
                        w=np.array([(b[1]-a[1])/L,(a[0]-b[0])/L])
                        if w@[nr,ny]>.7:v=v+w
            return v/np.linalg.norm(v)
        n0,n1=nv(j),nv(j+1)
        for i in range(n):
            f=lambda a,v:np.array([math.sin(a)*v[0],v[1],math.cos(a)*v[0]])*fuori;q=[P[j][i],P[j][i+1],P[j+1][i+1],P[j+1][i]];ns=[f(A[i],n0),f(A[i+1],n0),f(A[i+1],n1),f(A[i],n1)];uv=[U[j][i],U[j][i+1],U[j+1][i+1],U[j+1][i]]
            quad(nd,m,*q,sum(ns),uv,ns)
def ell(nd,m,c,r,n=7,h=5):
    c,r=np.array(c,float),np.array(r,float);P=[[c+r*[math.sin(pi*j/h)*math.sin(2*pi*i/n),-math.cos(pi*j/h),math.sin(pi*j/h)*math.cos(2*pi*i/n)] for i in range(n+1)] for j in range(h+1)]
    for j in range(h):
        for i in range(n):
            q=[P[j][i],P[j][i+1],P[j+1][i+1],P[j+1][i]];ns=[(p-c)/r**2 for p in q];ns=[v/np.linalg.norm(v) for v in ns];quad(nd,m,*q,sum(ns),[(p[0]/2,-p[1]/2) for p in q],ns)
def tubo(nd,m,pts,r,n=5):
    P=np.asarray(pts,float);R=np.broadcast_to(r,len(P));G=[]
    for i in range(len(P)):
        d=P[min(i+1,len(P)-1)]-P[max(i-1,0)];d/=np.linalg.norm(d)+1e-9;u=np.cross(d,[0,1,.01]);
        if np.linalg.norm(u)<.05:u=np.cross(d,[1,0,0])
        u/=np.linalg.norm(u);w=np.cross(d,u);G.append([(P[i]+R[i]*(math.cos(a)*u+math.sin(a)*w),math.cos(a)*u+math.sin(a)*w) for a in np.linspace(0,2*pi,n+1)])
    for a,b in zip(G,G[1:]):
        for j in range(n):q=[a[j],a[j+1],b[j+1],b[j]];quad(nd,m,*[x[0] for x in q],sum(x[1] for x in q),[(j/n,x[0][1]) for x in q],[x[1] for x in q])
def arco(sc,r,yi,n,ry=None):return [(sc-r*math.cos(pi*i/n),yi+(ry or r)*math.sin(pi*i/n)) for i in range(n+1)]
def muro_arco(nd,m,f,s0,s1,yb,yt,sc,r,y0,yi,n=14,passo=1.4,ry=None):
    """parete piana con un'apertura ad arco"""
    yt=yt if callable(yt) else (lambda v:lambda s:v)(yt)
    for a,b in((s0,sc-r),(sc+r,s1)):
        if b-a<1e-3:continue
        k=max(1,int((b-a)/passo+.6));g=max(1,int((yt(a)-yb)/passo+.5))
        for i in range(k):
            p,q=a+(b-a)*i/k,a+(b-a)*(i+1)/k
            for j in range(g):quad(nd,m,f(p,yb+(yt(p)-yb)*j/g),f(q,yb+(yt(q)-yb)*j/g),f(q,yb+(yt(q)-yb)*(j+1)/g),f(p,yb+(yt(p)-yb)*(j+1)/g),f.n)
    A=arco(sc,r,yi,n,ry)
    for (a,ya),(b,y_) in zip(A,A[1:]):quad(nd,m,f(a,ya),f(b,y_),f(b,max(y_,yt(b))),f(a,max(ya,yt(a))),f.n)
    if y0>yb:quad(nd,m,f(sc-r,yb),f(sc+r,yb),f(sc+r,y0),f(sc-r,y0),f.n)
def imbotte(nd,m,f,sc,r,y0,yi,d0,d1,n=14,ry=None,piedi=True,passo=9):
    """intradosso dell'arco e mazzette da d0 a d1"""
    A=arco(sc,r,yi,n,ry);C=f(sc,yi,(d0+d1)/2);S=TILE.get(m,2.);k=max(1,int(abs(d1-d0)/passo+.5));D=[d0+(d1-d0)*i/k for i in range(k+1)];t=np.linspace(0,pi*r,n+1)
    griglia(nd,m,[[f(a,y,d) for a,y in A] for d in D],[[(u/S,d/S) for u in t] for d in D],verso=C)
    if piedi and yi>y0:
        for s in(-1,1):
            g=max(1,int((yi-y0)/passo+.5));griglia(nd,m,[[f(sc+s*r,y0+(yi-y0)*i/g,d) for i in range(g+1)] for d in D],[[(d/S,-(y0+(yi-y0)*i/g)/S) for i in range(g+1)] for d in D],verso=f(sc,(y0+yi)/2,(d0+d1)/2))
def ghiera(nd,m,f,sc,r0,r1,yi,d,n=16,rip=None,base=0,ry=1.):
    """archivolto in rilievo; la texture gira lungo l'arco"""
    S=TILE.get(m,2.);rip=rip or max(1,round(pi*r1/S));g=lambda q,t,e:f(sc-q*math.cos(t),yi+q*ry*math.sin(t),e)
    for i in range(n):
        a,b=pi*i/n,pi*(i+1)/n;u,v=i/n*rip,(i+1)/n*rip;quad(nd,m,g(r0,a,d),g(r0,b,d),g(r1,b,d),g(r1,a,d),f.n,[(u,1),(v,1),(v,0),(u,0)]);w=np.array(g(r1,(a+b)/2,0))-np.array(f(sc,yi,0))
        quad(nd,m,g(r1,a,base),g(r1,b,base),g(r1,b,d),g(r1,a,d),w,[(u,.1),(v,.1),(v,0),(u,0)]);quad(nd,m,g(r0,a,base),g(r0,b,base),g(r0,b,d),g(r0,a,d),-w,[(u,.9),(v,.9),(v,1),(u,1)])
def lunetta(nd,m,f,sc,r,yi,d,cell,n=14,y0=None,ry=None):
    """immagine piana dentro un arco"""
    A=arco(sc,r,yi,n,ry);y0=yi if y0 is None else y0;H=yi+(ry or r)-y0;a,b,c,e=cell;uv=lambda s,y:(a+(c-a)*((s-sc)/(2*r)+.5),e+(b-e)*(y-y0)/H)
    for (p,y),(q,z) in zip(A,A[1:]):quad(nd,m,f(p,y0,d),f(q,y0,d),f(q,z,d),f(p,y,d),f.n,[uv(p,y0),uv(q,y0),uv(q,z),uv(p,y)])
def colonna(nd,c,y0,y1,r,m='marmoc',cap='capit',n=8,base='liscia',ch=None):
    ch=ch or min(.62,(y1-y0)*.2);h=y1-y0;x,z=c;q=lambda k,a,b,t:box(nd,t,F([x,0,z],[1,0,0],[0,0,1]),-k,k,a,b,-k,k,'abufr')
    o=list(TINT);TINT[:]=[1,1,1];q(r*1.4,y0,y0+.08*min(1,h/3),base);giro(nd,base,[x,y0,z],[(r*1.35,.08*min(1,h/3)),(r*1.35,.15*min(1,h/3)),(r*1.02,.22*min(1,h/3))],n);TINT[:]=o
    giro(nd,m,[x,y0,z],[(r,.22*min(1,h/3)),(r*.98,h*.45),(r*.88,h-ch)],n);TINT[:]=[1,1,1]
    giro(nd,cap,[x,y1-ch,z],[(r*.95,0),(r*1.05,ch*.12),(r*1.12,ch*.55),(r*1.55,ch*.86)],n,ku=2);q(r*1.62,y1-ch*.16,y1,base);TINT[:]=o
def statua(nd,m,c,h,ali=0,ang=0,braccio=1,n=8):
    """figura drappeggiata alta h, piedi in c, guarda verso l'angolo ang"""
    x,y,z=c;s,k=math.sin(ang),math.cos(ang);W=lambda a,b,d:(x+(a*k+d*s)*h,y+b*h,z+(-a*s+d*k)*h)
    giro(nd,m,[x,y,z],[(.150*h,0),(.155*h,.06*h),(.125*h,.30*h),(.110*h,.50*h),(.135*h,.68*h),(.125*h,.78*h),(.05*h,.835*h)],n+4,k=lambda a:1+.13*math.sin(5*a+1)+.07*math.sin(9*a))
    ell(nd,m,W(0,.915,.01),(.058*h,.078*h,.062*h),7,6)
    for S in(-1,1):
        if S>0 and braccio:tubo(nd,m,[W(.13,.76,0),W(.21,.62,.06),W(.17,.70,.20)],[.045*h,.04*h,.026*h])
        else:tubo(nd,m,[W(S*.13,.76,0),W(S*.18,.60,.05),W(S*.04,.54,.15)],[.045*h,.042*h,.03*h])
        if ali:
            P=[W(S*.05,.78,-.08),W(S*.30,1.12,-.16),W(S*.40,.92,-.20),W(S*.36,.45,-.18),W(S*.12,.42,-.10)]
            for a,b,d in((0,1,2),(0,2,3),(0,3,4)):
                for sg in(1,-1):tri(nd,m,[P[a],P[b],P[d]],None,[s*sg,0,k*sg])
# ---------- texture ----------
def rum(h,w,s,seed):
    r=np.random.default_rng(seed).normal(size=(max(2,round(h/s)),max(2,round(w/s)))).astype(np.float32);r=np.pad(r,2,mode='wrap');k=cv2.resize(r,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC);k=k[2*s:2*s+h,2*s:2*s+w];return k if k.shape==(h,w) else cv2.resize(k,(w,h))
def venato(h,w,c,seed,forza=.2,verso=.35,vc=None):
    """marmo venato"""
    Y,X=np.mgrid[0:h,0:w].astype(np.float32);t=sum(rum(h,w,s,seed+i)*s for i,s in enumerate((64,32,16,8)))*.5;v=np.abs(np.sin((X*verso+Y*(1-verso))*2*pi/w*3+t*.055));k=np.exp(-v*7)[...,None]*forza;m=(rum(h,w,48,seed+9)*.05+rum(h,w,3,seed+8)*.02)[...,None]
    im=np.ones((h,w,3),np.float32)*c*(1+m);return im*(1-k)+np.array(vc if vc is not None else np.array(c)*.55,np.float32)*k
def tessere(im,p=4,seed=0,forza=.10):
    """effetto mosaico: pixel a blocchetti con tinta leggermente diversa e fughe"""
    h,w=im.shape[:2];s=cv2.resize(im,(w//p,h//p),interpolation=cv2.INTER_AREA);g=np.random.default_rng(seed);s=s*(1+g.normal(size=s.shape[:2]+(1,))*forza);o=cv2.resize(s.astype(np.float32),(w,h),interpolation=cv2.INTER_NEAREST);o[::p]*=.86;o[:,::p]*=.86;return o
ORO=np.array([.76,.55,.21],np.float32)
def fondo_oro(h,w,seed=0):return np.ones((h,w,3),np.float32)*ORO*(1+rum(h,w,40,seed)*.10+rum(h,w,8,seed+1)*.05)[...,None]
VESTI=[((.16,.26,.52),(.75,.72,.66)),((.58,.16,.14),(.24,.34,.55)),((.80,.76,.68),(.55,.18,.16)),((.22,.42,.32),(.72,.60,.40)),((.45,.28,.48),(.82,.78,.70)),((.72,.62,.44),(.20,.28,.46)),((.30,.44,.60),(.62,.22,.18))]
def figura(im,x,y,h,g,volto=1,aureola=True,ali=False,gesto=None,ang=0):
    """figura bizantina in piedi: x centro, y piedi, h altezza (pixel)"""
    a,b=VESTI[int(g.integers(len(VESTI)))];c,s=math.cos(ang),math.sin(ang);P=lambda q:np.array([[x+(u*c-v*s)*h,y-(u*s+v*c)*h] for u,v in q],np.float32)
    pol=lambda q,col:cv2.fillPoly(im,[np.round(P(q)*16).astype(np.int32)],tuple(float(v) for v in col),cv2.LINE_AA,4);lin=lambda q,col,t:cv2.polylines(im,[np.round(P(q)*16).astype(np.int32)],False,tuple(float(v) for v in col),max(1,int(t*h)),cv2.LINE_AA,4);A=np.array(a);Bb=np.array(b)
    if ali:
        for S in(-1,1):pol([(S*.05,.78),(S*.26,.98),(S*.33,.70),(S*.24,.25),(S*.10,.45)],A*.4+[.45,.38,.30]);lin([(S*.08,.76),(S*.28,.68),(S*.24,.28)],(.92,.84,.62),.012)
    w=.145;pol([(-w,.02),(w,.02),(.12,.45),(.115,.76),(.05,.82),(-.05,.82),(-.115,.76),(-.12,.45)],Bb)
    pol([(-w*.95,.14),(-.02,.10),(.05,.40),(.12,.62),(.115,.77),(-.03,.81),(-.12,.76),(-.135,.45)],A)
    for i in range(6):u=-.11+i*.044;lin([(u,.05+.02*(i%2)),(u*.9+.01,.3),(u*.7,.55)],(Bb if i%2 else A)*(.55 if i%2 else 1.45),.011)
    lin([(-.10,.74),(.02,.5),(.10,.2)],A*1.6,.014);lin([(.09,.76),(.0,.62),(-.11,.5)],A*.5,.014)
    G=gesto if gesto is not None else int(g.integers(3));pel=(.72,.52,.36)
    if G==0:lin([(.09,.70),(.17,.56),(.10,.62)],A*1.1,.05);cv2.circle(im,tuple(int(v) for v in P([(.10,.63)])[0]),max(1,int(.026*h)),pel,-1,cv2.LINE_AA)
    elif G==1:lin([(.09,.70),(.20,.66),(.24,.80)],A*1.1,.05);cv2.circle(im,tuple(int(v) for v in P([(.24,.82)])[0]),max(1,int(.026*h)),pel,-1,cv2.LINE_AA)
    else:pol([(-.11,.52),(-.01,.52),(-.01,.65),(-.11,.65)],(.82,.74,.55));lin([(-.11,.52),(-.01,.52),(-.01,.65),(-.11,.65),(-.11,.52)],(.5,.2,.15),.01)
    q=tuple(int(v) for v in P([(0,.895)])[0])
    if aureola:cv2.circle(im,q,int(.098*h),(.93,.74,.30),-1,cv2.LINE_AA);cv2.circle(im,q,int(.098*h),(.45,.16,.10),max(1,int(.012*h)),cv2.LINE_AA)
    cv2.ellipse(im,q,(int(.050*h),int(.066*h)),0,0,360,[(.34,.22,.14),(.55,.50,.44),(.24,.14,.09)][int(g.integers(3))],-1,cv2.LINE_AA);cv2.ellipse(im,(q[0],q[1]+max(1,int(.008*h))),(int(.036*h),int(.050*h)),0,0,360,pel,-1,cv2.LINE_AA)
    if h>90:
        for S in(-1,1):cv2.circle(im,(int(q[0]+S*.014*h),int(q[1]-.002*h)),max(1,int(.006*h)),(.12,.08,.06),-1,cv2.LINE_AA)
def scena(w,h,seed,n=6,arch=True,terra=True,testo=False):
    g=np.random.default_rng(seed);im=fondo_oro(h,w,seed)
    if terra:cv2.rectangle(im,(0,int(h*.93)),(w,h),(.28,.40,.24),-1);cv2.rectangle(im,(0,int(h*.97)),(w,h),(.20,.28,.20),-1)
    if arch:
        for k in range(2):
            x=int(w*(.12+.72*k+g.uniform(-.04,.04)));a=int(w*.09);t=int(h*.42);cv2.rectangle(im,(x-a,t),(x+a,int(h*.93)),(.70,.62,.55),-1);cv2.rectangle(im,(x-a//2,int(h*.62)),(x+a//2,int(h*.93)),(.22,.20,.30),-1);cv2.fillPoly(im,[np.array([[x-a-4,t],[x+a+4,t],[x,t-int(h*.12)]])],(.62,.24,.18))
    for i in range(n):figura(im,w*(i+.5+g.uniform(-.18,.18))/n,h*.95,h*g.uniform(.60,.70),g,ali=g.random()<.15)
    return im
def rilievo(h,forza=1.):
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3);gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3);return np.clip(1+(-gx*.5-gy*.7)*forza,.35,1.5)[...,None]
def fregio(w=512,h=128,seed=0,c=(.86,.80,.70),fondo=None):
    """fascia scolpita a girali e figurine"""
    H=np.zeros((h,w),np.float32);n=4;S=w//n
    for i in range(-1,n+1):
        cx=i*S+S//2;up=1 if i%2 else -1
        for k in range(3):cv2.ellipse(H,(cx,h//2),(int(S*.40)-k*14,int(h*.38)-k*13),0,20*k,330+10*k,1,5,cv2.LINE_AA)
        for a in range(0,360,45):cv2.ellipse(H,(int(cx+S*.24*math.cos(math.radians(a))),int(h/2+h*.22*math.sin(math.radians(a)))),(9,5),a,0,360,.9,-1,cv2.LINE_AA)
        cv2.ellipse(H,(cx,h//2),(9,14),0,0,360,1,-1,cv2.LINE_AA);cv2.circle(H,(cx,h//2-18),6,1,-1,cv2.LINE_AA);cv2.ellipse(H,(cx+S//2,h//2+up*24),(14,8),up*50,0,360,1,-1,cv2.LINE_AA)
    H[:7]=1;H[-7:]=1;H=cv2.GaussianBlur(H,(0,0),1.6);b=np.array(c)*.62 if fondo is None else np.array(fondo);k=np.clip(H*1.3,0,1)[...,None];im=(np.ones((h,w,3))*b*(1-k)+np.array(c)*k)*rilievo(cv2.GaussianBlur(H,(0,0),1.2),1.1);return im.astype(np.float32)
# ---------- ombra e scrittura ----------
def raggi(escludi=(),nodi=None):
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    import trimesh
    t=np.concatenate([np.array([q[0] for q in L]) for nd in(nodi or B) for m,L in B[nd].items() if m not in escludi]);return RayMeshIntersector(trimesh.Trimesh(t.reshape(-1,3),np.arange(len(t)*3).reshape(-1,3),process=False))
def unici(P,N,q=20):
    k=np.round(np.c_[P*200,N*q]).astype(np.int64);_,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);return i,inv.ravel()
def dist(ray,o,d,K=1):
    loc,ri,_=ray.intersects_location(o,d,multiple_hits=False);dd=np.full(len(o),1e9);dd[ri]=np.linalg.norm(loc-o[ri],axis=1);return dd
def ao(ray,P,N,R=5.,K=48,e=.03):
    i,inv=unici(P,N);p,n=P[i],N[i];u=(np.arange(K)+.5)/K;a=np.arange(K)*2.399963;D=np.c_[np.sqrt(u)*np.cos(a),np.sqrt(u)*np.sin(a),np.sqrt(1-u)];t=np.where(abs(n[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]);x=np.cross(t,n);x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-12;y=np.cross(n,x);out=np.ones(len(p))
    for c in range(0,len(p),20000):
        s=slice(c,c+20000);d=(D[None,:,0,None]*x[s][:,None]+D[None,:,1,None]*y[s][:,None]+D[None,:,2,None]*n[s][:,None]).reshape(-1,3);o=np.repeat(p[s]+n[s]*e,K,0);out[s]=(np.clip(dist(ray,o,d)/R,0,1).reshape(-1,K)**.6).mean(1)
    return out[inv]
def suddividi(nodi,L=1.7,salta=()):
    """taglia a metà il lato più lungo finché supera L: la luce sta nei vertici"""
    for nd in nodi:
        for m in B[nd]:
            if m in salta:continue
            fa,out=list(B[nd][m]),[]
            while fa:
                p,n,u,t=fa.pop();e=[np.linalg.norm(p[(i+1)%3]-p[i]) for i in range(3)];i=int(np.argmax(e))
                if e[i]<=L:out.append((p,n,u,t));continue
                j,k=(i+1)%3,(i+2)%3;q,o=(p[i]+p[j])/2,(u[i]+u[j])/2;h=n[i]+n[j];h=h/(np.linalg.norm(h)+1e-9)
                fa.append((np.array([p[i],q,p[k]]),np.array([n[i],h,n[k]]),np.array([u[i],o,u[k]]),t));fa.append((np.array([q,p[j],p[k]]),np.array([h,n[j],n[k]]),np.array([o,u[j],u[k]]),t))
            B[nd][m]=out
def scrivi(nome,nodi,TEX,colore,qual={},senza=()):
    """TEX: materiale → immagine; più materiali possono condividerla (nome → altro nome)"""
    j=dict(asset=dict(version='2.0',generator='clickVenice strumenti/sanmarco'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],textures=[],images=[],samplers=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)],accessors=[],bufferViews=[],buffers=[]);buf=bytearray()
    def bv(b,t=None,st=None):
        while len(buf)%4:buf.append(0)
        v=dict(buffer=0,byteOffset=len(buf),byteLength=len(b));buf.extend(b)
        if t:v['target']=t
        if st:v['byteStride']=st
        j['bufferViews'].append(v);return len(j['bufferViews'])-1
    def acc(a,ty,ct,t,n=False,mm=False):
        k=dict(bufferView=bv(a.tobytes(),t,a.itemsize*a.shape[1] if t==34962 else None),componentType=ct,count=len(a) if t==34962 else a.size,type=ty)
        if n:k['normalized']=True
        if mm:k['min']=a.min(0).tolist();k['max']=a.max(0).tolist()
        j['accessors'].append(k);return len(j['accessors'])-1
    ti={};MAT=[]
    for m in sorted({m for nd in nodi for m in B[nd]}):
        t=TEX.get(m);key=t if isinstance(t,str) else m
        if key not in ti:
            im=Image.fromarray((np.clip(TEX[key],0,1)*255).astype(np.uint8));f=io.BytesIO();im.save(f,'WEBP',quality=qual.get(key,84),method=6);j['images'].append(dict(bufferView=bv(f.getvalue()),mimeType='image/webp'));j['textures'].append(dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=len(j['images'])-1))));ti[key]=len(j['textures'])-1
        j['materials'].append(dict(name=m,pbrMetallicRoughness=dict(baseColorTexture=dict(index=ti[key]),metallicFactor=0,roughnessFactor=.9),**(dict(extensions=dict(KHR_materials_unlit={})) if 'N' in senza else {})));MAT.append(m)
    j['extensionsUsed']=j['extensionsRequired']=['EXT_texture_webp'];T={}
    if 'N' in senza:j['extensionsUsed']=['EXT_texture_webp','KHR_materials_unlit']
    for nd in nodi:
        pr=[]
        for m,L in B[nd].items():
            P=np.array([t[0] for t in L]).reshape(-1,3);N=np.array([t[1] for t in L]).reshape(-1,3);U=np.array([t[2] for t in L]).reshape(-1,2);tn=np.repeat(np.array([t[3] for t in L]),3,0);col=np.clip(colore(nd,m,P,N)*tn,0,1)
            V=np.c_[P*1000,N*60,U*3000,col*160].round().astype(np.int64);_,i,inv=np.unique(V,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();T[nd]=T.get(nd,0)+len(P)//3
            ix=inv.astype(np.uint32 if len(i)>65535 else np.uint16);at=dict(POSITION=acc(P[i].astype(np.float32),'VEC3',5126,34962,mm=True),TEXCOORD_0=acc(U[i].astype(np.float32),'VEC2',5126,34962),COLOR_0=acc(np.c_[np.round(col[i]*255),np.full(len(i),255)].astype(np.uint8),'VEC4',5121,34962,True))
            if 'N' not in senza:at['NORMAL']=acc(np.c_[np.round(N[i]*127),np.zeros(len(i))].astype(np.int8),'VEC3',5120,34962,True)
            pr.append(dict(attributes=at,indices=acc(ix,'SCALAR',5125 if ix.dtype==np.uint32 else 5123,34963),material=MAT.index(m)))
        j['meshes'].append(dict(name=nd,primitives=pr));j['nodes'].append(dict(name=nd,mesh=len(j['meshes'])-1));j['scenes'][0]['nodes'].append(len(j['nodes'])-1)
    while len(buf)%4:buf.append(0)
    j['buffers']=[dict(byteLength=len(buf))];js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);n=28+len(js)+len(buf)
    open(nome,'wb').write(struct.pack('<III',0x46546C67,2,n)+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buf),0x4E4942)+bytes(buf));print(nome,T,'MB %.2f'%(n/1e6))
