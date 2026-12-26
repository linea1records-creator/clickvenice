# Farmacia, Cinema, Frutta e verdura, Pescheria: facciata e interno (nomi generici, nessun marchio vero, film e locandine inventati).
# Origine = centro della porta sul filo della facciata; DENTRO z verso il fondo, x a sinistra entrando. Solidi uguali in `NEG.farmacia/cinema/frutta/pescheria` di gtvenice.js; schermo del cinema e poltrone uguali in `CINE`. Uso: python3 servizi.py [--svelto]
exec(open('cibo.py').read().split("if __name__=='__main__':")[0])
tx_cibo=tx;_s=open('../supermercato/sup.py').read();R=np.random.RandomState(5)
exec(_s[_s.index('ICO=trimesh.creation'):_s.index('IXF=list(FRU)')]);IXF=list(FRU);FRU['uva']=('uva',.03,(1,1,1));FRU['banane']=('banana',.03,(3,1,1));FRU['carote']=('carota',.027,(3.2,1,1))
TILE.update(moq=1.4,tess=1.5,azz=.6,mattb=1.2,farmp=1.2,legnoc=1.3,nerom=1.5)
def porta_(K,m,x0,x1,W):
    w=lambda *a:None
    for a0,a1 in((-x1,-x0),(x0,x1)):fac(K,'strada','z+',0,a0,a1,.8,2.4)
    fac(K,'strada','z+',0,-.5,.5,.05,2.34);[K.box(m,x-.04,x+.04,0,2.42,-.02,.09) for x in(-x1,-.54,.54,x1)];K.box(m,-x1-.04,x1+.04,2.36,2.46,-.02,.1);K.box('zerbino',-.7,.7,0,.012,.2,1.0)
def stanza(W,D,C,mu,so,x1=1.85):
    K,w=base(W,D,C,mu,so);w((-W,0),(-W,D));w((W,0),(W,D));w((-W,D),(W,D));w((-W,0),(-x1,0));w((x1,0),(W,0));w((-x1,0),(x1,0),2.4,C)
    for a0,a1 in((-x1,-.56),(.56,x1)):w((a0,0),(a1,0),0,.8)
    return K,w
def neon(K,L,C):
    for x,_,z in L:K.box('acciaiot',x-.09,x+.09,C-.05,C,z-.62,z+.62);K.box('luce',x-.06,x+.06,C-.062,C-.05,z-.58,z+.58)
# ================= FARMACIA 8 x 8 m
W,D,C=4.,8.,3.1;K,w=stanza(W,D,C,'muro','sofb');FA_=K;porta_(K,'verdef',.56,1.85,W)
CB=('bianco','verdeb','blub','rosso','giallo','arancf','rosa','celeste')
def scatola(K,x0,x1,y,h,z0,z1,c,n,ff):
    K.box(c,min(x0,x1),max(x0,x1),y,y+h,z0,z1);t='bianco' if c!='bianco' else CB[1+R.randint(6)];b=max(x0,x1) if ff>0 else min(x0,x1);K.box(t,*sorted((b,b+ff*.002)),y+h*.28,y+h*.62,z0+.008,z1-.008)
for s in(-1,1):
    X=lambda d:s*(W-.03-d);B=lambda m,d0,d1,y0,y1,z0,z1,**k:K.box(m,*sorted((X(d0),X(d1))),y0,y1,z0,z1,**k)
    B('bianco',0,.5,0,.5,.7,5.2,size=.5);B('verdef',.5,.505,.06,.1,.7,5.2);B('bianco',0,.03,.5,2.5,.7,5.2,size=.5)
    for z in(.7,2.2,3.7,5.2):B('bianco',0,.42,.5,2.5,z-.015,z+.015,size=.5)
    for j,y in enumerate((.86,1.24,1.62,2.0)):
        B('vetroc',.0,.38,y,y+.018,.72,5.18);B('luce',.36,.375,y-.012,y,.74,5.16)
        z=.78
        while z<5.06:
            b=R.uniform(.07,.17);h=R.uniform(.09,.25)
            if any(abs(z+b/2-q)<b/2+.03 for q in(2.2,3.7)):z+=.05;continue
            c=CB[R.randint(8)]
            if R.rand()<.25:K.lathe(c,X(.2),z+.05,[(.045,y+.018),(.045,y+.018+h*.7),(.02,y+.03+h*.8),(.02,y+h),(0,y+h)],10);z+=.12
            else:scatola(K,X(.06),X(.34),y+.018,h,z,z+b,c,1,-s);z+=b+.012
    B('verdef',0,.45,2.5,2.78,.68,5.22,size=.5);fac(K,'rep1' if s>0 else 'rep2','x-' if s>0 else 'x+',X(.452),.9,5.0,2.53,2.75)
# espositore al centro
K.box('bianco',-.45,.45,0,.78,2.3,3.7,size=.4);K.box('verdef',-.47,.47,.78,.82,2.28,3.72)
for i in range(4):
    for j in range(3):x,z=-.3+j*.3,2.5+i*.33;K.lathe(CB[(i*2+j)%8],x,z,[(.05,.82),(.055,.98),(.045,1.0),(.022,1.01),(.022,1.06),(0,1.06)],12);K.lathe('bianco',x,z,[(.0565,.87),(.0565,.94)],12)
# banco, casse, cassettiera, croce luminosa
K.box('bianco',-2.7,2.7,0,1.0,5.75,6.3,size=.4);K.box('verdef',-2.75,2.75,1.0,1.05,5.68,6.36,size=.4);K.box('luce',-2.7,2.7,.08,.1,5.735,5.75);fac(K,'bancof','z-',5.744,-1.1,1.1,.25,.85)
for x in(-1.7,1.5):K.box('nero',x-.2,x+.2,1.05,1.07,5.95,6.2);K.box('nero',x-.02,x+.02,1.07,1.2,6.1,6.13);K.box('nero',x-.2,x+.2,1.2,1.47,6.1,6.13);fac(K,'schermo','z+',6.135,x-.18,x+.18,1.22,1.45)
K.box('vetroc',-.7,.6,1.05,1.07,5.8,6.1);[scatola(K,-.62+i*.2,-.5+i*.2,1.07,.12+.02*(i%3),5.85,5.95,CB[i%8],1,1) for i in range(6)]
fac(K,'cassf','z-',D-.42,-3.6,3.6,0,1.15,(0,0,4,1));K.box('bianco',-3.62,3.62,1.15,1.19,D-.46,D-.02,size=.5)
for j,y in enumerate((1.5,1.86,2.22)):
    K.box('bianco',-3.6,3.6,y-.02,y,D-.34,D-.02,size=.5);x=-3.55
    while x<3.5:
        b=R.uniform(.06,.15)
        if abs(x+b/2)<.75:x+=.06;continue
        h=R.uniform(.1,.26);c=CB[R.randint(8)];K.box(c,x,x+b,y,y+h,D-.28,D-.06);K.box('bianco' if c!='bianco' else 'verdeb',x+.006,x+b-.006,y+h*.3,y+h*.6,D-.283,D-.28);x+=b+.01
