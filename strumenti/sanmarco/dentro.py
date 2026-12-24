"""Basilica di San Marco, interno → sanmarco-dentro.glb. Stesse coordinate di fuori.py. Croce greca a moduli: cinque cupole ogni 18,8 m, archi larghi 13 m,
pilastri vuoti di 5,8 m con due passaggi per lato, navate laterali con le passerelle. Dalle 4 foto di Pietro; scene dei mosaici inventate. Luce già calcolata nei vertici."""
from kb import *
import kb
TILE.update(marmog=4.4,marmor=3.,liscia=2.,oro=4.,pavimento=6.5,scritta=5.2,parapetto=2.4,intarsio=1.2,colonna=2.,legno=1.,scuro=1.,luce=1.,velluto=1.,bronzo=1.,argento=1.,rossol=1.)
D=18.8;R=6.5;Q=12.3;YV=14.;YG=9.3;FI=D+Q;gr=np.random.default_rng(12)
# braccia: 0 ovest (+z), 1 sud (+x), 2 est (−z), 3 nord (−x); a = di lato, b = in fuori
BR=[((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0))]
class Br:
    def __init__(s,k):s.k=k;(s.ax,s.az),(s.bx,s.bz)=BR[k]
    def p(s,a,b,y=0):return np.array([a*s.ax+b*s.bx,y,a*s.az+b*s.bz],float)
    def v(s,a,b):return np.array([a*s.ax+b*s.bx,0,a*s.az+b*s.bz],float)
    def f(s,a,b,ds,dn):return F(s.p(a,b),s.v(*ds),s.v(*dn))
A=2048;AT=np.ones((A,A,3),np.float32)*(.5,.4,.2);UV={}
def cella(n,x,y,im):h,w=im.shape[:2];AT[y:y+h,x:x+w]=im;UV[n]=((x+2)/A,(y+2)/A,(x+w-2)/A,(y+h-2)/A)
def lun(seed,n,centro=False):
    im=scena(1024,512,seed,n,arch=not centro)
    if centro:cv2.ellipse(im,(512,300),(150,190),0,0,360,(.20,.32,.58),-1,cv2.LINE_AA);cv2.ellipse(im,(512,300),(150,190),0,0,360,(.93,.80,.45),7,cv2.LINE_AA);figura(im,512,480,360,np.random.default_rng(seed),gesto=1)
    return tessere(im,2,seed)
