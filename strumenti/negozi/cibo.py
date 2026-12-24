# «Trattoria» e «Bar» (nomi generici, nessun locale vero): due facciate, due interni e i piatti, uguali per tutti i punti di gtvenice/locali.json.
# Origine = centro della porta sul filo della facciata; DENTRO z verso il fondo, x a sinistra entrando. Tavoli e solidi uguali in `NEG.trat` / `NEG.bar` e `LOC_T` di gtvenice.js. Uso: python3 cibo.py
exec(open('soldi.py').read().split('# ================= BANCA: interno')[0])
TILE.update(semi=2.2,perl=1.2,matt=1.6,quad=.42,piast=.8,travi=1.4)
RJ=np.random.RandomState(8)
def sedia(K,x,z,s,leg='legno',sed='paglia'):   # s = +1 schienale verso z+, -1 verso z-
    K.box(sed,x-.2,x+.2,.42,.46,z-.2,z+.2)
    for a in(-.18,.18):
        for b in(-.18,.18):K.box(leg,x+a-.018,x+a+.018,0,.42,z+b-.018,z+b+.018)
        K.box(leg,x+a-.018,x+a+.018,.42,.9,z+s*.18-.018,z+s*.18+.018)
    for y in(.56,.7,.84):K.box(leg,x-.18,x+.18,y,y+.05,z+s*.18-.012,z+s*.18+.012)
def calice(K,x,y,z,h=.15,m='vetroc',vino=None):
    K.lathe(m,x,z,[(.03,y+.001),(.028,y+.004),(.004,y+.008),(.004,y+h*.45),(.026,y+h*.62),(.031,y+h*.8),(.025,y+h)],10)
    if vino:K.lathe(vino,x,z,[(0,y+h*.47),(.024,y+h*.62),(.028,y+h*.74),(0,y+h*.74)],10)
def piatto(K,x,y,z,r=.12,m='bianco'):K.lathe(m,x,z,[(0,y+.004),(r*.6,y+.004),(r,y+.016),(r,y+.02),(r*.6,y+.009),(0,y+.008)],20)
def apparec(K,x,y,z,s):   # un coperto: s = lato di chi siede
    piatto(K,x,y,z+s*.24,.115);K.box('ferro',x+.15,x+.162,y,y+.004,z+s*.24-.09,z+s*.24+.09);K.box('ferro',x-.162,x-.15,y,y+.004,z+s*.24-.09,z+s*.24+.09);calice(K,x+.17,y,z+s*.07)
def lampada(K,x,z,C,y,m):cil(K,'ferro',(x,C,z),(x,y+.18,z),.008,5);K.lathe(m,x,z,[(.03,y+.2),(.07,y+.17),(.2,y+.02),(.205,y),(.19,y),(.06,y+.14),(0,y+.15)],18);K.lathe('luce',x,z,[(0,y+.12),(.03,y+.1),(.045,y+.05),(.03,y+.01),(0,y)],10)
# ================= TRATTORIA: interno 10 x 10 m
W,D,C=5.,10.,3.25;K,w=base(W,D,C,'muro','travi');TI=K;T2=[(-3.55,2.3),(-3.55,4.6),(-3.55,6.9),(3.55,2.3),(3.55,4.6),(3.55,6.9),(0,3.3),(0,5.9)]
w((-W,0),(-W,D));w((W,0),(W,D));w((-W,D),(W,D));w((-W,0),(-2.2,0));w((2.2,0),(W,0));w((-2.2,0),(2.2,0),2.4,C)
for a0,a1 in((-2.2,-.6),(.6,2.2)):w((a0,0),(a1,0),0,.8);fac(K,'strada','z+',0,a0,a1,.8,2.4)
fac(K,'strada','z+',0,-.54,.54,.05,2.34);[K.box('legno',x-.04,x+.04,0,2.42,-.02,.09) for x in(-2.2,-.58,.58,2.2)];K.box('legno',-2.24,2.24,2.36,2.46,-.02,.1);K.box('zerbino',-.8,.8,0,.012,.2,1.1)
for x0,x1,q0,q1 in((-W,-W+.04,0,D),(W-.04,W,0,D),(-W,-2.24,0,.04),(2.24,W,0,.04)):K.box('perl',x0,x1,0,1.05,q0,q1,size=.5);K.box('legno',x0-.015,x1+.015,1.05,1.1,q0-.015,q1+.015)
for z in(1.3,3.,4.7,6.4,8.1):K.box('trave',-W,W,C-.24,C,z-.1,z+.1,size=.5)
def tavolo(K,x,z,q=.42,tov='quad',lib=True):
    K.box('legno',x-.04,x+.04,0,.7,z-.04,z+.04);K.box('legno',x-.26,x+.26,0,.04,z-.04,z+.04);K.box('legno',x-.04,x+.04,0,.04,z-.26,z+.26);y=.745
    K.poly(tov,[(x-q,z-q),(x+q,z-q),(x+q,z+q),(x-q,z+q)],fr=lambda u,v:(u,y,v),uv=lambda u,v:(u/.42,v/.42),to=(x,99,z))
    for n,c in(('x+',x+q),('x-',x-q)):fac(K,tov,n,c,z-q,z+q,y-.2,y,(0,0,2,.47))
    for n,c in(('z+',z+q),('z-',z-q)):fac(K,tov,n,c,x-q,x+q,y-.2,y,(0,0,2,.47))
    return y
for i,(x,z) in enumerate(T2):
    y=tavolo(K,x,z);[sedia(K,x,z+s*.68,s) for s in(-1,1)];[apparec(K,x,y,z,s) for s in(-1,1)]
    K.lathe('verdeb',x-.24,z,[(0,y),(.036,y),(.038,y+.13),(.014,y+.19),(.013,y+.25),(0,y+.25)],10);K.lathe('bianco',x+.02,z,[(.03,y),(.034,y+.02),(.012,y+.03),(.011,y+.12),(0,y+.12)],10);K.lathe('luce',x+.02,z,[(0,y+.12),(.007,y+.135),(0,y+.155)],6)
