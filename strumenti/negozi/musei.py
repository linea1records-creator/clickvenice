# Panificio e pasticceria (7,2 x 7 m) e museo (11 x 14 m, un'aula sola con tre collezioni: nodi `pittura`, `navale`, `vetro`; `porta` = cordone che si toglie col biglietto). Nomi generici, quadri disegnati qui (non copie), modelli semplificati.
# Solidi uguali in `NEG.panificio` / `NEG.museo`, posti delle opere uguali in `MUS.z` di gtvenice.js. Uso: python3 musei.py [--svelto]
_a=open('alberghi.py').read();exec(_a.rsplit("\nif __name__=='__main__':",1)[0])
import textwrap
# ================= PANIFICIO
W,D,C=3.6,7.,3.;K,w=stanza(W,D,C,'muro','travi',1.75);PF=K;porta_(K,'legno',.56,1.75,W)
q=np.random.RandomState(3);cil_=cil
def pagn(x,y,z,s=1,a=0):   # pagnotta col taglio
    palla('panec',(x,y+.05*s,z),.095*s,(1.15,.62,1),a);[K.box('biscotto',x-.05*s,x+.05*s,y+.103*s,y+.11*s,z+d*s-.006,z+d*s+.006) for d in(-.03,.0,.03)]
def filone(x,y,z,l=.5,a=0):
    c,s=math.cos(a),math.sin(a);K.tube('panec',[(x+c*l*t,y+.04,z+s*l*t) for t in(-.5,-.42,0,.42,.5)],.04,8);[K.tube('biscotto',[(x+c*(l*t-.03)-s*.02,y+.078,z+s*(l*t-.03)+c*.02),(x+c*(l*t+.03)+s*.02,y+.078,z+s*(l*t+.03)-c*.02)],.006,4) for t in(-.28,-.1,.1,.28)]
def panin(x,y,z,s=1):palla('panec',(x,y+.03*s,z),.05*s,(1.2,.7,1),q.uniform(0,3))
def cesta(x0,x1,y,z0,z1,inc=0):
    for a,b,c,d in((x0,x1,z0,z0+.02),(x0,x1,z1-.02,z1),(x0,x0+.02,z0,z1),(x1-.02,x1,z0,z1)):K.box('biscotto',a,b,y,y+.055,c,d,size=.3)
    K.box('legnoc',x0,x1,y,y+.02,z0,z1,size=.4)
# scaffale a sinistra guardando (x+), ceste di pane
s=1;K.box('legno',W-.62,W-.03,0,.5,.8,4.9,size=.4);K.box('legno',W-.06,W-.03,.5,2.5,.8,4.9,size=.5);K.box('legno',W-.5,W-.03,2.5,2.66,.78,4.92,size=.4);K.box('luce',W-.46,W-.43,2.485,2.5,.85,4.85)
for z in(.8,2.17,3.53,4.9):K.box('legno',W-.5,W-.03,.5,2.5,z-.02,z+.02,size=.4)
for j,y in enumerate((.5,1.02,1.5,1.98)):
    if j:K.box('legnoc',W-.52,W-.03,y-.03,y,.8,4.9,size=.4)
    for c in range(3):
        z0=.86+c*1.365;cesta(W-.5,W-.08,y,z0,z0+1.25);k=(j+c)%4
        for i in range(5):
            z=z0+.14+i*.24
            if k==0:pagn(W-.36+.03*(i%2),y+.05,z,1.05,i);pagn(W-.2,y+.05,z+.05,.9,i+1) if i<4 else None
            elif k==1:filone(W-.29,y+.06+.03*(i%2),z,.36,.12*(i-2));filone(W-.29,y+.12,z+.09,.34,-.1) if i<4 else None
            elif k==2:[panin(W-.4+a*.1,y+.05+.03*((a+i)%2),z+b*.1,1) for a in range(3) for b in range(2)]
            else:[K.lathe('biscotto',W-.38+a*.17,z,[(.03,y+.06),(.065,y+.06),(.07,y+.085),(.065,y+.11),(.03,y+.11),(.025,y+.085)],12) for a in range(2)]
fac(K,'insforno','x-',W-.505,.9,4.8,2.51,2.65)
# vetrina dei dolci dall'altra parte (x-)
xa,xb=-W+.06,-W+1.05;K.box('bianco',xa,xb,0,.78,.95,4.75,size=.4);K.box('rosa',xb,xb+.01,.1,.7,1.05,4.65);K.box('marmoc',xa,xb+.03,.78,.83,.92,4.78,size=.4);K.box('vetroc',xa,xb,1.3,1.315,.95,4.75);K.box('luce',xb-.12,xb-.08,1.285,1.298,1.,4.7)
for z in(.96,2.22,3.48,4.74):[K.box('ottone',x-.01,x+.01,.83,1.3,z-.01,z+.01) for x in(xa+.02,xb-.02)]
def torta(x,y,z,k,r=.15):
    c=('fragol','ciocg','fior','pistc','limong')[k];K.lathe('bianco',x,z,[(0,y),(r*1.25,y),(r*1.25,y+.01),(0,y+.012)],20);K.lathe(c,x,z,[(0,y+.012),(r,y+.012),(r,y+.1),(r*.96,y+.11),(0,y+.11)],22);[palla(('rosso','fior','rosso','ciocg','giallo')[k],(x+r*.75*math.cos(a),y+.125,z+r*.75*math.sin(a)),.017) for a in np.arange(8)*.785]
