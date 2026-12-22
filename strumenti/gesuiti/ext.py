import sys,math,numpy as np
from gk import *
import tex,trimesh
TILE=dict(pietra=4.,mattoni=2.,coppi=2.4,intonaco=5.,piombo=3.,ferro=1.)
B=Kit(TILE);D=Kit(TILE)   # B sempre, D dettagli (statue) da vicino
P='pietra'
DW=1.70
C1,C2,C3,C4=3.77,7.24,8.73,11.86
ZF={C1:1.22,C2:1.22,C3:-.2,C4:.17};WA,WB=.40,-.60     # assi colonne e piani del muro
def plan(h,wa=0,wb=0,side=-2.35,full=13.05):  # percorso da sinistra a destra con risalti sulle colonne; h=mezza larghezza del risalto
    R=[(-1e-9,WA+wa),(C1-h,WA+wa),(C1-h,ZF[C1]+h),(C1+h,ZF[C1]+h),(C1+h,WA+wa),(C2-h,WA+wa),(C2-h,ZF[C2]+h),(C2+h,ZF[C2]+h),(C2+h,ZF[C3]+h),(C3+h,ZF[C3]+h),(C3+h,WB+wb),(C4-h,WB+wb),(C4-h,ZF[C4]+h),(C4+h,ZF[C4]+h),(C4+h,WB+wb),(full,WB+wb),(full,side)]
    return [(-x,z) for x,z in reversed(R[1:])]+R[1:]
OUT=dict(flip=True)
def sw(K,path,prof,**k): K.sweep(P,path,prof,**k)
# --- zoccoli
h=.70
for S in(-1,1):
    for hh,wo,pr_ in((h+.08,.20,[(0,0),(0,.30),(-.02,.34),(-.08,.40)]),(h,.12,[(0,.4),(0,1.62),(.03,1.66),(.05,1.72),(.09,1.78),(.09,1.88),(.0,1.92),(-.35,1.95)])):
        q=[p for p in plan(hh,wo,wo) if p[0]*S>DW+.7];q=q+[(-DW-.72,WA+wo)] if S<0 else [(DW+.72,WA+wo)]+q;sw(B,q,pr_)
def pann(K,x0,x1,y0,y1,z,b=.09,d=.05,m=P):   # cornice in rilievo
    K.sweep(m,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)][::-1],[(0,0),(-.0,d),(-b*.5,d),(-b,.0)],closed=True) if False else None
    for (a,b_,c,e) in((x0,x1,y0,y0+b),(x0,x1,y1-b,y1),(x0,x0+b,y0+b,y1-b),(x1-b,x1,y0+b,y1-b)):K.box(m,a,b_,c,e,z-.01,z+d,skip='b')
for S in(-1,1):
    for c in(C1,C2,C4):pann(B,S*c-.52,S*c+.52,.62,1.5,ZF[c]+h)
    pann(B,S*5.5-.85,S*5.5+.85,.62,1.5,WA+.12)
# --- colonne
def colonna(K,x,z,y0,y1,r):
    K.box(P,x-r*1.36,x+r*1.36,y0,y0+.16,z-r*1.36,z+r*1.36,skip='d')
    K.lathe(P,x,z,[(r*1.30,y0+.16),(r*1.36,y0+.22),(r*1.34,y0+.30),(r*1.18,y0+.34),(r*1.12,y0+.40),(r*1.20,y0+.45),(r*1.20,y0+.50),(r*1.06,y0+.54),(r*1.0,y0+.62)],20)
    H=y1-y0-.62;K.lathe(P,x,z,[(r*(1-.14*max(0,(t-.3)/.7)**1.6),y0+.62+H*t) for t in(0,.2,.4,.6,.8,.96)]+[(r*.93,y1-.10),(r*.93,y1-.03),(r*.88,y1)],20)
Y0,Y1,YC=1.93,11.75,13.15;RC=.60
for S in(-1,1):
    for c in(C1,C2,C3,C4):
        colonna(B,S*c,ZF[c],Y0,Y1,RC);leafcap(D,P,(S*c,ZF[c]),RC*.88,YC-Y1,Y1)
        B.lathe(P,S*c,ZF[c],[(RC*.86,Y1),(RC*.9,Y1+.6),(RC*1.1,YC-.2),(RC*1.5,YC-.02)],8)
        wz=WA if c<8 else WB;B.box(P,S*c-.5,S*c+.5,Y0,YC,wz-.02,wz+.16,skip='bd')   # controlesena
        B.box(P,S*c-.62,S*c+.62,Y1+.15,YC,wz-.02,wz+.30,skip='b')
