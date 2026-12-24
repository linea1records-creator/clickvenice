# «Banca della Laguna» (nome inventato, nessuna banca vera) e «Gioielleria»: due facciate e due interni uguali per tutti i punti di gtvenice/banche.json.
# Origine = centro della porta sul filo della facciata; DENTRO z verso il fondo, x a sinistra entrando. Solidi uguali in `NEG.banca` / `NEG.gioie` di gtvenice.js. Uso: python3 soldi.py [--svelto]
exec(open('neg.py').read().split('# ================= ARMERIA')[0])
TILE.update(marmo=2.4,marmov=1.6,istria=1.5,cass=1.4,legno=1.3,damasco=1.1,velluto=.8,acciaio=1.2,matt=1.6)
def giro(K,m,c,R0,r,n=20,k=5,t0=0,t1=2*math.pi,sy=1,cad=0,z=None):
    """collana: anello ovale di filo r, che scende in avanti (cad)"""
    P=[]
    for t in np.linspace(t0,t1,n+1):
        x,y=R0*math.cos(t),R0*sy*math.sin(t);q=[]
        for a in np.linspace(0,2*math.pi,k+1):l=1+r/R0*math.cos(a);q.append((c[0]+x*l,c[1]+y*l,c[2]+r*math.sin(a)-cad*(y-R0*sy)))
        P.append(q)
    K.grid(m,P)
# ================= BANCA: interno 13 x 11 m, caveau dietro la parete di fondo
W,D,C=6.5,11.,4.2;K,w=base(W,D,C,'muro','cass');BI=K;VX,VY,VR=3.2,1.28,1.12
w((-W,0),(-W,D));w((W,0),(W,D));w((-W,D),(VX-1.5,D));w((VX+1.5,D),(W,D));w((VX-1.5,D),(VX+1.5,D),2.8,C);w((-W,0),(-1.7,0));w((1.7,0),(W,0));w((-1.7,0),(1.7,0),2.7,C)
def quadro(t):   # punto sul riquadro 3 x 2,8 attorno al foro, nella direzione t
    c,s=math.cos(t),math.sin(t);k=min(1.5/abs(c) if abs(c)>1e-6 else 9e9,((2.8-VY) if s>0 else VY)/abs(s) if abs(s)>1e-6 else 9e9);return VX+c*k,VY+s*k
AA=sorted(set(list(np.linspace(0,2*math.pi,41))+[math.atan2(y-VY,x)%(2*math.pi) for x in(-1.5,1.5) for y in(0,2.8)]))
K.grid('acciaio',[[(VX+VR*math.cos(t),VY+VR*math.sin(t),D-.03) for t in AA],[(*quadro(t),D-.03) for t in AA]],to=(VX,VY,-9))
K.grid('ferro',[[(VX+VR*math.cos(t),VY+VR*math.sin(t),z) for t in AA] for z in(D-.03,D+.45)],to=(VX,VY,D+.2))
for r0,r1,z in((VR,VR+.12,D-.07),):
    K.grid('ottone',[[(VX+r*math.cos(t),VY+r*math.sin(t),z) for t in AA] for r in(r0,r1)],to=(VX,VY,-9));K.grid('ottone',[[(VX+r1*math.cos(t),VY+r1*math.sin(t),zz) for t in AA] for zz in(z,D)],to=(VX,VY+99,z))
# caveau: pareti d'acciaio, cassette di sicurezza, lingotti e mazzette
z0,z1=D+.45,D+3.2;a,b=VX-1.55,VX+1.55
K.quad('acciaio',(a,0,z0),(b,0,z0),(b,0,z1),(a,0,z1),uv=((0,0),(2,0),(2,2),(0,2)),to=(VX,99,z0+1));K.quad('acciaio',(a,2.6,z0),(b,2.6,z0),(b,2.6,z1),(a,2.6,z1),uv=((0,0),(2,0),(2,2),(0,2)),to=(VX,0,z0+1))
fac(K,'cassette','x+',a,z0,z1,0,2.6,(0,0,1,1));fac(K,'cassette','x-',b,z0,z1,0,2.6,(0,0,1,1));fac(K,'cassette','z-',z1,a,b,0,2.6,(0,0,1,1))
K.grid('acciaio',[[(VX+VR*math.cos(t),VY+VR*math.sin(t),z0+.001) for t in AA],[(VX+max(-1.55,min(1.55,(quadro(t)[0]-VX)*1.04)),max(0,min(2.6,quadro(t)[1])),z0+.001) for t in AA]],to=(VX,VY,99))
for s in(-1,1):
    x=VX+s*.95
    for y in(.32,.9,1.48):K.box('ferro',x-.36,x+.36,y-.03,y,z0+.5,z1-.12)
    for y in(.32,.9,1.48):
        for i in range(5):
            z=z0+.62+i*.4
            if (i+int(y*10))%3:
                for q in range(3):
                    for l in range(3-q):K.poly('oro',[(-.05,0),(.05,0),(.036,.05),(-.036,.05)],fr=lambda u,v,l=l,q=q,z=z:(x-.12+l*.115+q*.057+u,y+.001+q*.052+v,z),to=(x,y,0));xx=x-.12+l*.115+q*.057;K.box('oro',xx-.045,xx+.045,y+.001+q*.052,y+.05+q*.052,z,z+.26)
            else:
                for q in range(2):
                    for l in range(2):xx=x-.1+l*.2;K.box('verdeb',xx-.085,xx+.085,y+q*.07,y+.065+q*.07,z,z+.3);K.box('bianco',xx-.087,xx+.087,y+q*.07+.001,y+.067+q*.07,z+.13,z+.17)
for i in range(7):   # pila di lingotti al centro, in fondo
    for q in range(4):xx=VX-.27+i*.09;K.box('oro',xx-.04,xx+.04,.12+q*.055,.17+q*.055,z1-.75,z1-.45)
K.box('ferro',VX-.38,VX+.38,.06,.12,z1-.8,z1-.4)
# zoccolo di marmo verde, cornici d'ottone, colonne
for x0,x1,q0,q1 in((-W,-W+.05,0,D),(W-.05,W,0,D),(-W,VX-1.5,D-.05,D),(VX+1.5,W,D-.05,D),(-W,-1.7,0,.05),(1.7,W,0,.05)):
    K.box('marmov',x0,x1,0,1.15,q0,q1,size=.6);K.box('ottone',x0-.0,x1+.0,1.15,1.19,q0-.01,q1+.01);K.box('istria',x0-.03,x1+.03,3.72,3.86,q0-.03,q1+.03,size=.8);K.box('istria',x0-.08,x1+.08,3.86,C,q0-.08,q1+.08,size=.8)
