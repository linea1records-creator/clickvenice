# Albergo (hall con la reception e camera, 10 x 13 m), negozio di souvenir (7,2 x 7 m) e souvenir.glb (dieci ricordi + la vetrinetta di casa). Nomi generici, nessun marchio vero; oggetti disegnati da zero.
# Solidi uguali in `NEG.albergo` / `NEG.souvenir`, nodi uguali in `SOUV` di gtvenice.js; nodo `porta` = porta della camera (sparisce quando si paga). Uso: python3 alberghi.py [--svelto]
_q=open('locali2.py').read();exec(_q.rsplit("\nif __name__=='__main__':",1)[0])
SN={}
def ns(n):SN[n]=K=Kit(TILE);return K
# ================= RICORDI: base a y 0, centro in 0, davanti verso z+
def rialto(K,z,y0,s,m='perlb'):   # un ponte ad arco stilizzato
    A=np.linspace(0,math.pi,13);K.poly(m,[(-.06*s,0),(-.06*s,.012*s)]+[(-.06*s*math.cos(t),.012*s+.03*s*math.sin(t)) for t in A[1:-1]]+[(.06*s,.012*s),(.06*s,0),(.04*s,0)]+[(.04*s*math.cos(t),.022*s*math.sin(t)) for t in A[1:-1]]+[(-.04*s,0)],fr=lambda u,v:(u,y0+v,z),to=(0,y0,z+9))
def calamita(K):
    K.box('nero',-.05,.05,0,.006,-.02,.03);K.box('blub',-.055,.055,.004,.085,-.006,.004);K.box('celeste',-.05,.05,.04,.08,.004,.006);K.box('verdeb',-.05,.05,.009,.024,.004,.007);rialto(K,.0085,.02,.8);K.lathe('oro',.034,.006,[(0,.062),(.008,.068),(0,.076)],10)
def sfneve(K):
    K.lathe('rosso',0,0,[(0,0),(.055,0),(.058,.012),(.044,.032),(0,.032)],22);K.tube('oro',[(.0575*math.cos(t),.012,.0575*math.sin(t)) for t in np.linspace(0,2*math.pi,23)],.0022,5);K.lathe('bianco',0,0,[(0,.036),(.036,.036),(.02,.041),(0,.043)],16)
    campan(K,0,.04,0,.34);
    for i in range(26):a=i*2.4;b=math.acos(1-1.55*(i+.5)/26);palla('bianco',(.043*math.sin(b)*math.cos(a),.077+.043*math.cos(b),.043*math.sin(b)*math.sin(a)),.0021)
    for t in(0,math.pi/3,2*math.pi/3):K.tube('vetroc',[(.05*math.sin(q)*math.cos(t),.08+.05*math.cos(q),.05*math.sin(q)*math.sin(t)) for q in np.linspace(-2.35,2.35,19)],.0011,4)
def campan(K,x,y,z,s):
    b=lambda m,r,a,c:K.box(m,x-r*s,x+r*s,y+a*s,y+c*s,z-r*s,z+r*s);b('perlb',.03,0,.012);b('mattc',.021,.012,.13)
    for q in(-.011,0,.011):
        for d in(-1,1):K.box('salame',x+(q-.0022)*s,x+(q+.0022)*s,y+.016*s,y+.126*s,z+d*.0212*s-.0004,z+d*.0212*s+.0004);K.box('salame',x+d*.0212*s-.0004,x+d*.0212*s+.0004,y+.016*s,y+.126*s,z+(q-.0022)*s,z+(q+.0022)*s)
    b('perlb',.0235,.13,.135);b('nero',.016,.135,.155);[K.box('perlb',x+(q-.003)*s,x+(q+.003)*s,y+.135*s,y+.155*s,z+(w_-.003)*s,z+(w_+.003)*s) for q in(-.018,-.006,.006,.018) for w_ in(-.018,-.006,.006,.018) if max(abs(q),abs(w_))>.01];b('perlb',.0235,.155,.16);b('mattc',.019,.16,.174);b('perlb',.021,.174,.177)
    P=[(x+a*.0195*s,y+.177*s,z+c*.0195*s) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))];T_=(x,y+.232*s,z);[K.quad('verdec',P[i],P[(i+1)%4],T_,T_,to=((P[i][0]+P[(i+1)%4][0]-2*x)*99+x,y,(P[i][2]+P[(i+1)%4][2]-2*z)*99+z)) for i in range(4)];palla('oro',(x,y+.237*s,z),.005*s)
def gondoletta(K):
    n=25;L_=np.linspace(-1,1,n);H=lambda t:.026+.05*abs(t)**4+(.018 if t>0 else .006)*abs(t)**9;B=lambda t:.021*(1-abs(t)**2.4)+.0012
    for s in(-1,1):K.grid('nero',[[(t*.13,.016+(H(t)-.016)*v+(.0+abs(t)**4*.03)*(1-v),s*B(t)*(.35+.65*v**.6)) for t in L_] for v in np.linspace(0,1,5)],to=(0,.03,s*9));K.tube('oro',[(t*.13,H(t),s*B(t)) for t in L_],.0011,4)
    K.grid('legno',[[(t*.105,.022,s*B(t)*.8) for t in L_] for s in(-1,1)],to=(0,9,0));K.grid('nero',[[(t*.13,.0165+abs(t)**4*.03,s*B(t)*.35) for t in L_] for s in(-1,1)],to=(0,-9,0))
    K.box('rosso',-.03,.008,.022,.033,-.014,.014);K.box('rosso',-.034,-.028,.022,.05,-.013,.013);K.box('oro',-.035,-.027,.05,.052,-.013,.013)
    K.poly('acciaiot',[(.124,.07),(.14,.074),(.142,.104),(.13,.112),(.118,.106),(.122,.096),(.13,.098)],fr=lambda u,v:(u,v,.0012),to=(0,0,9));K.poly('acciaiot',[(.124,.07),(.14,.074),(.142,.104),(.13,.112),(.118,.106),(.122,.096),(.13,.098)],fr=lambda u,v:(u,v,-.0012),to=(0,0,-9));[K.box('acciaiot',.134,.15,.05+i*.0062,.053+i*.0062,-.0012,.0012) for i in range(6)]
    for x in(-.07,.07):K.box('legnoc',x-.006,x+.006,0,.024,-.022,.022)
    K.box('legnoc',-.09,.09,0,.005,-.026,.026)