# --- muri dell'ordine inferiore con nicchie e portale
def arcopts(cx,y0,ys,r,n=12,r2=None):r2=r2 or r;return [(cx-r,y0),(cx+r,y0)]+[(cx+r*math.cos(a),ys+r2*math.sin(a)) for a in np.linspace(0,math.pi,n+1)]
NI=[(5.5,WA),(10.30,WB)];NY0,NYS,NR=3.55,6.45,.66
DW,DY0,DY1=1.70,.62,7.45
wA=[(-7.95,1.9),(7.95,1.9),(7.95,13.2),(-7.95,13.2)]
B.poly(P,[(-7.95,0),(-DW,0),(-DW,DY1),(DW,DY1),(DW,0),(7.95,0),(7.95,13.2),(-7.95,13.2)],[arcopts(S*5.5,NY0,NYS,NR)[::-1] for S in(-1,1)],fr=lambda u,v:(u,v,WA),cell=.75)
for S in(-1,1):
    a,b=(7.95,13.05) if S>0 else (-13.05,-7.95)
    B.poly(P,[(a,0),(b,0),(b,13.2),(a,13.2)],[arcopts(S*10.30,NY0,NYS,NR)],fr=lambda u,v:(u,v,WB),cell=.75)
    B.quad(P,(S*7.95,0,WA),(S*7.95,0,WB),(S*7.95,13.2,WB),(S*7.95,13.2,WA),uv=((0,3),(.2,3),(.2,0),(0,0))) if S>0 else B.quad(P,(-7.95,0,WB),(-7.95,0,WA),(-7.95,13.2,WA),(-7.95,13.2,WB),uv=((0,3),(.2,3),(.2,0),(0,0)))
    B.box(P,min(S*13.05,S*12.0),max(S*13.05,S*12.0),0,15.4,-2.35,WB-.01,skip='f')
def nicchia(K,cx,wz):
    t=np.linspace(-math.pi/2,math.pi/2,13);G=[]
    for y in(NY0,NYS):G.append([(cx+NR*math.sin(a),y,wz-NR*.92*math.cos(a)) for a in t])
    K.grid(P,G,flip=False)
    # conchiglia scanalata
    G=[]
    for i in range(9):
        e=i/8*math.pi/2;row=[]
        for j in range(33):
            a=-math.pi/2+math.pi*j/32;fl=1-.09*abs(math.cos(a*8))*math.cos(e*.3)*(i<8);r=NR*fl
            # ventaglio dal centro della corda in basso
            row.append((cx+r*math.sin(a)*math.cos(e),NYS+NR*math.sin(e),wz-r*.92*math.cos(a)*math.cos(e)))
        G.append(row)
    K.grid(P,G,crease=60)
    K.poly(P,[(cx-NR,wz),(cx-NR,wz-NR),(cx+NR,wz-NR),(cx+NR,wz)],fr=lambda u,v:(u,NY0,v),flip=True)
    A_=arcopts(cx,NY0,NYS,NR+.0)
    o=arcopts(cx,NY0,NYS,NR+.13)
    K.poly(P,[(cx-NR-.13,NY0)]+[(cx-NR,NY0)]+list(reversed(A_[2:]))+[(cx+NR,NY0),(cx+NR+.13,NY0)]+o[2:],fr=lambda u,v:(u,v,wz+.05))
    K.box(P,cx-1.0,cx+1.0,NY0-.22,NY0,wz-.01,wz+.16,skip='b');K.box(P,cx-.95,cx+.95,2.15,NY0-.22,wz-.01,wz+.05,skip='b');pann(K,cx-.8,cx+.8,2.35,3.15,wz+.05,.07,.04)
    K.box(P,cx-.32,cx+.32,NY0,NY0+.28,wz-.52,wz+.02,skip='bd')
w1=1.02
for S in(-1,1):
    for u,wz in NI:
        cx=S*u;nicchia(B,cx,wz);hw=1.05
        for y,hh,o in((7.35,.10,.12),(8.02,.10,.14),(8.55,.14,.22)):B.box(P,cx-hw,cx+hw,y,y+hh,wz-.01,wz+o,skip='b')
        pann(B,cx-.95,cx+.95,8.95,10.95,wz,.10,.06);B.lathe(P,0,0,[(0,0)]*2,3) if 0 else None
        # tondo
        t=np.linspace(0,2*math.pi,25);B.grid(P,[[(cx+r*math.sin(a),9.95+r*math.cos(a),wz+z) for a in t] for r,z in((.66,0),(.66,.07),(.56,.07),(.54,.02),(.0,.05))],flip=True)
        B.box(P,cx-hw,cx+hw,11.3,11.42,wz-.01,wz+.08,skip='b')
# --- portale
for (x0,x1,y0,y1,d) in((-DW-.62,-DW,DY0,DY1,.42),(DW,DW+.62,DY0,DY1,.42),(-DW-.62,DW+.62,DY1,DY1+.62,.42)):B.box(P,x0,x1,y0,y1,WA-1.0,WA+d-.12,skip='b')
B.sweep(P,[(-DW-.70,.62),(-DW-.70,DY1+.70),(DW+.70,DY1+.70),(DW+.70,.62)],[(0,0),(0,0)]) if 0 else None
for q,d in((.62,.36),(.46,.42),(.12,.38)):
    w=.10 if q!=.46 else .16
    B.box(P,-DW-q,-DW-q+w,DY0,DY1+q-w,WA,WA+d,skip='b');B.box(P,DW+q-w,DW+q,DY0,DY1+q-w,WA,WA+d,skip='b');B.box(P,-DW-q,DW+q,DY1+q-w,DY1+q,WA,WA+d,skip='b')
