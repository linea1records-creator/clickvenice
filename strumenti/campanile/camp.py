# Interno del Campanile di San Marco: atrio, scala metallica attorno all'ascensore, cella campanaria (dalle 4 foto di Pietro).
# x a destra e z verso la porta (0,0 = centro della torre), y in alto. Le stesse misure stanno in `CMP` di gtvenice.js.
import sys,math,os,io,cv2,numpy as np
from gk import *
import gk,tex,trimesh
from shapely.geometry import Polygon,Point,box as sbox
from shapely.ops import unary_union
from PIL import Image
H=4.3;I=3.0;RI=3.1;NF=16;NG=17;TR=2*I/NG;AL=RI/NG;YB=RI*NF;E=1.25
TILE=dict(mattoni=2.,pietra=3.,marmo=2.2,acciaio=1.,forato=.5,lamiera=.5,legno=1.6,pavim=2.4,scacchi=1.2,bronzo=2.,rete=.6,cart=1.)
K=Kit(TILE);G_={'k':K}
def rot(k):return T3(ry=-k*math.pi/2)
def arcp(cx,y0,ys,hw,n=14):return [(cx-hw,y0),(cx+hw,y0)]+[(cx+hw*math.cos(a),ys+hw*math.sin(a)) for a in np.linspace(0,math.pi,n+1)]
# ---------- pareti della canna: quattro lati, finestrelle lungo le rampe ----------
WIN=[];LAMP=[]
def parete(k):
    # nel riferimento della parete di fondo: z=-H, dentro verso +z; x lungo la rampa
    hs=[]
    for f in range(NF):
        if f%4==k:
            y=f*RI+RI/2+1.15;hs.append((y,f))
    ext=[(-H,0),(H,0),(H,YB-.5),(-H,YB-.5)];holes=[arcp(0,y,y+.75,.3,8) for y,f in hs]
    P=sbox(-H,0,H,YB-.5)
    if k==2:P=P.difference(Polygon(arcp(0,-.1,2.15,.95,16)))
    for h in holes:P=P.difference(Polygon(h))
    e=list(P.exterior.coords)[:-1];e=e[::-1] if not P.exterior.is_ccw else e
    K.poly('mattoni',e,[list(r.coords)[:-1] for r in P.interiors],fr=lambda u,v:(u,v,-H),uv=lambda u,v:(u/2,-v/2),cell=1.6,size=1.8,to=(0,20,0))
    for (y,f),h in zip(hs,holes):
        c=h+[h[0]];K.grid('pietra',[[(u,v,-H+.04) for u,v in c],[(u*.8,y+.1+(v-y)*.86,-H-.75) for u,v in c]],crease=30)
        K.poly('luce',[(u*.8,y+.1+(v-y)*.86) for u,v in h],fr=lambda u,v:(u,v,-H-.75),to=(0,y,0));o=arcp(0,y-.1,y+.75,.44,8);o=o+[o[0]];K.grid('pietra',[[(u,v,-H+.05) for u,v in o],[(u,v,-H+.05) for u,v in c]]);K.grid('pietra',[[(u,v,-H) for u,v in o],[(u,v,-H+.05) for u,v in o]])
        WIN.append(tuple((rot(k)@A((0,y+.5,-H+.35,1)))[:3]))
    # cornici in pietra ogni piano e lesene negli angoli
    for y in(6.2*i+5.9 for i in range(7)):
        pass
    for s in(-1,1):K.box('mattoni',*sorted((s*H,s*(H-.10))),0,YB-.5,-H,-H+.10)
    K.box('pietra',-H,H if k!=2 else -1.25,0,.32,-H,-H+.07)
    if k==2:K.box('pietra',1.25,H,0,.32,-H,-H+.07)
for k in range(4):K.at(rot(k),lambda k=k:parete(k))
# porta (lato 2 = +z): cornice di pietra, battenti, insegna USCITA
def porta():
    o=arcp(0,0,2.15,1.2,18);c=arcp(0,0,2.15,.95,18)
    a=[(1.2,0)]+o[2:]+[(-1.2,0)];b=[(.95,0)]+c[2:]+[(-.95,0)]
    K.grid('pietra',[[(u,v,-H+.12) for u,v in a],[(u,v,-H+.12) for u,v in b]]);K.grid('pietra',[[(u,v,-H) for u,v in a],[(u,v,-H+.12) for u,v in a]]);K.grid('pietra',[[(u,v,-H+.12) for u,v in b],[(u,v,-H-.7) for u,v in b]])
    K.poly('legno',c,fr=lambda u,v:(u,v,-H-.6),uv=lambda u,v:(u/1.2,-v/1.6),to=(0,1,0))
    for s in(-1,1):
        for y in(.25,1.2,2.05):K.box('legno',*sorted((s*.12,s*.82)),y,y+.75 if y<2 else y+.45,-H-.6,-H-.55)
        K.box('ottone',*sorted((s*.05,s*.09)),1.0,1.3,-H-.55,-H-.48)
    K.box('scuro',-.012,.012,0,3.1,-H-.6,-H-.54)
    K.quad('uscita',(-.42,2.72+.62,-H+.14),(.42,2.72+.62,-H+.14),(.42,3.02+.62,-H+.14),(-.42,3.02+.62,-H+.14),to=(0,3,0));K.box('scuro',-.45,.45,3.31,3.67,-H,-H+.13)
