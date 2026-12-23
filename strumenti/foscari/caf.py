# Ca' Foscari (sede centrale): palazzo, Ca' Giustinian, corte col muro merlato e portale, Ponte Foscari
# riferimento locale: x verso nord lungo la facciata (0 = centro), z verso il Canal Grande, y in alto
import sys,math,os,cv2,numpy as np
from gk import *
import gk,tex,trimesh
from shapely.geometry import Polygon,Point,box as sbox,LineString
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
gk.LR,gk.LC=5,3
TILE=dict(pietra=4.,mattoni=2.,coppi=2.4,intonaco=5.,masegni=3.,assi=1.6,foglie=1.5)
B=Kit(TILE);D=Kit(TILE);B.amico=D;P='pietra';MA='mattoni';IN='intonaco';HB=-1.3
def frame(p,q):
    d=A(q)-A(p);L=np.linalg.norm(d);d/=L;M=np.eye(4);M[0,0],M[2,0]=d;M[0,2],M[2,2]=-d[1],d[0];M[0,3],M[2,3]=p;return M,L
def estr(K,m,G,z0,z1,cell=None,back=False,side=None):
    for g in getattr(G,'geoms',[G]):
        if g.geom_type!='Polygon' or g.area<1e-4:continue
        g=orient(g.simplify(.006));e=list(g.exterior.coords)[:-1];hs=[list(h.coords)[:-1] for h in g.interiors]
        K.poly(m,e,hs,fr=lambda u,v:(u,v,z1),cell=cell)
        if back:K.poly(m,e,hs,fr=lambda u,v:(u,v,z0),cell=cell,flip=True)
        for r in [e]+hs:r=r+[r[0]];K.grid(side or m,[[(x,y,z) for x,y in r] for z in(z0,z1)],crease=45)
TRI=[(1,0),(1.0,.25),(.94,.44),(.82,.56),(.66,.60),(.69,.80),(.60,1.02),(.44,1.22),(.26,1.38),(.11,1.56),(0,1.78)]
PUN=[(1,0),(.98,.33),(.88,.70),(.68,1.03),(.42,1.28),(.2,1.45),(.07,1.60),(0,1.78)]
TON=[(math.cos(a),math.sin(a)) for a in np.linspace(0,math.pi/2,8)]
def luce_(kind,cx,y0,ys,r):
    if kind=='r':return Polygon([(cx-r,y0),(cx+r,y0),(cx+r,ys),(cx-r,ys)])
    T=dict(t=TRI,p=PUN,o=TON)[kind];R=[(cx+a*r,ys+b*r) for a,b in T];return Polygon([(cx-r,y0),(cx+r,y0)]+R+[(2*cx-x,y) for x,y in reversed(R[:-1])])
def quad(cx,cy,r):return unary_union([Point(cx+dx*r*.52,cy+dy*r*.52).buffer(r*.50,5) for dx,dy in((1,0),(-1,0),(0,1),(0,-1))]+[Point(cx,cy).buffer(r*.4,4)])
def infisso(K,g,z=-.34,cross=True,grata=False):
    x0,y0,x1,y1=g.bounds;ps=list(orient(g).exterior.coords)[:-1];w=x1-x0;h=y1-y0;c=(x0+x1)/2;K.poly('finestra' if cross else 'vetro',ps,fr=lambda u,v:(u,v,z),uv=lambda u,v:((u-x0)/w,1-(v-y0)/h) if cross else (u/2.5,-v/4.5))
    if grata:
        for i in range(1,6):D.box('ferro',x0+w*i/6-.015,x0+w*i/6+.015,y0,y1-(.10+.75*w*abs(i-3)/6),z+.22,z+.25,skip='bdu')
        for j in range(1,int(h/.45)):D.box('ferro',x0,x1,y0+j*.45-.015,y0+j*.45+.015,z+.215,z+.24,skip='blr') if y0+j*.45<y1-w*.9 else None
HOL=[]
def fin(K,kind,cx,y0,ys,r,w=.2,d=.10,m=P,sill=True,pan=None,quad4=False,grata=False,cross=True):
    """finestra: buco nel muro (in HOL), cornice di pietra, davanzale, infisso; pan=(mezza larghezza, y sopra): pannello di marmo col traforo"""
    g=luce_(kind,cx,y0,ys,r);HOL.append(g)
    if pan:
        S=sbox(cx-pan[0],y0-.12,cx+pan[0],pan[1]).difference(g)
        if quad4:
            t=g.bounds[3];q=[quad(cx+s*r*.62,t+.16,.30) for s in(-1,1)]
            hole=unary_union(q).intersection(sbox(cx-pan[0]+.1,0,cx+pan[0]-.1,pan[1]-.12)).difference(g.buffer(.09));S=S.difference(hole);k=[h for h in getattr(hole,'geoms',[hole])];[K.poly('vetro',list(orient(h).exterior.coords)[:-1],fr=lambda u,v:(u,v,.01)) for h in k if h.area>.01]
        estr(K,P,S,0,d);estr(D,P,g.buffer(.13,join_style=2,mitre_limit=2).intersection(sbox(-99,y0,99,99)).difference(g),d,d+.06)
        estr(D,P,S.envelope.difference(S.envelope.buffer(-.08)),d,d+.05)
    else:estr(K,m,g.buffer(w,join_style=2,mitre_limit=2.2).intersection(sbox(-99,y0-(0 if sill else w),99,99)).difference(g),0,d)
    if sill:K.box(P,cx-r-w-.1,cx+r+w+.1,y0-.18,y0,0,.24,skip='b')
    ps=list(orient(g).exterior.coords);K.grid(P,[[(x,y,z) for x,y in ps] for z in(d,-.36)],crease=45);infisso(K,g,-.34,cross,grata)
def muro(K,m,g,cell=.8):   # pannello del muro meno i buchi raccolti
    global HOL
    h=unary_union(HOL) if HOL else Polygon();HOL=[]
    for q in getattr(g.difference(h),'geoms',[g.difference(h)]):q=orient(q);K.poly(m,list(q.exterior.coords)[:-1],[list(i.coords)[:-1] for i in q.interiors],fr=lambda u,v:(u,v,0),cell=cell)
def balcone(x0,x1,y,sp=.95,h=1.05,mens=True,passo=.21):
    B.box(P,x0,x1,y-.16,y,0,sp,skip='b');B.box(P,x0-.05,x1+.05,y-.05,y+.03,0,sp+.05,skip='b');B.box(P,x0-.03,x1+.03,y+h-.13,y+h,sp-.2,sp+.03)
    for x in(x0,x1-.17):B.box(P,x,x+.17,y+h-.13,y+h,0,sp-.2,skip='bf');B.box(P,x,x+.17,y,y+h+.05,sp-.19,sp+.01,skip='d')
    n=max(1,round((x1-x0)/1.5));N=max(2,round((x1-x0-.3)/passo))
    for i in range(1,n):x=x0+(x1-x0)*i/n;B.box(P,x-.09,x+.09,y,y+h-.1,sp-.18,sp,skip='du')
    for i in range(N):x=x0+.2+(x1-x0-.4)*(i+.5)/N;D.lathe(P,x,sp-.09,[(.05,y+.03),(.035,y+.12),(.045,y+.5),(.035,y+h-.24),(.06,y+h-.13)],5)
    for x in(x0+.085,x1-.085):
        for k in range(max(1,int(sp/.24)-1)):D.lathe(P,x,.12+k*.23,[(.05,y+.03),(.035,y+.12),(.045,y+.5),(.035,y+h-.24),(.06,y+h-.13)],5)
    if mens:
        for i in range(n+1):x=x0+.14+(x1-x0-.28)*i/n;estr_side(B,x,y)
