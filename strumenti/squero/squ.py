# Squero di San Trovaso, dalle 3 foto di Pietro, sulla pianta vera (OpenStreetMap 138841864).
# Riferimento locale: origine = spigolo sud della riva (angolo coi Ognissanti), x lungo la riva verso nord-est, z verso il rio, y in su (0 = cortile).
# Le misure dei muri stanno anche in `squBuild` (app.js).
import sys,math,os,io,json,numpy as np
from gk import *
import gk,tex,trimesh
_=open('../michelangelo/mich.py').read().split('# ============ luce ============')[1].split('def scr(')[0];exec(_)
from PIL import Image,ImageDraw,ImageFont
TILE=dict(assi=1.6,compens=1.6,cemento=5.,mattoni=1.7,muro=3.,bianco=3.,coppi=1.5,trave=1.1,polvere=4.,lamiera=2.)
K=Kit(TILE);D=Kit(TILE);R=np.random.RandomState(7);rad=math.radians
def PQ(K,m,a,b,y0,y1,st=.7,to=None):   # parete a maglia fitta tra due punti in pianta
    n=max(2,int(math.dist(a,b)/st)+1);ys=np.linspace(y0,y1,max(2,int((y1-y0)/st)+1));t0=TILE.get(m,2.);L=math.dist(a,b)
    K.grid(m,[[(a[0]+(b[0]-a[0])*t,y,a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,n)] for y in ys],UV=[[(L*t/t0,-y/t0) for t in np.linspace(0,1,n)] for y in ys],to=to)
def falda(K,p00,p01,p11,p10,sp=.10,m='coppi',sotto='assi',nu=8,nv=6):   # falda: p00-p01 gronda, p10-p11 colmo
    f=lambda u,v:tuple((A(p00)*(1-u)+A(p01)*u)*(1-v)+(A(p10)*(1-u)+A(p11)*u)*v);Lu=math.dist(p00,p01);Lv=math.dist(p00,p10);U=np.linspace(0,1,nu+1);V=np.linspace(0,1,nv+1)
    K.grid(m,[[tuple(A(f(u,v))+(0,sp,0)) for u in U] for v in V],UV=[[(u*Lu/1.5,-v*Lv/1.5) for u in U] for v in V],to=(0,99,0))
    K.grid(sotto,[[f(u,v) for u in U] for v in V],UV=[[(v*Lv/1.6,u*Lu/1.6) for u in U] for v in V],to=(0,-99,0))
    for a,b in((p00,p01),(p01,p11),(p11,p10),(p10,p00)):K.grid('coppo',[[a,b],[tuple(A(a)+(0,sp,0)),tuple(A(b)+(0,sp,0))]])
def tubi(K,p00,p01,p10,p11,n):   # file di coppi in rilievo lungo la pendenza
    for i in range(n+1):
        u=i/n;a=A(p00)*(1-u)+A(p01)*u;b=A(p10)*(1-u)+A(p11)*u;K.tube('coppo',[tuple(a+(0,.13,0)),tuple(b+(0,.13,0))],.07,5)
def palo(K,m,x,z,y0,y1,r,n=8):K.lathe(m,x,z,[(r,y0),(r*.94,(y0+y1)/2),(r*.9,y1-.05),(r*.6,y1),(.001,y1)],n)
def tetto2(K,x0,x1,z0,z1,e,c,o=.45,asse='z',rl=True):
    if asse=='z':
        m=(x0+x1)/2;k=(c-e)/(m-x0);p=[(x0-o,e-o*k,z0-o),(x0-o,e-o*k,z1+o),(m,c,z1+o),(m,c,z0-o)];q=[(x1+o,e-o*k,z1+o),(x1+o,e-o*k,z0-o),(m,c,z0-o),(m,c,z1+o)];n=int((z1-z0+2*o)/.42)
    else:
        m=(z0+z1)/2;k=(c-e)/(m-z0);p=[(x0-o,e-o*k,z1+o),(x1+o,e-o*k,z1+o),(x1+o,c,m),(x0-o,c,m)];q=[(x1+o,e-o*k,z0-o),(x0-o,e-o*k,z0-o),(x0-o,c,m),(x1+o,c,m)];n=int((x1-x0+2*o)/.42)
    for s in(p,q):
        falda(K,*s);
        if rl:tubi(K,s[0],s[1],s[3],s[2],n)
    a,b=((m,c+.16,z0-o),(m,c+.16,z1+o)) if asse=='z' else ((x0-o,c+.16,m),(x1+o,c+.16,m));K.tube('coppo',[a,b],.12,6)
