# Nave Michelangelo (110 x 11,4 m) e il suo ristorante, dalle 3 foto di Pietro.
# x verso prua, y dal pelo dell'acqua, z verso dritta (lato banchina). Le misure dell'interno stanno anche in `MIC` di gtvenice.js.
import sys,math,os,io,json,cv2,numpy as np
from gk import *
import gk,tex,trimesh
from PIL import Image,ImageDraw,ImageFont
TILE=dict(moquette=2.4,soffitto=1.2,legno=1.3,tenda=1.,parete=2.,bianco=6.,ponte=3.,turch=3.)
K=Kit(TILE)
HB=5.7;TOP=5.45;Z=lambda x:float(HB*(1-max(0,(x-36)/19)**2.3)**.62) if x<55 else 0.
def zz(x,y):   # semilarghezza dello scafo: prua affilata e slanciata, più stretta in basso
    r=1.1*max(0,(x-34)/21)**1.4*max(0,(4.2-y)/4.2);z=Z(min(54.99,x+r*2.6))
    if x<-53:z*=1-.10*((-53-x)/2)**2
    return z*(1-.02*max(0,(1-y)))
XS=list(np.arange(-55,35,2.5))+list(np.linspace(35,54.9,22))
def fianco(s,m,y0,y1,n=1,o=0,xs=None):
    xs=xs or XS;G=np.array([[(x,y,s*(zz(x,y)+o)) for x in xs] for y in np.linspace(y0,y1,n+1)]);K.grid(m,G,size=4,to=None,flip=s<0)
for s in(-1,1):
    fianco(s,'carena',-1.3,.0);fianco(s,'verde',.0,.34);fianco(s,'bianco',.34,1.2,1);fianco(s,'bianco',1.2,2.8,2);fianco(s,'bianco',2.8,TOP,3)
    for y,h,o in((1.14,.14,.07),(2.74,.12,.06),(TOP-.12,.16,.05)):   # bottazzi
        xs=XS;G=np.array([[(x,yy,s*(zz(x,yy)+oo)) for x in xs] for yy,oo in((y,0),(y+.02,o),(y+h-.02,o),(y+h,0))]);K.grid('grigino' if y<3 else 'bianco',G,size=6,crease=30,flip=s<0)
# specchio di poppa, ponte
pp=[(-55,y,z) for y,z in((-1.3,0),)]
K.grid('bianco',[[(-55,y,-zz(-55,y)),(-55,y,zz(-55,y))] for y in(-1.3,0,.34,1.2,2.8,TOP)],flip=False,to=(-99,2,0))
K.grid('ponte',[[(x,TOP,-Z(x)*(1-.10*(((-53-x)/2)**2 if x<-53 else 0))),(x,TOP,Z(x)*(1-.10*(((-53-x)/2)**2 if x<-53 else 0)))] for x in XS+[55]],size=4,to=(0,99,0))
# finestre: riquadro scuro appena incassato con la cornice
def fin(s,x,y0,y1,w,m='vetro',cor=True):
    o=.025;p=lambda u,y,q:(u,y,s*(zz(u,y)+q));a,b=x-w/2,x+w/2
    if cor:K.grid('cornice',[[p(a-.05,y0-.05,.012),p(b+.05,y0-.05,.012)],[p(a-.05,y1+.05,.012),p(b+.05,y1+.05,.012)]],flip=s<0)
    K.grid(m,[[p(a,y0,o),p(b,y0,o)],[p(a,y1,o),p(b,y1,o)]],UV=[[(0,1),(1,1)],[(0,0),(1,0)]],flip=s<0)
P=2.6;WX=[-35.1+P*i for i in range(28)]
for s in(-1,1):
    for x in WX:fin(s,x,3.45,4.75,2.08)
    for x in(38.2,40.2,42.1,43.9,45.6):fin(s,x,3.7,4.7,1.5)
    fin(s,-42.5,3.55,4.6,2.6)
    for i in range(33):
        x=-31+2.25*i
        if s>0 and abs(x+26)<2.2:continue
        if i%9!=8:fin(s,x,1.55,2.28,.86)
    for x in(-46,-44.2,-42.4,-40.6):   # oblò
        q=[(x+.2*math.cos(a),1.9+.2*math.sin(a),s*(HB+.03)) for a in np.linspace(0,2*math.pi,15)[:-1]];K.poly('scuro',[(a,b) for a,b,_ in q],fr=lambda u,v:(u,v,s*(HB+.03)),flip=s<0)
        K.tube('cromo',q+[q[0]],.03,4)
# portello d'imbarco a dritta e passerella verso la riva
def porta():
  K.box('scuro',-30.6,-29.4,1.12,2.72,HB-.02,HB+.035);K.box('luceb',-30.55,-29.45,2.55,2.66,HB+.03,HB+.05)
  for x in(-30.72,-29.28):K.box('cornice',x-.06,x+.06,1.1,2.8,HB,HB+.07)