B.box(P,-DW-1.05,-DW-.62,DY0,8.1,WA,WA+.22,skip='b');B.box(P,DW+.62,DW+1.05,DY0,8.1,WA,WA+.22,skip='b')
B.box(P,-2.35,2.35,8.05,8.75,WA,WA+.34,skip='b')
B.quad('scritta',(-1.55,8.17,WA+.35),(1.55,8.17,WA+.35),(1.55,8.65,WA+.35),(-1.55,8.65,WA+.35))
pc=[(0,8.75),(.05,8.80),(.08,8.86),(.26,8.92),(.30,9.0),(.38,9.06),(.38,9.10),(0,9.12)]
B.sweep(P,[(-2.45,WA),(-2.45,WA+.36),(2.45,WA+.36),(2.45,WA)],pc,ends=False);B.poly(P,[(-2.83,WA),(-2.83,WA+.74),(2.83,WA+.74),(2.83,WA)],fr=lambda u,v:(u,9.11,v),flip=True)
# timpano curvo spezzato: due archi
def arcband(K,cx,cy,r,a0,a1,z0,prof,n=14):
    G=[[(cx+(r+o)*math.sin(a),cy+(r+o)*math.cos(a),z0+z) for a in np.linspace(a0,a1,n+1)] for o,z in prof];K.grid(P,G,flip=False)
    for a,fl in((a0,True),(a1,False)):K.poly(P,[(o,z) for o,z in prof],fr=lambda o,z:(cx+(r+o)*math.sin(a),cy+(r+o)*math.cos(a),z0+z),flip=fl)
R0=3.05
for S in(-1,1):
    a=(.42,1.16);a=a if S>0 else(-a[1],-a[0]);arcband(B,0,7.95,R0,a[0],a[1],WA,[(-.52,0),(-.52,.30),(-.36,.36),(-.30,.50),(-.12,.58),(-.08,.72),(0,.74),(.03,0)])
# --- trabeazione inferiore
E1=plan(.60,.12,.12)
sw(B,E1,[(-.35,YC),(0,YC),(0,YC+.20),(.03,YC+.21),(.03,YC+.44),(.07,YC+.46),(.10,YC+.56),(.10,YC+.60),(0,YC+.62),(0,YC+1.28),(.05,YC+1.32),(.10,YC+1.42),(.14,YC+1.46),(.40,YC+1.50),(.40,YC+1.64),(.46,YC+1.68),(.56,YC+1.82),(.56,YC+1.88),(-.05,YC+1.96)],ends=False)
YE=YC+1.95
B.poly(P,[(x,z-.0) for x,z in plan(.62,.14,.14)],fr=lambda u,v:(u,YE,v),flip=True);B.poly(P,[(x,z) for x,z in plan(.60,.12,.12)],fr=lambda u,v:(u,YC,v),flip=False)
# --- piedistalli delle statue e attico
YP=YE+1.65
def pied(x,z):
    q=.52;sq=[(x-q,z-q),(x-q,z+q),(x+q,z+q),(x+q,z-q)];sw(B,sq[::1],[(.10,YE-.02),(.10,YE+.18),(.0,YE+.28),(0,YP-.28),(.05,YP-.24),(.13,YP-.12),(.13,YP-.02),(-.1,YP)],closed=True);B.box(P,x-q,x+q,YP-.03,YP,z-q,z+q,skip='bflrd')
    pann(B,x-.36,x+.36,YE+.42,YP-.42,z+q,.05,.03)
for S in(-1,1):
    for c in(C1,C2,C3,C4):pied(S*c,ZF[c]-.02)
WU=.05;HU=7.72   # muro superiore
sw(B,[(-HU,-2.4),(-HU,WU+.10),(HU,WU+.10),(HU,-2.4)],[(.1,YE-.02),(.1,YE+.25),(0,YE+.32),(0,YP-.22),(.06,YP-.18),(.14,YP-.08),(.14,YP),(-.12,YP+.03)],ends=False)
# --- ordine superiore
YU=22.3;FW,F0,F1=1.22,YP+.10,20.75
win=[(-FW,F0),(FW,F0)]+[(FW*math.cos(a)/math.cos(a0) if 0 else x,y) for x,y in [(FW*(1-2*t),F1+.32*(1-(1-2*t)**2)) for t in np.linspace(0,1,11)] for a in(0,) for a0 in(0,)]
B.poly(P,[(-HU,YE),(HU,YE),(HU,YU),(-HU,YU)],[win],fr=lambda u,v:(u,v,WU),cell=.75)
G=[[(x,y,WU+z) for x,y in win+[win[0]]] for z in(0,-.42)];B.grid(P,G,flip=False,crease=50)
B.poly('vetro',win,fr=lambda u,v:(u,v,WU-.38),uv=lambda u,v:(u/2.44+.5,(F1+.32-v)/(F1+.32-F0)))
for x in(-FW,-FW/3,FW/3,FW):B.box('legno',x-.045,x+.045,F0,F1+.30,WU-.40,WU-.28,skip='b')
for k in range(1,4):B.box('legno',-FW,FW,F0+(F1-F0)*k/4+.1-.04,F0+(F1-F0)*k/4+.1+.04,WU-.40,WU-.29,skip='b')
B.box('legno',-FW,FW,F0,F0+.1,WU-.40,WU-.28,skip='b')
def cornwin(q,w,d):
    o=[(x*(1+q/FW),y+(q if i>1 else 0)) for i,(x,y) in enumerate(win)];p=[(x*(1+(q-w)/FW),y+((q-w) if i>1 else 0)) for i,(x,y) in enumerate(win)]
    o=[o[1]]+o[2:]+[o[0]];p=[p[1]]+p[2:]+[p[0]];n=len(o)
    B.grid(P,[[(*o[i],WU) for i in range(n)],[(*o[i],WU+d) for i in range(n)],[(*p[i],WU+d) for i in range(n)],[(*p[i],WU) for i in range(n)]],flip=False,crease=50)