def estr_side(K,x,y):   # mensola: profilo nel piano y-z
    pr=[(0,-.16),(0,-.75),(.18,-.72),(.30,-.52),(.55,-.44),(.70,-.30),(.72,-.16)]
    for q,f in((x-.1,True),(x+.1,False)):K.poly(P,pr,fr=lambda u,v:(q,y+v,u),flip=not f)
    K.grid(P,[[(q,y+v,u) for u,v in pr[1:]] for q in(x-.1,x+.1)],flip=False,crease=40)
def colonnina(x,z,y0,y1,r):
    B.lathe(P,x,z,[(r*1.7,y0),(r*1.7,y0+.09),(r*1.25,y0+.16),(r,y0+.24),(r*.94,y1-.42),(r*1.1,y1-.40),(r*1.0,y1-.36)],10);D.lathe(P,x,z,[(r*1.0,y1-.37),(r*1.25,y1-.30),(r*1.3,y1-.24),(r*1.6,y1-.12),(r*1.95,y1-.06),(r*1.95,y1)],8);B.box(P,x-r*1.8,x+r*1.8,y1-.07,y1,z-r*1.8,z+r*1.8)
def loggia(cx,n,sp,y0,ys,top,traf=False,rc=.13,z=.10):
    """polifora: n luci larghe sp, colonne fino a ys, lastra di marmo traforata fino a top"""
    hw=n*sp/2;xs=[cx-hw+sp*(i+.5) for i in range(n)];r=sp/2-rc*1.05;F=sbox(cx-hw-.22,y0-.1,cx+hw+.22,top);HOL.append(sbox(cx-hw,y0,cx+hw,ys+.01))
    L=[luce_('t',x,ys-.05,ys,r) for x in xs];S=sbox(cx-hw-.22,ys,cx+hw+.22,top).difference(unary_union(L));HOL.append(sbox(cx-hw+.05,ys,cx+hw-.05,top-.15))
    if traf:
        yq=ys+r*1.78+.62*sp*.62-.02;q=[quad(cx-hw+sp*i,yq,sp*.40) for i in range(n+1)];S=S.difference(unary_union(q).intersection(sbox(cx-hw+.03,0,cx+hw-.03,top-.1)))
        estr(D,P,unary_union([k.buffer(.05).difference(k) for k in q]).intersection(sbox(cx-hw,0,cx+hw,top)),z,z+.05)
    estr(B,P,S,-.16,z,cell=1.)
    estr(D,P,unary_union([l.buffer(.075,join_style=2,mitre_limit=2).difference(l) for l in L]).intersection(sbox(-99,ys+.02,99,99)),z,z+.06)
    if not traf:
        for x in xs:D.lathe(P,x,z+.04,[(0,ys+r*1.78+.12),(.09,ys+r*1.78+.22),(.05,ys+r*1.78+.3),(.11,ys+r*1.78+.38),(0,ys+r*1.78+.52)],6)
    for i in range(n+1):
        x=cx-hw+sp*i
        if 0<i<n:colonnina(x,-.03,y0,ys,rc)
        else:s=1 if i==0 else -1;B.box(P,min(x-s*.22,x+s*.10),max(x-s*.22,x+s*.10),y0-.1,ys,-.3,z,skip='b')
    for x in xs:B.quad('finestra',(x-sp/2,y0,-.45),(x+sp/2,y0,-.45),(x+sp/2,ys+r*1.8,-.45),(x-sp/2,ys+r*1.8,-.45))
    B.quad("vetro",(cx-hw,ys+r*1.8,-.45),(cx+hw,ys+r*1.8,-.45),(cx+hw,top-.1,-.45),(cx-hw,top-.1,-.45))
    B.box(P,cx-hw,cx+hw,y0-.1,y0,-.5,z,skip='b');return hw
# ============ PALAZZO: facciata sul Canal Grande ============
HP=24.6;HW=13.08
W1,W2,W3=7.1,11.3,4.9
for s in(-1,1):
    fin(B,'p',s*3.5,.95,3.55,.50,w=.17,d=.12,grata=True)
    for u in(W1,W2):
        fin(B,'p',s*u,.95,3.6,.58,w=.18,d=.12,grata=True)
        fin(B,'t',s*u,6.2,8.75,.47,pan=(.82,10.7));fin(B,'t',s*u,11.75,14.65,.47,pan=(.82,16.9),quad4=True)
    for u in(W3,W1,W2):fin(B,'t',s*u,19.0,20.9,.45,pan=(.74,23.05),quad4=True)
loggia(0,8,1.385,5.6,8.72,10.75);loggia(0,8,1.385,11.2,14.5,17.0,traf=True);loggia(0,4,1.12,19.3,21.0,23.2,traf=True,rc=.10)
PO=luce_('p',0,.25,2.15,1.60);HOL.append(PO)
muro(B,MA,sbox(-HW,.3,HW,HP-.9))
estr(B,P,PO.buffer(.36,join_style=2,mitre_limit=2).intersection(sbox(-9,.25,9,9)).difference(PO),0,.16);estr(D,P,PO.buffer(.36,join_style=2,mitre_limit=2).difference(PO.buffer(.26,join_style=2,mitre_limit=2)).intersection(sbox(-9,.25,9,9)),.16,.24)
# androne: sguancio, cancellata di ferro, vetrata (foto 2)
ps=list(orient(PO).exterior.coords);B.grid(P,[[(x,y,z) for x,y in ps] for z in(.16,-1.0)],crease=45);B.quad('scuro',(-1.9,0,-2.6),(1.9,0,-2.6),(1.9,5.6,-2.6),(-1.9,5.6,-2.6),to=(0,2,0));[B.quad('scuro',(x,0,-2.6),(x,0,-1),(x,5.6,-1),(x,5.6,-2.6),to=(0,2,-1.5)) for x in(-1.65,1.65)];B.quad('scuro',(-1.7,5.0,-2.6),(1.7,5.0,-2.6),(1.7,5.0,-.9),(-1.7,5.0,-.9),to=(0,2,-1.5));B.poly('scuro',sbox(-2,0,2,5.6).exterior.coords[:-1],[ps[:-1]],fr=lambda u,v:(u,v,-1.0),flip=True);B.box('assi',-1.6,1.6,.2,.25,-2.6,.2,skip='bd')
for i in range(11):x=-1.6+3.2*i/10;y1=max(y for y in np.linspace(2.2,5,40) if PO.buffer(.01).contains(Point(x*.985,y))) if abs(x)<1.58 else 2.3;B.box('ferro',x-.018,x+.018,3.0 if y1>3 else 2.3,y1,-.62,-.58,skip='b')
for y in np.arange(3.0,4.9,.33):
    s=PO.intersection(LineString([(-9,y),(9,y)]));B.box('ferro',s.bounds[0],s.bounds[2],y-.018,y+.018,-.62,-.58,skip='b') if not s.is_empty else None
for s in(-1,1):    # ante aperte verso l'interno del canale
    def anta():
        for i in range(6):B.box('ferro',i*.24,i*.24+.035,.3,3.0,-.02,.02)
        for j in range(9):B.box('ferro',0,1.23,.32+j*.33,.355+j*.33,-.02,.02,skip='lr')
    B.at(T3(s*1.56,0,-.55,ry=-math.pi/2*1.0 if s<0 else -math.pi/2),anta)