# quadri di Venezia alle pareti, specchio, attaccapanni
for i,(s,z) in enumerate(((1,3.45),(1,5.75),(-1,3.45),(-1,5.75))):
    c=s*(W-.03);K.box('oro',*sorted((c,c-s*.035)),1.42,2.24,z-.58,z+.58);fac(K,'quadro%d'%(i+1),'x-' if s>0 else 'x+',c-s*.038,z-.53,z+.53,1.47,2.19)
# fondo: passavivande con la cucina, credenza dei vini
K.box('perl',-W,3.4,0,1.02,8.25,8.75,size=.5);K.box('marmoc',-W,3.45,1.02,1.07,8.18,8.82);K.box('legno',3.4,W,.05,1.0,8.4,8.46,size=.4);K.box('trave',-W,W,2.5,2.72,8.3,8.7,size=.5);w((-W,8.32),(W,8.32),2.72,C)
[K.box('trave',x-.07,x+.07,1.07 if x<3.4 else 0,2.5,8.42,8.58) for x in(-4.93,3.42,4.93)];fac(K,'cucina','z-',8.295,-1.7,1.7,2.74,3.18)
fac(K,'piast','z-',D-.02,-W,W,0,C-.3,(0,0,12.5,3.7));K.box('acciaio',-3.4,2.0,0,.9,D-.75,D-.03,size=.5);K.box('ferro',-1.4,.4,.9,.93,D-.7,D-.1);[K.lathe('ferro',x,D-.42,[(.1,.93),(.11,.95),(.09,.95)],12) for x in(-1.1,-.6,0)]
K.lathe('acciaiot',-1.1,D-.42,[(0,.96),(.13,.96),(.14,1.16),(.13,1.16),(.12,.99),(0,.99)],16);K.lathe('rame',-.1,D-.42,[(0,.96),(.12,.96),(.15,1.02),(.14,1.02),(.11,.98),(0,.98)],16)
K.poly('acciaio',[(-1.7,2.0),(.7,2.0),(.4,2.6),(-1.4,2.6)],fr=lambda u,v:(u,v,D-.75+(v-2)*.7),to=(0,2,-9));K.box('acciaio',-1.7,.7,1.92,2.0,D-.76,D-.03,size=.5)
cil(K,'ferro',(1.0,2.1,D-.3),(3.2,2.1,D-.3),.012,6)
for i in range(6):x=1.15+i*.36;r=.1+.03*(i%3);cil(K,'ferro',(x,2.1,D-.3),(x,2.0-r*0,D-.3),.005,4);K.grid('rame',[[(x+q*math.cos(t),1.98-r+q*math.sin(t),D-.3-d) for t in np.linspace(0,2*math.pi,17)] for q,d in((.001,.0),(r,.0),(r,.05))])
for i in range(5):piatto(K,-4.4,1.07+i*.022,8.5,.13)
for i in range(3):piatto(K,-3.95,1.07+i*.022,8.5,.12)
K.lathe('ottone',2.9,8.42,[(.05,1.07),(.055,1.09),(.035,1.13),(.008,1.14),(.008,1.15),(0,1.15)],12)
for x0,x1 in((3.7,4.9),):
    K.box('legno',x0,x1,.0,2.3,D-.4,D-.36,size=.4)
    for y in(.3,.75,1.2,1.65,2.1):
        K.box('legno',x0,x1,y-.03,y,D-.62,D-.36,size=.4)
        for i in range(9):x=x0+.09+i*.128;K.lathe(('verdeb','vinor','nero')[(i*5+int(y*9))%3],x,D-.5,[(0,y),(.036,y),(.037,y+.18),(.013,y+.25),(.012,y+.31),(0,y+.31)],8)
LT=[(x,2.05,z) for x,z in T2]+[(-2.5,2.4,8.5),(.5,2.4,8.5),(-.5,1.9,9.4)]
for x,_,z in LT[:8]:lampada(K,x,z,C-(.24 if min(abs(z-q) for q in(1.3,3.,4.7,6.4,8.1))<.1 else 0),1.95,'vinor')
for x in(-2.5,.5):lampada(K,x,8.5,2.5,2.2,'nero')
# ================= BAR: interno 7,6 x 8 m
W,D,C=3.8,8.,3.05;K,w=base(W,D,C,'muro','travi');BR=K;BT=[(-2.55,2.1),(2.55,2.1),(-2.55,4.0),(2.55,4.0)]
w((-W,0),(-W,D));w((W,0),(W,D));w((-W,D),(W,D));w((-W,0),(-1.7,0));w((1.7,0),(W,0));w((-1.7,0),(1.7,0),2.4,C)
for a0,a1 in((-1.7,-.56),(.56,1.7)):w((a0,0),(a1,0),0,.8);fac(K,'strada','z+',0,a0,a1,.8,2.4)
fac(K,'strada','z+',0,-.5,.5,.05,2.34);[K.box('verdel',x-.04,x+.04,0,2.42,-.02,.09) for x in(-1.7,-.54,.54,1.7)];K.box('verdel',-1.74,1.74,2.36,2.46,-.02,.1);K.box('zerbino',-.7,.7,0,.012,.2,1.0)
for x0,x1,q0,q1 in((-W,-W+.04,0,D),(W-.04,W,0,D),(-W,-1.74,0,.04),(1.74,W,0,.04)):K.box('perl',x0,x1,0,1.2,q0,q1,size=.5);K.box('legno',x0-.03,x1+.03,1.2,1.24,q0-.03,q1+.03)
for z in(1.2,3.,4.8,6.6):K.box('trave',-W,W,C-.2,C,z-.09,z+.09,size=.5)
def botte(x,z):
    P=[(.24,0),(.29,.2),(.315,.45),(.29,.72),(.24,.92),(0,.92)];K.lathe('legno',x,z,P,18);[K.lathe('ferro',x,z,[(r,y),(r+.008,y),(r+.012,y+.045),(r,y+.045)],18) for r,y in((.262,.08),(.296,.24),(.306,.6),(.262,.8))];K.lathe('trave',x,z,[(0,.92),(.36,.92),(.36,.96),(0,.96)],22)