cornwin(.50,.16,.20);cornwin(.32,.30,.13)
B.box(P,-FW-.7,FW+.7,F0-.16,F0,WU,WU+.30,skip='b')
for S in(-1,1):
    for x0,x1,d in((2.02+.0,2.0,0),):pass
    B.mirror if 0 else None
    for a,b,d in((3.25,4.30,.16),(3.05,4.50,.09),(6.65,7.72,.16),(6.45,7.72,.09)):
        x0,x1=(a,b) if S>0 else(-b,-a);B.box(P,x0,x1,YP+.03,YU,WU-.01,WU+d,skip='b')
    x0,x1=(4.62,6.33) if S>0 else(-6.33,-4.62);pann(B,x0,x1,YP+.35,YU-.35,WU,.10,.06)
    x0,x1=(1.98,2.92) if S>0 else(-2.92,-1.98);pann(B,x0,x1,YP+.35,YU-.35,WU,.08,.05)
    B.box(P,S*HU-.02 if S<0 else HU-.6,S*HU+.6 if S<0 else HU+.02,YE,YU,-2.4,WU-.005,skip='f')
def pU(h=0):
    R=[(3.05,WU+.10),(3.05,WU+.34),(HU+.05,WU+.34),(HU+.05,-2.4)];return [(-x,z) for x,z in reversed(R)]+R
prU=[(-.3,YU),(0,YU),(0,YU+.22),(.04,YU+.23),(.04,YU+.48),(.10,YU+.52),(.12,YU+.62),(0,YU+.64),(0,YU+1.55),(.06,YU+1.6),(.14,YU+1.72),(.18,YU+1.76),(.52,YU+1.80),(.52,YU+1.98),(.60,YU+2.04),(.72,YU+2.20),(.72,YU+2.28),(-.05,YU+2.36)]
sw(B,pU(),prU,ends=False);YG=YU+2.34;B.poly(P,pU(),fr=lambda u,v:(u,YU,v),flip=False)
# --- timpano
HG=HU+.77;AP=4.75
B.poly(P,[(-HG+.3,YG-.2),(HG-.3,YG-.2),(0,YG+AP-.1)],fr=lambda u,v:(u,v,WU+.12),cell=.75)
B.poly(P,[(-2.75,YG+.05),(2.75,YG+.05),(0,YG+.05+2.75*AP/HG)][::1],fr=lambda u,v:(u,v,WU+.05)) if 0 else None
def rake(prof,x0,x1,z0,K=B):   # cornice inclinata, prof=(fuori,alto perpendicolare)
    n=math.hypot(HG,AP);
    for S in(-1,1):
        G=[]
        for o,v in prof:
            dy=v*n/HG;G.append([(S*x,YG+AP*(1-x/HG)+dy,z0+o) for x in(x0,x1)])
        K.grid(P,G,flip=S<0)
        K.poly(P,[(o,v) for o,v in prof],fr=lambda o,v:(S*x1,YG+AP*(1-x1/HG)+v*n/HG,z0+o),flip=S>0);
        if x0>0:K.poly(P,[(o,v) for o,v in prof],fr=lambda o,v:(S*x0,YG+AP*(1-x0/HG)+v*n/HG,z0+o),flip=S<0)
pr=[(0,-1.25),(.03,-1.24),(.03,-.95),(.10,-.90),(.12,-.80),(0,-.78),(0,-.55),(.10,-.42),(.44,-.38),(.44,-.22),(.52,-.16),(.64,0),(.64,.08),(-.6,.10)]
rake(pr,0,3.0,WU+.12);rake(pr,3.0,HG,WU+.36)
# scalini del portale
def scal(w,z,y):
    r=.9;R=[(w,WA)]+[(w,z-r)]+[(w-r+r*math.cos(a),z-r+r*math.sin(a)) for a in np.linspace(.15,math.pi/2,6)];Q=[(-x,q) for x,q in reversed(R)]+R
    sw(B,Q,[(0,y-.155),(0,y-.05),(.03,y-.03),(.03,y),(-.05,y)],ends=False);B.poly(P,Q,fr=lambda u,v:(u,y,v),flip=True)
