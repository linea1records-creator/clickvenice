"""Facciate dei palazzi del Canal Grande (dalle 4 foto di Pietro): gotico fiorito, gotico in mattoni, marmo coi tondi, rinascimentale bianco.
Ogni stile = una tavola di 17,4 x 17,4 m a quattro ordini (terra 4,2 / nobile 5,2 / secondo 4,8 / attico 3,2), larga a colonne: Q spigolo, P muro, S finestra, D muro ornato,
C polifora di quattro archi col portale sotto, T finestra coi teli o chiusa, F finestra dei fianchi. Si disegna come rilievo (altezza in metri + colore + materiale), da li' escono
colore con l'ombra del cielo gia' dentro e normali. Uscita: gtvenice/palazzi.webp (2048, alfa: 255 pietra, 191 intonaco da tingere, 128 vetro) e palazzi-n.webp (1024).
python3 palazzi.py [uscita]"""
import sys, math, numpy as np, cv2, cairocffi as cairo
S=17.4; N=2048; PM=N/S                     # si lavora a 2048 per stile, si salva a 1024
LV=[0,4.2,9.4,14.2,17.4]
COL={'Q':(0,.6),'P':(.6,1.4),'S':(1.4,4.0),'D':(4.0,5.8),'C':(5.8,11.0),'T':(11.0,13.6),'F':(13.6,16.2)}
rs=np.random.RandomState
def noise(seed,sc,n=N,oct=4,ax=1.,ay=1.):
    r=rs(seed);o=np.zeros((n,n),np.float32);a=1;t=0
    for k in range(oct):
        g=max(2,int(n/(sc*PM)*2**k));gx=max(2,int(g/ax));gy=max(2,int(g/ay))
        o+=a*cv2.resize(r.rand(gy,gx).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC);t+=a;a*=.5
    return o/t
def hx(c): c=c.lstrip('#');return np.array([int(c[i:i+2],16)/255 for i in(0,2,4)],np.float32)
class Tav:
    def __init__(s,seed):
        s.H=np.zeros((N,N),np.float32);s.A=np.zeros((N,N,3),np.float32);s.M=np.zeros((N,N),np.uint8);s.seed=seed;s.r=rs(seed)   # M: 0 pietra 1 intonaco 2 vetro
        s.n1=noise(seed+1,.25);s.n2=noise(seed+2,1.6);s.n3=noise(seed+3,.05,oct=2);s.vein=np.abs(noise(seed+4,.9,oct=5)-.5)
    def mask(s,f,stroke=0):
        su=cairo.ImageSurface(cairo.FORMAT_A8,N,N);c=cairo.Context(su);c.scale(PM,-PM);c.translate(0,-S);f(c)
        if stroke:c.set_line_width(stroke);c.stroke()
        else:c.fill()
        b=np.frombuffer(su.get_data(),np.uint8).reshape(N,su.get_stride())[:,:N];return b.astype(np.float32)/255
    def put(s,m,h,col,mat=0,round=0,var=.10,add=False,dome=False):
        """m maschera, h quota (add = sopra quello che c'e'), round = smusso in metri"""
        ys,xs=np.where(m>.02)
        if len(ys)==0:return
        y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;q=(slice(y0,y1),slice(x0,x1));m=m[q];hh=np.full(m.shape,h,np.float32)
        if round:
            pad=cv2.copyMakeBorder((m>.5).astype(np.uint8),1,1,1,1,cv2.BORDER_CONSTANT,value=0);d=cv2.distanceTransform(pad,cv2.DIST_L2,5)[1:-1,1:-1]/PM;t=np.clip(d/round,0,1);hh=hh-round*(1-np.sqrt(np.clip(1-(1-t)**2,0,1)))*(1 if not dome else 1.6)
        if add:hh=hh+s.H[q]
        k=(1+(s.n1[q]-.5)*var*2+(s.n2[q]-.5)*var*1.6)[...,None];c=col[q] if isinstance(col,np.ndarray) and col.ndim==3 else hx(col)*k
        a=m[...,None];s.A[q]=s.A[q]*(1-a)+c*a;s.H[q]=np.where(m>.5,hh,s.H[q]);s.M[q]=np.where(m>.5,mat,s.M[q])
    def rect(s,x0,y0,x1,y1,h,col,**k): s.put(s.mask(lambda c:c.rectangle(x0,y0,x1-x0,y1-y0)),h,col,**k)
    def circ(s,x,y,r,h,col,**k): s.put(s.mask(lambda c:c.arc(x,y,r,0,7)),h,col,**k)
    def ring(s,x,y,r,w,h,col,**k): s.put(s.mask(lambda c:c.arc(x,y,r,0,7),w),h,col,round=w/2,**k)
# ---------- archi
def tondo(c,x,y0,ys,w):
    c.move_to(x-w/2,y0);c.line_to(x-w/2,ys);c.arc_negative(x,ys,w/2,math.pi,0);c.line_to(x+w/2,y0);c.close_path()