def sgab(x,z):K.lathe('legno',x,z,[(0,.68),(.17,.68),(.175,.7),(.165,.73),(0,.73)],14);[cil(K,'legno',(x+.1*a,.69,z+.1*b),(x+.17*a,0,z+.17*b),.014,5) for a in(-1,1) for b in(-1,1)];K.lathe('ferro',x,z,[(.17,.25),(.18,.25),(.18,.262),(.17,.262)],14)
for i,(x,z) in enumerate(BT):botte(x,z);sgab(x+(.62 if x<0 else -.62)*0,z+.68);calice(K,x+.12,.96,z+.1,.16,vino=('spritz','vinor','spritz','birra')[i]);calice(K,x-.13,.96,z-.08,.16,vino=('vinor','spritz','birra','spritz')[i]);piatto(K,x,.96,z-.02,.08)
# banco: pietra e legno, vetrina dei cicchetti, spina, macchina del caffè dietro
K.box('verdel',-W,W,0,1.02,5.55,6.15,size=.5);K.box('marmoc',-W,W,1.02,1.08,5.45,6.2);K.tube('ottone',[(-W+.02,.2,5.42),(W-.02,.2,5.42)],.022,8);[K.box('ottone',x-.012,x+.012,0,.2,5.41,5.55) for x in(-3,-1,1,3)]
for i in range(6):K.box('legnoc',-W+.12+i*1.25,-W+1.2+i*1.25,.32,.92,5.535,5.55,size=.4)
a,b=-3.3,-.3
for y in(1.08,1.3):K.box('acciaiot',a,b,y,y+.015,5.7,6.1)
for x in(a,b-.015):[K.box('ottone',x,x+.015,1.08,1.52,z,z+.015) for z in(5.62,6.1)]
K.box('ottone',a,b,1.505,1.52,5.62,5.635);K.box('ottone',a,b,1.505,1.52,6.1,6.115);K.box('luce',a+.05,b-.05,1.49,1.5,5.9,5.95)
def cicch(x,y,z,k):
    K.box('panec',x-.035,x+.035,y,y+.016,z-.025,z+.025);c=('bianco','salm','rosso','verdeb','uovo')[k%5];K.lathe(c,x,z,[(0,y+.016),(.027,y+.018),(.026,y+.032),(.01,y+.045),(0,y+.046)],8);K.box('verdeb' if k%2 else 'rosso',x-.006,x+.006,y+.044,y+.054,z-.006,z+.006)
for r,(y,z0) in enumerate(((1.095,5.78),(1.095,5.98),(1.315,5.8),(1.315,5.99))):
    for v in range(5):
        xc=a+.33+v*.585;K.box('bianco',xc-.25,xc+.25,y,y+.008,z0-.075,z0+.075)
        for i in range(5):
            for j in range(2):cicch(xc-.19+i*.095,y+.008,z0-.035+j*.07,r+v)
K.lathe('ottone',1.0,5.95,[(.06,1.08),(.06,1.1),(.03,1.12),(.03,1.42),(.045,1.44),(.03,1.47),(0,1.47)],14);[K.box('ottone',1.0+q-.01,1.0+q+.01,1.36,1.38,5.8,5.95) for q in(-.0,)];K.box('nero',.98,1.02,1.4,1.52,5.77,5.8)
K.box('nero',2.0,2.45,1.08,1.18,5.7,6.05);K.box('nero',2.05,2.4,1.18,1.46,5.98,6.01);fac(K,'schermo','z+',6.015,2.07,2.38,1.2,1.44)
# retro: mobile, macchina del caffè, bottiglie sulle mensole con lo specchio, lavagna
K.box('verdel',-W,W,0,.95,D-.6,D-.04,size=.5);K.box('marmoc',-W,W,.95,.99,D-.64,D-.04);x0=-2.9
K.box('acciaio',x0,x0+1.0,1.03,1.45,D-.56,D-.12,size=.4);K.box('rossom',x0-.02,x0+1.02,1.45,1.55,D-.58,D-.1);K.box('nero',x0+.05,x0+.95,1.03,1.06,D-.62,D-.3);[(cil(K,'ferro',(x0+q,1.24,D-.58),(x0+q,1.18,D-.58),.03,8),cil(K,'nero',(x0+q,1.2,D-.58),(x0+q,1.19,D-.76),.013,6)) for q in(.28,.72)]
for i in range(4):
    for j in range(2):K.lathe('bianco',x0+.14+i*.24,D-.28+j*.1,[(0,1.55),(.028,1.55),(.036,1.6),(.03,1.6),(0,1.565)],8)
fac(K,'specchiob','z-',D-.045,-1.6,1.6,1.1,2.35)
for y in(1.32,1.75,2.18):
    K.box('legno',-1.65,1.65,y-.03,y,D-.3,D-.05,size=.4)
    for i in range(20):x=-1.56+i*.164;c=('verdeb','vinor','birra','vetroc','spritz','blub','nero')[int(RJ.randint(7))];h=RJ.uniform(.24,.32);K.lathe(c,x,D-.18,[(0,y),(.036,y),(.038,y+h*.58),(.013,y+h*.78),(.012,y+h),(0,y+h)],8);K.box('bianco',x-.028,x+.028,y+h*.2,y+h*.42,D-.221,D-.215)