for i,(w,z) in enumerate([(4.35,3.55),(3.95,3.18),(3.55,2.82),(3.15,2.46)]):scal(w,z,.155*(i+1))
# porta di bronzo in fondo allo sguancio
B.quad('porta',(-DW,.60,WA-.75),(DW,.60,WA-.75),(DW,DY1,WA-.75),(-DW,DY1,WA-.75))
B.box(P,-DW-.05,DW+.05,.3,.62,WA-.8,WA+.5,skip='d')
# --- corpo della chiesa (pianta OpenStreetMap)
ax=-.22;I='intonaco'
def corpo(pts,y0,y1,m=I):
    A_=[(x-ax,z) for x,z in pts];a=sum(A_[i][0]*A_[(i+1)%len(A_)][1]-A_[(i+1)%len(A_)][0]*A_[i][1] for i in range(len(A_)))
    if a>0:A_=A_[::-1]
    B.sweep(m,A_,[(0,y0),(0,y1)],closed=True);B.sweep(P,A_,[(0,y1-.35),(.12,y1-.28),(.28,y1-.10),(.30,y1)],closed=True);return A_
def falda(p,m='coppi'):B.poly(m,[(a[0],a[2]) for a in p],fr=lambda u,v:next(q for q in p if q[0]==u and q[2]==v),flip=True)
def tetto(x0,x1,z0,z1,y,h,ov=.35):    # due falde, colmo lungo z
    c=(x0+x1)/2;L=math.hypot(c-x0+ov,h)/2.4
    for S,xe in((-1,x0-ov),(1,x1+ov)):
        yy=y-ov*h/(c-x0);a=(xe,yy,z1+.0);b=(xe,yy,z0);d=(c,y+h,z0);e=(c,y+h,z1)
        q=[b,a,e,d] if S<0 else[a,b,d,e];l=(z1-z0)/2.4;B.quad('coppi',*q,uv=((0,L),(l,L),(l,0),(0,0)))
    B.poly(I,[(x0,y),(x1,y),(c,y+h)],fr=lambda u,v:(u,v,z0),flip=True)
NW=7.5;ZE=-57.8
B.box(I,-NW,NW,9,24.0,ZE,-.35,skip='ud');B.sweep(P,[(-NW,-.5),(-NW,ZE),(NW,ZE),(NW,-.5)][::-1],[(0,23.4),(.10,23.5),(.25,23.8),(.35,24.0)],flip=True,ends=False);tetto(-NW,NW,ZE,-.3,24.0,4.6)
B.box(I,-13.2,12.9,9,20.6,-43.6,-30.3,skip='ud')
# tetto del transetto
for z0,z1 in((-43.6,-30.3),):
    c=(z0+z1)/2;L=1+(z1-z0)/2/2.4
    B.quad('coppi',(-13.5,20.5,z1+.35),(13.2,20.5,z1+.35),(13.2,24.0,c),(-13.5,24.0,c),uv=((0,3),(11,3),(11,0),(0,0)));B.quad('coppi',(13.2,20.5,z0-.35),(-13.5,20.5,z0-.35),(-13.5,24.0,c),(13.2,24.0,c),uv=((0,3),(11,3),(11,0),(0,0)))
    for x,f in((-13.2,False),(12.9,True)):B.poly(I,[(z0,20.6),(z1,20.6),(c,24.0)],fr=lambda u,v:(x,v,u),flip=f)
osm=[(11.77,-57.51),(11.61,-46.03),(16.29,-45.79),(16.29,-15.8),(13.62,-15.87),(13.56,-11.48),(12.6,-11.55),(12.6,-2.2),(-13.24,-2.34),(-13.2,-9.25),(-15.14,-9.19),(-15.14,-30.02),(-20.9,-29.97),(-21.04,-40.87),(-23.37,-40.95),(-23.65,-59.44)]
Q=corpo(osm,0,13.0)
# falde delle navatelle: da 13 m al muro della navata
def lean(S,x,z0,z1,y=13.0,yt=16.6):
    a=(x+S*.3,y-.05,z1);b=(x+S*.3,y-.05,z0);c=(S*NW,yt,z0);d=(S*NW,yt,z1);l=(z1-z0)/2.4;w=abs(abs(x)-NW)/2.4
    q=[a,b,c,d] if S>0 else[b,a,d,c];B.quad('coppi',*q,uv=((0,w),(l,w),(l,0),(0,0)));B.poly(I,[(0,0),(1,0),(1,1)],fr=lambda u,v:(x+(S*NW-x)*u,y+(yt-y)*v,z1),flip=S>0)
    B.poly(I,[(0,0),(1,0),(1,1)],fr=lambda u,v:(x+(S*NW-x)*u,y+(yt-y)*v,z0),flip=S<0)