for x in(-3.7,3.7):
    for z in(3.1,6.3):
        K.box('marmov',x-.3,x+.3,0,.22,z-.3,z+.3,size=.4);K.lathe('ottone',x,z,[(.27,.22),(.28,.26),(.25,.3),(.235,.34)],22);K.lathe('marmoc',x,z,[(.225,.34),(.23,1.2),(.21,3.3)],24);K.lathe('ottone',x,z,[(.21,3.3),(.225,3.33),(.215,3.38),(.25,3.55),(.31,3.68)],22);K.box('istria',x-.33,x+.33,3.68,3.84,z-.33,z+.33,size=.4)
for z in(3.1,6.3):K.box('istria',-W,W,3.84,C,z-.2,z+.2,size=.8)
# ingresso: due porte a vetri e la strada
for s in(-1,1):fac(K,'strada','z+',0,*sorted((s*.04,s*1.64)),.06,2.62)
for x in(-1.7,-.03,1.64):K.box('ottone',x,x+.06,0,2.7,-.02,.08)
K.box('ottone',-1.7,1.7,2.62,2.7,-.02,.09);[K.box('ottone',s*.16-.02,s*.16+.02,.95,1.45,.08,.13) for s in(-1,1)];K.box('zerbino',-1.1,1.1,0,.012,.2,1.3)
# banco degli sportelli
K.box('marmov',-W,4.6,0,1.02,8.0,8.55,size=.5);K.box('ottone',-W,4.6,.18,.21,7.985,8.0);K.box('ottone',-W,4.6,.9,.93,7.985,8.0);K.box('legno',-W,4.66,1.02,1.09,7.86,8.66,size=.4)
K.box('legno',4.72,W,.1,1.0,8.2,8.27,size=.4);K.box('ottone',4.66,4.74,0,1.12,8.1,8.4)
XS=(-4.4,0,3.0)
for x in(-W+.04,-5.6,-3.2,-1.2,1.2,1.8,4.2):K.box('ottone',x-.025,x+.025,1.09,2.5,8.2,8.25)
K.box('legno',-W,4.25,2.5,2.86,8.12,8.34,size=.5);K.box('ottone',-W,4.25,2.47,2.5,8.1,8.36);K.box('ottone',-W,4.25,2.86,2.89,8.1,8.36)
for i,x in enumerate(XS):fac(K,'num%d'%(i+1),'z-',8.115,x-.62,x+.62,2.53,2.83)
for x0,x1 in((-W+.06,-5.62),(-3.18,-1.22),(1.22,1.78)):   # inferriata d'ottone tra uno sportello e l'altro
    n=max(2,int((x1-x0)/.13));[K.box('ottone',x0+(x1-x0)*(i+.5)/n-.007,x0+(x1-x0)*(i+.5)/n+.007,1.09,2.47,8.215,8.235) for i in range(n)];K.box('ottone',x0,x1,1.75,1.78,8.21,8.24)
for x in XS:
    K.box('nero',x+.42,x+.92,1.09,1.12,8.3,8.55);K.box('nero',x+.42,x+.92,1.2,1.52,8.5,8.53);fac(K,'schermo','z+',8.535,x+.44,x+.9,1.22,1.5);K.box('nero',x+.64,x+.7,1.1,1.25,8.5,8.54);K.box('ottone',x-.28,x+.28,1.09,1.1,7.95,8.25);K.box('bianco',x-.62,x-.42,1.09,1.14,8.0,8.28)
# scrivanie dietro, orologio, insegna sul fondo
for x in(-4.9,-1.6):K.box('legno',x-.8,x+.8,.7,.76,9.9,10.7,size=.4);K.box('legno',x-.76,x-.7,0,.7,9.95,10.65);K.box('legno',x+.7,x+.76,0,.7,9.95,10.65);K.box('verdeb',x-.3,x+.2,.76,.79,10.1,10.4);[K.box('bianco',x+.3,x+.55,.76+i*.03,.785+i*.03,10.2,10.55) for i in range(3)];K.lathe('ottone',x-.55,10.4,[(.09,.76),(.09,.78),(.015,.79),(.015,1.08),(0,1.08)],12);K.box('verdeb',x-.68,x-.42,1.06,1.14,10.33,10.47)
fac(K,'targa','z-',D-.055,-6.0,1.2,2.0,3.2);K.box('ottone',-6.05,1.25,1.94,2.0,D-.09,D-.02);K.box('ottone',-6.05,1.25,3.2,3.26,D-.09,D-.02)
fac(K,'orologio','z-',D-.06,VX-.3,VX+.3,2.98,3.58)
# sala d'attesa: panche di pelle, piante, tavolo, corsia coi cordoni, bancomat, manifesti, telecamere
for s in(-1,1):
    z=4.7;K.box('legno',*sorted((s*(W-.1),s*(W-.78))),.1,.36,z-1.1,z+1.1,size=.4);[K.box('pelle',*sorted((s*(W-.12),s*(W-.8))),.36,.5,z-1.08+i*.73,z-1.08+i*.73+.7) for i in range(3)];[K.box('pelle',*sorted((s*(W-.07),s*(W-.2))),.5,.98,z-1.08+i*.73,z-1.08+i*.73+.7) for i in range(3)]
    for zz in(3.0,6.4):
        x=s*(W-.45);K.lathe('ottone',x,zz,[(.17,0),(.21,.42),(.22,.44),(.18,.44),(0,.42)],14)
        for i in range(13):
            t=i*2.4;h=.75+.5*((i*7)%5)/5;l=.3+.12*(i%3);p=[(x+math.cos(t)*l*u,.42+h*u-.28*u*u*u,zz+math.sin(t)*l*u) for u in np.linspace(0,1,5)];n=(-math.sin(t),0,math.cos(t));ww=(.012,.05,.06,.045,.004);K.grid('foglia',[[(q[0]+n[0]*a_*k,q[1]+abs(k)*.012,q[2]+n[2]*a_*k) for k in(-1,0,1)] for q,a_ in zip(p,ww)])
for x in(-1.15,1.15):
    for z in(5.3,6.9):K.lathe('ottone',x,z,[(.14,0),(.14,.03),(.02,.05),(.02,.92),(.04,.94),(.03,1.0),(0,1.01)],12)
    K.tube('rosso',[(x,.88-.2*math.sin(t*math.pi),5.3+1.6*t) for t in np.linspace(0,1,9)],.02,6)