K.at(T3(4,0,0),porta)
def passer():
    n=6;a,b=(5.72,1.12),(9.4,.56)
    K.grid('ponte',[[(-30.7,a[1],a[0]),(-29.3,a[1],a[0])],[(-30.7,b[1],b[0]),(-29.3,b[1],b[0])]],to=(-30,99,7));K.grid('grigino',[[(-30.7,a[1]-.12,a[0]),(-29.3,a[1]-.12,a[0])],[(-30.7,b[1]-.12,b[0]),(-29.3,b[1]-.12,b[0])]],to=(-30,-99,7))
    for x in(-30.7,-29.3):
        for i in range(n+1):
            t=i/n;z=a[0]+(b[0]-a[0])*t;y=a[1]+(b[1]-a[1])*t;K.box('cromo',x-.02,x+.02,y-.1,y+1.,z-.02,z+.02)
        for d in(.5,1.):K.tube('cromo',[(x,a[1]+d,a[0]),(x,b[1]+d,b[0])],.022,5)
    K.box('turch',-31.1,-28.9,3.0,3.06,HB,HB+2.1)
    for x in(-31.05,-28.95):K.tube('cromo',[(x,3.,HB+2.05),(x,2.3,HB+.02)],.02,4)
    K.box('insegna_b',-29.0+.6,-29.0+2.1,.5,2.1,9.9,9.98);K.quad('insegna',(-28.35,.62,9.99),(-26.95,.62,9.99),(-26.95,2.02,9.99),(-28.35,2.02,9.99),to=(-28,1,99))
K.at(T3(4,0,0),passer)
# ringhiere del ponte sole, salvagenti
def ring(x0,x1,s,y=TOP):
    n=max(1,round((x1-x0)/2.1));xs=np.linspace(x0,x1,n+1)
    for x in xs:z=s*(Z(x)-.12);K.box('bianco',x-.02,x+.02,y,y+1.05,z-.02,z+.02)
    for h in(.35,.7,1.05):
        for a,b in zip(xs[:-1],xs[1:]):K.tube('bianco',[(a,y+h,s*(Z(a)-.12)),(b,y+h,s*(Z(b)-.12))],.02,4)
for s in(-1,1):
    ring(-52.5,51,s)
    for x in np.arange(-48,46,9.3):
        c=(x,TOP+.62,s*(Z(x)-.05));K.tube('arancio',[(c[0]+.3*math.cos(a),c[1]+.3*math.sin(a),c[2]) for a in np.linspace(0,2*math.pi,13)],.065,6)
K.tube('bianco',[(-54.2,TOP+1.05,-4.9),(-54.2,TOP+1.05,4.9)],.02,4)
# zone turchesi del ponte, tenda sul ponte, timoneria
K.box('turch',-53.6,-45,TOP,TOP+.03,-4.9,4.9);K.grid('turch',[[(x,TOP+.03,-Z(x)+.5),(x,TOP+.03,Z(x)-.5)] for x in np.linspace(40.5,51,8)],to=(45,99,0))
def cab(x0,x1,w,h,sm,win):
    y=TOP;K.box('bianco',x0,x1,y,y+h,-w,w);K.box('bianco',x0-.3,x1+.35,y+h,y+h+.12,-w-.25,w+.25)
    if win:
        for s in(-1,1):
            n=max(1,round((x1-x0)/1.6))
            for i in range(n):a=x0+.2+(x1-x0-.4)*i/n;b=a+(x1-x0-.4)/n-.12;K.grid('vetro',[[(a,y+1.05,s*(w+.02)),(b,y+1.05,s*(w+.02))],[(a,y+h-.2,s*(w+.02)),(b,y+h-.2,s*(w+.02))]],UV=[[(0,1),(1,1)],[(0,0),(1,0)]],to=(a,y,s*99))
        for xx,d in((x1+.02,99),(x0-.02,-99)):
            for i in range(5):a=-w+.2+(2*w-.4)*i/5;b=a+(2*w-.4)/5-.1;K.grid('vetro',[[(xx,y+1.05,a),(xx,y+1.05,b)],[(xx,y+h-.2,a),(xx,y+h-.2,b)]],UV=[[(0,1),(1,1)],[(0,0),(1,0)]],to=(xx+d,y,0))
cab(12,19,2.5,2.25,0,1);cab(-44,-35,3.2,1.35,0,0);K.box('bianco',-42,-38,TOP+1.4,TOP+1.75,-1.4,1.4)
K.box('turch',20.2,38.5,TOP+2.5,TOP+2.62,-3.6,3.6);K.box('bianco',20.1,38.6,TOP+2.36,TOP+2.5,-3.68,-3.56);K.box('bianco',20.1,38.6,TOP+2.36,TOP+2.5,3.56,3.68)
for x in np.linspace(20.5,38.2,6):
    for z in(-3.6,3.6):K.box('bianco',x-.05,x+.05,TOP,TOP+2.4,z-.05,z+.05)
for x in np.arange(22,37.5,2.6):
    for z in(-1.8,1.8):   # tavolini con le sedie sotto la tenda
        K.lathe('bianco',x,z,[(.32,TOP),(.05,TOP+.05),(.05,TOP+.7),(.5,TOP+.7),(.5,TOP+.74),(.01,TOP+.74)],12)
        for d in(-.85,.85):K.box('turch',x+d-.22,x+d+.22,TOP+.38,TOP+.44,z-.22,z+.22);K.box('turch',x+d+(.18 if d>0 else -.22),x+d+(.22 if d>0 else -.18),TOP+.4,TOP+.86,z-.22,z+.22);K.box('bianco',x+d-.03,x+d+.03,TOP,TOP+.38,z-.03,z+.03)