for i in range(9):
    z=1.2+i*.41;torta(xa+.3,.83,z,i%5,.14)
    for a in range(2):
        for b in range(2):
            x,zz=xb-.32+a*.17,z-.09+b*.17;k=(i+a)%4
            if k==0:palla('frittoc',(x,.87,zz),.045,(1,.85,1));palla('bianco',(x,.895,zz),.03,(1,.5,1))
            elif k==1:K.lathe('ciocg',x,zz,[(0,.83),(.03,.83),(.042,.875),(0,.875)],12);palla('fior',(x,.89,zz),.034,(1,.8,1))
            elif k==2:K.tube('biscotto',[(x+.045*math.cos(t),.85,zz+.045*math.sin(t)) for t in np.linspace(0,6.283,13)],.016,6)
            else:palla('giallo',(x,.85,zz),.045,(1.2,.42,.8),.5)
# banco, cassa, dietro il forno e altri pani
K.box('legno',-2.6,2.6,0,.95,5.35,5.9,size=.4);K.box('marmoc',-2.66,2.66,.95,1.0,5.28,5.96,size=.4);K.box('nero',1.5,1.9,1.0,1.1,5.5,5.8);K.box('nero',1.54,1.86,1.1,1.38,5.75,5.78);fac(K,'schermo','z+',5.785,1.56,1.84,1.12,1.36);torta(-.2,1.1,5.6,1,.17);K.lathe('bianco',-.2,5.6,[(0,1.0),(.08,1.0),(.02,1.02),(.02,1.09),(.2,1.1)],18)
cesta(-1.7,-.9,1.0,5.42,5.8);[panin(-1.58+i*.14,1.05+.04*((i+j)%2),5.52+j*.13,1.1) for i in range(5) for j in range(2)]
K.box('mattc',-3.4,-1.1,0,2.2,6.45,6.96,size=.4);K.box('nero',-2.75,-1.75,1.0,1.55,6.44,6.45);K.poly('nero',[(-2.75,1.55)]+[(-2.25+.5*math.cos(t),1.55+.25*math.sin(t)) for t in np.linspace(math.pi,0,11)],fr=lambda u,v:(u,v,6.44),to=(-2.2,1.5,-9));K.box('fuoco',-2.65,-1.85,1.02,1.1,6.43,6.44);[palla('fuoco',(-2.55+i*.15,1.14+.04*(i%2),6.44),.06,(1,1.5,.2)) for i in range(5)];K.box('perl',-3.45,-1.05,2.2,2.3,6.38,6.97,size=.4)
K.box('legno',-.6,3.4,1.2,1.24,6.6,6.96,size=.4);K.box('legno',-.6,3.4,1.72,1.76,6.6,6.96,size=.4);[pagn(-.35+i*.3,1.24,6.78,1.15,i) for i in range(13)];[filone(-.3+i*.46,1.76,6.78,.4) for i in range(8)];fac(K,'inspane','z-',D-.03,-.4,3.2,2.05,2.6)
LPF=[(s*1.8,2.4,z) for s in(-1,1) for z in(1.6,3.9)]+[(0,2.4,2.8),(0,2.4,5.2),(1.5,2.2,6.2),(-2.2,1.2,6.2)]
for x,_,z in LPF[:6]:lampada(K,x,z,C,2.35,'legno')
# ================= MUSEO: aula comune
W,D,C=5.5,14.,4.2;K,w=base(W,D,C,'muro','sofb');MB=K;HX1=2.2;MZ=(5.9,8.6,11.3)
w((-W,0),(-W,D));w((W,0),(W,D));w((-W,D),(W,D));w((-W,0),(-HX1,0));w((HX1,0),(W,0));w((-HX1,0),(HX1,0),2.4,C)
for a0,a1 in((-HX1,-.56),(.56,HX1)):w((a0,0),(a1,0),0,.8)
porta_(K,'nero',.56,HX1,W)
for x0,x1,z0,z1 in((-W,-W+.04,0,D),(W-.04,W,0,D),(-W,W,D-.04,D)):K.box('marmoc',x0,x1,0,.22,z0,z1,size=.5);K.box('oro',x0,x1,C-.12,C-.04,z0,z1,size=.6)
K.box('luce',-1.1,1.1,C-.02,C-.01,5.2,12.6)   # lucernario
for x in np.linspace(-1.1,1.1,4):K.box('bianco',x-.03,x+.03,C-.06,C-.01,5.2,12.6)
for z in np.linspace(5.2,12.6,8):K.box('bianco',-1.1,1.1,C-.06,C-.01,z-.03,z+.03)
K.box('legno',1.9,4.6,0,1.02,2.0,2.6,size=.35);K.box('marmoc',1.84,4.66,1.02,1.07,1.92,2.66,size=.4);fac(K,'insbig','z-',1.995,2.3,4.2,.3,.75);K.box('nero',3.7,4.1,1.07,1.1,2.2,2.45);K.box('nero',3.7,4.1,1.12,1.4,2.36,2.39);fac(K,'schermo','z+',2.395,3.73,4.07,1.14,1.38);[K.box(c,2.2+i*.2,2.35+i*.2,1.07,1.12+.01*i,2.15,2.4) for i,c in enumerate(('rosso','blub','bianco','verdeb'))]
for a,b in((-W,-.85),(.85,W)):K.box('marmoc',a,b,0,1.0,4.1,4.3,size=.4);K.box('oro',a,b,1.0,1.04,4.07,4.33)
for s in(-1,1):K.lathe('marmoc',s*.98,4.2,[(0,0),(.17,0),(.17,.1),(.12,.16),(.11,2.3),(.17,2.4),(.17,2.5),(0,2.5)],20);palla('oro',(s*.98,2.62,4.2),.13)
for z in(7.2,10.):K.box('vell',-.42,.42,.36,.46,z-.9,z+.9,size=.4);[K.box('nero',x-.03,x+.03,0,.36,zz-.03,zz+.03) for x in(-.34,.34) for zz in(z-.8,z+.8)]
for s in(-1,1):
    for z in(4.75,13.3):K.lathe('ottone',s*4.9,z,[(0,0),(.2,0),(.25,.45),(0,.45)],16);[K.grid('foglia',[[(s*4.9+math.cos(i*2.4)*.45*u+w_*math.sin(i*2.4),.45+(.8+.1*(i%4))*u-.35*u**3,z+math.sin(i*2.4)*.45*u-w_*math.cos(i*2.4)) for u in np.linspace(0,1,5)] for w_ in(-.035,.035)]) for i in range(13)]