def vaso(K):
    pr=[(0,0),(.026,0),(.03,.006),(.022,.018),(.042,.06),(.046,.09),(.032,.125),(.018,.145),(.02,.16),(.034,.172),(.031,.172),(.016,.158),(.013,.145)]
    K.lathe('vblu',0,0,pr,26)
    for i in range(9):   # filigrane bianche e d'oro a spirale
        K.tube(('bianco','oro','celeste')[i%3],[((r+.0007)*math.cos(i*.698+t*1.5),y,(r+.0007)*math.sin(i*.698+t*1.5)) for t,(r,y) in zip(np.linspace(0,1,17),[(np.interp(y,[.018,.06,.09,.125,.145],[.022,.042,.046,.032,.018]),y) for y in np.linspace(.02,.143,17)])],.0011,4)
def cavallino(K):
    m='vambra';palla(m,(0,.075,0),.021,(1.75,1,.9));palla(m,(-.022,.077,0),.02,(1,1.05,.95));K.tube(m,[(.024,.082,0),(.036,.1,0),(.043,.12,0),(.045,.13,0)],.0115,9);palla(m,(.056,.13,0),.0095,(1.75,.9,.85),.0);palla(m,(.07,.126,0),.0062);[K.lathe(m,.045,s*.005,[(.0035,.138),(0,.151)],7) for s in(-1,1)]
    for x,s,k in((.024,1,.012),(.026,-1,-.006),(-.026,1,-.01),(-.024,-1,.012)):K.tube(m,[(x,.07,s*.009),(x+k*.5,.045,s*.01),(x+k*.1,.024,s*.01),(x+k*.2,.006,s*.01)],.0055,7);palla('vblu',(x+k*.25,.006,s*.01),.0066,(1.1,.7,1))
    K.tube('vblu',[(-.038,.086,0),(-.056,.088,0),(-.064,.066,.002),(-.06,.04,.004),(-.066,.026,.004)],.0052,7);K.tube('vblu',[(.044,.143,0),(.034,.128,0),(.026,.11,0),(.014,.096,0)],.0062,7);K.lathe('vetroc',0,0,[(0,0),(.05,0),(.05,.004),(0,.005)],22);[palla('nero',(.059,.134,s*.0075),.0014) for s in(-1,1)]
def masch(K):
    global RS
    r=RS;RS=2;fatta(K,'colomb',dove=(0,.075,-.055),sc=(.75,.75,.75));RS=r;K.box('legnoc',-.03,.03,0,.008,-.02,.03);cil(K,'legnoc',(0,.006,0),(0,.07,.0),.004,6)
def leone(K):
    m='bronzo';K.box('perlb',-.06,.06,0,.014,-.026,.026);K.box('perlb',-.054,.054,.014,.02,-.021,.021);palla(m,(-.004,.066,0),.017,(2.1,1,.95));palla(m,(.026,.071,0),.019,(1,1.1,1));palla(m,(.043,.088,0),.0195,(.9,1.1,1.05));palla('oro',(.05,.09,0),.0135,(1,1.05,.95));palla('oro',(.062,.085,0),.0065,(1.1,.8,1));[palla('nero',(.0605,.0935,s*.006),.0017) for s in(-1,1)];[palla(m,(.042,.109,s*.011),.0045) for s in(-1,1)]
    for a in range(9):t=a*.698;palla(m,(.036-.004*math.cos(t),.087+.019*math.cos(t),.018*math.sin(t)),.0085)
    for x,s in((.03,-1),(-.03,1),(-.034,-1)):K.tube(m,[(x,.062,s*.01),(x+.003,.04,s*.011),(x,.024,s*.011)],.0062,7);palla(m,(x+.004,.0235,s*.011),.0068,(1.4,.6,1))
    K.tube(m,[(.03,.062,.01),(.042,.054,.013),(.048,.046,.013)],.0062,7);K.box('bianco',.04,.066,.02,.044,.003,.023);K.box('rosso',.039,.067,.02,.022,.002,.024);[K.box('nero',.0462+i*.007,.05+i*.007,.03,.031,.0231,.0234) for i in range(2)]
    K.tube(m,[(-.038,.07,0),(-.054,.074,0),(-.06,.094,0),(-.05,.106,0)],.0032,6);palla(m,(-.049,.108,0),.006)
    for s in(-1,1):
        for i in range(6):a=2.55-i*.2;l=.066-.004*i;K.grid(('oro',m)[i%2],[[(.018+math.cos(a)*l*t-q*.0055*math.sin(a),.076+math.sin(a)*l*t*.95+.012*t+q*.0055*math.cos(a),s*(.013+.014*t)) for q in(-1,1)] for t in np.linspace(0,1,5)],to=(0,.1,s*9))
def bricolina(K):
    K.lathe('verdec',0,0,[(0,0),(.05,0),(.046,.006),(0,.008)],20)
    for i in range(3):a=i*2.094+.5;p=(.024*math.cos(a),.004,.024*math.sin(a));q=(.008*math.cos(a),.15-.008*i,.008*math.sin(a));cil(K,'legno',p,q,.0085,9);palla('legnoc',q,.0087,(1,.5,1))
    K.lathe('nero',0,0,[(.0225,.1),(.0225,.108),(.019,.108)],14);palla('bianco',(0,.158,0),.0095,(1.5,.85,.8),.5);palla('bianco',(.012,.167,-.007),.0058);palla('giallo',(.019,.166,-.0105),.0024,(2,.7,.7),.5);palla('grigiop',(-.003,.16,.001),.0092,(1.5,.65,.86),.5)