for z in(1.35,2.35):
    x=W-.34;K.box('acciaio',x,W-.04,.0,1.9,z-.36,z+.36,size=.5);fac(K,'atm','x-',x-.004,z-.34,z+.34,.55,1.86);K.box('ferro',x-.12,x,.86,.9,z-.3,z+.3)
for z,m in((2.1,'poster1'),):fac(K,m,'x+',-W+.03,z-.5,z+.5,1.35,2.75)
fac(K,'poster2','x-',W-.03,7.0,7.8,1.4,2.5);fac(K,'poster3','x+',-W+.03,7.0,7.8,1.4,2.5)
for x,z in((-W+.3,.35),(W-.3,.35),(-W+.3,D-.4),(W-.3,D-.4)):K.box('bianco',x-.05,x+.05,3.3,3.4,z-.12,z+.12);K.lathe('nero',x,z,[(0,3.26),(.05,3.3),(.05,3.34)],10)
LB=[(x,z) for x in(-1.9,1.9) for z in(1.7,4.7)]+[(-4.9,4.7),(4.9,4.7),(-4,9.6),(0,9.6),(5.2,9.6)]
for x,z in LB:cil(K,'ottone',(x,C,z),(x,3.62,z),.012,5);K.lathe('ottone',x,z,[(.03,3.62),(.1,3.58),(.1,3.55)],12);K.lathe('luce',x,z,[(0,3.24),(.12,3.28),(.17,3.4),(.12,3.53),(.05,3.56)],14)
# ---------------- portone rotondo del caveau: origine sul cardine (destra guardando il fondo = x minore)
K=PO=Kit(TILE);r=VR-.02;ox=VR   # centro a x = +ox dal cardine
def disco(m,R0,z,to):K.grid(m,[[(ox+q*math.cos(t),q*math.sin(t),z) for t in np.linspace(0,2*math.pi,41)] for q in(0.001,R0)],to=to)
def anello(m,R0,za,zb):K.grid(m,[[(ox+R0*math.cos(t),R0*math.sin(t),z) for t in np.linspace(0,2*math.pi,41)] for z in(za,zb)])
disco('acciaio',r,-.12,(ox,0,-9));anello('ferro',r,-.12,.3);disco('acciaio',r,.3,(ox,0,9));
for R0,z in((r*.82,-.16),(r*.5,-.2)):disco('acciaio' if R0>.7 else 'ferro',R0,z,(ox,0,-9));anello('ottone',R0,z,-.1)
for i in range(16):t=i*math.pi/8;cil(K,'ottone',(ox+.93*r*math.cos(t),.93*r*math.sin(t),-.17),(ox+.93*r*math.cos(t),.93*r*math.sin(t),-.1),.035,8);cil(K,'ferro',(ox+(r-.05)*math.cos(t),(r-.05)*math.sin(t),.1),(ox+(r+.012)*math.cos(t),(r+.012)*math.sin(t),.1),.045,8)
giro(K,'ottone',(ox,0,-.34),.33,.022,28,7)
for i in range(5):t=i*2*math.pi/5+.3;cil(K,'ottone',(ox,0,-.34),(ox+.4*math.cos(t),.4*math.sin(t),-.34),.016,7)
cil(K,'ottone',(ox,0,-.2),(ox,0,-.38),.06,12);disco('ottone',.06,-.38,(ox,0,-9));[K.box('ferro',-.1,.16,y-.12,y+.12,-.14,.02) for y in(-.55,.55)]
# ================= GIOIELLERIA: interno 8 x 8 m
W,D,C=4.,8.,3.1;K,w=base(W,D,C,'damasco','soffo');GI=K
w((-W,0),(-W,D));w((W,0),(W,D));w((-W,D),(W,D));w((-W,0),(-1.85,0));w((1.85,0),(W,0));w((-1.85,0),(1.85,0),2.4,C)
for a0,a1 in((-1.85,-.56),(.56,1.85)):w((a0,0),(a1,0),0,.7);fac(K,'strada','z+',0,a0,a1,.7,2.4)
fac(K,'strada','z+',0,-.5,.5,.05,2.34);[K.box('ottone',x-.03,x+.03,0,2.4,-.02,.07) for x in(-1.85,-.53,.53,1.85)];K.box('ottone',-1.88,1.88,2.36,2.43,-.02,.08)
K.box('tappeto',-.95,.95,0,.014,.3,5.7);[K.box('oro',x,x+.05,.0,.016,.3,5.7) for x in(-.9,.85)]
for x0,x1,q0,q1 in((-W,-W+.04,0,D),(W-.04,W,0,D),(-W,W,D-.04,D)):K.box('ebano',x0,x1,0,.6,q0,q1,size=.5);K.box('oro',x0-.0,x1+.0,.6,.625,q0-.008,q1+.008);K.box('ebano',x0-.05,x1+.05,C-.24,C,q0-.05,q1+.05,size=.5);K.box('oro',x0-.055,x1+.055,C-.27,C-.24,q0-.055,q1+.055)
RJ=np.random.RandomState(5)
def busto(x,y,z,vx,col,s=1,g=.0045,due=False):
    """busto di velluto con la collana: vx = verso di chi guarda sull'asse x (0 = verso z-)"""
    P=[];S=[(0,.0,.055,.045),(.03,.0,.05,.04),(.05,0,.028,.028),(.07,0,.05,.034),(.13,0,.092,.045),(.18,.0,.1,.045),(.215,-.004,.075,.036),(.235,-.01,.036,.03),(.3,-.014,.032,.03),(.305,-.014,.0,.0)]
    f=lambda l,h,d:(x+(d*vx if vx else l)*s,y+h*s,z+(l if vx else -d)*s)
    for h,dz,a,b in S:P.append([f(a*math.cos(t),h,dz+b*math.sin(t)) for t in np.linspace(0,2*math.pi,15)])
    K.grid(col,P)
    for R0,yy in(((.052,.235),(.075,.225)) if due else ((.058,.235),)):
        Q=[]
        for t in np.linspace(0,2*math.pi,25):
            fr=max(0,math.sin(t));l=R0*1.0*math.cos(t);h=yy-.085*(R0/.055)*fr**1.5;d=.034*math.sin(t)+.022*fr;Q.append([f(l+g*math.cos(a)*math.cos(t),h+g*math.sin(a),d+g*math.cos(a)*math.sin(t)) for a in np.linspace(0,2*math.pi,6)])
        K.grid('oro',Q)
def bracc(x,y,z,R0,g,m='oro'):   # anelli e bracciali posati in piano
    K.grid(m,[[(x+(R0+g*math.cos(a))*math.cos(t),y+g+g*math.sin(a),z+(R0+g*math.cos(a))*math.sin(t)) for a in np.linspace(0,2*math.pi,6)] for t in np.linspace(0,2*math.pi,15)])