# lettini
for i,x in enumerate(np.arange(-31,9,1.55)):
    for z in(-3.7,-1.5,1.5,3.7):
        if abs(x+15)<1.6 and abs(z)<2:continue
        m='lettino' if (i+int(z*2))%4 else 'arancio2';K.box(m,x-.32,x+.32,TOP+.3,TOP+.36,z-.95,z+.4);K.grid(m,[[(x-.32,TOP+.36,z+.4),(x+.32,TOP+.36,z+.4)],[(x-.32,TOP+.75,z+.95),(x+.32,TOP+.75,z+.95)]],to=(x,TOP+9,z-3));K.grid(m,[[(x-.32,TOP+.34,z+.4),(x+.32,TOP+.34,z+.4)],[(x-.32,TOP+.73,z+.95),(x+.32,TOP+.73,z+.95)]],to=(x,TOP-9,z+5))
        for dz in(-.8,.3):K.box('grigino',x-.3,x+.3,TOP,TOP+.3,z+dz-.02,z+dz+.02)
# albero grigio inclinato con le bandiere, radar, antenne
K.grid('piombo',[[(-15.5+dx+t*1.1,TOP+t*5.2,z*(1-.35*t)) for dx,z in((-.55,-.5),(.75,-.35),(.75,.35),(-.55,.5),(-.55,-.5))] for t in(0,1)],crease=30);K.box('piombo',-14.9,-13.4,TOP+5.15,TOP+5.3,-.6,.6)
K.box('bianco',-14.9,-14.7,TOP+5.5,TOP+5.62,-.9,.9);K.box('bianco',-14.86,-14.74,TOP+5.3,TOP+5.5,-.06,.06)
def band(x,y,z,w,h,m):
    n=8;P_=[[(x-w*i/n,y+h*j-.10*w*(i/n)**1.5,z+.10*math.sin(i*.95)*(i/n)) for i in range(n+1)] for j in(0,1)];U_=[[(i/n,1-j) for i in range(n+1)] for j in(0,1)]
    K.grid(m,P_,UV=U_)
band(-15.2,TOP+4.1,0,1.7,1.1,'tricolore');band(-15.4,TOP+2.7,0,1.4,.9,'azzurra')
K.tube('cromo',[(53.4,TOP,0),(53.7,TOP+2.9,0)],.03,5);band(53.6,TOP+2.1,0,1.1,.7,'azzurra');K.tube('cromo',[(-54,TOP,0),(-54.6,TOP+2.4,0)],.03,5);band(-54.5,TOP+1.6,0,1.2,.8,'tricolore')
for x,z,h in((16,-2,3.2),(17,2,2.6),(14,0,4.4)):K.tube('bianco',[(x,TOP+2.3,z),(x,TOP+2.3+h,z)],.02,4)
K.lathe('bianco',15,1.3,[(.0,TOP+2.4),(.34,TOP+2.5),(.42,TOP+2.75),(.3,TOP+3.0),(.0,TOP+3.08)],12)
# tender arancione e gruetta a poppa, argani e bitte
def tender():
    G=[]
    for t in np.linspace(0,1,9):
        w=.95*(1-t**4)**.6*(.75+.25*min(1,t*5));x=-1.9+3.8*t;G.append([(x,.95+.15*t,-w),(x,.35,-w*.8),(x,.05+.25*t**3,0),(x,.35,w*.8),(x,.95+.15*t,w)])
    K.grid('arancio',G,crease=50);K.grid('arancio',[[g[0],(g[0][0],g[0][1]+.35*math.sin(math.pi*min(1,.1+i/9)),0),g[4]] for i,g in enumerate(G)],crease=60)
K.at(T3(-51.2,TOP+.35,1.6,ry=math.pi/2),tender);K.tube('bianco',[(-49.4,TOP,3.4),(-49.4,TOP+2.7,3.4),(-51.2,TOP+3.1,1.7)],.09,7);K.tube('scuro',[(-51.2,TOP+3.1,1.7),(-51.2,TOP+1.5,1.6)],.015,4)
for x,z in((49.5,-.9),(49.5,.9),(-46,-4.6),(-46,4.6),(46,-2.2),(46,2.2)):K.lathe('scuro',x,z,[(.22,TOP),(.12,TOP+.08),(.12,TOP+.4),(.2,TOP+.45),(.01,TOP+.5)],10)
K.box('grigino',46.8,48.2,TOP,TOP+.7,-.7,.7)
# cavi d'ormeggio e parabordi (la riva è a z 6,9 e 0,5 m sull'acqua)
BIT=[(46,2.2,50.5,10.4),(38,Z(38)-.1,28,9.6),(-46,4.6,-52,10.2),(-40,HB-.1,-46,9.6)]
for x,z,bx,bz in BIT:
    q=[(x+(bx-x)*t,TOP+.35+(.85-TOP-.35)*t-1.1*math.sin(math.pi*t)*.55,z+(bz-z)*t) for t in np.linspace(0,1,9)];K.tube('corda',q,.035,5);K.lathe('scuro',bx,bz,[(.26,.5),(.17,.56),(.17,.92),(.27,.97),(.25,1.04),(.01,1.08)],12)
for x in np.arange(-36,36,12.):K.lathe('scuro',x+1.2,HB+.42,[(.01,.25),(.3,.35),(.36,.6),(.36,1.5),(.3,1.75),(.01,1.85)],12)
for s in(-1,1):   # nome a prua
    a,b=41.5,48.5;xs=np.linspace(a,b,12);u=lambda x:(x-a)/(b-a) if s>0 else 1-(x-a)/(b-a)
    K.grid('nome',[[(x,1.62,s*(zz(x,1.62)+.03)) for x in xs],[(x,2.5,s*(zz(x,2.5)+.03)) for x in xs]],UV=[[(u(x),1) for x in xs],[(u(x),0) for x in xs]],flip=s<0)
