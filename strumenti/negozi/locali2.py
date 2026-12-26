# Ristorante elegante, Burger, Sushi, Kebab, Gelateria; Macelleria, Abbigliamento, Maschere; cibi2.glb (piatti nuovi) e maschere.glb (le maschere che si indossano). Nomi generici, nessun marchio vero.
# Il ristorante ha la stessa pianta della trattoria (stessi tavoli `LOC_T`), gli altri quattro locali quella della pizzeria (`LOC_P`, banco a z 5,42). Uso: python3 locali2.py [--svelto]
exec(open('servizi.py').read().rsplit("\nif __name__=='__main__':",1)[0])
_c=open('cibo.py').read()
TILE.update(damv=1.4,pelleb=1.,barc=2.,azz2=.6)
# ================= RISTORANTE: la sala della trattoria con altri materiali
_t=_c[_c.index('W,D,C=5.,10.,3.25'):_c.index('# ================= BAR: interno')].replace("base(W,D,C,'muro','travi');TI=K","base(W,D,C,'damv','sofb');RI=K").replace("tov='quad'","tov='lino'").replace("K.box('perl'","K.box('nerom'").replace('CUCINA','CUCINA').replace("K.box('trave',-W,W,C-.24,C,z-.1,z+.1,size=.5)","K.box('oro',-W,W,C-.05,C,z-.02,z+.02)").replace("'cucina'","'cucinar'").replace("C,1.95,'vinor'","C,1.95,'ottone'")
_o1,_o2=tavolo,sedia
def tavolo(K,x,z,q=.42,tov='tovb',lib=True):return _o1(K,x,z,q,'lino',lib)
def sedia(K,x,z,s,leg='nero',sed='vell'):
    _o2(K,x,z,s,'nero','vell');K.box('vell',x-.17,x+.17,.52,.88,z+s*.165-.018,z+s*.165+.018)
exec(_t);tavolo,sedia=_o1,_o2;LRI=LT
for s in(-1,1):   # piante e specchi dorati
    K.lathe('ottone',s*4.55,.55,[(0,0),(.16,0),(.2,.4),(.21,.42),(0,.42)],16)
    for i in range(15):a=i*2.4;l=.35+.12*(i%3);h=.6+.5*((i*7)%5)/5;K.grid('foglia',[[(s*4.55+math.cos(a)*l*u+w_*math.sin(a),.42+h*u-.3*u*u*u,.55+math.sin(a)*l*u-w_*math.cos(a)) for u in np.linspace(0,1,5)] for w_ in(-.03,.03)])
# ================= LOCALI COL BANCO: 7,6 x 8 m
TP=[(-2.55,2.1),(2.55,2.1),(-2.55,4.05),(2.55,4.05)]
def locale_(mu,so,tel,zoc,lam,zocc=.9):
    W,D,C=3.8,8.,3.05;K,w=stanza(W,D,C,mu,so,1.7);porta_(K,tel,.56,1.7,W)
    for x0,x1 in((-W,-W+.05),(W-.05,W)):K.box(zoc,x0,x1,0,zocc,0,D,size=.5);K.box(tel,x0-.01,x1+.01,zocc,zocc+.04,0,D)
    L=[(x,1.95,z) for x,z in TP]+[(x,2.0,5.7) for x in(-2.4,0,2.4)]+[(0,2.3,7.)]
    for x,_,z in L[:7]:lampada(K,x,z,C,1.95,lam)
    return K,L
def tav(K,x,z,top,leg,pan=None):   # tavolo quadrato con due sedute
    K.box(leg,x-.04,x+.04,0,.7,z-.04,z+.04);K.box(leg,x-.24,x+.24,0,.03,z-.24,z+.24);K.box(top,x-.4,x+.4,.7,.745,z-.4,z+.4)
    for s in(-1,1):
        if pan:K.box(pan,x-.4,x+.4,.36,.46,z+s*.68-.2,z+s*.68+.2);K.box(leg,x-.36,x+.36,0,.36,z+s*.68-.16,z+s*.68+.16);K.box(pan,x-.4,x+.4,.46,.95,z+s*.88-.05,z+s*.88+.05)
        else:sedia(K,x,z+s*.68,s)
    return .747
def bancone_(K,fr,top,W=3.8):K.box(fr,-W,W,0,1.02,5.55,6.15,size=.5);K.box(top,-W,W,1.02,1.08,5.45,6.2)
def cassa_(K,x):K.box('nero',x-.22,x+.22,1.08,1.18,5.7,6.05);K.box('nero',x-.18,x+.18,1.18,1.46,5.98,6.01);fac(K,'schermo','z+',6.015,x-.16,x+.16,1.2,1.44)
def vetrina_(K,a,b,h=1.5):
    for x in(a,b-.015):[K.box('acciaiot',x,x+.015,1.08,h,z,z+.015) for z in(5.62,6.1)]
    K.box('acciaiot',a,b,h-.01,h+.01,5.62,6.115);K.box('luce',a+.05,b-.05,h-.022,h-.012,5.84,5.9)
def tubo(K,m,x,z,y,r,h,n=10):K.lathe(m,x,z,[(0,y),(r,y),(r,y+h),(0,y+h)],n)
# --- piatti nuovi (nodi di cibi2.glb)
C2={}
def nu(n):C2[n]=K=Kit(TILE);return K
def burger(K,x,y,z,r=.055,doppio=False):
    K.lathe('panec',x,z,[(0,y),(r,y+.002),(r*1.02,y+.014),(0,y+.016)],16);q=y+.016
    for i in range(2 if doppio else 1):K.lathe('verdeb',x,z,[(0,q),(r*1.12,q+.001),(r*1.08,q+.007),(0,q+.007)],11);K.lathe('trave',x,z,[(0,q+.007),(r*1.04,q+.008),(r*1.04,q+.021),(0,q+.022)],16);K.box('giallo',x-r*.8,x+r*.8,q+.022,q+.026,z-r*.8,z+r*.8);K.lathe('rosso',x,z,[(0,q+.026),(r*.85,q+.026),(r*.85,q+.031),(0,q+.031)],14);q+=.031
    K.lathe('panec',x,z,[(r*1.0,q),(r*1.05,q+.01),(r*.85,q+.03),(r*.4,q+.043),(0,q+.045)],16);[K.box('bianco',x+a-.002,x+a+.002,q+.034,q+.0395,z+b-.0015,z+b+.0015) for a,b in((.012,.01),(-.016,.012),(.004,-.018),(-.012,-.01),(.022,-.006))]
def patat(K,x,y,z,s=1):
    K.box('rosso',x-.032*s,x+.032*s,y,y+.055*s,z-.017*s,z+.017*s);q=np.random.RandomState(4)
    for i in range(17):a,b=q.uniform(-.026,.026),q.uniform(-.012,.012);h=q.uniform(.07,.1);K.box('giallo',x+(a-.0035)*s,x+(a+.0035)*s,y+.02*s,y+h*s,z+(b-.0035)*s,z+(b+.0035)*s)
def bic(K,x,y,z,m='rosso',h=.12):K.lathe(m,x,z,[(0,y),(.028,y),(.038,y+h),(0,y+h)],14);K.lathe('bianco',x,z,[(.04,y+h),(.04,y+h+.006),(0,y+h+.008)],14);cil(K,'bianco',(x,y+h,z),(x+.012,y+h+.06,z),.0035,6)
def nig(K,x,y,z,m,s=1):K.box('bianco',x-.017*s,x+.017*s,y,y+.018*s,z-.03*s,z+.03*s);K.grid(m,[[(x+a*s,y+(.028-.35*abs(a))*s-(.006*s if abs(b)>.03 else 0),z+b*s) for b in(-.037,-.02,0,.02,.037)] for a in(-.019,-.009,0,.009,.019)],to=(x,99,z))
def mak(K,x,y,z,m):K.lathe('nero',x,z,[(.019,y),(.019,y+.024)],14);K.lathe('bianco',x,z,[(.019,y+.024),(.009,y+.0245)],14);K.lathe(m,x,z,[(.009,y+.0245),(0,y+.0265)],10)
def cono(K,x,y,z,gg,h=.1):
    K.lathe('biscotto',x,z,[(.002,y),(.03,y+h),(.031,y+h+.006)],14);q=y+h+.012
    for i,g in enumerate(gg):K.lathe(g,x+(.006 if i%2 else -.004),z,[(.034,q-.008),(.036,q+.008),(.028,q+.026),(.012,q+.037),(0,q+.039)],14);q+=.034