B.box('vetro2',-1.5,1.5,.3,3.0,-1.02,-.99,skip='b');B.box('ferro',-.03,.03,.3,3.0,-1.0,-.95,skip='b');B.lathe('ferro',0,-1.6,[(.0,3.0),(.16,3.05),(.18,3.5),(.05,3.65),(.02,4.4)],8)
# fasce, balconi, zoccolo
fl=[(-HW-.02,-.5),(-HW-.02,0),(HW+.02,0),(HW+.02,-.5)]
for y in(5.45,11.05,18.72):B.sweep(P,[(-HW,0),(HW,0)],[(0,y-.12),(.07,y-.1),(.10,y-.02),(.17,y+.04),(.17,y+.12),(0,y+.16)]);[B.box(P,x-.3,x+.3,y-.42,y-.12,0,.10,skip='b') for x in(-9.8,-8.4,8.4,9.8)]
balcone(-6.0,6.0,5.55);balcone(-6.0,6.0,11.2)
B.sweep(P,fl,[(.30,HB),(.30,.10),(.26,.16),(.12,.28),(.10,.42),(0,.46)],size=1.5)
# cantonali: colonna d'angolo e bugne alternate
for s in(-1,1):
    B.box(P,min(s*HW,s*(HW-.34)),max(s*HW,s*(HW-.34)),.3,HP-.9,-.3,.06,skip='bdu')
    for i in range(44):
        y=.46+i*.52
        if y>HP-1.4:break
        if i%2==0:x0,x1=s*(HW-.34),s*(HW-.92);B.box(P,min(x0,x1),max(x0,x1),y,y+.5,0,.035,skip='bdu')
# rilievo di marmo sopra la loggia: scudi e putti
B.box(P,-5.8,5.8,17.0,18.62,0,.12,skip='b')
def putto(x,y,h,sd,ry):
    v,f,n=fig(sd,armL=((-.2,.66,.08),(-.12,.74,.18)),armR=((.22,.66,.08),(.30,.62,.18)),beard=0,seat=1,wings=1,turn=.4*np.sign(ry),tris=600);D.xf=T3(x,y,.12,ry,h)@np.diag([1,1,.55,1]);D.add(P,v,f,v[:,:2]*h/4,n);D.xf=None
for x in(-3.9,0,3.9):
    sh=Polygon([(x-.36,18.35),(x+.36,18.35),(x+.38,17.85),(x+.22,17.45),(x,17.22),(x-.22,17.45),(x-.38,17.85)]);estr(D,P,sh.buffer(.07),.12,.20);estr(D,P,sh,.20,.27);D.lathe(P,x,.2,[(0,18.38),(.15,18.4),(.17,18.52),(0,18.6)],6)
    for s in(-1,1):putto(x+s*.85,17.08,1.55,30+int(x)+s,s*-.45)
    for r in(1.95,):
        if x<3:B.box(P,x+r-.05,x+r+.05,17.0,18.62,.12,.17,skip='bdu')
for s in(-1,1):estr(B,P,sbox(s*9.2-.42,22.3,s*9.2+.42,23.3).difference(sbox(s*9.2-.3,22.42,s*9.2+.3,23.18)),0,.08);B.box('porfido',s*9.2-.3,s*9.2+.3,22.42,23.18,0,.03,skip='b')
# cornicione coi modiglioni su tutti i lati
N0,N1=(13.08,0),(15.97,-37.15);S0,S1=(-13.08,0),(-12.64,-36.95)
ring=[S1,S0,N0,N1]
B.sweep(P,ring,[(0,HP-1.0),(.08,HP-.96),(.08,HP-.72),(.14,HP-.68),(.14,HP-.34),(.55,HP-.30),(.55,HP-.16),(.66,HP-.04),(.66,HP),(-.4,HP+.05)],closed=True,size=2.5)
for p,q in((S0,N0),(N0,N1),(N1,S1)):
    M,L=frame(p,q)
    def mod():
        k=round(L/.5)
        for i in range(k):x=(i+.5)*L/k;D.box(P,x-.1,x+.1,HP-.62,HP-.30,.12,.5,skip='bu')
    B.at(M,mod)
def padiglione(q,y,h,ov=.6,ins=.45):   # tetto a padiglione su un quadrilatero (senso orario visto dall'alto come ring)
    c=np.mean(q,0);Q=[A(p)+(A(p)-c)/np.linalg.norm(A(p)-c)*ov for p in q];e=[np.linalg.norm(Q[(i+1)%4]-Q[i]) for i in range(4)];k=0 if e[0]>e[1] else 1
    a,b,c_,d=[Q[(i+k)%4] for i in range(4)];w=min(e)/2;m1=(b+c_)/2;m2=(d+a)/2;L=np.linalg.norm(m1-m2);r1=m1+(m2-m1)*w/L;r2=m2+(m1-m2)*w/L
    V=lambda p,yy:(p[0],yy,p[1]);T=2.4;sl=math.hypot(w,h)
    for (p,q_,s,t) in((a,b,r1,r2),(c_,d,r2,r1)):
        l=np.linalg.norm(q_-p);B.quad('coppi',V(p,y),V(q_,y),V(s,y+h),V(t,y+h),uv=((0,sl/T),(l/T,sl/T),((l-w)/T,0),(w/T,0)),to=(c[0],y+50,c[1]),size=6)
    for p,q_,s in((b,c_,r1),(d,a,r2)):l=np.linalg.norm(q_-p);B.add('coppi',[V(p,y),V(q_,y),V(s,y+h)],[(0,1,2)],[(0,sl/T),(l/T,sl/T),(l/2/T,0)],to=(c[0],y+50,c[1]))
    for p,s in((a,r2),(b,r1),(c_,r1),(d,r2)):B.tube('coppi',[V(p,y+.05),V(s,y+h+.05)],.12,5)
    B.tube('coppi',[V(r1,y+h+.05),V(r2,y+h+.05)],.14,5)
padiglione([S1,S0,N0,N1],HP,4.0)
def camino(x,z,y0,h):B.box(MA,x-.35,x+.35,y0,y0+h,z-.35,z+.35,skip='d');B.box(P,x-.45,x+.45,y0+h,y0+h+.12,z-.45,z+.45);B.box('scuro',x-.25,x+.25,y0+h+.12,y0+h+.35,z-.25,z+.25,skip='d');B.box('coppi',x-.42,x+.42,y0+h+.35,y0+h+.43,z-.42,z+.42)
for x,z in((8,-3),(-6,-6),(9.5,-22),(-9,-30),(10,-33)):camino(x,z,HP,2.3)
# ============ fianco sul rio: intonaco ============
def quad8(*a):pass
def fianco(p,q,h,rows,n,m=IN,y0=HB,skip=()):
    M,L=frame(p,q)
    def f():
        for r,(a,b,k,hw) in enumerate(rows):
            for i in range(n):
                if (r,i) in skip:continue
                x=(i+.5)*L/n;fin(B,k,x,a,b,hw,w=.14,d=.06)
        muro(B,m,sbox(0,.0,L,h),cell=1.6)
        B.box(P,0,L,y0,.55,-.1,.10,skip='b')
        for x in(L*.33,L*.72):B.tube('grigio',[(x,.6,.12),(x,h-.4,.12)],.05,5)
    B.at(M,f)
fianco(N0,N1,HP-.9,[(1.3,3.3,'r',.5),(6.2,9.2,'o',.5),(11.9,15.2,'r',.5),(19.4,21.4,'r',.45)],9)
M,L=frame(N0,N1)
def ang():
    B.box(P,0,.34,.3,HP-.9,-.02,.06,skip='bdu')
    for i in range(0,44,2):
        y=.46+i*.52
        if y<HP-1.4:B.box(P,.34,.92,y,y+.5,0,.035,skip='bdu')
    # lanterna sull'angolo
    B.tube('ferro',[(1.6,5.2,0),(1.6,5.5,.5),(1.6,5.5,1.2)],.03,5);B.lathe('ferro',1.6,1.2,[(.03,5.45),(.24,5.2),(.26,5.1),(.17,4.5),(.05,4.4)],6);B.lathe('vetro',1.6,1.2,[(.16,4.52),(.245,5.08)],6)