K.at(rot(2),porta)
K.poly('pavim',[(-H,-H),(H,-H),(H,H+.75),(-H,H+.75)],fr=lambda u,v:(u,0,v),uv=lambda u,v:(u/2.4,v/2.4),size=.7,to=(0,9,0))
# ---------- scala: cosciali, gradini in lamiera forata, pianerottoli, ringhiera con pannelli forati ----------
def rampa(f):
    y0=f*RI;a,b=-H+.05,-I
    for i in range(NG-1):
        u=-I+i*TR;y=y0+(i+1)*AL;K.box('lamiera',u,u+TR+.02,y-.035,y,a+.05,b-.04,size=2)
    for z in(a,b-.04):   # cosciali
        p=[(-I-.05,y0-.22),(I+.02,y0+RI-.24),(I+.02,y0+RI+.02),(-I-.05,y0+.06+.0)]
        for zz,fl in((z,1),(z+.045,0)):K.poly('acciaio',p,fr=lambda u,v:(u,v,zz),to=(0,y0,-99 if fl else 99),size=2.5)
        for q,r in((p[2],p[3]),(p[0],p[1])):K.quad('acciaio',(q[0],q[1],z),(r[0],r[1],z),(r[0],r[1],z+.045),(q[0],q[1],z+.045),size=2.5)
    # ringhiera interna: montanti, pannelli, corrimano
    z=b+.0;sl=RI/(2*I);yy=lambda u:y0+(u+I)*sl
    if f<NF-1 or 1:
        n=5
        for i in range(n+1):
            u=-I+.03+(2*I-.06)*i/n;K.box('acciaio',u-.022,u+.022,yy(u)-.05,yy(u)+1.02,z-.02,z+.02)
            if i<n:
                w=u+(2*I-.06)/n;K.quad('forato',(u+.05,yy(u+.05)+.14,z),(w-.05,yy(w-.05)+.14,z),(w-.05,yy(w-.05)+.9,z),(u+.05,yy(u+.05)+.9,z),uv=((0,2),(3,2),(3,0),(0,0)))
                for d in(.12,.92):K.tube('acciaio',[(u,yy(u)+d,z),(w,yy(w)+d,z)],.013,4)
        K.tube('inox',[(-I,yy(-I)+1.05,z),(I,yy(I)+1.05,z)],.028,7)
    # corrimano al muro
    K.tube('inox',[(-I+.1,yy(-I+.1)+.95,a+.07),(I-.1,yy(I-.1)+.95,a+.07)],.022,6)
    for u in(-2.4,0 if f<0 else -.8,.8,2.4):K.box('acciaio',u-.015,u+.015,yy(u)+.9,yy(u)+.93,a-.05,a+.07)
def pianer(f):   # pianerottolo d'arrivo della rampa f (angolo +x,-z)
    y=(f+1)*RI
    K.box('lamiera',I,H-.05,y-.04,y,-H+.05,-I,size=1.4)
    for z in(-H+.05,-I-.06):K.box('acciaio',I-.03,H-.05,y-.24,y-.04,z,z+.06)
    for x in(I,I+.62,H-.11):K.box('acciaio',x,x+.06,y-.2,y-.04,-H+.05,-I)
    # montante d'angolo
    K.box('acciaio',I-.03,I+.03,y-.24,y+1.08,-I-.03,-I+.03);LAMP.append(tuple((rot(f%4)@A((H-.28,y+2.15,-H+.28,1)))[:3]))
    K.at(T3(H-.1,y+2.15,-H+.1,ry=-math.pi/4),lambda:(K.box('scuro',-.10,.10,-.16,.16,-.06,.03),K.box('lampada',-.075,.075,-.13,.13,.03,.08)))
for f in range(NF):
    K.at(rot(f%4),lambda:rampa(f))
    if f<NF-1:K.at(rot(f%4),lambda:pianer(f))
# ---------- castello dell'ascensore ----------
for sx in(-1,1):
    for sz in(-1,1):K.box('bronzo',*sorted((sx*E,sx*(E-.10))),0,YB+4.4,*sorted((sz*E,sz*(E-.10))),size=4)
for j in range(1,NF):
    y=j*RI
    if abs(y-YB)<1:continue
    for s in(-1,1):K.box('bronzo',-E,E,y-.09,y+.05,*sorted((s*E,s*(E-.08))));K.box('bronzo',*sorted((s*E,s*(E-.08))),y-.09,y+.05,-E,E)