def ogiva(c,x,y0,ys,w,k=1.):      # arco inflesso veneziano
    a=w/2;t=ys+a*1.72*k
    c.move_to(x-a,y0);c.line_to(x-a,ys);c.curve_to(x-a,ys+a*.72*k,x-a*.30,ys+a*.92*k,x,t);c.curve_to(x+a*.30,ys+a*.92*k,x+a,ys+a*.72*k,x+a,ys);c.line_to(x+a,y0);c.close_path()
def trilobo(c,x,y0,ys,w,k=1.):    # vuoto trilobato dentro l'arco inflesso
    a=w/2
    c.rectangle(x-a,y0,w,ys-y0+a*.16);c.fill();c.arc(x-a*.50,ys+a*.14,a*.50,0,7);c.fill();c.arc(x+a*.50,ys+a*.14,a*.50,0,7);c.fill()
    c.move_to(x-a*.46,ys+a*.1);c.line_to(x-a*.46,ys+a*.72*k);c.curve_to(x-a*.46,ys+a*1.10*k,x-a*.13,ys+a*1.18*k,x,ys+a*1.56*k);c.curve_to(x+a*.13,ys+a*1.18*k,x+a*.46,ys+a*1.10*k,x+a*.46,ys+a*.72*k);c.line_to(x+a*.46,ys+a*.1);c.close_path()
def quadri(c,x,y,r,rot=0):
    for i in range(4):
        t=i*math.pi/2+rot;c.new_sub_path();c.arc(x+math.cos(t)*r*.47,y+math.sin(t)*r*.47,r*.45,0,7)
    c.new_sub_path();c.arc(x,y,r*.3,0,7)
PIE='#e9e3d6';PIE2='#d8d0c0';VET='#1b2126';FER='#23211f';LEG='#5a3a24'
def vetro(t,m,x0,x1,y0,y1,h=-.42,tenda=0,ante=True):
    """vetro con telaio di legno e, a volte, tende chiare dietro"""
    c=np.zeros((N,N,3),np.float32);yy=(S-(np.arange(N)+.5)/PM)[:,None];f=np.clip((yy-y0)/(y1-y0),0,1);c[:]=hx(VET)*(1+.7*f[...,None]);c*=(1+(t.n2-.5)*.6)[...,None]
    if tenda:
        xx=((np.arange(N)+.5)/PM)[None,:];p=.75+.25*np.sin(xx*46);side=np.clip((np.abs(xx-(x0+x1)/2)-(x1-x0)*.20)/.05,0,1);k=(side*tenda*(f<.93))[...,None];c=c*(1-k)+(hx('#8d8574')*p[...,None])*k
    t.put(m,h,c,mat=2)
    if ante:
        w=.055;xm=(x0+x1)/2;L=[xm]
        for x in L:t.put(m*t.mask(lambda c:c.rectangle(x-w/2,y0,w,y1-y0)),h+.05,'#4a3d31')
        n=max(2,int((y1-y0)/.85))
        for i in range(1,n):t.put(m*t.mask(lambda c:c.rectangle(x0,y0+(y1-y0)*i/n-w/2,x1-x0,w)),h+.05,'#4a3d31')
        e=cv2.erode((m>.5).astype(np.uint8),np.ones((3,3),np.uint8),iterations=int(.05*PM/1.0));t.put(((m>.5)&(e==0)).astype(np.float32),h+.06,'#4a3d31')
def grata(t,m,x0,x1,y0,y1,h=-.12,p=.2,fondo='#15130f'):
    t.put(m,-.4,fondo,mat=0)
    def dia(c):
        for i in range(-40,60):
            c.move_to(x0+i*p,y0);c.line_to(x0+i*p+(y1-y0),y1);c.move_to(x0+i*p,y0);c.line_to(x0+i*p-(y1-y0),y1)
    t.put(m*t.mask(dia,.035),h,FER,round=.017)
def colonna(t,x,y0,y1,r=.11,col=PIE,h=.0,cap=.34):
    """fusto tondo con base e capitello"""
    b=y1-cap;yy,xx=np.mgrid[0:N,0:N];
    m=t.mask(lambda c:c.rectangle(x-r,y0+.16,2*r,b-y0-.16));ys,xs=np.where(m>.5);q=(slice(ys.min(),ys.max()+1),slice(xs.min(),xs.max()+1));dx=((np.arange(q[1].start,q[1].stop)+.5)/PM-x)/r
    t.put(m,h,col,var=.07);t.H[q]=h-r*1.3+1.3*r*np.sqrt(np.clip(1-dx**2,0,1))[None,:]
    t.rect(x-r*1.45,y0,x+r*1.45,y0+.09,h+.05,col,round=.02);t.rect(x-r*1.25,y0+.09,x+r*1.25,y0+.17,h+.03,col,round=.04)
    t.rect(x-r*1.15,b,x+r*1.15,b+.05,h+.02,col,round=.02)
    def cp(c):c.move_to(x-r,b+.05);c.curve_to(x-r,b+.16,x-r*1.7,b+.2,x-r*1.75,y1-.07);c.line_to(x+r*1.75,y1-.07);c.curve_to(x+r*1.7,b+.2,x+r,b+.16,x+r,b+.05);c.close_path()
    t.put(t.mask(cp),h+.05,col,round=.05)
    for k in(-1,0,1):
        t.put(t.mask(lambda c:(c.save(),c.translate(x+k*r*.95,b+.17),c.scale(.42*r/.11*.11,.10),c.arc(0,0,1,0,7),c.restore())),h+.09,PIE2,round=.03)
    t.rect(x-r*1.9,y1-.08,x+r*1.9,y1,h+.09,col,round=.015)