B.at(M,ang)
# muro cieco verso Ca' Giustinian (si vede sopra i suoi tetti)
M,L=frame(S1,S0);B.at(M,lambda:(B.poly(IN,[(0,0),(L,0),(L,HP-.9),(0,HP-.9)],fr=lambda u,v:(u,v,0),cell=2.)))
# ============ facciata bianca sulla corte (foto 5 e 6) ============
M,LC_=frame(N1,S1)     # x locale da nord a sud, guardando verso est: sinistra = nord
def corte():
    c=LC_/2
    for u in(-10.9,-6.3,6.3,10.9):
        fin(B,'r',c+u,.75,3.3,.58,w=.16,d=.08);fin(B,'o',c+u,5.75,8.5,.62,w=.16,d=.10);fin(B,'r',c+u,11.7,15.0,.62,w=.16,d=.08);fin(B,'r',c+u,20.3,22.3,.55,w=.14,d=.06)
        B.box(P,c+u-.95,c+u+.95,17.3,17.55,0,.26,skip='b');estr(B,P,sbox(c+u-.7,15.5,c+u+.7,16.9).difference(sbox(c+u-.58,15.62,c+u+.58,16.78)),0,.05)
    for u in(-2.35,0,2.35):
        fin(B,'o',c+u,5.75,9.0 if u else 9.0,.88,w=.18,d=.14,sill=False);fin(B,'r',c+u,20.2,22.7,.72,w=.14,d=.08)
        B.box('vetro',c+u-1.0,c+u+1.0,.1,3.9,-.3,-.28,skip='b');HOL.append(sbox(c+u-1.02,.05,c+u+1.02,3.95))
        for x in(c+u-1.0,c+u-.02,c+u+.96):B.box('legno',x,x+.05,.1,3.9,-.28,-.2,skip='b')
        B.box('legno',c+u-1.,c+u+1.,2.7,2.8,-.28,-.2,skip='b')
    fin(B,'o',c,11.75,16.2,.95,w=.2,d=.16,sill=False)
    for u in(-2.35,2.35):fin(B,'r',c+u,11.75,15.1,.72,w=.16,d=.12,sill=False);fin(B,'r',c+u,15.7,16.9,.72,w=.16,d=.12,sill=False,cross=False)
    muro(B,IN,sbox(0,0,LC_,HP-.9),cell=1.)
    for x in(c-3.55,c-1.18,c+1.18,c+3.55):
        B.box(P,x-.2,x+.2,5.6,17.3,0,.12,skip='bdu')
        B.box(P,x-.32,x+.32,0,.25,1.5,2.14,skip='d');B.lathe(P,x,1.82,[(.30,.25),(.28,.35),(.25,.42),(.25,2.0),(.22,4.1),(.27,4.15),(.33,4.3)],12);B.box(P,x-.34,x+.34,4.3,4.42,1.48,2.16)
    B.box('ferro',c-4.2,c+4.2,4.42,4.95,0,2.3,skip='b');balcone(c-4.3,c+4.3,5.35,sp=2.3,mens=False);balcone(c-3.8,c+3.8,11.45,sp=.95)
    for y in(4.95+.25,11.2,17.55,18.9):
        for a,b in(((0,c-4.4),(c+4.4,LC_)) if y<12 else ((0,LC_),)):B.sweep(P,[(a,0),(b,0)],[(0,y-.1),(.06,y-.08),(.14,y+.02),(.14,y+.09),(0,y+.12)])
    B.box(P,0,LC_,0,.55,0,.08,skip='b') if 0 else None
    for a,b in((0,c-3.6),(c+3.6,LC_)):B.box(P,a,b,0,.5,0,.08,skip='b')
    for x in(c-4.55,c+4.55):B.tube('grigio',[(x,.3,.12),(x,HP-1,.12)],.055,5)
B.at(M,corte)
# ============ CA' GIUSTINIAN: facciata gemella (foto 1) ============
G0,G1=(-55.2,2.7),(-13.08,0);HG=19.9;MG,LG=frame(G0,G1)
def giust():
    c=LG/2
    for s in(-1,1):
        for u in(2.3,14.6,18.9):
            x=c+s*u;fin(B,'p',x,5.8,7.6,.45,w=.16,d=.10,sill=False);fin(B,'t',x,10.6,12.8,.45,pan=(.68,14.3),sill=False);fin(B,'t',x,16.2,17.9,.42,w=.16,d=.09);fin(B,'r',x,1.7,3.0,.42,w=.14,d=.08,grata=True,cross=False)
            for y in(5.65,10.45):balcone(x-.85,x+.85,y,sp=.62,h=.95)
        x=c+s*8.4;loggia(x,6,1.28,5.7,7.55,9.0);loggia(x,6,1.28,10.5,12.75,14.75,traf=True);loggia(x,4,1.1,16.3,17.9,19.05,rc=.10)
        for y in(5.65,10.45):balcone(x-4.3,x+4.3,y,sp=.75,h=.95)
        g=luce_('p',x,.3,2.7,.95);HOL.append(g);estr(B,P,g.buffer(.24,join_style=2,mitre_limit=2).intersection(sbox(0,.3,99,9)).difference(g),0,.12);B.poly('scuro',list(orient(g).exterior.coords)[:-1],fr=lambda u,v:(u,v,-.4));B.grid(P,[[(a,b,z) for a,b in list(orient(g).exterior.coords)] for z in(.12,-.4)],crease=45)
        for i in range(1,6):B.box('ferro',x-.95+.317*i-.015,x-.95+.317*i+.015,.3,3.3,-.3,-.27,skip='b')
        for u in(4.6,12.3):fin(B,'r',c+s*u,1.7,3.0,.42,w=.14,d=.08,grata=True,cross=False)
        for u in(4.35,12.9):fin(B,'t',c+s*u,16.2,17.9,.42,w=.16,d=.09) if u>12 else None
    g=luce_('p',c,-.2,2.6,1.35);HOL.append(g);estr(B,P,g.buffer(.28,join_style=2,mitre_limit=2).intersection(sbox(0,.3,99,9)).difference(g),0,.12);B.poly('scuro',list(orient(g).exterior.coords)[:-1],fr=lambda u,v:(u,v,-1.2));B.grid(MA,[[(a,b,z) for a,b in list(orient(g).exterior.coords)] for z in(.12,-1.2)],crease=45)
    muro(B,'mattoni2',sbox(0,.3,LG,HG-.5),cell=.9)
    B.sweep(P,[(0,0),(LG,0)],[(.22,HB),(.22,.1),(.08,.3),(.08,.42),(0,.46)],size=1.5);B.sweep(P,[(0,0),(LG,0)],[(0,HG-.65),(.08,HG-.6),(.08,HG-.42),(.34,HG-.36),(.34,HG-.22),(.45,HG-.08),(.45,HG),(-.4,HG+.05)],size=2.)
    for i in range(int(LG/.55)):x=(i+.5)*.55;D.box(P,x-.09,x+.09,HG-.56,HG-.36,.06,.3,skip='bu')
    for i in range(38):
        y=.46+i*.52
        if y<HG-.9:w=.75 if i%2 else .4;B.box(P,0,w,y,y+.5,0,.04,skip='bdu')
B.at(MG,giust)
GI=[(-13.08,0.0),(-55.2,2.7),(-62.37,-49.1),(-62.57,-50.98),(-55.55,-51.68),(-52.9,-30.79),(-45.77,-31.4),(-37.63,-32.17),(-37.56,-29.04),(-37.34,-29.04),(-36.76,-21.69),(-36.41,-13.72),(-33.4,-14.15),(-26.38,-14.3),(-26.31,-20.55),(-33.66,-20.24),(-34.22,-29.08),(-26.09,-29.22),(-26.06,-31.87),(-19.49,-32.18),(-19.5,-49.61),(-12.6,-49.45),(-12.64,-36.95),(-12.75,-27.73),(-12.99,-17.34)]
VE=[(-12.6,-49.45),(-12.41,-65.46),(-12.46,-70.3),(-22.91,-71.83),(-23.2,-66.52),(-24.76,-66.46),(-23.69,-53.48),(-25.8,-53.27),(-26.65,-66.1),(-36.8,-64.73),(-35.65,-48.78),(-22.73,-49.64),(-19.5,-49.61)]
def corpo(pts,h,salta,rows,m=IN,to=0):
    a=sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)));Q=pts if a<0 else pts[::-1]
    for i in range(len(Q)):
        p,q=Q[i],Q[(i+1)%len(Q)]
        if salta(p,q):continue
        L=math.dist(p,q);n=int(L/3.4)
        if n:fianco(p,q,h-.1,rows,n,m,0)
        else:M,_=frame(p,q);B.at(M,lambda:B.poly(m,[(0,0),(L,0),(L,h-.1),(0,h-.1)],fr=lambda u,v:(u,v,0),size=3))
    for i in range(len(Q)):
        if not salta(Q[i],Q[(i+1)%len(Q)]):B.sweep(P,[Q[i],Q[(i+1)%len(Q)]],[(0,h-.3),(.12,h-.24),(.3,h-.06),(.32,h),(-.2,h+.02)],size=9)
    return Q