def fron(K,m,x0,x1,z,e,c,to):   # timpano sulla faccia z
    mx=(x0+x1)/2;P=[(x0,e),(x1,e),(mx,c)];K.poly(m,P,fr=lambda u,v:(u,v,z),uv=lambda u,v:(u/1.6,-v/1.6),cell=1.,size=.8,to=to)
def fin(K,x,y,w,h,z,s=1,per='persv',ax='z'):
    F=(lambda a,b,c:(a,b,z+s*c)) if ax=='z' else (lambda a,b,c:(z+s*c,b,a))
    def bx(m,a0,a1,b0,b1,c0,c1):
        p=F(a0,b0,c0);q=F(a1,b1,c1);K.box(m,*sorted((p[0],q[0])),b0,b1,*sorted((p[2],q[2])))
    bx('pietra',x-w/2-.09,x+w/2+.09,y-.12,y,.0,.12);bx('pietra',x-w/2-.09,x+w/2+.09,y+h,y+h+.12,0,.06);bx('pietra',x-w/2-.09,x-w/2,y,y+h,0,.06);bx('pietra',x+w/2,x+w/2+.09,y,y+h,0,.06);bx('buio',x-w/2,x+w/2,y,y+h,0,.02);bx('telaio',x-.025,x+.025,y,y+h,.02,.045);bx('telaio',x-w/2,x+w/2,y+h*.6,y+h*.6+.04,.02,.045)
    if per:
        for d in(-1,1):a=x+d*(w/2+.09);bx(per,*sorted((a,a+d*w*.52)),y-.02,y+h+.02,.01,.06)
# ---------------- cortile e scivolo
Y=[(-.4,0),(21,0),(21,-12.2),(17,-12.2),(17,-19.2),(10.2,-19.2),(10.2,-24),(5.5,-24),(5.5,-14),(-.7,-14)]
K.poly('cemento',Y,fr=lambda u,v:(u,.035,v),uv=lambda u,v:(u/5,v/5),cell=1.2,size=.9,to=(0,99,0))
K.grid('alghe',[[(x,y,z) for x in np.linspace(-.4,21,18)] for z,y in((0,.035),(.9,-.28),(1.8,-.62),(4.2,-1.25))],UV=[[(x/5,t) for x in np.linspace(-.4,21,18)] for t in(0,.33,.66,1)],to=(0,99,2))
for x in np.linspace(1.2,20,8):K.box('trave',x-.09,x+.09,.0,.075,-12 if x>5.5 else -13.6,-.1,size=1.5)   # travi annegate nel cortile
K.box('pietra',-.75,-.35,-.9,.10,-14,.1,size=1);
# ---------------- 1) tesa di legno a sinistra: aperta davanti, ci si entra
X0,X1,Z0,Z1,E,C=-.7,5.6,-27.3,-14.,3.25,5.15
PQ(K,'mattoni',(X0,Z0),(X0,Z1),0,1.2);PQ(K,'assi',(X0,Z0),(X0,Z1),1.2,E);PQ(K,'assi',(X1,Z0),(X1,Z1),0,E);PQ(K,'mattoni',(X0,Z0),(X1,Z0),0,E);fron(K,'mattoni',X0,X1,Z0,E,C,None);fron(K,'assi',X0,X1,Z1,E-.02,C,None)
for a in(X0,X1-.32):K.box('mattoni',a,a+.32,0,E,Z1-.32,Z1+.02,size=.8)
K.box('trave',X0,X1,E-.28,E,Z1-.12,Z1+.06,size=1);K.box('assi',X0+.32,1.0,.05,E-.28,Z1-.06,Z1,size=.8);
K.at(T3(X1-.33,0,Z1,ry=rad(62)),lambda:K.box('assi',-1.5,0,.06,E-.32,-.05,.0,size=.8))   # portone aperto
tetto2(K,X0,X1,Z0,Z1,E,C,.4)
K.poly('polvere',[(X0,Z0),(X1,Z0),(X1,Z1),(X0,Z1)],fr=lambda u,v:(u,.03,v),uv=lambda u,v:(u/4,v/4),cell=.8,size=.5,to=(0,99,-20))
zc=(X0+X1)/2
for z in np.arange(-25.6,-14.5,2.75):   # capriate: catena, puntoni, monaco, saette
    K.box('trave',X0,X1,E-.16,E+.06,z-.1,z+.1,size=1)
    for s in(-1,1):K.tube('travet',[(zc+s*3.1,E+.04,z),(zc,C-.14,z)],.085,5);K.tube('travet',[(zc+s*.1,E+.35,z),(zc+s*1.3,E+.98,z)],.05,4)
    K.box('trave',zc-.08,zc+.08,E,C-.1,z-.07,z+.07)