LMU=[(s*3.4,3.5,z) for s in(-1,1) for z in MZ]+[(0,3.9,6.5),(0,3.9,9.),(0,3.9,11.5),(3.,3.2,1.5),(-2.8,3.2,2.2)]
def targ(K,s,z,n):   # targhetta accanto all'opera
    x=s*(W-.05);K.box('bianco',*sorted((x,x+s*.02)),1.25,1.45,z+1.08,z+1.38);[K.box('nero',*sorted((x-s*.002,x)),1.4-i*.045,1.415-i*.045,z+1.11,z+(1.34 if i<2 else 1.25)) for i in range(3)]
def corn(K,m,s,z,w_,y0,y1,im):
    x=s*(W-.06);fac(K,im,'x-' if s>0 else 'x+',x,z-w_,z+w_,y0,y1);[K.box(m,*sorted((s*(W-.13),s*W)),a,b,c,d) for a,b,c,d in((y0-.12,y0,z-w_-.12,z+w_+.12),(y1,y1+.12,z-w_-.12,z+w_+.12),(y0,y1,z-w_-.12,z-w_),(y0,y1,z+w_,z+w_+.12))]
POS=[(s,z) for s in(-1,1) for z in MZ]
K=MP=Kit(TILE)   # pittura
for i,(s,z) in enumerate(POS):corn(K,'oro',s,z,.95,1.15,2.5,'op%d'%i);targ(K,s,z,i);K.box('ottone',*sorted((s*(W-.3),s*W)),2.8,2.84,z-.35,z+.35);K.box('luce',*sorted((s*(W-.29),s*(W-.2))),2.785,2.8,z-.32,z+.32)
fac(K,'grande','z-',D-.06,-2.4,2.4,.95,3.3);[K.box('oro',a,b,c,d,D-.14,D) for a,b,c,d in((-2.56,2.56,.8,.95),(-2.56,2.56,3.3,3.45),(-2.56,-2.4,.95,3.3),(2.4,2.56,.95,3.3))]
def teca(K,s,z,m='legno'):   # tavolo con la campana di vetro: piano a 0,9 m
    x=s*4.55;K.box(m,x-.45,x+.45,0,.86,z-1.0,z+1.0,size=.4);K.box('oro',x-.47,x+.47,.86,.9,z-1.02,z+1.02);[K.box('ottone',x+a-.01,x+a+.01,.9,1.85,z+b-.01,z+b+.01) for a in(-.44,.44) for b in(-.99,.99)];[K.box('ottone',*(x-.45,x+.45) if e else (x+a-.01,x+a+.01),1.84,1.86,*((z+a*2.25-.01,z+a*2.25+.01) if e else (z-1.,z+1.))) for a in(-.44,.44) for e in(0,1)];return x
def scafo(K,x,y,z,L,B,H,lift,m,bordo='oro',inn='legnoc',p=2.4,skew=0,b0=.45,st=None):   # scafo a due punte lungo z (prua verso z-)
    T_=np.linspace(-1,1,27);h=lambda t:H+(lift if t<0 else (st if st is not None else lift))*abs(t)**3;b=lambda t:B*(1-abs(t)**p)+.003
    for s in(-1,1):K.grid(m,[[(x+s*b(t)*(b0+(1-b0)*v**.6)+skew*(1-t*t),y+(h(t)-.0)*v+(abs(t)**5*h(t)*.55)*(1-v),z+t*L/2) for t in T_] for v in np.linspace(0,1,6)],to=(x+s*9,y+.1,z));K.tube(bordo,[(x+s*b(t)+skew*(1-t*t),y+h(t),z+t*L/2) for t in T_],.006,5)
    K.grid(inn,[[(x+s*b(t)*.9+skew*(1-t*t),y+h(t)*.72,z+t*L/2) for t in T_[1:-1]] for s in(-1,1)],to=(x,99,z));return h,b