K=nu('burger');K.box('legno',-.12,.12,0,.012,-.09,.09);burger(K,0,.012,0);K=nu('burger2');K.box('legno',-.12,.12,0,.012,-.09,.09);burger(K,0,.012,0,.06,True)
K=nu('patatine');patat(K,0,0,0,1.25);K=nu('menub');K.box('rosso',-.17,.17,0,.008,-.12,.12);burger(K,-.07,.008,.02);patat(K,.05,.008,.04);bic(K,.12,.008,-.05,'bianco')
K=nu('nugget');K.box('cartone',-.06,.06,0,.05,-.04,.04);q=np.random.RandomState(6);[palla('frittoc',(q.uniform(-.045,.045),.055+q.uniform(0,.014),q.uniform(-.028,.028)),.016,(1.3,.8,1),q.uniform(0,6)) for i in range(9)]
K=nu('nigiri');K.box('nero',-.13,.13,0,.012,-.06,.06);[nig(K,-.095+i*.047,.012,0,('salmone','tonno','salmone','gambero','tonno')[i]) for i in range(5)]
K=nu('maki');K.box('nero',-.11,.11,0,.012,-.07,.07);[mak(K,-.075+i*.05,.012,-.03+j*.055,('salmone','verdeb','tonno','giallo')[i]) for i in range(4) for j in range(2)]
K=nu('ramen');K.lathe('nero',0,0,[(.03,0),(.05,.004),(.085,.05),(.092,.075),(.086,.075),(.08,.055)],22);K.lathe('brodo',0,0,[(0,.062),(.082,.062)],20);[K.tube('pastac',[(.05*math.cos(a+t),.066+.004*math.sin(t*3),.05*math.sin(a+t*1.4)) for t in np.linspace(0,2.4,8)],.003,4) for a in np.linspace(0,6,16)]
for x in(-.03,.028):K.lathe('bianco',x,-.03,[(0,.074),(.019,.072),(.02,.064)],12);K.lathe('arancf',x,-.03,[(0,.0765),(.009,.0755)],10)
[K.box('trave',-.02+i*.02,-.004+i*.02,.066,.076,.015,.055) for i in range(3)];[K.box('verdeb',x,x+.006,.068,.073,z,z+.006) for x,z in RJ.uniform(-.055,.055,(14,2))]
K=nu('gyoza');piatto(K,0,0,0,.1);[K.grid('pastac',[[(-.05+i*.03+.012*math.cos(t),.01+.026*math.sin(t)*(1-.9*abs(u)**3),u*.034+.004*math.cos(t*2)) for u in np.linspace(-1,1,9)] for t in np.linspace(0,math.pi,7)]) for i in range(4)]
def kebab_(K,rot):
    q=np.random.RandomState(9)
    if rot:cil(K,'panec',(0,.035,-.09),(0,.035,.06),.034,14);cil(K,'argento',(0,.035,-.1),(0,.035,-.01),.0365,14);z0=.055
    else:
        for y,s in((.006,1),(.05,1)):K.lathe('panec',0,0,[(0,y),(.075,y+.002),(.078,y+.012),(.06,y+.02),(0,y+.022)],18)
        z0=None
    for i in range(26):
        a=q.uniform(0,6.28);r=q.uniform(.045,.07) if not rot else q.uniform(0,.026);x,y,z=(r*math.cos(a),q.uniform(.03,.05),r*math.sin(a)) if not rot else (r*math.cos(a),.035+r*math.sin(a),q.uniform(.05,.075));palla(('trave','rosso','verdeb','trave','bianco')[i%5],(x,y,z),.012,(1.5,.6,1),q.uniform(0,6))
K=nu('kebab');K.box('cartone',-.1,.1,0,.004,-.1,.1);kebab_(K,False);K=nu('durum');K.box('cartone',-.08,.08,0,.004,-.12,.12);kebab_(K,True);K=nu('falafel');piatto(K,0,0,0,.09);[palla('frittoc',(.045*math.cos(a),.03,.045*math.sin(a)),.021) for a in np.arange(6)*1.047];K.lathe('bianco',0,0,[(0,.02),(.018,.02),(.016,.028),(0,.03)],12)
K=nu('piattok');piatto(K,0,0,0,.13);[palla('trave',(-.04+RJ.uniform(-.035,.035),.024+RJ.uniform(0,.02),RJ.uniform(-.05,.05)),.015,(1.6,.5,1),RJ.uniform(0,6)) for i in range(24)];[palla('giallo',(.05+RJ.uniform(-.03,.03),.02,RJ.uniform(-.05,.05)),.009,(3.4,.8,.8),RJ.uniform(0,6)) for i in range(22)];[palla(('rosso','verdeb')[i%2],(RJ.uniform(-.02,.03),.022,.07+RJ.uniform(-.015,.015)),.011) for i in range(9)]
K=nu('cono');cono(K,0,0,0,('fior','ciocg'));K=nu('cono3');cono(K,0,0,0,('pistc','fragol','ciocg'));K=nu('coppetta');K.lathe('rosa',0,0,[(0,0),(.03,0),(.045,.045),(.042,.045),(0,.03)],16);[K.lathe(g,x,z,[(.026,.036),(.027,.05),(.018,.066),(0,.07)],12) for g,x,z in(('limong',-.018,0),('fragol',.018,.008),('fior',0,-.018))];K.box('ledv',.02,.027,.05,.09,-.01,-.008)
K=nu('granita');K.lathe('vetroc',0,0,[(.028,0),(.04,.11)],14);K.lathe('limong',0,0,[(0,.004),(.027,.004),(.039,.1),(.02,.12),(0,.125)],14);cil(K,'rosso',(0,.1,0),(.015,.18,0),.0035,6)
K=nu('astice');piatto(K,0,0,0,.14);K.tube('rosso',[(0,.03,-.07),(0,.04,-.02),(0,.036,.03),(0,.026,.08)],.02,9);[cil(K,'rosso',(s*.015,.035,-.05),(s*.055,.03,-.085),.007,6) or palla('rosso',(s*.062,.03,-.1),.016,(.8,.6,1.6)) for s in(-1,1)];K.lathe('limone',.07,.05,[(0,.02),(.02,.025),(0,.045)],8)
K=nu('filetto');piatto(K,0,0,0,.13);K.lathe('trave',0,0,[(0,.012),(.034,.012),(.036,.04),(.03,.046),(0,.047)],16);K.lathe('salame',0,0,[(0,.0475),(.024,.047)],12);[cil(K,'zucchina',(.05+i*.012,.016,-.04),(.05+i*.012,.016,.04),.004,5) for i in range(4)];[palla('patata',(-.06,.022,-.03+i*.03),.014) for i in range(3)]
K=nu('ostriche');piatto(K,0,0,0,.14);K.lathe('ghiaccio',0,0,[(0,.03),(.09,.026),(.1,.012)],18,crease=60);[palla('cozza',(.062*math.cos(a),.034,.062*math.sin(a)),.026,(1.2,.35,.9),-a) or palla('perlb',(.062*math.cos(a),.041,.062*math.sin(a)),.018,(1.2,.3,.9),-a) for a in np.arange(6)*1.047];K.lathe('limone',0,0,[(0,.03),(.018,.035),(0,.055)],8)
# ================= BURGER
K,LBU=locale_('muro','sofb','rosso','mattb','rosso');BU=K
for x,z in TP:y=tav(K,x,z,'bianco','acciaiot','rosso');K.box('rosso',x-.17,x+.17,y,y+.008,z-.33,z-.09);burger(K,x-.07,y+.008,z-.2);patat(K,x+.05,y+.008,z-.18);bic(K,x+.12,y+.008,z-.26,'bianco');bic(K,x-.1,y,z+.2,'rosso')
bancone_(K,'nerom','acciaiot');K.box('rosso',-3.8,3.8,.3,.42,5.53,5.552);cassa_(K,-1.6);cassa_(K,1.0);vetrina_(K,2.0,3.4);[burger(K,2.2+i*.17,1.09,5.86) for i in range(7)];[patat(K,2.3+i*.2,1.09,6.02) for i in range(5)]
fac(K,'menuburger','z-',7.6,-2.9,2.9,1.95,2.85);K.box('nero',-3.0,3.0,1.9,2.9,7.605,7.7);K.box('acciaio',-3.7,3.7,0,.9,7.35,7.96,size=.5);K.box('nero',-2.4,-.8,.9,.96,7.4,7.9);[K.lathe('trave',-2.25+i*.27,7.5+j*.2,[(0,.96),(.07,.965),(.07,.985),(0,.99)],12) for i in range(6) for j in range(2)];[K.box('acciaiot',.4+i*.6,.9+i*.6,.9,1.12,7.42,7.88) for i in range(3)];[palla('giallo',(.65+i*.6+RJ.uniform(-.18,.18),1.13,7.65+RJ.uniform(-.17,.17)),.014,(3.5,.8,.8),RJ.uniform(0,6)) for i in range(2) for _ in range(40)];K.poly('acciaiot',[(-2.7,1.75),(3.0,1.75),(2.7,1.9),(-2.4,1.9)],fr=lambda u,v:(u,v,7.3),to=(0,1.8,-9))
for s,m in((1,'postb1'),(-1,'postb2')):fac(K,m,'x-' if s>0 else 'x+',s*3.77,2.5,3.7,1.15,2.25)
# ================= SUSHI
K,LSU=locale_('barc','sofb','nero','nerom','rosso');SU=K
for x,z in TP:
    y=tav(K,x,z,'legnoc','nero','pelleb');K.box('nero',x-.16,x+.16,y,y+.012,z-.28,z-.12);[nig(K,x-.12+i*.06,y+.012,z-.2,('salmone','tonno','gambero')[i%3],1.1) for i in range(5)];[mak(K,x-.08+i*.05,y,z+.18,('salmone','verdeb','tonno')[i%3]) for i in range(4)];K.lathe('nero',x+.27,z,[(.03,y),(.035,y+.05),(.012,y+.08),(0,y+.08)],10);[cil(K,'rosso',(x+.2+i*.012,y+.005,z-.3),(x+.2+i*.012,y+.005,z-.1),.003,5) for i in(0,1)]