for k in range(4):
    K.at(rot(k),lambda:[K.quad('vetro',(-E+.1,j*RI+(4.4 if j==0 else .05),-E+.03),(E-.1,j*RI+(4.4 if j==0 else .05),-E+.03),(E-.1,min((j+1)*RI-.09,YB-.5) if j else 6.2,-E+.03),(-E+.1,min((j+1)*RI-.09,YB-.5) if j else 6.2,-E+.03)) for j in list([0])+list(range(2,NF))])
for s in(-1,1):K.box('acciaio',*sorted((s*(E-.12),s*(E-.18))),0,YB+4.2,-.05,.05,size=5)   # guide
def cabina(y,cima):   # gabbia di bronzo e vetro scuro come nella foto, basamenti in pietra ai lati della porta
    P='bronzo';ly=y+4.4
    for k in range(4):
        def lato():
            z=-E-.02;fr=k==2
            K.box(P,-E-.04,E+.04,y+2.32,y+2.74,z-.03,z+.05);K.box(P,-E-.04,E+.04,ly-.16,ly,z-.03,z+.05)
            for x in(-E-.04,E-.10):K.box(P,x,x+.14,y,ly,z-.03,z+.05)
            for x in(-.42,.5):K.box(P,x-.03,x+.03,y+2.74,ly-.16,z-.01,z+.04)
            K.quad('scurov',(-E,y+2.74,z+.02),(E,y+2.74,z+.02),(E,ly-.16,z+.02),(-E,ly-.16,z+.02))
            if fr:
                for s in(-1,1):K.box(P,*sorted((s*.5,s*.66)),y,y+2.32,z-.05,z+.06)
                for s in(-1,1):K.quad('scurov',*[(s*x,y+v,z+.02) for x,v in((.66,1.0),(E,1.0),(E,2.32),(.66,2.32))]);basam(*sorted((s*.68,s*(E+.12))),y,z)
                K.box('rosso',-.2,.2,y+2.42,y+2.62,z-.045,z);K.quad('frecce',(-.18,y+2.43,z-.05),(.18,y+2.43,z-.05),(.18,y+2.61,z-.05),(-.18,y+2.61,z-.05))
                K.box('rosso',-.63,-.53,y+1.05,y+1.42,z-.07,z-.04)
                for v in(1.12,1.2):K.box('inox',-.595,-.565,y+v,y+v+.03,z-.085,z-.07)
                K.box('inox',-.5,.5,y-.01,y+.015,z-.05,z+.12)
            else:
                K.box(P,-E,E,y,y+.12,z-.03,z+.05);K.box(P,-E,E,y+.98,y+1.06,z-.03,z+.05);K.box(P,-.04,.04,y,y+2.32,z-.03,z+.05);K.quad('bronzo',(-E,y,z),(E,y,z),(E,y+1.,z),(-E,y+1.,z));K.quad('scurov',(-E,y+1.0,z+.02),(E,y+1.0,z+.02),(E,y+2.32,z+.02),(-E,y+2.32,z+.02))
        K.at(rot(k),lato)
    K.box(P,-E-.05,E+.05,ly,ly+.06,-E-.05,E+.05) if cima else None
def basam(x0,x1,y,z):   # basamento di pietra d'Istria modanato davanti al vetro
    def b(o,a,c):K.box('pietra',x0-o,x1+o,y+a,y+c,z-.20-o,z+.02)
    b(.05,0,.10);b(.025,.10,.16);b(0,.16,.80);b(.03,.80,.86);b(.07,.86,.96);b(.045,.96,1.02)
cabina(0,0);cabina(YB,1)
# ---------- cella campanaria ----------
L=5.25;O=6.;Y=YB;SW=9.8/4
op=sbox(-H,-I,-I,I);fl=sbox(-L-.1,-L-.1,L+.1,L+.1).difference(op).difference(sbox(-E+.1,-E+.1,E-.1,E-.1))
def quadri():
    pass
