"""Marinaio dello yacht «Serenissima»: parte da avatar-base.glb (corpo e ossa di «Gangster Dealer Musculo», EntropyNine, CC BY 4.0), toglie tatuaggi e guanti da lavoro,
ridipinge pantaloni e stivali e aggiunge una mesh nuova «divisa» (polo, colletto, cappellino, radio) sulle stesse ossa. Uscita: marinaio.glb"""
from base import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import io,sys
rng=np.random.default_rng(4)
NAVY=np.array([.055,.085,.17]);WHITE=np.array([.90,.905,.90]);ORO=np.array([.80,.62,.27])
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
b=load(1);c=load(0);h=load(5)
AW,AH=2048,1024;PM=1400
# ---------- attrezzi per le maglie ----------
def weld(P,I,W,tol=2e-4):
    k=np.round(P/tol).astype(int);_,f,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();I=inv[I];I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])];return P[f],I,W[f]
def used(P,I,W):
    u,i=np.unique(I,return_inverse=True);return P[u],i.reshape(-1,3),W[u]
def sub(P,I,W):
    e={};P=list(P);W=list(W);J=[]
    def m(a,b_):
        k=(min(a,b_),max(a,b_))
        if k not in e:e[k]=len(P);P.append((P[a]+P[b_])/2);W.append((W[a]+W[b_])/2)
        return e[k]
    for a,b_,c_ in I:
        x,y,z=m(a,b_),m(b_,c_),m(c_,a);J+=[(a,x,z),(x,b_,y),(z,y,c_),(x,y,z)]
    return np.array(P),np.array(J),np.array(W)
def clip(P,I,W,f,both=False):
    """tiene f>=0 tagliando i triangoli; both: tiene tutto ma con lo spigolo sul taglio"""
    P=list(P);W=list(W);f=list(f);e={};J=[];K=[]
    def x(a,b_):
        k=(min(a,b_),max(a,b_))
        if k not in e:
            a,b_=k;t=f[a]/(f[a]-f[b_]);e[k]=len(P);P.append(P[a]+(P[b_]-P[a])*t);W.append(W[a]+(W[b_]-W[a])*t);f.append(0.)
        return e[k]
    for T in I:
        s=[f[v]>=0 for v in T];n=sum(s)
        if n==3:J.append(tuple(T));continue
        if n==0:K.append(tuple(T));continue
        i=s.index(n==1);a,b_,c_=T[i],T[(i+1)%3],T[(i+2)%3];p,q=x(a,b_),x(a,c_);one=[(a,p,q)];two=[(p,b_,c_),(p,c_,q)]
        (J if n==1 else K).extend(one);(K if n==1 else J).extend(two)
    return np.array(P),np.array(J+(K if both else [])).reshape(-1,3),np.array(W),np.array(f)