for a,b in(((-.2,.2),(1.45,2.65)),((-.6,.6),(1.85,2.25))):K.box('bianco',a[0]-.03,a[1]+.03,b[0]-.03,b[1]+.03,D-.4,D-.36);K.box('ledv',*a,*b,D-.42,D-.4)
# bilancia e sedia
K.box('acciaiot',2.75,3.2,0,.07,.8,1.2) if 0 else None
LFA=[(s*1.9,2.7,z) for s in(-1,1) for z in(1.6,3.6)]+[(0,2.7,3.),(-1.5,2.7,6.9),(1.5,2.7,6.9),(0,1.9,7.3)];neon(K,LFA[:7],C)
# ================= FRUTTA E VERDURA 7,2 x 7 m
W,D,C=3.6,7.,3.;K,w=stanza(W,D,C,'muro','travi',1.75);FR=K;porta_(K,'verdel',.56,1.75,W)
for z in(1.4,3.2,5.0):K.box('trave',-W,W,C-.2,C,z-.09,z+.09,size=.5)
K.box('mattb',-W,-W+.04,0,1.5,0,D,size=.5);K.box('mattb',W-.04,W,0,1.5,0,D,size=.5)
def gradoni(s,z0,z1,su,giu):
    n=len(su);dz=(z1-z0)/n;K.box('legnoc',*sorted((s*(W-.05),s*(W-1.05))),0,.45,z0,z1,size=.5)
    for i in range(n):
        a=sorted((s*(W-.06),s*(W-.55)));b=sorted((s*(W-.55),s*(W-1.05)));cassetta(a[0]+.01,a[1]-.01,z0+dz*i+.01,z0+dz*(i+1)-.01,.82,su[i],-s);cassetta(b[0]+.01,b[1]-.01,z0+dz*i+.01,z0+dz*(i+1)-.01,.52,giu[i],-s)
gradoni(1,.8,4.8,['mele','arance','pere','limoni','uva','meleg'],['banane','mele','arance','uva','pere','limoni']);gradoni(-1,.8,4.8,['insal','pomod','melanz','peper','cavolo','zucch'],['carote','patate','zucch','insal','pomod','peper'])
fac(K,'cartf','x-',W-.045,1.2,4.4,1.62,2.2);fac(K,'cartv','x+',-W+.045,1.2,4.4,1.62,2.2)
# centro: tavolo coi carciofi viola di Sant'Erasmo e le zucche
K.box('legnoc',-.55,.55,.62,.68,2.0,3.5,size=.4);[K.box('legnoc',x-.04,x+.04,0,.62,z-.04,z+.04) for x in(-.48,.48) for z in(2.08,3.42)]
for i in range(4):
    for j in range(5):
        x,z=-.4+i*.27,2.15+j*.17
        for q in range(4):r=.062-.012*q;K.lathe(('carcio','carciov')[q%2],x,z,[(r*.4,.69+q*.026),(r,.72+q*.026),(r*.55,.765+q*.026),(0,.775+q*.026)],8)
for i,(x,z,r) in enumerate(((-.3,3.25,.15),(.12,3.28,.18),(.42,3.12,.1))):
    for q in range(8):a=q*math.pi/4;palla('zucca',(x+r*.45*math.cos(a),.68+r*.62,z+r*.45*math.sin(a)),r*.62,(1,1,1))
    cil(K,'carcio',(x,.68+r*1.2,z),(x+.02,.68+r*1.55,z),.014,6)