# armadi a vetrina lungo i lati: mobile sotto, ripiani di velluto illuminati sopra
for s in(-1,1):
    n='x-' if s>0 else 'x+';bx=lambda m,d0,d1,y0,y1,z0,z1,**k:K.box(m,*sorted((s*(W-.05-d0),s*(W-.05-d1))),y0,y1,z0,z1,**k)
    for i in range(3):
        a0=.75+i*1.72;a1=a0+1.62;bx('ebano',0,.5,0,.82,a0,a1,size=.4);bx('oro',.5,.51,.1,.12,a0+.08,a1-.08);bx('oro',.5,.51,.7,.72,a0+.08,a1-.08);[bx('oro',.5,.53,.38,.44,(a0+a1)/2+q-.02,(a0+a1)/2+q+.02) for q in(-.08,.08)]
        bx('velluto',0,.03,.82,2.4,a0,a1,size=.4);bx('ebano',0,.5,2.4,2.62,a0,a1,size=.4);bx('oro',.0,.52,2.38,2.4,a0,a1);bx('luce',.1,.42,2.374,2.38,a0+.12,a1-.12)
        for q in(a0,a1-.045):bx('ebano',0,.5,.82,2.4,q,q+.045);bx('oro',.5,.508,.82,2.4,q+.01,q+.035)
        for y in(.82,1.34,1.84):
            bx('velluto',.03,.46-.03*(y>1),y,y+.022,a0+.045,a1-.045,size=.4);bx('oro',.46-.03*(y>1),.47-.03*(y>1),y,y+.022,a0+.045,a1-.045)
            for j in range(4):
                z=a0+.25+j*.375;x=s*(W-.05-.24);k=(i+j+int(y*9))%4
                if k<3:busto(x,y+.022,z,-s,('nerov','avorio')[(i+int(y*2))%2],1.18,(.003,.0055,.009)[k],k==0)
                else:K.box('avorio',x-.09,x+.09,y+.022,y+.06,z-.1,z+.1);[bracc(x-.045+.09*(q%2),y+.06,z-.05+.1*(q//2),.024+.008*(q%2),.004,'oro' if q else 'argento') for q in range(4)]
# tavolo centrale con la teca
for z0_,z1_ in((2.1,4.3),):
    K.box('ebano',-.5,.5,0,.72,z0_,z1_,size=.4);K.box('oro',-.51,.51,.72,.74,z0_-.01,z1_+.01);K.box('velluto',-.49,.49,.74,.76,z0_+.01,z1_-.01,size=.4)
    for x in(-.5,.488):
        for z in(z0_,z1_-.012):K.box('oro',x,x+.012,.74,1.0,z,z+.012)
    for x in(-.5,.488):K.box('oro',x,x+.012,.99,1.002,z0_,z1_)
    for z in(z0_,z1_-.012):K.box('oro',-.5,.5,.99,1.002,z,z+.012)
    for i in range(5):
        z=z0_+.25+i*.43
        for s in(-1,1):K.box('avorio',s*.25-.16,s*.25+.16,.76,.772,z-.15,z+.15);giro_=[(s*.25+.1*math.cos(t),.776+.004,z+.115*math.sin(t)) for t in np.linspace(0,2*math.pi,25)];K.tube('oro',giro_,(.003,.005,.0075,.01,.013)[i],7);bracc(s*.25,.772,z,.035,.0035+.001*i,'argento' if (i+s)%3==0 else 'oro')
# banco con vassoio, specchio e bilancia
K.box('ebano',-2.5,2.5,0,.93,5.95,6.55,size=.4);K.box('oro',-2.51,2.51,.1,.12,5.94,5.95);K.box('oro',-2.51,2.51,.84,.86,5.94,5.95);K.box('marmoc',-2.56,2.56,.93,.97,5.9,6.6);fac(K,'fregio','z-',5.944,-1.6,1.6,.22,.76)
K.box('velluto',-.55,.35,.97,.99,6.0,6.4);[K.tube('oro',[(-.38+i*.2+.07*math.cos(t),.996,6.2+.13*math.sin(t)) for t in np.linspace(0,2*math.pi,25)],(.003,.005,.008,.012)[i],7) for i in range(4)]
K.box('oro',1.0,1.4,.97,.985,6.12,6.34);K.box('oro',1.02,1.38,1.0,1.5,6.27,6.3);fac(K,'specchio','z-',6.265,1.05,1.35,1.03,1.47);K.box('nero',-1.75,-1.3,.97,1.0,6.1,6.45);K.box('nero',-1.72,-1.33,1.06,1.34,6.4,6.43);fac(K,'schermo','z+',6.434,-1.7,-1.35,1.08,1.32);K.box('nero',-1.55,-1.5,.99,1.1,6.4,6.44)
for s in(-1,1):   # cancelletti ai lati del banco
    a,b=sorted((s*2.56,s*(W-.04)));K.box('ebano',a,b,.08,.93,6.14,6.2,size=.4);K.box('marmoc',a,b,.93,.97,6.1,6.24);K.box('oro',a+.1,b-.1,.2,.215,6.13,6.14);K.box('oro',a+.1,b-.1,.8,.815,6.13,6.14)
# fondo: scaffale degli orologi, insegna, cassaforte
fac(K,'insegna','z-',D-.05,-1.9,1.9,2.02,2.62);K.box('ebano',-3.9,.9,.9,1.9,D-.3,D-.04,size=.4);K.box('ebano',-3.9,.9,0,.9,D-.5,D-.04,size=.4)
for y in(.92,1.42):
    K.box('luce',-3.8,.8,y+.455,y+.462,D-.28,D-.2);fac(K,'orologi','z-',D-.303,-3.85,.85,y,y+.45)
K.box('ferro',1.7,2.9,0,1.5,D-.75,D-.05,size=.4);K.box('acciaio',1.78,2.82,.08,1.42,D-.79,D-.75,size=.4);cil(K,'ottone',(2.3,.8,D-.79),(2.3,.8,D-.9),.03,8);giro(K,'ottone',(2.3,.8,D-.89),.13,.014,20,6);[cil(K,'ottone',(2.3,.8,D-.89),(2.3+.17*math.cos(t),.8+.17*math.sin(t),D-.89),.009,6) for t in(.5,2.6,4.7)];K.box('ottone',2.0,2.08,1.02,1.12,D-.82,D-.79)
# lampadario di vetro di Murano
def lampadario(x,z,y):
    cil(K,'oro',(x,C,z),(x,y+.25,z),.01,5);K.lathe('vetroz',x,z,[(0,y-.16),(.03,y-.13),(.07,y-.05),(.09,y+.02),(.04,y+.1),(.06,y+.17),(.03,y+.25),(0,y+.27)],14)
    for i in range(8):
        t=i*math.pi/4;p=[(x+math.cos(t)*q,y+h,z+math.sin(t)*q) for q,h in((.05,.02),(.18,-.08),(.32,-.05),(.42,.05))];K.tube('vetroz',p,.012,6);q=p[-1];K.lathe('vetroz',q[0],q[2],[(.02,q[1]),(.055,q[1]+.02),(.06,q[1]+.03)],9);K.lathe('luce',q[0],q[2],[(0,q[1]+.02),(.022,q[1]+.03),(.028,q[1]+.07),(.012,q[1]+.12),(0,q[1]+.14)],8)
        t+=math.pi/8;p=[(x+math.cos(t)*q,y+h,z+math.sin(t)*q) for q,h in((.05,.1),(.15,.22),(.24,.2),(.28,.12))];K.tube('vetror' if i%2 else 'vetroz',p,.008,5);K.lathe('vetror',p[-1][0],p[-1][2],[(0,p[-1][1]-.06),(.03,p[-1][1]-.03),(.012,p[-1][1]),(0,p[-1][1])],8)
lampadario(0,3.2,2.35)
LG=[(0,2.35,3.2)]+[(s*(W-1.0),2.3,z) for s in(-1,1) for z in(1.6,3.3,5.0)]+[(0,2.75,6.2),(-1.5,2.6,7.1)]
for x in(-1.6,0,1.6):K.lathe('luce',x,6.1,[(0,C-.012),(.07,C-.012),(.07,C)],12);K.lathe('oro',x,6.1,[(.07,C-.02),(.09,C-.02),(.09,C)],12)
# ================= FACCIATE
K=BF=Kit(TILE);W=5.6;H=3.35
K.box('istria',-W/2,W/2,0,H,0,.08,size=.6)
for j in range(9):   # bugnato
    y0=.02+j*.355;y1=y0+.33;off=(j%2)*.35
    for a0,a1 in((-W/2,-1.05),(1.05,W/2)):
        xs=[a0]+[q for q in np.arange(a0+.35+off,a1-.2,.8)]+[a1]
        for u,v in zip(xs,xs[1:]):
            if y0<2.45 and y1>.95 and ((a0<0 and u<-1.35 and v>-2.5) or (a0>0 and u<2.35 and v>1.3)):continue
            K.box('istria',u+.012,v-.012,y0,min(y1,H),.05,.11,size=.7)
for s in(-1,1):K.box('istria',s*1.0-.14,s*1.0+.14,0,2.62,.04,.19,size=.5)
K.box('istria',-1.18,1.18,2.5,2.78,.04,.21,size=.5);fac(K,'porta','z+',.1,-.86,.86,.03,2.5);[K.box('ottone',x-.03,x+.03,0,2.5,.08,.15) for x in(-.86,0,.86)];[K.box('ottone',s*.14-.018,s*.14+.018,.95,1.45,.14,.2) for s in(-1,1)]
# finestra con l'inferriata e bancomat
K.box('istria',-2.55,-1.3,.86,.98,.05,.2,size=.5);K.box('istria',-2.55,-1.3,2.42,2.54,.05,.2,size=.5);[K.box('istria',x-.06,x+.06,.98,2.42,.05,.17,size=.5) for x in(-2.49,-1.36)];fac(K,'finestra','z+',.09,-2.43,-1.42,.98,2.42)
[K.box('ferro',-2.4+i*.139-.009,-2.4+i*.139+.009,.98,2.42,.13,.148) for i in range(1,7)];[K.box('ferro',-2.43,-1.42,y,y+.02,.128,.15) for y in(1.3,1.7,2.1)]
K.box('blub',1.32,2.38,.62,2.3,.05,.15);fac(K,'atm','z+',.155,1.5,2.2,.72,1.96);K.box('ferro',1.54,2.16,1.02,1.05,.15,.27);fac(K,'bancomat','z+',.155,1.36,2.34,2.0,2.26)
K.box('blub',-W/2,W/2,2.82,3.3,.08,.2);fac(K,'scrittab','z+',.205,-W/2,W/2,2.84,3.28);K.box('ottone',-W/2,W/2,2.79,2.82,.06,.23);K.box('ottone',-W/2,W/2,3.3,3.34,.06,.23)
K.box('bianco',2.44,2.62,2.5,2.62,.1,.36);K.box('rosso',-2.72,-2.5,2.5,2.66,.1,.24)
K=GF=Kit(TILE);W=4.;H=3.05
K.box('ebano',-W/2,W/2,0,H,0,.05,size=.5);fac(K,'vetrg1','z+',.08,-W/2+.14,-.6,.62,2.32);fac(K,'vetrg2','z+',.08,.6,W/2-.14,.62,2.32);fac(K,'portag','z+',.07,-.48,.48,.04,2.32)
for x in(-W/2+.07,-.54,.54,W/2-.07):K.box('ebano',x-.07,x+.07,0,2.4,.05,.17,size=.3);K.box('oro',x-.035,x+.035,.3,2.2,.17,.176)
for a0,a1 in((-W/2+.14,-.6),(.6,W/2-.14)):K.box('ebano',a0,a1,0,.62,.05,.16,size=.3);K.box('oro',a0+.1,a1-.1,.14,.155,.16,.166);K.box('oro',a0+.1,a1-.1,.47,.485,.16,.166);[K.box('oro',q,q+.015,.14,.485,.16,.166) for q in(a0+.1,a1-.115)];K.box('oro',a0,a1,.62,.64,.05,.175);K.box('oro',a0,a1,2.3,2.32,.05,.175)
K.box('ebano',-W/2-.03,W/2+.03,2.4,2.92,.04,.21,size=.4);fac(K,'scrittag','z+',.214,-W/2,W/2,2.44,2.88);K.box('oro',-W/2-.05,W/2+.05,2.38,2.4,.04,.24);K.box('oro',-W/2-.05,W/2+.05,2.92,2.95,.04,.24);K.box('oro',.36,.4,.95,1.35,.08,.14)
for x in(-1.2,1.2):K.tube('oro',[(x,2.92,.12),(x,3.08,.2),(x,3.1,.32),(x,3.04,.42)],.014,6);K.box('ebano',x-.09,x+.09,2.97,3.04,.36,.5)
# ================= immagini
def I_(w,h,bg):im=Image.new('RGB',(w,h),bg);return im,ImageDraw.Draw(im)
def wp(im,q=86):return tex.webp(np.asarray(im,np.float32),q)
FS=lambda s,b=1:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif'+('-Bold' if b else '')+'.ttf',s)
def tx():
    o={};q=np.random.RandomState(4);ORO=(222,176,84)
    s=np.asarray(tex.stone(512),np.float32)[...,:3];s=s/s.mean((0,1));o['istria']=tex.webp(np.clip(s*np.array((222,214,196)),0,255),82)
    Y,X=np.mgrid[0:512,0:512];n1=tex.noise(512,512,6,5,3);n2=tex.noise(512,512,5,4,8);v=np.exp(-np.abs(n1-n2)*34);k=((X//256+Y//256)%2)[...,None]
    a=np.array((226,214,190))*(1-.16*v[...,None])*(.95+.1*n1[...,None]);b=np.array((54,84,72))*(1+.75*v[...,None])*(.86+.28*n2[...,None]);m=np.where(k==0,a,b);e=np.minimum(X%256,Y%256);m=m*np.where(e<3,.72,1)[...,None];o['marmo']=tex.webp(np.clip(m,0,255),84)
    o['marmov']=tex.webp(np.clip(np.array((40,78,64))*(1+1.1*v[...,None])*(.8+.4*n2[...,None]),0,255),82)
    e=np.minimum(np.minimum(X%256,255-X%256),np.minimum(Y%256,255-Y%256));m=np.where((e<14)[...,None],np.array((214,200,170)),np.where((e<22)[...,None],np.array((196,154,78)),np.where((e<60)[...,None],np.array((226,216,192)),np.array((206,194,166)))));d=np.hypot(X%256-128,Y%256-128);m=np.where((np.abs(d-30)<4)[...,None],np.array((200,158,82)),m);o['cass']=tex.webp(m,84)
    w=tex.wood(512);w=w/w.mean((0,1));o['legno']=tex.webp(np.clip((1+(w-1)*.7)*np.array((120,72,42)),0,255),82);o['ebano']=tex.webp(np.clip((1+(w-1)*.7)*np.array((44,32,28)),0,255),80);p=np.clip((1+(w-1)*.6)*np.array((122,80,50))*np.where((Y%64)<2,.55,1)[...,None]*(1+.09*np.sin(Y//64*3.1))[...,None],0,255);o['parq']=tex.webp(p,82)
    n=tex.noise(256,256,64,2,5);o['acciaio']=tex.webp(np.clip(np.array((150,156,164))*(.9+.2*np.repeat(n[:,:1],256,1))[...,None]*(.96+.08*n[...,None]),0,255),82)
    im,d=I_(256,256,(18,62,54))
    for cx in(0,128,256):
        for cy in(0,128,256):
            for ox_,oy_ in((0,0),(64,64)):
                x,y=cx+ox_,cy+oy_;c=(28,84,72)
                for t in range(6):a=t*math.pi/3;d.ellipse((x+16*math.cos(a)-9,y+16*math.sin(a)-9,x+16*math.cos(a)+9,y+16*math.sin(a)+9),fill=c)
                d.ellipse((x-7,y-7,x+7,y+7),fill=(150,122,62));d.line((x,y+22,x,y+44),fill=c,width=4)
    o['damasco']=wp(im,84)
    n=tex.noise(256,256,90,2,2);o['velluto']=tex.webp(np.clip(np.array((92,16,34))*(.86+.3*n[...,None]),0,255),78);o['tappeto']=tex.webp(np.clip(np.array((112,20,32))*(.86+.3*n[...,None]),0,255),78)
    im,d=I_(512,512,(120,126,134));[(d.rectangle((i*64+3,j*51+3,i*64+60,j*51+48),fill=(164+int(q.randint(-8,8)),)*3,outline=(96,100,108),width=2),d.ellipse((i*64+44,j*51+20,i*64+53,j*51+29),fill=(196,160,82)),d.rectangle((i*64+10,j*51+10,i*64+32,j*51+19),fill=(222,214,190))) for i in range(8) for j in range(10)];o['cassette']=wp(im)
    for i in range(3):im,d=I_(256,62,(58,34,22));d.rectangle((3,3,252,58),outline=ORO,width=2);d.text((128,31),'SPORTELLO %d'%(i+1),font=FS(26),fill=(236,198,112),anchor='mm');o['num%d'%(i+1)]=wp(im,90)
    im,d=I_(192,112,(16,34,62));d.rectangle((10,10,182,30),fill=(40,84,140));[d.rectangle((10,40+j*13,10+q.randint(80,170),47+j*13),fill=(120,160,200)) for j in range(5)];o['schermo']=wp(im)
    def leone(d,x,y,s,c):   # marchio inventato: tre onde e un sole
        d.ellipse((x-s*.34,y-s*.5,x+s*.34,y+s*.18),fill=c);[d.arc((x-s*.7+k*s*.35,y+s*(.02+.2*j),x-s*.3+k*s*.35,y+s*(.32+.2*j)),200 if (k+j)%2 else 20,340 if (k+j)%2 else 160,fill=c,width=max(2,int(s*.07))) for k in range(4) for j in range(2)]
    im,d=I_(1024,170,(30,58,50));d.rectangle((5,5,1018,164),outline=ORO,width=4);leone(d,96,84,82,(236,198,112));d.text((560,72),'BANCA DELLA LAGUNA',font=FS(62),fill=(240,204,120),anchor='mm');d.text((560,130),'V E N E Z I A',font=FS(24),fill=(220,206,170),anchor='mm');o['targa']=wp(im,90)
    im,d=I_(200,200,(30,58,50));d.ellipse((6,6,194,194),fill=(246,242,230),outline=(196,152,70),width=9);[d.line((100+74*math.cos(t*math.pi/6),100+74*math.sin(t*math.pi/6),100+84*math.cos(t*math.pi/6),100+84*math.sin(t*math.pi/6)),fill=(30,30,30),width=5) for t in range(12)];d.line((100,100,66,72),fill=(20,20,20),width=8);d.line((100,100,142,54),fill=(20,20,20),width=5);o['orologio']=wp(im)
    im,d=I_(256,490,(34,62,102));d.rectangle((14,14,242,60),fill=(20,38,70));d.text((128,37),'BANCOMAT',font=FN(1,28),fill=(255,255,255),anchor='mm');d.rectangle((34,80,222,226),fill=(12,18,26));d.rectangle((42,88,214,218),fill=(40,120,190));d.text((128,132),'BENVENUTO',font=FN(1,20),fill=(255,255,255),anchor='mm');d.text((128,170),'Inserisci la carta',font=FN(0,14),fill=(220,240,255),anchor='mm');d.rectangle((52,250,130,262),fill=(20,20,24));d.rectangle((52,246,130,250),fill=(90,230,120));[d.rounded_rectangle((48+i*32,290+j*27,74+i*32,312+j*27),4,fill=(206,210,216)) for i in range(3) for j in range(4)];[d.rounded_rectangle((150,290+j*27,206,312+j*27),4,fill=c) for j,c in enumerate(((200,40,40),(230,190,40),(40,160,80)))];d.rectangle((40,424,216,446),fill=(14,16,20));d.rectangle((40,420,216,424),fill=(150,156,164));o['atm']=wp(im,88)
    im,d=I_(256,68,(24,60,120));d.text((128,34),'BANCOMAT',font=FN(1,34),fill=(255,255,255),anchor='mm');o['bancomat']=wp(im,88)
    def pos(t1,t2,t3,c,f):
        im,d=I_(256,358,c);f(d);d.rectangle((0,236,256,358),fill=(250,248,242));d.text((128,268),t1,font=FN(1,26),fill=c,anchor='mm');d.text((128,300),t2,font=FN(1,22),fill=(40,44,50),anchor='mm');d.text((128,332),t3,font=FN(0,13),fill=(90,94,100),anchor='mm');return wp(im,86)
    def casa(d):d.rectangle((62,110,194,236),fill=(232,190,140));d.polygon([(46,112),(128,46),(210,112)],fill=(188,78,48));[d.rectangle((x,136,x+28,172),fill=(60,96,76)) for x in(80,148)];d.rectangle((112,184,144,236),fill=(110,64,38))
    def barca(d):d.ellipse((170,30,220,80),fill=(255,214,110));d.polygon([(36,166),(220,166),(196,204),(62,204)],fill=(250,250,250));d.rectangle((96,132,160,166),fill=(70,150,210));[d.arc((i*44-10,196,i*44+44,226),20,160,fill=(190,226,246),width=5) for i in range(6)]
    def porc(d):d.ellipse((58,84,196,184),fill=(244,160,176));d.ellipse((170,104,220,150),fill=(244,160,176));d.rectangle((86,170,104,206),fill=(228,138,156));d.rectangle((150,170,168,206),fill=(228,138,156));d.ellipse((190,118,198,126),fill=(30,20,24));d.rectangle((108,80,146,88),fill=(120,50,66));d.ellipse((106,36,146,76),fill=(240,200,90),outline=(190,140,40),width=4)
    o['poster1']=pos('MUTUO CASA','anche al terzo piano','senza ascensore',(30,92,130),casa);o['poster2']=pos('PRESTITO BARCA','motore compreso','chiedi allo sportello',(24,84,150),barca);o['poster3']=pos('CONTO LAGUNA','risparmia un po’','alla volta',(40,120,90),porc)
    # strada vista dai vetri
    im,d=I_(410,256,(196,214,230));x=0
    while x<410:b=int(q.randint(70,130));c=[(204,142,92),(222,186,128),(196,110,88),(228,206,172)][q.randint(4)];h=int(q.randint(0,40));d.rectangle((x,h,x+b,196),fill=c);[d.rectangle((x+14+k*34,h+26+j*56,x+30+k*34,h+56+j*56),fill=(70,84,78)) for k in range(b//34) for j in range(3)];x+=b
    d.rectangle((0,196,410,256),fill=(182,176,166));o['strada']=wp(im.filter(ImageFilter.GaussianBlur(2.2)))
    im,d=I_(1024,86,(22,48,86));leone(d,52,40,42,(236,198,112));d.text((540,43),'BANCA  DELLA  LAGUNA',font=FS(50),fill=(242,206,122),anchor='mm');o['scrittab']=wp(im,90)
    im,d=I_(256,372,(44,60,72));[d.line((0,y,256,y),fill=(56+y//8,74+y//8,88+y//8)) for y in range(372)];d.rectangle((0,250,256,372),fill=(70,74,72));d.polygon([(20,372),(90,0),(130,0),(60,372)],fill=(96,118,134));d.polygon([(160,372),(220,0),(236,0),(176,372)],fill=(92,112,128));[(d.rectangle((s,120,s+74,164),fill=(240,240,236)),d.text((s+37,142),t,font=FN(1,11),fill=(30,60,100),anchor='mm')) for s,t in((26,'SPINGERE'),(156,'APERTO'))];o['porta']=wp(im)
    im,d=I_(200,286,(58,70,80));[d.line((0,y,200,y),fill=(150-y//4,140-y//4,120-y//5)) for y in range(286)];d.rectangle((30,120,170,286),fill=(72,60,48));d.rectangle((60,40,140,100),fill=(246,226,170));o['finestra']=wp(im.filter(ImageFilter.GaussianBlur(3)))
    # gioielleria
    def velv(w,h):a=np.ones((h,w,3))*np.array((78,12,30));y=np.linspace(1.5,.75,h)[:,None,None];return Image.fromarray(np.uint8(np.clip(a*y*(1+.05*q.randn(h,w,1)),0,255)))
    def collana(d,x,y,r,g):
        for dx in range(26):
            t=math.pi*(dx/25);px=x-r*math.cos(t);py=y+r*1.25*math.sin(t)**1.3;k=.7+.3*((dx*7)%4)/3;d.ellipse((px-g,py-g,px+g,py+g),fill=tuple(int(v*k) for v in(250,206,104)))
    def vetg(seed):
        q2=np.random.RandomState(seed);im=velv(400,512);d=ImageDraw.Draw(im);d.rectangle((0,0,400,16),fill=(255,244,214))
        for i,(x,y,s) in enumerate(((100,120,1),(290,110,1.1),(195,250,1.25),(70,330,.9),(325,330,.95))):
            c=(238,230,214) if (i+seed)%2 else (26,22,26);d.ellipse((x-62*s,y+30*s,x+62*s,y+170*s),fill=c);d.polygon([(x-24*s,y-40*s),(x+24*s,y-40*s),(x+30*s,y+60*s),(x-30*s,y+60*s)],fill=c);collana(d,x,y+20*s,36*s,(2,3,5,4,7)[(i+seed)%5]*s);
            if i%2:collana(d,x,y+20*s,52*s,3*s)
        for i in range(8):x=30+i*49;d.rectangle((x-18,452,x+18,496),fill=(236,226,206));d.ellipse((x-9,460,x+9,478),outline=(236,190,90),width=4);d.polygon([(x-5,460),(x,452),(x+5,460),(x,466)],fill=((210,240,255),(230,60,80),(70,200,130))[q2.randint(3)])
        mk=Image.new('L',(400,512),0);ImageDraw.Draw(mk).polygon([(30,512),(190,0),(250,0),(90,512)],fill=26);im.paste(Image.new('RGB',(400,512),(255,255,255)),(0,0),mk);return wp(im,86)
    o['vetrg1']=vetg(1);o['vetrg2']=vetg(4)
    im,d=I_(200,476,(40,30,28));[d.line((16,y,184,y),fill=(150-y//6,122-y//6,86-y//8)) for y in range(16,460)];d.rectangle((16,16,184,460),outline=ORO,width=4);d.rectangle((52,190,148,232),fill=(40,24,24),outline=ORO,width=2);d.text((100,211),'APERTO',font=FS(17),fill=(240,204,120),anchor='mm');o['portag']=wp(im)
    im,d=I_(1024,113,(26,18,18));d.text((512,56),'G I O I E L L E R I A',font=FS(64),fill=(240,200,108),anchor='mm');[d.polygon([(x-22,50),(x,24),(x+22,50),(x,92)],fill=(236,196,104)) for x in(70,954)];o['scrittag']=wp(im,90)
    im,d=I_(640,101,(26,18,18));d.rectangle((4,4,635,96),outline=ORO,width=3);d.text((320,50),'ORO  E  PREZIOSI',font=FS(46),fill=(240,200,108),anchor='mm');o['insegna']=wp(im,90)
    im,d=I_(640,108,(40,28,24));d.rectangle((4,4,635,103),outline=ORO,width=3);[(d.arc((60+i*80,30,140+i*80,82),200 if i%2 else 20,340 if i%2 else 160,fill=ORO,width=5),d.ellipse((92+i*80,48,108+i*80,64),fill=(236,196,104))) for i in range(6)];o['fregio']=wp(im,86)
    im,d=I_(128,188,(200,214,222));[d.line((0,y,128,y),fill=(226-y//3,232-y//3,236-y//4)) for y in range(188)];d.polygon([(10,188),(80,0),(110,0),(40,188)],fill=(244,248,250));o['specchio']=wp(im)
    im=velv(1024,98);d=ImageDraw.Draw(im)
    for i in range(20):x=28+i*51;c=((210,214,220),(232,190,96),(60,64,72))[i%3];d.rectangle((x-8,14,x+8,84),fill=((70,40,26),(24,24,28),(150,154,160))[(i//2)%3]);d.ellipse((x-19,30,x+19,68),fill=c);d.ellipse((x-14,35,x+14,63),fill=((250,250,246),(20,36,70),(24,60,48))[i%3]);d.line((x,49,x+6,40),fill=(200,160,80),width=2);d.line((x,49,x-7,46),fill=(200,160,80),width=2)
    o['orologi']=wp(im,88)
    return o
if __name__=='__main__':
    RB=finish(BI,.75);RP=finish(PO,1);RG=finish(GI,.7);FB=finish(BF,2);FG=finish(GF,2);cnt=lambda R_:sum(len(d['F']) for d in R_.values());print({k:cnt(v) for k,v in dict(banca=RB,porta=RP,gioie=RG,fb=FB,fg=FG).items()})
    if 'pav' in RB:RB['marmo']=RB.pop('pav')
    RG['parq']=RG.pop('pav')
    if '--svelto' in sys.argv:
        for R_ in(RB,RP,RG):
            for d in R_.values():d['E']=np.ones((len(d['V']),3))*.9
    else:
        emis(RB,ray_of([(RB,0)]),[(x,3.1,z) for x,z in LB]+[(VX,2.3,D_) for D_ in(12.2,13.4)],True,72,.5);emis(RG,ray_of([(RG,0)]),LG,True,72,.5)
        for d in RP.values():d['E']=np.ones((len(d['V']),3))*(.75+.25*np.clip(-d['N'][:,2:3],0,1)+.12*np.clip(d['N'][:,1:2],-1,1))
    T_=tx();L=lambda *a:tuple((c/255)**2.2 for c in a)
    col=dict(muro=L(238,228,206),ferro=L(78,82,90),ottone=L(212,166,84),oro=L(240,190,82),bianco=L(244,242,236),luce=(1,.95,.82),zerbino=L(58,54,52),marmoc=L(230,218,196),pelle=L(96,34,28),foglia=L(58,122,62),rosso=L(178,28,36),nero=L(30,32,36),verdeb=L(76,136,92),soffo=L(236,226,204),nerov=L(30,26,32),avorio=L(238,228,210),argento=L(214,220,228),vetroz=L(206,226,236),vetror=L(222,92,110),blub=L(26,54,98))
    G=('strada','luce','schermo','atm')
    for f,NP,un in(('banca-dentro.glb',[('dentro',RB),('porta',RP)],True),('gioie-dentro.glb',[('dentro',RG)],True),('banca-fuori.glb',[('fuori',FB)],False),('gioie-fuori.glb',[('fuori',FG)],False)):
        lu=lambda m,d:(np.ones_like(d['E']) if m in G else np.clip(1-np.exp(-2.1*d['E']),.02,1)) if un else np.ones((len(d['V']),3))
        im=[k for k in T_ if any(k in R_ for _,R_ in NP)];mats=[];ix={};nodi=[];ex=lambda:dict(doubleSided=True,**({'extensions':dict(KHR_materials_unlit={})} if un else {}))
        def mat(m):
            if m not in ix:ix[m]=len(mats);mats.append((m,im.index(m) if m in im else None,(1,1,1),ex()))
            return ix[m]
        for n,R_ in NP:
            p=[];V=[];N=[];Fa=[];Co=[];o=0
            for m,d in R_.items():
                if m in T_:p.append((mat(m),d['V'],None if un else d['N'],d['U'],(lu(m,d)*65535).astype(np.uint16),d['F']))
                else:
                    if m not in col:raise SystemExit('manca il colore '+m)
                    V.append(d['V']);N.append(d['N']);Fa.append(d['F']+o);o+=len(d['V']);Co.append(lu(m,d)*np.array(col[m]))
            p.append((mat('tinte'),np.concatenate(V),None if un else np.concatenate(N),None,(np.clip(np.concatenate(Co),0,1)*65535).astype(np.uint16),np.concatenate(Fa)));nodi.append((n,p))
        glb(f,nodi,mats,[T_[k] for k in im]);print(f,round(os.path.getsize(f)/1e6,2),'MB',len(mats),'materiali')