def dentelli(t,x0,y0,x1,y1,h,w=.13,col=PIE):   # cornice veneziana a dentelli attorno a un riquadro
    t.put(t.mask(lambda c:c.rectangle(x0,y0,x1-x0,y1-y0),w),h,col,round=.02)
    def d(c):
        p=.09;n=int((x1-x0)/p)
        for i in range(n):
            for y in(y0,y1):c.rectangle(x0+i*p+(p/2 if y==y0 else 0),y-w*.28,p/2,w*.56)
        n=int((y1-y0)/p)
        for i in range(n):
            for x in(x0,x1):c.rectangle(x-w*.28,y0+i*p,w*.56,p/2)
    t.put(t.mask(d),h+.035,col)
def fascia(t,y,h=.16,sp=.24,col=PIE,x0=0,x1=S):  # marcapiano
    t.rect(x0,y-sp/2,x1,y+sp/2,h,col,round=.05);t.rect(x0,y+sp/2-.05,x1,y+sp/2+.02,h+.05,col,round=.02);t.rect(x0,y-sp/2-.05,x1,y-sp/2,h*.5,PIE2,round=.02)
def cornicione(t,col=PIE,mens=True):
    y=LV[4];t.rect(0,y-.62,S,y-.46,.10,col,round=.04);t.rect(0,y-.46,S,y-.2,.03,PIE2)
    if mens:t.put(t.mask(lambda c:[c.rectangle(i*.32+.08,y-.46,.15,.26) for i in range(60)]),.24,col,round=.04)
    t.rect(0,y-.2,S,y,.34,col,round=.05)
def davanzale(t,x,y,w,col=PIE):
    t.rect(x-w/2,y-.13,x+w/2,y,.16,col,round=.03);[t.rect(x+k*(w/2-.17)-.06,y-.34,x+k*(w/2-.17)+.06,y-.13,.12,col,round=.04) for k in(-1,1)]
# ---------- fondi
def intonaco(t,col='#cfcac2'):
    t.A[:]=hx(col);t.M[:]=1;k=1+(t.n2-.5)*.22+(t.n1-.5)*.12;t.A*=k[...,None];t.H[:]=(t.n1-.5)*.012+(t.n3-.5)*.004
def mattoni(t,base='#b08361',y0=0,y1=S,x0=0,x1=S):
    bh,bl=.075,.26;yy=(S-(np.arange(N)+.5)/PM);xx=(np.arange(N)+.5)/PM;ro=np.floor(yy/bh).astype(int);X,Y=np.meshgrid(xx,yy);R=np.floor(Y/bh).astype(int);xo=X+(R%2)*bl/2;Cc=np.floor(xo/bl).astype(int)
    r=t.r.rand(300,120).astype(np.float32);r2=t.r.rand(300,120).astype(np.float32);v=r[R%300,Cc%120];v2=r2[R%300,Cc%120];fy=np.abs((Y/bh)%1-.5)*2;fx=np.abs((xo/bl)%1-.5)*2;joint=np.clip(np.maximum((fy-.78)/.16,(fx-.93)/.05),0,1)
    c=hx(base)*(.80+.36*v)[...,None];c=c*(1-.35*(v2>.86)[...,None])+hx('#d9bd92')*(.35*(v2>.86))[...,None];c=c*(1-joint[...,None])+hx('#cfc2aa')*joint[...,None];c*=(1+(t.n2-.5)*.45+(t.n1-.5)*.25)[...,None]
    q=(Y>=y0)&(Y<y1)&(X>=x0)&(X<x1);t.A[q]=c[q];t.H[q]=(-.012*joint+(v-.5)*.006)[q];t.M[q]=0