e=list(fl.exterior.coords)[:-1];K.poly('scacchi',e if fl.exterior.is_ccw else e[::-1],[list(r.coords)[:-1] for r in fl.interiors],fr=lambda u,v:(u,Y,v),uv=lambda u,v:((u+v)/1.7,(u-v)/1.7),cell=.5,size=.2,to=(0,99,0))
K.poly('cemento',[(-H,-H),(H,-H),(H,H),(-H,H)],[[(-H,-I),(-I,-I),(-I,I),(-H,I)],[(-E,-E),(E,-E),(E,E),(-E,E)]],fr=lambda u,v:(u,Y-.5,v),size=1.2,to=(0,0,0))
for a,b in(((-I,-I),(-I,I)),((-H,I),(-I,I)),((-H,-I),(-I,-I)),((-H,-I),(-H,I))):K.quad('pietra',(a[0],Y-.5,a[1]),(b[0],Y-.5,b[1]),(b[0],Y,b[1]),(a[0],Y,a[1]),size=1.,to=(-3.65,Y-.3,0))
K.sweep('pietra',[(-H,-I),(-I,-I)] ,[(0,Y-.02),(.0,Y+.012),(.12,Y+.012)]) if 0 else None
def lato(k):
    z=-L
    # parapetto con la cimasa
    K.box('pietra',-L,L,Y,Y+.14,-O,z+.05);K.box('pietra',-L,L,Y+.14,Y+.54,-O,z);K.box('pietra',-L,L,Y+.54,Y+.61,-O,z+.06);K.box('pietra',-L,L,Y+.61,Y+.70,-O,z+.10)
    # pilastro d'angolo
    K.box('marmo',4.9,O,Y,Y+6.9,-O,-4.9,size=1.);K.box('pietra',4.8,O,Y,Y+1.14,-O,-4.8);K.box('pietra',4.74,O,Y+1.0,Y+1.14,-O,-4.74);K.box('pietra',4.82,O,Y+4.5,Y+4.75,-O,-4.82)
    # tre coppie di colonne sui basamenti
    for c in(-SW,0,SW):
        for o,a,b in((.52,0,.12),(.49,.12,.18),(.45,.18,.68),(.49,.68,.74),(.55,.74,.86)):K.box('pietra',c-o,c+o,Y+a,Y+b,-O,-5.2+o,size=.8)
        for zc in(-5.12,-5.76):
            y=Y+.86;K.box('pietra',c-.27,c+.27,y,y+.09,zc-.27,zc+.27)
            K.lathe('marmo',c,zc,[(.26,y+.09),(.275,y+.13),(.26,y+.17),(.225,y+.19),(.225,y+.22),(.25,y+.25),(.235,y+.28),(.205,y+.31),(.21,y+1.4),(.18,y+3.3),(.205,y+3.33),(.205,y+3.36),(.185,y+3.38)],16);y+=.3
            K.lathe('pietra',c,zc,[(.18,y+3.07),(.19,y+3.16),(.25,y+3.27),(.27,y+3.29)],16);K.box('pietra',c-.29,c+.29,y+3.29,y+3.38,zc-.29,zc+.29)
        K.box('pietra',c-.30,c+.30,Y+4.54,Y+4.75,-O,-4.84);K.box('pietra',c-.34,c+.34,Y+4.68,Y+4.75,-O,-4.8)
    W=sbox(-L,Y+4.75,L,Y+6.9)
    r=SW/2-.28;cs=[(i-1.5)*SW for i in range(4)]
    for c in cs:W=W.difference(Polygon([(c-r,Y+4.6),(c+r,Y+4.6)]+[(c+r*math.cos(t),Y+4.75+r*math.sin(t)) for t in np.linspace(0,math.pi,21)]))
    for p in getattr(W,'geoms',[W]):
        e=list(p.exterior.coords)[:-1];e=e if p.exterior.is_ccw else e[::-1]
        for zz,t in((-4.86,99),(-O,-99)):K.poly('mattoni' if t>0 else 'pietra',e,fr=lambda u,v:(u,v,zz),uv=lambda u,v:(u/2,-v/2),cell=.7,size=.8,to=(0,Y,t))
    for c in cs:
        q=[(c+r*math.cos(t),Y+4.75+r*math.sin(t)) for t in np.linspace(0,math.pi,21)];K.grid('pietra',[[(u,v,-4.80) for u,v in q],[(u,v,-O) for u,v in q]],size=.8)
        q2=[(c+(r+.2)*math.cos(t),Y+4.75+(r+.2)*math.sin(t)) for t in np.linspace(0,math.pi,21)];K.grid('pietra',[[(u,v,-4.80) for u,v in q2],[(u,v,-4.80) for u,v in q]]);K.grid('pietra',[[(u,v,-4.86) for u,v in q2],[(u,v,-4.80) for u,v in q2]])
        # rete a rombi col telaio di ferro, come nelle foto
        w=r+.03;y0=Y+.7;pp=[(c-w,y0),(c+w,y0)]+q
        K.poly('rete',pp,fr=lambda u,v:(u,v,-5.45),uv=lambda u,v:((u-c)/.52,-(v-y0)/.52));K.box('scuro',c-w,c+w,Y+3.1,Y+3.14,-5.47,-5.43);K.box('scuro',c-w,c+w,y0+.02,y0+.05,-5.47,-5.43)
        K.tube('scuro',[(c-w+.02,y0,-5.45),(c-w+.02,Y+4.75,-5.45)],.014,4);K.tube('scuro',[(c+w-.02,y0,-5.45),(c+w-.02,Y+4.75,-5.45)],.014,4)
    K.box('legnos',-L,L,Y+6.55,Y+6.9,-5.0,-4.62)