fos=lambda p:p[0]>-13.2 and p[1]>-37.1
RW=[(1.2,3.1,'r',.45),(5.6,7.9,'r',.48),(9.9,12.2,'r',.48),(14.6,16.3,'r',.42)]
q=corpo(GI,17.9,lambda p,q:(fos(p) and fos(q)) or {p,q}=={(-13.08,0.0),(-55.2,2.7)} or (p[1]>-13.9 and q[1]>-51 and p[0]<-55 and 0) or {p,q}=={(-19.5,-49.61),(-12.6,-49.45)},RW)
corpo(VE,17.9,lambda p,q:{p,q}<={(-12.6,-49.45),(-19.5,-49.61),(-22.73,-49.64)},RW)
# tetti di Giustinian: blocco sul canale a padiglione, ali piu' basse
a=(-13.0,-14.5);b=(-57.6,-14.0);padiglione([(-57.4,-14.0),(-55.2,2.7),(-13.3,0),(-13.3,-14.4)],HG,3.0,ov=.3)
for p,q in(((-13.2,-14.4),(-57.4,-14.0)),((-57.4,-14.0),(-55.2,2.7))):M,L=frame(p,q);B.at(M,lambda:B.poly(IN,[(0,17.5),(L,17.5),(L,HG),(0,HG)],fr=lambda u,v:(u,v,0),size=3))
for pts in(GI,VE):B.poly('coppi',pts,fr=lambda u,v:(u,17.93,v),to=(-30,80,-30))
padiglione([(-12.9,-70.0),(-22.9,-71.5),(-20.2,-37.3),(-12.95,-37.3)][::1],17.95,2.2,ov=.35)
for x,z in((-20,-6),(-34,-5),(-48,-4),(-28,-9),(-16,-52)):camino(x,z,HG if z>-14 else 18.2,2.6)
# ============ CORTE: muro merlato di mattoni ============
HM=7.4
def merlo(K,x):
    g=Polygon([(x-.45,HM+.12),(x+.45,HM+.12),(x+.45,HM+.62),(x+.52,HM+.72),(x+.40,HM+.92),(x+.26,HM+.98),(x+.28,HM+1.12),(x+.14,HM+1.3),(x,HM+1.52),(x-.14,HM+1.3),(x-.28,HM+1.12),(x-.26,HM+.98),(x-.40,HM+.92),(x-.52,HM+.72),(x-.45,HM+.62)]);estr(K,MA,g,-.40,-.10,back=True)
    r=g.buffer(-.02).difference(g.buffer(-.10));estr(D,P,r.intersection(sbox(x-9,HM+.55,x+9,99)),-.10,-.06);K.poly(P,list(orient(g).exterior.coords)[:-1],fr=lambda u,v:(u,v,-.41),flip=True) if 0 else None
def muroc(p,q,porte=(),y0=0.,merl=True,ends=True):
    M,L=frame(p,q)
    def f():
        g=sbox(0,y0,L,HM)
        for h in porte:g=g.difference(h)
        g=orient(g);e=list(g.exterior.coords)[:-1];B.poly(MA,e,fr=lambda u,v:(u,v,0),cell=.9);B.poly(MA,e,fr=lambda u,v:(u,v,-.5),cell=.9,flip=True)
        e=e+e[:1];B.grid(P if porte else MA,[[(x,y,z) for x,y in e] for z in(-.5,0)],crease=45)
        B.box(P,0,L,HM,HM+.12,-.58,.08)
        if merl:
            n=round(L/1.42)
            for i in range(n):merlo(B,(i+.5)*L/n)
    B.at(M,f);return M,L
n0=(15.97,-37.15);n1=(17.54,-65.33);n2=(13.75,-65.69);n3=(5.97,-66.64);n4=(-12.46,-70.3)
# lato sul rio, con la porta d'acqua
sp=9.2;gp=luce_('p',sp,-.02,2.5,.95);MW,LW=muroc(n0,n1,[gp.union(sbox(sp-.95,-2,sp+.95,1))],HB)
def portacqua():
    for z0,z1,b in((0,.12,False),(-.62,-.5,True)):estr(B,P,gp.buffer(.24,join_style=2,mitre_limit=2).intersection(sbox(0,0,99,9)).difference(gp),z0,z1,back=True)
    for i in range(7):x=sp-.95+1.9*i/6;B.box('ferro',x-.018,x+.018,.02,2.5+(.95-abs(x-sp))*1.6,-.27,-.23)
    for j in range(9):y=.15+j*.33;B.box('ferro',sp-.94,sp+.94,y-.018,y+.018,-.27,-.23)
    B.box(P,sp-1.3,sp+1.3,HB,0.02,-.6,.55,skip='d')
B.at(MW,portacqua);muroc(n1,n2,merl=True)
# lato della calle col portale gotico
MP,LP=frame(n2,n3);px=3.85;dw=1.3;dh=4.0;po=sbox(px-dw,-1,px+dw,dh+.02);muroc(n2,n3,[po],0,merl=False);muroc(n3,n4)
def portale():
    B.box(P,.0,.5,0,HM+.12,-.55,.16,skip='d')
    for i in range(14):
        if i%2:B.box(P,.5,.9,.3+i*.52,.8+i*.52,-.52,.06,skip='bd')
    for z,sg in((0,1),(-.5,-1)):
        M2=np.eye(4)
        if sg<0:M2=T3(2*px,0,-.5,ry=math.pi)
        def lato():
            og=Polygon([(px-dw-.75,0),(px+dw+.75,0)]+[(px+a*(dw+.75),dh+.5+b*2.35) for a,b in[(1,0),(1,.35),(.93,.75),(.78,1.05),(.55,1.3),(.34,1.45),(.17,1.62),(.07,1.8),(0,2.0)]]+[(px-a*(dw+.75),dh+.5+b*2.35) for a,b in[(.07,1.8),(.17,1.62),(.34,1.45),(.55,1.3),(.78,1.05),(.93,.75),(1,.35),(1,0)]])
            d=sbox(px-dw,-1,px+dw,dh);estr(B,P,og.difference(d),0,.16,cell=.6);inn=og.buffer(-.55,join_style=2,mitre_limit=2).intersection(sbox(0,dh+.45,99,99));estr(B,P,og.difference(og.buffer(-.16,join_style=2,mitre_limit=2)),.16,.30);estr(B,P,inn.buffer(.12,join_style=2,mitre_limit=2).difference(inn),.16,.26)
            for s in(-1,1):   # colonnine tortili
                G=[];t=np.linspace(0,1,40)
                for q in t:y=.4+(dh-.5)*q;a0=q*2*math.pi*7;G.append([(px+s*(dw+.17)+(.085+.022*math.cos(2*(a-a0)))*math.sin(a),y,.24+(.085+.022*math.cos(2*(a-a0)))*math.cos(a)) for a in np.linspace(0,2*math.pi,9)])
                D.grid(P,G,crease=80);B.box(P,px+s*(dw+.17)-.16,px+s*(dw+.17)+.16,0,.4,.1,.40,skip='bd');B.box(P,px+s*(dw+.17)-.16,px+s*(dw+.17)+.16,dh-.1,dh+.1,.1,.40,skip='b')
            B.box(P,px-dw-.35,px+dw+.35,dh,dh+.42,.05,.36,skip='b')
            sh=Polygon([(px-.38,dh+1.9),(px+.38,dh+1.9),(px+.4,dh+1.3),(px+.2,dh+.95),(px,dh+.75),(px-.2,dh+.95),(px-.4,dh+1.3)]);estr(D,P,sh.buffer(.07),.16,.26);estr(D,P,sh,.26,.34)
            for s in(-1,1):
                v,f,n=fig(50+s,armL=((-.2,.66,.08),(-.12,.74,.18)),armR=((.22,.66,.08),(.30,.62,.18)),beard=0,seat=1,wings=1,turn=.3*s,tris=700);D.at(T3(px+s*.92,dh+.5,.2,-s*.4,1.5)@np.diag([1,1,.6,1]),lambda:D.add(P,v,f,v[:,:2]*.4,n))
            D.lathe(P,px,.2,[(.1,dh+5.0),(.2,dh+5.15),(.12,dh+5.3),(.24,dh+5.5),(0,dh+5.8)],8)
        o=B.xf
        def both():lato()
        B.at(M2,lambda:None);oD=D.xf;B.xf=MP@M2;D.xf=MP@M2;lato();B.xf=o;D.xf=oD
    n=round((LP-6.2)/1.42) if LP>6.2 else 1
    for x in(6.75,1.05):merlo(B,x)