def cavall(K,x,z,q):[K.box('legnoc',x-.16,x+.16,.9,.955,z+a-.03,z+a+.03) for a in(-q,q)]
def vela(K,m,x,z,y0,h,l,s2=None,la=.0):   # vela al terzo, un po' gonfia
    P=lambda u,v:(x+.09*math.sin(math.pi*u)*math.sin(math.pi*min(1,v+.15)),y0+h*v+(.16*h*u if v>.5 else .16*h*u*v*2),z+(u-.35)*l*(1-.25*v))
    for d in(-1,1):K.grid(m,[[tuple(np.array(P(u,v))+(d*.002,0,0)) for u in np.linspace(0,1,9)] for v in np.linspace(0,1,9)],to=(x+d*99,y0,z))
    if s2:[K.grid(s2,[[tuple(np.array(P(u,v))+(d*.005,0,0)) for u in np.linspace(0,1,9)] for v in(.5,.62,.75)],to=(x+d*99,y0,z)) for d in(-1,1)]
    cil(K,'legno',P(0,1),P(1,1),.009,6);cil(K,'legno',P(0,0),P(1,0),.009,6)
K=MN_=Kit(TILE)   # navale
def nav(i,K):
    s,z=POS[i];x=teca(K,s,z);y=.95;targ(K,s,z,i);cavall(K,x,z,.35)
    remo=lambda a,l,zz,o=.0:(cil(K,'legnoc',(x+a*.05,y+.17,zz),(x+a*l,y+.0+o,zz+.16),.005,5),K.box('legnoc',*sorted((x+a*(l-.05),x+a*l)),y-.0+o,y+.012+o,zz+.13,zz+.19))
    if i==0:   # gondola: asimmetrica, ferro a prua
        h,b=scafo(K,x,y,z,1.7,.1,.075,.14,'nero',skew=.014,b0=.4,st=.2);K.box('rosso',x-.06,x+.07,y+.06,y+.1,z+.0,z+.22);K.box('rosso',x-.06,x+.07,y+.1,y+.18,z+.22,z+.24);K.poly('acciaiot',[(-.85,.2),(-.89,.22),(-.9,.33),(-.86,.37),(-.81,.35),(-.82,.31),(-.85,.31)],fr=lambda u,v:(x,y+v,z+u),to=(x-s*9,y,z));K.poly('acciaiot',[(-.85,.2),(-.89,.22),(-.9,.33),(-.86,.37),(-.81,.35),(-.82,.31),(-.85,.31)],fr=lambda u,v:(x+.003,y+v,z+u),to=(x+s*9,y,z));[K.box('acciaiot',x-.003,x+.003,y+.1+j*.024,y+.112+j*.024,z-.93,z-.85) for j in range(6)];cil(K,'legnoc',(x+.12,y+.2,z+.55),(x+.3,y-.02,z+.75),.006,6);K.tube('legno',[(x+.09,y+.09,z+.5),(x+.1,y+.15,z+.5),(x+.13,y+.18,z+.5),(x+.12,y+.21,z+.52)],.011,6)
    if i==1:scafo(K,x,y,z,1.3,.11,.07,.07,'verdeb','bianco',b0=.7);[K.box('legno',x-.1,x+.1,y+.055,y+.065,z+a-.03,z+a+.03) for a in(-.25,.2)];remo(1,.34,z+.1)
    if i==2:scafo(K,x,y,z,1.6,.13,.09,.09,'blub','rosso',b0=.6);[remo((-1)**j,.36,z-.5+j*.2) for j in range(6)];[K.box('legno',x-.11,x+.11,y+.07,y+.08,z-.5+j*.2-.015,z-.5+j*.2+.015) for j in range(6)]
    if i==3:   # bragozzo
        scafo(K,x,y,z,1.45,.17,.13,.09,'nero','rosso',b0=.7,p=3.4);cil(K,'legno',(x,y+.1,z+.12),(x,y+.86,z+.14),.011,7);cil(K,'legno',(x,y+.1,z-.42),(x,y+.62,z-.44),.009,7);vela(K,'arancf',x+.02,z+.14,y+.24,.5,.72,'rosso');vela(K,'giallo',x+.02,z-.42,y+.22,.32,.38,'rosso');[(palla('bianco',(x+a*.1,y+.17,z-.62),.022),palla('nero',(x+a*.112,y+.172,z-.63),.011)) for a in(-1,1)]
    if i==4:   # galea
        scafo(K,x,y,z,1.75,.12,.1,.08,'rossoc','oro',b0=.55,p=3.6,st=.14);cil(K,'oro',(x,y+.17,z-.84),(x,y+.14,z-1.0),.009,6);[remo(a,.33,z-.6+j*.075) for a in(-1,1) for j in range(15)];cil(K,'legno',(x,y+.1,z-.1),(x,y+.82,z-.1),.011,7);vela(K,'bianco',x+.02,z-.08,y+.3,.42,.85,'rosso');K.box('rosso',x-.09,x+.09,y+.2,y+.3,z+.6,z+.8);K.box('oro',x-.1,x+.1,y+.3,y+.315,z+.59,z+.81)
    if i==5:   # bucintoro
        scafo(K,x,y,z,1.7,.16,.13,.05,'oro','rosso',b0=.75,p=5,st=.1);K.box('rosso',x-.15,x+.15,y+.13,y+.3,z-.55,z+.7,size=.4);[K.box('oro',x+a*.152-.006,x+a*.152+.006,y+.13,y+.31,z-.55+j*.125-.012,z-.55+j*.125+.012) for a in(-1,1) for j in range(11)];K.grid('rossoc',[[(x+.17*math.cos(t),y+.31+.06*math.sin(t),z+u) for t in np.linspace(0,math.pi,9)] for u in(-.58,.73)],to=(x,99,z));[K.tube('oro',[(x+.172*math.cos(t),y+.312+.06*math.sin(t),z+u) for t in np.linspace(0,math.pi,9)],.007,5) for u in(-.58,-.15,.3,.73)];[remo(a,.34,z-.5+j*.085) for a in(-1,1) for j in range(14)];palla('oro',(x,y+.2,z-.88),.04,(.8,1.3,1));cil(K,'oro',(x,y+.3,z-.62),(x,y+.62,z-.62),.006,6);K.quad('rosso',(x,y+.6,z-.62),(x,y+.6,z-.4),(x,y+.47,z-.4),(x,y+.47,z-.62),to=(x+9,y,z));K.quad('rosso',(x-.002,y+.6,z-.62),(x-.002,y+.6,z-.4),(x-.002,y+.47,z-.4),(x-.002,y+.47,z-.62),to=(x-9,y,z))