for k in range(4):K.at(rot(k),lambda:lato(k))
# soffitto di tavole e travi
K.poly('legnos',[(-O,-O),(O,-O),(O,O),(-O,O)],fr=lambda u,v:(u,Y+6.9,v),uv=lambda u,v:(u/1.6,v/1.6),size=1.4,to=(0,0,0))
for x in(-3.9,-2.1,2.1,3.9):K.box('legnos',x-.16,x+.16,Y+6.2,Y+6.62,-4.9,4.9,size=1.4)
for z in(-3.,3.):K.box('legnos',-4.9,4.9,Y+5.8,Y+6.2,z-.17,z+.17,size=1.4)
for x in np.arange(-4.4,4.5,.8):K.box('legnos',x-.06,x+.06,Y+6.66,Y+6.9,-4.9,4.9,size=2.4)
# cinque campane coi ceppi, le ruote e i batacchi
def campana(x,z,d,yb,ry=0):
    r=d/2;h=d*.86
    pr=[(r*.90,.02*h),(r,0),(r*.985,.05*h),(r*.86,.16*h),(r*.74,.30*h),(r*.655,.48*h),(r*.60,.68*h),(r*.565,.84*h),(r*.50,.92*h),(r*.36,.975*h),(.02,h)]
    # fasce in rilievo
    q=[]
    for a,b in zip(pr[:-1],pr[1:]):q.append(a)
    q.append(pr[-1])
    K.lathe('campana',x,z,[(a,yb+b) for a,b in q],36,crease=30)
    for v,rr in((.20,.83),(.23,.805),(.74,.592),(.86,.565)):K.lathe('campana',x,z,[(r*rr,yb+v*h-.012*d),(r*rr+.014*d,yb+v*h),(r*rr,yb+v*h+.012*d)],36)
    K.lathe('scuro',x,z,[(.02,yb+.93*h),(r*.50,yb+.88*h),(r*.55,yb+.6*h),(r*.70,yb+.28*h),(r*.90,yb+.02*h)],28)
    K.tube('scuro',[(x,yb+.9*h,z),(x,yb+.05*h,z)],.03*d,8);K.lathe('scuro',x,z,[(.01,yb-.10*h),(.07*d,yb-.05*h),(.085*d,yb+.03*h),(.05*d,yb+.12*h),(.01,yb+.14*h)],12)
    def ceppo():
        t=yb+h;K.box('legnos',-r*.95,r*.95,t+.10*d,t+.36*d,-.11*d,.11*d)
        for s in(-1,0,1):K.tube('scuro',[(s*.14*d-.03,t-.03,0),(s*.17*d,t+.10*d,.06*d),(s*.17*d,t+.36*d,.115*d)],.022*d,6);K.box('scuro',s*.17*d-.02,s*.17*d+.02,t+.08*d,t+.38*d,-.118*d,.118*d)
        # ruota
        R_=.62*d;cy=t+.20*d
        K.tube('scuro',[(r*.98,cy+R_*math.sin(a),R_*math.cos(a)) for a in np.linspace(0,2*math.pi,25)],.022,5)
        for a in np.arange(6)*math.pi/3:K.tube('scuro',[(r*.98,cy,0),(r*.98,cy+R_*math.sin(a),R_*math.cos(a))],.015,4)
        for s in(-1,1):K.tube('scuro',[(s*r*.95,cy,0),(s*(r+.18),cy,0)],.04,6);K.box('legnos',*sorted((s*(r+.12),s*(r+.30))),cy-.12,Y+6.6,-.10,.10)
    K.at(T3(x,0,z,ry=ry),ceppo)
CAMP=[(3.05,2.95,1.82,2.55,0),(-3.0,3.05,1.35,2.95,0),(3.05,-3.0,1.56,2.75,0),(-3.0,-3.0,1.20,3.05,0),(0,-3.05,1.02,3.2,math.pi/2)]
for x,z,d,y,ry in CAMP:campana(x,z,d,Y+y,ry)
# ringhiera di ferro battuto attorno al vano della scala
def ringh(a,b):
    L_=math.dist(a,b);M=T3(a[0],Y,a[1],ry=-math.atan2(b[1]-a[1],b[0]-a[0]))
    def f():
        for v,h in((.98,.045),(.74,.02),(.08,.02)):K.box('ferro',0,L_,v,v+h,-.02,.02)
        n=max(2,round(L_/.13))
        for i in range(n+1):
            u=L_*i/n;K.box('ferro',u-.008,u+.008,.08,.74,-.008,.008)
        m=max(1,round(L_/1.5))
        for i in range(m+1):u=L_*i/m;K.box('ferro',u-.022,u+.022,0,1.06,-.022,.022)
        c=max(2,round(L_/.36))
        for i in range(c):   # volute nella fascia alta
            u=L_*(i+.5)/c
            for s in(-1,1):K.tube('ferro',[(u+s*(.085+(.075-.012*t)*math.cos(t+2.2)),.87+(.075-.012*t)*math.sin(t+2.2),0) for t in np.linspace(0,5.4,13)],.008,4)
    K.at(M,f)