def marmo(t,x0,y0,x1,y1,col='#e6e1d4',lw=1.1,lh=.55,h=.03,seed=0,vena='#8f8a80',f=1.):
    """lastre di marmo venate"""
    X=(np.arange(N)+.5)/PM;Y=S-X;XX,YY=np.meshgrid(X,Y);q=(XX>=x0)&(XX<x1)&(YY>=y0)&(YY<y1);r=rs(t.seed+seed+7).rand(200,200).astype(np.float32);j=np.floor((YY-y0)/lh).astype(int);i=np.floor((XX-x0+(j%2)*lw/2)/lw).astype(int);v=r[j%200,i%200]
    fx=((XX-x0+(j%2)*lw/2)/lw)%1;fy=((YY-y0)/lh)%1;jo=np.maximum(np.clip((np.abs(fx-.5)*2-(1-.03/lw))/(.02/lw),0,1),np.clip((np.abs(fy-.5)*2-(1-.03/lh))/(.02/lh),0,1));ve=np.clip(1-t.vein/.022,0,1)*np.clip((t.n2-.44)*4,0,1)*f*.6
    c=hx(col)*(.93+.12*v+(t.n2-.5)*.2)[...,None];c=c*(1-.5*ve[...,None])+hx(vena)*.5*ve[...,None];c*=(1-.35*jo)[...,None];t.A[q]=c[q];t.H[q]=(h-.02*jo)[q];t.M[q]=0
def spigolo(t,x0,x1,col=PIE):       # bugne alternate; l'altro spigolo e' lo stesso riquadro specchiato
    y=.0;i=0
    while y<LV[4]-.6:
        w=(x1-x0)*(1. if i%2 else .62);t.rect(x0,y+.012,x0+w,y+.42,.07,col,round=.03,var=.14);y+=.43;i+=1
def portale_acqua(t,x,arco,w,ys,col=PIE,leg=True):
    pass
def sporco(t,k=1.):
    """colature sotto le sporgenze, umido e alghe in basso"""
    b=cv2.GaussianBlur(t.H,(0,0),.05*PM);sh=np.zeros_like(t.H);ac=np.zeros(N,np.float32)
    for y in range(N):
        ac=np.maximum(ac*.9905,np.clip((b[max(0,y-8)]-b[y])*7,0,1));sh[y]=ac
    st=noise(t.seed+20,.10,oct=3,ax=.55,ay=9);d=np.clip(sh*(.25+1.3*np.clip((st-.42)*4,0,1)),0,1)*.36*k;d*=(t.M!=2);t.A*=(1-d)[...,None];t.A+=(hx('#4d4a40')*d[...,None]*.35)
    Y=(S-(np.arange(N)+.5)/PM)[:,None];u=np.clip((1.5-Y+(t.n2-.5)*1.6)/1.5,0,1)*.45*k;t.A=t.A*(1-u[...,None])+t.A*hx('#6e7058')*1.25*u[...,None]
    al=np.clip((.42-Y+(t.n1-.5)*.35)/.3,0,1);t.A=t.A*(1-.85*al[...,None])+hx('#2c3a22')*.85*al[...,None]*(1+(t.n1-.5))[...,None]
def cielo(t):
    """ombra: luce del cielo da tante direzioni alte sopra il rilievo, piu' l'incavo da vicino"""
    n=N//2;H=cv2.resize(t.H,(n,n),interpolation=cv2.INTER_AREA);pm=PM/2;o=np.zeros_like(H);W=0
    for az,el,w in[(0,35,1.4),(0,60,1.),(40,38,1.),(-40,38,1.),(75,30,.7),(-75,30,.7),(150,20,.35),(-150,20,.35)]:
        dx,dy=math.sin(math.radians(az)),math.cos(math.radians(az));ta=math.tan(math.radians(el));mx=np.zeros_like(H)
        for s in np.geomspace(.02,1.1,17):     # s metri lungo il muro; la luce arriva a s/tan(el)
            M=np.float32([[1,0,-dx*s*pm],[0,1,dy*s*pm]]);Hs=cv2.warpAffine(H,M,(n,n),borderMode=cv2.BORDER_REPLICATE);mx=np.maximum(mx,Hs-H-s/ta*.8)
        o+=w*np.exp(-np.clip(mx,0,1)*16);W+=w
    o/=W;c=0
    for r,k in((.03,3.),(.10,1.6),(.30,.7)):c=c+np.clip(cv2.GaussianBlur(H,(0,0),r*pm)-H,0,.25)*k
    return cv2.resize(np.clip(.30+.74*o-c*.8,.16,1.04),(N,N),interpolation=cv2.INTER_LINEAR)
def normali(t,n):
    H=cv2.resize(cv2.GaussianBlur(t.H,(0,0),1.3),(n,n),interpolation=cv2.INTER_AREA);p=n/S;gx=cv2.Sobel(H,cv2.CV_32F,1,0,ksize=3)/8*p;gy=cv2.Sobel(H,cv2.CV_32F,0,1,ksize=3)/8*p;k=.75;v=np.dstack([-gx*k,gy*k,np.ones_like(H)]);v/=np.linalg.norm(v,axis=2,keepdims=True);return v