K.box('legno',1.95,3.45,1.2,2.42,D-.08,D-.04);fac(K,'lavagna','z-',D-.085,2.0,3.4,1.25,2.37)
for s,z,m in((1,3.05,'quadro1'),(-1,3.05,'quadro3'),(1,5.0,'foto1')):
    c=s*(W-.03);K.box('legno',*sorted((c,c-s*.03)),1.5,2.2,z-.5,z+.5);fac(K,m,'x-' if s>0 else 'x+',c-s*.034,z-.46,z+.46,1.54,2.16)
LBR=[(x,2.0,z) for x,z in BT]+[(x,2.1,5.7) for x in(-2.4,-.4,1.6)]+[(0,2.3,7.2)]
for x,_,z in LBR[:7]:lampada(K,x,z,C-(.2 if min(abs(z-q) for q in(1.2,3.,4.8,6.6))<.09 else 0),2.0,'verdel')
# ================= PIATTI: un nodo ciascuno, appoggiati a y 0
PI={}
def nuovo(n):
    k=Kit(TILE);PI[n]=k;return k
def fili(K,m,n,R0,h,r,seed,giri=1.4):
    q=np.random.RandomState(seed)
    for i in range(n):
        a=q.uniform(0,6.28);R1=q.uniform(.3,1)*R0;K.tube(m,[(R1*math.cos(a+t*giri*3)*(1-.35*t),h*(.3+.7*q.uniform()*(1-R1/R0*.6))+.02,R1*math.sin(a+t*giri*3)*(1-.35*t)) for t in np.linspace(0,1,8)],r,4)
k=nuovo('spaghetti');piatto(k,0,0,0,.13);fili(k,'pastac',34,.075,.05,.0035,1);[k.lathe('nero' if i%2 else 'panec',.055*math.cos(i*1.05),.055*math.sin(i*1.05),[(0,.045),(.016,.05),(.012,.062),(0,.066)],7) for i in range(6)];[k.box('verdeb',x,x+.007,.066,.07,z,z+.007) for x,z in RJ.uniform(-.045,.045,(14,2))]
k=nuovo('bigoli');piatto(k,0,0,0,.13);fili(k,'bigoc',28,.075,.05,.0048,2);[k.box('trave',x,x+.012,.06,.066,z,z+.005) for x,z in RJ.uniform(-.045,.045,(10,2))]
k=nuovo('risotto');piatto(k,0,0,0,.135);k.lathe('risoc',0,0,[(0,.03),(.05,.029),(.08,.022),(.088,.012)],18);[k.lathe('bianco',x,z,[(0,.036),(.008,.034),(.01,.028)],5) for x,z in RJ.uniform(-.05,.05,(22,2))];[k.box('verdeb',x,x+.007,.032,.036,z,z+.007) for x,z in RJ.uniform(-.05,.05,(10,2))]
k=nuovo('fritto');piatto(k,0,0,0,.135);q=np.random.RandomState(3)
for i in range(13):x,z=q.uniform(-.055,.055,2);giro(k,'frittoc',(x,.03+.03*q.uniform(),z),.02,.006,9,4) if i%2 else k.tube('frittoc',[(x-.03,.03,z),(x,.05+.02*q.uniform(),z+.01),(x+.035,.035,z-.01)],.009,5)
k.lathe('uovo',.09,-.02,[(0,.02),(.02,.03),(.018,.045),(0,.05)],8)
k=nuovo('fegato');piatto(k,0,0,0,.135);k.box('polenta',-.095,-.03,.012,.034,-.05,.05);[k.box('carnec',x-.022,x+.022,.014,.03+.01*(i%3),z-.014,z+.014) for i,(x,z) in enumerate(((.02,-.05),(.06,-.03),(.03,0),(.07,.02),(.02,.04),(.055,.055)))];fili(k,'cipol',10,.05,.03,.003,5)
k=nuovo('sarde');piatto(k,0,0,0,.13);
for i in range(4):x=-.06+i*.038;k.tube('sardac',[(x-.004,.022,-.07),(x,.034,-.02),(x+.004,.034,.03),(x,.022,.075)],.013,7)
fili(k,'cipol',14,.06,.055,.003,6);[k.lathe('trave',x,z,[(0,.056),(.005,.054),(.006,.048)],5) for x,z in RJ.uniform(-.05,.05,(8,2))]
k=nuovo('baccala');piatto(k,0,0,0,.13);[(k.box('polenta',x-.03,x+.03,.012,.03,z-.022,z+.022),k.lathe('bianco',x,z,[(0,.055),(.014,.05),(.024,.032),(.02,.029)],9),k.box('verdeb',x-.004,x+.004,.054,.058,z-.004,z+.004)) for x,z in((-.045,-.03),(.045,-.03),(-.045,.04),(.045,.04))]
k=nuovo('tiramisu');piatto(k,0,0,0,.1);k.box('panec',-.04,.04,.01,.024,-.03,.03);k.box('crema',-.04,.04,.024,.038,-.03,.03);k.box('panec',-.04,.04,.038,.05,-.03,.03);k.box('crema',-.04,.04,.05,.064,-.03,.03);k.box('trave',-.039,.039,.064,.067,-.029,.029)
k=nuovo('caffe');piatto(k,0,0,0,.06);k.lathe('bianco',0,0,[(.018,.01),(.03,.03),(.033,.055),(.029,.055),(.026,.045)],12);k.lathe('trave',0,0,[(0,.047),(.028,.047)],12);giro(k,'bianco',(.042,.036,0),.012,.003,10,4)
k=nuovo('cappuccino');piatto(k,0,0,0,.075);k.lathe('bianco',0,0,[(.024,.01),(.042,.035),(.047,.065),(.043,.065),(.04,.055)],14);k.lathe('cappc',0,0,[(.042,.058),(.026,.061)],14);k.lathe('bianco',0,0,[(.027,.061),(0,.063)],14);giro(k,'bianco',(.058,.042,0),.014,.004,10,4)
k=nuovo('brioche');piatto(k,0,0,0,.09);
P=[]
for i,t in enumerate(np.linspace(-1.25,1.25,15)):
    r=.032*math.cos(t*.95)*(1+.12*(i%2))+.004;cx,cz=.055*math.sin(t),.055*math.cos(t)-.045;P.append([(cx+r*math.cos(a)*math.sin(t),.036+r*.8*math.sin(a),cz+r*math.cos(a)*math.cos(t)) for a in np.linspace(0,2*math.pi,9)])