ringh((-I+.03,-I),(-I+.03,I+.03));ringh((-H-.03,I+.03),(-I+.03,I+.03));ringh((-H-.03,-I),(-H-.03,I+.03))
# banchetto delle cartoline a destra dell'ascensore, cestino
K.box('legnor',1.36,2.05,Y,Y+.95,-1.0,.55);K.box('legno',1.34,2.09,Y+.95,Y+1.0,-1.03,.58)
K.quad('cart',(2.05,Y+1.02,.5),(2.05,Y+1.02,-.95),(1.55,Y+1.38,-.95),(1.55,Y+1.38,.5),uv=((0,1),(3,1),(3,0),(0,0)),to=(9,Y+5,0));K.quad('cart',(1.40,Y+1.45,.5),(1.40,Y+1.45,-.95),(1.40,Y+2.2,-.95),(1.40,Y+2.2,.5),uv=((0,1),(2.,1),(2.,0),(0,0)),to=(9,Y+1.6,0))
K.lathe('ferro',4.3,-.0,[(.22,Y),(.24,Y+.7),(.25,Y+.72),(.2,Y+.72),(.19,Y+.1)],14)
# banco dei biglietti nell'atrio
K.box('legnor',2.75,4.25,0,1.02,1.6,2.15);K.box('legno',2.68,4.28,1.02,1.07,1.52,2.2);K.quad('biglietti',(2.85,.34,2.16),(4.15,.34,2.16),(4.15,.8,2.16),(2.85,.8,2.16),to=(3.5,.5,9))
# ---------- cabina che si muove e porte di piano ----------
C=Kit(TILE);K0=K;w=.98
for a,b in(((-w,-w),(w,-w)),((-w,-w),(-w,w)),((w,-w),(w,w))):C.quad('inoxb',(a[0],.02,a[1]),(b[0],.02,b[1]),(b[0],.9,b[1]),(a[0],.9,a[1]),size=1.,to=(0,1,0));C.quad('vetro',(a[0],.9,a[1]),(b[0],.9,b[1]),(b[0],2.3,b[1]),(a[0],2.3,a[1]),to=(0,1,0));C.tube('inox',[(a[0],.9,a[1]),(b[0],.9,b[1])],.025,5);C.tube('inox',[(a[0],0,a[1]),(a[0],2.3,a[1])],.025,5);C.tube('inox',[(b[0],0,b[1]),(b[0],2.3,b[1])],.025,5)
for s in(-1,1):C.quad('inoxb',(s*w,.02,w),(s*.5,.02,w),(s*.5,2.3,w),(s*w,2.3,w),to=(0,1,0));C.quad('inoxb',(s*w,.02,w+.01),(s*.5,.02,w+.01),(s*.5,2.3,w+.01),(s*w,2.3,w+.01),to=(0,1,9))
C.quad('pavas',(-w,.02,w),(w,.02,w),(w,.02,-w),(-w,.02,-w),to=(0,9,0));C.quad('inoxb',(-w,2.3,w),(w,2.3,w),(w,2.3,-w),(-w,2.3,-w),to=(0,0,0));C.quad('lampada',(-.5,2.29,.5),(.5,2.29,.5),(.5,2.29,-.5),(-.5,2.29,-.5),to=(0,0,0))
C.box('bronzo',-w-.03,w+.03,2.31,2.5,-w-.03,w+.03);C.box('bronzo',-w-.03,w+.03,-.14,.0,-w-.03,w+.03);C.tube('inox',[(-w+.1,.95,-w+.06),(w-.1,.95,-w+.06)],.02,6);C.box('rosso',w-.03,w-.0,1.05,1.45,.45,.6)
D=Kit(TILE)
for s in(-1,1):D.quad('inoxb',(s*.005,.02,E-.06),(s*.5,.02,E-.06),(s*.5,2.32,E-.06),(s*.005,2.32,E-.06),to=(0,1,9))
D.box('scuro',-.006,.006,.02,2.32,E-.07,E-.055)
# ============ luce ============
def esc(R):return R
ALB={'mattoni':(.55,.33,.24),'luce':(1,1,1)}
def sfera(n):
    r=np.sqrt((np.arange(n)+.5)/n);p=np.arange(n)*2.39996;return np.c_[r*np.cos(p),r*np.sin(p),np.sqrt(1-r*r)]