def patanella(K):
    n=21;T_=np.linspace(0,1,n);B=lambda t:.03*(1-max(0,(t-.45)/.55)**2.4)+.001;H=lambda t:.034+.012*t*t
    for s in(-1,1):K.grid('bianco',[[(-.09+.19*t,.008+(.012*max(0,t-.6)/.4)+(H(t)-.008-(.012*max(0,t-.6)/.4))*v,s*B(t)*(.7+.3*v)) for t in T_] for v in np.linspace(0,1,4)],to=(0,.03,s*9));K.tube('blub',[(-.09+.19*t,H(t),s*B(t)) for t in T_],.0024,5)
    K.grid('bianco',[[(-.09+.19*t,.008+.012*max(0,t-.6)/.4,s*B(t)*.7) for t in T_] for s in(-1,1)],to=(0,-9,0));K.grid('legnoc',[[(-.09+.19*t,.017+.01*t*t,s*B(t)*.93) for t in T_] for s in(-1,1)],to=(0,9,0));K.quad('bianco',(-.09,.008,-.021),(-.09,.034,-.031),(-.09,.034,.031),(-.09,.008,.021),to=(-9,0,0))
    K.box('blub',-.02,-.004,.018,.036,-.027,.027);K.box('legno',.028,.036,.03,.034,-.026,.026);K.box('nerol' if 0 else 'nero',-.112,-.092,.03,.066,-.011,.011);K.box('bianco',-.111,-.093,.05,.056,-.0115,.0115);K.box('nero',-.104,-.096,0,.03,-.003,.003);[K.box('legno',x-.004,x+.004,0,.012,-.024,.024) for x in(-.05,.05)];K.box('legno',-.07,.07,0,.004,-.027,.027)
RIC=dict(calamita=calamita,sfera=sfneve,gondoletta=gondoletta,campanile=lambda K:campan(K,0,0,0,.8),bricola=bricolina,barchetta=patanella,mascherina=masch,vaso=vaso,cavallino=cavallino,leone=leone);RL=list(RIC)
for n in RL:RIC[n](ns(n))
# vetrinetta di casa: 1,16 x 0,62 m, due ripiani da cinque posti (x −0,44 … 0,44 ogni 0,22; y −0,275 e 0,02), schiena sulla parete a z 0
K=ns('vetrinetta');K.box('celeste',-.56,.56,-.29,.29,.0,.008)
for a,b,c,d in((-.58,.58,-.31,-.285),(-.58,.58,.285,.31),(-.58,-.555,-.285,.285),(.555,.58,-.285,.285),(-.555,.555,-.005,.01)):K.box('legno',a,b,c,d,0,.16)
K.box('oro',-.585,.585,.31,.32,0,.165);K.box('oro',-.555,.555,-.005,.01,.16,.163);[K.box('oro',-.44+i*.22-.03,-.44+i*.22+.03,y-.018,y-.004,.16,.162) for i in range(5) for y in(-.284,.012)]
# ================= ALBERGO
W,D,C=5.,13.,3.35;K,w=base(W,D,C,'damv','sofb');AL=K;HX1=2.2
w((-W,0),(-W,D));w((W,0),(W,D));w((-W,D),(W,D));w((-W,0),(-HX1,0));w((HX1,0),(W,0));w((-HX1,0),(HX1,0),2.4,C)
for a0,a1 in((-HX1,-.56),(.56,HX1)):w((a0,0),(a1,0),0,.8)
porta_(K,'legno',.56,HX1,W)
for y0,y1,m in((0,1.0,'legno'),(1.0,1.04,'oro')):   # boiserie della hall
    for x0,x1,z0,z1 in((-W,-W+.05,0,7.),(W-.05,W,0,7.)):K.box(m,x0,x1,y0,y1,z0,z1,size=.5)
for x0,x1,z0,z1 in((-W,-W+.03,7.3,D),(W-.03,W,7.3,D),(-W,W,D-.03,D)):K.box('bianco',x0,x1,0,.14,z0,z1)
K.box('oro',-W,W,C-.07,C,.0,.05);[K.box('oro',*sorted((s*W,s*(W-.05))),C-.07,C,0,D) for s in(-1,1)]
def muroint(z0,z1):   # tramezzo con la porta della camera (x 2,2-3,3)
    for x0,x1,y0,y1 in((-W,2.2,0,C),(3.3,W,0,C),(2.2,3.3,2.2,C)):
        for z,t,m in((z0,-9,'damv'),(z1,99,'damr')):K.poly(m,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],fr=lambda u,v:(u,v,z),uv=lambda u,v:(u/1.4,v/1.4),cell=.5,size=.5,to=(x0,y0,t))
    for x in(2.2,3.3):K.box('legno',x-.07,x+.07,0,2.27,z0-.04,z1+.04)
    K.box('legno',2.13,3.37,2.2,2.32,z0-.04,z1+.04);K.box('oro',2.13,3.37,2.32,2.35,z0-.05,z1+.05)
muroint(7.1,7.28)
# tappeto rosso con i bordi d'oro
K.box('rossoc',-.75,.75,.002,.012,1.05,4.9,size=.4);[K.box('oro',x-.03,x+.03,.012,.014,1.05,4.9) for x in(-.66,.66)]
# reception
K.box('legno',-3.7,.7,0,1.02,5.3,5.95,size=.35);K.box('marmoc',-3.78,.78,1.02,1.08,5.22,6.0,size=.35);K.box('oro',-3.71,.71,.1,.13,5.285,5.3);K.box('oro',-3.71,.71,.88,.91,5.285,5.3)
for i in range(5):K.box('nerom',-3.6+i*.86,-2.86+i*.86,.2,.8,5.28,5.3,size=.4)
K.box('nero',-3.0,-2.6,1.08,1.1,5.65,5.85);K.box('nero',-3.0,-2.6,1.12,1.4,5.72,5.75);fac(K,'schermo','z+',5.755,-2.97,-2.63,1.14,1.38);K.lathe('oro',.35,5.5,[(0,1.08),(.05,1.08),(.052,1.09),(.045,1.115),(.02,1.13),(.006,1.135),(.006,1.145),(0,1.147)],18);K.box('bianco',-1.75,-1.35,1.08,1.095,5.4,5.65);K.box('blub',-1.73,-1.37,1.095,1.1,5.42,5.63);cil(K,'oro',(-1.3,1.09,5.45),(-1.18,1.09,5.58),.005,5)
def fiori_(K,x,y,z,s=1):
    K.lathe('vblu',x,z,[(0,y),(.05*s,y),(.075*s,y+.1*s),(.04*s,y+.18*s),(.05*s,y+.2*s)],16)
    for i in range(15):a=i*2.4;r=(.05+.08*((i*5)%7)/7)*s;h=y+(.3+.14*((i*3)%5)/5)*s;cil(K,'foglia',(x,y+.17*s,z),(x+r*math.cos(a),h,z+r*math.sin(a)),.004*s,4);palla(('rosso','rosa','bianco')[i%3],(x+r*math.cos(a),h,z+r*math.sin(a)),.034*s,(1,.8,1))