# ---------- finestre comuni dei fianchi (F), semplici
def fianchi(t,arco,mat):
    x=sum(COL['F'])/2
    for i in range(4):
        y0=LV[i]+(1.5 if i==0 else 1.0 if i<3 else .85);h=[1.35,2.5,2.2,1.35][i];w=[.95,1.05,1.05,.95][i]
        if i in(0,3) or arco is None:
            t.rect(x-w/2-.15,y0-.13,x+w/2+.15,y0+h+.15,.07,PIE,round=.03);m=t.mask(lambda c:c.rectangle(x-w/2,y0,w,h));(grata(t,m,x-w/2,x+w/2,y0,y0+h,p=.17) if i==0 else vetro(t,m,x-w/2,x+w/2,y0,y0+h,h=-.25,tenda=.5))
        else:
            ys=y0+h-w/2*(1.72 if arco is ogiva else 1);t.put(t.mask(lambda c:arco(c,x,y0-.1,ys,w+.32)),.07,PIE,round=.03);m=t.mask(lambda c:arco(c,x,y0,ys,w));vetro(t,m,x-w/2,x+w/2,y0,y0+h,h=-.25,tenda=.5)
        davanzale(t,x,y0-.02,w+.5)
# ---------- GOTICO: fiorito (intonaco) e in mattoni
def gotico(seed,fior):
    t=Tav(seed);intonaco(t) if fior else mattoni(t)
    a,b=COL['Q'];xs=sum(COL['S'])/2;xt=sum(COL['T'])/2;xd=sum(COL['D'])/2;c0,c1=COL['C'];xc=(c0+c1)/2
    # zoccolo in pietra al piano terra
    marmo(t,0,0,S,2.35 if fior else 1.5,'#e3dccd',1.2,.5,.05,1);t.rect(0,(2.35 if fior else 1.5)-.06,S,(2.35 if fior else 1.5)+.08,.10,PIE,round=.04)
    spigolo(t,a,b)
    for i in(1,2,3):fascia(t,LV[i],.13 if i<3 else .10,.26 if i<3 else .2)
    cornicione(t)
    fianchi(t,ogiva,0)
    # piano terra: finestra rettangolare con grata e, sopra, mezzanino
    for x in(xs,xt):
        t.rect(x-.62,.95,x+.62,2.0,.10,PIE,round=.03);m=t.mask(lambda c:c.rectangle(x-.47,1.08,.94,.78));grata(t,m,x-.47,x+.47,1.08,1.86,p=.15)
        t.rect(x-.62,2.62,x+.62,3.86,.08,PIE,round=.03);m=t.mask(lambda c:c.rectangle(x-.46,2.76,.92,.96));vetro(t,m,x-.46,x+.46,2.76,3.72,h=-.25);davanzale(t,x,2.66,1.4)
    # finestre singole dei piani nobili e dell'attico
    def singola(x,i,tel):
        y0=LV[i]+[0,.22,.22,.42][i];w=[0,1.02,.98,.84][i];ys=y0+[0,2.35,2.15,1.12][i];top=ys+w/2*1.72
        if i<3 and fior:
            Yt=top+(1.15 if i==1 else .35);t.rect(x-.86,y0-.05,x+.86,Yt,.05,'#e6e0d3');dentelli(t,x-.86,y0-.05,x+.86,Yt,.10)
        t.put(t.mask(lambda c:ogiva(c,x,y0,ys,w+.36,1.05)),.13,PIE,round=.05);t.put(t.mask(lambda c:ogiva(c,x,y0,ys,w+.14,1.02)),.05,PIE2,round=.03)
        m=t.mask(lambda c:trilobo(c,x,y0,ys,w-.06));vetro(t,m,x-w/2,x+w/2,y0,top,tenda=.8*t.r.rand())
        for k in(-1,1):colonna(t,x+k*(w/2+.02),y0,ys+.02,.062,h=.10,cap=.2)
        if i==1 and fior:
            cy=top+.58;t.ring(x,cy,.44,.12,.15,PIE);t.circ(x,cy,.40,.03,PIE2);t.put(t.mask(lambda c:quadri(c,x,cy,.36)),-.35,'#14171a',mat=0)
        if top<LV[i+1]-.35 and not(i==1 and fior):t.circ(x,top+.13,.075,.17,PIE,round=.07)
        if i==3 or not fior:davanzale(t,x,y0,w+.62)
        if tel=='telo':
            cc=['#c8602a','#b5342a'][i%2];X=((np.arange(N)+.5)/PM)[None,:];Y=(S-(np.arange(N)+.5)/PM)[:,None];f=(.80+.16*np.sin(X*17+np.sin(Y*2)))[...,None]*np.ones((N,N,1),np.float32);t.put(t.mask(lambda c:(c.move_to(x-w/2+.02,ys+.25),c.line_to(x+w/2-.02,ys+.25),c.line_to(x+w/2+.02,y0+.95),c.curve_to(x+.2,y0+.85,x-.2,y0+1.02,x-w/2-.03,y0+.9),c.close_path())),.02,(hx(cc)*f).astype(np.float32),round=.05)
    for i in(1,2,3):singola(xs,i,None);singola(xt,i,'telo' if not fior and i<3 else None)
    # muro ornato: formelle di marmo, patere, scudo
    for i,(y,hh) in enumerate([(2.9,.9),(LV[1]+3.55,.85),(LV[2]+3.2,.85),(LV[3]+1.35,.7)]):
        t.rect(xd-.45,y-hh/2-.05,xd+.45,y+hh/2+.05,.09,PIE,round=.03);marmo(t,xd-.34,y-hh/2+.05,xd+.34,y+hh/2-.05,['#d9a896','#cfc6b6','#d8b19c','#c9c2b4'][i],3,3,.05,i,'#a06a5a',1.5)
    # polifora di quattro archi
    p=1.3
    for i in(1,2,3):
        y0=LV[i]+[0,.22,.22,.42][i];w=[0,1.04,1.04,.92][i];nx=[xc+(k-1.5)*p for k in range(4)];ys=y0+[0,2.35,2.15,1.12][i];top=ys+w/2*1.72;trac=i==1 or(i==2 and fior);Yt=[0,LV[2]-.24,LV[3]-.2,top+.28][i]
        t.rect(c0+.0,y0-.05,c1,Yt,.05,'#e6e0d3',var=.06);dentelli(t,c0+.09,y0,c1-.09,Yt-.05,.12)
        for x in nx:
            t.put(t.mask(lambda c:ogiva(c,x,y0,ys,w+.30,1.06)),.12,PIE,round=.05)
        for x in nx:
            m=t.mask(lambda c:trilobo(c,x,y0,ys,w));vetro(t,m,x-w/2,x+w/2,y0,top,h=-.55,tenda=.7*t.r.rand())
        for k in range(5):
            x=c0+k*p
            if 0<k<4:colonna(t,x,y0,ys+.03,.115,h=.14)
            else:t.rect(max(c0,x-.12),y0,min(c1,x+.12),ys,.10,PIE,round=.04)
        if trac:
            cy=ys+w/2*1.72+(.32 if i==1 else .16);r=.50 if i==1 else .42
            for k in range(1,4):
                x=c0+k*p;yy=ys+w*.72+r*.55 if i==1 else ys+w*.72+r*.42;t.ring(x,yy,r,.13,.17,PIE);t.circ(x,yy,r-.05,.04,PIE2);t.put(t.mask(lambda c:quadri(c,x,yy,r-.09)),-.5,'#121518',mat=0)
            if i==1:
                for x in nx:t.circ(x,top+.12,.07,.2,PIE,round=.06)
                y=Yt-.45
                for k in range(8):t.circ(c0+(k+.5)*p/2,y,.13,.10,PIE,round=.06)
        else:
            for x in nx:t.circ(x,top+.10,.07,.2,PIE,round=.06)
    # portale d'acqua
    w=2.0;ys=1.85;top=ys+w/2*1.72;t.rect(xc-1.75,0,xc+1.75,LV[1]-.18,.05,'#e2dbcd',var=.08)
    t.put(t.mask(lambda c:ogiva(c,xc,0,ys,w+.62,1.02)),.22,PIE,round=.08);t.put(t.mask(lambda c:ogiva(c,xc,0,ys,w+.26,1.01)),.10,PIE2,round=.06);m=t.mask(lambda c:ogiva(c,xc,0,ys,w));t.put(m,-.6,'#100e0c')
    t.put(m*t.mask(lambda c:c.rectangle(xc-1,0,2,ys+.1)),-.45,LEG,var=.2)
    for k in range(-5,6):t.put(m*t.mask(lambda c:c.rectangle(xc+k*.2-.012,0,.024,ys)),-.48,'#2c1b10')
    def g(c):
        for i in range(-20,30):c.move_to(xc-1+i*.16,ys);c.line_to(xc-1+i*.16+1.8,ys+1.8);c.move_to(xc-1+i*.16,ys);c.line_to(xc-1+i*.16-1.8,ys+1.8)
    t.put(m*t.mask(lambda c:c.rectangle(xc-1,ys+.1,2,2))*t.mask(g,.04),-.12,FER,round=.018);t.put(m*t.mask(lambda c:c.rectangle(xc-1,ys+.02,2,.14)),-.1,PIE,round=.04)
    for k in(-1,1):
        x=xc+k*2.1;t.rect(x-.40,.85,x+.40,3.25,.10,PIE,round=.03);m=t.mask(lambda c:c.rectangle(x-.27,.98,.54,2.14));grata(t,m,x-.27,x+.27,.98,3.12,p=.14);t.put(t.mask(lambda c:quadri(c,xc+k*1.18,3.55,.24)),.12,'#7a3b34',round=.05)
    return t