B.at(MP,portale)
# cancelli di ferro grigi aperti verso la corte (foto 6)
def cancello(s):
    for i in range(8):K_=i*.17;B.box('grigio',K_,K_+.03,.12,3.4+.25*math.sin(i/7*math.pi),-.015,.015,skip='d')
    for y in(.15,1.25,2.6,3.35):B.box('grigio',0,1.24,y,y+.05,-.025,.025)
    for i in range(7):
        D.tube('grigio',[(i*.17+.10+.05*math.sin(a),3.1+.05*math.cos(a)+0,0) for a in np.linspace(0,2*math.pi,7)],.01,3)
for s in(-1,1):B.xf=MP@T3(px+s*(dw-.02),0,-.55,ry=math.pi/2+s*.12);D.xf=B.xf;cancello(s);B.xf=None;D.xf=None
# pavimento della corte con le fasce bianche, vera da pozzo, albero, panche, vasi
CO=Polygon([(-12.5,-37.0),(15.9,-37.1),(17.2,-64.9),(13.6,-65.3),(6,-66.3),(-12.4,-69.9)])
B.poly('masegni',list(CO.exterior.coords)[:-1],fr=lambda u,v:(u,.022,v),to=(0,50,-50),cell=2.4)
a1,a2,b1,b2=-9.5,13.2,-41.5,-61.5;fas=[LineString([(a1,b1),(a2,b1),(a2,b2),(a1,b2),(a1,b1)]),LineString([(a1,b1),(a2,b2)]),LineString([(a2,b1),(a1,b2)]),LineString([((a1+a2)/2,b1),((a1+a2)/2,-37.1)]),LineString([(a2,(b1+b2)/2),(16.6,(b1+b2)/2)])]
F=unary_union([l.buffer(.17,cap_style=3,join_style=2) for l in fas]).intersection(CO);g=orient(F);B.poly(P,list(g.exterior.coords)[:-1],[list(h.coords)[:-1] for h in g.interiors],fr=lambda u,v:(u,.034,v),to=(0,50,-50),cell=2.4)
wx,wz=.9,-47.2;B.lathe(P,wx,wz,[(1.15,0),(1.15,.16),(.72,.17),(.74,.25),(.60,.38),(.66,.9),(.78,1.0),(.78,1.1),(.5,1.1),(.5,1.02),(0,1.02)],8)
tx,tz=-1.6,-48.3;B.tube('tronco',[(tx,0,tz),(tx+.12,.8,tz),(tx-.1,1.5,tz+.1),(tx-.05,2.1,tz)],[.16,.12,.11,.09],7)
R=np.random.RandomState(4)
for i in range(7):a=i*.9;B.tube('tronco',[(tx-.05,2.0,tz),(tx+1.0*math.cos(a),2.6,tz+1.0*math.sin(a)),(tx+1.9*math.cos(a),2.9,tz+1.9*math.sin(a))],[.07,.05,.02],5)
def chioma(cx,cy,cz,rx,ry,rz,n,sd,s=.42):   # foglie: tanti ciuffi piccoli
    R=np.random.RandomState(sd)
    for i in range(n):
        d=R.normal(size=3);d/=np.linalg.norm(d);q=R.uniform(.55,1)**.5;c=A((cx+d[0]*rx*q,cy+abs(d[1])*ry*q if ry>.9*0 else cy,cz+d[2]*rz*q));u=R.normal(size=3);u/=np.linalg.norm(u);v=np.cross(u,d);v/=np.linalg.norm(v)+1e-6;k=s*R.uniform(.7,1.2);N=(d*.7+A((0,.6,0)));N/=np.linalg.norm(N)
        B.add('foglie',[c-u*k-v*k,c+u*k-v*k,c+u*k+v*k,c-u*k+v*k],[(0,1,2),(0,2,3)],[(0,0),(1,0),(1,1),(0,1)],[N]*4)
chioma(tx,2.55,tz,2.5,1.0,2.5,330,1)
Mw,_=frame(n1,n0)
for s in(3.,7.5,24.):B.xf=np.eye(4);B.xf=Mw@T3(s,0,.95);B.box(P,-1.1,1.1,.40,.50,-.24,.24);[B.box(P,x-.1,x+.1,0,.4,-.2,.2,skip='du') for x in(-.8,.8)];B.xf=None
for s in(LW-sp-1.5,LW-sp+1.5):
    B.xf=Mw@T3(s,0,.95);B.lathe('coppi',0,0,[(.18,0),(.27,.45),(.30,.47),(.30,.52),(0,.5)],10);B.xf=None;c=(Mw@A((s,0,.95,1)))[:3];chioma(c[0],.62,c[2],.3,.45,.3,30,int(s),.16)