lean(-1,-13.0,-9.2,-2.4);lean(-1,-14.9,-30.3,-9.2);lean(1,12.8,-11.5,-2.3);lean(1,13.8,-15.8,-11.5);lean(1,16.5,-30.3,-15.8);lean(1,16.5,-45.8,-43.6);lean(1,12.0,-57.5,-45.8);lean(-1,-20.7,-43.6,-30.3) if 0 else None
B.quad('coppi',(-13.2,13.0,-30.3),(-20.9,13.0,-30.3),(-20.9,13.0,-43.6),(-13.2,14.8,-43.6),uv=((0,0),(0,3),(5,3),(5,0)));B.quad('coppi',(12.9,14.8,-43.6),(16.6,13.0,-43.6),(16.6,13.0,-30.3),(12.9,14.8,-30.3)[:3],uv=((0,0),(0,2),(5,2),(5,0)))
lean(-1,-23.2,-59.3,-43.6)
# finestre termali della navata e finestre dei fianchi
def finarc(x,S,zc,y,r,h):
    p=[(zc-r,y),(zc+r,y)]+[(zc+r*math.cos(a),y+h+r*math.sin(a)*(1 if h==0 else .5)) for a in np.linspace(0,math.pi,11)]
    B.poly('vetro',p,fr=lambda u,v:(x+S*.03,v,u),flip=S>0,uv=lambda u,v:((u-zc)/(2*r)+.5,1-(v-y)/(h+r)))
    o=[(zc+(u-zc)*1.14,y-.18 if v==y else v+.2) for u,v in p];n=len(p);B.grid(P,[[(x+S*d,q[1],q[0]) for q in L+[L[0]]] for L,d in((o,0),(o,.12),(p,.12),(p,.02))],flip=S>0,crease=50)
for S in(-1,1):
    for z in(-6.5,-15.2,-23.9):finarc(S*NW,S,z,18.2,1.5,2.2)
    for z in(-50.,):finarc(S*NW,S,z,18.2,1.3,2.2)
    for z in(-12.5,-19,-25.5):finarc((14.92 if S<0 else 16.51)*S,S,z if S<0 else z-4,8.2,1.0,.6)
finarc(-13.2,-1,-37,16.2,1.6,1.2);finarc(12.9,1,-37,16.2,1.6,1.2)
# --- campanile di mattoni (41 m)
tc=((-20.97-12.17)/2-ax,(-38.6-30.05)/2);hw=4.15
def torre(w,y0,y1,m,prof=None):
    sq=[(tc[0]-w,tc[1]-w),(tc[0]-w,tc[1]+w),(tc[0]+w,tc[1]+w),(tc[0]+w,tc[1]-w)];B.sweep(m,sq,prof or[(0,y0),(0,y1)],closed=True)
torre(hw,0,29.5,'mattoni')
for k in range(4):
    M=T3(tc[0],0,tc[1],ry=k*math.pi/2)
    def lato():
        for x in(-3.6,-1.2,1.2,3.6):B.box('mattoni',x-.55 if abs(x)>2 else x-.3,x+.55 if abs(x)>2 else x+.3,13,28.6,hw-.02,hw+.22,skip='b')
        B.box('mattoni',-hw,hw,28.2,29.5,hw-.02,hw+.23,skip='b')
        # cella: trifora
        hs=[arcopts(x,31.2,34.2,.85) for x in(-2.35,0,2.35)];B.poly(P,[(-3.95,30.2),(3.95,30.2),(3.95,36.6),(-3.95,36.6)],hs,fr=lambda u,v:(u,v,3.95))
        for hh in hs:B.grid(P,[[(x,y,z) for x,y in hh+[hh[0]]] for z in(3.95,3.35)],flip=False,crease=50)
        B.poly('scuro',[(-3.3,30.6),(3.3,30.6),(3.3,36.4),(-3.3,36.4)],fr=lambda u,v:(u,v,2.2))
    B.at(M,lato)
torre(hw,29.5,30.2,P,[(.02,29.4),(.18,29.55),(.38,29.9),(.4,30.1),(-.3,30.25)]);torre(3.95,0,0,P,[(0,36.5),(.06,36.8),(.2,37.0),(.45,37.25),(.45,37.45),(-.6,37.6)])
torre(3.2,37.5,39.2,'mattoni');torre(3.2,0,0,P,[(0,39.0),(.2,39.15),(.3,39.4),(0,39.45)]);torre(3.4,0,0,'coppi',[(0,39.45),(-3.38,41.4)])
B.lathe('ferro',tc[0],tc[1],[(.05,41.3),(.05,43.2),(0,43.2)],5);B.box('ferro',tc[0]-.45,tc[0]+.45,42.5,42.62,tc[1]-.05,tc[1]+.05)
# --- statue
def st(x,y,z,h,seed,ry=0,**k):
    v,f,n=fig(seed,**k);D.xf=T3(x,y,z,ry,h);D.add(P,v,f,v[:,[0,1]]*h/4,n);D.xf=None
def aureola(x,y,z,r=.42,K=D):
    t=np.linspace(0,2*math.pi,21);K.tube('ferro',[(x+r*math.sin(a),y+r*math.cos(a),z) for a in t],.014,4)