# ---------- RINASCIMENTO: marmo coi tondi e bianco
PORF='#6f2f35';SERP='#3f5a48'
def tondino(t,x,y,r,col):
    t.ring(x,y,r,r*.42,.12,PIE);t.circ(x,y,r*.80,.05,col,round=.02,var=.22)
def rosone(t,x,y,r):
    t.ring(x,y,r,.09,.12,PIE)
    for k in range(10):
        a=k*math.pi/5;tondino(t,x+math.cos(a)*r*.70,y+math.sin(a)*r*.70,r*.17,'#23282b' if k%2 else SERP)
    tondino(t,x,y,r*.36,PORF)
def lesena(t,x,y0,y1,w=.30,h=.12):
    t.rect(x-w/2,y0,x+w/2,y1-.3,h,PIE,round=.02);t.rect(x-w/2+.06,y0+.3,x+w/2-.06,y1-.5,h-.03,PIE2);t.rect(x-w/2-.05,y0,x+w/2+.05,y0+.2,h+.04,PIE,round=.03);t.rect(x-w/2-.04,y1-.3,x+w/2+.04,y1-.1,h+.05,PIE,round=.06);t.rect(x-w/2-.08,y1-.1,x+w/2+.08,y1,h+.08,PIE,round=.02)
def tonda(t,x,y0,ys,w,h=-.42,col=False,tenda=.5):
    t.put(t.mask(lambda c:tondo(c,x,y0,ys,w+.40)),.13,PIE,round=.05);t.put(t.mask(lambda c:tondo(c,x,y0,ys,w+.20)),.09,PIE2,round=.04);m=t.mask(lambda c:tondo(c,x,y0,ys,w));vetro(t,m,x-w/2,x+w/2,y0,ys+w/2,h=h,tenda=tenda);t.rect(x-.10,ys+w/2-.02,x+.10,ys+w/2+.26,.19,PIE,round=.03)
    for k in(-1,1):t.rect(x+k*(w/2+.1)-.13,ys-.1,x+k*(w/2+.1)+.13,ys+.03,.16,PIE,round=.03)