bancone_(K,'nerom','legnoc');vetrina_(K,-3.4,.4,1.42);[K.box('nero',-3.35+i*.62,-2.8+i*.62,1.08,1.095,5.66,6.06) for i in range(6)]
for i in range(6):
    for j in range(4):
        for k_ in range(2):
            x=-3.27+i*.62+j*.13
            if i%2:mak(K,x,1.095,5.76+k_*.17,('salmone','tonno','verdeb','giallo')[j])
            else:nig(K,x,1.095,5.76+k_*.18,('salmone','tonno','gambero')[(i//2+k_)%3],1.4)
cassa_(K,2.2);K.lathe('oro',1.2,5.82,[(0,1.08),(.09,1.08),(.1,1.16),(.06,1.24),(.075,1.3),(.04,1.36),(0,1.37)],14);cil(K,'oro',(1.27,1.2,5.8),(1.32,1.36,5.78),.02,6)   # gatto della fortuna
K.box('nerom',-3.75,3.75,0,.9,7.4,7.96,size=.5);K.box('legnoc',-3.75,3.75,.9,.95,7.36,7.96,size=.5);fac(K,'menusushi','z-',7.93,-1.6,1.6,1.3,2.5)
for s in(-1,1):   # lanterne di carta e tenda noren
    for z in(1.2,5.0):K.lathe('rosso',s*3.35,z,[(0,2.2),(.1,2.2),(.17,2.32),(.17,2.46),(.1,2.58),(0,2.58)],16);cil(K,'nero',(s*3.35,2.58,z),(s*3.35,3.05,z),.006,4)
    fac(K,'onda','x-' if s>0 else 'x+',s*3.77,2.2,4.0,1.15,2.35)
[K.box('blum',-3.4+i*.55,-2.9+i*.55,2.35,2.85,7.86,7.88) for i in range(3)];[K.box('blum',1.8+i*.55,2.3+i*.55,2.35,2.85,7.86,7.88) for i in range(3)]
# ================= KEBAB
K,LKE=locale_('muro','sofb','arancf','azz2','ottone');KE=K
for x,z in TP:y=tav(K,x,z,'legnoc','ferro');K.box('cartone',x-.12,x+.12,y,y+.004,z-.32,z-.1);cil(K,'panec',(x-.08,y+.035,z-.2),(x+.07,y+.035,z-.2),.032,12);cil(K,'argento',(x-.09,y+.035,z-.2),(x-.01,y+.035,z-.2),.0345,12);[palla(('trave','rosso','verdeb')[i%3],(x+.075,y+.035+RJ.uniform(-.02,.02),z-.2+RJ.uniform(-.02,.02)),.012) for i in range(8)];bic(K,x+.18,y,z+.12,'rosso')
bancone_(K,'azz2','acciaiot');vetrina_(K,-3.4,-.6);cassa_(K,1.6)
for i in range(7):K.box('acciaio',-3.35+i*.39,-3.0+i*.39,1.08,1.14,5.66,6.06);[palla(('rosso','verdeb','insalata','cipolla','giallo','carciov','bianco')[i],(-3.18+i*.39+RJ.uniform(-.14,.14),1.15+RJ.uniform(0,.02),5.86+RJ.uniform(-.17,.17)),.02,(1.3,.7,1),RJ.uniform(0,6)) for _ in range(34)]
K.box('acciaio',-3.7,3.7,0,.9,7.3,7.96,size=.5)
for x in(-2.2,-.9):   # spiedi verticali
    K.box('acciaio',x-.34,x+.34,.9,.96,7.4,7.95);K.box('acciaio',x-.32,x+.32,.96,1.95,7.86,7.93);[K.box('fuoco',x-.26,x+.26,1.05+i*.29,1.24+i*.29,7.845,7.86) for i in range(3)];q=np.random.RandomState(int(9+x));K.lathe('spiedo',x,7.62,[(0,1.0)]+[(.1+.13*math.sin(min(1,(y-1.0)/.75)*2.2)+q.uniform(-.008,.012),y) for y in np.linspace(1.02,1.78,20)]+[(0,1.8)],18,crease=70);cil(K,'acciaiot',(x,.96,7.62),(x,1.95,7.62),.012,6);palla('cipolla',(x,1.83,7.62),.05)
fac(K,'menukebab','z-',7.93,.2,3.4,1.35,2.6)
for s in(-1,1):fac(K,'mosaico','x-' if s>0 else 'x+',s*3.77,2.4,3.8,1.2,2.3)
# ================= GELATERIA
K,LGE=locale_('muro','sofb','rosa','azz','rosa');GE=K
for x,z in TP:y=tav(K,x,z,'bianco','ottone','menta');K.lathe('rosa',x-.1,z-.2,[(0,y),(.03,y),(.045,y+.045),(0,y+.045)],14);[K.lathe(g,x-.1+a,z-.2+b,[(.026,y+.036),(.027,y+.05),(.018,y+.066),(0,y+.07)],12) for g,a,b in(('limong',-.018,0),('fragol',.018,.008))];K.lathe('vetroc',x+.12,z+.16,[(.028,y),(.04,y+.11)],12);K.lathe('fragol',x+.12,z+.16,[(0,y+.004),(.027,y+.004),(.039,y+.1),(0,y+.12)],12)
bancone_(K,'bianco','marmoc');vetrina_(K,-3.5,1.4,1.55);GG=('fior','ciocg','pistc','fragol','limong','nocg','stracc','mirt','mangog','menta')
for i in range(12):
    for j in range(2):
        x=-3.28+i*.39;z=5.75+j*.22;g=GG[(i*2+j)%10];K.box('acciaiot',x-.17,x+.17,1.08,1.13,z-.1,z+.1);P=[[(x+u*.16,1.13+(.055*(1-u*u)*(1-v*v)+.012*math.sin(u*9+v*5)),z+v*.092) for u in np.linspace(-1,1,9)] for v in np.linspace(-1,1,6)];K.grid(g,P,to=(x,99,z),crease=70)
cassa_(K,2.9);[cono(K,1.75+i*.17,1.1,5.8,(GG[i],GG[i+3])) for i in range(4)];[K.lathe('biscotto',1.8+i*.22,6.05,[(.002,1.1),(.03,1.2)]+[(.03,1.2+j*.02) for j in range(6)],12) for i in range(3)]
K.box('bianco',-3.7,3.7,0,.9,7.4,7.96,size=.5);K.box('marmoc',-3.75,3.75,.9,.95,7.36,7.96);fac(K,'menugel','z-',7.93,-2.2,2.2,1.4,2.6);x=3.0;K.lathe('biscotto',x,7.62,[(.02,.95),(.24,1.75),(.25,1.8)],20);[K.lathe(g,x,7.62,[(.25-i*.05,1.78+i*.2),(.27-i*.05,1.88+i*.2),(.16-i*.04,2.03+i*.2),(0,2.06+i*.2)],20) for i,g in enumerate(('fragol','fior','pistc'))]
for s in(-1,1):fac(K,'postg','x-' if s>0 else 'x+',s*3.77,2.5,3.7,1.15,2.3)
# ================= MACELLERIA 7,2 x 7 m
W,D,C=3.6,7.,3.;K,w=stanza(W,D,C,'muro','sofb',1.75);MA=K;porta_(K,'rosso',.56,1.75,W)
for x0,x1,z0,z1 in((-W,-W+.03,0,D),(W-.03,W,0,D),(-W,W,D-.03,D)):K.box('piast',x0,x1,0,2.0,z0,z1,size=.5);K.box('rosso',x0-.004,x1+.004,2.0,2.05,z0-.004,z1+.004)
def bist(x,y,z,s=1,a=0):   # bistecca con l'osso e il grasso
    P=[(.07*math.cos(t)*(1+.25*math.cos(2*t)),.045*math.sin(t)*(1+.2*math.sin(t))) for t in np.linspace(0,2*math.pi,17)[:-1]];R_=lambda u,v:(x+s*(u*math.cos(a)-v*math.sin(a)),z+s*(u*math.sin(a)+v*math.cos(a)))
    K.poly('grasso',[(u*1.1,v*1.1) for u,v in P],fr=lambda u,v:(R_(u,v)[0],y+.014,R_(u,v)[1]),to=(x,99,z));K.poly('carner',P,fr=lambda u,v:(R_(u,v)[0],y+.018,R_(u,v)[1]),to=(x,99,z));K.box('bianco',x-.006*s,x+.006*s,y+.018,y+.021,z-.03*s,z+.02*s)
def sals(x,y,z,n=5):[K.tube('salsic',[(x+.03*math.sin(t*1.3+i),y+.018,z-.12+t*.04) for t in np.linspace(0,6,14)],.013*1,7) for i in range(1)]
for s in(-1,1):
    xa,xb=s*(W-.06),s*(W-1.1);K.box('bianco',*sorted((xa,xb)),0,.78,.8,4.9,size=.4);K.box('rosso',*sorted((xb,xb-s*.01)),.5,.6,.8,4.9);K.box('acciaio',*sorted((xa,xb)),.78,.84,.8,4.9,size=.5);K.box('acciaiot',*sorted((xb,xb+s*.02)),.84,1.22,.8,4.9) if 0 else None
    for z in(.8,2.17,3.53,4.88):[K.box('acciaiot',x-.01,x+.01,.84,1.3,z-.01,z+.01) for x in(xb+s*.02,xa-s*.02)]
    K.box('vetroc',*sorted((xa,xb)),1.3,1.315,.8,4.9);K.box('luce',*sorted((xb+s*.1,xb+s*.14)),1.285,1.298,.85,4.85)
    for i in range(6):
        zc=1.12+i*.69;K.box('bianco',*sorted((xa-s*.06,xb+s*.06)),.84,.86,zc-.3,zc+.3);k=(i+(s>0)*3)%6;X=lambda a:xb+s*(.17+a*.23)
        for a in range(4):
            for b in range(3):
                x,z=X(a),zc-.2+b*.2
                if k in(0,3):bist(x,.86,z,1.25,.4*b)
                elif k==1:sals(x,.86,z) if b==1 else None
                elif k==2:palla('pollo',(x,.91,z),.06,(1.4,.8,1),b);cil(K,'pollo',(x+.05,.9,z),(x+.1,.9,z+.03),.014,6)
                elif k==4:K.lathe('tritato',x,z,[(0,.86),(.06,.862),(.062,.885),(0,.888)],14)
                else:cil(K,'salame',(x-.02,.9,z-.09),(x-.02,.9,z+.09),.032,12)
        K.box('nero',*sorted((xb-s*.0,xb-s*.012)),.86,1.0,zc-.15,zc+.15);fac(K,'cm%d'%k,'x-' if s>0 else 'x+',xb-s*.0135,zc-.14,zc+.14,.87,.99)
K.box('legnoc',-1.9,1.9,0,.86,5.25,5.8,size=.4);K.box('legno',-1.96,1.96,.86,.96,5.19,5.86,size=.3);bist(-1.0,.96,5.5,2.,.4);bist(-.55,.96,5.55,2.,1.2);K.box('acciaiot',-.25,-.02,.965,.97,5.42,5.52);cil(K,'legno',(-.02,.97,5.47),(.1,.97,5.47),.012,6);K.box('acciaiot',.6,1.05,.96,1.04,5.35,5.7);K.lathe('acciaiot',.825,5.52,[(0,1.09),(.2,1.09),(.21,1.12)],18);K.box('nero',.75,.9,1.04,1.09,5.47,5.57)
cil(K,'acciaiot',(-3.2,2.45,6.55),(3.2,2.45,6.55),.018,8)
for i in range(13):
    x=-3.0+i*.5;cil(K,'ferro',(x,2.45,6.55),(x,2.3,6.55),.006,5)
    if i%3==0:palla('prosc',(x,1.98,6.55),.13,(.8,2.2,.8));palla('grasso',(x,2.2,6.55),.06,(1,1.4,1))
    elif i%3==1:[palla('salame',(x+q*.07,1.98,6.55),.042,(1,5,1)) for q in(-1,0,1)]
    else:K.tube('salsic',[(x+.05*math.sin(t*2),2.3-.13*t,6.55+.03*math.cos(t*2)) for t in np.linspace(0,5,26)],.018,7)
fac(K,'insmac','z-',D-.05,-1.7,1.7,1.0,1.7)
LMA=[(s*2.2,2.6,z) for s in(-1,1) for z in(1.7,3.9)]+[(0,2.6,2.8),(0,2.6,5.6),(0,2.5,6.3)];neon(K,LMA[:6],C)
# ================= MASCHERE: volti (nodi di maschere.glb, metri, centro del viso in 0, davanti verso z+)
MS={};RS=1   # RS 2 = volti leggeri per le pareti del negozio
def viso(K,m,y0,y1,k=1.,mento=0,naso=1,sc=(1,1,1),dove=None,bord=None):
    X0,Y0,Z0=dove or (0,0,0);sx,sy,sz=sc
    def P(u,v,d=0):
        y=y0+(y1-y0)*v;r=math.sqrt(max(.02,1-(y/.142)**2));w=.082*r**.75*(1.0 if y>-.03 else 1+.12*mento);a=u*1.42;x=(w+d)*math.sin(a);z=(.088*r**.45+d)*math.cos(a)-.0
        z+=naso*.026*math.exp(-(x/.012)**2)*math.exp(-((y+.012)/.026)**2)-.012*math.exp(-((abs(x)-.031)/.016)**2)*math.exp(-((y-.022)/.013)**2)+mento*.03*max(0,-(y+.02))/.1*math.exp(-(x/.045)**2)
        return (X0+x*sx,Y0+y*sy,Z0+z*sz)
    U=np.linspace(-1,1,25 if RS==1 else 11);V=np.linspace(0,1,17 if RS==1 else 8);K.grid(m,[[P(u,v) for u in U] for v in V],to=(X0,Y0,Z0+9*sz),crease=75)
    if bord:[K.tube(bord,[P(u,v,.002) for u in U],.0022,5 if RS==1 else 3) for v in(0,1)];[K.tube(bord,[P(u,v,.002) for v in V],.0022,5 if RS==1 else 3) for u in(-1,1)]
    return P
def occhi(K,P,gatto=0,cont='oro',dy=.022):
    for s in(-1,1):
        E=[];B=[]
        for t in np.linspace(0,2*math.pi,15)[:-1]:
            a=s*.385+.165*math.cos(t);y=dy+.0085*math.sin(t)*(1 if math.sin(t)>0 else .8)+gatto*s*.055*(a-s*.385);E.append((a/1.42,y));B.append((a/1.42*1.0+s*.0+(.03*math.cos(t))/1.42,y+.0045*math.sin(t)))
        f=lambda q,d:P(q[0],(q[1]-P.y0)/(P.y1-P.y0),d);c=(s*.385/1.42,dy);[K.quad('nero',f(c,.0035),f(E[i],.003),f(E[(i+1)%14],.003),f(c,.0035),to=f(c,9)) for i in range(14)];K.tube(cont,[f(q,.0025) for q in (B+B[:1] if RS==1 else B[::3]+B[:1])],.0018,5 if RS==1 else 3)
class _P:
    def __init__(s,f,y0,y1):s.f,s.y0,s.y1=f,y0,y1
    def __call__(s,u,v,d=0):return s.f(u,v,d)
def fatta(K,n,**kw):   # RS 1 = da indossare: si ferma sotto la visiera del cappellino
    T=(lambda y:.056) if RS==1 else (lambda y:y)
    if n=='volto':P=_P(viso(K,'perlb',-.115,T(.125),bord='oro',**kw),-.115,T(.125));occhi(K,P);[K.tube('oro',[P(u,(y-P.y0)/(P.y1-P.y0),.0025) for u,y in q],.0022,5) for q in([(-.15,-.068),(0,-.062),(.15,-.068)],[(-.15,-.068),(0,-.078),(.15,-.068)],*([[(-.62,.07),(-.3,.105),(0,.075),(.3,.105),(.62,.07)]] if RS==2 else []),[(-.75,-.02),(-.6,-.06),(-.7,-.08)],[(.75,-.02),(.6,-.06),(.7,-.08)])]
    if n=='bautta':P=_P(viso(K,'perlb',-.1,T(.095),mento=1.6,naso=1.25,bord='nero',**kw),-.1,T(.095));occhi(K,P,cont='nero')
    if n=='colomb':
        P=_P(viso(K,'violam',-.024,T(.075),naso=.7,bord='oro',**kw),-.024,T(.075));occhi(K,P,.6);[K.tube('oro',[P(s*(.55+.12*math.cos(t)*q),(.03+.022*math.sin(t)*q-P.y0)/(P.y1-P.y0),.003) for t in np.linspace(0,5.5,12)],.0016,4) for s in(-1,1) for q in(1,)]
        X0,Y0,Z0=kw.get('dove') or (0,0,0);sc=kw.get('sc',(1,1,1))
        for i in range(7):a=1.0+i*.17;b=(.06,.06,.055);L_=.13+.02*(i%2);K.grid(('violam','rosa','oro')[i%3],[[(X0+sc[0]*(b[0]+math.cos(a)*L_*t+q*.014*math.sin(math.pi*min(1,t+.12))*math.sin(a)),Y0+sc[1]*(b[1]+math.sin(a)*L_*t-q*.014*math.sin(math.pi*min(1,t+.12))*math.cos(a)),Z0+sc[2]*(b[2]-.03*t*t+.004*i)) for q in(-1,0,1)] for t in np.linspace(0,1,8)])
    if n=='medico':
        P=_P(viso(K,'perlb',-.045,T(.105),naso=0,bord='bruno',**kw),-.045,T(.105));X0,Y0,Z0=kw.get('dove') or (0,0,0);sc=kw.get('sc',(1,1,1));G_=[]
        for t in np.linspace(0,1,13):
            r=.036*(1-t)**.75+.003;cy=-.002-.075*t*t;cz=.07+.165*t;G_.append([(X0+sc[0]*r*.85*math.cos(a),Y0+sc[1]*(cy+r*math.sin(a)),Z0+sc[2]*cz) for a in np.linspace(0,2*math.pi,15)])
        K.grid('perlb',G_,crease=60)
        for s in(-1,1):K.tube('ottone',[P((s*.4+.2*math.cos(t))/1.42,(.036+.02*math.sin(t)-P.y0)/(P.y1-P.y0),.006) for t in np.linspace(0,2*math.pi,17)],.0035,6);c=P(s*.4/1.42,(.036-P.y0)/(P.y1-P.y0),.004);[K.quad('nero',c,*[P((s*.4+.19*math.cos(t))/1.42,(.036+.019*math.sin(t)-P.y0)/(P.y1-P.y0),.005) for t in(a,a+.4)],c,to=(c[0],c[1],c[2]+9*sc[2])) for a in np.arange(16)*.3927]
        K.tube('bruno',[P(u,.98,.004) for u in np.linspace(-1,1,15)],.005,6)
    if n=='gatto':
        P=_P(viso(K,'nerol',-.03,T(.09),naso=.5,bord='oro',**kw),-.03,T(.09));occhi(K,P,1.);X0,Y0,Z0=kw.get('dove') or (0,0,0);sc=kw.get('sc',(1,1,1));T_=lambda x,y,z:(X0+x*sc[0],Y0+y*sc[1],Z0+z*sc[2])
        for s in(-1,1):K.poly('nerol',[(0,0),(1,0),(1,1)],fr=lambda u,v:T_(s*(.026+.04*u-.006*v),.083-.018*u+.075*v*u-(0),.066-.012*u),to=T_(s*.05,.1,9));K.poly('oro',[(0,0),(1,0),(1,1)],fr=lambda u,v:T_(s*(.036+.022*u-.004*v),.089-.012*u+.045*v*u,.069-.01*u),to=T_(s*.05,.1,9));[K.tube('oro',[T_(s*.02,-.012-i*.007,.1),T_(s*.055,-.008-i*.012,.095),T_(s*.088,-.004-i*.018,.075)],.0009,4) for i in range(3)]
        K.lathe('rosa',X0,Z0+.115*sc[2],[(0,Y0-.018),(.008,Y0-.012),(0,Y0-.006)],8)
    if n=='arlec':
        P=_P(viso(K,'nerol',-.028,T(.105),naso=1.2,bord='oro',**kw),-.028,T(.105));C_=('rosso','verdeb','giallo','blub')
        for i in range(-4,5):
            for j in range(4):
                u=i*.22+(j%2)*.11;v=.42+j*.17
                if abs(u)>.92 or v>.95:continue
                K.quad(C_[(i+j*2)%4],P(u-.1,v,.0022),P(u,v-.15,.0022),P(u+.1,v,.0022),P(u,min(1,v+.15),.0022),to=P(u,v,9))
        occhi(K,P,.3)
MN=('volto','bautta','colomb','medico','gatto','arlec')
for n in MN:MS[n]=K=Kit(TILE);fatta(K,n)
RS=2;M2={}
for n in MN:M2[n]=K=Kit(TILE);fatta(K,n)
# ================= NEGOZIO DI MASCHERE 7,2 x 7 m
W,D,C=3.6,7.,3.;K,w=stanza(W,D,C,'damr','travi',1.75);NM=K;porta_(K,'vinol',.56,1.75,W)
for z in(1.4,3.2,5.0):K.box('trave',-W,W,C-.2,C,z-.09,z+.09,size=.5)
for s in(-1,1):
    K.box('legno',*sorted((s*(W-.03),s*(W-.5))),0,.8,.8,4.9,size=.5);K.box('legnoc',*sorted((s*(W-.03),s*(W-.54))),.8,.84,.78,4.92,size=.5);[K.box('legno',*sorted((s*(W-.02),s*(W-.06))),.95,2.6,z-.02,z+.02) for z in(.8,4.9)]
    for j,y in enumerate((1.2,1.68,2.16)):
        K.box('legno',*sorted((s*(W-.02),s*(W-.055))),y-.19,y-.17,.8,4.9)
    for i in range(6):   # teste di legno con la maschera sul piano
        z=1.15+i*.68;x=s*(W-.28);K.lathe('legnoc',x,z,[(.07,.84),(.07,.86),(.02,.88),(.02,.97)],14);palla('legnoc',(x,1.08,z),.1,(.82,1.25,.95))
K.box('legno',-.7,.7,0,.72,2.2,3.5,size=.4);K.box('vell',-.74,.74,.72,.75,2.16,3.54)
# manichino col mantello e il tricorno
for x,cc in((-2.7,'nero'),(2.7,'violam')):
    z=5.45;K.lathe(cc,x,z,[(.42,.02),(.36,.5),(.26,1.0),(.23,1.3),(.1,1.46),(.06,1.5)],22);palla('legnoc',(x,1.62,z),.1,(.82,1.25,.95));K.lathe('nero',x,z,[(.24,1.72),(.23,1.735),(.11,1.73),(.1,1.83),(0,1.85)],16);[K.tube('oro',[(x+.42*math.cos(t),.05,z+.42*math.sin(t)) for t in np.linspace(0,2*math.pi,25)],.008,5)]
K.box('legno',-1.9,1.9,0,.95,5.3,5.85,size=.4);K.box('legnoc',-1.96,1.96,.95,1.0,5.24,5.91,size=.4);fac(K,'insmas','z-',D-.04,-1.7,1.7,1.3,2.1)
for i,(x,c) in enumerate(((-1.4,'oro'),(-1.1,'rosso'),(-.8,'blub'),(-.5,'verdeb'))):K.lathe('vetroc',x,5.6,[(0,1.0),(.045,1.0),(.045,1.09)],12);K.lathe(c,x,5.6,[(0,1.005),(.04,1.005),(.04,1.07),(0,1.075)],12)
[cil(K,'legnoc',(-.15+i*.02,1.0,5.6),(-.2+i*.05,1.28,5.55+.03*i),.004,5) for i in range(5)];K.lathe('bianco',-.12,5.6,[(0,1.0),(.05,1.0),(.05,1.12)],12);K.box('nero',.9,1.3,1.0,1.1,5.45,5.75);K.box('nero',.94,1.26,1.1,1.36,5.7,5.73);fac(K,'schermo','z+',5.735,.96,1.24,1.12,1.34)
LNM=[(s*1.9,2.2,z) for s in(-1,1) for z in(1.4,3.2,4.7)]+[(0,2.2,2.8),(0,2.2,5.5),(0,2.3,6.5)]
for x,_,z in LNM[:8]:lampada(K,x,z,C-(.2 if min(abs(z-q) for q in(1.4,3.2,5.0))<.1 else 0),2.1,'ottone')
# ================= ABBIGLIAMENTO 8 x 8 m
W,D,C=4.,8.,3.1;K,w=stanza(W,D,C,'muro','sofb',1.85);AB=K;porta_(K,'nero',.56,1.85,W);K.box('legno',-W+.01,W-.01,.001,.006,.0,D,size=.5)
CV=('blub','bianco','rosso','nero','verdeb','giallo','grigiop','rosa','blum','arancf','celeste')
def maglia(x,y,z,c,riga=None,s=1,gir=0):   # maglia appesa vista di taglio lungo z
    A=[(-.2,0),(-.2,-.62),(.2,-.62),(.2,0),(.34,-.2),(.27,-.26),(.2,-.16),(.2,0),(.09,.05),(-.09,.05),(-.2,0),(-.2,-.16),(-.27,-.26),(-.34,-.2)]
    for d in(-.012,.012):[K.poly(c,P,fr=lambda u,v:(x+d,y+v,z+u*s),to=(x+d*999,y,z)) for P in([(-.2,-.62),(.2,-.62),(.2,.0),(.08,.05),(-.08,.05),(-.2,.0)],[(.2,.0),(.34,-.2),(.27,-.27),(.2,-.16)],[(-.2,.0),(-.34,-.2),(-.27,-.27),(-.2,-.16)])]
    if riga:[K.box(riga,x-.014,x+.014,y-.6+i*.1,y-.56+i*.1,z-.2*s,z+.2*s) for i in range(6)]
for s in(-1,1):
    x=s*(W-.45);cil(K,'nero',(x,1.55,.8),(x,1.55,3.0),.016,8);cil(K,'nero',(x,1.55,3.3),(x,1.55,5.2),.016,8);[cil(K,'nero',(x,0,z),(x,1.55,z),.016,8) for z in(.8,3.0,3.3,5.2)];[K.box('nero',x-.22,x+.22,0,.03,z-.02,z+.02) for z in(.8,3.0,3.3,5.2)]
    for k_ in range(2):
        z0=.9+k_*2.5
        for i in range(17):
            z=z0+i*(.12 if k_==0 else .108);c=CV[(i//2+k_*4+(s>0)*3)%11];K.poly(c,[(-.24,1.46),(-.26,.82),(.26,.82),(.24,1.46),(.07,1.51),(-.07,1.51)],fr=lambda u,v:(x+u,v,z),to=(x,1,z-9));K.poly(c,[(-.24,1.46),(-.26,.82),(.26,.82),(.24,1.46),(.07,1.51),(-.07,1.51)],fr=lambda u,v:(x+u,v,z+.03),to=(x,1,z+99));K.quad(c,(x-s*.24,1.46,z),(x-s*.24,1.46,z+.03),(x-s*.26,.82,z+.03),(x-s*.26,.82,z),to=(-s*99,1,z));cil(K,'nero',(x,1.51,z+.015),(x,1.57,z+.015),.004,4)
    X=s*(W-.03)
    for i,z in enumerate((1.3,2.4,3.7,4.8)):maglia(X-s*.03,2.55,z,('bianco','blub','rosso','nero')[(i+(s>0)*2)%4],('blub','bianco',None,'bianco')[(i+(s>0)*2)%4],1.05)
# tavolo con le maglie piegate, manichini, specchio, camerino
K.box('legnoc',-.7,.7,.68,.74,2.2,3.6,size=.4);[K.box('nero',x-.02,x+.02,0,.68,z-.02,z+.02) for x in(-.64,.64) for z in(2.26,3.54)];K.box('legnoc',-.66,.66,.25,.29,2.24,3.56,size=.4)
for i in range(3):
    for j in range(3):[K.box(CV[(i*3+j*2+q)%11],-.6+i*.42,-.26+i*.42,.74+q*.035,.772+q*.035,2.28+j*.44,2.62+j*.44) for q in range(4-(i+j)%2)]
def manich(x,z,top,pan,giro=1):
    K.lathe('acciaiot',x,z,[(0,0),(.17,0),(.17,.015),(.015,.02),(.015,.3)],16);[cil(K,pan,(x+q*.085,.12,z),(x+q*.075,.88,z),.072,12) for q in(-1,1)];K.lathe(pan,x,z,[(.0,.82),(.155,.84),(.16,.95),(0,.96)],16);K.lathe(top,x,z,[(.15,.93),(.145,1.05),(.175,1.28),(.165,1.4),(.07,1.47),(.0,1.47)],18);[cil(K,top,(x+q*.165,1.37,z),(x+q*.235,1.08,z+.03),.045,9) or cil(K,'perlb',(x+q*.235,1.08,z+.03),(x+q*.23,.83,z+.09),.03,8) for q in(-1,1)];K.lathe('perlb',x,z,[(.045,1.45),(.045,1.54)],10);palla('perlb',(x,1.63,z),.092,(.85,1.25,.95))
manich(-1.55,1.15,'rosso','blum');manich(1.55,1.15,'nero','grigiop');manich(-1.5,4.6,'giallo','nero') if 0 else None
fac(K,'specchiob','z-',D-.06,2.2,3.0,.3,2.2);K.box('ottone',2.15,3.05,.25,2.25,D-.055,D-.02);[K.grid('vell',[[(-3.6+u*1.3,y,6.95+.05*math.sin(u*40)) for u in np.linspace(0,1,34)] for y in(.05,1.2,2.3)],to=(-3,1,0))];cil(K,'ottone',(-3.95,2.32,6.95),(-2.25,2.32,6.95),.014,6);K.box('muro',-2.27,-2.2,0,2.5,6.9,D,size=.5)
K.box('legnoc',-1.8,1.8,0,.95,5.75,6.3,size=.4);K.box('nerom',-1.86,1.86,.95,1.0,5.69,6.36,size=.4);K.box('nero',.9,1.3,1.0,1.1,5.9,6.2);K.box('nero',.94,1.26,1.1,1.38,6.15,6.18);fac(K,'schermo','z+',6.185,.96,1.24,1.12,1.36);[K.box(CV[i],-1.3,-.95,1.0+i*.03,1.028+i*.03,5.85,6.15) for i in range(3)];K.box('cartone',-.6,-.3,1.0,1.34,5.95,6.1);K.tube('nero',[(-.52,1.34,6.02),(-.5,1.43,6.02),(-.4,1.43,6.02),(-.38,1.34,6.02)],.005,5)
fac(K,'insabb','z-',D-.03,-1.7,1.7,1.7,2.4)
LAB=[(s*1.9,2.7,z) for s in(-1,1) for z in(1.6,3.6)]+[(0,2.7,3.),(-1.5,2.7,6.2),(1.5,2.7,6.2),(0,2.2,7.2)];neon(K,LAB[:7],C)
# ================= FACCIATE
def vetrina(W,tel,ins,v1,v2,pt,H=3.05,ten=None,base_='perl',b0=.74,zoc=None):
    K=Kit(TILE);K.box(base_,-W/2,W/2,0,H,0,.08,size=.5);fac(K,v1,'z+',.1,-W/2+.14,-.6,b0+.06,2.3);fac(K,v2,'z+',.1,.6,W/2-.14,b0+.06,2.3);fac(K,pt,'z+',.1,-.46,.46,.04,2.3);telaio(K,tel,(-W/2+.07,-.53,.53,W/2-.07))
    for a0,a1 in((-W/2+.14,-.6),(.6,W/2-.14)):K.box(zoc or tel,a0,a1,0,b0,.07,.15,size=.3);K.box(tel,a0-.02,a1+.02,b0,b0+.06,.07,.21,size=.3)
    K.box(tel,-W/2-.04,W/2+.04,2.4,2.86,.06,.2,size=.4);fac(K,ins,'z+',.204,-W/2,W/2,2.42,2.84)
    if ten:tenda(K,ten,W-.1,2.88,3.18,.8)
    return K
FC=dict(ristorante=vetrina(4.6,'verdes','scrittarist','vetri1','vetri2','portari',3.15),burger=vetrina(4.2,'rosso','scrittaburger','vetbu1','vetbu2','portabu',ten='rosso'),sushi=vetrina(4.2,'nerom','scrittasushi','vetsu1','vetsu2','portasu'),kebab=vetrina(4.2,'arancf','scrittakebab','vetke1','vetke2','portake',ten='arancf',zoc='azz2'),gelateria=vetrina(4.2,'rosa','scrittagel','vetge1','vetge2','portage',ten='rosa'),
    macelleria=vetrina(4.2,'rossoc','scrittamac','vetma1','vetma2','portama',ten='rossoc'),maschere=vetrina(4.2,'vinol','scrittamas','vetms1','vetms2','portams'),abiti=vetrina(4.6,'nerom','scrittaabi','vetab1','vetab2','portaab',3.15,b0=.3))
K=FC['ristorante'];[(K.lathe('ottone',x,.42,[(0,0),(.15,0),(.19,.36),(.2,.38),(0,.38)],14),[palla('foglia',(x,.62,.42),.23,(1,1.05,1))]) for x in(-.9,.9)];K.box('oro',-2.35,2.35,2.86,2.89,.06,.23)
K=FC['sushi'];[(K.lathe('rosso',x,.42,[(0,1.85),(.09,1.85),(.15,1.97),(.15,2.1),(.09,2.22),(0,2.22)],14),cil(K,'nero',(x,2.22,.42),(x,2.42,.2),.008,5)) for x in(-.85,.85)]
K=FC['gelateria'];K.lathe('biscotto',-1.7,.42,[(.03,.0),(.05,.05),(.2,.9),(.21,.94)],16);[K.lathe(g,-1.7,.42,[(.21-i*.04,.92+i*.17),(.23-i*.04,1.0+i*.17),(.13-i*.03,1.13+i*.17),(0,1.16+i*.17)],16) for i,g in enumerate(('fragol','fior','pistc'))]
# ================= immagini
def ptx2():
    o=ptx();q=np.random.RandomState(12)
    a=np.ones((256,256,3));im=Image.fromarray(np.uint8(a*np.array((34,66,54))));d=ImageDraw.Draw(im)
    for x in(0,128,256):
        for y in(0,128,256):d.ellipse((x-26,y-40,x+26,y+40),outline=(70,104,84),width=3);d.ellipse((x+64-14,y+64-22,x+64+14,y+64+22),outline=(70,104,84),width=3)
    o['damv']=wp(im,82);im=Image.fromarray(np.uint8(a*np.array((112,26,38))));d=ImageDraw.Draw(im)
    for x in(0,128,256):
        for y in(0,128,256):d.ellipse((x-26,y-40,x+26,y+40),outline=(150,50,56),width=3);d.ellipse((x+64-14,y+64-22,x+64+14,y+64+22),outline=(150,50,56),width=3)
    o['damr']=wp(im,82);w_=tex.wood(512);w_=w_/w_.mean((0,1));o['barc']=tex.webp(np.clip((1+(w_-1)*.35)*np.array((206,184,148)),0,255),80)
    im,d=I_(256,256,(236,234,226));[(d.polygon([(x+32,y+4),(x+60,y+32),(x+32,y+60),(x+4,y+32)],fill=((38,96,140),(214,120,46))[((x+y)//64)%2]),d.ellipse((x+24,y+24,x+40,y+40),fill=(246,240,220))) for x in range(0,256,64) for y in range(0,256,64)];o['azz2']=wp(im,84)
    def ins(k,t,bg,fg,w=1024,h=98,s=60,f=FS):
        im,d=I_(w,h,bg)
        while f(s).getlength(t)>w-60:s-=2
        d.text((w//2,h//2),t,font=f(s),fill=fg,anchor='mm');o[k]=wp(im,90)
    ins('scrittarist','R I S T O R A N T E',(22,54,44),(236,202,124));ins('scrittaburger','BURGER & PATATINE',(196,34,34),(255,226,90),f=lambda s:FN(1,s));ins('scrittasushi','S U S H I',(24,22,26),(240,236,226));ins('scrittakebab','K E B A B',(226,112,30),(255,250,236),f=lambda s:FN(1,s));ins('scrittagel','G E L A T E R I A',(236,140,166),(255,255,255));ins('scrittamac','M A C E L L E R I A',(140,24,30),(255,240,226));ins('scrittamas','M A S C H E R E',(84,24,44),(240,206,124));ins('scrittaabi','A B B I G L I A M E N T O',(24,22,28),(250,248,244),s=54);ins('cucinar','A L T A   C U C I N A',(22,54,44),(236,202,124),512,66,32)
    ins('insmac','CARNI SCELTE',(140,24,30),(255,240,226),680,140,70);ins('insmas','FATTE A MANO',(84,24,44),(240,206,124),680,160,70);ins('insabb','NUOVI ARRIVI',(24,22,28),(250,248,244),680,140,66)
    for i,(t,p) in enumerate((('Bistecche','manzo'),('Salsicce','maiale'),('Pollo','ruspante'),('Costate','manzo'),('Hamburger','tritato fresco'),('Salami','stagionati'))):im,d=I_(224,96,(28,32,38));d.text((112,34),t,font=FN(1,32),fill=(255,255,255),anchor='mm');d.text((112,74),p,font=FN(0,21),fill=(255,190,170),anchor='mm');o['cm%d'%i]=wp(im,86)
    def menu(k,tit,L,bg,fg,ac,w=720,h=300):
        im,d=I_(w,h,bg);d.text((w//2,30),tit,font=FN(1,34),fill=ac,anchor='mm');n=(len(L)+1)//2;[d.text((40+(i//n)*(w//2),80+(i%n)*((h-100)//n)),t,font=FN(1,25),fill=fg,anchor='lm') for i,t in enumerate(L)];o[k]=wp(im,86)
    menu('menuburger','SCEGLI IL TUO MENU',['Hamburger','Doppio burger','Menu completo','Patatine','Crocchette di pollo','Cola'],(30,26,26),(255,250,240),(255,206,60),900,140*2);menu('menusushi','SUSHI · RAMEN',['Nigiri','Maki','Ramen','Gyoza','Tè verde','Sakè no'][:5],(28,24,24),(246,240,228),(230,70,60),720,270);menu('menukebab','KEBAB',['Panino kebab','Dürüm','Piatto kebab','Falafel'],(44,30,22),(255,246,230),(255,170,60),720,280);menu('menugel','I NOSTRI GUSTI',['Fior di latte','Cioccolato','Pistacchio','Fragola','Limone','Nocciola','Stracciatella','Mirtillo','Mango','Menta'],(255,246,248),(120,70,80),(226,90,130),900,245)
    def scena(f,w=300,h=280):
        im,d=I_(w,h,(255,250,240));f(im,d);return wp(im,84)
    def pb(c):
        def f(im,d):d.rectangle((0,0,300,280),fill=c);d.pieslice((60,50,240,190),180,360,fill=(214,150,84));d.rectangle((54,120,246,134),fill=(90,170,70));d.rectangle((60,134,240,160),fill=(96,52,34));d.polygon([(60,134),(240,134),(210,156),(150,142),(100,158)],fill=(255,206,60));d.rounded_rectangle((60,160,240,190),12,fill=(214,150,84));d.text((150,236),'100% BUONO',font=FN(1,30),fill=(255,255,255),anchor='mm')
        return f
    o['postb1']=scena(pb((206,40,36)));o['postb2']=scena(pb((240,150,30)))
    def onda(im,d):
        d.rectangle((0,0,450,300),fill=(236,226,200));d.ellipse((290,40,370,120),fill=(206,60,48));[d.polygon([(0,300)]+[(x,170+i*34+18*math.sin(x/38+i*1.7)) for x in range(0,460,10)]+[(450,300)],fill=((60,110,150),(38,82,124),(24,58,96),(16,42,74))[i]) for i in range(4)];[d.line([(x,168+i*34+18*math.sin(x/38+i*1.7)) for x in range(0,460,10)],fill=(246,246,240),width=4) for i in range(4)]
    o['onda']=scena(onda,450,300)
    def mos(im,d):
        for r in range(9,0,-1):
            c=((38,96,140),(236,226,200),(214,120,46),(24,60,96),(240,190,90),(60,140,130),(236,226,200),(180,60,40),(38,96,140))[r-1];d.regular_polygon((175,138,r*20),8,rotation=r*11,fill=c)
    o['mosaico']=scena(mos,350,275)
    def pg(im,d):
        d.rectangle((0,0,300,288),fill=(190,232,224));d.polygon([(110,150),(190,150),(150,268)],fill=(222,168,98));[d.line((110+i*13,150,150,268),fill=(186,130,70),width=2) for i in range(7)];d.ellipse((96,96,166,166),fill=(240,130,150));d.ellipse((136,96,206,166),fill=(255,246,220));d.ellipse((112,48,190,122),fill=(160,206,120));d.ellipse((142,34,160,52),fill=(210,40,50))
    o['postg']=scena(pg,300,288)
    def riflesso(im):
        w,h=im.size;mk=Image.new('L',(w,h),0);ImageDraw.Draw(mk).polygon([(30,h),(150,0),(200,0),(80,h)],fill=30);im.paste(Image.new('RGB',(w,h),(255,255,255)),(0,0),mk);return wp(im,84)
    def sala(seed,top,bot,cose,h=320):
        im=fondo(320,h,top,bot);d=ImageDraw.Draw(im);cose(d,np.random.RandomState(seed));return riflesso(im)
    lamp=lambda d,c:[(d.line((x,0,x,60),fill=(30,28,28),width=2),d.polygon([(x-24,82),(x+24,82),(x+9,58),(x-9,58)],fill=c),d.ellipse((x-10,76,x+10,94),fill=(255,240,190))) for x in(80,240)]
    def ri(d,q):
        lamp(d,(206,160,80))
        for x in(80,240):d.polygon([(x-60,220),(x+60,220),(x+70,320),(x-70,320)],fill=(250,248,242));d.rectangle((x-3,184,x+3,220),fill=(250,250,244));d.ellipse((x-5,170,x+5,188),fill=(255,214,110));[d.ellipse((x+s*34-12,192,x+s*34+12,214),outline=(230,236,240),width=2) for s in(-1,1)]
    def bu(d,q):lamp(d,(206,40,36));[(d.pieslice((x-50,170,x+50,250),180,360,fill=(214,150,84)),d.rectangle((x-54,210,x+54,218),fill=(90,170,70)),d.rectangle((x-50,218,x+50,234),fill=(96,52,34)),d.rounded_rectangle((x-50,234,x+50,252),8,fill=(214,150,84))) for x in(80,240)];d.rectangle((0,252,320,320),fill=(196,34,34));d.text((160,286),'MENU 9',font=FN(1,40),fill=(255,226,90),anchor='mm')
    def su(d,q):[(d.ellipse((x-26,50,x+26,110),fill=(206,50,42)),[d.line((x-24,60+i*12,x+24,60+i*12),fill=(160,30,26)) for i in range(4)]) for x in(70,250)];[(d.rounded_rectangle((20+i*60,190+j*56,68+i*60,212+j*56),8,fill=(250,248,240)),d.rounded_rectangle((16+i*60,180+j*56,72+i*60,200+j*56),8,fill=((244,130,90),(190,40,50))[(i+j)%2])) for i in range(5) for j in range(2)];d.rectangle((0,284,320,320),fill=(26,22,24))
    def ke(d,q):[(d.polygon([(x-20,250),(x+20,250),(x+42,90),(x-42,90)],fill=(150,84,46)),[d.line((x-38,100+i*14,x+38,106+i*14),fill=(112,58,30),width=3) for i in range(10)],d.line((x,60,x,270),fill=(200,206,210),width=4)) for x in(90,230)];d.rectangle((0,262,320,320),fill=(196,200,204))
    def ge(d,q):[d.pieslice((8+i*62,150+j*58,66+i*62,230+j*58),180,360,fill=((255,246,220),(110,64,42),(160,206,120),(240,130,150),(250,236,130),(196,150,96),(150,130,200),(250,180,70),(170,226,206))[(i*2+j)%9]) for j in range(2) for i in range(5)];[d.rectangle((0,190+j*58,320,200+j*58),fill=(206,212,216)) for j in range(2)];d.rectangle((0,262,320,320),fill=(255,255,255));d.text((160,290),'artigianale',font=FS(34),fill=(226,90,130),anchor='mm')
    def ma(d,q):[d.line((0,40,320,40),fill=(180,186,190),width=5)];[(d.line((x,40,x,60),fill=(90,90,90),width=2),d.ellipse((x-26,56,x+26,150),fill=(176,86,70)),d.ellipse((x-14,60,x+14,84),fill=(244,226,206))) for x in(50,160,270)];[(d.ellipse((12+i*62,186+j*46,62+i*62,220+j*46),fill=(246,226,210)),d.ellipse((17+i*62,190+j*46,57+i*62,216+j*46),fill=(186,40,44))) for i in range(5) for j in range(2)];d.rectangle((0,276,320,320),fill=(250,250,248))
    def ms(d,q):
        for i,(x,y,c) in enumerate(((70,90,(244,240,230)),(160,80,(120,50,150)),(250,92,(26,24,28)),(110,214,(214,170,80)),(210,214,(190,40,50)))):
            d.ellipse((x-36,y-48,x+36,y+48),fill=c);[d.ellipse((x+s*16-9,y-14,x+s*16+9,y-4),fill=(12,10,14)) for s in(-1,1)];d.arc((x-40,y-52,x+40,y+52),0,360,fill=(224,184,90),width=4);[d.line((x+20,y-40,x+44+k*8,y-78+k*10),fill=((224,184,90),(200,70,120))[k%2],width=5) for k in range(3 if i%2 else 0)]
    def ab(seed):
        def f(d,q):
            for x,c,p in((90,((200,40,44),(36,70,130),(244,244,240))[seed%3],(40,46,70)),(230,((30,30,36),(240,196,70),(60,120,90))[seed%3],(196,186,164))):d.ellipse((x-17,40,x+17,84),fill=(232,226,214));d.polygon([(x-44,100),(x+44,100),(x+34,210),(x-34,210)],fill=c);[d.polygon([(x+s*40,100),(x+s*58,180),(x+s*46,184),(x+s*30,124)],fill=c) for s in(-1,1)];[d.polygon([(x+s*2,208),(x+s*34,208),(x+s*28,350),(x+s*8,350)],fill=p) for s in(-1,1)]
        return f
    S=dict(ri=(ri,(60,72,62),(150,120,84)),bu=(bu,(120,60,44),(236,180,110)),su=(su,(70,54,46),(150,116,84)),ke=(ke,(110,80,60),(226,180,130)),ge=(ge,(196,236,228),(255,240,244)),ma=(ma,(236,240,240),(210,216,218)),ms=(ms,(92,24,40),(140,50,54)))
    for k,(f,a_,b_) in S.items():o['vet%s1'%k]=sala(1,a_,b_,f);o['vet%s2'%k]=sala(5,a_,b_,f)
    o['vetab1']=sala(0,(236,232,226),(206,200,192),ab(0),380);o['vetab2']=sala(1,(236,232,226),(206,200,192),ab(1),380)
    def porta(c,t,g):
        im,d=I_(180,400,c);[d.line((22,y,158,y),fill=tuple(max(0,min(255,v+20-y//7)) for v in g)) for y in range(24,270)];d.rectangle((22,300,158,378),outline=tuple(int(v*.7) for v in c),width=5);d.rectangle((40,120,140,156),fill=(250,246,232));d.text((90,138),t,font=FN(1,17),fill=(40,36,34),anchor='mm');d.ellipse((160,206,172,218),fill=(226,184,96));return wp(im)
    for k,c,g in(('ri',(22,54,44),(150,120,84)),('bu',(196,34,34),(236,180,110)),('su',(24,22,26),(150,116,84)),('ke',(226,112,30),(226,180,130)),('ge',(236,140,166),(226,240,236)),('ma',(140,24,30),(220,224,226)),('ms',(84,24,44),(140,60,60)),('ab',(24,22,28),(222,216,208))):o['porta'+k]=porta(c,'APERTO',g)
    return o
if __name__=='__main__':
    # maschere alle pareti, sulle teste e sul tavolo del negozio: copie girate dei volti
    MF={n:finish(k,1) for n,k in MS.items()};ML={n:finish(k,1) for n,k in M2.items()}
    IN={n:finish(k,m) for n,k,m in(('ristorante',RI,.75),('burger',BU,.75),('sushi',SU,.75),('kebab',KE,.75),('gelateria',GE,.75),('macelleria',MA,.75),('maschere',NM,.75),('abiti',AB,.75))}
    R_=IN['maschere'];P_=[]
    for s in(-1,1):
        G=np.array([[0,0,-s],[0,1,0],[s,0,0]],float)   # z+ del volto → verso il centro (−s lungo x)
        for j,y in enumerate((1.2,1.68,2.16)):
            for i in range(8):P_.append((MN[(i*2+j*3+(s>0))%6],(s*3.53,y,1.12+i*.5),G,1.3))
        for i in range(6):P_.append((MN[(i+(s>0)*3)%6],(s*3.32,1.09,1.15+i*.68),G,1.0))
    for i in range(6):P_.append((MN[i],(-.5+(i%3)*.5,.78,2.55+(i//3)*.6),np.array([[1,0,0],[0,.35,.94],[0,-.94,.35]],float)@np.diag([1,1,1.]),1.2))
    P_+=[('bautta',(-2.7,1.63,5.45),np.array([[-1,0,0],[0,1,0],[0,0,-1]],float),1.05),('colomb',(2.7,1.63,5.45),np.array([[-1,0,0],[0,1,0],[0,0,-1]],float),1.05)]
    add={}
    for n,T_,G,sc in P_:
        for m,d in ML[n].items():add.setdefault(m,[]).append((d['V']@G.T*sc+np.array(T_),d['N']@G.T,d['F'],d.get('U')))
    for m,L_ in add.items():
        base_=R_.get(m);V=[];N=[];F=[];U=[];o=0
        if base_ is not None:V.append(base_['V']);N.append(base_['N']);F.append(base_['F']);U.append(base_.get('U'));o=len(base_['V'])
        for v,n,f,u in L_:V.append(v);N.append(n);F.append(f+o);U.append(u);o+=len(v)
        R_[m]=dict(V=np.concatenate(V),N=np.concatenate(N),F=np.concatenate(F),U=np.concatenate(U) if all(u is not None for u in U) else None)
    LL=dict(ristorante=(LRI,.5),burger=(LBU,.6),sushi=(LSU,.55),kebab=(LKE,.6),gelateria=(LGE,.62),macelleria=(LMA,.62),maschere=(LNM,.5),abiti=(LAB,.62))
    for n,R_ in IN.items():
        R_['semi']=R_.pop('pav')
        if '--svelto' in sys.argv:
            for d in R_.values():d['E']=np.ones((len(d['V']),3))*.9
        else:emis(R_,ray_of([(R_,0)]),LL[n][0],True,72,LL[n][1])
    CF_={n:finish(k,1) for n,k in C2.items()}
    for R_ in CF_.values():
        for d in R_.values():d['E']=np.ones((len(d['V']),3))*(.72+.5*np.clip(d['N'][:,1:2],-.3,1)+.12*np.clip(d['N'][:,:1],-1,1))
    FU={n:finish(k,2) for n,k in FC.items()};T_=ptx2();L=lambda *a:tuple((c/255)**2.2 for c in a)
    _k=open('servizi.py').read();i0=_k.index('    col=dict(');exec(_k[i0:_k.index("    G=('strada'",i0)].replace('\n        ','\n ').strip())
    col.update(oro=L(226,178,84),lino=L(250,248,242),rame=L(196,110,66),panec=L(218,166,98),trave=L(104,62,40),pelleb=L(120,40,36),salmone=L(248,136,92),tonno=L(196,44,56),brodo=L(206,146,78),pastac=L(246,218,150),frittoc=L(222,156,70),fior=L(255,248,226),ciocg=L(96,54,36),pistc=L(166,204,116),fragol=L(242,130,150),limong=L(252,240,150),nocg=L(196,148,96),stracc=L(240,232,214),mirt=L(140,110,180),mangog=L(252,182,72),menta=L(166,226,206),biscotto=L(222,164,92),
        carner=L(178,34,42),grasso=L(248,232,214),salsic=L(190,84,74),pollo=L(246,206,160),tritato=L(196,60,60),salame=L(140,44,44),prosc=L(196,110,84),spiedo=L(150,84,46),fuoco=L(255,128,30),violam=L(112,42,140),nerol=L(34,32,40),bruno=L(96,58,36),verdes=L(22,54,44),rossoc=L(140,24,30),vinor=L(116,20,34),birra=L(236,176,58),foglia=L(66,126,60),blus=L(26,64,128))
    G=('strada','luce','schermo','ledv','fuoco')
    def scrivi(f,NP,un):
        lu=lambda m,d:(np.ones_like(d['E']) if m in G else np.clip(1-np.exp(-2.1*d['E']),.02,1)) if un else np.ones((len(d['V']),3))
        TT={} if f in('maschere.glb','cibi2.glb') else T_;im=[k for k in TT if any(k in R_ for _,R_ in NP)];mats=[];ix={};nodi=[];ex=lambda:dict(doubleSided=True,**({'extensions':dict(KHR_materials_unlit={})} if un else {}));tt={'legno':L(150,104,64),'legnoc':L(196,150,100),'nerom':L(30,26,34)}
        def mat(m):
            if m not in ix:ix[m]=len(mats);mats.append((m,im.index(m) if m in im else None,(1,1,1),ex()))
            return ix[m]
        for n,R_ in NP:
            p=[];V=[];N=[];Fa=[];Co=[];o=0
            for m,d in R_.items():
                if m in TT:p.append((mat(m),d['V'],None if un else d['N'],d['U'],(lu(m,d)*65535).astype(np.uint16),d['F']))
                else:
                    c=col.get(m) or tt.get(m)
                    if not c:raise SystemExit('manca il colore '+m)
                    V.append(d['V']);N.append(d['N']);Fa.append(d['F']+o);o+=len(d['V']);Co.append(lu(m,d)*np.array(c))
            if V:p.append((mat('tinte'),np.concatenate(V),None if un else np.concatenate(N),None,(np.clip(np.concatenate(Co),0,1)*65535).astype(np.uint16),np.concatenate(Fa)))
            nodi.append((n,p))
        glb(f,nodi,mats,[TT[k] for k in im]);print(f,round(os.path.getsize(f)/1e6,2),'MB',len(mats),'materiali',sum(len(d['F']) for _,R_ in NP for d in R_.values()),'triangoli')
    for n in IN:scrivi(n+'-dentro.glb',[('dentro',IN[n])],True);scrivi(n+'-fuori.glb',[('fuori',FU[n])],False)
    scrivi('cibi2.glb',list(CF_.items()),True);scrivi('maschere.glb',list(MF.items()),False)