EST=K
# ============================ INTERNO: il ristorante lunghissimo ============================
F=3.0;C=5.25;X0,X1=-40.,40.;W=5.1
K=I=Kit(TILE)
K.poly('moquette',[(X0,-W),(X1,-W),(X1,W),(X0,W)],fr=lambda u,v:(u,F,v),uv=lambda u,v:(u/2.4,v/2.4),cell=1.3,size=.5,to=(0,99,0))
K.poly('soffitto',[(X0,-W),(X1,-W),(X1,W),(X0,W)],fr=lambda u,v:(u,C,v),uv=lambda u,v:(u/1.2,v/1.2),cell=2.,size=1.2,to=(0,0,0))
for s in(-1,1):
    t=(0,4,0);xs=[X0]+[q for x in WX for q in(x-1.04,x+1.04)]+[X1]
    PQ=lambda a,b,y0,y1:K.grid('parete',[[(x,y,s*W) for x in np.linspace(a,b,max(2,int((b-a)/.4)+2))] for y in np.linspace(y0,y1,max(2,int((y1-y0)/.4)+2))],UV=[[(x*.3,-y*.3) for x in np.linspace(a,b,max(2,int((b-a)/.4)+2))] for y in np.linspace(y0,y1,max(2,int((y1-y0)/.4)+2))],to=t)
    PQ(X0,X1,F,F+.45);PQ(X0,X1,F+1.75,C)
    0 and K.quad('parete',(X0,F,s*W),(X1,F,s*W),(X1,F+.45,s*W),(X0,F+.45,s*W),uv=((0,.2),(40,.2),(40,0),(0,0)),size=1.2,to=t)
    for a,b in zip(xs[::2],xs[1::2]):
        if s>0 and a==X0:   # porta d'uscita
            PQ(X0,-39.3,F+.45,F+1.75);PQ(-37.9,b,F+.45,F+1.75);K.box('legno',-39.3,-37.9,F,F+2.05,s*W-.06,s*W+.02);K.box('ottone',-38.12,-38.05,F+.95,F+1.2,s*W-.12,s*W-.06)
            K.quad('uscita',(-39.,F+2.07,s*W-.03),(-38.2,F+2.07,s*W-.03),(-38.2,F+2.23,s*W-.03),(-39.,F+2.23,s*W-.03),uv=((1,1),(0,1),(0,0),(1,0)),to=t);continue
        PQ(a,b,F+.45,F+1.75)
        c=(a+b)/2
        if b-a<1:K.box('crema',c-.11,c+.11,F+.45,C-.02,s*(W-.10) if s>0 else -W,W if s>0 else -W+.10);K.lathe('lampada',c,s*(W-.19),[(.035,F+1.42),(.075,F+1.46),(.075,F+1.72),(.03,F+1.76)],8);K.box('ottone',c-.02,c+.02,F+1.38,F+1.42,*sorted((s*(W-.2),s*(W-.08))))
    K.box('legno',X0,X1,F+.42,F+.47,*sorted((s*W,s*(W-.14))),size=2);K.box('legno',X0,X1,C-.16,C-.01,*sorted((s*W,s*(W-.10))),size=2);K.box('legno',X0,X1,F,F+.1,*sorted((s*W,s*(W-.03))),size=2)
    for x in WX:   # tende raccolte ai lati, montante
        for d in(-1,1):
            e=x+d*1.04;n=10;w=.34;G=[[(e-d*w*i/n*(1 if y>F+1.7 else .72 if y<F+1.0 else .86),y,s*(W-.10-.045*(1+math.sin(i*2.2)))) for i in range(n+1)] for y in(F+.12,F+1.0,F+1.7,C-.12)];K.grid('tenda',G,crease=70,size=1.2,to=(x,4,0))
        K.quad('cristallo',(x-1.04,F+.45,s*(W+.03)),(x+1.04,F+.45,s*(W+.03)),(x+1.04,F+1.75,s*(W+.03)),(x-1.04,F+1.75,s*(W+.03)),to=t)
        for a in(x-1.04,x+1.02):K.box('cornice',a,a+.02,F+.45,F+1.75,*sorted((s*W,s*(W+.06))))
# testate: a prua il bar con i pannelli bordeaux e gli oblò, a poppa l'ingresso
for x,t in((X0,(0,4,0)),(X1,(0,4,0))):K.quad('legnor',(x,F,-W),(x,F,W),(x,C,W),(x,C,-W),uv=((0,2),(8,2),(8,0),(0,0)),size=1.,to=t)
for z in(-3.4,3.4):
    q=[(X1-.03,F+1.45+.3*math.sin(a),z+.3*math.cos(a)) for a in np.linspace(0,2*math.pi,19)];K.poly('scuro',[(b[2],b[1]) for b in q[:-1]],fr=lambda u,v:(X1-.02,v,u),to=(0,4,0));K.tube('ottone',q,.045,6)
B0=35.4
K.box('legno',B0,B0+.55,F,F+1.06,-3.6,3.6,size=.8);K.box('marmo',B0-.1,B0+.65,F+1.06,F+1.11,-3.7,3.7,size=.8);K.tube('ottone',[(B0-.16,F+.2,-3.6),(B0-.16,F+.2,3.6)],.025,6)
for i in range(9):z=-3.2+.8*i;K.box('legnor',B0-.02,B0,F+.15,F+.95,z-.3,z+.3)
K.box('legno',X1-.42,X1-.02,F,F+.95,-2.6,2.6,size=.8);K.box('marmo',X1-.45,X1-.02,F+.95,F+.99,-2.6,2.6)
for y in(F+1.35,F+1.72):K.box('cristallo2',X1-.36,X1-.02,y,y+.02,-2.5,2.5)
R=np.random.RandomState(4);BC=['bott1','bott2','bott3','bott4']
for y in(F+1.0,F+1.37,F+1.74):
    for z in np.arange(-2.35,2.4,.17):
        if y<F+1.1 and abs(z)<1.2:continue
        h=R.uniform(.22,.31);r=.036;K.lathe(BC[R.randint(4)],X1-.2,z,[(r,y),(r,y+h*.58),(.012,y+h*.75),(.012,y+h),(.001,y+h)],6)