k.grid('brioc',P)
k=nuovo('tramezzino');piatto(k,0,0,0,.1)
for s in(-1,1):
    for m,y0,y1 in(('bianco',.012,.028),('salm',.028,.036),('verdeb',.036,.04),('uovo',.04,.05),('bianco',.05,.066)):
        T_=[(s*.012-.06,-.05),(s*.012+.06,-.05),(s*.012,.055)] if s<0 else [(.03-.05,.062),(.03+.055,.062),(.085,-.04)];k.poly(m,T_,fr=lambda u,v:(u,y1,v),to=(0,99,0));[k.quad(m,(a_[0],y0,a_[1]),(b_[0],y0,b_[1]),(b_[0],y1,b_[1]),(a_[0],y1,a_[1]),to=((a_[0]+b_[0])*9,.03,(a_[1]+b_[1])*9)) for a_,b_ in zip(T_,T_[1:]+T_[:1])]
k=K=nuovo('cicchetti');K.box('legno',-.13,.13,0,.012,-.07,.07);[cicch(-.085+i*.085,.012,-.028+j*.056,i+j*2) for i in range(3) for j in range(2)]
k=nuovo('polpette');piatto(k,0,0,0,.09);[k.lathe('frittoc',x,z,[(0,y),(.016,y+.004),(.022,y+.02),(.015,y+.036),(0,y+.041)],9) for x,z,y in((-.03,-.02,.012),(.028,-.022,.012),(0,.03,.012),(0,-.002,.045))]
def bicc(n,liq,r=.035,h=.13,fetta=True,calic=True):
    k=nuovo(n)
    if calic:k.lathe('vetroc',0,0,[(.034,.001),(.004,.006),(.004,.065),(.034,.09),(.044,.12),(.043,.17)],14);k.lathe(liq,0,0,[(0,.07),(.031,.09),(.041,.12),(.041,.152),(0,.152)],14);y=.17
    else:giro(k,'vetroc',(r*1.5,h*.45,0),.03,.006,12,5);k.lathe(liq,0,0,[(0,.006),(r*.97,.006),(r*1.08,h*.82),(0,h*.82)],14);k.lathe('bianco',0,0,[(r*1.08,h*.82),(r*1.1,h*.97),(0,h)],14);y=h
    if fetta:giro(k,'arancf',(.036,.168,0),.018,.006,12,4);k.lathe('verdeb',-.012,.01,[(0,.148),(.009,.152),(.009,.164),(0,.168)],8);k.tube('nero',[(-.012,.12,.0),(-.03,.215,.012)],.003,4)
bicc('spritz','spritz');bicc('ombra','vinor',fetta=False);bicc('birra','birra',.036,.15,False,False)
# ================= FACCIATE
K=TF=Kit(TILE);W=4.6;H=3.1
K.box('perl',-W/2,W/2,0,H,0,.08,size=.5);fac(K,'vett1','z+',.1,-W/2+.16,-.66,.8,2.3);fac(K,'vett2','z+',.1,.66,W/2-.16,.8,2.3);fac(K,'portat','z+',.1,-.5,.5,.04,2.3)
for x in(-W/2+.08,-.58,.58,W/2-.08):K.box('vinol',x-.08,x+.08,0,2.4,.07,.18,size=.3)
for a0,a1 in((-W/2+.16,-.66),(.66,W/2-.16)):
    K.box('vinol',a0,a1,0,.72,.07,.15,size=.3);K.box('vinol',a0-.02,a1+.02,.72,.8,.07,.22,size=.3);K.box('vinol',(a0+a1)/2-.025,(a0+a1)/2+.025,.8,2.3,.09,.14);K.box('vinol',a0,a1,1.72,1.77,.09,.14);K.box('cassafl',a0+.1,a1-.1,.8,.98,.12,.3)
    for i in range(16):x=a0+.15+(a1-a0-.3)*i/15;K.lathe(('foglia','rosso','foglia','bianco')[i%4],x,.21+.04*(i%2),[(0,.96),(.05,1.0),(.055,1.06),(.02,1.12),(0,1.13)],6)
K.box('vinol',-W/2-.04,W/2+.04,2.4,2.86,.06,.2,size=.4);fac(K,'scrittat','z+',.204,-W/2,W/2,2.42,2.84);K.box('oro',-W/2-.05,W/2+.05,2.86,2.89,.06,.23)
def tenda(K,m,W,y0,y1,z1):
    n=int(round(W/.23));xs=np.linspace(-W/2,W/2,n+1)
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        c=m if i%2==0 else 'bianco';K.quad(c,(a,y1,.1),(b,y1,.1),(b,y0,z1),(a,y0,z1),to=((a+b)/2,99,9));K.quad(c,(a,y0,z1),(b,y0,z1),(b,y0-.13,z1),(a,y0-.13,z1),to=((a+b)/2,y0,99));K.poly(c,[(a+(b-a)*(.5-.5*math.cos(t)),y0-.13-.05*math.sin(t)) for t in np.linspace(0,math.pi,6)],fr=lambda u,v:(u,v,z1),to=((a+b)/2,y0,99))
    for s in(-1,1):K.poly(m,[(.1,y1),(z1,y0),(z1,y0-.13),(.1,y0-.13+.0)],fr=lambda u,v:(s*W/2,v,u),to=(s*99,y0,.5)) if 0 else cil(K,'ferro',(s*(W/2-.02),y0-.12,.12),(s*(W/2-.02),y0-.02,z1),.012,5)