for x in(X0+1.1,X0+2.1,X1-2.1,X1-1.1):y=E+(C-E)*(1-abs(x-zc)/3.15)-.1;K.tube('travet',[(x,y,Z0),(x,y,Z1)],.06,4)
for x,z in((.7,-16.6),(3.6,-17.6),(.9,-20.2),(3.7,-21),(2.4,-24.2),(4.3,-24.6)):K.box('bianco',x-.65,x+.65,E-.24,E-.19,z-.07,z+.07);K.box('luce',x-.6,x+.6,E-.27,E-.235,z-.045,z+.045)   # neon
K.quad('luce',(3.0,1.35,Z0+.03),(3.7,1.35,Z0+.03),(3.7,2.45,Z0+.03),(3.0,2.45,Z0+.03),to=(3,1,-10))   # finestre in fondo
for x in(3.0,3.34,3.68):K.box('telaio',x-.02,x+.02,1.35,2.45,Z0+.03,Z0+.07)
K.quad('luce',(X0+.03,1.7,-22.8),(X0+.03,1.7,-22.0),(X0+.03,2.4,-22.0),(X0+.03,2.4,-22.8),to=(9,1,-22))
# legname: mensole con le tavole, compensati appoggiati, dime curve, banchi e cavalletti
for y in(1.95,2.35,2.75):
    for z in(-24.5,-21.5,-18.5,-15.5):K.box('trave',X0+.02,X0+.75,y-.09,y,z-.05,z+.05)
    for i in range(6):a=X0+.08+.11*i;z=-25+R.uniform(0,1.4);K.box('compens',a,a+.095,y+.0,y+.05+.05*(i%3),z,z+R.uniform(6,9.4),size=2)
for i,(z,w,h,m) in enumerate(((-20.6,2.1,1.5,'compens'),(-19.2,1.8,1.25,'compens2'),(-18.2,1.5,1.4,'compens'),(-20.0,1.2,.95,'compens2'),(-17.2,1.1,1.1,'compens'))):
    b=X0+.75+.07*i;K.grid(m,[[(b,.05,z-w/2),(b,.05,z+w/2)],[(b-.52,h,z-w/2),(b-.52,h,z+w/2)]],to=(9,1,z),size=.7)
for i in range(9):   # dime di ordinate appese
    z=-24.6+i*.42;K.tube('compens',[(X0+.09,1.85-.75*math.sin(t),z+.34*(1-math.cos(t))) for t in np.linspace(0,1.45,6)],.035,4)
def cavalletto(K,x,z,l=1.,h=.72,ry=0,m='grigiol'):
    def f():
        K.box(m,-l/2,l/2,h-.1,h,-.07,.07)
        for a in(-1,1):
            for b in(-1,1):K.tube(m,[(a*(l/2-.12),h-.06,0),(a*(l/2-.02),0.03,b*.3)],.04,4)
    K.at(T3(x,0,z,ry=ry),f)