def libro(Q):return np.maximum(np.maximum(np.abs(Q[...,0]+.10)-.06,np.abs(Q[...,1]-.60)-.075),np.abs(Q[...,2]-.17)-.022)*.8
def croce(Q):return np.minimum(cap(Q,(.16,.42,.15),(.20,1.02,.10),.013),cap(Q,(.10,.90,.115),(.28,.87,.115),.013))
def asta(Q):return cap(Q,(.25,.05,.10),(.24,1.08,.10),.011)
POSE=[dict(armL=((-.2,.62,.04),(-.09,.60,.15)),attr=libro),dict(armR=((.22,.62,.05),(.16,.70,.15)),attr=croce),dict(armL=((-.24,.66,.06),(-.33,.80,.12)),armR=((.19,.60,.04),(.06,.55,.15))),dict(armR=((.23,.62,.04),(.24,.66,.12)),attr=asta),dict(armL=((-.2,.6,.02),(-.10,.72,.12)),armR=((.2,.6,.02),(.08,.70,.13))),dict(armL=((-.2,.60,.05),(-.05,.62,.15)),armR=((.24,.62,.05),(.32,.52,.12))),dict(armL=((-.21,.6,.03),(-.17,.45,.1)),armR=((.2,.62,.05),(.05,.66,.15)),attr=libro),dict(armL=((-.22,.62,.05),(-.28,.72,.14)),armR=((.19,.58,.03),(.13,.44,.09)))]
TS=int(sys.argv[1]) if len(sys.argv)>1 else 1000
i=0
for S in(-1,1):
    for c in(C1,C2,C3,C4):
        z=ZF[c];ry=(.0,.12,-.25,.1)[i%4]*S;st(S*c,YP-.02,z,2.75,i+1,ry,turn=(.35,-.3,.5,-.5)[i%4],lean=.022*(1 if i%2 else -1),beard=0 if i in(3,6) else 1,tris=TS,**POSE[i]);aureola(S*c+.03,YP+2.62,z-.12);i+=1
for k,(u,wz) in enumerate([(-10.3,WB),(-5.5,WA),(5.5,WA),(10.3,WB)]):
    st(u,NY0+.26,wz-.30,2.75,20+k,(.15,-.1,.1,-.2)[k],turn=(.4,-.4,.35,-.3)[k],tris=TS*2,**POSE[[4,2,0,5][k]]);aureola(u,NY0+2.88,wz-.42)
# Assunta e angeli sul timpano
def yr(x):return YG+AP*(1-abs(x)/HG)+.12
zt=WU+.35
st(0,yr(0)+.55,zt,3.1,40,0,turn=.1,beard=0,seat=0,armL=((-.25,.74,.06),(-.38,.92,.12)),armR=((.26,.76,.06),(.40,.96,.10)),tris=int(TS*1.4))
def nube(x,y,z,r,sd):
    R=np.random.RandomState(sd);c=[(R.uniform(-1,1)*r,R.uniform(-.2,.35)*r,R.uniform(-.35,.35)*r) for _ in range(8)]
    def f(P_):
        d=1e3
        for q in c:d=smin(d,np.linalg.norm(P_-A(q),axis=-1)-r*.42,r*.12)
        return d
    v,F,n=sdfmesh(f,(-1.6*r,-.8*r,-.9*r),(1.6*r,.9*r,.9*r),r/16,500);D.xf=T3(x,y,z);D.add(P,v,F,v[:,:2]/4,n);D.xf=None
nube(0,yr(0)+.35,zt,.85,1)
star=[]
for k in range(12):
    a=k*math.pi/6;D.box if 0 else None;D.tube('ferro',[(0+.12*math.sin(a),yr(0)+3.75+.12*math.cos(a),zt-.05),(.42*math.sin(a),yr(0)+3.75+.42*math.cos(a),zt-.05)],[.055,.01],4)
up=dict(armL=((-.22,.70,.08),(-.16,.90,.16)),armR=((.22,.66,.08),(.12,.62,.2)));up2=dict(armL=((-.2,.66,.08),(-.07,.70,.18)),armR=((.2,.66,.08),(.06,.72,.18)))
st(-1.15,yr(1.2)-.1,zt+.1,1.9,41,.5,wings=1,seat=1,beard=0,kid=1,tris=TS,turn=.4,**up);st(1.25,yr(1.2)-.1,zt+.1,2.1,42,-.5,wings=1,seat=1,beard=0,tris=TS,turn=-.5,**up2)
st(3.6,yr(3.6)-.15,zt+.2,2.5,43,-.6,wings=1,seat=1,beard=0,tris=TS,turn=-.5,**up2);st(-3.6,yr(3.6)-.15,zt+.2,2.4,44,.6,wings=1,seat=1,beard=0,tris=TS,turn=.6,**up)
st(-2.3,yr(2.3)-.1,zt+.2,1.3,45,.3,wings=1,seat=1,beard=0,tris=int(TS*.7),**up2);st(5.2,yr(5.2)-.1,zt+.2,1.25,46,-.3,wings=1,seat=1,beard=0,tris=int(TS*.7),**up)
st(-5.4,yr(5.4)-.1,zt+.2,1.25,47,.3,wings=1,seat=1,beard=0,tris=int(TS*.7),**up)
st(6.9,yr(6.9)-.2,zt+.2,2.2,48,-.5,wings=1,seat=1,beard=0,tris=TS,turn=-.6,**up2);st(-7.1,yr(7.1)-.2,zt+.2,2.1,49,.5,wings=1,seat=1,beard=0,tris=TS,turn=.5,**up)
# angeli e raggiera sul portale
for S in(-1,1):st(S*1.72,10.42,WA+.45,1.75,60+S,-S*.55,wings=1,seat=1,beard=0,tris=TS,turn=-S*.5,**(up if S<0 else up2))
for k in range(32):
    a=k*math.pi/16;r=(1.12,.92,1.02,.86)[k%4];D.tube(P,[(.36*math.sin(a),11.25+.36*math.cos(a),WA+.22),(r*math.sin(a),11.25+r*math.cos(a),WA+.13)],[.05,.045],4)