tenda(K,'rossom',W-.1,2.92,3.25,.85)
K.box('legno',W/2-.62,W/2-.2,1.15,1.72,.14,.17);fac(K,'menu','z+',.172,W/2-.59,W/2-.23,1.18,1.69)
for x in(-.75,.75):K.box('ferro',x-.012,x+.012,2.2,2.24,.15,.36);K.box('ferro',x-.07,x+.07,2.14,2.17,.27,.41);K.box('luce',x-.05,x+.05,1.94,2.14,.29,.39);K.box('ferro',x-.06,x+.06,1.91,1.94,.28,.4)
K=BR2=Kit(TILE);W=3.4;H=3.0
K.box('perl',-W/2,W/2,0,H,0,.08,size=.5);fac(K,'vetb1','z+',.1,-W/2+.14,-.58,.8,2.3);fac(K,'vetb2','z+',.1,.58,W/2-.14,.8,2.3);fac(K,'portab','z+',.1,-.44,.44,.04,2.3)
for x in(-W/2+.07,-.51,.51,W/2-.07):K.box('verdel',x-.07,x+.07,0,2.4,.07,.17,size=.3)
for a0,a1 in((-W/2+.14,-.58),(.58,W/2-.14)):K.box('verdel',a0,a1,0,.74,.07,.15,size=.3);K.box('verdel',a0-.02,a1+.02,.74,.8,.07,.21,size=.3);K.box('verdel',a0,a1,1.8,1.84,.09,.14)
K.box('verdel',-W/2-.03,W/2+.03,2.4,2.8,.06,.2,size=.4);fac(K,'scrittabar','z+',.204,-W/2,W/2,2.42,2.78);K.box('oro',-W/2-.04,W/2+.04,2.8,2.83,.06,.23);tenda(K,'verdeb',W-.1,2.84,3.14,.75)
# ================= immagini
def I_(w,h,bg):im=Image.new('RGB',(w,h),bg);return im,ImageDraw.Draw(im)
def wp(im,q=86):return tex.webp(np.asarray(im,np.float32),q)
FS=lambda s,b=1:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif'+('-Bold' if b else '')+'.ttf',s)
def tx():
    o={};q=np.random.RandomState(4);ORO=(230,186,96)
    n1=tex.noise(512,512,40,2,3);p=np.ones((512,512,3))*np.array((206,196,178))*(.92+.14*n1[...,None]);im=Image.fromarray(np.uint8(np.clip(p,0,255)));d=ImageDraw.Draw(im)
    for _ in range(1500):x,y=q.randint(0,512,2);r=q.randint(2,6);c=[(150,84,66),(232,226,212),(96,92,86),(188,156,112),(120,128,112)][q.randint(5)];d.polygon([(x+r*math.cos(t+q.uniform(-.4,.4)),y+r*math.sin(t+q.uniform(-.4,.4))) for t in np.linspace(0,6.28,6)[:-1]],fill=c)
    o['semi']=wp(im,80)
    w=tex.wood(512);w=w/w.mean((0,1));L_=lambda c,k=.7:np.clip((1+(w-1)*k)*np.array(c),0,255);o['legno']=tex.webp(L_((134,84,50)),82);o['trave']=tex.webp(L_((92,60,40),.8),80);o['legnoc']=tex.webp(L_((176,128,80)),80);o['verdel']=tex.webp(L_((30,74,58),.35),80);o['vinol']=tex.webp(L_((112,28,34),.35),80)
    X=np.arange(512);g=np.where((X%64)<3,.6,1)*(1+.05*np.sin(X//64*2.7));o['perl']=tex.webp(np.clip(L_((214,200,170),.3)*g[None,:,None],0,255),82);o['travi']=tex.webp(np.clip(L_((150,108,72))*np.where((X%128)<4,.5,1)[None,:,None],0,255),80)
    a=np.ones((128,128,3))*np.array((248,244,236));a[(np.arange(128)//32)%2==0]*=np.array((.93,.62,.62));a[:,(np.arange(128)//32)%2==0]*=np.array((.93,.62,.62));o['quad']=tex.webp(a,82)
    a=np.ones((128,128,3))*np.array((238,240,236));a[:4]*=.8;a[:,:4]*=.8;o['piast']=tex.webp(a,82);n=tex.noise(256,256,64,2,5);o['acciaio']=tex.webp(np.clip(np.array((176,182,188))*(.92+.16*np.repeat(n[:,:1],256,1))[...,None],0,255),80)
    im,d=I_(410,256,(196,214,230));x=0
    while x<410:b=int(q.randint(70,130));c=[(204,142,92),(222,186,128),(196,110,88),(228,206,172)][q.randint(4)];h=int(q.randint(0,40));d.rectangle((x,h,x+b,196),fill=c);[d.rectangle((x+14+k*34,h+26+j*56,x+30+k*34,h+56+j*56),fill=(70,84,78)) for k in range(b//34) for j in range(3)];x+=b
    d.rectangle((0,196,410,256),fill=(182,176,166));o['strada']=wp(im.filter(ImageFilter.GaussianBlur(2.2)))
    def veduta(seed,cielo,acqua,k):
        q=np.random.RandomState(seed);im,d=I_(384,260,cielo);[d.line((0,y,384,y),fill=tuple(int(c0+(255-c0)*.55*y/150) for c0 in cielo)) for y in range(150)];[d.line((0,y,384,y),fill=tuple(int(c*(1.12-.35*(y-150)/110)) for c in acqua)) for y in range(150,260)];x=-10
        while x<394:
            b=int(q.randint(26,58));h=int(q.randint(34,78));c=[(206,140,96),(224,186,132),(186,102,84),(232,214,184),(212,160,120)][q.randint(5)];d.rectangle((x,150-h,x+b,151),fill=c);d.polygon([(x-2,150-h),(x+b/2,150-h-9),(x+b+2,150-h)],fill=(168,84,60));[d.rectangle((x+6+i*11,150-h+8+j*17,x+10+i*11,150-h+17+j*17),fill=(74,70,70)) for i in range((b-6)//11) for j in range(max(1,(h-8)//17))]
            for _ in range(5):yy=int(q.randint(152,200));d.line((x+q.randint(0,b),yy,x+b,yy),fill=tuple(int(.6*v+.4*u) for v,u in zip(acqua,c)),width=2)
            x+=b
        if k==0:d.rectangle((250,28,266,150),fill=(178,96,74));d.rectangle((247,40,269,56),fill=(232,220,200));d.polygon([(248,28),(258,2),(268,28)],fill=(92,140,120))
        if k==1:d.ellipse((90,52,160,122),fill=(206,214,216));d.rectangle((84,88,166,151),fill=(236,230,218));d.rectangle((120,34,130,56),fill=(220,226,226));d.ellipse((170,84,200,114),fill=(200,208,212))
        if k==2:d.pieslice((60,70,324,260),180,360,fill=(232,222,202));d.pieslice((120,112,264,262),180,360,fill=acqua);d.rectangle((60,164,324,166),fill=acqua)
        for gx,gy,s in((60+80*k,214,1),(270-60*k,196,.7)):d.polygon([(gx-50*s,gy-6*s),(gx-40*s,gy+4*s),(gx+42*s,gy+4*s),(gx+54*s,gy-14*s),(gx+40*s,gy-2*s),(gx-38*s,gy-1*s)],fill=(26,24,28));d.line((gx-30*s,gy-1*s,gx-28*s,gy-24*s),fill=(240,240,236),width=max(2,int(4*s)));d.ellipse((gx-32*s,gy-30*s,gx-24*s,gy-22*s),fill=(206,160,120))
        a=np.asarray(im,np.float32)*(.9+.2*tex.noise(384,260,60,2,seed)[...,None]);return tex.webp(a,84)
    o['quadro1']=veduta(3,(126,170,210),(70,130,140),0);o['quadro2']=veduta(5,(236,170,120),(150,120,120),1);o['quadro3']=veduta(7,(150,186,214),(84,140,132),2);o['quadro4']=veduta(9,(96,112,160),(60,84,120),0)
    im,d=I_(300,200,(196,190,178));[d.line((0,y,300,y),fill=(210-y//5,)*3) for y in range(120)];d.rectangle((0,120,300,200),fill=(96,96,96));[d.rectangle((20+i*60,40+(i%2)*14,64+i*60,122),fill=(150-i*12,)*3) for i in range(5)];d.polygon([(40,160),(260,150),(244,176),(60,178)],fill=(40,40,40));d.text((150,188),'VENEZIA 1954',font=FN(1,11),fill=(230,230,230),anchor='mm');o['foto1']=wp(im)
    im,d=I_(512,66,(74,48,34));d.rectangle((3,3,508,62),outline=ORO,width=2);d.text((256,33),'CUCINA VENEZIANA',font=FS(34),fill=(240,204,124),anchor='mm');o['cucina']=wp(im,88)
    im,d=I_(512,410,(38,46,42));d.text((256,38),'CICHETI',font=FS(44),fill=(246,240,220),anchor='mm');[d.text((40,92+i*42),t,font=FS(24,0),fill=(236,232,214),anchor='lm') for i,t in enumerate(('Baccalà mantecato','Polpette','Tramezzini','Sarde in saor','Spritz','Ombra de vin','Caffè'))];d.line((40,64,472,64),fill=(214,170,90),width=3);[d.ellipse((410,84+i*42,426,100+i*42),fill=(240,190,90)) for i in range(7)];o['lavagna']=wp(im)
    im,d=I_(192,112,(16,34,42));d.text((96,34),'TOTALE',font=FN(1,20),fill=(200,240,214),anchor='mm');d.text((96,74),'0 schei',font=FN(1,30),fill=(130,240,170),anchor='mm');o['schermo']=wp(im)
    im,d=I_(256,100,(150,170,176));[d.polygon([(x,100),(x+40,0),(x+56,0),(x+16,100)],fill=(176,194,198)) for x in(20,130)];o['specchiob']=wp(im)
    def vetro(w,h,seed,bar):
        q=np.random.RandomState(seed);im,d=I_(w,h,(86,58,38));[d.line((0,y,w,y),fill=(150-y//5,104-y//6,62-y//9)) for y in range(h)];[(d.line((x,0,x,h*.24),fill=(40,30,26),width=2),d.polygon([(x-20,h*.3),(x+20,h*.3),(x+8,h*.24),(x-8,h*.24)],fill=(40,84,64) if bar else (140,34,38)),d.ellipse((x-9,h*.29,x+9,h*.34),fill=(255,244,200))) for x in(w*.25,w*.72)]
        if bar:
            [d.rectangle((0,h*y,w,h*y+5),fill=(90,58,36)) for y in(.52,.68)];[d.rectangle((x,h*y-int(q.randint(26,40)),x+9,h*y),fill=[(40,90,56),(120,24,36),(226,120,40),(230,220,200)][q.randint(4)]) for y in(.52,.68) for x in range(6,w-8,14)];d.rectangle((0,h*.8,w,h),fill=(30,74,58));d.rectangle((0,h*.78,w,h*.8),fill=(226,216,196))
        else:
            for cx in(w*.27,w*.76):d.polygon([(cx-50,h*.72),(cx+50,h*.72),(cx+58,h*.84),(cx-58,h*.84)],fill=(240,226,220));[d.line((cx-50+i*20,h*.72,cx-54+i*20,h*.84),fill=(200,70,70),width=4) for i in range(6)];d.rectangle((cx-3,h*.62,cx+3,h*.72),fill=(250,250,244));d.ellipse((cx-5,h*.58,cx+5,h*.63),fill=(255,220,120));[d.rectangle((cx+s*66-6,h*.6,cx+s*66+6,h),fill=(96,58,34)) for s in(-1,1)]
        mk=Image.new('L',(w,h),0);ImageDraw.Draw(mk).polygon([(int(w*.1),h),(int(w*.5),0),(int(w*.66),0),(int(w*.26),h)],fill=30);im.paste(Image.new('RGB',(w,h),(255,255,255)),(0,0),mk);return wp(im,84)
    o['vett1']=vetro(300,300,1,0);o['vett2']=vetro(300,300,2,0);o['vetb1']=vetro(200,300,3,1);o['vetb2']=vetro(200,300,4,1)
    def porta(c,t):
        im,d=I_(180,400,c);d.rectangle((22,24,158,270),fill=(120,88,56));[d.line((24,y,156,y),fill=(166-y//4,124-y//5,76-y//7)) for y in range(26,270)];d.rectangle((22,300,158,378),outline=tuple(int(v*.7) for v in c),width=5);d.rectangle((44,120,136,156),fill=(250,246,232));d.text((90,138),t,font=FN(1,17),fill=c,anchor='mm');d.ellipse((160,206,172,218),fill=(226,184,96));return wp(im)
    o['portat']=porta((112,28,34),'APERTO');o['portab']=porta((30,74,58),'APERTO')
    im,d=I_(1024,94,(96,22,30));d.text((512,46),'T R A T T O R I A',font=FS(60),fill=(244,208,124),anchor='mm');[(d.line((x,47,x+s*150,47),fill=ORO,width=3),d.ellipse((x+s*160-6,41,x+s*160+6,53),fill=ORO)) for x,s in((190,-1),(834,1))];o['scrittat']=wp(im,90)
    im,d=I_(768,82,(26,64,50));d.text((384,40),'BAR  ·  CICHETI',font=FS(52),fill=(244,214,136),anchor='mm');o['scrittabar']=wp(im,90)
    im,d=I_(180,255,(250,246,234));d.text((90,28),'MENU',font=FS(28),fill=(112,28,34),anchor='mm');d.line((24,48,156,48),fill=(200,150,70),width=3);[(d.line((22,72+i*22,118-(i*17)%30,72+i*22),fill=(90,84,78),width=4),d.line((140,72+i*22,158,72+i*22),fill=(90,84,78),width=4)) for i in range(8)];o['menu']=wp(im,88)
    return o
if __name__=='__main__':
    RT=finish(TI,.75);RB=finish(BR,.75);FT=finish(TF,2);FB=finish(BR2,2);cnt=lambda R_:sum(len(d['F']) for d in R_.values())
    RT['semi']=RT.pop('pav');RB['semi']=RB.pop('pav');PF={n:finish(k,1) for n,k in PI.items()};print({k:cnt(v) for k,v in dict(trat=RT,bar=RB,ft=FT,fb=FB,**PF).items()})
    if '--svelto' in sys.argv:
        for R_ in(RT,RB):
            for d in R_.values():d['E']=np.ones((len(d['V']),3))*.9
    else:emis(RT,ray_of([(RT,0)]),LT,True,72,.55);emis(RB,ray_of([(RB,0)]),LBR,True,72,.55)
    for R_ in PF.values():
        for d in R_.values():d['E']=np.ones((len(d['V']),3))*(.72+.5*np.clip(d['N'][:,1:2],-.3,1)+.12*np.clip(d['N'][:,:1],-1,1))
    T_=tx();L=lambda *a:tuple((c/255)**2.2 for c in a)
    col=dict(muro=L(236,218,184),luce=(1,.93,.72),ferro=L(78,80,84),paglia=L(206,168,100),bianco=L(246,244,238),verdeb=L(46,104,62),oro=L(226,178,84),zerbino=L(66,56,48),marmoc=L(224,214,196),ottone=L(214,168,84),rame=L(196,110,66),acciaiot=L(186,192,198),nero=L(30,30,34),vinor=L(116,20,34),vetroc=L(206,224,230),spritz=L(244,110,36),birra=L(236,176,58),panec=L(214,166,104),salm=L(240,140,112),rosso=L(200,44,40),uovo=L(248,208,84),rossom=L(176,36,38),blub=L(44,84,140),pastac=L(240,212,132),bigoc=L(196,148,88),risoc=L(238,226,190),frittoc=L(222,160,72),polenta=L(244,200,84),carnec=L(120,66,46),cipol=L(240,226,196),sardac=L(150,160,172),crema=L(250,238,208),cappc=L(150,96,56),brioc=L(214,142,62),arancf=L(250,150,40),cassafl=L(120,72,46),foglia=L(66,126,60))
    G=('strada','luce','schermo')
    for f,NP,un in(('trattoria-dentro.glb',[('dentro',RT)],True),('bar-dentro.glb',[('dentro',RB)],True),('piatti.glb',list(PF.items()),True),('trattoria-fuori.glb',[('fuori',FT)],False),('bar-fuori.glb',[('fuori',FB)],False)):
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