for i in range(6):cella('l%d'%i,(i%2)*1024,(i//2)*512,lun(200+i*7,(7,8,6,9,6,7)[i],i in(0,4)))
def albero():   # grande albero di Jesse su oro (foto della testata nord)
    im=fondo_oro(512,1024,77)*1.08;e=np.random.default_rng(6);cv2.line(im,(512,512),(512,40),(.36,.26,.12),16,cv2.LINE_AA)
    for r in range(4):
        for s in(-1,1):
            for k in range(3):c=(int(512+s*(110+k*135)),int(430-r*115));cv2.ellipse(im,c,(62,50),0,0,360,(.42,.34,.14),7,cv2.LINE_AA);figura(im,c[0],c[1]+44,84,e)
        figura(im,512,480-r*115,100,e)
    return tessere(im,2,9)
cella('albero',0,1536,albero())
def santo(seed):
    im=fondo_oro(512,256,seed);e=np.random.default_rng(seed);cv2.rectangle(im,(0,470),(256,512),(.25,.38,.22),-1);figura(im,128,480,410,e);cv2.rectangle(im,(6,6),(250,506),(.55,.18,.12),7);return tessere(im,2,seed)
for i in range(4):cella('s%d'%i,1024+i*256,1536,santo(300+i))
def volta(seed):   # i due versanti della botte, figure coi piedi all'imposta; v = lungo l'arco
    e=[tessere(scena(1024,480,seed+k*11,9 if k<2 else 7,arch=k==0),3,k) for k in range(4)];b=np.ones((32,1024,3),np.float32)*(.50,.16,.12);b[:,::16]=(.9,.85,.7);b[12:20]=(.95,.88,.70)
    return np.concatenate([b,e[0][::-1][::-1],b,e[1],b,cv2.rotate(b,cv2.ROTATE_180),cv2.rotate(e[2],cv2.ROTATE_180),b,cv2.rotate(e[3],cv2.ROTATE_180),b],0) if 0 else np.concatenate([e[1],b,e[0],b,b,cv2.rotate(e[2],cv2.ROTATE_180),b,cv2.rotate(e[3],cv2.ROTATE_180)],0)
def volta_uv(im):return cv2.resize(im,(1024,2048),interpolation=cv2.INTER_AREA)
def cupolamos(seed,n,tipo):
    N=1536;im=fondo_oro(N,N,seed)*1.02;e=np.random.default_rng(seed);c=N/2
    P=lambda r,a:(c+r*math.sin(a),c-r*math.cos(a))
    if tipo=='raggi':
        for i in range(n):a=2*pi*(i+.5)/n;cv2.line(im,tuple(int(v) for v in P(120,a)),tuple(int(v) for v in P(330,a)),(.75,.82,.90),12,cv2.LINE_AA);cv2.line(im,tuple(int(v) for v in P(120,a)),tuple(int(v) for v in P(330,a)),(.62,.16,.12),4,cv2.LINE_AA)
    if tipo=='ascensione':
        cv2.circle(im,(int(c),int(c)),175,(.14,.26,.55),-1,cv2.LINE_AA)
        for r,q in((175,8),(140,4),(105,4)):cv2.circle(im,(int(c),int(c)),r,(.86,.80,.55),q,cv2.LINE_AA)
        for i in range(40):x,y=P(e.uniform(70,165),e.uniform(0,6.3));cv2.circle(im,(int(x),int(y)),4,(.95,.88,.60),-1)
        figura(im,c,c+88,185,e,gesto=1)
        for i in range(4):a=pi/4+i*pi/2;x,y=P(205,a);figura(im,x-math.sin(a)*0,y,150,e,ali=True,ang=a+pi)if 0 else figura(im,*P(190,a),165,e,ali=True,ang=-a+0) if 0 else figura(im,*P(335,a),150,e,ali=True,ang=pi-a)
    else:cv2.circle(im,(int(c),int(c)),110,(.20,.32,.58),-1,cv2.LINE_AA);cv2.circle(im,(int(c),int(c)),110,(.90,.82,.55),8,cv2.LINE_AA);figura(im,c,c+88,165,e)
    # giro di figure in piedi, coi piedi verso il bordo
    for i in range(n):
        a=2*pi*i/n;figura(im,*P(585 if tipo!='rada' else 560,a),215 if tipo!='rada' else 250,e,ang=pi-a)
        if tipo=='ascensione':
            b=a+pi/n;cv2.line(im,tuple(int(v) for v in P(585,b)),tuple(int(v) for v in P(430,b)),(.36,.26,.14),7,cv2.LINE_AA);x,y=P(410,b);cv2.circle(im,(int(x),int(y)),34,(.22,.40,.24),-1,cv2.LINE_AA)
    cv2.circle(im,(int(c),int(c)),597,(.24,.38,.22),14,cv2.LINE_AA);cv2.circle(im,(int(c),int(c)),622,(.50,.15,.11),20,cv2.LINE_AA);cv2.circle(im,(int(c),int(c)),622,(.92,.86,.68),4,cv2.LINE_AA)
    for i in range(16):figura(im,*P(762,2*pi*i/16),115,e,ang=pi-2*pi*i/16)
    return tessere(im,3,seed,.08)
def pavimento():
    N=1024;b=venato(N,N,(.80,.76,.70),70,.2);col=[(.55,.24,.20),(.22,.34,.28),(.72,.58,.36),(.88,.84,.76),(.30,.28,.30),(.62,.44,.38)];e=np.random.default_rng(2)
    def tri_(p,c):cv2.fillPoly(b,[np.round(np.array(p)*16).astype(np.int32)],tuple(float(v)*e.uniform(.85,1.12) for v in col[c]),cv2.LINE_AA,4)
    def scacchi(x0,y0,w,h,s,k):
        for i in range(int(w/s)):
            for j in range(int(h/s)):
                x,y=x0+i*s,y0+j*s;c=(i+j)%2
                if k==0:tri_([(x,y),(x+s,y),(x,y+s)],c);tri_([(x+s,y),(x+s,y+s),(x,y+s)],3)
                elif k==1:tri_([(x,y),(x+s,y),(x+s,y+s),(x,y+s)],3);tri_([(x+s/2,y),(x+s,y+s/2),(x+s/2,y+s),(x,y+s/2)],[0,1,2,4][(i*3+j)%4])
                else:tri_([(x,y),(x+s,y),(x+s,y+s),(x,y+s)],[0,3,1,3][(i+j)%4])
    scacchi(0,0,N,64,32,0);scacchi(0,N-64,N,64,32,0);scacchi(0,64,64,N-128,32,1);scacchi(N-64,64,64,N-128,32,1)
    for qx in(0,1):
        for qy in(0,1):
            x0,y0=80+qx*440,80+qy*440;s=424;scacchi(x0,y0,s,s,s/12 if (qx+qy)%2 else s/16,(1,0,2,1)[qx*2+qy]);c=(int(x0+s/2),int(y0+s/2))
            if (qx+qy)%2==0:
                for r,k in((205,3),(188,0),(170,3),(150,1),(120,3),(64,0),(48,4)):cv2.circle(b,c,r,tuple(float(v) for v in col[k]),-1,cv2.LINE_AA)
                for i in range(12):
                    a=i*pi/6;x,y=c[0]+92*math.cos(a),c[1]+92*math.sin(a);cv2.circle(b,(int(x),int(y)),20,tuple(float(v) for v in col[i%3]),-1,cv2.LINE_AA)
    n=rum(N,N,48,81)*.08+rum(N,N,3,82)*.03;return b*(1+n)[...,None]
def scritta():
    im=np.ones((128,1024,3),np.float32)*(.13,.11,.12);e=np.random.default_rng(1);T='SANCTVS MARCVS EVANGELISTA PAX TIBI MARCE EVANGELISTA MEVS ';x=0;im[:14]=(.75,.56,.22);im[-14:]=(.75,.56,.22);q=np.zeros((128,1024),np.uint8);cv2.putText(q,T[:43],(6,82),cv2.FONT_HERSHEY_COMPLEX,1.1,255,3,cv2.LINE_AA);k=(q/255.).astype(np.float32)[...,None];im=im*(1-k)+np.array((.95,.86,.60),np.float32)*k;return tessere(im,2,3,.05)
def intarsio():
    im=np.ones((256,256,3),np.float32)*(.30,.12,.12)
    for i in range(2):
        for j in range(2):
            c=np.array((64+i*128,64+j*128));q=lambda s:np.array([c+(0,-s),c+(s,0),c+(0,s),c+(-s,0)],np.int32);cv2.fillPoly(im,[q(60)],(.88,.84,.76),cv2.LINE_AA);cv2.fillPoly(im,[q(46)],(.16,.26,.42),cv2.LINE_AA);cv2.fillPoly(im,[q(20)],(.80,.62,.30),cv2.LINE_AA)
    return im
def parapetto():
    im=venato(256,512,(.66,.63,.62),93,.25);H=np.zeros((256,512),np.float32)
    for x in range(0,512,128):cv2.rectangle(H,(x+10,16),(x+118,240),1,7);cv2.circle(H,(x+64,128),36,1,6);[cv2.line(H,(x+20,30),(x+108,226),1,4),cv2.line(H,(x+108,30),(x+20,226),1,4)]
    return im*rilievo(cv2.GaussianBlur(H,(0,0),1.3),1.2)
# ---------- vestimenti ----------
def bifacciale():pass
def pilastro(cx,cz):   # quattro sostegni, due ordini di passaggi
    for (sx,sz),(nx,nz) in(((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0))):
        f=F([cx+nx*2.9,0,cz+nz*2.9],[sx,0,sz],[nx,0,nz]);fi=F([cx+nx*.95,0,cz+nz*.95],[-sx,0,-sz],[-nx,0,-nz])
        muro_arco('base','marmog',f,-2.9,2.9,0,YG,0,.95,0,5.4,12);imbotte('base','marmog',f,0,.95,0,5.4,0,-1.95,12);ghiera('base','fregio',f,0,.95,1.22,5.4,.07,12)
        muro_arco('base','oro',f,-2.9,2.9,YG,YV+.02,0,.95,10.1,11.7,12);imbotte('base','oro',f,0,.95,10.1,11.7,0,-1.95,12);ghiera('base','fascia',f,0,.95,1.25,11.7,.05,12)
        muro_arco('base','oro',fi,-.95,.95,5.4,6.6,0,.95,5.4,5.4,8);muro_arco('base','oro',fi,-.95,.95,11.7,12.9,0,.95,11.7,11.7,8)
        box('base','liscia',f,-2.96,2.96,0,.45,0,.16,'abuf');box('base','liscia',f,-2.93,2.93,.45,.6,0,.08,'abuf')
        for y,h,d in((5.15,.25,.07),(YG-.25,.18,.10),(YG-.07,.22,.2),(YV-.25,.14,.08),(YV-.11,.13,.16)):
            for a,b in(((-2.9-d,-.95),(.95,2.9+d)) if y<6 else ((-2.9-d,2.9+d),)):box('base','liscia',f,a,b,y,y+h,0,d,'abudf')
        for q in(-1.93,1.93):   # santi ai lati del passaggio alto
            U=UV['s%d'%int(gr.integers(4))];quad('base','atl',f(q-.55,10.3,.02),f(q+.55,10.3,.02),f(q+.55,12.9,.02),f(q-.55,12.9,.02),f.n,[(U[0],U[3]),(U[2],U[3]),(U[2],U[1]),(U[0],U[1])])
    for y in(6.4,12.7):quad('base','oro',[cx-.95,y,cz-.95],[cx+.95,y,cz-.95],[cx+.95,y,cz+.95],[cx-.95,y,cz+.95],[0,-1,0])
    quad('base','liscia',[cx-2.9,YG+.05,cz-2.9],[cx+2.9,YG+.05,cz-2.9],[cx+2.9,YG+.05,cz+2.9],[cx-2.9,YG+.05,cz+2.9],[0,1,0])
def botte(f,L,tx):   # volta: f ha s = larghezza (centro 0), n = lungo l'asse (da 0 a −L)
    n=22;m=5;Am=arco(0,R,YV,n);C=f(0,YV,-L/2);griglia('base',tx,[[f(a,y,-L*j/m) for a,y in Am] for j in range(m+1)],[[(j/m,1-i/n) for i in range(n+1)] for j in range(m+1)],verso=C)
    for d0,d1 in((0,-.62),(-L+.62,-L)):   # fasce con le scritte
        B_=arco(0,R-.05,YV,n);griglia('base','scritta',[[f(a,y,d) for a,y in B_] for d in(d0,d1)],[[(i/n*4,0 if k==0 else 1) for i in range(n+1)] for k in range(2)],verso=C)
def cupola(cx,cz,tx,H=7.4):
    n=64;O=np.array([cx,YV,cz]);G=[];U=[]
    for i in range(n+1):
        a=2*pi*i/n;m=max(abs(math.sin(a)),abs(math.cos(a)));row=[];u=[];t=((a+pi/4)%(pi/2))/(pi/2)
        for j in range(6):r=R/m+(R-R/m)*j/5;row.append([cx+r*math.sin(a),YV+math.sqrt(max(0,2*R*R-r*r)),cz+r*math.cos(a)]);u.append((cx+r*math.sin(a),r))
        G.append(row);U.append([((q[0][0] if 0 else (i/n*24)),-k*.35) for k,q in enumerate(u)] if 0 else [(row[k][0]/4,row[k][2]/4) for k in range(6)])
    griglia('base','oro',G,U,verso=(cx,YV+3,cz))
    for q in range(4):   # evangelista nel pennacchio
        a=pi/4+q*pi/2;U=UV['s%d'%q];w=[]
        for da,rr in((-1,7.25),(1,7.25),(1,8.4),(-1,8.4)):
            k=a+da*.62/rr*1.15;y=YV+math.sqrt(2*R*R-rr*rr);w.append([cx+(rr-.06)*math.sin(k),y-.05,cz+(rr-.06)*math.cos(k)])
        nn=np.array([cx,YV+1,cz])-w[0];quad('base','atl',w[3],w[2],w[1],w[0],nn,[(U[0],U[3]),(U[2],U[3]),(U[2],U[1]),(U[0],U[1])])
    y0=YV+R;giro('base','liscia',[cx,y0-.1,cz],[(R,0),(R-.22,.08),(R-.25,.25),(R,.3)],n,fuori=-1);P=[(R,0),(R,.9),(R,1.75)];P+=[(R*math.cos(t),1.75+(H-1.75)*math.sin(t)) for t in np.linspace(.12,pi/2-.001,13)]
    L=[0];[L.append(L[-1]+math.hypot(b[0]-a[0],b[1]-a[1])) for a,b in zip(P,P[1:])];S=L[-1];Am=np.linspace(0,2*pi,n+1);griglia('base',tx,[[[cx+r*math.sin(a),y0+.2+y,cz+r*math.cos(a)] for a in Am] for r,y in P],[[(.5+.5*(1-l/S)*math.sin(a),.5+.5*(1-l/S)*math.cos(a)) for a in Am] for l in L],verso=(cx,y0+1,cz))
    for i in range(16):
        a=2*pi*(i+.5)/16;f=F([cx+(R-.07)*math.sin(a),0,cz+(R-.07)*math.cos(a)],[-math.cos(a),0,math.sin(a)],[-math.sin(a),0,-math.cos(a)]);lunetta('base','luce',f,0,.40,y0+1.45,0,(0,0,1,1),8,y0+.55);ghiera('base','fascia',f,0,.40,.58,y0+1.45,.05,8)
        for s in(-1,1):box('base','liscia',f,*sorted((s*.4,s*.52)),y0+.55,y0+1.45,0,.05,'abf')
def finestra(f,c,w,y0,yi):
    lunetta('base','luce',f,c,w,yi,.03,(0,0,1,1),8,y0);ghiera('base','fascia',f,c,w,w+.25,yi,.07,8)
    for s in(-1,1):box('base','liscia',f,*sorted((c+s*w,c+s*(w+.16))),y0,yi,0,.07,'abf')
def parete_fondo(f,L0,L1,cell,porta=False,n_fin=3):
    """parete di fondo: marmi fino alla passerella, lunettone a mosaico sotto la volta (centro 0)"""
    k=max(1,round((L1-L0)/1.5))
    for i in range(k):
        for j_ in range(6):
            a,b=L0+(L1-L0)*i/k,L0+(L1-L0)*(i+1)/k;y,z=YG*j_/6,YG*(j_+1)/6
            if porta and a>-1.7 and b<1.7 and y<4.6:continue
            quad('base','marmor' if (j_ in(1,2,3) and i%4 in(1,2)) else 'marmog',f(a,y),f(b,y),f(b,z),f(a,z),f.n)
    for y,h,d in((0,.5,.15),(YG-.25,.18,.10),(YG-.07,.22,.24)):
        for a,b in(((L0,-1.7),(1.7,L1)) if porta and y<1 else ((L0,L1),)):box('base','liscia',f,a,b,y,y+h,0,d,'udf')
    k=6
    for i in range(k):quad('base','oro',f(-R+2*R*i/k,YG),f(-R+2*R*(i+1)/k,YG),f(-R+2*R*(i+1)/k,YV),f(-R+2*R*i/k,YV),f.n)
    lunetta('base','atl',f,0,R,YV,.02,UV[cell],22,YV-.6 if n_fin else 10.2)
    for i in range(n_fin):c=(i-(n_fin-1)/2)*2.7;finestra(f,c,.55,10.4,12.2)
def passerella(f,L):   # arcata con due colonne e la passerella; f: s da −6,5 a 6,5, n verso il centro
    s3=2*R/3
    for i in range(3):
        c=-R+s3*(i+.5);r=s3/2-.42
        for g,sg in((f,0),(F(f(0,0,-.95),-f.s,-f.n),1)):muro_arco('base','marmog',g,(c if not sg else -c)-s3/2,(c if not sg else -c)+s3/2,6.1,YG,c if not sg else -c,r,6.1,6.15,14);ghiera('base','fascia',g,c if not sg else -c,r,r+.28,6.15,.06,14)
        imbotte('base','oro',f,c,r,6.1,6.15,0,-.95,14,piedi=False)
        for a,b in((c-s3/2,c-r),(c+r,c+s3/2)):quad('base','liscia',f(a,6.1),f(b,6.1),f(b,6.1,-.95),f(a,6.1,-.95),[0,-1,0])
    for i in(-1,1):
        p=f(i*s3/2,0,-.475);TINT[:]=(1,.90,.80) if i>0 else (.92,.90,.92);giro('base','liscia',p,[(.62,0),(.62,.28),(.52,.36),(.54,.5),(.43,.6)],14);TINT[:]=(1,.90,.80) if i>0 else (.92,.9,.92);giro('base','colonna',p,[(.42,.6),(.42,2.5),(.37,4.95)],14);TINT[:]=[1,1,1]
        capitello([p[0],4.95,p[2]],.36,1.05)
    quad('base','liscia',f(-R,YG),f(R,YG),f(R,YG,-.95),f(-R,YG,-.95),[0,1,0])
    for g in(f,F(f(0,0,-.95),-f.s,-f.n)):box('base','liscia',g,-R,R,YG-.2,YG+.12,0,.16,'udf');box('base','parapetto',g,-R,R,YG+.12,YG+1.0,-.05,.04,'fr');box('base','liscia',g,-R,R,YG+1.0,YG+1.12,-.09,.08,'udfr')
def capitello(c,r,h):   # corinzio bizantino con le foglie
    x,y,z=c;giro('base','capit',[x,y,z],[(r*1.02,0),(r*1.14,.05*h),(r*1.02,.1*h),(r*1.12,.45*h),(r*1.35,.72*h),(r*1.62,.88*h)],14,ku=2);box('base','liscia',F([x,0,z],[1,0,0],[0,0,1]),-r*1.55,r*1.55,y+.86*h,y+h,-r*1.55,r*1.55,'abudfr')
    for row,(yy,hh,o) in enumerate(((.06,.42,0),(.34,.48,.5))):
        for i in range(8):
            a=2*pi*(i+o)/8;w=r*.36;P=[]
            for t,q in((0,1.06),(.5,1.22),(.85,1.46),(.98,1.66),(.86,1.74)):P.append([[x+(r*q)*math.sin(a)+s*w*(1-t*.55)*math.cos(a),y+(yy+hh*t)*h,z+(r*q)*math.cos(a)-s*w*(1-t*.55)*math.sin(a)] for s in(-1,0,1)])
            griglia('det','liscia',P,None,verso=(x+9*math.sin(a),y+h,z+9*math.cos(a)))
# ---------- le quattro braccia ----------
for sx in(-1,1):
    for sz in(-1,1):pilastro(sx*9.4,sz*9.4)
VT=['volta0','volta1','volta0','volta1']
for k in range(4):
    b=Br(k)
    for s in(-1,1):p=b.p(s*9.4,D+9.4);pilastro(p[0],p[2])
    botte(b.f(0,Q,(-1,0),(0,1)) if 0 else F(b.p(0,Q),b.v(1,0),b.v(0,1)),Q-R,VT[k]);botte(F(b.p(0,FI),b.v(1,0),b.v(0,1)),Q-R,VT[(k+1)%4])
    for s in(-1,1):
        botte(F(b.p(s*Q,D),b.v(0,1),b.v(s,0)),Q-R,VT[(k+(s>0))%4]);passerella(F(b.p(s*R,D),b.v(0,1),b.v(-s,0)),2*R)
        f=F(b.p(s*Q,D),b.v(0,1),b.v(-s,0));parete_fondo(f,-Q+R if 0 else -Q,Q,'l%d'%((k*2+(s>0)+1)%6))
    if k!=2:
        parete_fondo(F(b.p(0,FI),b.v(1,0),b.v(0,-1)),-Q,Q,['l0','l3','','albero'][k],porta=k==0,n_fin=0 if k==3 else 3)
        for s in(-1,1):   # sopra le campate d'angolo
            f=F(b.p(s*9.4,FI-.02),b.v(1,0),b.v(0,-1));quad('base','oro',f(-2.9,YG),f(2.9,YG),f(2.9,YV),f(-2.9,YV),f.n)
cupola(0,0,'cupola0',8.0);cupola(0,D,'cupola1');cupola(0,-D,'cupola1');cupola(D,0,'cupola2');cupola(-D,0,'cupola2')
# portale interno, controfacciata
f=F([0,0,FI],[1,0,0],[0,0,-1]);muro_arco('base','marmog',f,-1.7,1.7,0,4.66,0,1.25,0,3.0,10);imbotte('base','liscia',f,0,1.25,0,3.0,0,-.5,10);quad('base','legno',f(-1.25,0,-.5),f(1.25,0,-.5),f(1.25,4.3,-.5),f(-1.25,4.3,-.5),f.n);ghiera('base','fregio',f,0,1.25,1.65,3.0,.1,12)
for i in range(4):
    for j_ in range(3):box('base','legno',f,-1.1+i*.56,-.62+i*.56,.3+j_*.95,1.1+j_*.95,-.5,-.45,'abudf')
# pavimento
def suolo(x0,x1,z0,z1,y=0,m='pavimento',st=1.5):
    nx,nz=round((x1-x0)/st),round((z1-z0)/st);griglia('base',m,[[[x0+(x1-x0)*i/nx,y,z0+(z1-z0)*j_/nz] for i in range(nx+1)] for j_ in range(nz+1)],[[((x0+(x1-x0)*i/nx)/6.5+.5,(z0+(z1-z0)*j_/nz)/6.5) for i in range(nx+1)] for j_ in range(nz+1)],verso=(0,99,0))
suolo(-Q,Q,Q,FI);suolo(-FI,FI,-Q,Q);suolo(-Q,Q,-FI,-Q)
# ---------- presbiterio e iconostasi ----------
z0=-7.0;fz=F([0,0,z0],[1,0,0],[0,0,1]);suolo(-R,R,-FI,z0,1.05,'marmog');box('base','liscia',fz,-R,R,.92,1.06,-.5,.12,'udf')
for i in range(5):box('base','liscia',fz,-1.5,1.5,0,1.05-i*.21,i*.34,(i+1)*.34,'abuf')
for s in(-1,1):box('base','intarsio',fz,*sorted((s*1.5,s*R)),.12,.92,-.4,0,'f');box('base','liscia',fz,*sorted((s*1.5,s*R)),0,.12,-.4,.1,'uf');box('base','marmor',fz,*sorted((s*1.5,s*R)),1.06,1.95,-.12,.04,'abufr')
CI=[(.36,.42,.40),(.55,.30,.28),(.40,.40,.46),(.62,.58,.52)]
for i,x in enumerate((-6.0,-4.4,-2.85,-1.45,1.45,2.85,4.4,6.0)):
    box('base','intarsio',fz,x-.24,x+.24,1.06,2.0,-.26,.2,'abuf');TINT[:]=CI[i%4];giro('base','colonna',[x,2.0,z0-.03],[(.24,0),(.24,.08),(.175,.16),(.165,1.4),(.15,2.55)],12);TINT[:]=[1,1,1];capitello([x,4.55,z0-.03],.145,.42)
box('base','liscia',fz,-R,R,4.97,5.12,-.32,.26,'udfr');box('base','intarsio',fz,-R,R,5.12,5.55,-.24,.2,'fr');box('base','liscia',fz,-R,R,5.55,5.74,-.36,.32,'udfr')
TINT[:]=(.50,.38,.28)
for i in range(7):
    for s in(-1,1):
        x=s*(.95+i*.86)
        if abs(x)<6.4:box('base','liscia',fz,x-.2,x+.2,5.74,5.98,-.22,.18,'abuf');statua('base','liscia',(x,5.98,z0-.02),1.38,ang=.25*math.sin(i*3+s),n=8)
TINT[:]=[1,1,1]
giro('base','bronzo',[0,5.74,z0],[(.42,0),(.36,.2),(.18,.5),(.12,.7)],10);box('base','argento',fz,-.07,.07,6.4,9.0,-.05,.05,'abufr');box('base','argento',fz,-.85,.85,7.75,7.9,-.05,.05,'abudfr')
for x,y in((-.9,7.82),(.9,7.82),(0,9.1)):ell('base','argento',(x,y,z0),(.2,.2,.1),8,5)
TINT[:]=(.62,.48,.36);statua('det','liscia',(0,6.75,z0+.1),1.45,braccio=0,n=8);TINT[:]=[1,1,1];tubo('det','liscia',[(-.75,7.98,z0+.12),(0,7.75,z0+.12),(.75,7.98,z0+.12)],.05,5)
# altare maggiore col ciborio, pala d'oro
for x in(-1.7,1.7):
    for z in(-17.4,-20.8):TINT[:]=(.95,.88,.76);giro('base','colonna',[x,1.05,z],[(.24,0),(.24,.1),(.18,.2),(.17,3.2)],10);TINT[:]=[1,1,1];capitello([x,4.25,z],.17,.45)
fc=F([0,0,-19.1],[1,0,0],[0,0,1]);box('base','marmor',fc,-2.1,2.1,4.7,5.3,-2.1,2.1,'abudfr');box('base','liscia',fc,-1.3,1.3,1.05,2.1,-.6,.6,'abuf');quad('base','atl',fc(-1.7,2.2,-1.3),fc(1.7,2.2,-1.3),fc(1.7,4.1,-1.3),fc(-1.7,4.1,-1.3),fc.n,[(UV['l4'][0],UV['l4'][3]),(UV['l4'][2],UV['l4'][3]),(UV['l4'][2],UV['l4'][1]),(UV['l4'][0],UV['l4'][1])]);box('base','oro',fc,-1.85,1.85,2.05,4.25,-1.4,-1.33,'abudf')
# abside col catino d'oro e il Cristo
n=20;ra=6.2;An=np.linspace(0,pi,n+1);W=lambda a,y,r=ra:[-r*math.cos(a),y,-FI-r*math.sin(a)*.95];Y=[1.05,3.2,5.3,7.4,9.3]
griglia('base','marmog',[[W(a,y) for a in An] for y in Y],[[(a*ra/4.4,-y/4.4) for a in An] for y in Y],verso=(0,5,-FI));griglia('base','oro',[[W(a,y) for a in An] for y in(9.3,11,12.9)],[[(a*ra/4,-y/4) for a in An] for y in(9.3,11,12.9)],verso=(0,11,-FI))
griglia('base','atl',[[[-ra*math.cos(a)*math.cos(t) if 0 else -ra*math.cos(a)*1.0*math.sqrt(1-(t/ (pi/2))**2*0)*math.cos(t),12.9+ra*math.sin(t),-FI-ra*.95*math.sin(a)*math.cos(t)] for a in An] for t in np.linspace(0,pi/2,9)],[[(UV['l0'][0]+(UV['l0'][2]-UV['l0'][0])*(.5+(i/n-.5)*(.45+.55*math.cos(t))),UV['l0'][3]+(UV['l0'][1]-UV['l0'][3])*(t/(pi/2))) for i in range(n+1)] for t in np.linspace(0,pi/2,9)],verso=(0,13,-FI))
for a in(.9,pi/2,pi-.9):q=np.array(W(a,0,ra-.05));f=F(q,[-math.sin(a),0,math.cos(a)],[math.cos(a),0,math.sin(a)]);finestra(f,0,.55,9.9,11.6)
ft=F([0,0,-FI],[1,0,0],[0,0,1]);muro_arco('base','oro',ft,-R,R,12.9,YV+.01,0,ra,12.9,12.9,18);muro_arco('base','oro',ft,-R,R,YV,lambda s:YV+math.sqrt(max(0,R*R-s*s)),0,.01,YV,YV,2) if 0 else None
for (a,y),(c_,z) in zip(arco(0,R,YV,20),arco(0,R,YV,20)[1:]):
    lo=lambda s:12.9+math.sqrt(max(0,ra*ra-min(abs(s),ra)**2));quad('base','oro',ft(a,min(lo(a),y)),ft(c_,min(lo(c_),z)),ft(c_,z),ft(a,y),ft.n)
for s in(-1,1):box('base','marmog',ft,*sorted((s*(ra-.02),s*R)),0,YV,-.1,0,'f')
for s in(-1,1):   # fondo delle cappelle ai lati dell'abside
    f=F([s*9.4,0,-FI],[1,0,0],[0,0,1]);quad('base','marmog',f(-2.9,0),f(2.9,0),f(2.9,YG),f(-2.9,YG),f.n);quad('base','oro',f(-2.9,YG),f(2.9,YG),f(2.9,YV),f(-2.9,YV),f.n)
# ---------- pulpiti ----------
def pulpito(cx,cz,doppio):
    n=8;V=lambda r,i:(cx+r*math.sin(2*pi*(i+.5)/n),cz+r*math.cos(2*pi*(i+.5)/n))
    def giroA(m,r,y0,y1,nd='base'):
        for i in range(n):a,b=V(r,i),V(r,i+1);c=np.array([(a[0]+b[0])/2-cx,0,(a[1]+b[1])/2-cz]);quad(nd,m,[a[0],y0,a[1]],[b[0],y0,b[1]],[b[0],y1,b[1]],[a[0],y1,a[1]],c)
    def disco(r,y,up):
        for i in range(n):a,b=V(r,i),V(r,i+1);tri('base','liscia',[[cx,y,cz],[a[0],y,a[1]],[b[0],y,b[1]]],None,[0,up,0])
    giroA('liscia',1.55,0,.35);disco(1.55,.35,1)
    for i in range(n):x,z=V(1.22,i);TINT[:]=CI[i%4];giro('base','colonna',[x,.35,z],[(.15,0),(.11,.1),(.105,1.9)],8);TINT[:]=[1,1,1];capitello([x,2.25,z],.10,.3)
    giroA('liscia',1.5,2.55,2.72);disco(1.5,2.55,-1);TINT[:]=(.45,.62,.52) if doppio else (.62,.36,.38);giroA('marmor',1.42,2.72,3.75);TINT[:]=[1,1,1];giroA('liscia',1.52,3.75,3.9);disco(1.52,3.9,1)
    if doppio:
        for i in range(n):x,z=V(1.05,i);TINT[:]=(.62,.36,.32);giro('base','colonna',[x,3.9,z],[(.1,0),(.085,.1),(.08,1.7)],7);TINT[:]=[1,1,1];capitello([x,5.6,z],.08,.22)
        giroA('liscia',1.3,5.82,6.0);disco(1.3,5.82,-1);TINT[:]=(.74,.80,.78);giro('base','argento',[cx,6.0,cz],[(1.2,0),(1.22,.3),(1.05,.85),(.7,1.25),(.3,1.5),(.06,1.6),(.05,2.1)],20,k=lambda a:1+.03*abs(math.sin(6*a)));TINT[:]=[1,1,1]
pulpito(-5.0,-5.2,True);pulpito(5.0,-5.2,False)
# edicola col tetto a cono bianco (foto della navata)
ex,ez=-5.55,24.0
for i in range(6):
    a=2*pi*i/6;x,z=ex+.85*math.sin(a),ez+.85*math.cos(a);TINT[:]=CI[(i+1)%4];giro('base','colonna',[x,.9,z],[(.13,0),(.10,.1),(.095,1.6)],8);TINT[:]=[1,1,1];capitello([x,2.5,z],.09,.3)
giro('base','marmor',[ex,0,ez],[(1.12,0),(1.12,.75),(1.2,.78),(1.2,.9),(0,.9)],6);giro('base','liscia',[ex,2.8,ez],[(1.0,0),(1.05,.3),(1.2,.36),(1.2,.5),(1.02,.55)],6);giro('base','liscia',[ex,3.35,ez],[(1.05,0),(.55,1.1),(.1,2.0),(.12,2.1),(.05,2.3)],6)
# ---------- lampadario a croce coi bicchieri rossi, sfera traforata, lampade ----------
lx,lz=0,16.2;tubo('base','bronzo',[(lx,28,lz),(lx,9.9,lz)],.025,4);ell('base','bronzo',(lx,10.4,lz),(.52,.52,.52),14,9);tubo('base','bronzo',[(lx,9.9,lz),(lx,6.9,lz)],.05,5)
for i in range(4):
    a=i*pi/2;s,c=math.sin(a),math.cos(a);tubo('base','bronzo',[(lx,8.0,lz),(lx+1.7*s,8.0,lz+1.7*c),(lx+2.0*s,8.45,lz+2.0*c),(lx+1.7*s,8.8,lz+1.7*c),(lx+1.45*s,8.5,lz+1.45*c)],.055,5)
    for r in(.5,.95,1.4,1.75):
        for y in(7.98,):
            for q in(-1,1):x,z=lx+r*s+q*.16*c,lz+r*c-q*.16*s;giro('base','rossol',[x,y,z],[(.03,-.1),(.085,.02),(.10,.18)],7)
    for y,r in((7.2,.75),(8.7,.55),(9.2,.3)):x,z=lx+r*s,lz+r*c;giro('base','rossol',[x,y,z],[(.03,-.1),(.085,.02),(.10,.18)],7);tubo('base','bronzo',[(lx,y,lz),(x,y-.05,z)],.02,4)
LAMP=[]
for k in range(4):
    b=Br(k)
    for s in(-1,1):
        for bb in(D-2*R/3+.0,D+2*R/3):
            p=b.p(s*5.7,bb,4.1);tubo('det','bronzo',[p+[0,4.6,0],p+[0,.35,0]],.012,3);giro('base','argento',p,[(.02,-.28),(.12,-.12),(.17,.06),(.10,.2),(.13,.3)],8);giro('base','rossol',p,[(.075,.2),(.08,.36)],6);LAMP.append(p+[0,.3,0])
# sedie rosse pieghevoli, transenne
def sedia(x,z,a=0):
    s,c=math.sin(a),math.cos(a);W=lambda u,y,v:np.array([x+u*c+v*s,y,z-u*s+v*c]);f=F(W(0,0,0),W(1,0,0)-W(0,0,0),W(0,0,1)-W(0,0,0))
    box('sedie','velluto',f,-.22,.22,.43,.47,-.2,.2,'abudfr');quad('sedie','velluto',f(-.22,.66,.235),f(.22,.66,.235),f(.22,.90,.25),f(-.22,.90,.25),f.n);quad('sedie','velluto',f(-.22,.66,.22),f(.22,.66,.22),f(.22,.90,.235),f(-.22,.90,.235),-f.n)
    for q in(-.23,.23):
        for p0,p1 in(((q,0,-.22),(q,.45,.2)),((q,0,.24),(q,.45,-.2)),((q,.45,.2),(q,.92,.25))):
            a_,b_=f(p0[0],p0[1],p0[2]),f(p1[0],p1[1],p1[2]);o=f.s*.012;h=np.array([0,0,0])+f.n*.014
            for w in(o,h):
                quad('sedie','scuro',a_-w,b_-w,b_+w,a_+w,np.cross(b_-a_,w));quad('sedie','scuro',a_-w,b_-w,b_+w,a_+w,-np.cross(b_-a_,w))
for r in range(9):
    for q in range(7):
        for s in(-1,1):sedia(s*(1.55+q*.52),12.9+r*1.0)
# guscio scuro attorno: se resta una fessura non si vede fuori
for f,w,y1 in((F([0,0,33],[1,0,0],[0,0,-1]),34,32),(F([0,0,-40],[1,0,0],[0,0,1]),34,32),(F([33,0,0],[0,0,1],[-1,0,0]),42,32),(F([-33,0,0],[0,0,1],[1,0,0]),42,32)):quad('base','guscio',f(-w,-.4),f(w,-.4),f(w,y1),f(-w,y1),f.n)
quad('base','guscio',[-34,31,-41],[34,31,-41],[34,31,34],[-34,31,34],[0,-1,0]);quad('base','guscio',[-34,-.2,-41],[34,-.2,-41],[34,-.2,34],[-34,-.2,34],[0,1,0])
# ---------- texture, luce, scrittura ----------
if __name__=='__main__':
    piatta=lambda *c:np.ones((16,16,3),np.float32)*c
    N=1024;vm=np.ones((N,N,3),np.float32)*(.60,.61,.625);Y,X=np.mgrid[0:N,0:N].astype(np.float32)
    w=cv2.resize(rum(256,64,16,51),(N,N),interpolation=cv2.INTER_CUBIC);w2=cv2.resize(rum(512,128,16,52),(N,N),interpolation=cv2.INTER_CUBIC)
    for fr,am,c_ in((3,.24,(.84,.84,.85)),(5,.16,(.40,.41,.46)),(9,.13,(.78,.77,.76))):k=(np.exp(-np.abs(np.sin((X*.35+Y*.10)*2*pi/N*fr+w*2.4+w2*.9+fr))*4.5)*am)[...,None];vm=vm*(1-k)+np.array(c_,np.float32)*k
    vm*=(1+w*.07+rum(N,N,64,53)*.05)[...,None];vm[:,256:512]=vm[:,:256][:,::-1];vm[:,768:]=vm[:,512:768][:,::-1]*.95
    for x in range(0,N,256):vm[:,x:x+3]*=.6
    for y in(0,512):vm[y:y+4]*=.6
    vm=cv2.GaussianBlur(vm.astype(np.float32),(0,0),1.2)
    TEX=dict(atl=AT,marmog=vm,marmor=venato(512,512,(.60,.42,.36),58,.42,.15,(.86,.78,.70))*(1+rum(512,512,16,59)*.10)[...,None],liscia=venato(256,256,(.84,.80,.74),40,.10),oro=tessere((fondo_oro(1024,1024,90)*.6+ORO*.36),4,5,.13),pavimento=pavimento()*.58+np.array((.60,.55,.49),np.float32)*.36,scritta=scritta(),fascia=tessere(fregio(512,128,3,(.86,.70,.36),(.14,.22,.36)),2,4,.08),fregio=fregio(512,128,2,(.86,.80,.70),(.50,.42,.34)),parapetto=parapetto(),intarsio=intarsio(),
        colonna=venato(512,256,(.80,.74,.68),45,.40,.75,(.52,.44,.40)),volta0=volta_uv(volta(500)),volta1=volta_uv(volta(640)),cupola0=cupolamos(1,16,'ascensione'),cupola1=cupolamos(2,12,'raggi'),cupola2=cupolamos(3,6,'rada'),
        legno=venato(64,64,(.20,.13,.08),3,.3),scuro=piatta(.10,.09,.09),luce=piatta(1,.99,.95),velluto=piatta(.46,.09,.13),bronzo=piatta(.26,.20,.13),argento=piatta(.62,.60,.56),guscio=piatta(.13,.09,.05),rossol=piatta(.55,.035,.03))
    TEX['volta1']=TEX['volta1'][::1];c=np.ones((128,256,3),np.float32)*(.84,.76,.60);TEX['capit']=c
    suddividi(('base',),2.3,('luce','rossol','guscio'));ray=raggi(escludi=('luce','guscio'),nodi=('base','sedie'));LU=[]
    for cx,cz in((0,0),(0,D),(0,-D),(D,0),(-D,0)):
        for i in range(8):a=2*pi*(i+.5)/8;LU.append(((cx+5.2*math.sin(a),21.9,cz+5.2*math.cos(a)),26,(1,.98,.94)))
    for k in range(4):
        b=Br(k)
        for s in(-1,1):LU.append((b.p(s*(Q-1),D,11.4),34,(1,.97,.92)));LU.append((b.p(s*5.2,D-6,8.8),13,(1,.80,.52)));LU.append((b.p(s*5.2,D+6,8.8),13,(1,.80,.52)))
        if k in(0,1):LU.append((b.p(0,FI-1.2,11.4),44,(1,.97,.92)))
    for p in LAMP:LU.append((p,3.,(1,.70,.42)))
    LU+=[((0,8.5,16.2),16,(1,.72,.45)),((0,8,-14),40,(1,.86,.58)),((0,10.5,-FI-1),60,(1,.88,.60)),((0,9,-22),34,(1,.86,.58)),((3,6.6,-9),14,(1,.8,.55)),((-3,6.6,-9),14,(1,.8,.55)),((-FI+2.5,4,0),20,(1,.70,.36)),((-FI+4,9,5),24,(1,.74,.40)),((-FI+4,9,-5),24,(1,.74,.40)),((0,3.2,FI-2),10,(1,.8,.55))]
    def colore(nd,m,P,N):
        if m in('luce','rossol','guscio'):return np.ones((len(P),3))
        i,inv=unici(P,N);p,nn=P[i],N[i];K=np.ones(len(P));a=np.maximum(ao(ray,p,nn,7.,40),ao(ray,p,nn,7.,40,.27)*.85);L=a[:,None]*np.array([.20,.175,.145])
        for (q,I,c) in LU:
            d=np.asarray(q)-p;r=np.linalg.norm(d,axis=1);u=d/r[:,None];w=np.clip((u*nn).sum(1)*.8+.2,0,1)*I/(r*r+5.);ok=np.where(w>.006)[0]
            if len(ok):v=np.zeros(len(p));v[ok]=np.maximum((dist(ray,p[ok]+nn[ok]*.05,u[ok])>r[ok]-.35)*1.,(dist(ray,p[ok]+nn[ok]*.27,u[ok])>r[ok]-.55)*.85);L+=(w*v)[:,None]*np.array(c)
        g=1.5 if m in('oro','atl','scritta','fascia') or m.startswith(('volta','cupola')) else 1.35
        return (1-np.exp(-L*g))[inv]
    kb.scrivi('sanmarco-dentro.glb',('base','det','sedie'),TEX,colore,dict(cupola0=82,cupola1=80,cupola2=78,volta0=80,volta1=80,pavimento=82,atl=84),('N',))