t=np.linspace(0,2*math.pi,25);D.grid(P,[[(r*math.sin(a),11.25+r*math.cos(a),WA+z) for a in t] for r,z in((.48,.05),(.48,.26),(.40,.28),(.38,.22),(0,.22))],flip=True)
for x in(-.17,0,.17):D.box(P,x-.02,x+.02,11.13,11.33,WA+.2,WA+.29,skip='b')
D.box(P,-.04,.04,11.23,11.26,WA+.2,WA+.29);D.box(P,-.02,.02,11.33,11.56,WA+.2,WA+.29);D.box(P,-.08,.08,11.45,11.49,WA+.2,WA+.29)
for x in(.24,):D.box(P,x-.05,x+.05,11.13,11.16,WA+.2,WA+.29);D.box(P,x-.05,x+.05,11.30,11.33,WA+.2,WA+.29)
# --- vetro e luce ambientale
def bake(RR,seed=1,n=72):
    V=[];F=[];o=0
    for R in RR:
        for m,d in R.items():V.append(d['V']);F.append(d['F']+o);o+=len(d['V'])
    V=np.concatenate(V);F=np.concatenate(F);g=np.array([[-60,-.01,60],[60,-.01,60],[60,-.01,-90],[-60,-.01,-90]]);F=np.r_[F,A([(0,1,2),(0,2,3)]).astype(int)+len(V)];V=np.r_[V,g];tm=trimesh.Trimesh(V,F,process=False)
    rr=np.random.RandomState(3);u=rr.rand(n,2);ph=u[:,0]*2*math.pi;r=np.sqrt((np.arange(n)+.5)/n);L=np.c_[r*np.cos(ph),r*np.sin(ph),np.sqrt(1-r*r)]
    for R in RR:
        for m,d in R.items():
            N=d['N'];t=np.where(np.abs(N[:,1:2])<.9,[[0,1,0]],[[1,0,0]]);T=np.cross(t,N);T/=np.linalg.norm(T,axis=1)[:,None];Bt=np.cross(N,T)
            dirs=(L[None,:,0:1]*T[:,None]+L[None,:,1:2]*Bt[:,None]+L[None,:,2:3]*N[:,None]);org=np.repeat((d['V']+N*.03)[:,None],n,1).reshape(-1,3);dd=dirs.reshape(-1,3)
            loc,ir,_=tm.ray.intersects_location(org,dd,multiple_hits=False);w=np.ones(len(org));dist=np.linalg.norm(loc-org[ir],axis=1);w[ir]=np.clip(dist/9,0,1)**.7*.75
            w=w*np.where(dd[:,1]<0,.8,1);d['ao']=np.clip(w.reshape(-1,n).mean(1),0,1)
if __name__=='__main__':
    RB=finish(B,2.2,dict(coppi=30,mattoni=6,intonaco=7,vetro=30,porta=1.3,scritta=9));RD=finish(D,9)
    for nm,R in(('base',RB),('det',RD)):print(nm,{m:(len(d['V']),len(d['F'])) for m,d in R.items()},sum(len(d['F']) for d in R.values()))
    bake([RB,RD])
    tx=dict(pietra=tex.webp(tex.stone(),80),mattoni=tex.webp(tex.mattoni(),76),coppi=tex.webp(tex.coppi(),80),intonaco=tex.webp(tex.intonaco(),78),porta=tex.webp(tex.door(),84),scritta=tex.webp(tex.scritta('IESV · AC · DEIPARAE · ASSVMPTAE · VIRGINI\nPER · QVOS · OMNIA · PATRITY · MANINI'),80))
    v=np.ones((256,256,3),np.float32)*(58,64,66);v*=(.8+.5*tex.noise(256,256,8,3,3))[...,None];
    for k in range(0,256,16):v[:,k]*=.55;v[k]*=.55
    tx['vetro']=tex.webp(v)
    ms=['pietra','mattoni','coppi','intonaco','porta','scritta','vetro','legno','ferro','scuro'];im=list(tx);col=dict(legno=(.12,.06,.03),ferro=(.012,.013,.014),scuro=(.02,.02,.022))
    mats=[(m,im.index(m) if m in tx else None,col.get(m,(1,1,1)),dict(doubleSided=m in('coppi',)) ) for m in ms]
    def prs(R):
        o=[]
        for m,d in R.items():
            a=np.clip((d['ao']/.80),0,1);a=.36+.64*a**1.15 if m!='porta' else .7+.3*a;c=np.stack([a,a**1.06,a**1.14],1)*255;o.append((ms.index(m),d['V'],d['N'],d['U'],c.astype(np.uint8),d['F']))
        return o
    glb('gesuiti.glb',[('base',prs(RB)),('det',prs(RD))],mats,[tx[k] for k in im])
    import os;print(os.path.getsize('gesuiti.glb')/1e6,'MB')