TRASP=('rete','vetro','scurov','forato')
def bake(RR,offs,n=48):
    V=[];F=[];o=0
    for R in(RR[0],):
        for m,d in R.items():
            if m in TRASP or m=='luce':continue
            V.append(d['V']);F.append(d['F']+o);o+=len(d['V'])
    V=np.concatenate(V);F=np.concatenate(F);ray=trimesh.Trimesh(V,F,process=False).ray;print('raggi',type(ray).__module__);Lh=sfera(n)
    P=[(A(p),A((1.,.80,.55))*1.05,5.5) for p in LAMP]+[(A(p),A((.86,.95,1.1))*1.5,5.) for p in WIN]+[(A((0,3.9,3.2)),A((1.,.84,.62))*2.2,7.),(A((3.2,3.4,-2.5)),A((1.,.84,.62))*1.6,7.),(A((-3.3,2.6,1.5)),A((1.,.84,.62))*1.2,6.)]
    sun=A((.42,.50,.76));sun/=np.linalg.norm(sun)
    for R,dy in zip(RR,offs):
        for m,d in R.items():
            v=d['V']+A((0,dy,0));N=d['N'];t=np.where(np.abs(N[:,1:2])<.9,[[0,1,0]],[[1,0,0]]);T=np.cross(t,N);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;Bt=np.cross(N,T);E_=np.zeros((len(N),3));org0=v+N*.03
            for a in range(0,len(N),20000):
                s=slice(a,a+20000);dd=(Lh[None,:,0:1]*T[s][:,None]+Lh[None,:,1:2]*Bt[s][:,None]+Lh[None,:,2:3]*N[s][:,None]).reshape(-1,3);og=np.repeat(org0[s][:,None],n,1).reshape(-1,3)
                loc,ir,_=ray.intersects_location(og,dd,multiple_hits=False);w=np.ones(len(og));dist=np.linalg.norm(loc-og[ir],axis=1);hi=np.zeros(len(og),bool);hi[ir]=1;w[ir]=np.clip(dist/6,0,1)**.8
                sky=(~hi)&(og[:,1]>YB-.2);amb=np.where(og[:,1]>YB-.3,.30,.17)
                c=np.where(sky[:,None],A((.92,1.0,1.12))*(1.05+.35*np.clip(dd[:,1:2],-.3,1)),(w*amb)[:,None]*A((1.,.93,.84)));E_[s]=c.reshape(-1,n,3).mean(1)
            def vis(i,dv,ds):
                loc,ir,_=ray.intersects_location(org0[i],dv,multiple_hits=False);ok=np.ones(len(i),bool);ok[ir]=np.linalg.norm(loc-org0[i][ir],axis=1)>ds[ir]-.12 if len(ds) else 0;return ok
            i=np.flatnonzero((v[:,1]>YB-.6)&(N@sun>.02))
            if len(i):ok=vis(i,np.tile(sun,(len(i),1)),np.full(len(i),1e9));loc=0;E_[i[ok]]+=((N[i[ok]]@sun)[:,None])*A((2.1,1.85,1.45))
            for p,col,rad in P:
                q=p-v;ds=np.linalg.norm(q,axis=1);q/=ds[:,None]+1e-9;c=(N*q).sum(1);i=np.flatnonzero((ds<rad)&(c>0))
                if not len(i):continue
                ok=vis(i,q[i],ds[i]);i=i[ok];E_[i]+=(c[i]/(ds[i]**2+.5)*(1-(ds[i]/rad)**2)**2)[:,None]*col
            d['E']=E_
def alfa(a,q=86):
    f=io.BytesIO();Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA').save(f,'WEBP',quality=q);return f.getvalue()