K.box('cromo',X1-.4,X1-.08,F+1.0,F+1.36,-.95,-.25);K.box('scuro',X1-.41,X1-.40,F+1.2,F+1.3,-.9,-.3);K.box('cromo',X1-.4,X1-.08,F+1.0,F+1.3,.2,.85)   # macchine del caffè
for z in(-2.4,-.8,.8,2.4):K.lathe('ottone',B0+.25,z,[(.01,C-.55),(.12,C-.55),(.05,C-.38),(.01,C-.36)],10);K.tube('ottone',[(B0+.25,C-.38,z),(B0+.25,C-.02,z)],.008,4);K.lathe('lampada',B0+.25,z,[(.01,C-.58),(.05,C-.555)],8)
for z in(-2.9,-1.7,-.5,.7,1.9,3.1):K.lathe('ottone',B0-.55,z,[(.2,F),(.03,F+.03),(.03,F+.7)],10);K.lathe('verdep',B0-.55,z,[(.17,F+.7),(.19,F+.74),(.17,F+.79),(.01,F+.8)],12)
# bancone d'ingresso
K.box('legno',-37.6,-36.4,F,F+1.05,-4.7,-3.0,size=.6);K.box('marmo',-37.7,-36.3,F+1.05,F+1.09,-4.8,-2.9);K.box('scuro',-37.2,-36.9,F+1.09,F+1.13,-4.0,-3.5)
def pianta(x,z):
    K.lathe('scuro',x,z,[(.2,F),(.26,F+.42),(.2,F+.42)],12)
    for i in range(16):
        a=i*2.4;l=.55+.25*(i%3);h=.5+.35*(i%4)/3;p=[(x+l*t*math.cos(a)*.8,F+.4+h*math.sin(t*2.2),z+l*t*math.sin(a)*.8) for t in np.linspace(0,1,5)];w=[.01,.05,.06,.045,.004];K.grid('foglia',[[(u-math.sin(a)*k,v,c+math.cos(a)*k) for (u,v,c),k in zip(p,w)],[(u+math.sin(a)*k,v,c-math.cos(a)*k) for (u,v,c),k in zip(p,w)]])
pianta(-39.4,-4.5);pianta(-39.3,2.9);pianta(34.2,4.4);pianta(34.2,-4.4)
# colonne di ciliegio, cassette dell'aria col bordo di legno, faretti
COL=[(x,s*1.9) for x in(-31.2,-20.8,-10.4,0,10.4,20.8,31.2) for s in(-1,1)]
for x,z in COL:K.box('legno',x-.13,x+.13,F,C,z-.13,z+.13,size=.8);K.box('ottone',x-.135,x+.135,F,F+.08,z-.135,z+.135)
for x in np.arange(-34,34,6.2):
    for z in((-3.2,1.6) if int(x)%2 else (3.2,-1.6)):K.box('legno',x-.62,x+.62,C-.09,C,z-.42,z+.42,size=2);K.box('bianco',x-.55,x+.55,C-.12,C-.08,z-.35,z+.35);K.box('grigino',x-.3,x+.3,C-.125,C-.119,z-.12,z+.12)
