"""Ponte di Rialto per clickVenice / GTVenice → rialto.glb
Pianta da OpenStreetMap (relazione 2289364): x lungo il ponte da San Polo (−) a San Marco (+), z verso sud-ovest (Riva del Vin), y 0 = fondamenta. Metri veri.
Quote: `alto(x)` = piano della scalinata; ogni rampa 43 gradini. Stessi numeri in app.js (`RIA`). Botteghe, insegne e merci inventate; aspetto dalle 5 foto di Pietro."""
import numpy as np,cv2,json,struct,io,math,glob
from PIL import Image,ImageDraw,ImageFont
rng=np.random.default_rng(7);pi=math.pi;QUI=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'
YT,YL,X0,X1,NG=7.8,1.6,3.8,25.0,43            # cima, pianerottoli, inizio e fine rampa, gradini
W,LB=11.4,23.8;ZA,ZB=3.2,8.1                  # mezza larghezza, mezza lunghezza, fila di botteghe
def alto(x):
    a=abs(x);return YT if a<=X0 else YL if a>=X1 else YT-(YT-YL)*(a-X0)/(X1-X0)
# ---------- texture ----------
def fnt(n,s=1):
    k='LiberationSerif-Bold.ttf' if s else 'LiberationSans-Bold.ttf';p=[f for f in glob.glob('/usr/share/fonts/**/*.ttf',recursive=True) if k in f] or glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True);return ImageFont.truetype(p[0],n)