for i in range(6):nav(i,K)
fac(K,'murarse','z-',D-.05,-4.4,4.4,1.,3.2);[K.box('legno',-4.5,4.5,a,b,D-.09,D) for a,b in((.92,1.),(3.2,3.28))]
K=MV=Kit(TILE)   # vetro
def spir(K,x,y,z,pr,mm,giri=1.5,n=12,r_=.004):
    ys=np.linspace(pr[0][1],pr[-1][1],19);[K.tube(mm[i%len(mm)],[((r:=float(np.interp(yy,[a[1] for a in pr],[a[0] for a in pr]))+.002)*math.cos(i*6.283/n+giri*k/18*3)+x,y+yy,z+r*math.sin(i*6.283/n+giri*k/18*3)) for k,yy in enumerate(ys)],r_,4) for i in range(n)]
def vas(K,m,x,y,z,pr,n=28):K.lathe(m,x,z,[(0,y)]+[(a,y+b) for a,b in pr]+[(max(.004,pr[-1][0]-.012),y+pr[-1][1]),(max(.003,pr[-1][0]-.02),y+pr[-1][1]-.08)],n)
def vet(i,K):
    s,z=POS[i];x=teca(K,s,z,'bianco');y=.9;targ(K,s,z,i)
    A=[(.07,0),(.05,.05),(.12,.25),(.13,.38),(.07,.52),(.1,.6)];B=[(.09,0),(.15,.12),(.14,.3),(.06,.42),(.05,.55),(.08,.62)];C_=[(.05,0),(.05,.02),(.012,.05),(.012,.22),(.06,.3),(.09,.42)]
    if i==0:vas(K,'vetroc',x,y,z,A);spir(K,x,y,z,A,('bianco','celeste'),1.6,16);vas(K,'vetroc',x,y,z-.55,C_);spir(K,x,y,z-.55,C_[4:],('bianco','rosa'),.5,12,.003);vas(K,'vetroc',x,y,z+.55,C_);spir(K,x,y,z+.55,C_[4:],('bianco','oro'),.5,12,.003)
    if i==1:   # murrine: piatto a fiori
        cx,cy=x,y+.36;cil(K,'nero',(x,y,z),(x,y+.1,z),.05,10)
        for r in range(1,6):
            n=r*6
            for j in range(n):a=j*6.283/n+r*.3;R_=r*.062;c=(x-s*(.02+.05*(r/6)**2),cy+R_*math.sin(a),z+R_*math.cos(a));palla(('rosso','vblu','giallo','verdeb','vambra')[(j+r)%5],c,.03,(.3,1,1));palla('bianco',(c[0]-s*.006,c[1],c[2]),.015,(.3,1,1));palla('blub',(c[0]-s*.01,c[1],c[2]),.007,(.3,1,1))
        vas(K,'vblu',x,y,z-.65,B);[palla(('giallo','bianco','rosso')[j%3],(x+.146*math.cos(j*2.4),y+.08+.012*j,z-.65+.146*math.sin(j*2.4)),.018) for j in range(20)]
    if i==2:vas(K,'perlb',x,y,z,B);[K.tube('vblu',[(x+.153*math.cos(a+.12*math.sin(t*5)),y+.12+.18*t,z+.153*math.sin(a+.12*math.sin(t*5))) for t in np.linspace(0,1,9)],.005,4) for a in np.arange(9)*.698];[(vas(K,'perlb',x,y,z+d,[(.05,0),(.07,.05),(.075,.12)]),K.tube('oro',[(x+.076*math.cos(t),y+.12,z+d+.076*math.sin(t)) for t in np.linspace(0,6.283,17)],.004,4)) for d in(-.6,-.36,.4,.62)]
    if i==3:vas(K,'trave',x,y,z,A);[palla('oro',(x+(r:=float(np.interp(h,[a[1] for a in A],[a[0] for a in A])))*math.cos(j*2.4),y+h,z+r*math.sin(j*2.4)),.005) for j,h in enumerate(np.linspace(.03,.55,110))];vas(K,'trave',x,y,z+.55,[(.06,0),(.12,.06),(.2,.1)]);[palla('oro',(x+(.13+.004*(j%9))*math.cos(j*2.4),y+.075+.002*(j%9),z+.55+(.13+.004*(j%9))*math.sin(j*2.4)),.005) for j in range(45)]
    if i==4:
        for d,c,m2,h in((0,'vblu','vambra',.62),(-.55,'verdeb','giallo',.45),(.55,'rosso','vambra',.5)):K.lathe('vetroc',x,z+d,[(0,y),(.12,y),(.13,y+h*.5),(.07,y+h),(.05,y+h)],8);K.lathe(m2,x,z+d,[(.121,y+.02),(.1315,y+h*.45),(.128,y+h*.55)],8);K.lathe(c,x,z+d,[(.128,y+h*.55),(.075,y+h*.95),(0,y+h*.96)],8)
    if i==5:   # pesce e cavallo in vetro pieno
        [ (palla(m,(x,y+.2+.12*j,z-.5+j*.45),.12,(.5,.8,1.4)),K.poly(m,[(0,0),(.16,.12),(.12,0),(.16,-.12)],fr=lambda u,v:(x-s*.001,y+.2+.12*j+v,z-.36+j*.45+u),to=(x-s*9,y,z)),palla('nero',(x-s*.055,y+.23+.12*j,z-.6+j*.45),.012),cil(K,'vetroc',(x,y,z-.5+j*.45),(x,y+.12+.12*j,z-.5+j*.45),.018,7)) for j,m in enumerate(('vambra','vblu','rosso'))]