SPOT=[(x,z) for x in np.arange(-38.6,39,1.95) for z in(-3.9,-1.3,1.3,3.9)]
for x,z in SPOT:K.poly('lampada',[(x+.075*math.cos(a),z+.075*math.sin(a)) for a in np.linspace(0,2*math.pi,9)[:-1]],fr=lambda u,v:(u,C-.012,v),to=(0,0,0))
# vano della scala ovale con la ringhiera d'ottone
SC=(5.2,0.,1.9,.85);el=lambda k,a:(SC[0]+(SC[2]+k)*math.cos(a),SC[1]+(SC[3]+k)*math.sin(a));A_=np.linspace(0,2*math.pi,33)
K.poly('scuro',[el(-.03,a) for a in A_[:-1]],fr=lambda u,v:(u,F+.012,v),to=(0,99,0));K.grid('legno',[[(el(-.03,a)[0],F+.02,el(-.03,a)[1]) for a in A_],[(el(.07,a)[0],F+.02,el(.07,a)[1]) for a in A_]],to=(5.2,99,0))
for i in range(5):K.box('ottone' if i<0 else 'legnor',3.7+.62*i,3.7+.62*i+.5,F+.015,F+.02,-.6,.6)
for h in(.12,.36,.6,.92):K.tube('ottone',[(el(0,a)[0],F+h,el(0,a)[1]) for a in A_],.028 if h>.9 else .016,6)
for a in A_[:-1:3]:x,z=el(0,a);K.tube('ottone',[(x,F,z),(x,F+.94,z)],.026,6);K.lathe('ottone',x,z,[(.001,F+.94),(.04,F+.97),(.001,F+1.02)],6)
# lampade a stelo e secchielli del vino
def stelo(x,z):K.lathe('ottone',x,z,[(.17,F),(.02,F+.03),(.015,F+1.35)],10);K.lathe('paralume',x,z,[(.2,F+1.3),(.17,F+1.62)],16)
stelo(33.2,2.1);stelo(-35.6,2.6);stelo(33.2,-2.1)
def secchio(x,z):K.lathe('cromo',x,z,[(.15,F),(.02,F+.03),(.02,F+.62),(.12,F+.62),(.13,F+.86),(.145,F+.87),(.12,F+.86),(.1,F+.66),(.01,F+.66)],12);K.lathe('bott1',x+.02,z,[(.035,F+.7),(.035,F+.88),(.012,F+.95),(.012,F+1.02),(.001,F+1.02)],6)
SEC=[(-22.1,2.15),(-6.5,-2.15),(14.3,2.15),(24.7,-2.15)]
for x,z in SEC:secchio(x,z)
# ---------- arredi ripetuti (istanze nel gioco) ----------
def sedia():
    k=Kit(TILE)
    k.lathe('verdep',0,.0,[(.225,.43),(.24,.455),(.225,.49),(.12,.505),(.001,.505)],12);k.lathe('legnoc',0,0,[(.20,.40),(.235,.405),(.235,.435),(.21,.44)],12)
    for x,z in((-.17,.17),(.17,.17),(-.18,-.17),(.18,-.17)):k.quad;k.grid('legnoc',[[(x*(1.12 if y<.1 else 1)+a*.02,y,z*(1.15 if y<.1 else 1)+b*.02) for a,b in((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))] for y in(0,.42)],crease=30)
    A=np.linspace(-1.25,1.25,9);q=lambda r,a,y:(r*math.sin(a),y,-r*math.cos(a))
    for r,to in((.232,(0,.7,0)),(.258,None)):k.grid('verdep',[[q(r+.03*(y>.7),a,y) for a in A] for y in(.52,.84)],crease=60,flip=False,to=to or (0,.7,-9))
    B=np.linspace(-1.75,1.75,13);k.tube('legnoc',[q(.275,a,.875-.085*max(0,abs(a)-.9)**1.4) for a in B],.026,6)
    for a in(-1.75,-1.2,1.2,1.75):k.tube('legnoc',[q(.255 if abs(a)<1.5 else .27,a,.42),q(.272,a,.875-.085*max(0,abs(a)-.9)**1.4)],.017,5)
    return k
def tavolo():
    k=Kit(TILE);N=40;r=.78;H=.755
    k.poly('tovaglia',[(r*math.cos(a),r*math.sin(a)) for a in np.linspace(0,2*math.pi,N+1)[:-1]],fr=lambda u,v:(u,H,v),size=.5,to=(0,9,0))
    k.grid('tovaglia',[[((r+d+f*math.sin(9*a+.6))*math.cos(a),y,(r+d+f*math.sin(9*a+.6))*math.sin(a)) for a in np.linspace(0,2*math.pi,N+1)] for y,d,f in((H,0,0),(H-.03,.012,.004),(.42,.035,.03),(.08,.055,.05))],crease=80)
    for i in range(5):
        a=math.radians([30,150,210,270,330][i]);c,s=math.cos(a),math.sin(a);X=lambda u,v:(c*u-s*v,s*u+c*v)   # u verso il bordo, v di lato
        # tovagliolo a ventaglio
        n=7;P_=[];
        for t in(0,1):P_.append([(X(.50-.02*t,0)[0]+(-s)*(.13*t*math.sin(b)),H+.005+t*.15*math.cos(b)*(.8+.2*(j%2)),X(.50,0)[1]+c*(.13*t*math.sin(b))) for j,b in enumerate(np.linspace(-1.35,1.35,n+1))])
        k.grid('tovagliolo',P_,crease=20)
        for (u,v),rr,hh in(((.33,.13),.036,.17),((.31,.03),.033,.13)):x,z=X(u,v);k.lathe('cristallo2',x,z,[(.03,H+.002),(.004,H+.01),(.004,H+hh*.45),(rr,H+hh*.62),(rr*.85,H+hh)],7)
        for v,w in((.17,.008),(.195,.008),(-.17,.011)):
            q=[X(.44,v-w),X(.44,v+w),X(.63,v+w),X(.63,v-w)];k.grid('cromo',[[(q[0][0],H+.004,q[0][1]),(q[1][0],H+.004,q[1][1])],[(q[3][0],H+.004,q[3][1]),(q[2][0],H+.004,q[2][1])]],to=(0,9,0))
    k.box('scuro',-.05,.05,H,H+.2,-.012,.012);k.lathe('cristallo2',.14,.05,[(.045,H+.002),(.055,H+.1),(.035,H+.17),(.042,H+.2)],8);k.lathe('bianco',-.13,-.08,[(.03,H),(.035,H+.05),(.001,H+.06)],8)
    return k
TAV=[];SED=[]
def met(x,z,ang):
    TAV.append((round(x,2),round(z,2),1 if z>=0 else -1))
    for a in ang:a=math.radians(a);SED.append((round(x+1.0*math.cos(a),3),round(z+1.0*math.sin(a)*(1 if z>=0 else 1),3),round(math.degrees(a)%360,1)))
for i in range(1,27):
    x=WX[i]
    for s in(-1,1):
        if s<0 and x<-33.:continue
        met(x,s*3.62,[30*s,150*s,210*s,270*s,330*s])
for x in(-26,-15.6,-5.2,15.6,26):met(x,0,[30,150,210,270,330])
# ============ luce ============
def sfera(n):
    r=np.sqrt((np.arange(n)+.5)/n);p=np.arange(n)*2.39996;return np.c_[r*np.cos(p),r*np.sin(p),np.sqrt(1-r*r)]