def rum(h,w,s,seed):
    r=np.random.default_rng(seed).normal(size=(h//s+3,w//s+3)).astype(np.float32);r=np.pad(r[:-1,:-1],((0,1),(0,1)),mode='wrap');return cv2.resize(r,(w+2*s,h+2*s),interpolation=cv2.INTER_CUBIC)[s:s+h,s:s+w]
def pietra():   # pietra d'Istria a conci: 2,56 m
    N=512;im=np.ones((N,N,3),np.float32)*[.955,.945,.915];g=np.random.default_rng(3)
    for r in range(8):
        y=r*64;x=int(g.integers(0,90));xs=[]
        while x<N+90:xs.append(x);x+=int(g.integers(84,170))
        for a,b in zip(xs,xs[1:]+[xs[0]+N]):
            t=1+g.normal()*.035;c=np.array([.955,.945,.915])*t*[1,1+g.normal()*.006,1+g.normal()*.014]
            q=np.arange(a,b)%N;im[y:y+64,q]=c;im[y:y+64,q[:2]]*=.70;im[y:y+64,q[2:4]]*=1.05
        im[y:y+2]*=.68;im[y+2:y+4]*=1.05
    n=rum(N,N,64,1)*.022+rum(N,N,16,2)*.014+rum(N,N,3,4)*.014;im*=(1+n)[...,None]
    s=np.clip(cv2.blur(rum(N,N,24,9),(3,121))-.35,0,1);im*=(1-.16*s)[...,None];return im
def liscia():   # pietra liscia per cornici e balaustri
    N=256;n=rum(N,N,32,11)*.03+rum(N,N,8,12)*.018+rum(N,N,2,13)*.016;return np.ones((N,N,3),np.float32)*[.965,.955,.925]*(1+n)[...,None]
def trachite():  # lastre grigie: 2,56 m
    N=512;im=np.zeros((N,N,3),np.float32);g=np.random.default_rng(5)
    for r in range(4):
        y=r*128;x=int(g.integers(0,120));xs=[]
        while x<N+100:xs.append(x);x+=int(g.integers(150,260))
        for a,b in zip(xs,xs[1:]+[xs[0]+N]):
            q=np.arange(a,b)%N;im[y:y+128,q]=np.array([.41,.415,.425])*(1+g.normal()*.07);im[y:y+128,q[:2]]*=.6
        im[y:y+2]*=.6
    n=rum(N,N,48,21)*.05+rum(N,N,4,22)*.035;L=np.zeros((N,N),np.float32)
    for _ in range(900):x,y=g.integers(0,N,2);cv2.line(L,(int(x),int(y)),(int(x+g.integers(4,16)),int(y+g.integers(-3,3))),float(g.uniform(-.09,.09)),1)
    return im*(1+n+L)[...,None]
def piombo():
    N=256;im=np.ones((N,N,3),np.float32)*[.56,.60,.62]*(1+rum(N,N,40,31)*.05+rum(N,N,6,32)*.03)[...,None]
    for x in range(0,N,64):im[:,x:x+3]*=.62;im[:,x+3:x+8]*=1.18
    im[126:128]*=.8;return im
A=1024;AT=Image.new('RGB',(A,A),(200,195,185));D=ImageDraw.Draw(AT);UV={}
def cella(n,x,y,w,h):UV[n]=((x+1)/A,(y+1)/A,(x+w-1)/A,(y+h-1)/A);return x,y,w,h
def persiana(n,x,y,c,f=False):   # portone di doghe con la lunetta a gelosie (240×360)
    x,y,w,h=cella(n,x,y,192,288);c=np.array(c);k=lambda t:tuple(int(v) for v in np.clip(c*t,0,255));D.rectangle([x,y,x+w,y+h],fill=k(1));L=96
    for i in range(16):t=1+rng.normal()*.07;D.rectangle([x+i*12,y+L,x+i*12+11,y+h],fill=k(t));D.line([x+i*12,y+L,x+i*12,y+h],fill=k(.55),width=2)
    D.rectangle([x,y+L-7,x+w,y+L+7],fill=k(1.18));D.line([x,y+L+8,x+w,y+L+8],fill=k(.5),width=2)
    for i in range(4):
        a=x+4+i*47
        for q in range(y+4,y+L-10,7):D.rectangle([a,q,a+41,q+3],fill=k(.62));D.line([a,q+4,a+41,q+4],fill=k(1.2))
        D.rectangle([a-5,y,a-1,y+L],fill=k(1.12))
    if f:D.rectangle([x+70,y+140,x+122,y+215],fill=k(.45),outline=k(1.3),width=4)
persiana('p1',0,0,(66,104,124),True);persiana('p2',192,0,(58,92,112));persiana('p3',384,0,(74,98,104),True)
def lunetta(n,x,y):   # gelosie verdi con la ringhierina
    x,y,w,h=cella(n,x,y,192,96);D.rectangle([x,y,x+w,y+h],fill=(38,56,46))
    for i in range(4):
        a=x+4+i*47
        for q in range(y+4,y+h,7):D.rectangle([a,q,a+41,q+3],fill=(30,44,37));D.line([a,q+4,a+41,q+4],fill=(74,98,82))
        D.rectangle([a-5,y,a-1,y+h],fill=(60,84,70))
    for i in range(-2,24):D.line([x+i*10,y+h,x+i*10+22,y+h-30],fill=(22,24,24),width=2);D.line([x+i*10+22,y+h,x+i*10,y+h-30],fill=(22,24,24),width=2)
    D.line([x,y+h-31,x+w,y+h-31],fill=(20,22,22),width=3)
lunetta('lun',576,0)
def legno(n,x,y,c):
    x,y,w,h=cella(n,x,y,96,96)
    for i in range(96):t=1+.12*math.sin(i*.7+rng.random())+rng.normal()*.05;D.line([x,y+i,x+w,y+i],fill=tuple(int(v*t) for v in c))
legno('legno',768,0,(92,58,36));legno('ferro',864,0,(42,44,46))
def tenda(n,x,y,c1,c2):
    x,y,w,h=cella(n,x,y,192,96)
    for i in range(12):D.rectangle([x+i*16,y,x+i*16+15,y+h],fill=c1 if i%2 else c2)
tenda('t1',576,96,(226,216,192),(214,203,178));tenda('t2',576,192,(38,92,70),(222,214,194));tenda('t3',768,96,(126,40,40),(222,212,192));tenda('t4',768,192,(206,196,172),(200,190,166))
def insegna(n,x,y,t,bg,fg):
    x,y,w,h=cella(n,x,y,256,40);D.rectangle([x,y,x+w,y+h],fill=bg);D.rectangle([x+3,y+3,x+w-3,y+h-3],outline=fg,width=1);f=fnt(22);D.text((x+w/2,y+h/2),t,font=f,fill=fg,anchor='mm')
INS=['VETRI DI MURANO','MASCHERE','OREFICERIA','PELLETTERIA','MERLETTI','SOUVENIR','GIOIELLI','CARTA E PENNE']
for i,t in enumerate(INS):insegna('i%d'%i,(i%4)*256,288+(i//4)*40,t,[(38,70,62),(110,30,32),(120,66,34),(66,40,26),(228,222,206),(28,46,84),(34,34,36),(150,112,58)][i],(238,220,170) if i!=4 else (70,52,40))
# vetrine 256×256: fondo illuminato, ripiani e merce
def vetrina(n,x,y,k):
    x,y,w,h=cella(n,x,y,256,256);g=np.random.default_rng(40+k)
    for i in range(h):t=1-.45*i/h;D.line([x,y+i,x+w,y+i],fill=(int(236*t),int(202*t),int(150*t)))
    P=[[(20,120,200),(40,170,160),(210,40,50),(240,190,60),(120,60,170)],[(240,230,210),(200,160,60),(180,30,50),(30,30,40),(60,90,170)],[(250,215,110),(240,235,225),(220,180,80),(200,60,70),(90,160,200)],[(120,66,34),(170,96,48),(60,36,26),(150,30,34),(200,150,90)],[(245,242,234),(235,228,214),(222,212,196),(200,70,80),(250,250,246)],[(200,40,44),(30,90,170),(240,200,60),(40,140,90),(240,240,240)]][k]
    rows=6;R=(h-16)//rows
    for r in range(rows):
        yb=y+12+(r+1)*R-4;xx=x+6
        while xx<x+w-10:
            c=P[int(g.integers(5))];s=int(g.integers(6,15));hh=int(g.integers(12,R-6));cc=tuple(int(min(255,v*g.uniform(.65,.95))) for v in c);hi=tuple(min(255,v+60) for v in cc)
            if k==0:D.ellipse([xx,yb-hh*.75,xx+s,yb],fill=cc);D.rectangle([xx+s//2-1,yb-hh,xx+s//2+1,yb-hh*.6],fill=cc);D.line([xx+3,yb-hh*.6,xx+3,yb-hh*.3],fill=hi)
            elif k==1:s=16;D.pieslice([xx,yb-20,xx+16,yb+6],180,360,fill=cc);D.ellipse([xx+3,yb-11,xx+7,yb-8],fill=(24,20,18));D.ellipse([xx+9,yb-11,xx+13,yb-8],fill=(24,20,18));D.arc([xx,yb-20,xx+16,yb+6],180,360,fill=(196,156,70));D.line([xx+8,yb-20,xx+5,yb-27],fill=hi,width=2)
            elif k==2:s=12;D.rectangle([xx,yb-15,xx+12,yb],fill=(36,32,48));D.arc([xx+2,yb-14,xx+10,yb-4],0,180,fill=cc);D.point((xx+6,yb-4),fill=(255,255,240))
            elif k==3:D.rectangle([xx,yb-hh*.65,xx+s,yb],fill=cc);D.arc([xx+1,yb-hh*.65-5,xx+s-1,yb-hh*.65+5],180,360,fill=cc);D.line([xx,yb-hh*.4,xx+s,yb-hh*.4],fill=tuple(v//2 for v in cc))
            elif k==4:D.rectangle([xx,yb-hh,xx+s,yb],fill=cc);[D.point((xx+int(g.integers(0,s)),yb-int(g.integers(0,hh))),fill=(150,140,126)) for _ in range(16)]
            else:D.rectangle([xx,yb-hh,xx+s,yb],fill=cc);D.line([xx+1,yb-hh+3,xx+s-1,yb-hh+3],fill=hi)
            xx+=s+int(g.integers(1,4))
        D.rectangle([x,yb,x+w,yb+2],fill=(96,68,44));D.line([x,yb+3,x+w,yb+3],fill=(46,32,22))
    ov=Image.new('L',(w,h),0);dv=ImageDraw.Draw(ov);dv.polygon([(w*.1,0),(w*.42,0),(w*.12,h),(-w*.2,h)],fill=34);dv.polygon([(w*.75,0),(w*.85,0),(w*.55,h),(w*.45,h)],fill=26);AT.paste((196,214,226),(x,y),ov)
    sc_=Image.new('L',(w,h),44);AT.paste((28,20,14),(x,y),sc_)
    for i in range(3):D.ellipse([x+40+i*84,y+1,x+52+i*84,y+9],fill=(255,250,225))
    D.rectangle([x,y,x+w,y+h],outline=(52,38,28),width=5);D.line([x+w*2//3,y,x+w*2//3,y+h],fill=(52,38,28),width=5)
for k in range(6):vetrina('v%d'%k,(k%4)*256,384+(k//4)*256,k)
x,y,w,h=cella('buio',512,640,64,64);D.rectangle([x,y,x+w,y+h],fill=(26,26,28))
x,y,w,h=cella('luce',576,640,64,64);D.rectangle([x,y,x+w,y+h],fill=(255,236,190))
x,y,w,h=cella('verde',640,640,64,64);D.rectangle([x,y,x+w,y+h],fill=(38,66,54))
arr=np.array(AT);arr=np.clip(arr*(1+rng.normal(size=arr.shape[:2])*.02)[...,None],0,255).astype(np.uint8)
AT=Image.fromarray(arr)
# ---------- geometria: nodo → materiale → [P,N,UV] ----------
B={}
def tri(nd,m,p,uv=None,n=None):
    p=np.asarray(p,float);nn=np.cross(p[1]-p[0],p[2]-p[0]);l=np.linalg.norm(nn)
    if l<1e-9:return
    nn=nn/l
    if n is not None and nn@np.asarray(n)<0:p=p[::-1];uv=uv[::-1] if uv is not None else None;nn=-nn
    if uv is None:
        k=np.argmax(abs(nn)*[1,1.0001,1]);s=2.56 if m in('pietra','trachite') else 2.0
        uv=[(q[2]/s,-q[1]/s) if k==0 else (q[0]/s,-q[1]/s) if k==2 else (q[0]/s,q[2]/s) for q in p]
        if m=='trachite':uv=[(q[2]/s,q[0]/s) for q in p]
    B.setdefault(nd,{}).setdefault(m,[]).append((p,np.array([nn]*3),np.array(uv,float)))
def quad(nd,m,a,b,c,d,n=None,uv=None):
    if uv is not None:tri(nd,m,[a,b,c],[uv[0],uv[1],uv[2]],n);tri(nd,m,[a,c,d],[uv[0],uv[2],uv[3]],n)
    else:tri(nd,m,[a,b,c],None,n);tri(nd,m,[a,c,d],None,n)
def cell(k,u0=0,v0=0,u1=1,v1=1):a,b,c,d=UV[k];f=lambda u,v:(a+(c-a)*u,b+(d-b)*v);return [f(u0,v1),f(u1,v1),f(u1,v0),f(u0,v0)]
class F:   # riferimento: s lungo la parete, y su, n verso fuori
    def __init__(s,o,ds,dn):s.o=np.array(o,float);s.s=np.array(ds,float);s.n=np.array(dn,float)
    def __call__(s,a,y,d=0):return s.o+s.s*a+s.n*d+[0,y,0]
def box(nd,m,f,a0,a1,y0,y1,d0,d1,yb=None,facce='abudfr'):
    """scatola nel riferimento f; yb=(y0,y1) al capo a1 se in pendenza"""
    q0,q1=(y0,y1) if yb is None else yb
    v=lambda i,j,k:f([a0,a1][i],([y0,q0],[y1,q1])[j][i],[d0,d1][k])
    S,N,U=f.s,f.n,np.array([0,1.,0])
    if 'f' in facce:quad(nd,m,v(0,0,1),v(1,0,1),v(1,1,1),v(0,1,1),N)
    if 'r' in facce:quad(nd,m,v(0,0,0),v(1,0,0),v(1,1,0),v(0,1,0),-N)
    if 'u' in facce:quad(nd,m,v(0,1,0),v(1,1,0),v(1,1,1),v(0,1,1),U)
    if 'd' in facce:quad(nd,m,v(0,0,0),v(1,0,0),v(1,0,1),v(0,0,1),-U)
    if 'a' in facce:quad(nd,m,v(0,0,0),v(0,0,1),v(0,1,1),v(0,1,0),-S)
    if 'b' in facce:quad(nd,m,v(1,0,0),v(1,0,1),v(1,1,1),v(1,1,0),S)
E3=F([0,0,0],[1,0,0],[0,0,1])
def giro(nd,m,c,prof,n=8,sy=1.):   # solido di rotazione liscio
    P=[[np.array([c[0]+r*math.sin(2*pi*i/n),c[1]+y*sy,c[2]+r*math.cos(2*pi*i/n)]) for i in range(n)] for r,y in prof]
    for j in range(len(P)-1):
        r0,y0=prof[j];r1,y1=prof[j+1];sl=(r0-r1)/max(abs(y1-y0),1e-3)
        for i in range(n):
            k=(i+1)%n;q=[P[j][i],P[j][k],P[j+1][k],P[j+1][i]];ns=[]
            for a in(i,k,k,i):v=np.array([math.sin(2*pi*a/n),max(-2,min(2,sl)),math.cos(2*pi*a/n)]);ns.append(v/np.linalg.norm(v))
            uv=[(i/n,y0),((i+1)/n,y0),((i+1)/n,y1),(i/n,y1)]
            for t in((0,1,2),(0,2,3)):B.setdefault(nd,{}).setdefault(m,[]).append((np.array([q[z] for z in t]),np.array([ns[z] for z in t]),np.array([uv[z] for z in t],float)))
def ell(nd,m,c,r,n=8,h=6):   # ellissoide
    prof=[(math.sin(pi*i/h),-math.cos(pi*i/h)) for i in range(h+1)]
    P=[[np.array([c[0]+r[0]*a*math.sin(2*pi*i/n),c[1]+r[1]*b,c[2]+r[2]*a*math.cos(2*pi*i/n)]) for i in range(n)] for a,b in prof]
    for j in range(h):
        for i in range(n):
            k=(i+1)%n;q=[P[j][i],P[j][k],P[j+1][k],P[j+1][i]];ns=[(lambda v:v/np.linalg.norm(v))((p-np.array(c))/np.array(r)**2) for p in q]
            for t in((0,1,2),(0,2,3)):
                if np.linalg.norm(np.cross(q[t[1]]-q[t[0]],q[t[2]]-q[t[0]]))>1e-9:B.setdefault(nd,{}).setdefault(m,[]).append((np.array([q[z] for z in t]),np.array([ns[z] for z in t]),np.array([(p[0]/2,-p[1]/2) for p in [q[z] for z in t]])))
def parete_arco(nd,f,s0,s1,yb,yt,sc,r,y0,yi,sp,riemp,n=14,m='pietra',anello=.2,rie=.06):
    """parete tra s0 e s1 (yb, yt funzioni di s) con apertura ad arco (centro sc, raggio r, soglia y0, imposta yi), mazzette profonde sp e riempimento"""
    arc=[(sc-r*math.cos(pi*i/n),yi+r*math.sin(pi*i/n)) for i in range(n+1)]
    for a,b in((s0,sc-r),(sc+r,s1)):
        k=max(1,int((b-a)/1.2+.5))
        for i in range(k):
            p,q=a+(b-a)*i/k,a+(b-a)*(i+1)/k;h0,h1=max(yb(p),-9),max(yb(q),-9);z=[0,.33,.66,1]
            for u,v in zip(z,z[1:]):quad(nd,m,f(p,h0+(yt(p)-h0)*u),f(q,h1+(yt(q)-h1)*u),f(q,h1+(yt(q)-h1)*v),f(p,h0+(yt(p)-h0)*v),f.n)
    for (a,ya),(b,yb_) in zip(arc,arc[1:]):quad(nd,m,f(a,ya),f(b,yb_),f(b,yt(b)),f(a,yt(a)),f.n)
    bb=min(yb(sc-r),yb(sc+r))
    if y0>bb:quad(nd,m,f(sc-r,bb),f(sc+r,bb),f(sc+r,y0),f(sc-r,y0),f.n)
    C=np.array(f(sc,yi))
    for s in(-1,1):quad(nd,m,f(sc+s*r,y0),f(sc+s*r,y0,-sp),f(sc+s*r,yi,-sp),f(sc+s*r,yi),-s*f.s)
    for (a,ya),(b,yb_) in zip(arc,arc[1:]):mid=np.array(f((a+b)/2,(ya+yb_)/2));quad(nd,m,f(a,ya),f(b,yb_),f(b,yb_,-sp),f(a,ya,-sp),C-mid)
    if sp<3:quad(nd,'liscia',f(sc-r,y0),f(sc+r,y0),f(sc+r,y0,-sp),f(sc-r,y0,-sp),[0,1,0])
    if riemp:   # un'immagine sola su tutta l'apertura
        k=riemp;H=yi+r-y0;uv=lambda s,y:(lambda a,b,c,d:(a+(c-a)*((s-sc)/(2*r)+.5),d+(b-d)*((y-y0)/H)))(*UV[k]);d=-sp
        quad(nd,'atl',f(sc-r,y0,d),f(sc+r,y0,d),f(sc+r,yi,d),f(sc-r,yi,d),f.n,[uv(sc-r,y0),uv(sc+r,y0),uv(sc+r,yi),uv(sc-r,yi)])
        for (a,ya),(b,yb_) in zip(arc,arc[1:]):tri(nd,'atl',[f(sc,yi,d),f(a,ya,d),f(b,yb_,d)],[uv(sc,yi),uv(a,ya),uv(b,yb_)],f.n)
    if anello:   # ghiera in rilievo e chiave
        R=r+anello
        for i in range(n):
            t0,t1=pi*i/n,pi*(i+1)/n;g=lambda q,t,d:f(sc-q*math.cos(t),yi+q*math.sin(t),d)
            quad(nd,'liscia',g(r-.01,t0,rie),g(r-.01,t1,rie),g(R,t1,rie),g(R,t0,rie),f.n);v=np.array(g(R,(t0+t1)/2,0))-C
            quad(nd,'liscia',g(R,t0,0),g(R,t1,0),g(R,t1,rie),g(R,t0,rie),v);quad(nd,'liscia',g(r-.01,t0,0),g(r-.01,t1,0),g(r-.01,t1,rie),g(r-.01,t0,rie),-v)
        box(nd,'liscia',f,sc-.11,sc+.11,yi+r-.03,yi+R+.1,0,rie+.07,facce='abdf')
# ---------- 1) corpo del ponte: grande arco, timpani, volta, spalle ----------
RA=14.4;YI=-.35;YC=6.65;RR=(RA**2+(YC-YI)**2)/(2*(YC-YI));CY=YC-RR;TH=math.asin(RA/RR);NA=44
ar=[(RR*math.sin(-TH+2*TH*i/NA),CY+RR*math.cos(-TH+2*TH*i/NA)) for i in range(NA+1)];sot=lambda x:CY+math.sqrt(RR*RR-x*x) if abs(x)<RA else -1.8
bordo=lambda x:alto(x)-.02
for s in(-1,1):
    f=F([0,0,s*W],[1,0,0],[0,0,s])
    for (a,ya),(b,yb_) in zip(ar,ar[1:]):
        k=max(1,int((bordo((a+b)/2)-ya)/1.3))
        for i in range(k):quad('base','pietra',f(a,ya+(bordo(a)-ya)*i/k),f(b,yb_+(bordo(b)-yb_)*i/k),f(b,yb_+(bordo(b)-yb_)*(i+1)/k),f(a,ya+(bordo(a)-ya)*(i+1)/k),f.n)
        # ghiera di conci dell'arco, due fasce
        for q0,q1,d in((0,.42,.10),(.42,.78,.17)):
            g=lambda p,q,dd:f(p[0]+(p[0]/RR)*q,p[1]+(p[1]-CY)/RR*q,dd);p,qq=(a,ya),(b,yb_)
            quad('base','liscia',g(p,q0,d),g(qq,q0,d),g(qq,q1,d),g(p,q1,d),f.n);quad('base','liscia',g(p,q1,0),g(qq,q1,0),g(qq,q1,d),g(p,q1,d),[p[0],ya-CY,0]);quad('base','liscia',g(p,q0,0),g(qq,q0,0),g(qq,q0,d),g(p,q0,d),[-p[0],CY-ya,0])
    for q in(-1,1):
        n=6
        for i in range(n):
            a,b=RA+(27-RA)*i/n,RA+(27-RA)*(i+1)/n
            for u,v in((-1.8,-.4),(-.4,.6),(.6,None)):
                quad('base','pietra',f(q*a,u),f(q*b,u),f(q*b,v if v is not None else bordo(b)),f(q*a,v if v is not None else bordo(a)),f.n)
        box('base','liscia',f,*sorted((q*(RA+.8),q*27)),-1.8,-.25,0,.22,facce='abuf')
    # rilievi nei timpani: angelo e Madonna (Annunciazione) entro una specchiatura, colomba in chiave
    if 1:
        for q in(-1,1):
            c=q*13.3;y=1.55+.0;box('base','liscia',f,c-.5,c+.5,y-.38,y-.24,0,.24,facce='abudf')
            for (dx,dy,r) in((0,.45,(.36,.6,.16)),(q*-.05,1.15,(.25,.42,.17)),(q*-.12,1.66,(.13,.16,.13)),(q*-.42,1.15,(.30,.10,.10)),(q*.34,1.3,(.20,.42,.07))):ell('base','liscia',f(c+dx,y-.1+dy,.12),r,9,6)
    # cornicione che segue la salita, con le mensoline
    def seg(xa,xb):
        k=max(1,round((xb-xa)/2.2));return [(xa+(xb-xa)*i/k,xa+(xb-xa)*(i+1)/k) for i in range(k)]
    for xa,xb in seg(-27,-25)+seg(-25,-3.8)+seg(-3.8,3.8)+seg(3.8,25)+seg(25,27):
        ya,yb_=alto(xa),alto(xb);box('base','liscia',f,xa,xb,ya-.42,ya-.30,0,.10,(yb_-.42,yb_-.30),'udf');box('base','liscia',f,xa,xb,ya-.14,ya+.02,-.1,.42,(yb_-.14,yb_+.02),'udf');box('base','liscia',f,xa,xb,ya+.02,ya+.12,-.1,.34,(yb_+.02,yb_+.12),'uf')
    for x in np.arange(-26.6,26.7,.56):y=alto(x);box('det','liscia',f,x-.10,x+.10,y-.33,y-.13,0,.34,facce='abdf')
for (a,ya),(b,yb_) in zip(ar,ar[1:]):   # volta
    for i in range(10):z0,z1=-W+2*W*i/10,-W+2*W*(i+1)/10;quad('base','pietra',[a,ya,z0],[b,yb_,z0],[b,yb_,z1],[a,ya,z1],[-a,CY-ya,0])
for q in(-1,1):
    for i in range(10):z0,z1=-W+2*W*i/10,-W+2*W*(i+1)/10;quad('base','pietra',[q*RA,-1.8,z0],[q*RA,-1.8,z1],[q*RA,YI,z1],[q*RA,YI,z0],[-q,0,0])
# ---------- 2) gradini: tre rampe (centro e due laterali), tozzetto di pietra bianca sul bordo ----------
DX=(X1-X0)/NG;DY=(YT-YL)/NG;corsie=((-ZA+.02,ZA-.02),(-W+.05,-ZB-.02),(ZB+.02,W-.05))
def gradino(xa,xb,y,z0,z1,q,h,asse='x'):
    """pedata da xa (lato alto) a xb (bordo che scende); q = verso della discesa"""
    k=max(1,round((z1-z0)/2.2));b=.13
    for i in range(k):
        a,c=z0+(z1-z0)*i/k,z0+(z1-z0)*(i+1)/k;P=(lambda x,yy,z:[x,yy,z]) if asse=='x' else (lambda x,yy,z:[z,yy,x]);U=[0,1,0];n=[q,0,0] if asse=='x' else [0,0,q]
        uvt=[(a/2.56,xa/2.56),(a/2.56,(xb-q*b)/2.56),(c/2.56,(xb-q*b)/2.56),(c/2.56,xa/2.56)]
        quad('base','trachite',P(xa,y,a),P(xb-q*b,y,a),P(xb-q*b,y,c),P(xa,y,c),U,uvt);quad('base','liscia',P(xb-q*b,y,a),P(xb,y,a),P(xb,y,c),P(xb-q*b,y,c),U)
        if h>0:quad('base','liscia',P(xb,y-h,a),P(xb,y-h,c),P(xb,y,c),P(xb,y,a),n)
for q in(-1,1):
    for z0,z1 in corsie:
        for i in range(NG):
            y=YT-DY*(i+1);xa,xb=q*(X0+DX*i),q*(X0+DX*(i+1));gradino(xa-(0 if i else 0),xb,y,z0,z1,q,DY if i<NG-1 else 0)
def piano(x0,x1,z0,z1,y,m='trachite',st=2.4):
    nx,nz=max(1,round((x1-x0)/st)),max(1,round((z1-z0)/st))
    for i in range(nx):
        for j in range(nz):a,b,c,d=x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx,z0+(z1-z0)*j/nz,z0+(z1-z0)*(j+1)/nz;quad('base',m,[a,y,c],[b,y,c],[b,y,d],[a,y,d],[0,1,0])
piano(-X0,X0,-W+.05,W-.05,YT)
for q in(-1,1):
    f=F([q*X0,0,0],[0,0,1],[q,0,0])
    for z0,z1 in corsie:quad('base','liscia',f(z0,YT-DY),f(z1,YT-DY),f(z1,YT),f(z0,YT),f.n);box('base','liscia',f,z0,z1,YT-.02,YT+.004,-.13,0,facce='uf')
# pianerottoli e scale verso le rive (posizioni da OSM)
NL=10;HL=YL/NL
piano(25,27,-W+.05,W-.05,YL);piano(-27,-25,-W+.05,W-.05,YL)
def scala(x0,x1,z0,z1,asse,q,run):   # scende dal bordo del pianerottolo, chiusa di lato
    for i in range(NL-1):
        y=YL-HL*(i+1)
        if asse=='x':a=(x1 if q>0 else x0)+q*run*i;gradino(a,a+q*run,y,z0,z1,q,HL)
        else:a=(z1 if q>0 else z0)+q*run*i;gradino(a,a+q*run,y,x0,x1,q,HL,'z')
        for s in((z0,-1),(z1,1)) if asse=='x' else ((x0,-1),(x1,1)):
            if asse=='x':quad('base','pietra',[a,-.1,s[0]],[a+q*run,-.1,s[0]],[a+q*run,y,s[0]],[a,y,s[0]],[0,0,s[1]])
            else:quad('base','pietra',[s[0],-.1,a],[s[0],-.1,a+q*run],[s[0],y,a+q*run],[s[0],y,a],[s[1],0,0])
    e=(x1 if q>0 else x0) if asse=='x' else (z1 if q>0 else z0)
    if asse=='x':quad('base','liscia',[e,YL-HL,z0],[e,YL-HL,z1],[e,YL,z1],[e,YL,z0],[q,0,0])
    else:quad('base','liscia',[x0,YL-HL,e],[x1,YL-HL,e],[x1,YL,e],[x0,YL,e],[0,0,q])
SC=[(25,27,-2.9,3.2,'x',1,.6),(-27,-25,-7.8,2.2,'x',-1,.6),(23.5,26.8,-W,-W+.05,'z',-1,.44),(23.8,27,W-.05,W,'z',1,.44),(-26.8,-23.5,W-.05,W,'z',1,.47)]
for a in SC:scala(*a)
for q in(-1,1):   # fianco dei pianerottoli verso le case
    f=F([q*27,0,0],[0,0,1],[q,0,0]);k=12
    for i in range(k):a,b_=-W+2*W*i/k,-W+2*W*(i+1)/k;quad('base','pietra',f(a,-.1),f(b_,-.1),f(b_,YL),f(a,YL),f.n)
# ---------- 3) balaustre ----------
BAL=[(.052,0),(.052,.05),(.030,.08),(.036,.14),(.070,.25),(.076,.33),(.058,.44),(.034,.56),(.030,.62),(.048,.645),(.048,.70)]
def balaustra(f,xa,xb,ya,yb_,pil=(1,1)):
    L=xb-xa;Y=lambda x:ya+(yb_-ya)*(x-xa)/L;b=lambda nd,m,x0,x1,h0,h1,d0,d1,fc='abudfr':box(nd,m,f,x0,x1,Y(x0)+h0,Y(x0)+h1,d0,d1,(Y(x1)+h0,Y(x1)+h1),fc)
    b('base','liscia',xa,xb,0,.14,-.15,.15,'ufr');b('base','liscia',xa,xb,.86,.92,-.13,.13,'dfr');b('base','liscia',xa,xb,.92,1.06,-.19,.19,'udfr')
    for e,x in zip(pil,(xa,xb)):
        if e:y=Y(x);box('base','liscia',f,x-.17,x+.17,y-.05,y+1.0,-.18,.18);box('base','liscia',f,x-.21,x+.21,y+.98,y+1.12,-.23,.23)
    n=max(2,round((L-.34)/.27))
    for i in range(n):
        x=xa+.17+(L-.34)*(i+.5)/n;p=f(x,Y(x)+.13);giro('det','liscia',p,BAL,6,1.05)
        box('lon','liscia',f,x-.06,x+.06,Y(x)+.13,Y(x)+.87,-.055,.055,facce='abfr')
def lungo(f,xs):
    for i,(a,b) in enumerate(zip(xs,xs[1:])):balaustra(f,a,b,alto(a)+.1,alto(b)+.1,(1,i==len(xs)-2))
xp=[X0+(X1-X0)*i/7 for i in range(8)]
fN,fS=F([0,0,-W+.22],[1,0,0],[0,0,-1]),F([0,0,W-.22],[1,0,0],[0,0,1])
giu=lambda i:-xp[i]
tutti=[-xp[i] for i in range(7,-1,-1)]+[-0.0]+xp
lungo(fN,[-26.8]+[x for x in tutti if x>-24.9 and x<24]);lungo(fN,[-26.8,-24.9]) if 0 else None
lungo(fS,[x for x in tutti if -23.2<x<23.5])
balaustra(F([-26.85,0,0],[0,0,1],[-1,0,0]),-W+.22,-8.0,YL+.0,YL)
balaustra(F([-26.85,0,0],[0,0,1],[-1,0,0]),2.4,W-.2,YL,YL);balaustra(F([26.85,0,0],[0,0,1],[1,0,0]),3.4,W-.2,YL,YL);balaustra(F([26.85,0,0],[0,0,1],[1,0,0]),-W+.2,-3.1,YL,YL)
def ringhiera(p,q):   # muretto inclinato di fianco alle scale
    p,q=np.array(p,float),np.array(q,float);d=q-p;L=math.hypot(d[0],d[2]);s=np.array([d[0]/L,0,d[2]/L]);f=F([p[0],0,p[2]],s,[-s[2],0,s[0]]);box('base','pietra',f,0,L,-.1,p[1]+.8,-.14,.14,(-.1,q[1]+.8));box('base','liscia',f,-.06,L+.06,p[1]+.8,p[1]+.94,-.2,.2,(q[1]+.8,q[1]+.94))
for a in((26.8,YL,-3.05,32.3,.1,-3.05),(26.8,YL,3.35,32.3,.1,3.35),(-26.8,YL,2.35,-32.3,.1,2.35),(-26.8,YL,-7.95,-32.3,.1,-7.95),(23.4,YL,-W,23.4,.1,-15.4),(26.9,YL,-W,26.9,.1,-15.4),(23.7,YL,W,23.7,.1,15.4),(27.1,YL,W,27.1,.1,15.4),(-26.9,YL,W,-26.9,.1,15.7),(-23.4,YL,W,-23.4,.1,15.7)):ringhiera(a[:3],a[3:])
# ---------- 4) botteghe: 6 arcate per ala, due file ----------
BW=(LB-X0)/6;H=4.55;cor=lambda x:alto(x)+H;INT=[];k_=0
def tendina(f,sc,y,k,n):
    w=1.32;q=n
    a,b,c,d=f(sc-w,y,.05),f(sc+w,y,.05),f(sc+w,y-.42,1.05),f(sc-w,y-.42,1.05);quad('det','atl',d,c,b,a,[0,1,0],cell(k));quad('det','atl',[p-np.array([0,.012,0]) for p in (d,)][0],c-[0,.012,0],b-[0,.012,0],a-[0,.012,0],[0,-1,0],cell(k))
    m=11
    for i in range(m):
        u0,u1=i/m,(i+1)/m;p0,p1=d+(c-d)*u0,d+(c-d)*u1;mm=(p0+p1)/2-[0,.24,0];uv=cell(k,u0,0,u1,1);quad('det','atl',p0-[0,.16,0],p1-[0,.16,0],p1,p0,f.n,uv);tri('det','atl',[p0-[0,.16,0],mm,p1-[0,.16,0]],[uv[0],uv[1],uv[2]],f.n)
    for s in(-1,1):
        p,r=f(sc+s*(w-.06),y-.95,.03),f(sc+s*(w-.06),y-.43,1.03);g=np.array([0,.02,0]);quad('det','atl',p-g,r-g,r+g,p+g,f.s,cell('ferro'))
for q in(-1,1):
    for s in(-1,1):
        for lato in(0,1):   # 0 = verso il centro, 1 = verso le rampe laterali
            z=s*(ZB if lato else ZA);nz=s if lato else -s;f=F([0,0,z],[q,0,0],[0,0,nz])
            for i in range(6):
                s0,s1=X0+BW*i,X0+BW*(i+1);sc=(s0+s1)/2;y0=alto(sc)+.12;r=1.2;yi=y0+2.3;k_+=1
                if lato:ri=('p1','p2','p3')[(k_*7+i)%3];parete_arco('base',f,s0,s1,lambda x:alto(x)-.3,cor,sc,r,y0,yi,.28,ri)
                else:
                    v=(i*5+(q+1)//2*2+(s+1)//2*3+1)%6;parete_arco('base',f,s0,s1,lambda x:alto(x)-.3,cor,sc,r,y0,yi,.42,None)
                    d=-.34;quad('base','vetrina',f(sc-r,y0+.02,d),f(sc+r,y0+.02,d),f(sc+r,yi-.1,d),f(sc-r,yi-.1,d),f.n,cell('v%d'%v))
                    # lunetta sopra l'architrave, insegna, tenda
                    U=UV['lun'];uv=lambda a,y:(U[0]+(U[2]-U[0])*((a-sc)/(2*r)+.5),U[3]+(U[1]-U[3])*((y-yi)/r));n=14;A_=[(sc-r*math.cos(pi*j/n),yi+r*math.sin(pi*j/n)) for j in range(n+1)]
                    for (a,ya),(b,yb_) in zip(A_,A_[1:]):tri('base','atl',[f(sc,yi,-.3),f(a,ya,-.3),f(b,yb_,-.3)],[uv(sc,yi),uv(a,ya),uv(b,yb_)],f.n)
                    box('base','atl0',f,sc-r,sc+r,yi-.36,yi+.04,-.42,-.12,facce='udf');quad('base','atl',f(sc-1.12,yi-.35,-.11),f(sc+1.12,yi-.35,-.11),f(sc+1.12,yi+.02,-.11),f(sc-1.12,yi+.02,-.11),f.n,cell('i%d'%((v+i*3+(q+1))%8)) if q*nz>0 else [cell('i%d'%((v+i*3+(q+1))%8))[j] for j in(1,0,3,2)])
                    if (k_*5)%7<5:tendina(f,sc,yi+.02,'t%d'%(1+(k_*3+i)%4),f.n)
            # conci in rilievo sui pilastri, imposte, cornicione con dentelli
            for i in range(7):
                sx=X0+BW*i;w=.40;a,b=max(X0+.02,sx-w),min(LB,sx+w);y=alto(sx)-.25;h=.42;yi=alto(sx)+.12+2.3
                for j in range(6 if 0<i<6 else 7):
                    o=.0 if j%2 else .10;ya=y+.35+j*h;box('base','pietra',f,max(a,sx-w+o),min(b,sx+w-o),ya+.02,ya+h-.02,0,.045,facce='abudf')
                box('base','liscia',f,a-.02,b+.02,yi+.12,yi+.28,0,.11,facce='abudf')
            for (xa,xb) in [(X0+BW*i/1,X0+BW*(i+1)) for i in range(6)]:
                for h0,h1,d in((-.62,-.50,.07),(-.30,-.12,.16),(-.12,.0,.34),(0,.09,.42)):box('base','liscia',f,xa,xb,cor(xa)+h0,cor(xa)+h1,0,d,(cor(xb)+h0,cor(xb)+h1),'udf')
            for x in np.arange(X0+.2,LB,.36):box('det','liscia',f,x-.09,x+.09,cor(x)-.42,cor(x)-.28,0,.15,facce='abdf')
        # tetto di piombo a due falde che segue la rampa, e testata verso la riva con l'arco
        zm=(ZA+ZB)/2
        for i in range(8):
            xa,xb=X0+(LB+.15-X0)*i/8,X0+(LB+.15-X0)*(i+1)/8
            for z0,z1,h0,h1 in((ZA-.42,zm,.08,.72),(zm,ZB+.42,.72,.08)):
                p=[[q*xa,cor(xa)+h0,s*z0],[q*xb,cor(xb)+h0,s*z0],[q*xb,cor(xb)+h1,s*z1],[q*xa,cor(xa)+h1,s*z1]];quad('base','piombo',*p,[0,1,0],[(xa/2,0),(xb/2,0),(xb/2,1),(xa/2,1)])
        f=F([q*LB,0,s*zm],[0,0,1],[q,0,0]);hw=(ZB-ZA)/2;g=lambda a:cor(LB)+.72-(abs(a)/hw)*.62
        parete_arco('base',f,-hw,hw,lambda a:YL-.2,g,0,1.2,alto(LB)+.05,alto(LB)+2.35,.3,'p2' if s*q>0 else None)
        if not s*q>0:quad('base','vetrina',f(-1.2,alto(LB)+.05,-.3),f(1.2,alto(LB)+.05,-.3),f(1.2,alto(LB)+2.35,-.3),f(-1.2,alto(LB)+2.35,-.3),f.n,cell('v5'));quad('base','atl',f(-1.2,alto(LB)+2.35,-.3),f(1.2,alto(LB)+2.35,-.3),f(1.2,alto(LB)+3.55,-.3),f(-1.2,alto(LB)+3.55,-.3),f.n,cell('lun'));tendina(f,0,alto(LB)+2.5,'t2',f.n)
        for a in(-hw,0):
            b=a+hw;ga,gb=g(a),g(b);box('base','liscia',f,a,b,ga-.12,ga+.06,0,.2,(gb-.12,gb+.06),'udf')
# ---------- 5) portico in cima: due blocchi col grande arco, lesene, trabeazione e timpano ----------
PZ0,PZ1,PW=2.6,8.9,3.8;YE=YT+5.35
for s in(-1,1):
    for nz,z in((s,s*PZ1),(-s,s*PZ0)):
        f=F([0,0,z],[1,0,0],[0,0,nz]);sp=(PZ1-PZ0) if nz==s else .01
        parete_arco('base',f,-PW,PW,lambda a:YT-.1,lambda a:YE,0,1.85,YT,YT+2.9,sp,None,18,'pietra',.30,.08)
        for q in(-1,1):
            box('base','liscia',f,*sorted((q*2.35,q*2.5)),YT,YT+4.55,0,.05,facce='abf')
            a,b=sorted((q*2.62,q*3.5));box('base','liscia',f,a,b,YT+.35,YT+4.35,0,.16,facce='abf');box('base','liscia',f,a-.1,b+.1,YT,YT+.35,0,.26,facce='abuf')
            for j,(e,h0,h1) in enumerate(((.02,4.35,4.45),(.06,4.45,4.62),(.13,4.62,4.72))):box('base','liscia',f,a-e,b+e,YT+h0,YT+h1,0,.18+e,facce='abudf')
            for t in(.2,.68):ell('det','liscia',f(a+(b-a)*t+.05,YT+4.52,.22),(.11,.11,.07),7,5)
            box('base','liscia',f,*sorted((q*1.85,q*2.35)),YT+2.78,YT+2.95,0,.13,facce='abudf')
        for h0,h1,d in((4.72,4.92,.14),(4.92,5.2,.10),(5.2,5.35,.34),(5.35,5.46,.44)):box('base','liscia',f,-PW-.05-d*.6,PW+.05+d*.6,YT+h0,YT+h1,-.2,d,facce='abudf')
        for x in np.arange(-PW,PW+.1,.36):box('det','liscia',f,x-.09,x+.09,YT+5.02,YT+5.2,0,.24,facce='abdf')
        hp=1.75;yb=YT+5.46;w=PW+.3   # timpano
        tri('base','pietra',[f(-w,yb,.02),f(w,yb,.02),f(0,yb+hp,.02)],None,f.n)
        for q in(-1,1):
            a,b=(-w-.12,0) if q<0 else (0,w+.12);ya,yb2=(yb,yb+hp+.05) if q<0 else (yb+hp+.05,yb);box('base','liscia',f,a,b,ya-.02,ya+.24,-.2,.44,(yb2-.02,yb2+.24),'abudf')
        ell('base','liscia',f(0,yb+.72,.1),(.42,.42,.16),10,6)
    for q in(-1,1):   # tetto e fianchi sopra le botteghe
        w=PW+.3;yb=YT+5.46;quad('base','piombo',[q*w,yb+.2,s*PZ0],[q*w,yb+.2,s*PZ1],[0,yb+1.98,s*PZ1],[0,yb+1.98,s*PZ0],[q,2,0],[(0,0),(3.1,0),(3.1,2),(0,2)])
        f=F([q*PW,0,0],[0,0,1],[q,0,0]);a,b=sorted((s*PZ0,s*PZ1));box('base','pietra',f,a,b,YT-.1,YE+.12,-.3,0,facce='f')
        for h0,h1,d in((5.2,5.35,.3),(5.35,5.66,.36)):box('base','liscia',f,a,b,YT+h0,YT+h1,0,d,facce='udf')
        f2=F([q*1.85,0,0],[0,0,1],[-q,0,0]);box('base','liscia',f2,a,b,YT,YT+.3,0,.05,facce='uf');box('base','liscia',f2,a,b,YT+2.78,YT+2.95,0,.08,facce='udf')
# lanterne di ferro a mensola
LUCI=[]
for s in(-1,1):
    for q in(-1,1):
        for (x,z,nz,y) in((q*4.0,s*PZ1+0,s,YT+3.0),(q*14.8,s*ZB,s,alto(14.8)+3.35),(q*14.8,s*ZA,-s,alto(14.8)+3.45),(q*3.9,s*PZ0+.0,-s,YT+3.1)):
            f=F([x,0,z],[1,0,0],[0,0,nz]);box('det','atl1',f,-.02,.02,y,y+.04,0,.75);box('det','atl1',f,-.015,.015,y-.45,y-.41,0,.5,None);c=f(0,y-.42,.72)
            giro('det','atl1',c+np.array([0,.33,0]),[(.17,0),(.03,.13),(.0,.16)],6);giro('base','lampada',c,[(.08,0),(.14,.33)],6);giro('det','atl1',c,[(.0,-.05),(.09,0)],6);LUCI.append([round(v,2) for v in c])
# ---------- occlusione ambientale vera (raggi) ----------
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
tot=np.concatenate([np.array([t[0] for t in L]) for nd in('base','det') for m,L in B[nd].items() if m not in('lampada',)]);tm=trimesh.Trimesh(tot.reshape(-1,3),np.arange(len(tot)*3).reshape(-1,3),process=False);ray=RayMeshIntersector(tm)
g=np.random.default_rng(1);K=48;u=(np.arange(K)+.5)/K;a=np.arange(K)*2.399963;DR=np.c_[np.sqrt(u)*np.cos(a),np.sqrt(u)*np.sin(a),np.sqrt(1-u)]
def ao(P,N,R=5.):
    k=np.round(np.c_[P*200,N*20]).astype(np.int64);_,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();p,n=P[i],N[i];t=np.where(abs(n[:,1:2])<.9,[[0,1.,0]],[[1.,0,0]]);x=np.cross(t,n);x/=np.linalg.norm(x,axis=1,keepdims=True);y=np.cross(n,x);out=np.ones(len(p))
    for c in range(0,len(p),20000):
        s=slice(c,c+20000);d=(DR[None,:,0,None]*x[s][:,None]+DR[None,:,1,None]*y[s][:,None]+DR[None,:,2,None]*n[s][:,None]).reshape(-1,3);o=np.repeat(p[s]+n[s]*.03,K,0);loc,ri,_=ray.intersects_location(o,d,multiple_hits=False);dd=np.full(len(o),1e9);dd[ri]=np.linalg.norm(loc-o[ri],axis=1);out[s]=np.clip(dd/R,0,1).reshape(-1,K).__pow__(.6).mean(1)
    return out[inv]
# ---------- glb ----------
TEX=dict(pietra=pietra(),liscia=liscia(),trachite=trachite(),piombo=piombo());MAT=['pietra','liscia','trachite','piombo','atl','vetrina','lampada']
j=dict(asset=dict(version='2.0',generator='clickVenice rialto.py'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],textures=[],images=[],samplers=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)],accessors=[],bufferViews=[],buffers=[]);buf=bytearray()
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
def img(im,q):f=io.BytesIO();im.save(f,'WEBP',quality=q,method=6);j['images'].append(dict(bufferView=bv(f.getvalue()),mimeType='image/webp'));j['textures'].append(dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=len(j['images'])-1))));return len(j['textures'])-1
ti={k:img(Image.fromarray((np.clip(v,0,1)*255).astype(np.uint8)),84) for k,v in TEX.items()};ta=img(AT,88)
for m in MAT:j['materials'].append(dict(name=m,doubleSided=False,pbrMetallicRoughness=dict(baseColorTexture=dict(index=ti.get(m,ta)),metallicFactor=0,roughnessFactor=.9)))
j['extensionsUsed']=j['extensionsRequired']=['EXT_texture_webp'];tris={}
for nd in('base','det','lon'):
    M={}
    for m,L in B[nd].items():
        P=np.concatenate([t[0] for t in L]);N=np.concatenate([t[1] for t in L]);U=np.concatenate([t[2] for t in L])
        if m in('atl0','atl1'):k='legno' if m=='atl0' else 'ferro';a,b,c,d=UV[k];U=np.c_[a+(c-a)*(U[:,0]%1),b+(d-b)*(U[:,1]%1)];m='atl'
        if m=='lampada':a,b,c,d=UV['luce'];U=np.c_[np.full(len(U),(a+c)/2),np.full(len(U),(b+d)/2)]
        q=M.setdefault(m,[[],[],[]]);q[0].append(P);q[1].append(N);q[2].append(U)
    pr=[]
    for m,(P,N,U) in M.items():
        P,N,U=np.concatenate(P),np.concatenate(N),np.concatenate(U);C=np.ones(len(P)) if m in('vetrina','lampada') else (.44+.56*ao(P,N))
        if m=='pietra' or m=='liscia':C=C*(1-.35*np.clip((.35-P[:,1])/.9,0,1)*(abs(P[:,2])>W-3))     # sporco vicino all'acqua
        col=np.c_[C*1.0,C*.995,C*.985];
        if m in('pietra','liscia'):al=np.clip((-.02-P[:,1])/.35,0,1)[:,None]*(abs(P[:,0])<27)[:,None];col=col*(1-al)+col*np.array([.55,.66,.45])*al
        V=np.c_[P*1000,N*100,np.round(U*4000),np.round(col*200)].round().astype(np.int64);_,i,inv=np.unique(V,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();tris[nd]=tris.get(nd,0)+len(P)//3
        n8=np.c_[np.round(N[i]*127),np.zeros(len(i))].astype(np.int8);c8=np.c_[np.round(np.clip(col[i],0,1)**2.2*255) if 0 else np.round(np.clip(col[i],0,1)*255),np.full(len(i),255)].astype(np.uint8);ix=inv.astype(np.uint32 if len(i)>65535 else np.uint16)
        pr.append(dict(attributes=dict(POSITION=acc(P[i].astype(np.float32),'VEC3',5126,34962,mm=True),NORMAL=acc(n8,'VEC3',5120,34962,True),TEXCOORD_0=acc(U[i].astype(np.float32),'VEC2',5126,34962),COLOR_0=acc(c8,'VEC4',5121,34962,True)),indices=acc(ix,'SCALAR',5125 if ix.dtype==np.uint32 else 5123,34963),material=MAT.index(m)))
    j['meshes'].append(dict(name=nd,primitives=pr));j['nodes'].append(dict(name=nd,mesh=len(j['meshes'])-1));j['scenes'][0]['nodes'].append(len(j['nodes'])-1)
for a in j['accessors']:pass
while len(buf)%4:buf.append(0)
j['buffers']=[dict(byteLength=len(buf))];js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
open('rialto.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(buf))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buf),0x4E4942)+bytes(buf));print(tris,'byte',28+len(js)+len(buf));print('LUCI',LUCI)