fiori_(K,-.45,1.08,5.6)
# rastrelliera delle chiavi dietro la reception
K.box('legno',-3.4,.4,1.15,2.55,7.0,7.1,size=.4);K.box('oro',-3.44,.44,2.55,2.6,6.98,7.1)
for i in range(9):
    for j in range(4):
        x=-3.16+i*.415;y=1.25+j*.33;K.box('scuro',x-.17,x+.17,y,y+.27,6.985,7.0)
        if (i*3+j)%4:cil(K,'oro',(x,y+.2,6.98),(x,y+.1,6.975),.008,6);K.box('rossoc',x-.028,x+.028,y+.03,y+.1,6.965,6.98)
fac(K,'insalb','z-',6.99,-2.5,-.5,2.66,3.1)
# salotto: due poltrone, un divano, tavolini, piante, carrello dei bagagli
def poltr(x,z,g,l=.38,m='vell'):   # g: direzione in cui si guarda, 0 = z+, 1 = x+, -1 = x-
    f=(lambda a,b:(x+a,z+b)) if g==0 else (lambda a,b:(x+g*b,z+a))
    def B(m,a0,a1,y0,y1,b0,b1):p,q=f(a0,b0),f(a1,b1);K.box(m,*sorted((p[0],q[0])),y0,y1,*sorted((p[1],q[1])),size=.3)
    B(m,-l,l,.14,.42,-.3,.34);B(m,-l-.1,l+.1,.14,.92,-.44,-.28);[B(m,*sorted((s*l,s*(l+.13))),.14,.62,-.4,.34) for s in(-1,1)];[B('oro',s*(l+.02)-.03,s*(l+.02)+.03,0,.14,t-.03,t+.03) for s in(-1,1) for t in(-.36,.28)];n=max(1,int(l/.36));[B('rossoc' if m!='vell' else 'oro',-l+.06+(2*l)*i/n,-l-.06+(2*l)*(i+1)/n,.42,.47,-.24,.3) for i in range(n)] if n>1 else None
poltr(-4.2,2.0,1);poltr(-4.2,3.7,1);poltr(4.3,2.75,-1,.95)
for x,z in((-4.1,2.85),(2.95,2.75)):K.lathe('oro',x,z,[(0,0),(.2,0),(.2,.015),(.02,.03),(.02,.48)],16);K.lathe('marmoc',x,z,[(0,.48),(.3,.48),(.31,.5),(.3,.52),(0,.52)],22)
fiori_(K,2.95,.52,2.75,.8);K.box('bianco',-4.22,-4.0,.52,.53,2.75,2.95);K.box('rosso',-4.2,-4.02,.53,.535,2.77,2.93)
for s in(-1,1):
    K.lathe('ottone',s*2.75,.55,[(0,0),(.18,0),(.22,.42),(.23,.44),(0,.44)],16)
    for i in range(17):a=i*2.4;l=.4+.14*(i%3);h=.75+.6*((i*7)%5)/5;K.grid('foglia',[[(s*2.75+math.cos(a)*l*u+w_*math.sin(a)*(1-u*.7),.44+h*u-.35*u*u*u,.55+math.sin(a)*l*u-w_*math.cos(a)*(1-u*.7)) for u in np.linspace(0,1,6)] for w_ in(-.04,.04)])
x,z=4.35,5.5;K.box('rossoc',x-.35,x+.35,.16,.2,z-.55,z+.55);K.box('oro',x-.37,x+.37,.13,.16,z-.57,z+.57);[K.lathe('nero',x+a,z+b,[(0,0),(.05,0),(.05,.12),(0,.12)],10) for a in(-.28,.28) for b in(-.46,.46)];[K.tube('oro',[(x+a,.16,z-.5),(x+a,1.5,z-.5),(x+a,1.72,z-.3),(x+a,1.8,z),(x+a,1.72,z+.3),(x+a,1.5,z+.5),(x+a,.16,z+.5)],.017,7) for a in(-.3,.3)];K.box('oro',x-.3,x+.3,1.785,1.815,z-.02,z+.02)
for y0,h,a,b,m in((.2,.42,.28,.44,'trave'),(.62,.34,.25,.36,'blum'),(.96,.24,.2,.27,'rossoc')):K.box(m,x-a,x+a,y0,y0+h,z-b,z+b,size=.4);[K.box('ottone',x-a-.004,x+a+.004,y0+.02,y0+h-.02,z+q*b*.6-.02,z+q*b*.6+.02) for q in(-1,1)];K.box('nero',x-.02,x+.02,y0+h,y0+h+.03,z-.07,z+.07)
for s,t,z0,z1 in((-1,'quadro1',1.9,3.8),(1,'quadro2',1.6,3.9)):fac(K,t,'x+' if s<0 else 'x-',s*(W-.03),z0,z1,1.35,2.55);[K.box('oro',*sorted((s*(W-.05),s*W)),a,b,c,d) for a,b,c,d in((1.28,1.36,z0-.07,z1+.07),(2.54,2.62,z0-.07,z1+.07),(1.28,2.62,z0-.07,z0+.01),(1.28,2.62,z1-.01,z1+.07))]
def lamp_(x,z,y,r,C,n=8):   # lampadario di vetro
    cil(K,'oro',(x,C,z),(x,y+.1,z),.01,6);K.lathe('vetroc',x,z,[(0,y-.12),(.05,y-.08),(.07,y),(.03,y+.08),(.05,y+.16),(0,y+.22)],14)
    for i in range(n):
        a=i*2*math.pi/n;c,s=math.cos(a),math.sin(a);K.tube('vetroc',[(x+c*r*t,y-.1*math.sin(t*math.pi)+.05*t,z+s*r*t) for t in np.linspace(.08,1,8)],.012,6);K.lathe('vrosa',x+c*r,z+s*r,[(.012,y+.05),(.05,y+.075),(.035,y+.085),(0,y+.085)],10);K.lathe('luce',x+c*r,z+s*r,[(0,y+.085),(.016,y+.1),(.02,y+.13),(0,y+.18)],8)
