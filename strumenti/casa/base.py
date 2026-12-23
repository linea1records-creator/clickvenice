# Casa popolare veneziana in affitto (richiesta di Pietro): attrezzi comuni a esterno e interno. Misure uguali in `CAS` di gtvenice.js.
# Pianta interna: u 0-10,4 (da sinistra a destra guardando la facciata da fuori), v 0-8,4 (dalla facciata verso il fondo), muri esterni 0,3 m.
# Nel glb: x = u - 5,2, y in su, z = -(v + 0,3); origine = centro della facciata a terra, z verso chi guarda da fuori.
import sys,math,os,io,json,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gk import *
import gk,tex,trimesh
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,D,T,Y1,C0,C1=10.4,8.4,.3,3.3,3.0,6.1
PT=lambda u,y,v:(u-5.2,y,-(v+T))
FN=lambda b,s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
# finestre: (lato, inizio, quota, larghezza, altezza). lato F facciata, B fondo (lungo u), L sinistra, R destra (lungo v)
WIN=[('F',.55,4.65,.7,1.0),('F',3.0,4.25,.95,1.4),('F',5.8,4.25,.95,1.4),('F',8.35,4.25,.95,1.4),('F',6.75,1.35,.9,1.1),('F',.75,1.35,.9,1.1),
 ('B',2.6,4.25,.95,1.4),('B',6.9,4.25,.95,1.4),('B',1.2,2.02,1.1,.62),('B',5.4,2.02,1.1,.62),('B',9.1,2.02,.8,.62),
 ('L',2.2,4.75,.6,.8),('L',4.15,4.25,.7,1.2),('L',6.3,1.6,.9,.9),
 ('R',.95,4.5,.95,1.15),('R',4.15,3.45,.85,1.3),('R',6.4,1.6,.9,.9)]
POR=(2.6,5.4,2.55);POD=(9.27,10.27,2.55)   # portone e porta dell'appartamento (con sopraluce)
def P2(l,a,y,d):   # punto sul lato l: a lungo il lato, d verso l'interno (0 = filo interno del muro)
    return PT(a,y,d) if l=='F' else PT(a,y,D-d) if l=='B' else PT(d,y,a) if l=='L' else PT(W-d,y,a)