def norm(P,I):
    n=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);N=np.zeros_like(P)
    for k in range(3):np.add.at(N,I[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def lap(P,I,X,it,fix=None,l=.6):
    import scipy.sparse as sp;n=len(P);r=I[:,[0,1,2,1,2,0]].ravel();c_=I[:,[1,2,0,0,1,2]].ravel();A=sp.csr_matrix((np.ones(len(r)),(r,c_)),(n,n));A.data[:]=1;D=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    for _ in range(it):
        Y=X+l*(D@X-X);
        if fix is not None:Y[fix]=X[fix]
        X=Y
    return X
def bordo(I):
    e=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1);u,n=np.unique(e,axis=0,return_counts=True);return np.unique(u[n==1])
def dense(m):
    D=np.zeros((len(m['P']),102));np.add.at(D,(np.arange(len(D))[:,None],m['JOINTS_0']),m['W']);return D
bP,bI,bW=weld(b['P'],b['I'],dense(b));bN=norm(bP,bI)
hP,hI,hW=weld(h['P'],h['I'],dense(h));hN=norm(hP,hI)
print('verso normali', (np.einsum('ij,ij->i',b['P'][b['I']].mean(1)-[0,1.3,0],np.cross(b['P'][b['I'][:,1]]-b['P'][b['I'][:,0]],b['P'][b['I'][:,2]]-b['P'][b['I'][:,0]]))>0).mean())
def fuori(X,P,N,d,k=6):
    """spinge X ad almeno d dalla superficie (P,N)"""
    T=cKDTree(P);_,i=T.query(X,k=k);v=X[:,None]-P[i];s=np.einsum('nki,nki->nk',v,N[i]);w=1/(np.linalg.norm(v,axis=2)+1e-3)**2;w/=w.sum(1,keepdims=True);sd=(s*w).sum(1);n=(N[i]*w[...,None]).sum(1);n/=np.linalg.norm(n,axis=1,keepdims=True)
    return X+n*np.maximum(d-sd,0)[:,None]
# ---------- braccia ----------
SH=np.array([.184,1.493,-.047]);EL=np.array([.340,1.262,-.032]);AX=(EL-SH)/np.linalg.norm(EL-SH)
def tarm(P):
    q=P*[1,1,1];q=q.copy();q[:,0]=abs(q[:,0]-.0)
    return (q-SH)@AX
MAN=.198;SPA=.012   # fine manica, cucitura della spalla
# ---------- polo ----------
hand=bW[:,[i for i,n in enumerate(nm) if __import__('re').search('Hand|Mid|Index|Ring|Pinky|Thumb',n)]].sum(1)
ARM=[i for i,n in enumerate(nm) if __import__('re').search('Upperarm|Forearm|Elbow|Hand|Mid|Index|Ring|Pinky|Thumb',n)]
def tb_(P,W):a=W[:,ARM].sum(1);return np.where(a>.05,tarm(P),-.1)
yF=lambda f:1.583-.040*f
# corpo + base del collo (che sta nella testa): una superficie sola
reg=(hand<.01);Ia=bI[reg[bI].all(1)];Ha=hI[((hP[hI][:,:,1]<1.625)&(hP[hI][:,:,2]<.075)).all(1)]
P,I,W=weld(np.r_[bP,hP],np.r_[Ia,Ha+len(bP)],np.r_[bW,hW],1.2e-3);P,I,W=used(P,I,W);t=tb_(P,W);I=I[(t[I]<.30).any(1)&(P[I][:,:,1]>1.0).all(1)];P,I,W=used(P,I,W)
P,I,W=sub(P,I,W);t=tb_(P,W);lato=t>-.09
rc=np.hypot(P[:,0]-.003,P[:,2]+.022);fc=(P[:,2]+.022)/np.maximum(rc,1e-6)
P,I,W,_=clip(P,I,W,yF(fc)-.012-P[:,1]);P,I,W=used(P,I,W);t=tb_(P,W);lato=t>-.09
P,I,W,_=clip(P,I,W,np.where(lato,MAN-t,.1));P,I,W=used(P,I,W);print('polo',len(P),len(I))
vv=np.where((P[:,2]>.0)&(P[:,1]>1.40),abs(P[:,0]-.003)-np.maximum(0,(P[:,1]-1.452)*.30),.1);P,I,W,_=clip(P,I,W,vv);P,I,W=used(P,I,W)
# apro la polo: distanza dal corpo, pieghe morbide, orlo nei pantaloni
C0=P.copy();N=norm(P,I);bd=bordo(I);t=tb_(P,W);man=ss(.0,.05,t)*(t>-.09)
X=P+N*(.007+.006*man+.006*man*ss(.08,.2,t))[:,None]
X=lap(P,I,X,14,bd);X=fuori(X,bP,bN,.006)
th=np.arctan2(X[:,0]-.004,X[:,2]+.005);r=np.hypot(X[:,0]-.004,X[:,2]+.005)
tor=(man<.02)&(X[:,1]<1.40)
# sotto il petto la stoffa scende quasi dritta
q=np.round((th+np.pi)/(2*np.pi)*47).astype(int);R=r.copy()
for k in range(48):
    s=np.where(tor&(abs(((q-k+24)%48)-24)<=1))[0];o=s[np.argsort(-X[s,1])]
    m=0;y0=0
    for v in o:
        m=max(m-(y0-X[v,1])*.16 if m else 0,r[v]);y0=X[v,1]
        if q[v]==k:R[v]=m
fall=np.where(tor,ss(1.40,1.30,X[:,1])*ss(1.062,1.10,X[:,1]),0);R=r+(R-r)*fall+.008*fall*ss(1.16,1.10,X[:,1])
X[:,0]=.004+np.sin(th)*R;X[:,2]=-.005+np.cos(th)*R
low=ss(1.085,1.055,X[:,1]);X=lap(P,I,X,8,bd,.5)
X=X+(fuori(C0,bP,bN,.004)-X)*low[:,None]
def pieghe(Q,arm):
    x,y,z=Q[...,0],Q[...,1],Q[...,2];a=np.arctan2(x-.004,z+.005);w=1.5*np.sin(9*y+2*a)+.9*np.sin(17*y-3*a+1)
    h_=.0032*ss(1.22,1.08,y)*np.sin(13*a+w)*(.6+.4*np.sin(5*a+1))                     # sbuffo sopra la cintura
    h_+=.0022*ss(1.44,1.30,y)*ss(1.06,1.16,y)*np.sin(46*(y+.35*abs(x)-.10*np.sin(3*a))+w)*(.5+.5*np.sin(2.3*a+4*y))
    for s in(-1,1):
        dx,dy,dz=(x-s*.165),(y-1.40),(z+.03);d=np.sqrt(dx*dx+dy*dy+dz*dz);an=np.arctan2(dy,-s*dx);h_+=.0034*np.exp(-(d/.085)**2)*np.sin(9*an+2*np.sin(20*d)+s)*np.clip(d/.03,0,1)
    tt=(np.abs(x)-SH[0])*AX[0]+(y-SH[1])*AX[1]+(z-SH[2])*AX[2];sl=ss(.02,.08,tt)*arm
    return h_*(1-sl)+.0024*sl*np.sin(60*tt+3*np.sin(12*z)+x*20)*np.sin(18*z+1)
X=X+norm(X,I)*pieghe(X,W[:,ARM].sum(1)>.3)[:,None]*(1-low)[:,None]
bv_=[v for v in bordo(I) if X[v,1]<1.12 and W[v][ARM].sum()<.3]
# falda che entra nei pantaloni
e_=np.sort(np.concatenate([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1);u_,n_=np.unique(e_,axis=0,return_counts=True);sb=set(map(tuple,u_[n_==1]));bs=set(bv_);mp={}
Xl,Wl,Il=list(X),list(W),list(I)
for v in bv_:mp[v]=len(Xl);q_=X[v].copy();q_[1]=.975;q_[[0,2]]=(q_[[0,2]]-[.004,-.005])*.80+[.004,-.005];Xl.append(q_);Wl.append(W[v])
for T in I:
    for a_,b2 in((T[0],T[1]),(T[1],T[2]),(T[2],T[0])):
        if a_ in bs and b2 in bs and (min(a_,b2),max(a_,b2)) in sb:Il+=[(b2,a_,mp[a_]),(b2,mp[a_],mp[b2])]
X,I,W=np.array(Xl),np.array([tuple(q_) for q_ in Il]),np.array(Wl);print('falda',len(bv_))
polo=(X,I,W)
# ---------- colletto ----------
sP,sI,sW=X,I,W;sN=norm(X,I);allP=np.r_[sP,hP];allN=np.r_[sN,hN]
def griglia(F,nu,nv,chiuso=False):
    J=[]
    for v in range(nv-1):
        for u in range(nu if chiuso else nu-1):
            a,b_=v*nu+u,v*nu+(u+1)%nu;J+=[(a,b_,a+nu),(b_,b_+nu,a+nu)]
    return np.array(J)
nu,nv=57,12;ph=np.linspace(np.radians(13),np.radians(347),nu);fr=np.cos(ph);e=np.c_[np.sin(ph),0*ph,np.cos(ph)]
F=np.c_[.003+.077*np.sin(ph),1.583-.040*fr-.004*np.cos(2*ph),-.022+.074*fr]
for _ in range(4):F=fuori(F,hP,hN,.007);F=np.r_[F[:1],(F[:-2]+2*F[1:-1]+F[2:])/4,F[-1:]]
dv=np.degrees(np.minimum(ph,2*np.pi-ph));ln=.046+.030*np.exp(-((dv-13)/16)**2)
Gc=[]
for j in range(nv):
    if j<3:Gc.append(F-e*.0045-np.array([0,1,0])*(.028*(1-j/3)))                      # listino in piedi
    else:
        s=(j-3)/(nv-4);a=np.radians(35+25*np.maximum(fr,0));L=F+e*(.0035*np.sin(min(s*4,1)*np.pi/2))-np.array([0,1,0])*.001+ln[:,None]*s*(e*np.cos(a)[:,None]*.95-np.array([0,1,0])*np.sin(a)[:,None])
        L[:,0]+=np.sign(np.sin(ph))*.012*s*np.exp(-((dv-13)/14)**2);Gc.append(fuori(L,allP,allN,.0075 if s>.05 else .005) if s>0 else L)
cP=np.concatenate(Gc);cI=griglia(None,nu,nv);cP=lap(cP,cI,cP,2,None,.4)
_,i=cKDTree(sP).query(cP,k=4);cW=sW[i].mean(1);cW=lap(cP,cI,cW,6)
uvc=np.c_[np.tile(np.linspace(0,1,nu),nv),np.repeat(np.linspace(0,1,nv),nu)]
# ---------- cappellino ----------
nu2,nv2=64,13;az=np.linspace(0,2*np.pi,nu2+1);f=np.cos(az);yb=1.7625+.0245*f-.002*np.cos(2*az)
hc=np.array([.002,0,-.006]);xz=hP-hc;hy=hP[:,1];ha=np.arctan2(xz[:,0],xz[:,2]);hr=np.hypot(xz[:,0],xz[:,2])
rb=[]
for a,y in zip(az[:-1],yb[:-1]):
    s=(abs(hy-y)<.016)&(abs((ha-a+np.pi)%(2*np.pi)-np.pi)<.16)&(hy>1.745);rb.append(np.percentile(hr[s],70) if s.sum()>2 else np.nan)
rb=np.array(rb);k=np.arange(64);ok=~np.isnan(rb);rb=np.interp(k,k[ok],rb[ok],period=64)
for _ in range(6):rb=(np.roll(rb,1)+2*rb+np.roll(rb,-1))/4
rb=np.r_[rb,rb[0]]+.0085
K=[];HT=1.884
for j in range(nv2):
    s=j/(nv2-1);ang=s*np.pi/2;rr=np.cos(ang)**.62;yy=np.sin(ang)**.92;R2=rb*rr;H2=(HT-yb)*yy+.010*np.maximum(f,0)**2*np.sin(np.pi*s)
    K.append(np.c_[hc[0]+np.sin(az)*R2,yb+H2,hc[2]+np.cos(az)*R2-.004*yy])
kP=np.concatenate(K);kP[:nu2+1]=kP[:nu2+1];kI=griglia(None,nu2+1,nv2);kP=fuori(kP,hP,hN,.005);uvk=np.c_[np.tile((az+np.pi)%(2*np.pi) if 0 else az,nv2)/(2*np.pi),np.repeat(np.linspace(1,0,nv2),nu2+1)]
# visiera: due facce
nb=25;ba=np.linspace(-1.12,1.12,nb);V=[]
r0=np.interp(ba%(2*np.pi),az,rb);y0=np.interp(ba%(2*np.pi),az,yb)
for lato_ in(0,1):
    for j in range(7):
        s=j/6;L=.074*np.cos(ba/1.12*np.pi/2)**.55;p0=np.c_[hc[0]+np.sin(ba)*(r0-.002),y0+.003,hc[2]+np.cos(ba)*(r0-.002)]
        p1=p0+np.c_[.10*L*np.sin(ba),-.010*L/.074-.10*L,L];p=p0+(p1-p0)*s;p[:,1]+=.012*np.sin(np.pi*s*.6)*np.cos(ba/1.12*np.pi/2)-.016*(np.sin(ba)**2)*s*np.cos(ba/1.12*np.pi/2)**.55-(.0028 if lato_ else 0);V.append(p)
vP=np.concatenate(V);g0=griglia(None,nb,7);vI=np.r_[g0,g0[:,::-1]+nb*7];orl=[(6*nb+u,7*nb+6*nb+u,6*nb+u+1) for u in range(nb-1)]+[(6*nb+u+1,13*nb+u,13*nb+u+1) for u in range(nb-1)];vI=np.r_[vI,orl]
uvv=np.c_[np.tile(np.linspace(0,1,nb),14),np.tile(np.repeat(np.linspace(0,1,7),nb),2)]
bt=[];br=[]   # bottone in cima
top=kP[-1];oct_=np.linspace(0,2*np.pi,9)[:-1];bt=np.r_[[top+[0,.004,0]],top+np.c_[.0065*np.sin(oct_),0*oct_-.001,.0065*np.cos(oct_)]];bI2=np.array([(0,1+i,1+(i+1)%8) for i in range(8)])
hd=np.zeros(102);hd[nm.index('Head_040')]=1
# ---------- radio VHF alla cintura (fianco sinistro, un po' dietro) ----------
wa=np.radians(112);cc=c['P'][(c['P'][:,1]>1.0)&(c['P'][:,1]<1.045)];ca=np.arctan2(cc[:,0]-.004,cc[:,2]+.005);s=abs(ca-wa)<.12;rw=np.percentile(np.hypot(cc[s,0]-.004,cc[s,2]+.005),90)
ex=np.array([np.sin(wa),0,np.cos(wa)]);ez=np.array([np.cos(wa),0,-np.sin(wa)]);ey=np.array([0,1,0.])
def scat(cx,cy,cz,a,b_,d,sm=.8):   # scatola con le facce separate, coordinate fuori/su/lungo la cintura
    p=[];i=[];u=[]
    for ax_ in range(3):
        for s in(-1,1):
            o=[k for k in range(3) if k!=ax_];k0=len(p)
            for uu,vv_ in((-1,-1),(1,-1),(1,1),(-1,1)):
                q=np.zeros(3);q[ax_]=s;q[o[0]]=uu;q[o[1]]=vv_;q=q*[a,b_,d]+[cx,cy,cz];p.append(np.array([.004,1.02,-.005])+ex*(rw+q[0])+ey*q[1]+ez*q[2]);u.append(((uu+1)/2,(vv_+1)/2))
            n=np.cross(p[k0+1]-p[k0],p[k0+2]-p[k0]);out=(ex,ey,ez)[ax_]*s;i+= [(k0,k0+1,k0+2),(k0,k0+2,k0+3)] if n@out>0 else [(k0,k0+2,k0+1),(k0,k0+3,k0+2)]
    return np.array(p),np.array(i),np.array(u)
RB=[scat(.019,-.015,0,.015,.047,.027),scat(.019,.060,-.016,.0045,.034,.0045),scat(.019,.037,.012,.006,.007,.006)]
pel=np.zeros(102);pel[nm.index('Hip_03')]=1
# ---------- atlante ----------
def smooth_n(P,I):return norm(P,I)
parts=[]   # P,I,W,N,uv(px)
X,I,W=polo;t=tarm(X);spalla=np.minimum(t-SPA,(W[:,ARM].sum(1)-.42)*.2)
Nn=norm(X,I)
def pezzo(X,I,W,Nn,f):
    Q,J,D,_=clip(X,I,np.c_[W,Nn],f);u,i=np.unique(J,return_inverse=True);return Q[u],i.reshape(-1,3),D[u][:,:102],D[u][:,102:]
torso=pezzo(X,I,W,Nn,-spalla);man_=pezzo(X,I,W,Nn,spalla)
def utorso(Q,back):
    x,z=Q[:,0]-.004,Q[:,2]+.005;a=np.arctan2(x,-z if back else z);a=np.clip(a,-1.75,1.75);u=a*.16;k=ss(1.36,1.46,Q[:,1]);u=u*(1-k)+x*1.12*k
    if back:u=-u
    return np.c_[(.25+u)*PM+(700 if back else 0),(1.605-Q[:,1])*PM+10]
for back in(0,1):
    zc=torso[0][:,2]+.02+.0*torso[0][:,1];Q,J,w_,n_=pezzo(torso[0],torso[1],torso[2],torso[3],-zc if back else zc);parts.append((Q,J,w_,n_,utorso(Q,back)));print('mezzo',back,parts[-1][4].min(0),parts[-1][4].max(0))
AXs=lambda s:AX*[s,1,1]
for s,oy in((1,0),(-1,330)):
    f=man_[0][:,0]*s;Q,J,w_,n_=pezzo(*man_,f);A=AXs(s);v=Q-SH*[s,1,1];tt=v@A;v=v-tt[:,None]*A;up=np.array([0,0,1.])-A*A[2];up/=np.linalg.norm(up);sd=np.cross(A,up);an=np.arctan2(v@sd,v@up)*s
    # taglio sotto il braccio: angolo -> 0 al centro esterno
    cen=np.arctan2(np.array([s,1,0.])@sd,np.array([s,1,0.])@up)*s;an=(an-cen+np.pi)%(2*np.pi)-np.pi
    Tn=an[J];big=np.ptp(Tn,axis=1)>np.pi;J=J.copy();add={};Q=list(Q);w_=list(w_);n_=list(n_);an=list(an);tt=list(tt)
    for q in np.where(big)[0]:
        for k_ in range(3):
            v0=J[q,k_]
            if an[v0]<0:
                if v0 not in add:add[v0]=len(Q);Q.append(Q[v0]);w_.append(w_[v0]);n_.append(n_[v0]);an.append(an[v0]+2*np.pi);tt.append(tt[v0])
                J[q,k_]=add[v0]
    an,tt=np.array(an),np.array(tt);parts.append((np.array(Q),J,np.array(w_),np.array(n_),np.c_[1405+(an+3.4)/7.6*635,oy+8+(tt+.03)*PM]))
nP=len(parts)
parts.append((cP,cI,cW,norm(cP,cI),np.c_[1408+uvc[:,0]*630,672+uvc[:,1]*70]))
kN=norm(kP,kI);kN[::nu2+1]=kN[nu2::nu2+1]=(kN[::nu2+1]+kN[nu2::nu2+1]);kN/=np.linalg.norm(kN,axis=1,keepdims=True)
u=((uvk[:,0]+.5)%1.0);
# giunta del cappellino dietro: ruoto la griglia
kw=np.tile(hd,(len(kP),1));ord_=np.r_[np.arange(32,64),np.arange(0,33)];G=np.concatenate([ord_+j*(nu2+1) for j in range(nv2)]);kP2,kN2=kP[G],kN[G];parts.append((kP2,kI,kw[G],kN2,np.c_[1408+np.tile(np.linspace(0,1,nu2+1),nv2)*630,752+uvk[:,1]*150]))
parts.append((vP,vI,np.tile(hd,(len(vP),1)),norm(vP,vI),np.c_[1408+uvv[:,0]*300,912+uvv[:,1]*70]))
parts.append((bt,bI2,np.tile(hd,(9,1)),norm(bt,bI2),np.tile([1412.,916.],(9,1))+rng.random((9,2))))
for k_,(p,i,u_) in enumerate(RB):parts.append((p,i,np.tile(pel,(len(p),1)),norm(p,i),np.c_[1720+u_[:,0]*50+k_*60,915+u_[:,1]*90]))
# facce tutte verso fuori (per le griglie controllo con le normali)
for k_,p in enumerate(parts):
    P_,I_,W_,N_,U_=p
    if k_>=nP and k_<nP+2 or k_==nP+2:
        c_=P_[I_].mean(1);n=np.cross(P_[I_[:,1]]-P_[I_[:,0]],P_[I_[:,2]]-P_[I_[:,0]]);ref=c_-[0,c_[:,1].mean()-(.0 if k_!=nP+2 else -.0),-.01]
        if k_!=nP+2:
            sg=np.einsum('ij,ij->i',n,ref).sum()
            if sg<0:parts[k_]=(P_,I_[:,::-1],W_,-N_ if np.einsum('ij,ij->i',N_,P_-[0,P_[:,1].mean(),-.01]).sum()<0 else N_,U_)
        elif n[:len(I_)//4,1].sum()<0:parts[k_]=(P_,I_[:,::-1],W_,-N_,U_)
off=np.cumsum([0]+[len(p[0]) for p in parts]);dP=np.concatenate([p[0] for p in parts]);dI=np.concatenate([p[1]+o for p,o in zip(parts,off)]);dW=np.concatenate([p[2] for p in parts]);dN=np.concatenate([p[3] for p in parts]);dU=np.concatenate([p[4] for p in parts])
dN/=np.maximum(np.linalg.norm(dN,axis=1,keepdims=True),1e-9);print('divisa',len(dP),len(dI))
# ---------- pittura della divisa ----------
A,mk=rast(dU/[AW,AH],dI,np.c_[dP,dN],AH,AW);pos=A[...,:3];Y,XX=np.mgrid[0:AH,0:AW]
img=np.zeros((AH,AW,3),np.float32)+WHITE;x,y,z=pos[...,0],pos[...,1],pos[...,2];tor=(XX<1400)&mk;tt=(abs(x)-SH[0])*AX[0]+(y-SH[1])*AX[1]+(z-SH[2])*AX[2]
fold=pieghe(pos,(XX>=1400)&(Y<662))*mk;H=fold*1.15
noi=cv2.GaussianBlur(rng.normal(size=(AH,AW)).astype(np.float32),(0,0),1.2);noi/=noi.std()
px=1/PM
pq=(np.sin(XX*np.pi/2.5)*np.sin(Y*np.pi/2.5))*.00010;H+=pq*(tor|((XX>=1400)&(Y<662)))
# carré blu sulle spalle con filetto
yk=np.where(z>-.02,1.452+.25*abs(x)-.0*x,1.478-.9*x*x);car=tor&(y>yk);fil=tor&(y>yk-.007)&(y<=yk)
img[car]=NAVY;img[fil]=ORO*.95;H-=.0005*np.exp(-((y-yk)/.0022)**2)*tor
sl=(XX>=1400)&(Y<662)&mk;img[sl]=NAVY;img[sl&(tt>MAN-.030)&(tt<MAN-.024)]=ORO*.95;H-=.0005*sl*np.exp(-((tt-(MAN-.016))/.0015)**2)
H-=.0008*sl*np.exp(-((tt-SPA)/.004)**2)
# abbottonatura
pl=tor&(XX<700)&(abs(x-.003)<.0165)&(y>1.335);H+=.0007*pl;ed=pl&(abs(abs(x-.003)-.0135)<.0008);img[ed&~car]*=.86;H-=.0005*ed
img[tor&(XX<700)&(abs(x-.003)<.0012)&(y>1.335)]*=.55
for by in(1.355,1.400,1.443):
    d=np.hypot(x-.003,y-by);q=tor&(XX<700)&(d<.0058);img[q]=[.86,.84,.78];H[q]+=.0014;img[q&(d>.0047)]=[.55,.53,.5];img[q&(np.hypot(abs(x-.003)-.0014,abs(y-by)-.0014)<.0007)]=[.25,.24,.23]
# ombra morbida di contatto
ao=np.ones((AH,AW),np.float32);ao*=1-.35*ss(1.10,1.06,y)*tor
for s in(-1,1):d=np.sqrt((x-s*.175)**2+(y-1.385)**2+(z+.03)**2);ao*=1-.30*np.exp(-(d/.05)**2)*(tor|sl)
ao*=1-.25*np.exp(-((y-1.10)/.03)**2)*0
ao*=1+np.clip(fold*38,-.20,.05)
# scritte ricamate
FT='/usr/share/fonts/truetype';import glob
def font(sz,bold=True):
    for p in glob.glob(FT+'/**/*.ttf',recursive=True):
        if ('LiberationSerif-Bold.ttf' if bold=='s' else 'LiberationSans-Bold.ttf') in p:return ImageFont.truetype(p,sz)
    for p in glob.glob(FT+'/**/DejaVuSans-Bold.ttf',recursive=True):return ImageFont.truetype(p,sz)
def scritta(txt,cx,cy,sz,col,sp=0,kind=True,img=img):
    global H
    f_=font(sz*3,kind);w=sum(f_.getlength(ch)+sp*3 for ch in txt)-sp*3;im=Image.new('L',(int(w)+30,sz*5));d=ImageDraw.Draw(im);xx=15
    for ch in txt:d.text((xx,sz*.6),ch,255,font=f_);xx+=f_.getlength(ch)+sp*3
    im=im.resize((im.width//3,im.height//3),Image.LANCZOS);m=np.array(im)/255.;x0=int(cx-m.shape[1]/2);y0=int(cy-m.shape[0]/2);sl_=np.s_[y0:y0+m.shape[0],x0:x0+m.shape[1]]
    img[sl_]=img[sl_]*(1-m[...,None])+np.array(col)*m[...,None];H[sl_]+=m*.0005
def ancora(cx,cy,r,col):
    global H
    k=4;n=int(r*2.6*k);im=Image.new('L',(n,n));d=ImageDraw.Draw(im);o=n/2;R=r*k;w=int(max(2,.17*R))
    d.ellipse([o-.22*R,o-1.08*R,o+.22*R,o-.64*R],outline=255,width=w);d.line([o,o-.66*R,o,o+.95*R],fill=255,width=w);d.line([o-.45*R,o-.38*R,o+.45*R,o-.38*R],fill=255,width=w)
    d.arc([o-.82*R,o-.72*R,o+.82*R,o+.98*R],15,165,fill=255,width=w)
    for s in(-1,1):d.polygon([(o+s*.98*R,o+.0*R),(o+s*.52*R,o+.30*R),(o+s*.98*R,o+.55*R)],fill=255)
    im=im.resize((n//k,n//k),Image.LANCZOS);m=np.array(im)/255.;x0=int(cx-m.shape[1]/2);y0=int(cy-m.shape[0]/2);s=np.s_[y0:y0+m.shape[0],x0:x0+m.shape[1]];img[s]=img[s]*(1-m[...,None])+np.array(col)*m[...,None];H[s]+=m*.0005
yy=lambda q:(1.605-q)*PM+10
scritta('SERENISSIMA',1050,yy(1.425),44,NAVY,5,'s');ancora(1050,yy(1.325),44,NAVY);scritta('EQUIPAGGIO',1050,yy(1.245),26,NAVY,7)
ancora(350+.082*PM,yy(1.415),17,NAVY);scritta('SERENISSIMA',350+.082*PM,yy(1.385),12,NAVY,1,'s')
# colletto, cappellino, visiera, radio
q=(XX>=1400)&(Y>=664)&(Y<748);img[q]=WHITE;lv=(Y-672)/70.;img[q&(lv>.90)&(lv<.96)]=NAVY
q=(XX>=1400)&(Y>=748)&(Y<908);img[q]=NAVY*1.05;kx=(XX-1408)/630.;kv=(Y-752)/150.
for s in range(6):
    e=np.exp(-((kx-(s+.0)/6-1/12)/.0016)**2);H-=.0009*e*q;img[q]*=(1-.35*np.exp(-((abs(kx-s/6-1/12)-.006)/.0012)**2)[q])[:,None]
q2=q&(kv>.93);H+=.0004*q2
ancora(1408+315,752+150*.52,25,ORO);scritta('SERENISSIMA',1408+315,752+150*.80,13,WHITE,1,'s');
for cx in(1408+16,1408+614):pass
q=(XX>=1400)&(XX<1716)&(Y>=908);img[q]=NAVY*1.05;bv=(Y-912)/70.
for s in(.2,.36,.52,.68,.84):e=np.exp(-((bv-s)/.012)**2)*q;H-=.0004*e;img*=(1-.25*e)[...,None]
img[q&(bv>.955)]=ORO*.95
q=(XX>=1716)&(Y>=908);img[q]=[.05,.052,.058];q=(XX>1726)&(XX<1764)&(Y>922)&(Y<942);img[q]=[.35,.45,.36]
for ry in range(955,995,6):img[ry:ry+2,1728:1762]=[.02,.02,.02]
img=np.clip(img*ao[...,None]*(1+.012*noi[...,None]),0,1)
def allarga(im,m,n=10):   # bordi delle isole ripetuti
    m=m.astype(np.uint8)
    for _ in range(n):
        d=cv2.dilate(m,np.ones((3,3),np.uint8));w=cv2.blur(m.astype(np.float32),(3,3));s=cv2.blur(im*m[...,None].astype(np.float32),(3,3))/np.maximum(w,1e-6)[...,None];q=(d>0)&(m==0);im[q]=s[q];m=d
    return im
H3=allarga(np.repeat(H[...,None],3,2).astype(np.float32),mk,8)[...,0];H3=cv2.GaussianBlur(H3,(0,0),.8);gx=cv2.Sobel(H3,cv2.CV_32F,1,0,ksize=3)/8/px;gy=cv2.Sobel(H3,cv2.CV_32F,0,1,ksize=3)/8/px
nn=np.dstack([-gx,gy,np.ones_like(gx)]);nn/=np.linalg.norm(nn,axis=2,keepdims=True);nn[~cv2.dilate(mk.astype(np.uint8),np.ones((9,9))).astype(bool)]=[0,0,1]
img=allarga(img.astype(np.float32),mk,12)
divC,divN=img,cv2.resize(nn*.5+.5,(1024,512),interpolation=cv2.INTER_AREA)
# ---------- pelle del corpo e guanti da vela ----------
tb=tex(2);U=b['TEXCOORD_0'];fi=ws(b,'(Mid|Index|Ring|Pinky)[23]|Thumb3');mn=ws(b,'Hand|Mid|Index|Ring|Pinky|Thumb')
A,k=rast(U,b['I'],np.c_[b['P'],fi,mn],1024,1024);lum=tb.mean(2);sat=tb.max(2)-tb.min(2)
sk=k&(tb[...,0]>tb[...,2]*1.12)&(tb[...,0]>.42);gl=k&(A[...,4]>.5)&~sk
def sfuma(im,m,s):w=cv2.GaussianBlur(m.astype(np.float32),(0,0),s);return cv2.GaussianBlur(im*m[...,None].astype(np.float32),(0,0),s)/np.maximum(w,1e-5)[...,None],w
th=tex(5);HA,hk=rast(h['TEXCOORD_0'],h['I'],h['P'],1024,1024)
PELLE=np.array([.70,.535,.455]);print('pelle collo',th[40:120,540:640].mean((0,1)))
gr=cv2.GaussianBlur(rng.normal(size=(1024,1024)).astype(np.float32),(0,0),1.3);gr/=gr.std();lo=cv2.GaussianBlur(rng.normal(size=(1024,1024)).astype(np.float32),(0,0),22);lo/=lo.std()
def pelle(sh):return np.clip(PELLE*(1+.022*gr[...,None]+.014*lo[...,None])*[1,1,1]+np.dstack([.006*lo,-.002*lo,-.003*lo]),0,1)
nb_=pelle(0);guanto=k&((XX[:1024,:1024]<245)|(XX[:1024,:1024]>770))&(Y[:1024,:1024]<480)&~sk;out=nb_.copy()
gg=np.clip(lum*2.6,0,1);rosso=guanto&(tb[...,0]>.6)&(tb[...,2]<.5);f3=ss(.45,.62,A[...,3])
base=np.array([.13,.15,.20])*(.55+.9*gg[...,None]);palm=cv2.GaussianBlur(rosso.astype(np.float32),(0,0),.8)[...,None];base=base*(1-palm)+np.array([.80,.80,.78])*palm
G2=base*(1-f3[...,None])+nb_*(.86+.25*gg[...,None])*f3[...,None];orl=np.exp(-((A[...,3]-.53)/.05)**2);G2*=(1-.35*orl[...,None]);out[guanto]=G2[guanto]
bodyC=allarga(out.astype(np.float32),k,10)
# ---------- testa: niente tatuaggi, abbronzata, barba curata ----------
yy_,zz_=HA[...,1],HA[...,2];neck=hk&(Y[:1024,:1024]<230)&(yy_<1.68);L=th.mean(2);loc,_=sfuma(th,neck&(L>.52),14);dark=neck&(L<loc.mean(2)-.03)&(Y[:1024,:1024]<225)
dark=cv2.dilate(dark.astype(np.uint8),np.ones((7,7))).astype(bool)&neck;ch=(yy_>1.0)
m=cv2.GaussianBlur((dark&((yy_<1.625)|((yy_<1.668)&(Y[:1024,:1024]<225)&(((XX[:1024,:1024]>310)&(XX[:1024,:1024]<480))|((XX[:1024,:1024]>545)&(XX[:1024,:1024]<715)))))).astype(np.float32),(0,0),5)[...,None];m=np.clip(m*1.6,0,1);fill,_=sfuma(th,neck&~dark&(L>.5),16);hc_=th*(1-m)+fill*(1+.02*gr[...,None])*m
# il collo prende il colore del corpo verso il basso
bl=(ss(1.60,1.545,yy_)*hk)[...,None];hc_=hc_*(1-bl)+nb_*bl
skin=hc_.max(2)-hc_.min(2);pel_=np.clip((.60-hc_.mean(2))/.30,0,1)*(hc_[...,0]-hc_[...,2]<.24)*(HA[...,2]>-.2);
cap=hk&(yy_>1.70)&(pel_>.25);brb=(yy_<1.70)&(yy_>1.60)&(zz_>-.02)
hc_=hc_*(1-.50*(pel_*brb)[...,None]*np.array([.85,1,1.08]));hc_=hc_*(1-.35*(pel_*(yy_>=1.70)*((zz_<.06)|(yy_>1.79)))[...,None])
hc_=np.clip(hc_*np.array([1.0,.955,.915]),0,1);hc_=allarga(hc_.astype(np.float32),hk,8)
# ---------- pantaloni, cintura, stivali da barca ----------
tc=tex(0);CA,ck=rast(c['TEXCOORD_0'],c['I'],np.c_[c['P'],ws(c,'Foot|Toe')],1024,1024);cy,ft=CA[...,1],CA[...,3];l=tc.mean(2);cs=tc.max(2)-tc.min(2);oc=tc.copy()
grey=ck&(cs<.09)&(ft<.5)&(l<.5);d=l/np.median(l[grey]);tela=np.array([.085,.115,.205]);tw=1+.05*np.sin((XX[:1024,:1024]+Y[:1024,:1024])*np.pi/1.5);oc[grey]=(tela*(.45+.55*d[...,None])*tw[...,None])[grey]
q=ck&~grey&(ft<.5);oc[q]=np.clip(tc[q]*[.62,.55,.52],0,1)
boot=ck&(cy<.135)&(ft>=.4)&(cs>.03)|(ck&(cy<.10));cu=np.array([.34,.205,.12])*np.clip(l/.33,.35,1.6)[...,None];oc[boot]=cu[boot];sole=boot&(cy<.026);oc[sole]=(np.array([.86,.85,.81])*np.clip(.75+.5*l,0,1)[...,None])[sole];fl=boot&(cy>=.026)&(cy<.031);oc[fl]=[.12,.08,.05]
clothC=np.clip(oc,0,1)
for n,i in(('divC',divC),('divN',divN),('bodyC',bodyC),('headC',hc_),('clothC',clothC)):Image.fromarray((np.clip(i,0,1)*255).astype(np.uint8)).save(n+'.png')
# ---------- triangoli coperti da togliere ----------
def scopri(m,cop):I=m['I'];return I[~cop[I].all(1)]
tP=tb_(b['P'],dense(b));op=np.hypot((b['P'][:,0]-.003)/1.0,0)<.030+.0*b['P'][:,1];front=(b['P'][:,2]>0)&(b['P'][:,1]>1.425)&op
top_=(b['P'][:,1]>1.535)&(abs(b['P'][:,0])<.10)
bcop=(tP<MAN-.045)&~front&~top_&(mn<.01);bI_=scopri(b,bcop)
uv=c['TEXCOORD_0'];cl=tex(0)[(uv[:,1]*1023).astype(int).clip(0,1023),(uv[:,0]*1023).astype(int).clip(0,1023)];bx=(cl.min(1)>.45)&(c['P'][:,1]>.96);cI_=c['I'][~bx[c['I']].any(1)]
hcop=(h['P'][:,1]>np.interp(np.arctan2(h['P'][:,0]-.002,h['P'][:,2]+.006)%(2*np.pi),az,yb)+.022);hI_=scopri(h,hcop);print('triangoli',len(b['I']),len(bI_),len(c['I']),len(cI_),len(h['I']),len(hI_))
# ---------- scrivo il glb ----------
j=g.j;ch_={};bv=j['bufferViews'];chunks=[bytes(g.b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]) for v in bv]
def webp(a,q):
    f_=io.BytesIO();Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f_,'WEBP',quality=q,method=6);return f_.getvalue()
for i,a in((0,clothC),(2,bodyC),(5,hc_)):chunks[j['images'][i]['bufferView']]=webp(a,86)
def add(b_,**k):chunks.append(b_);bv.append(dict(buffer=0,byteLength=len(b_),**k));return len(bv)-1
def acc(a,ty,ct,tg,**k):
    b_=a.tobytes();st=a.itemsize*(a.shape[1] if a.ndim>1 else 1);kw=dict(target=tg)
    if tg==34962:kw['byteStride']=st
    j['accessors'].append(dict(bufferView=add(b_,**kw),componentType=ct,count=len(a),type=ty,**k));return len(j['accessors'])-1
def compatta(mi,I):   # toglie anche i vertici non piu' usati
    p=j['meshes'][mi]['primitives'][0];u,i=np.unique(I,return_inverse=True)
    for k_,ai in p['attributes'].items():
        a=j['accessors'][ai];r=g.raw(ai)[u];st=(r.itemsize*r.shape[1]+3)//4*4;pad=np.zeros((len(r),st),np.uint8);pad[:,:r.itemsize*r.shape[1]]=np.ascontiguousarray(r).view(np.uint8).reshape(len(r),-1)
        e={x:a[x] for x in('normalized',) if x in a}
        if k_=='POSITION':e.update(min=r.min(0).tolist(),max=r.max(0).tolist())
        j['accessors'].append(dict(bufferView=add(pad.tobytes(),target=34962,byteStride=st),componentType=a['componentType'],count=len(r),type=a['type'],**e));p['attributes'][k_]=len(j['accessors'])-1
    p['indices']=acc(i.astype(np.uint16).ravel(),'SCALAR',5123,34963)
compatta(0,cI_);compatta(1,bI_);compatta(5,hI_)
Pq=dP/S+O;top4=np.argsort(-dW,1)[:,:4];w4=np.take_along_axis(dW,top4,1);w4/=w4.sum(1,keepdims=True);wi=np.round(w4*255).astype(int);wi[:,0]+=255-wi.sum(1)
wn=np.round(dN*127).astype(np.int8);wn=np.c_[wn,np.zeros(len(wn),np.int8)];uvq=np.round(dU/[AW,AH]*65535).clip(0,65535).astype(np.uint16);P32=Pq.astype(np.float32)
at=dict(POSITION=acc(P32,'VEC3',5126,34962,min=P32.min(0).tolist(),max=P32.max(0).tolist()),TEXCOORD_0=acc(uvq,'VEC2',5123,34962,normalized=True),JOINTS_0=acc(top4.astype(np.uint8),'VEC4',5121,34962),WEIGHTS_0=acc(wi.astype(np.uint8),'VEC4',5121,34962,normalized=True))
j['accessors'].append(dict(bufferView=add(wn.tobytes(),target=34962,byteStride=4),componentType=5120,count=len(wn),type='VEC3',normalized=True));at['NORMAL']=len(j['accessors'])-1
ix=acc(dI.astype(np.uint16).ravel(),'SCALAR',5123,34963)
for a,q in((divC,88),(divN,86)):j['images'].append(dict(bufferView=add(webp(a,q)),mimeType='image/webp'));j['textures'].append(dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=len(j['images'])-1))))
nt=len(j['textures']);j['materials'].append(dict(name='divisa',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=nt-2),metallicFactor=0,roughnessFactor=.86),normalTexture=dict(index=nt-1)))
j['materials'][0]['pbrMetallicRoughness']['roughnessFactor']=.85;j['materials'][1]['pbrMetallicRoughness']['roughnessFactor']=.62;j['materials'][5]['pbrMetallicRoughness']['roughnessFactor']=.62
j['meshes'].append(dict(name='divisa',primitives=[dict(attributes=at,indices=ix,material=len(j['materials'])-1)]));j['nodes'].append(dict(name='divisa',mesh=len(j['meshes'])-1,skin=j['nodes'][6]['skin']));j['nodes'][4]['children'].append(len(j['nodes'])-1)
j['asset']['extras']['title']='Marinaio della Serenissima (da «Gangster Dealer Musculo», modificato)'
# tolgo i pezzi non piu' usati
ua=set();ub=set()
for m in j['meshes']:
    for p in m['primitives']:ua|=set(p['attributes'].values())|{p['indices']}
for s in j['skins']:ua.add(s['inverseBindMatrices'])
for a in j['animations']:
    for s in a['samplers']:ua|={s['input'],s['output']}
ra={o:n for n,o in enumerate(sorted(ua))};j['accessors']=[j['accessors'][o] for o in sorted(ua)]
for m in j['meshes']:
    for p in m['primitives']:p['attributes']={k_:ra[v] for k_,v in p['attributes'].items()};p['indices']=ra[p['indices']]
for s in j['skins']:s['inverseBindMatrices']=ra[s['inverseBindMatrices']]
for a in j['animations']:
    for s in a['samplers']:s['input'],s['output']=ra[s['input']],ra[s['output']]
ub={a['bufferView'] for a in j['accessors']}|{i['bufferView'] for i in j['images']};rb_={o:n for n,o in enumerate(sorted(ub))};nb2=bytearray();nv_=[]
for o in sorted(ub):
    while len(nb2)%4:nb2+=b'\0'
    v=dict(bv[o]);v['byteOffset']=len(nb2);v['byteLength']=len(chunks[o]);nb2+=chunks[o];nv_.append(v)
while len(nb2)%4:nb2+=b'\0'
for a in j['accessors']+j['images']:a['bufferView']=rb_[a['bufferView']]
j['bufferViews']=nv_;j['buffers']=[dict(byteLength=len(nb2))];js=json.dumps(j,separators=(',',':'),ensure_ascii=False).encode();js+=b' '*(-len(js)%4)
open('marinaio.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(nb2))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(nb2),0x4E4942)+bytes(nb2));print('byte',28+len(js)+len(nb2))