c=(MP@A((1.6,0,-.2,1)))[:3];chioma(c[0]+.5,HM+.5,c[2]+1.0,.8,1.1,2.0,160,9,.3)   # rampicante sul muro vicino al portale
# ============ PONTE FOSCARI (pietra bianca, gradini - piano - gradini) ============
BZ=-67.2;BW=2.3;x0,xa,xb,x1=13.75,19.67,28.69,37.5;HT=2.75;MB,LB=frame((13.75,-68.0),(37.5,-66.15));BL=LB
sa,sb=5.95,14.95
def alt(s):return HT*s/sa if s<sa else HT if s<sb else HT*(LB-s)/(LB-sb)
def ponte():
    # frame: x lungo il ponte (sud -> nord), z fuori = est (verso il Canal Grande)
    NS=16;NN=17;st=[(sa*i/NS,sa*(i+1)/NS,HT*(i+1)/NS-.0) for i in range(NS)]+[(sb+(LB-sb)*i/NN,sb+(LB-sb)*(i+1)/NN,HT*(1-i/NN)) for i in range(NN)]
    for a,b,y in st:B.box(P,a,b,y-.45,y,-BW+.28,BW-.28,skip='dfb',size=3)
    B.grid('masegni',[[(x,HT,z) for x in np.linspace(sa,sb,6)] for z in(BW-.28,-BW+.28)],[[(x/3,z/3) for x in np.linspace(sa,sb,6)] for z in(BW,-BW)],to=(9,60,0))
    # arco ribassato
    c=(sa+sb)/2+.4;hw=8.6;yi=-.25;ym=HT-.62;ar=[(c+hw*math.cos(t),yi+(ym-yi)*math.sin(t)**.85) for t in np.linspace(0,math.pi,25)]
    top=[(0,.0),(0,.2)]+[(s,alt(s)) for s in np.linspace(.01,LB-.01,40)]+[(LB,.2),(LB,0)]
    g=Polygon([(0,HB),(0,.2)]+[(s,alt(s)+.02) for s in np.linspace(.01,LB-.01,40)]+[(LB,.2),(LB,HB)]).difference(Polygon([(c+hw,HB-1)]+ar+[(c-hw,HB-1)]))
    for z,fl in((BW,False),(-BW,True)):
        q=max(getattr(g,'geoms',[g]),key=lambda t:t.area);q=orient(q);B.poly(P,list(q.exterior.coords)[:-1],fr=lambda u,v:(u,v,z),cell=1.1,flip=fl)
        zz=.05 if z>0 else -.05
        o=[(c+(hw+.38)*math.cos(t),yi+(ym+.36-yi)*math.sin(t)**.85) for t in np.linspace(0,math.pi,25)];B.grid(P,[[(x,y,z) for x,y in o],[(x,y,z+zz) for x,y in o],[(x,y,z+zz) for x,y in ar]],flip=z>0,crease=40)
    B.grid(P,[[(x,y,z) for x,y in [(c+hw,HB)]+ar+[(c-hw,HB)]] for z in(BW,-BW)],to=(c,-3,0),crease=60)
    for z in(BW-.14,-BW+.14):      # balaustra di pietra a pannelli
        S=np.linspace(0,LB,17)
        for a,b in zip(S[:-1],S[1:]):
            ya,yb=alt(a),alt(b);
            for h0,h1,t in((-.05,.17,.15),(.86,1.02,.18)):
                V=[(a,ya+h0,z-t),(b,yb+h0,z-t),(b,yb+h1,z-t),(a,ya+h1,z-t),(a,ya+h0,z+t),(b,yb+h0,z+t),(b,yb+h1,z+t),(a,ya+h1,z+t)];B.add(P,V,[(0,3,2),(0,2,1),(4,5,6),(4,6,7),(3,7,6),(3,6,2),(0,1,5),(0,5,4)])
            for i in range(5):s=a+(b-a)*(i+.75)/5.5;D.lathe(P,s,z,[(.07,alt(s)+.15),(.05,alt(s)+.25),(.09,alt(s)+.42),(.045,alt(s)+.7),(.07,alt(s)+.88)],6)
        for s in S:B.box(P,s-.15,s+.15,alt(s)-.05,alt(s)+1.10,z-.17,z+.17,skip='d')
B.xf=MB;D.xf=MB;ponte();B.xf=D.xf=None
# ============ davanti all'acqua: pontile di legno, ringhiera, pali, lampione ============
B.grid('assi',[[(x,.27,z) for x in np.linspace(-13,2.6,12)] for z in(.32,2.3)],[[(x/1.6,z/1.6) for x in np.linspace(-13,2.6,12)] for z in(.32,2.3)],to=(0,50,1));B.box('assi',-13,2.6,.02,.26,.32,2.32,skip='du');B.box('scuro',-13,2.6,-.1,.02,.32,2.3,skip='u')
for x in np.arange(-12.8,2.7,1.71):B.box('grigio',x-.025,x+.025,.27,1.3,2.18,2.23);B.lathe('palo',x,2.05,[(.11,HB-.6),(.11,.2)],7)
for y in(1.27,.45):B.box('grigio',-12.8,2.6,y,y+.05,2.18,2.23)
for x in np.arange(-12.8,1.0,1.71):B.tube('grigio',[(x,.47,2.2),(x+1.71,1.25,2.2)],.012,4);B.tube('grigio',[(x,1.25,2.2),(x+1.71,.47,2.2)],.012,4)
def striscia(x,z,h):
    n=10;t=np.linspace(0,2*math.pi,n+1);Y=np.linspace(HB-.8,h,12);B.grid('strisce',[[(x+.13*math.sin(a),y,z+.13*math.cos(a)) for a in t] for y in Y],[[(a/6.2832+y/.95,y/9) for a in t] for y in Y],crease=80);B.lathe('oro',x,z,[(.15,h),(.16,h+.05),(.06,h+.09),(.09,h+.18),(.05,h+.27),(0,h+.36)],8)
for x in(-8.1,-4.1,.6,4.5,8.4):striscia(x,3.4,3.3)
for i,x in enumerate((-10.9,-9.6,-5.9,-3.1,-2.2,2.3,3.4,6.6,9.6)):h=(1.9,2.3,1.7,2.2)[i%4];B.lathe('palo',x,2.75+.35*(i%2),[(.13,HB-.8),(.12,h),(.03,h+.1)],7)
B.lathe('celeste',10.9,2.9,[(.13,HB-.8),(.10,3.0),(.05,3.05)],8);B.lathe('luce',10.9,2.9,[(.05,3.05),(.17,3.2),(.17,3.4),(.05,3.55),(0,3.56)],10)
# bandiere sul balcone del secondo piano nobile
def bandiera(x,i):
    B.tube('legno',[(x,11.4,.85),(x+.05,14.2,2.0)],.03,5);u=np.linspace(0,1,7);v=np.linspace(0,1,8)
    G=[[(x+.05-.05*b+.95*a*(1-.25*b)+.06*math.sin(b*7+i),14.1-1.75*b-.25*a,1.96-.25*b+.12*math.sin(a*9+b*3+i)) for a in u] for b in v];B.grid('bandiere',G,[[((i+.02+.96*b)/3,a) for a in u] for b in v],crease=80)
for i,x in enumerate((-6.3,-.6,4.9)):bandiera(x,i)
# ---- luce ambientale
def bake(RR,n=64):
    V=[];F=[];o=0
    for R in RR:
        for m,d in R.items():V.append(d['V']);F.append(d['F']+o);o+=len(d['V'])
    V=np.concatenate(V);F=np.concatenate(F);g=A([[-120,-.55,90],[120,-.55,90],[120,-.55,-120],[-120,-.55,-120]]);F=np.r_[F,A([(0,1,2),(0,2,3)]).astype(int)+len(V)];V=np.r_[V,g];ray=trimesh.Trimesh(V,F,process=False).ray
    r=np.sqrt((np.arange(n)+.5)/n);ph=np.arange(n)*2.39996;L=np.c_[r*np.cos(ph),r*np.sin(ph),np.sqrt(1-r*r)]
    for R in RR:
        for m,d in R.items():
            N=d['N'];t=np.where(np.abs(N[:,1:2])<.9,[[0,1,0]],[[1,0,0]]);T=np.cross(t,N);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;Bt=np.cross(N,T);out=np.zeros(len(N))
            for a in range(0,len(N),30000):
                s=slice(a,a+30000);dd=(L[None,:,0:1]*T[s][:,None]+L[None,:,1:2]*Bt[s][:,None]+L[None,:,2:3]*N[s][:,None]).reshape(-1,3);org=np.repeat((d['V'][s]+N[s]*.03)[:,None],n,1).reshape(-1,3)
                loc,ir,_=ray.intersects_location(org,dd,multiple_hits=False);w=np.ones(len(org));w[ir]=np.clip(np.linalg.norm(loc-org[ir],axis=1)/9,0,1)**.7*.75;w*=np.where(dd[:,1]<0,.8,1);out[s]=w.reshape(-1,n).mean(1)
            d['ao']=np.clip(out,0,1)
