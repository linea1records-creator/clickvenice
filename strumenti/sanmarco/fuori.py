"""Basilica di San Marco, esterno → sanmarco-fuori.glb. Pianta da OpenStreetMap (138800932 e le sue parti): origine sotto la cupola centrale,
x verso sud (destra guardando la facciata), z verso la Piazza, y 0 = pavimento. Altezze dalle foto di Pietro sulla larghezza vera della facciata; statue, scene dei mosaici e rilievi inventati."""
from kb import *
import kb
TILE.update(calotta=9.,marmo=3.2,liscia=2.,mattone=2.2,piombo=2.4,marmoc=1.6,fregio=2.4,capit=1.,oro=1.,terrazza=3.)
g=np.random.default_rng(4);T0=10.3;H1=11.35;YI=5.9;XC=-.6
# ---------- texture ----------
def lastre():   # rivestimento di marmi: lastre a libro, colori caldi
    N=1024;im=np.zeros((N,N,3),np.float32);C=[(.96,.93,.88),(.93,.89,.83),(.90,.86,.81),(.97,.92,.85),(.86,.84,.82),(.95,.88,.82)];q=0
    for r in range(4):
        for k in range(6):
            x0,x1=k*N//6,(k+1)*N//6;y0,y1=r*256,(r+1)*256;v=venato(256,(x1-x0),C[(q*5+r)%6],60+q//2,.20,.15);v=v if q%2 else v[:,::-1];im[y0:y1,x0:x1]=v;im[y0:y1,x0:x0+2]*=.80;im[y0:y0+3,x0:x1]*=.78;q+=1
    s=np.clip(cv2.blur(rum(N,N,32,5),(3,181))-.3,0,1);return im*(1-.2*s)[...,None]
def mattone():
    N=512;im=np.ones((N,N,3),np.float32)*(.84,.74,.64);e=np.random.default_rng(8)
    for r in range(32):
        y=r*16
        for k in range(-1,9):
            x=k*64+(r%2)*32;c=np.array((.80,.53,.40))*(1+e.normal()*.13)*(1,1+e.normal()*.05,1);X=np.arange(x+2,x+62)%N;im[y+2:y+15][:,X]=c
    return im*(1+rum(N,N,24,3)*.08+rum(N,N,3,4)*.05)[...,None]
def piombo():
    N=512;im=np.ones((N,N,3),np.float32)*(.66,.69,.71)*(1+rum(N,N,64,31)*.02+rum(N,N,6,32)*.02)[...,None]
    for x in range(0,N,64):im[:,x:x+4]*=.58;im[:,x+4:x+11]*=1.16
    for x in range(8):y=(x*197)%N;im[y:y+3,x*64:x*64+64]*=.75
    s=np.clip(cv2.blur(rum(N,N,16,35),(5,161)),0,1);return im*(1-.22*s)[...,None]+np.array((.10,.05,.02),np.float32)*(.30*np.clip(cv2.blur(rum(N,N,20,36),(3,131)),0,1))[...,None]
def stelle():
    im=np.ones((256,256,3),np.float32)*(.08,.16,.42)*(1+rum(256,256,24,2)*.1)[...,None];e=np.random.default_rng(3)
    for i in range(4):
        for k in range(4):
            c=(int(32+k*64+(i%2)*32)%256,32+i*64);p=[(c[0]+(13 if a%2==0 else 5)*math.sin(a*pi/5),c[1]-(13 if a%2==0 else 5)*math.cos(a*pi/5)) for a in range(10)];cv2.fillPoly(im,[np.array(p,np.int32)],(.90,.70,.26),cv2.LINE_AA)
    return tessere(im,2,3,.06)