def rinascimento(seed,marm):
    t=Tav(seed);t.A[:]=hx('#e9e5db');xs=sum(COL['S'])/2;xt=sum(COL['T'])/2;xd=sum(COL['D'])/2;c0,c1=COL['C'];xc=(c0+c1)/2;p=1.3
    if marm:marmo(t,0,0,S,S,'#ddd6c5',1.0,.72,.0,2,'#857c6c',1.3)
    else:
        intonaco(t,'#d2cec6');marmo(t,0,0,S,LV[1],'#e6e1d6',1.5,.6,.03,1,f=.4);
        for i in range(8):t.rect(0,i*.52+.24,S,i*.52+.265,-.01,'#b9b3a6')
    for i in range(4):lesena(t,COL['Q'][0]+.3,LV[i]+.1,LV[i+1]-(.12 if i<3 else .62),.42,.13)
    for i in(1,2,3):fascia(t,LV[i],.17,.34)
    cornicione(t);t.rect(0,0,S,.55,.12,PIE2,round=.05,var=.15)
    fianchi(t,tondo,0)
    for x in(xs,xt):
        t.rect(x-.70,1.15,x+.70,3.05,.09,PIE,round=.03);m=t.mask(lambda c:c.rectangle(x-.50,1.32,1.0,1.55));grata(t,m,x-.5,x+.5,1.32,2.87,p=.17);davanzale(t,x,1.2,1.5)
        if marm:tondino(t,x,3.58,.24,PORF)
        else:t.put(t.mask(lambda c:(c.move_to(x-.88,3.12),c.line_to(x+.88,3.12),c.line_to(x,3.62),c.close_path())),.19,PIE,round=.05);t.put(t.mask(lambda c:(c.move_to(x-.58,3.2),c.line_to(x+.58,3.2),c.line_to(x,3.5),c.close_path())),.08,PIE2)
    for i in(1,2,3):
        y0=LV[i]+[0,.25,.25,.72][i];w=[0,1.0,1.0,.9][i];ys=y0+[0,2.95,2.6,1.15][i]
        for x in(xs,xt):
            tonda(t,x,y0,ys,w,tenda=.7*t.r.rand())
            if x==xt and not marm:   # scuri verdi chiusi
                m=t.mask(lambda c:tondo(c,x,y0,ys,w));t.put(m,-.10,'#2f4a3a',var=.14);n=int((ys-y0)/.07)
                for q in range(n):t.put(m*t.mask(lambda c:c.rectangle(x-w/2+.07,y0+.1+q*.07,w-.14,.022)),-.14,'#1c2e24')
                t.put(m*t.mask(lambda c:c.rectangle(x-.02,y0,.04,ys-y0+w/2)),-.16,'#16241c')
            if i==3:davanzale(t,x,y0,w+.55)
            for k in(-1,1):
                if marm:tondino(t,x+k*.86,ys+w*.62,.17,PORF if k>0 else SERP)
                elif i<3:t.circ(x+k*.95,ys+w*.6,.11,.07,PORF,round=.03)
        # polifora: quattro archi tondi su colonne
        nx=[xc+(k-1.5)*p for k in range(4)];Yt=ys+w/2+.32;t.rect(c0,y0-.05,c1,Yt,.04,'#e6e1d4',var=.06)
        for x in nx:t.put(t.mask(lambda c:tondo(c,x,y0,ys,w+.28)),.13,PIE,round=.05)
        for x in nx:
            m=t.mask(lambda c:tondo(c,x,y0,ys,w));vetro(t,m,x-w/2,x+w/2,y0,ys+w/2,h=-.55,tenda=.7*t.r.rand());t.rect(x-.08,ys+w/2,x+.08,ys+w/2+.2,.18,PIE,round=.03)
        for k in range(5):
            x=c0+k*p
            if 0<k<4:colonna(t,x,y0,ys+.02,.125,h=.15);tondino(t,x,ys+w*.52,.13,PORF if k%2 else SERP)
            else:lesena(t,x+(.14 if k==0 else -.14),y0,ys+.02,.24,.12)
        t.rect(c0-.0,Yt-.07,c1,Yt+.05,.16,PIE,round=.03)
        if marm and i<3:
            for k in range(8):tondino(t,c0+(k+.5)*p/2,Yt+.40,.20,[PORF,'#2a2f31',SERP][k%3])
    if marm:
        for i in(1,2):rosone(t,xd,LV[i]+2.35,.78);tondino(t,xd,LV[i]+3.85 if i==1 else LV[i]+3.7,.26,SERP);tondino(t,xd,LV[i]+.85,.26,PORF)
        for i in(0,3):tondino(t,xd,LV[i]+(2.2 if i==0 else 1.4),.40,PORF)
    else:
        for i in(0,1,2,3):
            y=LV[i]+[2.1,2.4,2.2,1.4][i];t.rect(xd-.5,y-.62,xd+.5,y+.62,.09,PIE,round=.03);marmo(t,xd-.36,y-.48,xd+.36,y+.48,['#9a6a5e','#c9b8a4','#8f5a55','#c9c2b4'][i],3,3,.05,i,'#e8d8cc',1.6)
    # portale ad arco tondo
    w=1.9;ys=2.0;t.rect(xc-1.55,0,xc+1.55,LV[1]-.22,.05,'#e4dfd3',var=.07);t.put(t.mask(lambda c:tondo(c,xc,0,ys,w+.62)),.22,PIE,round=.07);t.put(t.mask(lambda c:tondo(c,xc,0,ys,w+.28)),.12,PIE2,round=.05);m=t.mask(lambda c:tondo(c,xc,0,ys,w));t.put(m,-.6,'#0f0e0d');grata(t,m,xc-w/2,xc+w/2,0,ys+w/2,h=-.2,p=.17,fondo='#17130f');t.put(m*t.mask(lambda c:c.rectangle(xc-1,ys-.06,2,.12)),-.1,PIE,round=.03);t.rect(xc-.14,ys+w/2,xc+.14,ys+w/2+.38,.30,PIE,round=.05)
    for k in(-1,1):
        x=xc+k*2.05;t.rect(x-.44,1.0,x+.44,2.95,.09,PIE,round=.03) if marm else None
        if marm:m=t.mask(lambda c:tondo(c,x,1.15,2.35,.6));grata(t,m,x-.3,x+.3,1.15,2.7,p=.14);tondino(t,x,3.4,.26,SERP)
        else:t.ring(x,2.3,.42,.16,.13,PIE);m=t.mask(lambda c:c.arc(x,2.3,.36,0,7));grata(t,m,x-.4,x+.4,1.9,2.7,p=.13)
    return t