if __name__=='__main__':
    RB=finish(B,3.6,dict(mattoni=1.6,mattoni2=1.6,finestra=9,ferro=9,grigio=99,coppi=30,intonaco=5,vetro=30,foglie=9,masegni=6));RD=finish(D,9)
    for nm,R in(('base',RB),('det',RD)):print(nm,{m:len(d['F']) for m,d in R.items()},sum(len(d['F']) for d in R.values()),sum(len(d['V']) for d in R.values()))
    bake([RB,RD])
    def matt(col,seed=1,N=512):
        a=np.ones((N,N,3),np.float32)*(208,192,168);R=np.random.RandomState(seed);hh=N//32
        for r in range(32):
            for k in range(8):
                x=k*64+(r%2)*32;c=A(col)*R.uniform(.80,1.13)*A((1,R.uniform(.94,1.05),R.uniform(.88,1.08)))
                for q in(0,-N):cv2.rectangle(a,(x+q+2,r*hh+2),(x+q+61,r*hh+hh-2),c.tolist(),-1)
        return a*(.84+.32*tex.noise(N,N,5,4,6))[...,None]
    def mas(N=512):
        a=tex.marble(N,N,3,(176,172,164),(140,136,128),.3,4);R=np.random.RandomState(2);J=np.zeros((N,N),np.float32)
        for i in range(8):
            y=i*64;J[y:y+2]=1;xs=np.cumsum(R.choice([80,96,112,128],8))+R.randint(60);p=0
            for x in list(xs[xs<N])+[N]:a[y:y+64,p:x]*=R.uniform(.88,1.1);J[y:y+64,min(x,N-1)-1:x+1]=1;p=x
        return a*(1-.35*J)[...,None]
    def assi(N=256):
        a=np.ones((N,N,3),np.float32)*(150,142,132);R=np.random.RandomState(5)
        for i in range(8):x=i*32;a[:,x:x+32]*=R.uniform(.78,1.12);a[:,x:x+2]*=.3
        g=cv2.resize(R.rand(8,N//2).astype(np.float32),(N,N));return a*(.8+.4*g)[...,None]
    def fogl(N=128):
        S=np.zeros((N,N),np.float32);R=np.random.RandomState(3);C=np.zeros((N,N,3),np.float32)+(96,140,40)
        for i in range(46):
            x,y=R.randint(14,N-14,2);an=R.uniform(0,180);c=A((104,152,44))*R.uniform(.65,1.35);cv2.ellipse(S,(int(x),int(y)),(13,5),an,0,360,255,-1);cv2.ellipse(C,(int(x),int(y)),(13,5),an,0,360,c.tolist(),-1)
        return np.dstack([np.clip(C,0,255),S])
    def band():
        a=np.zeros((192,576,3),np.float32);a[:,:192]=(28,60,150)
        for k in range(12):t=k*math.pi/6;cv2.circle(a,(int(96+52*math.cos(t)),int(96+52*math.sin(t))),7,(250,210,40),-1)
        a[:64,192:384]=(20,130,70);a[64:128,192:384]=(240,240,236);a[128:,192:384]=(200,40,48);a[:,384:]=(170,28,34);a[14:178,398:562]=(214,160,50);a[22:170,406:554]=(170,28,34);cv2.ellipse(a,(470,96),(40,26),0,0,360,(224,170,56),-1);cv2.circle(a,(500,72),16,(224,170,56),-1);cv2.fillPoly(a,[np.array([[455,84],[430,40],[480,62]])],(224,170,56));return a
    st=np.ones((64,64,3),np.float32)*(232,226,216);st[:,:30]=(176,36,48);st=cv2.GaussianBlur(st,(0,0),.8)
    v=np.ones((256,256,3),np.float32)*(66,76,82);v*=(.62+.9*tex.noise(256,256,3,3,4))[...,None]
    def finestra(W=128,H=512):
        a=np.ones((H,W,3),np.float32)*(70,84,92)*(.55+.9*tex.noise(H,H,3,8,4)[:,:W])[...,None];Y=np.linspace(0,1,H)[:,None,None];a=a*(1.35-.7*Y)+np.array((40,52,62))*(1-Y)**2
        d=(74,34,24);l=(104,56,40)
        for x0,x1 in((0,12),(W-12,W)):a[:,x0:x1]=d
        a[int(H*.55):,W//2-7:W//2+7]=d;a[int(H*.55):,W//2-1:W//2+1]=(30,14,10)
        for y in(.30,.55):a[int(H*y)-9:int(H*y)+9]=d;a[int(H*y)-9:int(H*y)-6]=l
        a[H-14:]=d;return a
    Wb=lambda a,q=80:tex.webp(a,q)
    def webpa(a):
        import io;from PIL import Image;f=io.BytesIO();Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA').save(f,'WEBP',quality=80);return f.getvalue()
    tx=dict(pietra=Wb(tex.stone(),78),mattoni=Wb(matt((203,164,118)),80),mattoni2=Wb(cv2.addWeighted(matt((196,164,128),2).astype(np.float32),.45,(tex.marble(512,512,31,(206,190,166),(168,150,126),.6,4)).astype(np.float32),.55,0),78),coppi=Wb(tex.coppi(),80),intonaco=Wb(np.array((246,244,238),np.float32)*(.92+.14*tex.noise(512,512,4,3,6))[...,None],76),masegni=Wb(mas(),80),assi=Wb(assi(),80),foglie=webpa(fogl()),bandiere=Wb(band(),86),strisce=Wb(st,90),vetro=Wb(v,80),finestra=Wb(finestra(),86))
    col=dict(legno=(.10,.045,.03),ferro=(.02,.021,.022),scuro=(.012,.012,.013),grigio=(.34,.35,.35),palo=(.16,.115,.08),celeste=(.42,.52,.60),luce=(.95,.93,.85),oro=(.62,.40,.10),porfido=(.50,.20,.15),tronco=(.14,.10,.07),vetro2=(.10,.12,.13))
    ms=[m for m in dict.fromkeys(list(RB)+list(RD))];im=list(tx)
    mats=[(m,im.index(m) if m in tx else None,col.get(m,(1,1,1)),dict(dict(doubleSided=m in('coppi','bandiere','foglie')),**(dict(alphaMode='MASK',alphaCutoff=.5) if m=='foglie' else {}))) for m in ms]
    n3=tex.noise(256,256,14,7,5)
    def tint(m,V):
        c=np.ones((len(V),3))
        if m=='mattoni':
            q=n3[(np.floor(V[:,1]*5).astype(int))%256,(np.floor((V[:,0]+V[:,2])*5).astype(int))%256];fr=(V[:,2]>-1);y=V[:,1]
            r=np.where(fr,np.clip((4.9-y)/1.2+ (q-.5)*7-.35,0,1)*np.clip((5.2-y)/.6,0,1),0)+np.where(fr&(y>18.6),np.clip((q-.60)*7,0,.8),0)+np.where(fr,0,np.clip((q-.45)*2.,0,.45));r=np.clip(r,0,1)[:,None]
            c=c*(1-r)+np.array((.88,.60,.47))*r
            c*=np.where(V[:,1:2]<.5,.6,1)
        if m=='intonaco':
            f=(V[:,0]>11)&(V[:,2]>-37.5);c[f]=(.90,.83,.77);g=(V[:,0]<-13.2);c[g]=(.96,.94,.90)
        if m in('pietra','mattoni','mattoni2','palo','assi'):
            k=np.clip((.25-V[:,1:2])/.7,0,1);c=c*(1-k)+c*np.array((.42,.46,.36))*k     # umido e alghe a pelo d'acqua
        return c
    def prs(R):
        o=[]
        for m,d in R.items():
            a=np.clip(d['ao']/.80,0,1);a=(.74+.26*a) if m=='intonaco' else (.50+.50*a**1.1) if m in('pietra','mattoni','mattoni2') else .36+.64*a**1.15;c=np.stack([a,a**1.05,a**1.12],1)*tint(m,d['V'])*255;o.append((ms.index(m),d['V'],d['N'],d['U'],np.clip(c,0,255).astype(np.uint8),d['F']))
        return o
    glb('foscari.glb',[('base',prs(RB)),('det',prs(RD))],mats,[tx[k] for k in im]);print(os.path.getsize('foscari.glb')/1e6,'MB')