lamp_(0,3.0,2.5,.62,C,10);lamp_(.6,10.,2.55,.5,C)
# ---- camera
K.box('rossoc',-3.6,1.2,.002,.012,8.6,12.3,size=.4);K.box('oro',-3.5,1.1,.012,.0135,8.7,8.75);K.box('oro',-3.5,1.1,.012,.0135,12.1,12.15)
bx,z0,z1=-1.3,10.65,12.85;K.box('legno',bx-.95,bx+.95,.12,.34,z0,z1,size=.4);K.box('bianco',bx-.92,bx+.92,.34,.58,z0+.03,z1-.04,size=.4)
K.grid('bianco',[[(bx+u,.585+.045*(1-(abs(u)/.97)**6)+.008*math.sin(v*9+u*5),v) for u in np.linspace(-.97,.97,17)] for v in np.linspace(z0-.02,z1-.55,17)],to=(bx,99,11.5));[K.grid('bianco',[[(bx+s*(.97+.02*math.sin(v*14)*(1-t)),.585-.33*(1-t),v) for t in(0,.5,1)] for v in np.linspace(z0-.02,z1-.55,21)],to=(bx+s*99,.4,11.5)) for s in(-1,1)];K.grid('bianco',[[(u,.6-.35*(1-t),z0-.03-.015*math.sin(u*14)*(1-t)) for t in(0,.5,1)] for u in np.linspace(bx-.97,bx+.97,21)],to=(bx,.4,-9))
K.box('rossoc',bx-.985,bx+.985,.618,.65,z0+.1,z0+.75,size=.3);[K.box('rossoc',*sorted((bx+s*.985,bx+s*1.0)),.26,.65,z0+.1,z0+.75) for s in(-1,1)];K.box('oro',bx-.99,bx+.99,.65,.653,z0+.14,z0+.17);K.box('oro',bx-.99,bx+.99,.65,.653,z0+.68,z0+.71)
[palla('bianco',(bx+s*.46,.7,z1-.32),.2,(1.85,.52,1.05)) for s in(-1,1)];[palla('rossoc',(bx+s*.4,.76,z1-.62),.15,(1.3,.7,.6)) for s in(-1,1)]
A_=[(-1.05,.3),(1.05,.3),(1.05,1.35)]+[(1.05*math.cos(t),1.35+.42*math.sin(t)) for t in np.linspace(0,math.pi,17)[1:-1]]+[(-1.05,1.35)];K.poly('vell',A_,fr=lambda u,v:(bx+u,v,z1),to=(bx,1,-9));K.tube('oro',[(bx+u,v,z1-.01) for u,v in A_[1:]+A_[:1]],.028,8);[K.lathe('oro',bx+(i-2)*.38,z1-.004,[(0,.0)],4) if 0 else palla('oro',(bx+(i-2)*.38,1.0+.32*(j%2)+.0,z1),.018) for i in range(5) for j in range(2)]
for s in(-1,1):   # comodini con la lampada
    x=bx+s*1.32;K.box('legno',x-.25,x+.25,.08,.56,12.4,12.9,size=.3);K.box('marmoc',x-.27,x+.27,.56,.59,12.38,12.92);[K.box('oro',x-.05,x+.05,y,y+.015,12.385,12.4) for y in(.2,.42)];K.lathe('oro',x,12.65,[(0,.59),(.07,.59),(.02,.62),(.03,.72),(.012,.82)],12);K.lathe('luce',x,12.65,[(.15,.82),(.1,1.05)],18);K.lathe('luce',x,12.65,[(0,.83),(.149,.83)],18)
# finestre finte sul Canal Grande, tende, scrivania, armadio, specchio, valigia
for x in(1.15,3.35):
    fac(K,'panor','z-',D-.02,x-.62,x+.62,.5,2.6,(0,0,.5,1) if x<2 else (.5,0,1,1));[K.box('bianco',a,b,.44,2.66,D-.08,D-.01) for a,b in((x-.68,x-.6),(x+.6,x+.68),(x-.03,x+.03))];[K.box('bianco',x-.68,x+.68,y,y+.07,D-.08,D-.01) for y in(.44,1.7,2.6)]
    for s in(-1,1):K.grid('vell',[[(x+s*(.6+.38*u),y,D-.13+.045*math.sin(u*25)) for u in np.linspace(0,1,20)] for y in(.06,1.3,2.78)],to=(x,1,0))
    cil(K,'oro',(x-1.06,2.8,D-.13),(x+1.06,2.8,D-.13),.018,7)