for z in(-16.0,-17.8):cavalletto(K,.75,z,.95)
K.box('compens',.35,1.15,.72,.77,-18.4,-15.2,size=.8)
for i in range(16):z=-18.2+R.uniform(0,1);x=.4+R.uniform(0,.55);K.box(('compens','compens2')[i%2],x,x+R.uniform(.05,.13),.77+.03*(i//3),.80+.03*(i//3),z,z+R.uniform(1,2.3))
for z in(-21.4,-23.0):cavalletto(K,1.5,z,.9,.85)
K.box('trave',1.0,2.0,.85,.93,-23.4,-21.0,size=.8);K.box('scuro',1.2,1.6,.93,1.2,-22.6,-22.1);K.box('giallo',1.65,1.85,.93,1.1,-21.6,-21.3)
for i in range(14):K.tube('compens',[(2.2+i*.07,.04,-26.9+.02*i),(2.05+i*.09,2.3+R.uniform(0,.7),-27.2)],.028,4)   # listelli in fondo
for x in(4.55,4.95):K.tube('lamieram',[(x,.03,-26.6),(x,2.3,-27.15)],.03,5)
for j in range(6):y=.3+.35*j;K.tube('lamieram',[(4.55,y,-26.6-.55*y/2.3),(4.95,y,-26.6-.55*y/2.3)],.02,4)
def fusto(K,x,z,m,h=.88):K.lathe(m,x,z,[(.29,.03),(.3,.06),(.3,.32),(.315,.34),(.3,.36),(.3,.6),(.315,.62),(.3,.64),(.3,h),(.27,h+.01),(.01,h)],16)
fusto(K,.05,-14.75,'blu');fusto(K,1.4,-25.9,'blu2');K.tube('rosso',[(.3,.06,-14.6),(.9,.06,-15.4),(1.35,.06,-16.6),(1.1,.06,-18.0),(1.6,.06,-19.2)],.022,5)
for z in(-25.4,-24.6):K.lathe('trucio',2.3,z,[(.55,.03),(.35,.12),(.05,.22),(.001,.23)],10)
# ---------------- barche: scafo da sezioni
def scafo(K,m,L,bw,h0,hp,hs,kr,mi=None,bordo='legnoc',tq=.0,n=26):
    T=np.linspace(0,1,n+1);w=lambda t:bw/2*max(0,math.sin(math.pi*min(1,(t*(1-tq)+tq))))**.62;sh=lambda t:h0+(hp-h0)*max(0,(t-.5)*2)**2.2+(hs-h0)*max(0,(.5-t)*2)**2.2;ke=lambda t:kr*(2*abs(t-.5))**2.6
    G=[];I=[];EL,ER=[],[]
    for t in T:
        x=(t-.5)*L;a=w(t);y1=sh(t);y0=ke(t);G.append([(x,y1,-a),(x,y0+(y1-y0)*.42,-a*.86),(x,y0,-a*.52),(x,y0,a*.52),(x,y0+(y1-y0)*.42,a*.86),(x,y1,a)]);I.append([(x,y1,-a*.94),(x,y0+.09,-a*.5),(x,y0+.09,a*.5),(x,y1,a*.94)]);EL.append((x,y1,-a));ER.append((x,y1,a))
    K.grid(m,G,crease=50);K.grid(mi or bordo,I,crease=50);K.tube(bordo,EL,.032,5);K.tube(bordo,ER,.032,5);return w,sh,ke
def gondola(K):
    w,sh,ke=scafo(K,'nero',10.8,1.42,.62,1.35,1.15,.66,'nerom','nero')
    fe=[(5.28,.95),(5.40,1.30),(5.46,1.62),(5.40,1.90),(5.24,2.02),(5.06,1.94),(5.10,1.78),(5.22,1.70),(5.24,1.50),(5.16,1.28),(5.04,1.02)]
    K.poly('ferro',fe,fr=lambda u,v:(u,v,.018));K.poly('ferro',fe,fr=lambda u,v:(u,v,-.018),flip=True)
    for i in range(6):y=1.02+.115*i;K.box('ferro',5.30+.02*i,5.56+.015*i,y,y+.07,-.02,.02)
    K.tube('nero',[(-5.3,1.1,0),(-5.52,1.35,0),(-5.5,1.6,0),(-5.36,1.62,0)],.03,5)
    K.box('nerom',1.6,4.6,.72,.78,-.42,.42);K.box('nerom',-4.4,-2.2,.60,.66,-.45,.45);K.box('rossos',-1.0,-.3,.4,.62,-.5,.5);K.box('rossos',-1.12,-.98,.5,1.05,-.5,.5);K.box('oro',-1.15,-.96,1.03,1.09,-.5,.5);K.box('rossos',.9,1.35,.35,.5,-.5,.5)
    K.tube('trave',[(-2.3,.6,.62),(-2.28,.95,.66),(-2.2,1.15,.6),(-2.34,1.2,.68)],.05,5)
def cav2(K,x,z,h,ry=0,l=1.3):cavalletto(K,x,z,l,h,ry)
# la gondola sui cavalletti (9.4, .74, -2.7) la mette squBuild in app.js col modello gtvenice/gondole.glb
for x in(6.6,12.2):cav2(K,x,-2.7,.76,math.pi/2,1.5)
K.at(T3(8.1,.42,-9.2,ry=-math.pi/2),lambda:(scafo(K,'verdeb',6.2,1.45,.55,.95,.72,.3,'legnoc','legnoc'),[K.box('legnoc',x,x+.28,.42,.46,-.55,.55) for x in(-1.8,.2,1.6)]))
for z in(-10.8,-7.6):cav2(K,8.1,z,.46,0,1.5)
K.at(T3(18.6,.42,-7.8,ry=-math.pi/2),lambda:(scafo(K,'rosso',5.6,1.6,.6,.95,.78,.26,'legnoc','legnoc'),[K.box('legnoc',x,x+.28,.44,.48,-.6,.6) for x in(-1.5,.3)]))
for z in(-9.2,-6.4):cav2(K,18.6,z,.46,0,1.6)
K.at(T3(13.4,1.02,-12.6,ry=-math.pi/2,rx=math.pi),lambda:gondola(K) if 0 else scafo(K,'nero',9.6,1.42,.5,.9,.8,.5,'nerom','nero'))   # scafo di gondola capovolto
for z in(-15.2,-10.2):cav2(K,13.4,z,.5,0,1.5)
# barca verde col telo rosso, dentro la tesa (foto 2)
def telo():
    w,sh,ke=scafo(K,'verdeb2',6.,1.9,.75,1.1,.85,.28,'legnol','legnol',.06);G=[]
    for t in np.linspace(.0,.66,12):
        x=(t-.5)*6;a=w(t)*1.03;y=sh(t);h=.62*math.sin(math.pi*min(1,.16+t*1.1))**.5;G.append([(x,y-.12,-a*1.02)]+[(x,y+h*math.cos(b)**.8 if abs(b)<1.56 else y,a*math.sin(b)) for b in np.linspace(-1.5,1.5,9)]+[(x,y-.12,a*1.02)])
    K.grid('telor',G,crease=70);K.box('legnol',1.0,2.2,.78,.82,-.62,.62);K.tube('bianco',[(-.0,1.5,-.9),(.35,1.62,0),(.0,1.5,.9)],.018,4)
K.at(T3(3.75,.28,-22.9,ry=-math.pi/2+.10),telo)
for z in(-24.4,-21.6):cav2(K,3.75,z,.32,0,1.5)
# ---------------- 2) tettoia bassa e passaggio verso il campo (portone: serve per entrare a piedi)
falda(K,(5.72,2.75,-15.2),(10.25,2.75,-15.2),(10.25,3.5,-24.0),(5.72,3.5,-24.0),.07,'lamiera')
for x in(5.85,8.0,10.0):palo(K,'travet',x,-15.4,0,2.75,.08)
K.box('trave',5.5,10.2,2.6,2.76,-15.5,-15.3)
PW,PE=6.7,8.9
for a,b in((5.6,PW),(PE,10.2)):PQ(K,'mattoni',(a,-23.95),(b,-23.95),0,4.6)
PQ(K,'mattoni',(PW,-23.95),(PE,-23.95),2.55,4.6);PQ(K,'mattoni',(PW,-23.95),(PW,-27.75),0,2.55);PQ(K,'mattoni',(PE,-23.95),(PE,-27.75),0,2.55);PQ(K,'muro',(5.6,-27.75),(PW,-27.75),0,4.6);PQ(K,'muro',(PE,-27.75),(10.2,-27.75),0,4.6);PQ(K,'muro',(PW,-27.75),(PE,-27.75),2.55,4.6)
K.poly('assi',[(PW,-27.75),(PE,-27.75),(PE,-23.95),(PW,-23.95)],fr=lambda u,v:(u,2.55,v),to=(0,-9,0));K.poly('cemento',[(PW,-28.3),(PE,-28.3),(PE,-23.9),(PW,-23.9)],fr=lambda u,v:(u,.032,v),cell=.8,to=(0,99,0))
falda(K,(5.4,4.6,-28.1),(10.3,4.6,-28.1),(10.3,5.3,-23.6),(5.4,5.3,-23.6),.1)
K.box('pietra',PW-.2,PW,0,2.6,-27.95,-27.7);K.box('pietra',PE,PE+.2,0,2.6,-27.95,-27.7);K.box('pietra',PW-.2,PE+.2,2.55,2.78,-27.95,-27.7)
for s,x in((1,PW+.02),(-1,PE-.02)):K.at(T3(x,0,-27.6,ry=-s*rad(82)),lambda:K.box('persv',0 if s>0 else -1.05,1.05 if s>0 else 0,.05,2.5,-.04,.04))
K.quad('insegna',(PE+.1,2.9,-27.98),(PW-.1,2.9,-27.98),(PW-.1,3.5,-27.98),(PE+.1,3.5,-27.98),to=(7,3,-99))
for i in range(12):K.box(('compens','trave','grigiol')[i%3],9.0+.08*i,9.07+.08*i,.04,1.4+R.uniform(0,1.1),-23.6+.02*i,-23.4+.02*i)
fusto(K,9.6,-16.2,'blu2');fusto(K,9.0,-16.0,'ferro2');cavalletto(K,9.4,-19,1.2);K.box('compens',8.9,9.9,.72,.8,-20.2,-18,size=.8);K.box('rosso',9.1,9.5,.8,1.05,-19.6,-19.1);K.box('blu',9.3,9.7,.8,1.0,-18.8,-18.4)
# ---------------- 3) casa di mattoni col camino
def casa(x0,x1,z0,z1,e,m,facce='flrb'):
    if 'f' in facce:PQ(K,m,(x0,z1),(x1,z1),0,e)
    if 'b' in facce:PQ(K,m,(x0,z0),(x1,z0),0,e)
    if 'l' in facce:PQ(K,m,(x0,z0),(x0,z1),0,e)
    if 'r' in facce:PQ(K,m,(x1,z0),(x1,z1),0,e)
casa(10.2,17,-27.75,-19.,6.1,'mattoni')
for x in(10.2,17.):K.poly('mattoni',[(-27.75,6.1),(-19,6.1),(-23.37,7.7)],fr=lambda u,v:(x,v,u),uv=lambda u,v:(u/1.7,-v/1.7),cell=1.,size=.8)
tetto2(K,10.2,17,-27.75,-19.,6.1,7.7,.35,'x')
for x,y in((11.2,3.7),(15.8,3.7)):fin(K,x,y,.85,1.35,-19.)
fin(K,11.3,1.0,.9,1.2,-19.);K.box('assi',15.0,16.2,.05,2.2,-19.02,-18.94,size=.8);K.box('pietra',14.9,16.3,2.2,2.34,-19.02,-18.9)
for x,y in((11.6,3.7),(13.6,3.7),(15.6,3.7),(11.6,1.1),(15.6,1.1)):fin(K,x,y,.8,1.3,-27.75,-1)
cx,cz=13.3,-18.35   # camino: base larga, gola, testa alla veneziana
K.box('mattoni',cx-.85,cx+.85,0,1.5,cz-.65,cz+.6,size=.8)
K.grid('mattoni',[[(cx+a*w,y,cz+b*d) for a,b in((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))] for y,w,d in((1.5,.85,.62),(2.4,.52,.5),(5,.46,.46),(8.2,.42,.42))],crease=20,size=.8);K.box('mattoni',cx-.55,cx+.55,8.2,8.45,cz-.55,cz+.55);K.box('mattoni',cx-.48,cx+.48,8.45,9.1,cz-.48,cz+.48);K.box('pietra',cx-.6,cx+.6,9.1,9.22,cz-.6,cz+.6);K.box('coppo',cx-.4,cx+.4,9.22,9.5,cz-.4,cz+.4)
for i in range(10):K.tube(('rosso','blu','trave','compens','bianco')[i%5],[(11.9-.09*i,.04,-18.2),(12.0-.09*i,1.7+.1*(i%4),-18.9)],.03,4)   # remi e pali appoggiati
# ---------------- 4) casa bianca e ala lunga col ballatoio
casa(17,21.,-27.75,-19.4,8.2,'bianco');
for z in(-27.75,-19.4):fron(K,'bianco',17,21.,z,8.2,9.5,None)
tetto2(K,17,21.,-27.75,-19.4,8.2,9.5,.3,'z')
for y in(5.9,):fin(K,18.1,y,.8,1.2,-19.4,1,'persv');fin(K,19.9,y,.8,1.2,-19.4,1,'persv')
for z in(-25.5,-22):fin(K,z,5.9,.8,1.2,17.,-1,'persv','x')
casa(17,27.6,-19.4,-12.,5.0,'assi','flr');PQ(K,'mattoni',(17.02,-11.97),(27.6,-11.97),0,2.4);PQ(K,'mattoni',(16.97,-19.4),(16.97,-12),0,2.4)
falda(K,(16.5,4.7,-11.5),(16.5,4.7,-19.6),(22.6,7.0,-19.6),(22.6,7.0,-11.5));tubi(K,(16.5,4.7,-11.5),(16.5,4.7,-19.6),(22.6,7.0,-11.5),(22.6,7.0,-19.6),18);falda(K,(28,4.9,-19.6),(28,4.9,-11.5),(22.6,7.0,-11.5),(22.6,7.0,-19.6))
K.poly('assi',[(17,5),(27.6,5),(22.6,6.95)],fr=lambda u,v:(u,v,-12.),cell=1.,size=.8)
casa(21,27.6,-27.75,-19.4,5.0,'mattoni','br');falda(K,(28,4.9,-28.1),(28,4.9,-19.4),(20.9,7.2,-19.4),(20.9,7.2,-28.1))
for x in(12,):pass
for x,m in((23,1),(25.6,1)):fin(K,x,1.1,.8,1.2,-27.75,-1);fin(K,x,3.3,.8,1.1,-27.75,-1)
fin(K,18.7,3.0,.8,1.1,-12.,1,'persv');fin(K,-15.7,3.0,.9,1.1,17.,-1,'persv','x');K.box('assi',18.,19.3,.05,2.1,-12.0,-11.9,size=.8)
# ala verso l'acqua: sotto aperta e scura, sopra ballatoio di legno coi vasi
casa(22.2,27.6,-12,-3.4,4.6,'assi','flr');PQ(K,'mattoni',(27.62,-12),(27.62,-3.4),0,2.4)
falda(K,(20.4,4.15,-3.0),(20.4,4.15,-12.2),(24.4,6.1,-12.2),(24.4,6.1,-3.0));tubi(K,(20.4,4.15,-3.0),(20.4,4.15,-12.2),(24.4,6.1,-3.0),(24.4,6.1,-12.2),21);falda(K,(28,4.4,-12.2),(28,4.4,-3.),(24.4,6.1,-3.),(24.4,6.1,-12.2))
K.poly('assi',[(22.2,4.6),(27.6,4.6),(24.4,6.05)],fr=lambda u,v:(u,v,-3.4),cell=1.,size=.8)
K.box('assi',20.75,22.2,2.5,2.62,-12,-3.4,size=1.2)
for z in np.linspace(-11.8,-3.6,5):palo(K,'travet',20.9,z,0,4.3,.085);K.tube('travet',[(20.9,2.0,z),(21.6,2.5,z)],.05,4)
for y in(3.05,3.5):K.box('trave',20.84,20.92,y,y+.07,-12,-3.4,size=1.2)
for z in np.arange(-11.9,-3.4,.16):K.box('trave',20.86,20.90,2.62,3.5,z,z+.05)
for z in(-10.6,-8.6,-6.6,-4.6):K.box('persv',20.6,20.84,2.86,3.06,z-.45,z+.45);[K.lathe('foglia',20.72,z-.36+.12*i,[(.03,3.04),(.1,3.12),(.07,3.26),(.001,3.32)],6) for i in range(7)]
for z in(-10.2,-7.6,-5.2):K.box('buio',22.17,22.2,2.7,4.2,z-.45,z+.45)
def ciam(x,y,z,m):K.tube(m,[(x,y+.3*math.cos(a),z+.3*math.sin(a)) for a in np.linspace(0,2*math.pi,14)],.06,6)
for i,(z,y,m) in enumerate(((-10.8,1.7,'arancio'),(-10.1,1.65,'bianco'),(-9.4,1.75,'rosso'),(-8.7,1.6,'arancio'),(-8.0,1.72,'bianco'),(-10.4,1.1,'bianco'),(-9.0,1.05,'arancio'))):ciam(22.1,y,z,m)
for i in range(14):y=.04+.09*(i%7);x=21.0+.17*(i//7)*2;K.box(('grigiol','trave','compens')[i%3],x,x+.3,y,y+.07,-7.6+R.uniform(0,.5),-3.6+R.uniform(-.3,.5))   # cataste di tavole
for x,z in((21.5,-11.2),(21.4,-9.7)):K.lathe('telob',x,z,[(.75,.04),(.6,.35),(.25,.62),(.001,.68)],9)
# casotto sull'acqua
casa(21.1,27.6,-3.2,1.7,2.75,'assi','lrb');PQ(K,'assi',(21.4,1.7),(24.0,1.7),0,2.75);PQ(K,'assi',(26.0,1.7),(27.6,1.7),0,2.75);PQ(K,'buio',(24,1.62),(26,1.62),0,2.5)
for x in(21.1,23.7,25.9,27.2):K.box('mattoni',x,x+.4,-.9,2.75,1.4,1.8,size=.8)
fron(K,'assi',21.1,27.6,1.7,2.75,4.3,None);tetto2(K,21.1,27.6,-3.2,1.7,2.75,4.3,.4);K.box('pietra',21,27.7,-.9,.05,1.3,1.9,size=1.)
K.poly('polvere',[(21,-12),(27.6,-12),(27.6,1.7),(21,1.7)],fr=lambda u,v:(u,.03,v),cell=1.4,to=(0,99,0))
# pali d'ormeggio sull'angolo
for x,z,h in((-1.15,.7,1.5),(-.35,1.25,1.7),(.75,1.0,1.55),(2.7,1.1,1.75),(3.9,.9,1.5)):palo(K,'travet2',x,z,-1.6,h,.17,9)
for x,z in((-1.4,-6),(-1.4,-10)):palo(K,'travet2',x,z,-1.6,1.3,.13,8)
def tx():
    o={};N=256;Yy,Xx=np.mgrid[0:N,0:N].astype(np.float32)/N;one=np.ones((N,N,3),np.float32)
    def assi(c,seed,n=8,amp=.5):
        r=np.random.RandomState(seed);g=tex.noise(N,N,6,seed,4);v=np.zeros((N,N));
        for i in range(n):a=slice(int(i*N/n),int((i+1)*N/n));v[:,a]=r.uniform(-.5,.5)
        str_=tex.noise(N,N,4,seed+3,3)*0+np.repeat(np.random.RandomState(seed+5).rand(1,N),N,0);e=np.minimum((Xx*n)%1,1-(Xx*n)%1);return one*c*np.clip(.86+amp*.34*v+.22*(g-.5)+.16*(str_-.5),.3,1.4)[...,None]*np.clip(.35+e/.05,0,1)[...,None]
    o['assi']=tex.webp(assi((92,72,56),4,8,.9),84);o['compens']=tex.webp(assi((206,168,112),6,3,.35),82);o['trave']=tex.webp(assi((120,84,56),9,4,.6),80)
    a=tex.mattoni(512);o['mattoni']=tex.webp(a*np.array((.98,.92,.88)),84);a=tex.coppi(256);o['coppi']=tex.webp(a,84)
    a=tex.intonaco(512);a=a/a.mean((0,1));sp=np.clip((tex.noise(512,512,7,3,5)-.60)/.05,0,1);b=tex.mattoni(512);o['muro']=tex.webp(tex.mix(np.clip(a*(206,150,112),0,255),b,sp),82);o['bianco']=tex.webp(np.clip(a*(226,220,204),0,255),78)
    n=tex.noise(512,512,8,5,6);m=tex.noise(512,512,40,2,3);o['cemento']=tex.webp(np.ones((512,512,3))*(150,146,132)*(.72+.42*n+.12*m)[...,None],80)
    Y5=np.mgrid[0:512,0:512][0]/512;g=np.clip(Y5*2.6+.7*(n-.5),0,1);o['alghe']=tex.webp(tex.mix(np.ones((512,512,3))*(142,138,122)*(.75+.4*n)[...,None],np.ones((512,512,3))*(78,88,48)*(.55+.6*m)[...,None],g*np.clip(.62+.9*(n-.35),.35,.95)),82)
    o['polvere']=tex.webp(np.ones((512,512,3))*(128,126,122)*(.74+.34*n+.16*m)[...,None],78);o['lamiera']=tex.webp(one*(150,62,50)*(.72+.2*np.sin(Xx*2*math.pi*10)+.25*tex.noise(N,N,9,7,4))[...,None],80)
    o['insegna']=tex.webp(scr('SQUERO DI SAN TROVASO',512,128,(60,34,20),(214,196,160),.24,'DejaVuSerif-Bold'),88)
    return o
_=open('../michelangelo/mich.py').read();exec('def scr('+_.split('def scr(')[1].split('def tx():')[0])
if __name__=='__main__':
    RE=finish(K,3.);n=sum(len(d['F']) for d in RE.values());print('triangoli',n)
    emis(RE,ray_of([(RE,0)]),[],False,40,.42)
    T_=tx();im=[k for k in T_ if k in RE];L=lambda *a:tuple((c/255)**2.2 for c in a)
    col=dict(coppo=L(176,98,66),pietra=L(214,208,194),buio=L(22,24,26),telaio=L(70,48,34),persv=L(52,78,58),travet=L(96,68,48),travet2=L(92,80,68),grigiol=L(150,140,126),nero=L(20,20,22),nerom=L(40,34,32),ferro=L(196,200,204),ferro2=L(120,96,70),rosso=L(176,40,34),rossos=L(120,18,26),oro=L(206,164,80),verdeb=L(40,120,74),verdeb2=L(20,104,72),legnoc=L(170,112,62),legnol=L(190,112,44),telor=L(128,30,44),telob=L(40,110,190),blu=L(30,84,160),blu2=L(26,60,120),giallo=L(220,180,40),arancio=L(230,96,30),lamieram=L(180,184,188),trucio=L(208,170,112),compens2=L(222,190,140),foglia=L(66,120,52),luce=(1,1,1))
    ms=[];mats=[];pr=[]
    for m,d in RE.items():
        ms.append(m);mats.append((m,im.index(m) if m in T_ else None,col.get(m,(1,1,1)),dict(doubleSided=True)));a=np.clip(d['E'].mean(1,keepdims=True)/.95,0,1);e=np.repeat(np.ones_like(a) if m=='luce' else .36+.64*a,3,1);pr.append((ms.index(m),d['V'],d['N'],d['U'] if m in T_ else None,(e*65535).astype(np.uint16),d['F']))
    glb('squero.glb',[('squero',pr)],mats,[T_[k] for k in im]);print(round(os.path.getsize('squero.glb')/1e6,2),'MB',len(ms),'disegni')