def rec(a,y,w,h):return [(a,y),(a+w,y),(a+w,y+h),(a,y+h)]
class Casa(Kit):
    def B(s,m,u0,u1,y0,y1,v0,v1,**k):s.box(m,u0-5.2,u1-5.2,y0,y1,-(v1+T),-(v0+T),**k)
    def L2(s,m,l,a0,a1,y0,y1,d0,d1,**k):
        p,q=P2(l,a0,y0,d0),P2(l,a1,y1,d1);s.box(m,*sorted((p[0],q[0])),y0,y1,*sorted((p[2],q[2])),**k)
    def cyl(s,m,u,v,prof,n=12):p=PT(u,0,v);s.lathe(m,p[0],p[2],prof,n)
    def tb(s,m,pts,r,n=6):s.tube(m,[PT(*p) for p in pts],r,n)
    def cus(s,m,u0,u1,y0,y1,v0,v1,e=.32,n=10,k=6):   # cuscino: scatola con gli spigoli tondi
        c=A(((u0+u1)/2,(y0+y1)/2,(v0+v1)/2));h=A((u1-u0,y1-y0,v1-v0))/2;sg=lambda x,p:np.sign(x)*np.abs(x)**p;G=[]
        for i in range(k+1):
            f=-math.pi/2+math.pi*i/k;R=[]
            for j in range(4*(n//2)+1):
                a=2*math.pi*j/(4*(n//2));R.append(PT(c[0]+h[0]*sg(math.cos(f),e)*sg(math.cos(a),e),c[1]+h[1]*sg(math.sin(f),e),c[2]+h[2]*sg(math.cos(f),e)*sg(math.sin(a),e)))
            G.append(R)
        s.grid(m,G,flip=False,crease=60,size=9)
    def dis(s,f):   # verso del disegno: usato solo per ricordare
        return f
    def pic(s,n,f,a0,a1,y0,y1,d,m='atl',R=None):   # immagine dell'atlante su una parete; f = direzione verso cui guarda (+v, -v, +u, -u, su)
        r=R or ATL[n];e=.0006;x0,y_0,x1,y_1=r[0]+e,r[1]+e,r[2]-e,r[3]-e;uv=((x0,y_1),(x1,y_1),(x1,y_0),(x0,y_0))
        if f=='su':q=[PT(a0,d,y0),PT(a1,d,y0),PT(a1,d,y1),PT(a0,d,y1)];to=PT((a0+a1)/2,99,(y0+y1)/2)
        else:
            g={'+v':lambda a,y:PT(a,y,d),'-v':lambda a,y:PT(a,y,d),'+u':lambda a,y:PT(d,y,a),'-u':lambda a,y:PT(d,y,a)}[f];l,r_=(a1,a0) if f in('+v','-u') else (a0,a1)
            q=[g(l,y0),g(r_,y0),g(r_,y1),g(l,y1)];am=(a0+a1)/2;to={'+v':PT(am,y0,d+50),'-v':PT(am,y0,d-50),'+u':PT(d+50,y0,am),'-u':PT(d-50,y0,am)}[f]
        s.quad(m,*q,uv=uv,to=to)
ATL={}
def atlante(items,S=1024):
    """items: nome -> immagine PIL; scaffali semplici"""
    im=Image.new('RGB',(S,S),(120,110,100));x=y=h=0
    for n,i in sorted(items.items(),key=lambda q:-q[1].size[1]):
        w,k=i.size
        if x+w>S:x=0;y+=h+2;h=0
        assert y+k<=S,(n,y,k);im.paste(i,(x,y));ATL[n]=(x/S,y/S,(x+w)/S,(y+k)/S);x+=w+2;h=max(h,k)
    return im
def wp(im,q=86):return tex.webp(np.asarray(im,np.float32),q)
lin=lambda c:np.where(A(c)/255<=.04045,A(c)/255/12.92,((A(c)/255+.055)/1.055)**2.4)
def sfera(n):
    r=np.sqrt((np.arange(n)+.5)/n);p=np.arange(n)*2.39996;return np.c_[r*np.cos(p),r*np.sin(p),np.sqrt(1-r*r)]
def raggi(R_,no=()):
    V=[];F=[];o=0
    for m,d in R_.items():
        if m in no:continue
        V.append(d['V']);F.append(d['F']+o);o+=len(d['V'])
    return trimesh.Trimesh(np.concatenate(V),np.concatenate(F),process=False).ray
def luce(R_,ray,lamps,inside,n=72,amb=.42,dist=3.4,skyk=1.7):
    Lh=sfera(n)
    for m,d in R_.items():
        v=d['V'];N=d['N'];t=np.where(np.abs(N[:,1:2])<.9,[[0,1,0]],[[1,0,0]]);T_=np.cross(t,N);T_/=np.linalg.norm(T_,axis=1)[:,None]+1e-9;Bt=np.cross(N,T_);E=np.zeros((len(N),3));F=d['F'];ce=v[F].mean(1);sm=np.zeros_like(v);ct=np.zeros(len(v))
        for k in range(3):np.add.at(sm,F[:,k],ce);np.add.at(ct,F[:,k],1)
        g=sm/np.maximum(ct,1)[:,None]-v;gl=np.linalg.norm(g,axis=1)[:,None]+1e-9;o0=v+N*.02+g/gl*np.minimum(gl*.6,.07)   # un po' verso il centro della faccia: gli spigoli non diventano neri
        for a in range(0,len(N),16000):
            s=slice(a,a+16000);dd=(Lh[None,:,0:1]*T_[s][:,None]+Lh[None,:,1:2]*Bt[s][:,None]+Lh[None,:,2:3]*N[s][:,None]).reshape(-1,3);og=np.repeat(o0[s][:,None],n,1).reshape(-1,3)
            loc,ir,_=ray.intersects_location(og,dd,multiple_hits=False);w=np.ones(len(og));hi=np.zeros(len(og),bool);hi[ir]=1;w[ir]=.2+.8*np.clip(np.linalg.norm(loc-og[ir],axis=1)/dist,0,1)**.62
            if inside:c=np.where(hi[:,None],w[:,None]*amb*A((1,.955,.89)),A((.95,1.,1.07))*skyk)
            else:c=np.where(hi[:,None],w[:,None]*.75,1.)*np.ones((1,3))
            E[s]=c.reshape(-1,n,3).mean(1)
        for p,pw,rad in lamps:
            q=A(p)-v;ds=np.linalg.norm(q,axis=1);i=np.flatnonzero(ds<rad)
            if not len(i):continue
            u=q[i]/ds[i][:,None];c=(N[i]*u).sum(1);j=c>0;i=i[j];u=u[j];c=c[j]
            if not len(i):continue
            loc,ir,_=ray.intersects_location(o0[i],u,multiple_hits=False);ok=np.ones(len(i),bool);ok[ir]=np.linalg.norm(loc-o0[i][ir],axis=1)>ds[i][ir]-.16
            i=i[ok];E[i]+=(c[ok]/(ds[i]**2+.9)*(1-(ds[i]/rad)**2)**2)[:,None]*A((1.,.86,.66))*pw
        d['E']=E
def scrivi(path,nodi,MAT,TX,unlit,glow=()):
    """nodi: [(nome, R_)]; MAT chiave -> (immagine|None, colore 0-255); le parti con la stessa immagine si fondono, il colore va nei vertici"""
    im=[k for k in TX if any(MAT.get(m,(m,))[0]==k for _,R_ in nodi for m in R_)];mats=[];idx={};out=[]
    for n,R_ in nodi:
        G={}
        for m,d in R_.items():
            i,c=MAT.get(m,(None,(200,60,200)));e=d['E']
            if unlit:e=np.ones_like(e) if m in glow else np.clip(1-np.exp(-1.75*e),.03,1)
            C=np.clip(e*lin(c),0,1);G.setdefault(i,[]).append((d['V'],d['N'],d['U'],C,d['F']))
        ps=[]
        for i,L in G.items():
            if i not in idx:idx[i]=len(mats);mats.append((i or 'col',im.index(i) if i else None,(1,1,1),dict(doubleSided=False,**({'extensions':dict(KHR_materials_unlit={})} if unlit else {}))))
            o=np.cumsum([0]+[len(q[0]) for q in L]);cat=lambda j:np.concatenate([q[j] for q in L]);F=np.concatenate([q[4]+o[k] for k,q in enumerate(L)])
            ps.append((idx[i],cat(0),None if unlit else cat(1),cat(2) if i else None,(cat(3)*65535).astype(np.uint16),F))
        out.append((n,ps))
    glb(path,out,mats,[TX[k] for k in im]);print(path,round(os.path.getsize(path)/1e6,2),'MB',{n:(sum(len(p[5]) for p in ps),len(ps)) for n,ps in out})