K.box('legno',-.5,.5,.12,.16,2.1,3.4,size=.4);[palla('patata',(-.36+.12*(i%7),.2+.05*(i//14),2.2+.17*((i//7)%7)),.05,(1.3,.85,1)) for i in range(42)]
# banco, bilancia, trecce d'aglio
K.box('legnoc',-2.0,2.0,0,.92,5.2,5.75,size=.4);K.box('legno',-2.06,2.06,.92,.97,5.14,5.81,size=.4);K.box('acciaiot',.55,1.0,.97,1.05,5.3,5.65);K.lathe('acciaiot',.775,5.47,[(0,1.1),(.2,1.1),(.21,1.13)],18);K.box('nero',.7,.85,1.05,1.1,5.42,5.52);K.box('nero',.6,.95,1.2,1.36,5.7,5.73);fac(K,'schermo','z+',5.735,.62,.93,1.21,1.35)
K.box('cartone',-1.5,-1.1,.97,1.17,5.3,5.6);cassetta(-1.0,-.4,5.25,5.7,1.05,'pomod',-1) if 0 else None
for i in range(5):palla('limone',(-.7+.09*i,1.01,5.4),.036,(1.3,1,1));palla('mela',(-.66+.09*i,1.012,5.52),.042)
cil(K,'ferro',(-2.6,2.3,D-.16),(2.6,2.3,D-.16),.014,6)
for i in range(9):
    x=-2.4+i*.6;cil(K,'paglia',(x,2.3,D-.16),(x,1.55,D-.16),.012,5)
    for q in range(8):
        for sd in(-1,1):palla(('aglio','cipolla')[i%2],(x+sd*.045,1.55+q*.085,D-.17),.038,(1,.9,1))
[K.box('legno',-3.4,3.4,y-.03,y,D-.42,D-.04,size=.4) for y in(.5,1.0,1.45)]
for j,y in enumerate((.5,1.0)):
    for i in range(20):K.lathe(('rosso','giallo','verdeb','arancf')[(i+j)%4],-3.2+i*.335,D-.23,[(0,y),(.05,y),(.05,y+.13),(.04,y+.15),(0,y+.15)],10);K.lathe('bianco',-3.2+i*.335,D-.23,[(.051,y+.03),(.051,y+.1)],10);K.lathe('ottone',-3.2+i*.335,D-.23,[(.045,y+.15),(.045,y+.17),(0,y+.17)],10)
LFR=[(s*1.5,2.1,z) for s in(-1,1) for z in(1.4,3.2)]+[(0,2.1,2.7),(0,2.1,5.5),(-1.8,2.1,6.),(1.8,2.1,6.)]
for x,_,z in LFR[:6]:lampada(K,x,z,C-(.2 if min(abs(z-q) for q in(1.4,3.2,5.0))<.1 else 0),2.05,'verdeb')
# ================= PESCHERIA 7,2 x 7 m
W,D,C=3.6,7.,3.;K,w=stanza(W,D,C,'muro','sofb',1.75);PE=K;porta_(K,'blum',.56,1.75,W)
for x0,x1,z0,z1 in((-W,-W+.03,0,D),(W-.03,W,0,D),(-W,W,D-.03,D)):K.box('azz',x0,x1,0,2.0,z0,z1,size=.5);K.box('blum',x0-.004,x1+.004,2.0,2.05,z0-.004,z1+.004)
def pesce(m,x,y,z,l,a,h=.24,pan=None):   # adagiato sul fianco: corpo piatto, pancia chiara, coda, occhio
    ca,sa=math.cos(a),math.sin(a);P=lambda u,v,t:(x+u*ca-v*sa,y+t,z+u*sa+v*ca);H=l*h;U=np.linspace(0,1,9);W_=[H*(.12+.88*math.sin(math.pi*min(1,u*1.02)**.75)**.9)*.5 for u in U]
    for sd,mm in((1,m),(-1,pan or 'argento')):K.grid(mm,[[P((u-.5)*l*.84,sd*w_*q,.004+l*.06*math.sqrt(max(0,1-q*q))*math.sin(math.pi*min(.97,u+.03))) for u,w_ in zip(U,W_)] for q in(0,.5,.85,1)],to=(x,9,z))
    K.poly(m,[(l*.38,0),(l*.52,H*.42),(l*.47,0),(l*.52,-H*.42)],fr=lambda u,v:P(u,v,.012),to=(x,9,z));K.lathe('nero',*[P(-l*.34,H*.1,0)[i] for i in(0,2)],[(l*.018,y+l*.05),(0,y+l*.055)],6)
def bancone(s,z0,z1,file):
    K.box('marmoc',*sorted((s*(W-.05),s*(W-1.15))),0,.62,z0,z1,size=.4);xa,xb=s*(W-.06),s*(W-1.16);Y=lambda x:.98-.26*abs(x-xa)/1.1;K.box('acciaiot',*sorted((xb,xb-s*.03)),.55,.78,z0,z1)
    n=15;zs=np.linspace(z0,z1,int((z1-z0)/.09));q=np.random.RandomState(4);K.grid('ghiaccio',[[(x,Y(x)+q.uniform(-.012,.014),z) for x in np.linspace(xa,xb,n)] for z in zs],to=(s*2.4,99,(z0+z1)/2),crease=60)
    for z in(z0,z1):K.poly('acciaiot',[(xa,.6),(xb,.6),(xb,Y(xb)+.03),(xa,Y(xa)+.03)],fr=lambda u,v,z=z:(u,v,z),to=(0,.8,z+(9 if z==z1 else -9)))
    dz=(z1-z0)/len(file)
    for i,(nome,kind) in enumerate(file):
        zc=z0+dz*(i+.5)
        if kind in('orata','branzino','sardina','triglia'):
            m,l,h,rr,cc=dict(orata=('argento',.34,.42,3,2),branzino=('grigiop',.42,.26,3,2),sardina=('blup',.17,.24,5,4),triglia=('rosap',.22,.3,4,3))[kind]
            for a in range(rr):
                for b in range(cc):x=xa+(xb-xa)*(a+.5)/rr;z=zc+(b-(cc-1)/2)*dz/cc*.92;pesce(m,x,Y(x)+.012,z,l*q.uniform(.92,1.05),(math.pi/2)*(1 if s>0 else -1)+math.pi/2*0+q.uniform(-.12,.12) if cc<3 else q.uniform(-.1,.1)+(0 if s<0 else math.pi),h)
        elif kind=='cozze':[palla('cozza',(xa+(xb-xa)*q.uniform(.08,.92),0,0),.03) for _ in range(0)];[(lambda x,z:palla('cozza',(x,Y(x)+.025+q.uniform(0,.03),z),.03,(1.7,.7,1),q.uniform(0,6)))(xa+(xb-xa)*q.uniform(.08,.92),zc+q.uniform(-.42,.42)*dz) for _ in range(120)]
        elif kind=='gamberi':[(lambda x,z,a:K.tube('gambero',[(x+.045*math.cos(a+t),Y(x)+.03,z+.045*math.sin(a+t)) for t in np.linspace(0,3.4,7)],.012,5))(xa+(xb-xa)*q.uniform(.08,.92),zc+q.uniform(-.42,.42)*dz,q.uniform(0,6)) for _ in range(46)]
        elif kind=='seppie':
            for a in range(3):
                for b in range(2):
                    x=xa+(xb-xa)*(a+.5)/3;z=zc+(b-.5)*dz*.46;palla('seppia',(x,Y(x)+.035,z),.062,(1.5,.5,1),q.uniform(-.3,.3));[cil(K,'seppia',(x-s*.08,Y(x)+.035,z+t*.012),(x-s*(.17+.01*(t%2)),Y(x)+.02,z+t*.024),.006,4) for t in(-2,-1,0,1,2)]
        x=xb+s*.03;K.box('nero',*sorted((x-.0,x-s*.012)),Y(xb)+.02,Y(xb)+.17,zc-.15,zc+.15);fac(K,'cart_'+kind,'x-' if s>0 else 'x+',x-s*.0135,zc-.14,zc+.14,Y(xb)+.03,Y(xb)+.16)
bancone(1,.8,4.9,[('Orate','orata'),('Branzini','branzino'),('Triglie','triglia'),('Sardine','sardina')]);bancone(-1,.8,4.9,[('Cozze','cozze'),('Gamberi','gamberi'),('Seppie','seppie'),('Branzini','branzino')])
K.box('marmoc',-1.9,1.9,0,.9,5.25,5.8,size=.4);K.box('acciaiot',-1.96,1.96,.9,.94,5.19,5.86,size=.4);K.box('legnoc',-.9,-.2,.94,.98,5.32,5.7);pesce('argento',-.55,.982,5.5,.5,.1,.36);K.box('acciaiot',.6,1.05,.94,1.02,5.35,5.7);K.lathe('acciaiot',.825,5.52,[(0,1.07),(.2,1.07),(.21,1.1)],18);K.box('nero',.75,.9,1.02,1.07,5.47,5.57)
fac(K,'marep','z-',D-.05,-2.4,2.4,1.1,2.5);K.box('blum',-2.46,2.46,1.04,1.1,D-.08,D-.03);K.box('blum',-2.46,2.46,2.5,2.56,D-.08,D-.03)
[K.lathe('acciaiot',x,D-.4,[(0,0),(.16,0),(.2,.36),(.21,.37)],16) for x in(-3.1,-2.6,3.05)];K.box('acciaiot',-W+.1,W-.1,.84,.9,D-.5,D-.06,size=.4);[K.box('acciaiot',x-.03,x+.03,0,.84,D-.45,D-.39) for x in(-2,0,2)]
LPE=[(s*2.2,2.6,z) for s in(-1,1) for z in(1.7,3.9)]+[(0,2.6,2.8),(0,2.6,5.6),(0,2.4,6.4)];neon(K,LPE[:6],C)
# al centro: cassette di polistirolo col ghiaccio
K=PE;q=np.random.RandomState(6);K.box('legnoc',-.6,.6,0,.3,2.2,3.6,size=.4)
for i,(z,k) in enumerate(((2.25,'blup'),(2.72,'argento'),(3.19,'rosap'))):
    for a in((-.55,.55,.3,.5,z,z+.03),(-.55,.55,.3,.5,z+.35,z+.38),(-.55,-.52,.3,.5,z,z+.38),(.52,.55,.3,.5,z,z+.38)):K.box('bianco',*a)
    K.grid('ghiaccio',[[(x,.43+q.uniform(-.012,.012),zz) for x in np.linspace(-.52,.52,16)] for zz in np.linspace(z+.03,z+.35,7)],to=(0,99,z),crease=60);[pesce(k,-.4+j*.2,.45,z+.19,.24,math.pi/2+q.uniform(-.15,.15),.3) for j in range(5)]
# ================= CINEMA 10 x 13 m: biglietteria, quattro file, schermo 7,4 x 3,1 m (il film lo mette il gioco)
W,D,C=5.,13.,4.7;K,w=base(W,D,C,'tess','nero');CI=K;w((-W,0),(-W,D));w((W,0),(W,D));w((-W,D),(W,D));w((-W,0),(-1.3,0));w((1.3,0),(W,0));w((-1.3,0),(1.3,0),2.4,C)
for s in(-1,1):fac(K,'strada','z+',0,*sorted((s*.03,s*1.24)),.05,2.34)
for x in(-1.3,-.03,1.24):K.box('ottone',x,x+.06,0,2.42,-.02,.08)
K.box('ottone',-1.3,1.3,2.34,2.42,-.02,.09);K.box('legno',-W,-W+.06,0,.9,0,D,size=.6);K.box('legno',W-.06,W,0,.9,0,D,size=.6)
# banco a sinistra: popcorn, bibite, biglietti
K.box('legno',-3.75,-3.35,0,1.0,1.6,4.4,size=.4);K.box('ottone',-3.8,-3.3,1.0,1.04,1.55,4.45);K.box('luce',-3.345,-3.335,.1,.13,1.65,4.35);fac(K,'bancoc','x+',-3.344,2.1,3.9,.3,.85)
for x in(-3.72,-3.4):[K.box('rosso',x-.015,x+.015,1.04,1.95,z-.015,z+.015) for z in(1.75,2.45)]
K.box('rosso',-3.76,-3.36,1.92,2.1,1.7,2.5);K.box('luce',-3.7,-3.42,1.9,1.915,1.8,2.4);fac(K,'popc','x+',-3.355,1.72,2.48,1.94,2.08);q=np.random.RandomState(3)
[palla(('mais','mais2')[i%2],(q.uniform(-3.7,-3.42),1.07+q.uniform(0,.32),q.uniform(1.8,2.4)),.026) for i in range(330)]
for i in range(6):K.lathe(('rosso','bianco')[i%2] if 0 else 'rosso',-3.5,2.75+i*.16,[(0,1.04),(.045,1.04),(.06,1.2),(0,1.2)],10);[palla('mais',(-3.5+.03*math.cos(a),1.215,2.75+i*.16+.03*math.sin(a)),.022) for a in(0,2,4)]
K.box('nero',-3.68,-3.45,1.04,1.06,3.95,4.25);K.box('nero',-3.58,-3.55,1.06,1.4,3.95,4.25);fac(K,'schermo','x-',-3.582,3.97,4.23,1.14,1.38)
K.box('legno',-W+.06,-4.75,.9,.95,1.6,4.4,size=.4);fac(K,'listc','x+',-W+.07,1.8,4.2,1.6,2.8)
# locandine, tramezzo basso, poltrone
for i,z in enumerate((1.4,2.7,4.0)):K.box('ottone',W-.09,W-.05,1.15,2.75,z-.55,z+.55);fac(K,'loc%d'%(i+1),'x-',W-.092,z-.5,z+.5,1.2,2.7);K.box('luce',W-.14,W-.06,2.86,2.9,z-.3,z+.3)
for s in(-1,1):K.box('legno',*sorted((s*1.0,s*4.94)),0,1.0,5.0,5.1,size=.4);K.box('ottone',*sorted((s*.98,s*4.94)),1.0,1.04,4.98,5.12)
CX=[s*(1.35+.62*i) for s in(-1,1) for i in range(5)];CZ=[6.0,7.1,8.2,9.3]
for z in CZ:
    for x in CX:K.box('vell',x-.25,x+.25,.3,.46,z-.22,z+.26);K.box('vell',x-.25,x+.25,.46,1.02,z-.32,z-.2);K.box('vell',x-.22,x+.22,1.02,1.07,z-.31,z-.22);K.box('nero',x-.2,x+.2,0,.3,z-.12,z+.1)
    for s in(-1,1):[K.box('nero',s*(1.04+.62*i)-.035,s*(1.04+.62*i)+.035,.3,.66,z-.28,z+.22) for i in range(6)]
[K.box('luce',s*.93-.012,s*.93+.012,.03,.05,z-.1,z+.1) for s in(-1,1) for z in CZ]
# schermo, cornice, tende rosse, applique
K.box('nero',-4.0,4.0,.95,4.45,D-.12,D-.04);K.box('perlb',-3.7,3.7,1.15,4.25,D-.15,D-.12);K.box('legno',-W,W,0,.35,D-1.0,D-.02,size=.5)
for s in(-1,1):
    x0,x1=3.75,4.95;us=np.linspace(x0,x1,27);K.grid('vell',[[(s*u,y,D-.24+.07*math.sin(i*1.35)) for i,u in enumerate(us)] for y in(.35,1.6,3.,4.6)],to=(s*4.3,2,0))
    for z in(5.6,8.1,10.6):K.lathe('ottone',s*(W-.09),z,[(.0,2.2),(.05,2.25),(.09,2.5)],10);K.box('luce',*sorted((s*(W-.03),s*(W-.08))),2.5,2.56,z-.12,z+.12)
us=np.linspace(-W+.05,W-.05,120);K.grid('vell',[[(u,y,D-.3+.05*math.sin(i*1.35)) for i,u in enumerate(us)] for y in(4.25,4.68)],to=(0,4.4,0))
LCI=[(-3.0,3.4,2.),(-3.,3.4,4.),(3.,3.4,1.6),(3.,3.4,3.6),(0,3.6,3.)]+[(s*4.5,2.9,z) for s in(-1,1) for z in(5.6,8.1,10.6)]
for x,_,z in LCI[:5]:lampada(K,x,z,C,3.3,'ottone')
# ================= FACCIATE
def telaio(K,m,xs,H=2.4,z=.17):
    for x in xs:K.box(m,x-.07,x+.07,0,H,.07,z,size=.3)
def croce(K,x,y,z,r):
    for s in(1,-1):
        xx=x+s*.05
        P=[(-r/3,-r),(r/3,-r),(r/3,-r/3),(r,-r/3),(r,r/3),(r/3,r/3),(r/3,r),(-r/3,r),(-r/3,r/3),(-r,r/3),(-r,-r/3),(-r/3,-r/3)]
        K.poly('bianco',[(a*1.1,b*1.1) for a,b in P],fr=lambda u,v:(xx-s*.004,y+v,z+u),to=(xx+s*9,y,z));fac(K,'scrittacroce','x+' if s>0 else 'x-',xx+s*.002,z-r,z+r,y-r/3,y+r/3,(0,.333,1,.667));fac(K,'scrittacroce','x+' if s>0 else 'x-',xx+s*.004,z-r/3,z+r/3,y-r,y+r,(.333,0,.667,1))
    K.box('verdef',x-.045,x+.045,y-r/3,y+r/3,z-r*1.1,z+r*1.1);K.box('verdef',x-.045,x+.045,y-r*1.1,y+r*1.1,z-r/3,z+r/3)
K=XA=Kit(TILE);W=4.4;H=3.1;K.box('perl',-W/2,W/2,0,H,0,.08,size=.5);fac(K,'vetfa1','z+',.1,-W/2+.14,-.6,.6,2.3);fac(K,'vetfa2','z+',.1,.6,W/2-.14,.6,2.3);fac(K,'portafa','z+',.1,-.46,.46,.04,2.3);telaio(K,'verdef',(-W/2+.07,-.53,.53,W/2-.07))
for a0,a1 in((-W/2+.14,-.6),(.6,W/2-.14)):K.box('verdef',a0,a1,0,.56,.07,.15,size=.3);K.box('marmoc',a0-.02,a1+.02,.56,.61,.07,.21)
K.box('verdef',-W/2-.04,W/2+.04,2.4,2.9,.06,.2,size=.4);fac(K,'scrittafa','z+',.204,-W/2,W/2,2.42,2.88);cil(K,'ferro',(W/2-.25,2.62,.18),(W/2-.25,2.62,.85),.02,6);croce(K,W/2-.25,2.2,.55,.3)
K=XF=Kit(TILE);W=4.2;H=3.05;K.box('perl',-W/2,W/2,0,H,0,.08,size=.5);fac(K,'vetfr1','z+',.1,-W/2+.14,-.6,.8,2.3);fac(K,'vetfr2','z+',.1,.6,W/2-.14,.8,2.3);fac(K,'portafr','z+',.1,-.46,.46,.04,2.3);telaio(K,'verdel',(-W/2+.07,-.53,.53,W/2-.07))
K.box('verdel',-W/2-.04,W/2+.04,2.4,2.84,.06,.2,size=.4);fac(K,'scrittafr','z+',.204,-W/2,W/2,2.42,2.82);tenda(K,'verdeb',W-.1,2.88,3.18,.8)
def cfr(x0,x1,y,q):   # cassetta verso chi guarda
    m,r,sq=FRU[q];z0,z1=.14,.56;yy=lambda z:y+(z1-z)*.35;[K.quad('legno',(x,yy(z0)-.06,z0),(x,yy(z1)-.06,z1),(x,yy(z1)+.07,z1),(x,yy(z0)+.07,z0),to=(x+d*9,y,.3)) for x,d in((x0,-1),(x1,1))];K.box('legno',x0,x1,yy(z1)-.07,yy(z1)+.07,z1-.015,z1);K.quad('scuro',(x0,yy(z0),z0),(x1,yy(z0),z0),(x1,yy(z1),z1),(x0,yy(z1),z1),to=(0,99,.3))
    nx=max(1,int((x1-x0-.03)/(r*1.95*(sq[0] if sq[0]>1.2 else 1))));nz=max(1,int((z1-z0-.03)/(r*1.95)))
    for i in range(nx):
        for j in range(nz):Z=z0+.02+(j+.5)*(z1-z0-.04)/nz;palla(m,(x0+.02+(i+.5)*(x1-x0-.04)/nx+R.uniform(-.1,.1)*r,yy(Z)+r*sq[1]*.75+R.uniform(0,.3)*r,Z),r,sq,R.uniform(-.2,.2) if sq[0]>1.2 else R.uniform(0,6))
for s,L in((-1,('mele','arance','insal')),(1,('pomod','limoni','peper'))):
    a0,a1=sorted((s*.62,s*(W/2-.04)));K.box('legnoc',a0,a1,0,.5,.1,.5,size=.4);d=(a1-a0)/3;[cfr(a0+d*i+.01,a0+d*(i+1)-.01,.62,n) for i,n in enumerate(L)]
K=XP=Kit(TILE);W=4.2;H=3.05;K.box('perl',-W/2,W/2,0,H,0,.08,size=.5);fac(K,'vetpe1','z+',.1,-W/2+.14,-.6,.8,2.3);fac(K,'vetpe2','z+',.1,.6,W/2-.14,.8,2.3);fac(K,'portape','z+',.1,-.46,.46,.04,2.3);telaio(K,'blum',(-W/2+.07,-.53,.53,W/2-.07))
K.box('blum',-W/2-.04,W/2+.04,2.4,2.84,.06,.2,size=.4);fac(K,'scrittape','z+',.204,-W/2,W/2,2.42,2.82);tenda(K,'blub',W-.1,2.88,3.18,.8);K.box('azz',-W/2+.14,-.6,0,.8,.07,.13,size=.4);K.box('azz',.6,W/2-.14,0,.8,.07,.13,size=.4)
q=np.random.RandomState(9);K.box('marmoc',.62,W/2-.05,0,.62,.12,.56,size=.4);K.grid('ghiaccio',[[(x,.74-.2*(z-.12)+q.uniform(-.01,.012),z) for x in np.linspace(.62,W/2-.05,16)] for z in np.linspace(.12,.56,7)],to=(1.3,99,.3),crease=60);K.box('acciaiot',.6,W/2-.03,.56,.68,.56,.58)
[pesce(('argento','grigiop','rosap')[i%3],.8+i*.27,.73-.2*.2,.33,.32,math.pi/2+.1*((i%3)-1),.36) for i in range(5)]
K=XC=Kit(TILE);W=5.4;H=3.5;K.box('nerom',-W/2,W/2,0,H,0,.08,size=.5);[fac(K,'portac','z+',.12,*sorted((s*.02,s*1.0)),.04,2.36,(0,0,1,1) if s>0 else (1,0,0,1)) for s in(-1,1)];telaio(K,'ottone',(-1.06,1.06),2.44,.2);K.box('ottone',-.02,.02,0,2.4,.1,.16)
for s,n in((-1,1),(1,2)):
    x=s*1.9;K.box('ottone',x-.6,x+.6,.55,2.3,.07,.14);fac(K,'scrittaloc%d'%n,'z+',.142,x-.54,x+.54,.61,2.24)
K.box('nerom',-W/2-.05,W/2+.05,0,.3,.07,.14,size=.4);K.box('rosso',-W/2-.05,W/2+.05,2.5,3.2,.06,.85);K.box('ottone',-W/2-.08,W/2+.08,2.46,2.5,.06,.88);K.box('ottone',-W/2-.08,W/2+.08,3.2,3.24,.06,.88);fac(K,'scrittaci','z+',.855,-W/2,W/2,2.54,3.16)
for i in range(18):x=-W/2+.1+i*(W-.2)/17;K.lathe('luce',x,.8,[(0,2.4),(.035,2.42),(.035,2.45),(0,2.46)],8);K.lathe('luce',x,.3,[(0,2.4),(.035,2.42),(.035,2.45),(0,2.46)],8)
for s,d in((1,'x+'),(-1,'x-')):fac(K,'scrittafin',d,s*(W/2+.055),.1,.82,2.54,3.16)
# ================= immagini
def fondo(w,h,c0,c1):
    a=np.linspace(0,1,h)[:,None,None];return Image.fromarray(np.uint8(np.repeat(np.array(c0)*(1-a)+np.array(c1)*a,w,1)))
def locand(k,w=300,h=450):
    q=np.random.RandomState(k)
    if k==1:   # La regata
        im=fondo(w,h,(255,196,110),(206,70,54));d=ImageDraw.Draw(im);d.ellipse((90,90,210,210),fill=(255,240,190));[d.rectangle((i*38,150+q.randint(0,40),i*38+34,300),fill=(120,44,52)) for i in range(8)];d.rectangle((0,292,w,h),fill=(24,70,86));[d.line((q.randint(0,260),y,q.randint(40,300),y),fill=(236,150,96),width=2) for y in range(300,380,9)]
        for j,y in enumerate((318,352)):d.polygon([(20+j*50,y),(230+j*40,y),(262+j*30,y-22),(226+j*40,y+13),(40+j*50,y+13),(8+j*50,y-14)],fill=(16,18,24));[(d.line((x,y-34,x-22,y+18),fill=(16,18,24),width=3),d.ellipse((x-5,y-50,x+5,y-40),fill=(16,18,24)),d.line((x,y-42,x+2,y),fill=(230,230,220),width=6)) for x in(90+j*50,170+j*50)]
        t=('LA REGATA','all\'ultimo colpo di remo')
    elif k==2:  # Acqua alta
        im=fondo(w,h,(18,30,66),(60,96,140));d=ImageDraw.Draw(im);d.ellipse((196,36,254,94),fill=(240,240,214));[d.point((q.randint(0,w),q.randint(0,180)),fill=(255,255,255)) for _ in range(90)];d.rectangle((60,90,100,300),fill=(10,16,34));d.polygon([(56,92),(104,92),(80,40)],fill=(10,16,34));[d.rectangle((130+i*26,220,150+i*26,300),fill=(10,16,34)) for i in range(7)];d.rectangle((124,196,300,222),fill=(10,16,34))
        d.rectangle((0,296,w,h),fill=(26,74,96));[d.line((q.randint(0,240),y,q.randint(60,300),y),fill=(120,170,190),width=2) for y in range(304,400,10)];d.rectangle((128,300,196,308),fill=(200,60,50));d.rectangle((128,262,134,300),fill=(200,60,50));d.ellipse((146,270,184,302),fill=(12,12,16));d.ellipse((170,252,194,276),fill=(12,12,16));d.polygon([(172,256),(176,244),(182,253)],fill=(12,12,16));d.polygon([(184,253),(190,244),(193,257)],fill=(12,12,16));t=('ACQUA ALTA','una notte, un gatto, una sedia')
    else:
        im=fondo(w,h,(10,10,30),(96,24,70));d=ImageDraw.Draw(im);[d.rectangle((i*30,170+q.randint(0,60),i*30+26,270),fill=(6,6,18)) for i in range(10)];[d.rectangle((q.randint(0,290),q.randint(200,262),q.randint(0,290),0),fill=0) for _ in range(0)];d.rectangle((0,262,w,h),fill=(10,24,50));d.polygon([(60,330),(230,318),(262,292),(214,300),(70,306)],fill=(240,240,240));d.polygon([(60,330),(228,320),(232,328),(66,342)],fill=(206,40,40));d.polygon([(0,360),(66,330),(70,344),(30,380)],fill=(200,230,240));d.ellipse((20,232,60,272),fill=(40,90,255));d.ellipse((70,238,104,272),fill=(255,40,50));[d.line((0,y,w,y),fill=(24,54,96)) for y in range(350,404,9)];t=('FUGA IN LAGUNA','chi va piano non arriva')
    d.rectangle((0,h-62,w,h),fill=(12,12,16));f=30
    while FN(1,f).getlength(t[0])>w-20:f-=1
    d.text((w//2,h-42),t[0],font=FN(1,f),fill=(255,220,120),anchor='mm');d.text((w//2,h-15),t[1],font=FN(0,15),fill=(230,226,216),anchor='mm');return im
def ptx():
    o=tx_cibo();q=np.random.RandomState(8);a=np.ones((256,256,3))
    o['moq']=wp(Image.fromarray(np.uint8(np.clip(a*np.array((96,24,34))*(1+.1*q.randn(256,256,1)),0,255))).filter(ImageFilter.GaussianBlur(.6)),80)
    im,d=I_(256,256,(84,22,30));[d.line((x,0,x,256),fill=(60,14,20),width=3) for x in range(0,256,64)];d.line((0,128,256,128),fill=(66,16,22),width=2);o['tess']=wp(im,80)
    im,d=I_(256,256,(120,168,196));[d.rectangle((x+2,y+2,x+61,y+61),fill=tuple(int(c*q.uniform(.93,1.05)) for c in((226,240,246) if (x//64+y//64)%2 else (92,150,190)))) for x in range(0,256,64) for y in range(0,256,64)];o['azz']=wp(im,84)
    im,d=I_(256,256,(206,190,166));[d.rectangle((k*64+(r%2)*32+2,r*32+2,k*64+(r%2)*32+61,r*32+29),fill=tuple(int(c*q.uniform(.9,1.08)) for c in(214,146,104))) for r in range(8) for k in range(-1,5)];o['mattb']=wp(im,82)
    w_=tex.wood(512);w_=w_/w_.mean((0,1));o['nerom']=tex.webp(np.clip((1+(w_-1)*.1)*np.array((30,26,34)),0,255),80)
    im,d=I_(512,256,(246,248,246));[(d.rectangle((x*64+3,y*42+3,x*64+61,y*42+39),outline=(196,210,202),width=2),d.rectangle((x*64+16,y*42+10,x*64+48,y*42+20),fill=(214,232,222)),d.rectangle((x*64+24,y*42+27,x*64+40,y*42+31),fill=(150,164,158))) for x in range(8) for y in range(6)];o['cassf']=wp(im,86)
    G=(20,120,74)
    def ins(k,t,bg,fg,w=1024,h=107,s=60,f=FS):im,d=I_(w,h,bg);d.text((w//2,h//2),t,font=f(s),fill=fg,anchor='mm');o[k]=wp(im,90)
    ins('rep1','SALUTE · BENESSERE',G,(240,250,244),1024,56,34);ins('rep2','PRIMO SOCCORSO',G,(240,250,244),1024,56,34);ins('scrittafa','F A R M A C I A',G,(255,255,255));ins('scrittafr','FRUTTA E VERDURA',(28,84,52),(250,232,160),1024,98,58);ins('scrittape','P E S C H E R I A',(20,66,116),(240,248,252),1024,98,60)
    im,d=I_(440,120,(255,255,255));d.rounded_rectangle((3,3,436,116),16,outline=G,width=6);d.rectangle((40,46,96,74),fill=G);d.rectangle((54,32,82,88),fill=G);d.text((262,60),'al vostro servizio',font=FN(1,28),fill=G,anchor='mm');o['bancof']=wp(im,88)
    im,d=I_(192,192,(6,46,26));[d.ellipse((x+2,y+2,x+9,y+9),fill=(70,255,150)) for x in range(0,192,12) for y in range(0,192,12)];o['scrittacroce']=wp(im,88)
    ins('cartf','F R U T T A',(40,34,30),(250,236,200),700,126,64);ins('cartv',"V E R D U R A   D E L L ' O R T O",(40,34,30),(250,236,200),700,126,34)
    for k,(t,p) in dict(orata=('Orate','laguna'),branzino=('Branzini','laguna'),triglia=('Triglie','Adriatico'),sardina=('Sardine','Adriatico'),cozze=('Peoci','Pellestrina'),gamberi=('Gamberi','Adriatico'),seppie=('Seppie','laguna')).items():im,d=I_(224,104,(28,32,38));d.text((112,38),t,font=FN(1,34),fill=(255,255,255),anchor='mm');d.text((112,80),p,font=FN(0,22),fill=(255,220,120),anchor='mm');o['cart_'+k]=wp(im,86)
    im,d=I_(400,400,(255,255,255))
    for i,n in enumerate(IXF):x,y=i%4*100,i//4*100;d.rectangle((x,y,x+99,y+99),fill=(30,34,30));d.text((x+50,y+50),n.replace('meleg','mele').replace('insal','insalata').replace('pomod','pomodori').replace('melanz','melanzane').replace('zucch','zucchine').replace('peper','peperoni')[:9],font=FN(1,17),fill=(255,240,190),anchor='mm')
    o['cartellini']=wp(im,86)
    im=fondo(960,280,(20,70,120),(8,30,64));d=ImageDraw.Draw(im)
    for i in range(16):
        x,y,l,s=q.randint(60,900),q.randint(40,240),q.randint(34,80),q.choice((-1,1));c=[(230,190,90),(180,210,226),(236,120,90),(120,190,200)][i%4];d.ellipse((x-l,y-l*.38,x+l,y+l*.38),fill=c);d.polygon([(x-s*l*.8,y),(x-s*l*1.4,y-l*.4),(x-s*l*1.4,y+l*.4)],fill=c);d.ellipse((x+s*l*.6-4,y-8,x+s*l*.6+4,y),fill=(16,20,28))
    [d.line([(x+8*math.sin(y/22+x),y) for y in range(280,150+q.randint(0,60),-8)],fill=(40,130,96),width=6) for x in range(20,960,46)];o['marep']=wp(im,86)
    # vetrine
    def riflesso(im):
        w,h=im.size;mk=Image.new('L',(w,h),0);ImageDraw.Draw(mk).polygon([(30,h),(150,0),(200,0),(80,h)],fill=30);im.paste(Image.new('RGB',(w,h),(255,255,255)),(0,0),mk);return wp(im,84)
    def vf(seed):
        q=np.random.RandomState(seed);im,d=I_(320,370,(226,240,232))
        for r in range(4):
            y=88+r*88;d.rectangle((0,y,320,y+6),fill=(180,206,192));x=8
            while x<292:b=q.randint(18,40);h=q.randint(26,66);c=[(255,255,255),(40,140,90),(60,110,190),(220,70,70),(246,200,70),(240,150,60)][q.randint(6)];d.rectangle((x,y-h,x+b,y-1),fill=c,outline=(170,186,178));d.rectangle((x+3,y-h*.6,x+b-3,y-h*.35),fill=(240,240,240) if c!=(255,255,255) else G);x+=b+6
        return riflesso(im)
    o['vetfa1']=vf(1);o['vetfa2']=vf(4)
    def vfr(seed):
        q=np.random.RandomState(seed);im,d=I_(320,320,(120,84,54));[d.line((0,y,320,y),fill=(190-y//4,144-y//5,96-y//6)) for y in range(200)]
        for r in range(3):
            y=130+r*70
            for j in range(3):
                x=6+j*105;d.rectangle((x,y,x+98,y+56),fill=(150,108,66));c=[(200,40,40),(244,150,30),(120,180,60),(246,210,60),(90,40,92),(226,80,40)][(r*3+j+seed)%6];[d.ellipse((x+4+u*16+(v%2)*8,y-8+v*13,x+20+u*16+(v%2)*8,y+8+v*13),fill=tuple(int(k*q.uniform(.85,1.1)) if k*1.1<255 else k for k in c)) for v in range(4) for u in range(5)];d.rectangle((x,y+44,x+98,y+56),fill=(168,124,78))
        return riflesso(im)
    o['vetfr1']=vfr(0);o['vetfr2']=vfr(3)
    def vpe(seed):
        q=np.random.RandomState(seed);im=fondo(320,320,(196,224,236),(120,170,196));d=ImageDraw.Draw(im);[d.line((x,0,x,150),fill=(160,200,216)) for x in range(0,320,32)];[d.line((0,y,320,y),fill=(160,200,216)) for y in range(0,150,32)];d.rectangle((0,150,320,320),fill=(232,242,246))
        for r in range(4):
            for j in range(4):x,y=46+j*78+(r%2)*18,176+r*38;c=[(150,170,184),(176,188,196),(232,140,130),(110,140,170)][(r+seed)%4];d.ellipse((x-32,y-11,x+26,y+11),fill=c);d.polygon([(x+22,y),(x+40,y-10),(x+40,y+10)],fill=c);d.ellipse((x-24,y-5,x-19,y),fill=(20,24,30))
        return riflesso(im)
    o['vetpe1']=vpe(0);o['vetpe2']=vpe(2)
    def porta(c,t,g):
        im,d=I_(180,400,c);[d.line((22,y,158,y),fill=tuple(max(0,min(255,v+20-y//7)) for v in g)) for y in range(24,270)];d.rectangle((22,300,158,378),outline=tuple(int(v*.7) for v in c),width=5);d.rectangle((40,120,140,156),fill=(250,246,232));d.text((90,138),t,font=FN(1,17),fill=c,anchor='mm');d.ellipse((160,206,172,218),fill=(226,184,96));return wp(im)
    o['portafa']=porta(G,'APERTO',(200,226,212));o['portafr']=porta((28,84,52),'APERTO',(176,130,84));o['portape']=porta((20,66,116),'APERTO',(170,206,222))
    im,d=I_(200,460,(30,22,26));[d.line((16,y,184,y),fill=(120-y//6,54-y//12,48-y//14)) for y in range(16,440)];[d.ellipse((100-r,120-r,100+r,120+r),outline=(214,150,84)) for r in(30,)];d.rectangle((168,190,176,290),fill=(226,184,96));o['portac']=wp(im)
    # cinema
    for k in(1,2,3):o['loc%d'%k]=wp(locand(k),86)
    o['scrittaloc1']=wp(locand(1),86);o['scrittaloc2']=wp(locand(3),86)
    im,d=I_(1024,118,(255,244,214));d.text((512,60),'C  I  N  E  M  A',font=FS(82),fill=(176,24,34),anchor='mm');o['scrittaci']=wp(im,90);im,d=I_(140,120,(255,244,214));d.text((70,60),'★',font=FN(1,84),fill=(176,24,34),anchor='mm');o['scrittafin']=wp(im)
    im,d=I_(640,320,(24,18,22));d.text((320,36),'OGGI IN SALA',font=FS(36),fill=(255,214,120),anchor='mm');[(d.text((40,92+i*46),t,font=FN(1,26),fill=(250,244,230),anchor='lm'),d.text((600,92+i*46),p,font=FN(1,26),fill=(255,214,120),anchor='rm')) for i,(t,p) in enumerate((('La regata','sala unica'),('Acqua alta','sala unica'),('Fuga in laguna','sala unica'),('Popcorn e bibite','al banco')))];o['listc']=wp(im,86)
    ins('bancoc','BIGLIETTI',(120,20,30),(255,226,150),700,214,64);ins('popc','POPCORN',(255,244,214),(190,24,34),300,56,40);return o
if __name__=='__main__':
    IN={n:finish(k,m) for n,k,m in(('farmacia',FA_,.75),('frutta',FR,.75),('pescheria',PE,.75),('cinema',CI,.9))};LL=dict(farmacia=(LFA,.6),frutta=(LFR,.55),pescheria=(LPE,.62),cinema=(LCI,.4))
    for n,R_ in IN.items():
        R_['moq' if n=='cinema' else 'semi']=R_.pop('pav')
        if '--svelto' in sys.argv:
            for d in R_.values():d['E']=np.ones((len(d['V']),3))*.9
        else:emis(R_,ray_of([(R_,0)]),LL[n][0],True,72,LL[n][1])
    FU={n:finish(k,2) for n,k in dict(farmacia=XA,frutta=XF,pescheria=XP,cinema=XC).items()};T_=ptx();L=lambda *a:tuple((c/255)**2.2 for c in a)
    col=dict(muro=L(244,238,224),sofb=L(248,248,244),luce=(1,.95,.8),ferro=L(78,80,84),paglia=L(206,168,100),bianco=L(248,248,246),verdeb=L(46,124,72),verdef=L(20,120,74),zerbino=L(66,56,48),marmoc=L(232,230,224),ottone=L(214,168,84),acciaiot=L(192,198,204),nero=L(28,28,32),vetroc=L(214,232,236),rosso=L(206,40,38),blub=L(40,96,160),giallo=L(246,204,60),arancf=L(238,130,44),rosa=L(240,150,170),celeste=L(120,190,226),ledv=L(50,255,140),
        cartone=L(196,154,104),blum=L(20,66,116),perlb=L(236,236,232),vell=L(150,22,34),mais=L(255,238,186),mais2=L(250,214,120),scuro=L(40,34,28),ghiaccio=L(226,240,248),argento=L(188,200,208),grigiop=L(116,130,140),blup=L(70,100,136),rosap=L(232,128,112),cozza=L(28,30,48),gambero=L(240,140,110),seppia=L(226,206,190),carcio=L(110,140,84),carciov=L(122,66,112),zucca=L(226,120,40),aglio=L(244,236,226),cipolla=L(196,112,62),
        mela=L(200,34,36),melag=L(206,206,80),arancia=L(246,140,26),limone=L(248,218,54),pomodoro=L(220,42,30),patata=L(196,156,96),melanzana=L(66,28,72),zucchina=L(56,116,46),carota=L(238,124,36),insalata=L(120,184,66),cavolo=L(196,214,150),banana=L(248,210,62),peperone=L(230,64,32),pera=L(190,194,72),uva=L(92,38,94))
    G=('strada','luce','schermo','ledv')
    def scrivi(f,R_,un):
        lu=lambda m,d:(np.ones_like(d['E']) if m in G else np.clip(1-np.exp(-2.1*d['E']),.02,1)) if un else np.ones((len(d['V']),3))
        im=[k for k in T_ if k in R_];mats=[];ix={};ex=lambda:dict(doubleSided=True,**({'extensions':dict(KHR_materials_unlit={})} if un else {}))
        def mat(m):
            if m not in ix:ix[m]=len(mats);mats.append((m,im.index(m) if m in im else None,(1,1,1),ex()))
            return ix[m]
        p=[];V=[];N=[];Fa=[];Co=[];o=0
        for m,d in R_.items():
            if m in T_:p.append((mat(m),d['V'],None if un else d['N'],d['U'],(lu(m,d)*65535).astype(np.uint16),d['F']))
            else:
                if m not in col:raise SystemExit('manca il colore '+m)
                V.append(d['V']);N.append(d['N']);Fa.append(d['F']+o);o+=len(d['V']);Co.append(lu(m,d)*np.array(col[m]))
        p.append((mat('tinte'),np.concatenate(V),None if un else np.concatenate(N),None,(np.clip(np.concatenate(Co),0,1)*65535).astype(np.uint16),np.concatenate(Fa)));glb(f,[('fuori' if not un else 'dentro',p)],mats,[T_[k] for k in im]);print(f,round(os.path.getsize(f)/1e6,2),'MB',len(mats),'materiali',sum(len(d['F']) for d in R_.values()),'triangoli')
    for n in IN:scrivi(n+'-dentro.glb',IN[n],True);scrivi(n+'-fuori.glb',FU[n],False)