NOC=('cristallo','cristallo2','lampada')
def ray_of(Rs,extra=()):
    V=[];Fa=[];o=0
    for R_,dv in Rs:
        for m,d in R_.items():
            if m in NOC:continue
            V.append(d['V']+dv);Fa.append(d['F']+o);o+=len(d['V'])
    for v,f in extra:V.append(v);Fa.append(f+o);o+=len(v)
    return trimesh.Trimesh(np.concatenate(V),np.concatenate(Fa),process=False).ray
def emis(R_,ray,lights,inside,n=56,amb=.30):
    Lh=sfera(n)
    for m,d in R_.items():
        v=d['V'];N=d['N'];t=np.where(np.abs(N[:,1:2])<.9,[[0,1,0]],[[1,0,0]]);T=np.cross(t,N);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;Bt=np.cross(N,T);E=np.zeros((len(N),3));o0=v+N*.025
        for a in range(0,len(N),20000):
            s=slice(a,a+20000);dd=(Lh[None,:,0:1]*T[s][:,None]+Lh[None,:,1:2]*Bt[s][:,None]+Lh[None,:,2:3]*N[s][:,None]).reshape(-1,3);og=np.repeat(o0[s][:,None],n,1).reshape(-1,3)
            loc,ir,_=ray.intersects_location(og,dd,multiple_hits=False);hi=np.zeros(len(og),bool);hi[ir]=1;w=np.ones(len(og));w[ir]=np.clip(np.linalg.norm(loc-og[ir],axis=1)/(3.2 if inside else 5),0,1)**.7
            sky=np.array((.95,1.0,1.06))*(1.5 if inside else 1.)*(np.clip(.75+dd[:,1:2]*.5,.35,1.25));c=np.where(hi[:,None],w[:,None]*amb*np.array((1.,.93,.84)),sky);E[s]=c.reshape(-1,n,3).mean(1)
        for p in lights:
            q=np.array(p)-v;ds=np.linalg.norm(q,axis=1);i=np.flatnonzero(ds<4.6)
            if not len(i):continue
            u=q[i]/ds[i][:,None];c=(N[i]*u).sum(1);j=c>0;i=i[j];u=u[j];c=c[j]
            if not len(i):continue
            loc,ir,_=ray.intersects_location(o0[i],u,multiple_hits=False);ok=np.ones(len(i),bool);ok[ir]=np.linalg.norm(loc-o0[i][ir],axis=1)>ds[i][ir]-.1
            i=i[ok];E[i]+=(c[ok]*np.clip(u[ok][:,1],0,1)**.6/(ds[i]**2+.6)*(1-(ds[i]/4.6)**2)**2)[:,None]*np.array((1.,.80,.56))*.62
        d['E']=E
def alfa(a,q=88):
    f=io.BytesIO();Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA').save(f,'WEBP',quality=q);return f.getvalue()