for i in range(6):vet(i,K)
lamp_(0,8.6,3.0,.75,C,14);lamp_(0,8.6,3.35,.45,C,8)
fac(K,'murvet','z-',D-.05,-3.2,3.2,1.,3.2);[K.box('bianco',-3.3,3.3,a,b,D-.09,D) for a,b in((.92,1.),(3.2,3.28))]
K=CO=Kit(TILE)
for s in(-1,1):K.lathe('oro',s*.7,4.2,[(0,0),(.14,0),(.14,.02),(.02,.04),(.02,.92),(.04,.95),(0,1.0)],14)
K.tube('vell',[(-.7+1.4*t,.88-.28*math.sin(math.pi*t),4.2) for t in np.linspace(0,1,13)],.028,8)
FC=dict(panificio=vetrina(4.2,'legno','scrittapan','vetpf1','vetpf2','portapan',ten='arancf',zoc='perl'),museo=vetrina(5.4,'marmoc','scrittamus','vetmu1','vetmu2','portamus',3.4,b0=.5))
K=FC['museo']
for s in(-1,1):K.lathe('marmoc',s*.86,.34,[(0,0),(.17,0),(.17,.12),(.12,.18),(.1,2.3),(.16,2.42),(0,2.42)],16);K.box('rossoc',*sorted((s*2.35,s*2.85)),1.1,3.2,.22,.235);K.box('oro',*sorted((s*2.33,s*2.87)),3.2,3.24,.2,.25)
K.poly('marmoc',[(-1.2,2.86),(1.2,2.86),(0,3.4)],fr=lambda u,v:(u,v,.4),to=(0,3,9));K.box('marmoc',-1.2,1.2,2.8,2.88,.08,.42)
# ================= immagini
_i0=_a.index('    def cielo(');exec(textwrap.dedent(_a[_i0:_a.index("    o['quadro1']=")]))
_py=ptx2
def ptx2():
    o=_py()
    def ins(k,t,bg,fg,w=1024,h=98,s=60,f=FS):
        im,d=I_(w,h,bg)
        while f(s).getlength(t)>w-60:s-=2
        d.text((w//2,h//2),t,font=f(s),fill=fg,anchor='mm');o[k]=wp(im,88)
    ins('scrittapan','P A N I F I C I O',(98,58,32),(255,236,196));ins('scrittamus','M U S E O',(232,226,212),(60,52,46));ins('insforno','PANE FRESCO',(98,58,32),(255,226,160),900,34,26);ins('inspane','Pane, dolci, focacce',(255,246,228),(120,64,30),900,138,84);ins('insbig','BIGLIETTI',(98,58,32),(255,226,160),480,114,64)
    def grana(I,k=7,s=1):r=np.random.RandomState(s);a=np.asarray(I,np.float32);n=r.normal(0,k,a.shape[:2]);n=(n+np.roll(n,1,1)+np.roll(n,2,1))/1.7;return wp(Image.fromarray(np.uint8(np.clip(a+n[...,None],0,255))),84)
    S_=(560,398);w,h=S_
    o['op0']=grana(veduta(w,h,41,True),7,1)
    I=veduta(w,h,45,False);d=ImageDraw.Draw(I)   # regata
    for j,(gx,gy,c) in enumerate(((90,300,(220,40,40)),(250,330,(40,90,200)),(400,300,(240,200,50)),(180,365,(40,150,80)),(470,360,(230,120,30)))):
        d.polygon([(gx-80,gy-10),(gx-60,gy+8),(gx+60,gy+8),(gx+84,gy-16),(gx+50,gy-2),(gx-50,gy-2)],fill=c);[(d.line((gx+q,gy-2,gx+q-3,gy-30),fill=(250,250,246),width=6),d.ellipse((gx+q-8,gy-40,gx+q+1,gy-30),fill=(120,70,50)),d.line((gx+q+4,gy-24,gx+q-22,gy+16),fill=(90,60,40),width=2)) for q in(-36,30)]
    o['op1']=grana(I,7,2)
    I,d=I_(w,h,(40,24,50));[d.rectangle((0,i*4,w,i*4+4),fill=(40+i//2,24+i//4,60+i//3)) for i in range(100)];r=np.random.RandomState(5)   # carnevale
    for i in range(60):x,y=r.randint(0,w),r.randint(0,170);d.ellipse((x-3,y-3,x+3,y+3),fill=[(255,210,110),(255,140,90),(250,240,190)][i%3])
    for i,(x,c,m) in enumerate(((90,(170,30,40),(246,240,226)),(210,(26,24,30),(246,240,226)),(330,(110,40,130),(226,184,90)),(450,(30,90,120),(246,240,226)))):
        d.polygon([(x-62,h),(x-46,190),(x+46,190),(x+62,h)],fill=c);d.ellipse((x-40,110,x+40,214),fill=m);[d.ellipse((x+a-10,146,x+a+10,160),fill=(16,12,20)) for a in(-17,17)];d.arc((x-15,172,x+15,196),20,160,fill=(170,40,50),width=4);d.polygon([(x-70,122),(x+70,122),(x+30,70),(x-30,70)],fill=(24,20,28));[d.line((x+20,80,x+44+k*12,20+k*14),fill=c if i!=1 else (226,184,90),width=7) for k in range(3)]
    o['op2']=grana(I,8,3)
    I=Image.fromarray(np.uint8(cielo(w,h,(150,160,172),(222,220,210),230)));d=ImageDraw.Draw(I);d.rectangle((0,232,w,h),fill=(142,156,160));[(d.rectangle((i*56+8,110,i*56+50,232),fill=(206,200,188)),d.pieslice((i*56+12,160,i*56+46,204),180,360,fill=(74,78,86)),d.rectangle((i*56+12,182,i*56+46,232),fill=(74,78,86)),d.rectangle((i*56+12,234,i*56+46,290),fill=(112,124,130))) for i in range(10)]   # acqua alta
    d.rectangle((60,300,470,308),fill=(120,84,56));[d.line((x,308,x,330),fill=(90,62,42),width=4) for x in range(70,470,50)];[(d.line((x,300,x,262),fill=c,width=12),d.ellipse((x-7,246,x+7,262),fill=(222,180,150)),d.pieslice((x-30,218,x+30,266),180,360,fill=c)) for x,c in((130,(200,50,50)),(230,(40,90,160)),(300,(230,180,60)),(400,(50,120,80)))]
    o['op3']=grana(I,7,4)
    I=Image.fromarray(np.uint8(cielo(w,h,(196,204,206),(228,226,216),300)));d=ImageDraw.Draw(I)   # nebbia
    for x,y0,c,b in((120,170,(150,152,150),7),(150,186,(160,162,160),6),(300,150,(120,118,114),9),(326,160,(128,126,122),8),(470,200,(178,180,178),5)):d.line((x,y0,x+8,y0+130),fill=c,width=b);d.line((x+18,y0+4,x+6,y0+130),fill=c,width=b)
    d.polygon([(190,300),(206,314),(300,314),(322,296),(300,304),(210,304)],fill=(70,76,80));d.line((250,304,252,262),fill=(60,64,70),width=9);d.ellipse((245,248,259,262),fill=(80,76,74));d.line((262,274,230,330),fill=(84,76,66),width=3);[d.line((q_,300+(q_*7)%80,q_+40,300+(q_*7)%80),fill=(208,212,210),width=2) for q_ in range(0,560,37)]
    o['op4']=grana(I,5,5)
    I=Image.fromarray(np.uint8(cielo(w,h,(24,34,70),(80,80,120),230)));d=ImageDraw.Draw(I);d.rectangle((0,232,w,h),fill=(22,34,60));r=np.random.RandomState(9)   # Redentore: fuochi
    for cx,cy,c in((140,90,(255,200,90)),(300,60,(255,110,120)),(440,110,(150,210,255))):[d.line((cx+12*math.cos(a),cy+12*math.sin(a),cx+R_*math.cos(a),cy+R_*math.sin(a)),fill=c,width=2) for a in np.arange(30)*.2094 for R_ in(48+8*(int(a*10)%3),)];[d.line((cx+r.randint(-30,30),240+k*9,cx+r.randint(-30,30)+16,240+k*9),fill=tuple(int(v*.7) for v in c),width=2) for k in range(16)]
    d.pieslice((236,150,316,230),180,360,fill=(46,46,76));d.rectangle((226,190,326,234),fill=(54,50,78));[d.rectangle((x,204-(x*7)%26,x+30,234),fill=(40,38,62)) for x in range(0,560,32) if not 200<x<330];[(d.polygon([(x-26,300+j),(x+26,300+j),(x+18,310+j),(x-18,310+j)],fill=(12,14,26)),d.ellipse((x-3,288+j,x+3,294+j),fill=(255,190,90))) for x,j in((70,0),(190,40),(330,14),(470,50),(410,-14))]
    o['op5']=grana(I,6,6);o['grande']=grana(veduta(1180,578,52,False),7,7)
    I=veduta(1200,300,61,False);d=ImageDraw.Draw(I)   # murale dell'Arsenale
    for s_ in(480,680):d.rectangle((s_-34,40,s_+34,200),fill=(176,96,72));[d.rectangle((s_-34+i*18,26,s_-22+i*18,42),fill=(236,228,208)) for i in range(4)];d.rectangle((s_-16,80,s_+16,110),fill=(60,50,50))
    d.text((600,262),'L’Arsenale e le sue barche',font=FS(52),fill=(255,250,236),anchor='mm',stroke_width=3,stroke_fill=(40,40,50));o['murarse']=wp(I,84)
    I,d=I_(900,309,(28,40,64));r=np.random.RandomState(4);[d.ellipse((x-R_,y-R_,x+R_,y+R_),outline=c,width=5) for x,y,R_,c in((r.randint(0,900),r.randint(0,309),r.randint(12,70),[(236,150,40),(40,110,210),(220,60,70),(240,236,226),(60,170,130)][i%5]) for i in range(46))];d.rectangle((170,110,730,200),fill=(28,40,64));d.text((450,155),'Il vetro di Murano',font=FS(66),fill=(250,236,200),anchor='mm');o['murvet']=wp(I,84)
    def rif(im):W_,H_=im.size;mk=Image.new('L',(W_,H_),0);ImageDraw.Draw(mk).polygon([(30,H_),(150,0),(200,0),(80,H_)],fill=30);im.paste(Image.new('RGB',(W_,H_),(255,255,255)),(0,0),mk);return wp(im,84)
    for k in(1,2):
        im,d=I_(330,320,(232,200,150));r=np.random.RandomState(k)
        for y in(100,205,310):d.rectangle((0,y,330,y+9),fill=(120,74,42));[(d.ellipse((8+i*54,y-44,60+i*54,y),fill=(206,146,78)),[d.line((22+i*54+a*9,y-36,28+i*54+a*9,y-18),fill=(238,204,150),width=3) for a in range(3)]) if (i+y//100+k)%2 else (d.rounded_rectangle((12+i*54,y-26,56+i*54,y),8,fill=[(240,150,170),(110,64,42),(255,244,214)][(i+k)%3]),d.ellipse((28+i*54,y-38,40+i*54,y-26),fill=(210,40,50))) for i in range(6)]
        o['vetpf%d'%k]=rif(im)
        I=veduta(400,250,70+k,k==2);im,d=I_(480,330,(96,40,44));d.rectangle((50,30,430,276),fill=(222,178,84));im.paste(I.resize((348,214)),(66,46));o['vetmu%d'%k]=rif(im)
    for k,c,t,g in(('portapan',(98,58,32),'APERTO',(232,200,150)),('portamus',(60,52,46),'INGRESSO',(120,72,70))):
        im,d=I_(180,400,c);d.rectangle((22,24,158,270),fill=g);d.polygon([(40,270),(110,24),(134,24),(64,270)],fill=tuple(min(255,v+22) for v in g));d.rectangle((22,300,158,378),outline=tuple(int(v*.7) for v in c),width=5);d.rectangle((32,120,148,156),fill=(250,246,232));d.text((90,138),t,font=FN(1,16),fill=(40,36,34),anchor='mm');d.ellipse((160,206,172,218),fill=(226,184,96));o[k]=wp(im)
    return o
if __name__=='__main__':
    PA=finish(PF,.75);BA=finish(MB,.75);TEMI={n:finish(k,.75) for n,k in(('pittura',MP),('navale',MN_),('vetro',MV))};CR=finish(CO,1)
    for R_ in(PA,BA):R_['semi']=R_.pop('pav')
    if '--svelto' in sys.argv:
        for R_ in(PA,BA,*TEMI.values()):
            for d in R_.values():d['E']=np.ones((len(d['V']),3))*.9
    else:
        emis(PA,ray_of([(PA,0)]),LPF,True,72,.62);rb=ray_of([(BA,0)]);emis(BA,rb,LMU,True,72,.75)
        for R_ in TEMI.values():emis(R_,ray_of([(BA,0),(R_,0)]),LMU,True,48,.8)
    for d in CR.values():d['E']=np.ones((len(d['V']),3))*(.8+.4*np.clip(d['N'][:,1:2],-.3,1))
    i2=_q.index("    FU={n:");i3=_q.index("    for n in IN:scrivi(")
    exec('if 1:\n'+_q[i2:i3].replace("('maschere.glb','cibi2.glb')","()").replace("    G=('strada','luce'","    col.update(vblu=L(28,84,190),vambra=L(236,150,40),vrosa=L(246,176,190),bronzo=L(150,108,52),mattc=L(188,100,76),verdec=L(76,142,116))\n    G=('strada','luce'"))
    scrivi('panificio-dentro.glb',[('dentro',PA)],True);scrivi('museo-dentro.glb',[('dentro',BA),*TEMI.items(),('porta',CR)],True)
    for n in FU:scrivi(n+'-fuori.glb',[('fuori',FU[n])],False)