K.box('legno',4.3,4.95,.7,.76,8.2,9.9,size=.4);[K.box('legno',4.34,4.9,0,.7,z,z+.05) for z in(8.24,9.8)];K.lathe('oro',4.7,8.5,[(0,.76),(.07,.76),(.015,.79),(.015,1.02)],12);K.lathe('luce',4.7,8.5,[(.13,1.02),(.08,1.2)],16);sedia(K,3.95,9.05,1,'legno','vell');K.box('nero',4.55,4.62,.76,1.22,8.95,9.65);fac(K,'schermo','x-',4.545,8.98,9.62,.8,1.19);fiori_(K,4.65,.76,9.78,.55)
K.box('legno',-4.95,-4.3,0,2.35,8.0,9.9,size=.45);[K.box('nerom',-4.3,-4.285,.12,2.22,8.06+i*.93,8.93+i*.93,size=.5) for i in range(2)];[K.box('oro',-4.285,-4.255,1.0,1.3,z-.012,z+.012) for z in(8.87,9.05)];K.box('oro',-4.97,-4.27,2.35,2.4,7.97,9.93)
K.box('legno',-4.95,-4.4,.38,.44,10.5,11.7);[K.box('legno',a,a+.04,0,.38,b,b+.04) for a in(-4.93,-4.46) for b in(10.52,11.64)];K.box('trave',-4.9,-4.45,.44,.74,10.62,11.45,size=.3);[K.box('ottone',-4.905,-4.445,.45,.73,z-.02,z+.02) for z in(10.8,11.25)]
fac(K,'quadro3','x+',-W+.03,10.4,11.9,1.4,2.4);[K.box('oro',-W,-W+.05,a,b,c,d) for a,b,c,d in((1.34,1.41,10.34,11.96),(2.39,2.46,10.34,11.96),(1.34,2.46,10.34,10.41),(1.34,2.46,11.89,11.96))]
LAL=[(0,2.45,3.),(-3.6,2.7,2.8),(3.6,2.7,2.8),(-2.,2.7,5.2),(-1.5,2.7,6.4),(2.6,2.8,6.2),(.6,2.45,10.),(bx-1.32,1.4,12.3),(bx+1.32,1.4,12.3),(4.,1.6,8.9),(-3.,2.7,9.)]
K=PO=Kit(TILE);K.box('legno',2.27,3.23,0,2.2,7.16,7.22,size=.4);[K.box('nerom',2.38,3.12,a,b,7.15,7.23,size=.4) for a,b in((.18,.95),(1.1,2.05))];K.box('oro',2.68,2.82,1.62,1.74,7.14,7.15);palla('oro',(3.13,1.02,7.12),.032)
# ================= SOUVENIR
W,D,C=3.6,7.,3.;K,w=stanza(W,D,C,'muro','travi',1.75);SO=K;porta_(K,'blub',.56,1.75,W)
RS=2;SCAF=[]
for s in(-1,1):
    X=lambda d:s*(W-.03-d);B=lambda m,d0,d1,y0,y1,z0,z1,**k:K.box(m,*sorted((X(d0),X(d1))),y0,y1,z0,z1,**k)
    B('blub',0,.55,0,.72,.8,4.9,size=.4);B('legnoc',0,.58,.72,.76,.78,4.92,size=.4);B('celeste',0,.02,.76,2.62,.8,4.9,size=.5);B('blub',0,.36,2.62,2.8,.78,4.92,size=.4);B('luce',.3,.32,2.61,2.62,.85,4.85)
    for z in(.8,2.17,3.53,4.9):B('blub',0,.34,.76,2.62,z-.02,z+.02,size=.4)
    for j,y in enumerate((.76,1.24,1.7,2.14)):
        if j:B('legnoc',0,.34,y-.025,y,.8,4.9,size=.4)
        for i in range(9):
            z=1.04+i*.45
            if min(abs(z-q) for q in(2.17,3.53))<.09:continue
            SCAF.append((RL[(i//3*3+j*2+(s>0)*5+(i%2 if j%2 else 0))%10],(X(.2),y,z),s,1.5 if j else 1.7))
    fac(K,'insri1' if s>0 else 'insri2','x-' if s>0 else 'x+',X(.362),.9,4.8,2.64,2.78)
K.box('blub',-.6,.6,0,.7,2.1,3.6,size=.4);K.box('legnoc',-.64,.64,.7,.74,2.06,3.64,size=.4)
for i in range(4):
    for j in range(4):SCAF.append((RL[(i+j*3)%10],(-.45+i*.3,.74,2.28+j*.38),0,1.5))
# cartoline sull'espositore girevole, bandiera, banco
for x0,z0 in((-2.0,5.0),):
    K.lathe('nero',x0,z0,[(0,0),(.25,0),(.25,.02),(.02,.03),(.02,1.75),(0,1.76)],14)
    for a in range(4):
        t=a*math.pi/2;c,s=math.cos(t),math.sin(t)
        for j in range(5):P=lambda u,v:(x0+c*.16-s*u,.55+j*.24+v,z0+s*.16+c*u);K.poly('cart%d'%((a+j)%4),[(-.11,0),(.11,0),(.11,.17),(-.11,.17)],fr=P,uv=lambda u,v:((u+.11)/.22,1-v/.17),to=(x0+c*9,1,z0+s*9))
K.box('blub',-1.3,2.6,0,.95,5.35,5.9,size=.4);K.box('legnoc',-1.36,2.66,.95,1.0,5.28,5.96,size=.4);K.box('nero',1.4,1.8,1.0,1.1,5.5,5.8);K.box('nero',1.44,1.76,1.1,1.38,5.75,5.78);fac(K,'schermo','z+',5.785,1.46,1.74,1.12,1.36);[SCAF.append((RL[q],(-.9+i*.34,1.0,5.6),0,1.5)) for i,q in enumerate((7,8,9,1))]
fac(K,'inssou','z-',D-.03,-2.2,2.2,1.5,2.6)
LSO=[(s*1.9,2.4,z) for s in(-1,1) for z in(1.6,3.9)]+[(0,2.4,2.8),(0,2.4,5.2),(0,2.3,6.4)]
for x,_,z in LSO:lampada(K,x,z,C,2.35,'blub')
FC=dict(albergo=vetrina(5.4,'rossoc','scrittaalb','vetal1','vetal2','portaal',3.3,b0=.5),souvenir=vetrina(4.2,'blub','scrittasou','vetso1','vetso2','portaso',ten='blub'))
K=FC['albergo'];K.box('rossoc',-1.05,1.05,3.0,3.24,.08,1.25,size=.4);K.box('oro',-1.07,1.07,2.97,3.0,.08,1.27);[cil(K,'oro',(s*.98,0,1.15),(s*.98,2.98,1.15),.022,8) for s in(-1,1)]
for s in(-1,1):K.lathe('ottone',s*1.35,.42,[(0,0),(.17,0),(.21,.4),(.22,.42),(0,.42)],14);palla('foglia',(s*1.35,.68,.42),.26,(1,1.1,1));palla('foglia',(s*1.35,1.08,.42),.18,(1,1.1,1))
_px=ptx2
def ptx2():
    o=_px()
    def ins(k,t,bg,fg,w=1024,h=98,s=60,f=FS):
        im,d=I_(w,h,bg)
        while f(s).getlength(t)>w-60:s-=2
        d.text((w//2,h//2),t,font=f(s),fill=fg,anchor='mm');o[k]=wp(im,90)
    ins('scrittaalb','A L B E R G O',(110,20,30),(240,206,124));ins('scrittasou','S O U V E N I R',(34,86,150),(255,250,236));ins('insalb','Benvenuti',(34,66,54),(240,206,124),640,140,86);ins('insri1','RICORDI DI VENEZIA',(34,86,150),(255,226,120),900,34,26);ins('insri2','FATTI A MANO',(34,86,150),(255,226,120),900,34,26)
    def cielo(w,h,a,b,oz):
        im=np.zeros((h,w,3),np.float32);t=np.clip(np.arange(h)/oz,0,1)[:,None,None];im[:]=np.array(a,np.float32)*(1-t)+np.array(b,np.float32)*t;return im
    def veduta(w,h,seed,tram):   # canale con le case, campanile e gondola: disegnato qui, non copia di un quadro
        q=np.random.RandomState(seed);oz=int(h*.58);im=cielo(w,h,(96,150,196) if not tram else (120,110,160),(232,232,216) if not tram else (252,196,132),oz);im[oz:]=np.array((74,132,128) if not tram else (120,104,116),np.float32);I=Image.fromarray(np.uint8(im));d=ImageDraw.Draw(I)
        cx=int(w*.62);d.rectangle((cx-h*.03,oz-h*.42,cx+h*.03,oz),fill=(176,100,76));d.rectangle((cx-h*.034,oz-h*.46,cx+h*.034,oz-h*.42),fill=(240,232,214));d.polygon([(cx-h*.03,oz-h*.46),(cx+h*.03,oz-h*.46),(cx,oz-h*.56)],fill=(92,140,118))
        d.pieslice((w*.4-h*.1,oz-h*.3,w*.4+h*.1,oz-h*.1),180,360,fill=(150,164,166));d.rectangle((w*.4-h*.1,oz-h*.2,w*.4+h*.1,oz),fill=(226,218,200))
        for s in(0,1):
            x=0
            while x<w*.36:
                b=int(q.uniform(.07,.12)*w);k=1-x/(w*.5);hh=int(h*(.16+.34*k)*q.uniform(.85,1.1));c=((206,120,84),(226,178,112),(214,146,120),(188,84,66),(232,206,160))[q.randint(5)];x0=x if s==0 else w-x-b;d.rectangle((x0,oz-hh,x0+b,oz+int(h*.05*k)),fill=c);d.rectangle((x0-2,oz-hh-5,x0+b+2,oz-hh),fill=(150,72,52))
                n=max(2,b//22)
                for i in range(n):
                    for j in range(max(1,hh//44)):wx=x0+(i+.5)*b/n;wy=oz-hh+14+j*44*1.0;d.rectangle((wx-4,wy,wx+4,wy+18),fill=(52,58,62) if not(tram and q.rand()<.4) else (255,220,140))
                x+=b
        for i in range(70):y=q.randint(oz+4,h);x=q.randint(0,w);l=8+(y-oz)//5;d.line((x,y,x+l,y),fill=(150,196,188) if not tram else (244,186,140),width=2)
        gx,gy=w*.42,h*.8;L=h*.34;d.polygon([(gx-L*.6,gy-L*.14),(gx-L*.4,gy),(gx+L*.4,gy),(gx+L*.62,gy-L*.2),(gx+L*.42,gy+L*.09),(gx-L*.4,gy+L*.09)],fill=(20,20,24));d.rectangle((gx-L*.06,gy-L*.09,gx+L*.12,gy),fill=(180,30,36));d.rectangle((gx-L*.42,gy-L*.36,gx-L*.36,gy),fill=(30,32,44));d.ellipse((gx-L*.43,gy-L*.45,gx-L*.35,gy-L*.36),fill=(222,176,140));d.line((gx-L*.3,gy-L*.3,gx-L*.52,gy+L*.16),fill=(110,74,44),width=3);return I
    o['quadro1']=wp(veduta(760,480,3,False),86);o['quadro2']=wp(veduta(900,470,8,True),86);o['quadro3']=wp(veduta(600,400,12,True),84);o['panor']=wp(veduta(1000,850,21,False),86)
    for i in range(4):I=veduta(330,255,30+i,i%2==1);d=ImageDraw.Draw(I);d.rectangle((0,0,329,254),outline=(255,255,255),width=9);d.text((165,34),'Venezia',font=FS(38),fill=(255,255,255),anchor='mm',stroke_width=2,stroke_fill=(150,40,40));o['cart%d'%i]=wp(I,82)
    I=veduta(1100,275,17,True);d=ImageDraw.Draw(I);d.text((550,110),'Un ricordo di Venezia',font=FS(80),fill=(255,250,236),anchor='mm',stroke_width=3,stroke_fill=(90,40,50));o['inssou']=wp(I,86)
    def riflesso(im):w,h=im.size;mk=Image.new('L',(w,h),0);ImageDraw.Draw(mk).polygon([(30,h),(150,0),(200,0),(80,h)],fill=30);im.paste(Image.new('RGB',(w,h),(255,255,255)),(0,0),mk);return wp(im,84)
    for k,s in(('vetal1',0),('vetal2',1)):
        im,d=I_(480,330,(74,58,44));d.rectangle((0,250,480,330),fill=(120,26,34));d.rectangle((0,150,480,250),fill=(98,62,40));[d.ellipse((x-60,20,x+60,120),fill=(150,112,66)) for x in(150,340)];[(d.ellipse((x-8+q,58,x+8+q,78),fill=(255,232,170))) for x in(150,340) for q in(-44,-22,0,22,44)]
        d.rounded_rectangle((90+s*120,170,250+s*120,290),14,fill=(150,30,40));d.rounded_rectangle((104+s*120,210,236+s*120,270),10,fill=(180,44,52));[d.polygon([(x,0),(x+62,0),(x+40,190),(x+58,330),(x,330)] if x<100 else [(x,0),(x+62,0),(x+62,330),(x+4,330),(x+22,190)],fill=(232,214,180)) for x in(0,418)];o[k]=riflesso(im)
    for k,s in(('vetso1',0),('vetso2',1)):
        im,d=I_(330,320,(190,220,236))
        for j,y in enumerate((100,200,300)):
            d.rectangle((0,y,330,y+8),fill=(206,160,104))
            for i in range(6):
                x=30+i*54;q=(i+j*2+s*3)%5
                if q==0:d.ellipse((x-18,y-48,x+18,y-12),fill=(232,246,252));d.polygon([(x-20,y),(x+20,y),(x+14,y-16),(x-14,y-16)],fill=(200,40,44))
                elif q==1:d.rectangle((x-7,y-52,x+7,y),fill=(184,96,72));d.polygon([(x-8,y-52),(x+8,y-52),(x,y-72)],fill=(80,140,112))
                elif q==2:d.polygon([(x-26,y-18),(x-16,y-6),(x+16,y-6),(x+26,y-24),(x+16,y),(x-16,y)],fill=(22,22,26));d.rectangle((x-4,y-13,x+6,y-6),fill=(200,40,44))
                elif q==3:d.ellipse((x-16,y-50,x+16,y),fill=(40,96,190));d.rectangle((x-6,y-62,x+6,y-44),fill=(40,96,190));d.arc((x-12,y-44,x+12,y-6),0,360,fill=(240,206,120),width=3)
                else:d.ellipse((x-20,y-44,x+20,y-8),fill=(130,60,160));[d.ellipse((x+a-6,y-32,x+a+6,y-24),fill=(20,16,24)) for a in(-9,9)]
        o[k]=riflesso(im)
    for k,c,t,g in(('portaal',(110,20,30),'BENVENUTI',(150,112,66)),('portaso',(34,86,150),'APERTO',(190,220,236))):
        im,d=I_(180,400,c);d.rectangle((22,24,158,270),fill=g);d.polygon([(40,270),(110,24),(134,24),(64,270)],fill=tuple(min(255,v+22) for v in g));d.rectangle((22,300,158,378),outline=tuple(int(v*.7) for v in c),width=5);d.rectangle((32,120,148,156),fill=(250,246,232));d.text((90,138),t,font=FN(1,16),fill=(40,36,34),anchor='mm');d.ellipse((160,206,172,218),fill=(226,184,96));o[k]=wp(im)
    return o
if __name__=='__main__':
    ML={n:finish(SN[n],1) for n in RL}
    IN=dict(albergo=finish(AL,.75),souvenir=finish(SO,.75));POF=finish(PO,.75);R_=IN['souvenir'];add={}
    for n,T_,s,sc in SCAF:
        a=-s*math.pi/2+(.35*math.sin(T_[2]*31) if s==0 else .25*math.sin(T_[2]*17));G=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
        if s==0:G=G@np.diag([-1.,1,-1.])   # sul tavolo guardano chi entra
        for m,d in ML[n].items():add.setdefault(m,[]).append((d['V']@G.T*sc+np.array(T_),d['N']@G.T,d['F'],None))
    for m,L_ in add.items():
        b_=R_.get(m);V=[];N=[];F=[];o=0
        if b_ is not None:V.append(b_['V']);N.append(b_['N']);F.append(b_['F']);o=len(b_['V'])
        for v,n,f,_ in L_:V.append(v);N.append(n);F.append(f+o);o+=len(v)
        U=(np.concatenate([b_['U'],np.zeros((o-len(b_['V']),2))]) if b_ is not None and b_.get('U') is not None else None);R_[m]=dict(V=np.concatenate(V),N=np.concatenate(N),F=np.concatenate(F),U=U)
    i0=_q.index("    LL=dict(ristorante");i1=_q.index("    CF_={");i2=_q.index("    FU={n:");i3=_q.index("    for n in IN:scrivi(")
    LL=dict(albergo=(LAL,.62),souvenir=(LSO,.62))
    for n,R_ in IN.items():
        R_['semi']=R_.pop('pav')
        if '--svelto' in sys.argv:
            for d in R_.values():d['E']=np.ones((len(d['V']),3))*.9
        else:emis(R_,ray_of([(R_,0)]),LL[n][0],True,72,LL[n][1])
    CF_={n:finish(k,1) for n,k in SN.items()}
    for R_ in [*CF_.values(),POF]:
        for d in R_.values():d['E']=np.ones((len(d['V']),3))*(.72+.5*np.clip(d['N'][:,1:2],-.3,1)+.12*np.clip(d['N'][:,:1],-1,1)+.16*np.clip(d['N'][:,2:3],-1,1))
    exec('if 1:\n'+_q[i2:i3].replace("('maschere.glb','cibi2.glb')","('souvenir.glb',)").replace("    G=('strada','luce'","    col.update(vblu=L(28,84,190),vambra=L(236,150,40),vrosa=L(246,176,190),bronzo=L(150,108,52),mattc=L(188,100,76),verdec=L(76,142,116))\n    G=('strada','luce'"))
    scrivi('albergo-dentro.glb',[('dentro',IN['albergo']),('porta',POF)],True);scrivi('souvenir-dentro.glb',[('dentro',IN['souvenir'])],True)
    for n in FU:scrivi(n+'-fuori.glb',[('fuori',FU[n])],False)
    scrivi('souvenir.glb',list(CF_.items()),True)