def fai(t,k=1.):
    sporco(t,k);o=cielo(t);al=np.where(t.M==2,128,np.where(t.M==1,191,255)).astype(np.uint8);gl=(t.M==2);oo=np.where(gl,.55+.45*o,o)[...,None];tint=np.array([1.,.985,.96],np.float32);c=np.clip(t.A*(oo**(1/(1+(1-tint)*2))),0,1);return c,al
STILI=[('palFiorito',lambda:gotico(11,True),.8),('palMattoni',lambda:gotico(23,False),1.),('palMarmo',lambda:rinascimento(37,True),1.15),('palBianco',lambda:rinascimento(41,False),.6)]
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else '.';C=[];NN=[]
    for n,f,k in STILI:
        t=f();c,al=fai(t,k);v=normali(t,512);h=N//2;c8=cv2.resize((c*255).astype(np.uint8),(h,h),interpolation=cv2.INTER_AREA);bl=cv2.GaussianBlur(c8,(0,0),.9);c8=cv2.addWeighted(c8,1.45,bl,-.45,0);a8=al[1::2,1::2];C.append(np.dstack([c8,a8]));NN.append(((v*.5+.5)*255).astype(np.uint8))
        cv2.imwrite(f'{out}/prova-{n}.png',cv2.cvtColor((c*255).astype(np.uint8),cv2.COLOR_RGB2BGR));print(n)
    from PIL import Image
    q=lambda L:np.vstack([np.hstack(L[:2]),np.hstack(L[2:])])
    Image.fromarray(q(C),'RGBA').save(f'{out}/palazzi.webp',quality=88,method=6,exact=True,alpha_quality=100);Image.fromarray(q(C),'RGBA').resize((1024,1024),Image.LANCZOS).save(f'{out}/palazzi-s.webp',quality=86,method=6,exact=True,alpha_quality=100);Image.fromarray(q(NN),'RGB').save(f'{out}/palazzi-n.webp',quality=86,method=6)