def tx():
    N=256;o={}
    o['mattoni']=tex.webp(cv2.resize(tex.mattoni(512),(512,512)),80);o['pietra']=tex.webp(tex.marble(512,512,41,(240,236,226),(198,190,176),.35,3),80);o['marmo']=tex.webp(tex.marble(256,256,51,(236,232,223),(176,172,168),.4,3),78)
    o['legno']=tex.webp(tex.wood(256),80);o['cemento']=tex.webp(tex.marble(256,256,9,(150,146,138),(110,106,98),.5,5),76)
    # pavimento a scacchi: rosso di Verona e biancone, lucido e consumato
    n=512;a=np.zeros((n,n,3),np.float32);r=tex.marble(n,n,5,(178,84,62),(214,140,112),.75,7);w=tex.marble(n,n,6,(232,220,194),(200,180,148),.6,6);Y_,X_=np.mgrid[0:n,0:n];q=((X_//128)+(Y_//128))%2
    a=np.where(q[...,None]==0,r,w);R=np.random.RandomState(3)
    for i in range(4):
        for j in range(4):a[i*128:(i+1)*128,j*128:(j+1)*128]*=R.uniform(.88,1.08)
    g=((X_%128<2)|(Y_%128<2));a[g]*=.55;o['scacchi']=tex.webp(a*(.9+.16*tex.noise(n,n,5,8,5))[...,None],84)
    a=tex.marble(n,n,12,(176,168,154),(140,132,120),.5,5)
    for i in range(4):
        off=(i%2)*128
        for j in range(2):a[i*128:(i+1)*128,:][:, [(off+j*256+k)%n for k in range(256)]]*=1
        a[i*128:i*128+3]*=.55
        for j in range(2):a[i*128:(i+1)*128,(off+j*256)%n:(off+j*256)%n+3]*=.55
    o['pavim']=tex.webp(a,80)
    # lamiera forata: piena sui gradini, trasparente sui pannelli
    m=np.zeros((N,N),np.float32)
    def f(c):
        for i in range(17):
            for j in range(17):c.arc(j*16+(8 if i%2 else 0),i*16,4.6,0,7);c.fill()
    m=tex.cv(N,N,f)
    b=np.ones((N,N,3),np.float32)*(150,140,128)*(.9+.2*tex.noise(N,N,6,4,4))[...,None];o['lamiera']=tex.webp(tex.mix(b,np.ones_like(b)*(34,31,30),m),82);o['forato']=alfa(np.dstack([b*1.05,255*(1-m*.94)]))
    # rete a rombi
    y,x=np.mgrid[0:N,0:N].astype(np.float32)/N*2;d=np.minimum(np.abs((x+y)%1-.5),np.abs((x-y)%1-.5));k=np.clip((.028-d)/.012,0,1);o['rete']=alfa(np.dstack([np.ones((N,N,3))*(58,58,58),255*k]))
    c=np.zeros((N,N,3),np.float32)+(38,32,28);R=np.random.RandomState(8)
    for i in range(4):
        for j in range(4):
            y0,x0=i*64+3,j*64+4;P_=np.zeros((58,56,3),np.float32);sk=A((R.randint(90,150),R.randint(150,190),R.randint(200,240)));h=R.randint(22,36);P_[:h]=sk;P_[h:]=(R.randint(40,110),R.randint(110,150),R.randint(140,180))
            for t in range(5):
                u=R.randint(0,44);P_[h-R.randint(5,20):h+3,u:u+R.randint(5,14)]=(R.randint(170,240),R.randint(110,190),R.randint(80,150))
            P_[:2]=P_[-2:]=P_[:,:2]=P_[:,-2:]=250;c[y0:y0+58,x0:x0+56]=P_
    o['cart']=tex.webp(c,84)
    def scr(t,W,H_,fg,bg,s=.6):
        from PIL import ImageDraw,ImageFont
        im=Image.new('RGB',(W,H_),bg);d=ImageDraw.Draw(im);d.text((W/2,H_/2),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',int(H_*s)),fill=fg,anchor='mm');return np.asarray(im,np.float32)
    o['uscita']=tex.webp(scr('USCITA',256,90,(255,255,255),(16,120,60)),88);o['biglietti']=tex.webp(scr('CAMPANILE',384,128,(240,214,150),(66,24,16),.38),88)
    fr=np.zeros((128,256,3),np.float32)+(150,34,20)
    for cx,s in((88,1),(168,-1)):cv2.fillPoly(fr,[np.array([(cx-20,64-s*26),(cx+20,64-s*26),(cx,64+s*30)],np.int32)],(250,246,236))
    o['frecce']=tex.webp(fr,86);return o
if __name__=='__main__':
    RB=finish(K,1.6,dict(luce=9));RC=finish(C,.8);RDo=finish(D,.8);print({m:len(d['F']) for m,d in RB.items()},sum(len(d['F']) for d in RB.values()))
    for R in(RC,):pass
    bake([RB],[0])
    for R in(RC,RDo):
        for m,d in R.items():d['E']=np.full((len(d['V']),3),.75)*(1-.25*np.clip(d['N'][:,1:2]*-1,0,1))*(.8+.2*np.clip(d['V'][:,1:2]/2,0,1))
    T_=tx();im=list(T_)
    col=dict(acciaio=(.30,.27,.245),inox=(.62,.62,.62),inoxb=(.36,.355,.34),bronzo=(.125,.078,.055),scuro=(.018,.017,.017),ferro=(.022,.022,.023),luce=(.93,.97,1.),lampada=(1,.93,.78),campana=(.115,.135,.105),rosso=(.36,.035,.02),ottone=(.65,.42,.12),pavas=(.05,.05,.052),vetro=(.35,.42,.43),scurov=(.028,.045,.042),legnor=(.16,.040,.022))
    AL=dict(legnos='legno');U=dict(KHR_materials_unlit={});ms=list(dict.fromkeys(list(RB)+list(RC)+list(RDo)));mats=[]
    for m in ms:
        t=AL.get(m,m);op=dict(extensions=U,doubleSided=True)
        if m in('rete','forato'):op['alphaMode']='BLEND'
        if m in('vetro','scurov'):op['alphaMode']='BLEND'
        mats.append((m,im.index(t) if t in T_ else None,(.42,.36,.33) if m=='legnos' else col.get(m,(1,1,1)),op))
    def prs(R):
        o=[]
        for m,d in R.items():
            e=np.ones_like(d['E']) if m in('luce','lampada','uscita','frecce') else 1-np.exp(-1.75*d['E'])
            e=np.clip(e,.012,1)
            # sRGB nelle texture: i vertici sono lineari
            if m in('vetro','scurov'):e=np.full_like(e,.8)
            if m=='pietra':y=d['V'][:,1:2];e=e*np.where(y<YB-.6,.80,.97)
            if m=='mattoni':y=d['V'][:,1:2];e=e*np.where(y>YB,.75,A((.86,.90,.92)))
            o.append((ms.index(m),d['V'],None,d['U'] if ms and mats[ms.index(m)][1] is not None else None,(e*65535).astype(np.uint16),d['F']))
        return o
    glb('campanile.glb',[('base',prs(RB)),('cab',prs(RC)),('porta',prs(RDo))],mats,[T_[k] for k in im]);print(os.path.getsize('campanile.glb')/1e6,'MB')