def terrazza():return venato(256,256,(.80,.77,.72),90,.1)*np.where((np.arange(256)%128<3)[:,None]|(np.arange(256)%128<3)[None],.75,1.)[...,None].astype(np.float32)
A=2048;AT=np.ones((A,A,3),np.float32)*(.8,.76,.7);UV={}
def cella(n,x,y,im):h,w=im.shape[:2];AT[y:y+h,x:x+w]=im;UV[n]=((x+2)/A,(y+2)/A,(x+w-2)/A,(y+h-2)/A)
for i in range(8):cella('m%d'%i,(i%2)*1024,(i//2)*256,tessere(scena(1024,512,20+i*3,(7,5,6,8,6,7,5,6)[i],arch=i%2==0),3,i)[128:384] if 0 else tessere(cv2.resize(scena(1024,512,20+i*3,(8,6,7,9,7,8,6,7)[i],arch=i%3==0),(1024,256),interpolation=cv2.INTER_AREA),2,i))
def bronzo():
    im=np.ones((512,256,3),np.float32)*(.20,.24,.20)*(1+rum(512,256,16,3)*.12)[...,None];H=np.zeros((512,256),np.float32)
    for r in range(8):
        for k in range(4):cv2.rectangle(H,(k*64+6,r*64+6),(k*64+58,r*64+58),1,3);cv2.ellipse(H,(k*64+32,r*64+36),(9,18),0,0,360,.9,-1);cv2.circle(H,(k*64+32,r*64+14),7,1,-1)
    return im*rilievo(cv2.GaussianBlur(H,(0,0),1.2),1.2)+cv2.GaussianBlur(H,(0,0),1)[...,None]*np.array((.10,.075,.03),np.float32)
cella('porta',0,1024,bronzo())
def rulli(w=512,h=512):   # vetri a rulli piombati
    im=np.ones((h,w,3),np.float32)*(.05,.06,.075);e=np.random.default_rng(5)
    for y in range(0,h,32):
        for x in range(0,w,32):cv2.circle(im,(x+16,y+16),14,tuple(np.array((.13,.17,.20))*e.uniform(.6,1.5)),-1,cv2.LINE_AA);cv2.circle(im,(x+12,y+12),4,(.30,.36,.40),-1,cv2.LINE_AA)
    return im
cella('vetro',256,1024,rulli())
def rosone():
    im=np.ones((256,256,3),np.float32)*(.86,.82,.76);cv2.circle(im,(128,128),110,(.55,.16,.13),-1,cv2.LINE_AA);cv2.circle(im,(128,128),110,(.92,.88,.80),14,cv2.LINE_AA)
    for a in range(12):cv2.ellipse(im,(int(128+58*math.cos(a*pi/6)),int(128+58*math.sin(a*pi/6))),(26,9),a*30,0,360,(.88,.82,.72),-1,cv2.LINE_AA)
    cv2.circle(im,(128,128),24,(.20,.40,.34),-1,cv2.LINE_AA);return im
cella('rosone',768,1024,rosone());o=fondo_oro(256,256,9)
im=stelle();cv2.ellipse(im,(120,140),(52,24),0,0,360,(.93,.72,.26),-1,cv2.LINE_AA);cv2.circle(im,(182,108),25,(.93,.72,.26),-1,cv2.LINE_AA);cv2.fillPoly(im,[np.array([[90,128],[150,120],[108,36],[62,58]])],(.96,.80,.38),cv2.LINE_AA)
for x in(82,104,146,166):cv2.line(im,(x,150),(x,206),(.93,.72,.26),12,cv2.LINE_AA)
cv2.rectangle(im,(168,138),(214,186),(.95,.90,.78),-1);cella('leone',1024,1024,im);cella('buio',1300,1024,np.ones((64,64,3),np.float32)*.045)
def griglia_marmo():   # finestra gotica traforata
    im=np.ones((256,256,3),np.float32)*.07
    for x in range(-256,512,42):cv2.line(im,(x,0),(x+256,256),(.82,.78,.70),7,cv2.LINE_AA);cv2.line(im,(x+256,0),(x,256),(.82,.78,.70),7,cv2.LINE_AA)
    for x in range(0,257,42):
        for y in range(0,257,42):cv2.circle(im,(x,y),9,(.86,.82,.75),-1,cv2.LINE_AA)
    return im
cella('traforo',768,1280,griglia_marmo())
CO=[(1,.97,.92),(.96,.90,.84),(.82,.50,.44),(.60,.68,.62),(.92,.84,.74),(.74,.70,.72),(1,.98,.95),(.55,.58,.62)]
def tinta(i=None):TINT[:]=CO[int(g.integers(8)) if i is None else i%8]
def bianco(*c):TINT[:]=c or [1,1,1]
def cornice(f,a,b,y,P,m='liscia'):   # profilo [(y0,y1,sporto)…] lungo una parete
    for h0,h1,d in P:box('base',m,f,a,b,y+h0,y+h1,0,d,'abudf')
def pianta(xc,r,z0,zf,e):   # nicchia: curva dalla spalla sinistra alla destra, fondo in zf
    P=[]
    for i in range(25):
        a=pi*i/24;c,s=math.cos(a),math.sin(a);P.append((xc-r*np.sign(c)*abs(c)**(2/e),z0-(z0-zf)*abs(s)**(2/e)))
    return P
def nicchia(xc,r,z0,zf,yi,e,mos,porta,to=lambda x,z:(x,z),cor=None):
    P=[to(*p) for p in pianta(xc,r,z0,zf,e)];C=to(xc,z0);W=lambda y,k=0:[(C[0]+(x-C[0])*(1-k),y,C[1]+(z-C[1])*(1-k)) for x,z in P];S=np.r_[0,np.cumsum([math.hypot(a[0]-b[0],a[1]-b[1]) for a,b in zip(P,P[1:])])];dentro=lambda q:(C[0],q[1],C[1])
    Y=np.linspace(-.1,yi,6);griglia('base','marmo',[W(y) for y in Y],[[(s/3.2,-y/3.2) for s in S] for y in Y],dentro)
    # catino a mosaico: arco davanti, scende verso il fondo
    fi=np.linspace(0,pi/2,9);G=[];U=[];a,b,c,d=UV[mos];Q=pianta(xc,r,z0,zf,e)
    for t in fi:
        w=[];u=[]
        for x,z in Q:
            X=xc+(x-xc)*math.cos(t);k_=len(u)/(len(Q)-1);w.append((*to(X,z0+(z-z0)*math.cos(t)),));y=yi+r*math.sin(t);u.append((a+(c-a)*(.35*((X-xc)/(2*r)+.5)+.65*(.5+(k_-.5)*(.35+.65*math.cos(t)))),d+(b-d)*(.5*math.sin(t)+.5*t/(pi/2))))
        G.append([(p[0],yi+r*math.sin(t),p[1]) for p in w]);U.append(u)
    griglia('base','atl',G,U,lambda q:(C[0],yi,C[1]))
    # cornici di imposta e colonne su due ordini lungo la nicchia
    for y0,y1,k in((3.72,4.0,.10),(5.72,5.98,.12),(.0,.55,.10)):
        for A,B_ in(((y0,.0),(y0,k)),((y0,k),(y1,k)),((y1,k),(y1,.0))):griglia('base','liscia',[W(A[0],A[1]),W(B_[0],B_[1])],None,lambda q:(C[0],q[1]+(3 if A[0]==y1 else -3 if B_[0]==y0 else 0),C[1]),False)
    n=max(5,int(S[-1]/1.05));por=1.55 if r<4 else 2.1
    for i in range(1,n):
        s=S[-1]*i/n;x=np.interp(s,S,[p[0] for p in P]);z=np.interp(s,S,[p[1] for p in P]);ox=C[0]+(x-C[0])*.93;oz=C[1]+(z-C[1])*.93
        if porta and abs(s-S[-1]/2)<por:continue
        tinta();colonna('base',(ox,oz),.55,3.75,.16,n=7);tinta();colonna('base',(ox,oz),4.0,5.75,.125,n=7,ch=.36);bianco()
def fondo_porta(f,x,w,h,P=.16):   # portale: stipiti, architrave, porta di bronzo, archetto
    muro_arco('base','marmo',f,x-w-.55,x+w+.55,0,h+w+.75,x,w,0,h,10);imbotte('base','liscia',f,x,w,0,h,0,-P,10);lunetta('base','atl',f,x,w,h,-P,UV['m%d'%int(g.integers(8))],10);quad('base','atl',f(x-w,0,-P),f(x+w,0,-P),f(x+w,h,-P),f(x-w,h,-P),f.n,[(UV['porta'][0],UV['porta'][3]),(UV['porta'][2],UV['porta'][3]),(UV['porta'][2],UV['porta'][1]),(UV['porta'][0],UV['porta'][1])])
    box('base','liscia',f,x-w,x+w,h-.14,h+.14,-P,.06,'udf');ghiera('base','fregio',f,x,w,w+.42,h,.10,12)
    for s in(-1,1):box('base','liscia',f,*sorted((x+s*w,x+s*(w+.28))),0,h,0,.10,'abf')
    box('base','liscia',f,x-w-.6,x+w+.6,h+w+.6,h+w+.8,-.05,.12,'abudf')
FW=F([0,0,45.9],[1,0,0],[0,0,1])
def fascio(f,a,b,y1=5.75):   # pilastro: colonne su due ordini davanti alla spalla
    n=max(2,round((b-a)/.62));box('base','liscia',f,a-.05,b+.05,-.1,.55,0,.62,'abuf')
    for y in(3.75,5.75):box('base','liscia',f,a-.1,b+.1,y,y+.26,0,.66,'abudf')
    for i in range(n):
        x=a+(b-a)*(i+.5)/n;tinta();colonna('base',f(x,0,.36)[[0,2]],.55,3.75,.17,n=7);tinta();colonna('base',f(x,0,.36)[[0,2]],4.01,5.75,.135,n=7,ch=.36);bianco()
def arcata(f,sc,r,yi,s0,s1,top,larg=.85):
    muro_arco('base','marmo',f,s0,s1,-.1,top,sc,r,-.1,yi,16)
    ghiera('base','fregio',f,sc,r,r+larg*.5,yi,.12,18);ghiera('base','liscia',f,sc,r+larg*.5,r+larg*.62,yi,.22,18);ghiera('base','fregio',f,sc,r+larg*.62,r+larg,yi,.16,18)
# ---------- facciata ovest, ordine inferiore ----------
PIL=[(-24.9,-22.75),(-15.7,-14.5),(-8.1,-5.75),(4.5,6.7),(13.4,14.5),(21.1,23.3)]
BAY=[(-22.75,-15.7,2.6,43.0,'m0'),(-14.5,-8.1,5,42.7,'m2'),(-5.75,4.5,2.6,42.5,'m1'),(6.7,13.4,5,42.7,'m3'),(14.5,21.1,2.6,43.0,'m5')]
for i,(a,b,e,zf,m) in enumerate(BAY):
    c,r=(a+b)/2,(b-a)/2;yi=6.0 if i!=2 else 5.95;s0=PIL[i][0] if i==0 else (PIL[i][0]+PIL[i][1])/2;s1=(PIL[i+1][0]+PIL[i+1][1])/2 if i<4 else PIL[5][1]
    nicchia(c,r,45.9,zf,yi,e,m,True);arcata(FW,c,r,yi,s0,s1,T0-.25 if i!=2 else 12.0,.8 if i!=2 else 1.05)
    fz=F([0,0,zf+.24],[1,0,0],[0,0,1]);fondo_porta(fz,c,1.05 if i!=2 else 1.55,2.75 if i!=2 else 3.5)
    if i in(1,3):   # finestra traforata sopra la porta
        muro_arco('base','marmo',fz,c-1.6,c+1.6,4.6,6.6,c,.95,4.75,5.4,8);lunetta('base','atl',fz,c,.95,5.4,-.02,UV['traforo'],8,4.75)
for a,b in PIL:fascio(FW,a,b)
box('base','marmo',F([0,0,45.9],[1,0,0],[0,0,1]),-6.9,5.6,T0-.3,12.0,-4.4,0,'ab')
# ---------- nord: quattro arcate col muro arretrato, transetto; sud: due arcate ----------
def fianco(X,s,PZ,bays,top=T0-.25):
    f=F([X+s*1.55,0,0],[0,0,1],[s,0,0]);to=lambda q,d:(X+s*(d),q)
    for i,(a,b,e,m,p) in enumerate(bays):
        c,r=(a+b)/2,(b-a)/2;yi=6.0 if r<3.6 else 5.2;nicchia(c,r,1.55,-.9,yi,e,m,p,to=lambda q,d:(X+s*d,q));arcata(f,c,r,yi,PZ[i][0] if i==0 else sum(PZ[i])/2,PZ[i+1][1] if i==len(bays)-1 else sum(PZ[i+1])/2,top,.7)
        fz=F([X-s*.66,0,0],[0,0,1],[s,0,0])
        if p:fondo_porta(fz,c,.95,2.7)
        else:muro_arco('base','marmo',fz,c-1.5,c+1.5,1.2,5.8,c,1.1,1.6,3.6,10);lunetta('base','atl',fz,c,1.1,3.6,-.02,UV['traforo'],10,1.6);ghiera('base','fregio',fz,c,1.1,1.45,3.6,.1,10)
    for a,b in PZ:fascio(f,a,b)
fianco(-25.65,-1,[(12.9,14.9),(21.75,23.3),(28.1,29.55),(34.5,36.2),(42.3,43.8)],[(14.9,21.75,4,'m4',False),(23.3,28.1,4,'m6',True),(29.55,34.5,4,'m7',False),(36.2,42.3,4,'m3',False)])
fianco(23.35,1,[(24.3,25.9),(32.0,33.6),(43.4,45.7)],[(25.9,32.0,4,'m2',False),(33.6,43.4,3,'m6',True)])
# spigoli e raccordi del piano terra fino alla terrazza
def muro(p,q,y0,y1,m='marmo',st=2.6):   # parete da p a q (x,z), l'esterno è a destra andando da p a q visto dall'alto con z in giù
    p,q=np.array(p,float),np.array(q,float);d=q-p;L=np.hypot(*d);s=d/L;f=F([p[0],0,p[1]],[s[0],0,s[1]],[-s[1],0,s[0]]);k=max(1,round(L/st));h=max(1,round((y1-y0)/st))
    for i in range(k):
        for j_ in range(h):quad('base',m,f(L*i/k,y0+(y1-y0)*j_/h),f(L*(i+1)/k,y0+(y1-y0)*j_/h),f(L*(i+1)/k,y0+(y1-y0)*(j_+1)/h),f(L*i/k,y0+(y1-y0)*(j_+1)/h),f.n)
    return f,L
muro((-27.2,43.8),(-24.9,43.8),-.1,T0-.2);muro((-24.9,43.8),(-24.9,45.9),-.1,T0-.2);muro((23.3,45.9),(23.3,45.7),-.1,T0-.2);muro((23.3,45.7),(24.9,45.7),-.1,T0-.2)
# transetto nord (x −32,3) e ala dietro; tesoro a sud; retro in mattoni
def cieca(p,q,arch,top=T0-.2,mos=False):
    f,L=muro(p,q,-.1,top)
    for c,r,yi in arch:
        ghiera('base','fregio',f,c,r,r+.4,yi,.14,12)
        for S in(-1,1):tinta();colonna('base',f(c+S*(r+.2),0,.18)[[0,2]],0,yi,.15,n=7);bianco()
        quad('base','atl',f(c-.8,1.8,.04),f(c+.8,1.8,.04),f(c+.8,4.2,.04),f(c-.8,4.2,.04),f.n,[(UV['traforo'][0],UV['traforo'][3]),(UV['traforo'][2],UV['traforo'][3]),(UV['traforo'][2],UV['traforo'][1]),(UV['traforo'][0],UV['traforo'][1])])
        lunetta('base','atl',f,c,r,yi,.03,UV['m%d'%(int(c)%8)],12)
    cornice(f,0,L,top-.55,((0,.18,.10),(.18,.4,.22)))
    return f,L
cieca((-32.4,12.8),(-27.4,12.8),[(2.5,1.7,5.2)]);cieca((-32.4,-13.3),(-32.4,12.8),[(4.4,2.6,5.4),(13,3.2,5.4),(21.7,2.6,5.4)]);muro((-25.6,-15.6),(-32.3,-15.4),-.1,T0-.2);muro((-32.2,-15.4),(-32.3,-13.3),-.1,T0-.2)
TS,LS=cieca((31.6,24.3),(31.4,-14.4),[(4,1.5,4.6)]);cieca((23.4,24.3),(31.6,24.3),[]);muro((31.4,-14.4),(15.2,-13.3),-.1,T0-.2)
for a in np.arange(.4,7.8,1.95):   # specchiature di marmi colorati del tesoro (foto 2)
    f=F([23.4,0,24.3],[1,0,0],[0,0,1])
    for y in(1.0,4.2,7.2):tinta(int(g.integers(8)));box('base','marmoc',f,a,a+1.7,y,y+2.5,0,.05,'abudf');bianco();box('base','liscia',f,a-.08,a+1.78,y-.09,y,0,.09,'udf')
muro((-15.7,-13),(-25.6,-13),-.1,14,'mattone');muro((-15.7,-34.9),(-15.7,-13),-.1,16,'mattone');muro((15.2,-13.3),(15.2,-29.5),-.1,16,'mattone');muro((-2,-34.9),(-15.7,-34.9),-.1,16,'mattone')
AP=[(8+0*i,0) for i in range(0)];ap=[(-7.4*math.cos(pi*i/12)*-1,-26-6.2*math.sin(pi*i/12)) for i in range(13)]
for p,q in zip(ap,ap[1:]):muro(p,q,-.1,18.5,'mattone')
muro((15.2,-29.5),(7.4,-29.5),-.1,16,'mattone')
# ---------- terrazza, cornice e balaustra ----------
def piano(x0,x1,z0,z1,y,m,st=4):
    nx,nz=max(1,round((x1-x0)/st)),max(1,round((z1-z0)/st))
    for i in range(nx):
        for k in range(nz):a,b,c,d=x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx,z0+(z1-z0)*k/nz,z0+(z1-z0)*(k+1)/nz;quad('base',m,[a,y,c],[b,y,c],[b,y,d],[a,y,d],[0,1,0])
piano(-27.3,24.9,41.2,46.1,T0,'terrazza');piano(-27.3,-19.6,12.7,41.2,T0,'terrazza');piano(18.2,24.9,24.2,41.2,T0,'terrazza');piano(-32.4,-25.6,-15.5,12.8,T0,'terrazza');piano(18.2,31.6,-14,24.3,T0,'terrazza');piano(-6.9,5.6,41.5,46.1,12.0,'terrazza')
BA=[(.05,.0),(.032,.10),(.045,.40),(.034,.62),(.055,.74)]
def balaustra(p,q,y=T0,mens=True):
    p,q=np.array(p,float),np.array(q,float);d=q-p;L=np.hypot(*d);s=d/L;f=F([p[0],y,p[1]],[s[0],0,s[1]],[-s[1],0,s[0]]);b=lambda nd,m,*a,fc='abudfr':box(nd,m,f,*a,fc)
    b('base','liscia',-.1,L+.1,-.32,-.12,-.1,.30,fc='abudf');b('base','fregio',-.05,L+.05,-.62,-.32,-.1,.12,fc='abf');b('base','liscia',-.1,L+.1,-.12,.12,-.18,.16);b('base','liscia',-.1,L+.1,.90,1.05,-.17,.17)
    n=max(1,round(L/3.1))
    for i in range(n+1):x=L*i/n;b('base','liscia',x-.14,x+.14,.1,1.15,-.17,.17)
    for i in range(int(L/.30)):
        x=(i+.5)*L/int(L/.30);c=f(x,.12);giro('det','liscia',c,BA,5);b('lon','liscia',x-.055,x+.055,.12,.9,-.05,.05,fc='abfr')
    if mens:
        for i in range(int(L/.62)):x=(i+.5)*L/int(L/.62);b('det','liscia',x-.09,x+.09,-.52,-.32,0,.27,fc='abdf')
balaustra((-27.2,46.1),(-6.9,46.1));balaustra((-6.9,46.2),(5.6,46.2),12.0);balaustra((5.6,46.1),(24.9,46.1));balaustra((-27.3,12.7),(-27.3,46.1));balaustra((24.9,46.1),(24.9,24.3));balaustra((-32.4,-15.4),(-32.4,12.8));balaustra((-32.4,12.8),(-27.3,12.8));balaustra((24.9,24.3),(31.6,24.3));balaustra((31.6,24.3),(31.6,-14.3))
# ---------- ordine superiore: lunettoni, cuspidi fiorite, tabernacoli ----------
def cuspide(f,c,w,yb,h,m='fregio',oro=False):
    """profilo a carena dalla ghiera alla punta, con le foglie rampanti"""
    P=[]
    for i in range(13):
        t=i/12;x=w*(1-t)**1.0;y=yb+h*(.52*math.sin(t*pi/2)**.9+.48*t**3.4);P.append((x,y))
    for S in(-1,1):
        for (a,ya),(b,y_) in zip(P,P[1:]):
            u=[(a/2.4,1),(b/2.4,1),(b/2.4,0),(a/2.4,0)];quad('base',m,f(c+S*a,ya-.55,.16),f(c+S*b,y_-.62,.16),f(c+S*b,y_,.16),f(c+S*a,ya,.16),f.n,u);quad('base',m,f(c+S*a,ya-.55,-.22),f(c+S*b,y_-.62,-.22),f(c+S*b,y_,-.22),f(c+S*a,ya,-.22),-f.n,u);quad('base','liscia',f(c+S*a,ya,.2),f(c+S*b,y_,.2),f(c+S*b,y_,-.26),f(c+S*a,ya,-.26),[0,1,0])
        for i in range(1,12):   # foglie
            a,y=P[i];k=.26+.10*(i%2);ell('det','liscia',f(c+S*a,y+k*.55,0),(.17,k,.17),6,4);ell('det','liscia',f(c+S*(a+.16),y+k*1.05,.02),(.13,.13,.13),5,4)
            if i in(3,6,9):statua('det','liscia',f(c+S*a,y+.1,.0),1.15,ang=math.atan2(f.n[0],f.n[2]),n=6)
    return P[-1][1]
def tabernacolo(c,y,h=5.2,w=.56,nd='base'):   # quattro colonnine, statua, guglia
    x,z=c;q=F([x,0,z],[1,0,0],[0,0,1]);k=w
    box(nd,'liscia',q,-k,k,T0,y,-k,k);[colonna(nd,(x+a*k,z+b*k),T0+.0,y-.25,.12,'liscia','capit',6) for a in(-1,1) for b in(-1,1)];box(nd,'liscia',q,-k-.12,k+.12,y-.18,y,-k-.12,k+.12,'abudfr');t=y+h*.36
    for a in(-1,1):
        for b in(-1,1):colonna(nd,(x+a*k*.78,z+b*k*.78),y,t,.085,'liscia','liscia',6,ch=.2)
    statua('det','liscia',(x,y+.05,z),h*.27,ang=0,n=6);box(nd,'liscia',q,-k-.05,k+.05,t,t+.28,-k-.05,k+.05,'abudfr')
    for f in(F([x,0,z+k],[1,0,0],[0,0,1]),F([x,0,z-k],[-1,0,0],[0,0,-1]),F([x+k,0,z],[0,0,-1],[1,0,0]),F([x-k,0,z],[0,0,1],[-1,0,0])):tri(nd,'liscia',[f(-k,t+.28,.03),f(k,t+.28,.03),f(0,t+1.05,-.1)],None,f.n)
    tip=y+h;TINT[:]=(1.0,.86,.72)
    for i in range(4):
        a=pi/4+i*pi/2;b=a+pi/2;p=lambda a,r,yy:[x+r*math.sin(a)*1.414,yy,z+r*math.cos(a)*1.414]
        quad(nd,'liscia',p(a,k*.86,t+.28),p(b,k*.86,t+.28),p(b,.05,tip),p(a,.05,tip),[math.sin(a+pi/4),.2,math.cos(a+pi/4)])
    bianco();giro(nd,'oro',[x,tip-.05,z],[(0,0),(.12,.08),(.12,.18),(.03,.28),(.02,.6),(0,.62)],6)
def lunettone(f,c,w,yb,tipo,cell=None,ap=1.0):
    """campata superiore larga 2w: parete, arco profondo, mosaico o finestra, cuspide"""
    r=w-.45;yi=yb+3.0 if w<5 else yb+3.2;top=yi+r+.75
    muro_arco('base','marmo',f,c-w,c+w,yb,lambda s:yi+math.sqrt(max(0,(r+.75)**2-min(abs(s-c),r+.75)**2))+.02 if abs(s-c)<r+.7 else yi+.6,c,r,yb,yi,16);imbotte('base','liscia',f,c,r,yb,yi,0,-.9,16)
    ghiera('base','fregio',f,c,r,r+.42,yi,.12,18);ghiera('base','fregio',f,c,r+.42,r+.8,yi,.2,18)
    fb=F(f(0,0,-.9),f.s,f.n)
    if tipo=='mosaico':
        muro_arco('base','marmo',fb,c-r,c+r,yb,yi,c,.62,yb+.4,yb+1.7,8);lunetta('base','atl',fb,c,.62,yb+1.7,-.05,UV['vetro'],8,yb+.4);lunetta('base','atl',fb,c,r,yi,0,UV[cell],16);box('base','liscia',fb,c-r,c+r,yi-.12,yi+.1,0,.16,'udf')
        for S in(-1,1):
            for q in(r-.25,r-.75):tinta();colonna('base',fb(c+S*q,0,.3)[[0,2]],yb,yi-.12,.12,n=6);bianco()
    elif tipo=='finestrone':
        lunetta('base','atl',fb,c,r,yi,0,UV['vetro'],16);quad('base','atl',fb(c-r,yb,0),fb(c+r,yb,0),fb(c+r,yi,0),fb(c-r,yi,0),f.n,[(UV['vetro'][0],UV['vetro'][3]),(UV['vetro'][2],UV['vetro'][3]),(UV['vetro'][2],UV['vetro'][1]),(UV['vetro'][0],UV['vetro'][1])]);box('base','liscia',fb,c-r,c+r,yi-.18,yi+.12,0,.3,'udf')
        for q in np.linspace(-r+.2,r-.2,6):tinta();colonna('base',fb(c+q,0,.35)[[0,2]],yb,yi-.18,.16,n=7);bianco()
        for q in np.linspace(-r*.6,r*.6,4):hq=math.sqrt(r*r-q*q);box('base','liscia',fb,c+q-.05,c+q+.05,yi,yi+hq,0,.1,'abf')
        box('base','liscia',fb,c-r*.8,c+r*.8,yi+r*.5,yi+r*.5+.1,0,.1,'udf')
    else:   # marmi, rosetta e bifora (foto 4) o loggetta di colonne (foto 2)
        muro_arco('base','marmo',fb,c-r,c+r,yb,yi,c,.01,yb,yb+.01,2);lunetta('base','marmo',fb,c,r,yi,0,(0,0,1.8,.9),14);lunetta('base','atl',fb,c,.55,yi+r*.42,.05,UV['rosone'],10,yi+r*.42-.55,.55);box('base','liscia',fb,c-r,c+r,yi-.12,yi+.08,0,.14,'udf')
        x=.55;L_=cell
        for S in(-1,1):
            A_=UV['vetro'];lunetta('base','atl',fb,c+S*x,.42,yb+1.75,.04,A_,8,yb+.35);ghiera('base','liscia',fb,c+S*x,.42,.58,yb+1.75,.12,8)
            for q in(x-.5,x+.5):colonna('base',fb(c+S*q,0,.12)[[0,2]],yb+.2,yb+1.75,.07,'liscia','liscia',6,ch=.2)
        if tipo=='loggia':
            for q in np.linspace(-r+.3,r-.3,7):tinta();colonna('base',fb(c+q,0,.45)[[0,2]],yb,yi-.1,.11,n=6);bianco()
    return cuspide(f,c,w+.1,yi+r*.62,r*.38+ (2.2 if w<5 else 4.2))
FU=F([0,0,41.6],[1,0,0],[0,0,1]);YU=T0
gx=[XC-18.9,XC-12.2,XC-5.75,XC+5.75,XC+12.2,XC+18.9];tips=[]
for i in range(5):
    a,b=gx[i],gx[i+1];c=(a+b)/2;w=(b-a)/2
    if i==2:
        # timpano azzurro con le stelle e il leone
        lunettone(FU,c,w-.1,12.0,'finestrone');yi=15.2;r=w-.55
        P=[]
        for k in range(13):t=k/12;P.append((r*.78*(1-t),yi+r*(.62+.0*t)+(r*.38+4.2)*(.52*math.sin(t*pi/2)**.9+.48*t**3.4)))
        for S in(-1,1):
            for (p,y),(q,z) in zip(P,P[1:]):
                lo=lambda s:yi+math.sqrt(max(0,(r+.75)**2-s*s));u=lambda s,v:(s/3.+.5,-(v-yi)/3.)
                if y>lo(p) or z>lo(q):quad('base','stelle',FU(c+S*p,min(lo(p),y),.02),FU(c+S*q,lo(q),.02),FU(c+S*q,max(z,lo(q)),.02),FU(c+S*p,max(y,lo(p)),.02),FU.n,[u(p,min(lo(p),y)),u(q,lo(q)),u(q,z),u(p,y)])
        U_=UV['leone'];quad('base','atl',FU(c-1.15,20.95,.2),FU(c+1.15,20.95,.2),FU(c+1.15,23.0,.2),FU(c-1.15,23.0,.2),FU.n,[(U_[0],U_[3]),(U_[2],U_[3]),(U_[2],U_[1]),(U_[0],U_[1])])
        ty=yi+r*.62+r*.38+4.2;giro('base','liscia',[c,ty-.2,41.6],[(.5,0),(.55,.3),(.35,.5)],8);statua('base','liscia',(c,ty+.25,41.6),2.6)
        for S in(-1,1):
            for t in(.34,.62):k=P[int(t*12)];statua('base','oro',FU(c+S*k[0]*1.12,k[1]+.15,0),1.7,ali=1)
    else:
        ty=lunettone(FU,c,w-.05,YU,'mosaico','m%d'%[4,5,0,6,7][i]);giro('base','liscia',[c,ty-.15,41.6],[(.3,0),(.34,.2),(.2,.32)],7);statua('base','liscia',(c,ty+.15,41.6),1.9)
for i,x in enumerate(gx):tabernacolo((x,41.9),17.4 if i not in(2,3) else 18.0,6.2)
# fianchi superiori: nord quattro campate, sud due + testata del transetto
FN=F([-19.6,0,0],[0,0,1],[-1,0,0]);nz=[12.9,20.1,27.2,34.3,41.4]
for a,b in zip(nz,nz[1:]):
    c=(a+b)/2;ty=lunettone(FN,c,(b-a)/2-.05,YU,'marmi');statua('base','liscia',FN(c,ty+.1,0),1.8,ang=-pi/2)
for z in nz[:-1]:tabernacolo((-19.9,z),17.4,6.0)
FS=F([18.3,0,0],[0,0,-1],[1,0,0]);sz=[41.4,33.0,24.6]
for a,b in zip(sz,sz[1:]):
    c=(a+b)/2;ty=lunettone(FS,-c,(a-b)/2-.05,YU,'loggia');statua('base','liscia',FS(-c,ty+.1,0),1.8,ang=pi/2)
for z in sz[1:]:tabernacolo((18.6,z),17.4,6.0)
# ---------- cavalli di bronzo ----------
def cavallo(c,s=1.,ang=0,alza=1):
    x,y,z=c;S,C=math.sin(ang),math.cos(ang);W=lambda a,b,d:[x+(a*C+d*S)*s,y+b*s,z+(-a*S+d*C)*s];m='bronzo'
    P=[W(0,1.42,-.95),W(0,1.50,-.55),W(0,1.42,0),W(0,1.45,.5),W(0,1.62,.78)];tubo('det',m,P,[.26*s,.40*s,.37*s,.39*s,.28*s],8);ell('det',m,W(0,1.42,-.9),(.33*s,.36*s,.33*s),8,6)
    tubo('det',m,[W(0,1.55,.65),W(0,1.95,.92),W(0,2.28,1.05)],[.30*s,.21*s,.15*s],7);tubo('det',m,[W(0,2.30,.98),W(0,2.18,1.28),W(0,2.03,1.50)],[.15*s,.12*s,.08*s],7);tubo('det',m,[W(0,1.75,.62),W(0,2.15,.80),W(0,2.42,.98)],[.05*s,.08*s,.03*s],4)
    for q in(-1,1):tubo('det',m,[W(q*.07,2.38,1.0),W(q*.08,2.52,1.02)],[.04*s,.01*s],4)
    for i,(q,d) in enumerate(((-1,.55),(1,.55),(-1,-.85),(1,-.85))):
        su=(i==0) if alza>0 else (i==1);tubo('det',m,[W(q*.2,1.25,d),W(q*.2,.95,d+(.42 if su else .02)),W(q*.2,.78 if su else .5,d+(.40 if su else (-.05 if d>0 else -.14))),W(q*.2,.50 if su else .06,d+(.25 if su else 0))],[.16*s,.10*s,.065*s,.07*s],6)
    tubo('det',m,[W(0,1.55,-1.15),W(0,1.35,-1.42),W(0,.75,-1.45)],[.06*s,.10*s,.03*s],5)
for i,x in enumerate((-3.6,-1.55,.35,2.4)):cavallo((x,12.45,44.2),1.12,(-.25,-.12,.12,.25)[i],1 if i%2 else -1);[giro('base','marmo',[x,12.0,z],[(.24,0),(.2,.1),(.2,.4),(.26,.46)],8) for z in(43.5,44.7)]
# ---------- corpo, tetti di piombo, volte di mattoni attorno alle cupole ----------
def botte(cx,cz,L0,L1,w,asse,ye,yc,testa=(1,1)):
    """tetto a botte ribassata con le testate di mattoni e tre finestre ad arco"""
    n=10;P=[(-w*math.cos(pi*i/n),ye+(yc-ye)*math.sin(pi*i/n)) for i in range(n+1)];W=(lambda s,y,l:(cx+s,y,l)) if asse=='z' else (lambda s,y,l:(l,y,cz+s));k=max(1,round((L1-L0)/3));Ls=np.linspace(L0,L1,k+1)
    griglia('base','piombo',[[W(s,y,l) for s,y in P] for l in Ls],[[(l/2.4,i*w*.32/2.4) for i in range(n+1)] for l in Ls],lambda q:(q[0],99,q[2]))
    for S,on in zip((-1,1),testa):
        if not on:continue
        l=L1 if S>0 else L0;f=F([cx,0,l],[S,0,0],[0,0,S]) if asse=='z' else F([l,0,cz],[0,0,-S],[S,0,0])
        yt=lambda s:ye+(yc-ye)*math.sqrt(max(0,1-(s/w)**2));yb=T0
        for a,b,c in((-w,-w*.28,-w*.5),(-w*.28,w*.28,0),(w*.28,w,w*.5)):
            muro_arco('base','mattone',f,a,b,yb,yt,c,.75,ye-3.4,ye-.9,8);imbotte('base','mattone',f,c,.75,ye-3.4,ye-.9,0,-.35,8);lunetta('base','atl',f,c,.75,ye-.9,-.35,UV['vetro'],8,ye-3.4);ghiera('base','mattone',f,c,.75,1.05,ye-.9,.08,8)
        g_=[(s,yt(s)) for s in np.linspace(-w,w,17)]
        for (a,y),(b,z) in zip(g_,g_[1:]):box('base','liscia',f,a,b,y-.25,y+.12,-.3,.22,'udfr',(z-.25,z+.12))
def scatola(x0,x1,z0,z1,y0,y1,m='mattone',lati='nsew'):
    for k,p,q in(('w',(x0,z1),(x1,z1)),('e',(x1,z0),(x0,z0)),('n',(x0,z0),(x0,z1)),('s',(x1,z1),(x1,z0))):
        if k in lati:muro(p,q,y0,y1,m)
def falda(a,b,c,d):n=np.cross(np.subtract(b,a),np.subtract(d,a));quad('base','piombo',a,b,c,d,n if n[1]>0 else -n)
# tetti bassi sopra navate laterali e atrio (a falda verso l'esterno)
scatola(-19.6,18.3,12.8,41.2,T0,15.9,'mattone','')
falda([-19.6,15.6,12],[-19.6,15.6,41.5],[-8.4,18.6,41.5],[-8.4,18.6,12]);falda([18.3,15.6,12],[18.3,15.6,41.5],[8.4,18.6,41.5],[8.4,18.6,12])
for q in(-1,1):falda([q*19.6,15.8,-13],[q*8.4,18.6,-13],[q*8.4,18.6,-30],[q*15.6,15.8,-30])
piano(-10,10,-10,10,18.35,'piombo');botte(0,0,9.8,41.4,8.6,'z',18.4,22.6,(0,0));botte(0,0,-27.4,-9.8,8.6,'z',18.4,22.6,(1,0))
botte(0,0,-32.2,-9.8,8.6,'x',18.4,22.8,(1,0));botte(0,0,9.8,31.2,8.6,'x',18.4,22.8,(0,1))
scatola(-32.2,-8.6,-8.6,8.6,T0,18.4,'mattone','ew');scatola(8.6,31.2,-8.6,8.6,T0,18.4,'mattone','ew')
for q in(-1,1):   # spazi bassi dei transetti
    x0,x1=(-32.2,-8.6) if q<0 else (8.6,31.2)
    for s in(-1,1):
        z0,z1=(8.6,12.8) if s>0 else (-13,-8.6);piano(x0,x1,z0,z1,15.6,'piombo');f=F([0,0,12.8 if s>0 else -13],[s,0,0],[0,0,s]);a,b=sorted((s*x0,s*x1));quad('base','mattone',f(a,T0),f(b,T0),f(b,15.6),f(a,15.6),f.n);cornice(f,a,b,15.3,((0,.4,.2),))
        xe=x0 if q<0 else x1;muro(*(((xe,z0),(xe,z1)) if q<0 else ((xe,z1),(xe,z0))),T0,15.6,'mattone');fw=F([0,0,8.62 if s>0 else -8.62],[s,0,0],[0,0,s]);quad('base','mattone',fw(a,15.5),fw(b,15.5),fw(b,18.5),fw(a,18.5),fw.n)
for q in(-1,1):f=F([q*8.62,0,0],[0,0,1],[q,0,0]);[quad('base','mattone',f(a,15.6),f(b,15.6),f(b,18.6),f(a,18.6),f.n) for a,b in((9,41.4),(-27.4,-9))]
quad('base','piombo',[-15.7,16,-34.9],[-15.7,16,-29],[-2,16,-29],[-2,16,-34.9],[0,1,0]);griglia('base','piombo',[[(x,18.5,z) for x,z in ap],[(x*.02,21.,-26) for x,z in ap]],None,(0,60,-28))
piano(-32.4,-15.7,-15.6,-13,13.9,'piombo')
# ---------- cupole ----------
def cupola(x,z,r,yb,yt,on=1.):
    f=F([x,0,z],[1,0,0],[0,0,1]);w=r+1.35;box('base','mattone',f,-w,w,17.5,yb,-w,w,'abfr');n=20;R=r+.05
    for S,(a,b) in((0,(1,0)),(1,(0,1)),(2,(-1,0)),(3,(0,-1))):quad('base','piombo',f(a*w-b*w,yb,b*w+a*w),f(a*w+b*w,yb,b*w-a*w),f((a*.70+b*.70)*R*1.0,yb+.9,(b*.70-a*.70)*R),f((a*.70-b*.70)*R,yb+.9,(b*.70+a*.70)*R),[a,1.,b])
    quad('base','piombo',f(-r,yb+.6,-r),f(r,yb+.6,-r),f(r,yb+.6,r),f(-r,yb+.6,r),[0,1,0])
    y0=yb+.2;h=3.1   # tamburo con le finestrelle ad arco
    giro('base','mattone',[x,y0,z],[(R,0),(R,h)],40);giro('base','liscia',[x,y0+h-.1,z],[(R,0),(R+.22,.12),(R+.34,.34),(R+.05,.4)],40)
    for i in range(16):
        a=2*pi*(i+.5)/16;q=F([x+R*math.sin(a),0,z+R*math.cos(a)],[math.cos(a),0,-math.sin(a)],[math.sin(a),0,math.cos(a)]);lunetta('base','atl',q,0,.42,y0+1.85,.04,UV['vetro'],8,y0+.6);ghiera('base','liscia',q,0,.42,.62,y0+1.85,.09,8)
        for s in(-1,1):box('base','liscia',q,*sorted((s*.42,s*.58)),y0+.6,y0+1.85,0,.09,'abf')
    yc=y0+h+.2;H=yt-yc;P=[]   # calotta rialzata, costolata
    for i in range(15):
        t=i/14;a=t*pi/2;P.append(((R+.30)*(math.cos(a)**.92 if i<14 else .13)+.02,H*(.16*min(1,t*4)+.84*math.sin(a)**1.02 if 1 else 0)))
    giro('base','calotta',[x,yc,z],P,48,ku=6,k=lambda a:1+.006*math.cos(24*a))
    for i in range(24):   # nervature
        a=2*pi*i/24;tubo('det','piombo',[(x+(q+.03)*math.sin(a),yc+y,z+(q+.03)*math.cos(a)) for q,y in P[:-1:2]],.055,4)
    o=yt-.15;k=r/6.9*on   # lanterna ad archetti e cipollina
    giro('base','piombo',[x,o,z],[(1.25*k,-.5),(1.1*k,.1),(1.2*k,.2),(1.0*k,.35)],16);giro('base','oro',[x,o+.3,z],[(.72*k,0),(.72*k,1.2)],12)
    for i in range(10):a=2*pi*i/10;tubo('base','liscia',[(x+.95*k*math.sin(a),o+.3,z+.95*k*math.cos(a)),(x+.95*k*math.sin(a),o+1.45,z+.95*k*math.cos(a))],.07*k,4)
    TINT[:]=(1.02,.90,.76);giro('base','piombo',[x,o+1.45,z],[(1.15*k,0),(1.2*k,.12),(1.55*k,.5*k),(1.72*k,1.1*k),(1.60*k,1.75*k),(1.2*k,2.4*k),(.62*k,2.95*k),(.25*k,3.4*k),(.13*k,4.0*k)],24,k=lambda a:1+.05*abs(math.sin(6*a)),ku=6);bianco()
    t=o+1.45+3.9*k;giro('base','oro',[x,t,z],[(.1,0),(.32,.2),(.34,.4),(.1,.62),(.05,.8),(.05,3.3)],8)
    for S in(-1,1):   # croce con le sfere
        for b,l in((1.7,.62),(2.4,.42)):
            tubo('base','oro',[(x,t+b,z),(x+S*l,t+b,z)],.035,4);tubo('base','oro',[(x,t+b,z),(x,t+b,z+S*l)],.035,4);ell('base','oro',(x+S*l,t+b,z),(.10,.10,.10),6,4);ell('base','oro',(x,t+b,z+S*l),(.10,.10,.10),6,4)
    ell('base','oro',(x,t+3.35,z),(.12,.12,.12),6,4)
cupola(0,18.8,6.9,22.6,35.2);cupola(0,0,6.95,23.4,37.2,1.25);cupola(20.1,0,5.95,22.6,34.0);cupola(-20.1,0,6.1,22.6,34.0);cupola(.3,-18,6.9,22.6,34.6)
# ---------- pennoni della Piazza ----------
for x,z in((-13.7,73.8),(.6,71.3),(14.9,68.8)):
    giro('base','liscia',[x,0,z],[(1.75,0),(1.75,.22),(1.35,.22),(1.35,.45),(1.0,.45),(1.0,.62)],16);giro('base','bronzo',[x,.6,z],[(.92,0),(.95,.25),(.72,.5),(.78,1.6),(.6,2.1),(.72,2.4),(.42,2.9),(.24,3.6)],14);giro('base','rosso',[x,4.0,z],[(.20,0),(.17,10),(.11,21.4)],10)
    giro('base','oro',[x,25.4,z],[(.12,0),(.30,.15),(.32,.4),(.1,.62),(.05,.8)],8);ell('base','oro',(x,26.5,z),(.5,.24,.16),8,5);ell('base','oro',(x+.42,26.8,z),(.2,.22,.18),7,5)
    for S in(-1,1):tri('base','oro',[(x-.1,26.6,z+S*.08),(x-.75,27.5,z+S*.12),(x+.15,26.9,z+S*.08)]);tri('base','oro',[(x-.75,27.5,z+S*.12),(x-.1,26.6,z+S*.08),(x+.15,26.9,z+S*.08)])
if __name__=='__main__':
    N=512;cl=np.ones((N,N,3),np.float32)*(.70,.715,.72)
    for x in range(0,N,32):cl[:,x:x+3]*=.66;cl[:,x+3:x+7]*=1.12;cl[:,x:x+32]*=1+.05*math.sin(x*1.7)
    for y in range(0,N,85):cl[y:y+2]*=.8
    sp=np.clip(cv2.blur(rum(N,N,8,35),(3,201))*2.2,0,1)[...,None];cl=cl*(1-.10*sp)+np.array((.10,.06,.02),np.float32)*sp*.5
    TEX=dict(calotta=cl,marmo=lastre(),liscia=venato(256,256,(.93,.90,.84),40,.05),mattone=mattone(),piombo=piombo(),fregio=np.concatenate([fregio(512,128,1,(.93,.86,.74),(.60,.47,.30))]),stelle=stelle(),terrazza=terrazza(),marmoc=venato(256,256,(.90,.88,.86),44,.35,.1),atl=AT,oro=cv2.resize(fondo_oro(64,64,1)*1.12,(64,64)),bronzo=np.ones((32,32,3),np.float32)*(.34,.29,.20),rosso=np.ones((16,16,3),np.float32)*(.62,.09,.10))
    c=np.ones((128,256,3),np.float32)*(.90,.84,.72);H=np.zeros((128,256),np.float32)
    for r in range(2):
        for k in range(9):cv2.ellipse(H,(k*32+(r%2)*16,42+r*50),(12,24),0,0,360,1,-1,cv2.LINE_AA)
    TEX['capit']=c*rilievo(cv2.GaussianBlur(H,(0,0),2),2.2)
    ray=raggi(nodi=('base','det'))
    def colore(nd,m,P,N):
        a=ao(ray,P,N,6.);k=.42+.58*a;c=np.c_[k,k*.99,k*.97];s=np.clip((1.2-P[:,1])/1.4,0,1)[:,None];return c*(1-.12*s)
    kb.scrivi('sanmarco-fuori.glb',('base','det','lon'),TEX,colore,dict(atl=88,marmo=86),())