def scr(t,W_,H_,fg,bg,s=.6,font='DejaVuSans-Bold'):
    im=Image.new('RGB',(W_,H_),bg);d=ImageDraw.Draw(im)
    for i,l in enumerate(t.split('\n')):d.text((W_/2,H_*(i+.5)/len(t.split('\n'))),l,font=ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{font}.ttf',int(H_*s/len(t.split('\n')))),fill=fg,anchor='mm')
    return np.asarray(im,np.float32)
def tx():
    N=256;o={};one=np.ones((N,N,3),np.float32)
    Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N
    o['vetro']=tex.webp(tex.mix(one*(96,118,128),one*(20,27,33),np.clip(Y*1.5+.12*tex.noise(N,N,3,3,4),0,1)),84)
    n=tex.noise(N,N,60,4,3);o['moquette']=tex.webp(one*(142,108,94)*(.74+.42*n+.12*tex.noise(N,N,8,6,3))[...,None],80)
    # soffitto: lamelle d'ottone a quadretti
    q=np.maximum(np.abs((X*8)%1-.5),np.abs((Y*8)%1-.5));k=np.clip((q-.40)/.05,0,1);sh=np.clip(((X*8)%1*.4+(Y*8)%1*.6),0,1);o['soffitto']=tex.webp(tex.mix(one*(172,170,150)*(.62+.55*sh)[...,None],one*(246,214,150),k),88)
    w=tex.wood(N);w=w.mean((0,1))+(w-w.mean((0,1)))*.45;w=w/w.mean((0,1))*np.array((182,96,48));o['legno']=tex.webp(w,82);w2=w/w.mean((0,1))*np.array((92,34,26));o['legnor']=tex.webp(w2,80)
    o['tenda']=tex.webp(one*(214,216,218)*(.86+.12*np.sin(X*2*math.pi*9)+.05*np.sin(X*2*math.pi*23))[...,None],82)
    o['parete']=tex.webp(one*(232,218,190)*(.95+.08*tex.noise(N,N,4,3,5))[...,None],78);o['marmo']=tex.webp(tex.marble(N,N,9,(60,54,50),(150,138,120),.5,6),80)
    o['ponte']=tex.webp(one*(176,182,180)*(.92+.12*tex.noise(N,N,20,5,3))[...,None],76)
    o['uscita']=tex.webp(scr('USCITA',256,64,(255,255,255),(16,120,60)),88);o['nome']=alfa(np.dstack([np.zeros((128,1024,3))+(24,58,108),255-scr('MICHELANGELO',1024,128,(0,0,0),(255,255,255),.95)[...,0]]))
    o['insegna']=tex.webp(scr('RISTORANTE\nMICHELANGELO\nbenvenuti a bordo',512,512,(252,248,238),(18,62,92),.30,'DejaVuSerif-Bold'),88)
    t=np.zeros((64,96,3),np.float32);t[:,:32]=(20,50,140);t[:,32:64]=245;t[:,64:]=(214,34,44);o['tricolore']=tex.webp(t,90)
    return o
if __name__=='__main__':
    RE=finish(EST,5)
    for d in RE.values():   # prua slanciata
        v=d['V'];ok=np.abs(v[:,2])<6.6;v[:,0]-=ok*4.2*np.clip((v[:,0]-42)/13,0,1)**1.6*np.clip((TOP-v[:,1])/TOP,0,1.25)
    RI=finish(I,1.);RS=finish(sedia(),.5);RT=finish(tavolo(),.45);cnt=lambda R_:sum(len(d['F']) for d in R_.values());print('esterno',cnt(RE),'interno',cnt(RI),'sedia',cnt(RS),'tavolo',cnt(RT),len(TAV),'tavoli',len(SED),'sedie → arredi',len(TAV)*cnt(RT)+len(SED)*cnt(RS))
    # occlusori semplici dei tavoli per l'ombra sulla moquette
    ex=[]
    for x,z,_ in TAV:
        a=np.linspace(0,2*math.pi,13)[:-1];v=np.r_[np.c_[x+.8*np.cos(a),np.full(12,F+.06),z+.8*np.sin(a)],np.c_[x+.8*np.cos(a),np.full(12,F+.74),z+.8*np.sin(a)]];f=[(i,(i+1)%12,12+i) for i in range(12)]+[((i+1)%12,12+(i+1)%12,12+i) for i in range(12)]+[(12,12+i,12+i+1) for i in range(1,11)];ex.append((v,np.array(f)))
    for x,z,a in SED:v=np.array([(x+dx,F+.45,z+dz) for dx,dz in((-.21,-.21),(.21,-.21),(.21,.21),(-.21,.21))]);ex.append((v,np.array([(0,1,2),(0,2,3)])))
    emis(RI,ray_of([(RI,0)],ex),[(x,C-.05,z) for x,z in SPOT],True)
    sea=(np.array([(-300,-.1,-300),(300,-.1,-300),(300,-.1,300),(-300,-.1,300)],float),np.array([(0,1,2),(0,2,3)]));emis(RE,ray_of([(RE,0)],[sea]),[],False,48,.5)
    flo=(np.array([(-5,-.01,-5),(5,-.01,-5),(5,-.01,5),(-5,-.01,5)],float),np.array([(0,1,2),(0,2,3)]))
    for R_ in(RS,RT):emis(R_,ray_of([(R_,0)],[flo]),[(1.3,2.2,.4),(-1.3,2.2,-.6),(.2,2.2,1.5)],True,64,.36)
    T_=tx();im=list(T_);L=lambda *a:tuple((c/255)**2.2 for c in a)
    col=dict(bianco=L(240,242,242),carena=L(26,60,52),verde=L(20,104,74),grigino=L(190,196,198),cornice=L(150,156,160),scuro=L(24,25,27),cromo=L(190,194,196),turch=L(38,178,150),arancio=L(236,92,28),arancio2=L(226,140,40),lettino=L(210,216,220),piombo=L(120,124,128),azzurra=L(90,170,220),corda=L(196,184,150),luceb=(1,.95,.8),insegna_b=L(240,240,236),
      crema=L(236,222,194),ottone=L(214,168,86),lampada=(1,.90,.70),cristallo=(.62,.78,.80),cristallo2=(.80,.88,.90),bott1=L(28,58,34),bott2=L(120,60,20),bott3=L(170,190,200),bott4=L(110,20,30),verdep=L(158,186,112),legnoc=L(196,120,52),foglia=L(54,104,48),paralume=(1,.95,.85),tovaglia=L(250,249,246),tovagliolo=L(252,252,252))
    U=dict(KHR_materials_unlit={});ms=[];mats=[]
    def mid(m,un):
        k=m+('_i' if un else '')
        if k not in ms:
            ms.append(k);op=dict(doubleSided=True)
            if un:op['extensions']=U
            if m in('nome','cristallo','cristallo2'):op['alphaMode']='BLEND'
            mats.append((k,im.index(m) if m in T_ else None,col.get(m,(1,1,1)),op))
        return ms.index(k)
    def prs(R_,un,ex_=1.5):
        o=[]
        for m,d in R_.items():
            if un:e=np.ones_like(d['E']) if m in('lampada','uscita','paralume','luceb') else np.clip(1-np.exp(-ex_*d['E']),.02,1)
            else:a=np.clip(d['E'].mean(1,keepdims=True)/.95,0,1);e=np.repeat(.70+.30*a,3,1)
            i=mid(m,un);o.append((i,d['V'],None if un else d['N'],d['U'] if mats[i][1] is not None else None,(e*65535).astype(np.uint16),d['F']))
        return o
    glb('michelangelo-fuori.glb',[('fuori',prs(RE,False))],mats,[T_[k] for k in im])
    ms.clear();mats.clear();glb('michelangelo-dentro.glb',[('sala',prs(RI,True,2.7)),('sedia',prs(RS,True,1.25)),('tavolo',prs(RT,True,1.25))],mats,[T_[k] for k in im])
    json.dump(dict(tav=TAV,sed=SED,col=COL,sec=SEC,sc=SC),open('michelangelo.json','w'),separators=(',',':'))
    for f in('michelangelo-fuori.glb','michelangelo-dentro.glb'):print(f,round(os.path.getsize(f)/1e6,2),'MB')
