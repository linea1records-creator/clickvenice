# Due negozi unici: «Armeria dell'Arsenale» (interno 13 x 11 m, si entra dalla Porta Magna) e «Nautica e pesca» di via Garibaldi (facciata 5 m + interno 9 x 9 m).
# Origine = centro della porta sul filo della facciata; DENTRO z verso il fondo, x a sinistra entrando. Solidi e posti uguali in `NEG` di gtvenice.js. Uso: python3 neg.py
exec(open('../supermercato/sup.py').read().split('# ---------------- prodotti:')[0])
BL=(18,74,132);TILE.update(pav=2.2,pietra=2.4,assi=1.6,matt=1.6)
def base(HW,D,C,mu,so,cell=.6):
    K=Kit(TILE)
    K.poly('pav',[(-HW,0),(HW,0),(HW,D),(-HW,D)],fr=lambda u,v:(u,0,v),uv=lambda u,v:(u/2.2,v/2.2),cell=cell,size=.35,to=(0,99,3));K.poly(so,[(-HW,0),(HW,0),(HW,D),(-HW,D)],fr=lambda u,v:(u,C,v),uv=lambda u,v:(u/1.6,v/1.6),cell=cell,size=.5,to=(0,0,3))
    def w(a,b,y0=0,y1=C):
        n=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])/.45)+1);ys=np.linspace(y0,y1,max(2,int((y1-y0)/.45)+1));K.grid(mu,[[(a[0]+(b[0]-a[0])*t,y,a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,n)] for y in ys],to=(0,1.4,D/2))
    return K,w
def cil(K,m,a,b,r,n=8):K.tube(m,[a,b],r,n)
# ================= ARMERIA
AW,AD,AC=6.5,11.,4.4;K,w=base(AW,AD,AC,'matt','assi');A_=K
w((-AW,0),(-AW,AD));w((AW,0),(AW,AD));w((-AW,AD),(AW,AD));w((-AW,0),(-1.3,0));w((1.3,0),(AW,0));w((-1.3,0),(1.3,0),3.1,AC)
fac(K,'portone','z+',.02,-1.3,1.3,0,3.1);[K.box('pietra',s*1.42-.14,s*1.42+.14,0,3.1,-.02,.16,size=.5) for s in(-1,1)];K.box('pietra',-1.6,1.6,3.1,3.42,-.02,.2,size=.5)
for x0,x1,z0,z1 in((-AW,-AW+.06,0,AD),(AW-.06,AW,0,AD),(-AW,AW,AD-.06,AD)):K.box('pietra',x0,x1,0,.45,z0,z1,size=.6)
for x in(-3.3,3.3):
    for z in(3.5,7.3):K.box('matt',x-.32,x+.32,.3,3.2,z-.32,z+.32,size=.5);K.box('pietra',x-.4,x+.4,0,.3,z-.4,z+.4,size=.4);K.box('pietra',x-.4,x+.4,3.2,3.42,z-.4,z+.4,size=.4)
    K.box('trave',x-.13,x+.13,3.42,3.72,0,AD,size=.6)
for z in(1.7,3.5,5.4,7.3,9.2):
    K.box('trave',-AW,AW,3.72,3.94,z-.11,z+.11,size=.6)
    for s in(-1,1):K.sweep('trave',[(s*3.3,3.45,z),(s*2.2,3.8,z)],[(-.07,-.07),(.07,-.07),(.07,.07),(-.07,.07)])
# pannelli di legno alle pareti: ci si appendono le armi vere (le mette il gioco)
for s in(-1,1):
    x=s*(AW-.09);K.box('legno',min(x,x+s*.05),max(x,x+s*.05),.95,2.75,1.3,7.9,size=.5);[K.box('ferro',min(x,x-s*.03),max(x,x-s*.03),y,y+.05,1.3,7.9) for y in(.95,1.55,2.15,2.7)]
    K.box('legno',*sorted((s*(AW-.06),s*(AW-.62))),0,.86,1.3,7.9,size=.5);K.box('feltro',*sorted((s*(AW-.06),s*(AW-.66))),.86,.9,1.26,7.94)
    for i in range(6):fac(K,'cassetti','x-' if s>0 else 'x+',s*(AW-.625),1.35+i*1.09,1.35+i*1.09+1.04,.06,.82)
K.box('legno',-3.9,3.9,1.1,3.0,AD-.13,AD-.05,size=.5);[K.box('ferro',-3.9,3.9,y,y+.05,AD-.16,AD-.12) for y in(1.1,1.75,2.4,2.95)];fac(K,'insegna','z-',AD-.14,-3.,3.,3.06,3.66)
# banco con la vetrina, cassa, due tavoli espositori
K.box('legno',-3.8,3.8,0,.92,8.3,8.95,size=.4);K.box('trave',-3.9,3.9,.92,1.0,8.22,9.02,size=.4);[fac(K,'cassetti','z-',8.295,-3.7+i*1.24,-3.7+i*1.24+1.2,.08,.86) for i in range(6)]
K.box('ferro',2.5,3.1,1.0,1.1,8.45,8.85);K.box('ferro',2.55,3.05,1.1,1.42,8.72,8.77);fac(K,'schermo','z-',8.715,2.58,3.02,1.13,1.39)
K.box('feltro',-2.4,1.6,1.0,1.012,8.3,8.9)
for x in(-1.45,1.45):
    K.box('trave',x-.55,x+.55,.74,.82,3.2,5.6,size=.4);K.box('feltro',x-.5,x+.5,.82,.835,3.25,5.55)
    for a in(-.46,.46):[K.box('trave',x+a-.05,x+a+.05,0,.74,z-.05,z+.05) for z in(3.3,5.5)]
    K.box('trave',x-.5,x+.5,.2,.26,3.3,5.5,size=.4)
    for i in range(3):z=3.55+i*.72;K.box('verdem',x-.33,x+.33,.26,.5,z-.2,z+.2);fac(K,'cassa','z-',z-.203,x-.33,x+.33,.26,.5);fac(K,'cassa','x+' if x>0 else 'x-',x+(.333 if x>0 else -.333),z-.2,z+.2,.26,.5)
# casse di munizioni, barili, rastrelliera
def cassa(x,z,y,l=.8,p=.5,h=.36):
    K.box('verdem',x-l/2,x+l/2,y,y+h,z-p/2,z+p/2)
    for n,c in(('z-',z-p/2-.003),('z+',z+p/2+.003)):fac(K,'cassa',n,c,x-l/2,x+l/2,y,y+h)
    for n,c in(('x-',x-l/2-.003),('x+',x+l/2+.003)):fac(K,'cassa',n,c,z-p/2,z+p/2,y,y+h)
    for a in(-.3,.3):K.box('ferro',x+a*l-.02,x+a*l+.02,y-.0,y+h+.012,z-p/2-.012,z+p/2+.012)
for x,z,y in((-5.4,9.6,0),(-5.4,10.25,0),(-5.35,9.9,.37),(-4.5,10.3,0),(5.4,9.7,0),(5.3,10.3,0),(5.4,10.0,.37),(4.45,10.35,0)):cassa(x,z,y)
for x,z in((-5.75,.62),(5.75,.62),(5.1,.55)):K.lathe('legno',x,z,[(.24,0),(.29,.25),(.31,.42),(.29,.6),(.24,.85),(.0,.85)],14);[K.lathe('ferro',x,z,[(r,y),(r+.012,y),(r+.012,y+.05),(r,y+.05)],14) for r,y in((.265,.12),(.268,.66))]
# due cannoni di bronzo ai lati dell'ingresso
def cannone(x,z,s):
    prof=[(0,-.1),(.05,-.09),(.06,-.03),(.12,0),(.17,.03),(.17,.12),(.15,.14),(.145,.55),(.155,.56),(.155,.62),(.13,.64),(.105,1.35),(.12,1.38),(.135,1.44),(.12,1.5),(.055,1.5),(.05,1.2),(0,1.2)]
    P=[[(x+r*math.cos(a),.56+r*math.sin(a),z+t) for a in np.linspace(0,2*math.pi,15)] for r,t in prof];K.grid('bronzo',P)
    for a in(-.17,.17):
        K.poly('trave',[(-.2,.16),(.95,.16),(.9,.42),(.62,.6),(.1,.5),(-.2,.36)],fr=lambda u,v,a=a:(x+a,v,z+u));K.poly('trave',[(-.2,.16),(.95,.16),(.9,.42),(.62,.6),(.1,.5),(-.2,.36)],fr=lambda u,v,a=a:(x+a*1.35,v,z+u));K.box('trave',x+min(a,a*1.35),x+max(a,a*1.35),.3,.36,z-.2,z+.9)
    for zz in(.0,.72):
        cil(K,'ferro',(x-.34,.15,z+zz),(x+.34,.15,z+zz),.03)
        for a in(-.31,.31):cil(K,'trave',(x+a-.04,.15,z+zz),(x+a+.04,.15,z+zz),.15,12);[K.poly('trave',[(.15*math.cos(t),.15*math.sin(t)) for t in np.linspace(0,2*math.pi,13)[:-1]],fr=lambda u,v,a=a,e=e:(x+a+e,.15+v,z+zz+u),to=(x+a+e*99,.15,z+zz)) for e in(-.04,.04)]
cannone(-3.2,1.05,1);cannone(3.2,1.05,1)
LA=[(x,z) for x in(-4.8,0,4.8) for z in(2.6,5.4,8.6)]
for x,z in LA:cil(K,'ferro',(x,AC,z),(x,3.25,z),.012,5);K.lathe('verdem',x,z,[(.04,3.3),(.08,3.22),(.3,3.02),(.31,3.0),(.0,3.06)],16);K.lathe('luce',x,z,[(0,3.05),(.07,3.02),(.08,2.95),(.05,2.89),(0,2.87)],10)
# ================= NAUTICA E PESCA: facciata
K=E=Kit(TILE);W=5.;H=2.6
K.box('bianco',-W/2,W/2,0,H,0,.06);fac(K,'vetrina','z+',.10,-W/2+.12,-.62,.5,2.3);fac(K,'vetrinb','z+',.10,.62,W/2-.12,.5,2.3);fac(K,'porta','z+',.08,-.52,.52,.03,2.3)
for x in(-W/2+.06,-.57,.57,W/2-.06):K.box('blu',x-.06,x+.06,0,2.36,.06,.17)
K.box('blu',-W/2,W/2,2.3,2.42,.06,.19);K.box('blu',-W/2,-.55,0,.5,.06,.16);K.box('blu',.55,W/2,0,.5,.06,.16);K.box('ottone',.36,.4,.9,1.3,.1,.15)
K.box('blu',-W/2-.05,W/2+.05,2.46,3.02,.05,.22);fac(K,'scritta','z+',.226,-W/2,W/2,2.48,3.0)
for x in(-1.55,1.55):K.sweep('ferro',[(x,3.02,.15),(x,3.2,.3),(x,3.16,.5)],[(-.012,-.012),(.012,-.012),(.012,.012),(-.012,.012)]);K.box('ferro',x-.1,x+.1,3.08,3.16,.44,.6)
# salvagente appeso accanto alla porta
def ciamb(K,c,R,r,nor='z',mats=('bianco','rosso'),nn=24):
    for q in range(4):
        P=[];
        for t in np.linspace(q*math.pi/2,(q+1)*math.pi/2,7):
            row=[]
            for a in np.linspace(0,2*math.pi,9):
                l=R+r*math.cos(a);d=r*math.sin(a);u,v=l*math.cos(t+.4),l*math.sin(t+.4);row.append((c[0]+u,c[1]+v,c[2]+d) if nor=='z' else ((c[0]+d,c[1]+v,c[2]+u) if nor=='x' else (c[0]+u,c[1]+d,c[2]+v)))
            P.append(row)
        K.grid(mats[q%len(mats)],P)
# ---------------- interno 9 x 9 x 3
NW,ND,NC=4.5,9.,3.;K,w=base(NW,ND,NC,'muro','soff');N_=K
w((-NW,0),(-NW,ND));w((NW,0),(NW,ND));w((-NW,ND),(NW,ND));w((-NW,0),(-2.4,0));w((2.4,0),(NW,0));w((-2.4,0),(2.4,0),2.35,NC);w((-2.4,0),(-.6,0),0,.45);w((.6,0),(2.4,0),0,.45)
fac(K,'strada','z+',0,-2.4,-.6,.45,2.35);fac(K,'strada','z+',0,.6,2.4,.45,2.35);fac(K,'strada','z+',0,-.55,.55,.05,2.3)
for x in(-2.43,-.6,.54,2.37):K.box('blu',x,x+.06,0,2.38,-.02,.08)
K.box('blu',-2.43,2.43,2.33,2.42,-.02,.09);K.box('zerbino',-.8,.8,0,.012,.15,1.05)
for a in((-NW,-NW+.025,0,ND),(NW-.025,NW,0,ND),(-NW,NW,ND-.025,ND)):K.box('blu',a[0],a[1],0,.12,a[2],a[3]);K.box('blu',a[0],a[1],2.62,2.8,a[2],a[3])
# sinistra entrando (x+): rastrelliera delle canne, sopra i mulinelli
K.box('legno',NW-.62,NW-.03,0,.16,1.0,5.2,size=.5);K.box('legno',NW-.12,NW-.03,1.15,1.27,1.0,5.2,size=.5);K.box('legno',NW-.4,NW-.03,1.32,1.36,1.0,5.2,size=.5)
CC=['rosso','nero','blu','giallo','carb','verdep']
for i in range(26):
    z=1.12+i*.158;c=CC[R.randint(6)];x=NW-.5+R.uniform(-.02,.02);p=lambda t:(x+.36*t,.16+2.3*t,z)
    cil(K,'sughero' if i%2 else 'nero',p(0),p(.17),.016,6);cil(K,c,p(.17),p(.62),.0085,5);cil(K,c,p(.62),p(1.05),.0045,4);K.box('ferro',x-.03,x+.045,.52,.6,z-.028,z+.028)
for i in range(13):z=1.2+i*.31;K.lathe('ferro' if i%3 else 'oro',NW-.24,z,[(0,1.36),(.05,1.36),(.05,1.38),(.03,1.39),(.03,1.45),(.05,1.46),(.05,1.48),(0,1.48)],10)
fac(K,'poster','x-',NW-.03,5.3,6.1,1.25,2.27)
# destra (x-): pareti di esche artificiali e scaffali
fac(K,'esche','x+',-NW+.05,1.0,4.6,.9,2.5);K.box('legno',-NW+.03,-NW+.5,0,.8,1.0,4.6,size=.5);K.box('blu',-NW+.03,-NW+.54,.8,.84,.97,4.63)
for i in range(9):z=1.15+i*.38;K.box(['rosso','verdep','blu','giallo'][i%4],-NW+.12,-NW+.42,.84,.99,z,z+.3);K.box('nero',-NW+.24,-NW+.3,.99,1.02,z+.08,z+.22)
for y in(.1,.75,1.4,2.05):K.box('bianco',-NW+.03,-NW+.55,y,y+.035,4.9,8.0)
for z in(4.88,6.43,7.98):K.box('blu',-NW+.03,-NW+.55,0,2.4,z,z+.04)
def rotolo(x,y,z,c,r=.13):
    for k in range(4):ciamb(K,(x,y+.02+.034*k,z),r,.018,'y',(c,))
for i,c in enumerate(('bianco','blu','rosso','giallo','bianco','verdep')):rotolo(-NW+.3,.785,5.2+i*.45,c)
for i in range(4):x,z=-NW+.3,5.15+i*.36;K.lathe(('blu','bianco')[i%2],x,z,[(0,.135),(.05,.15),(.1,.2),(.11,.3),(.11,.5),(.1,.6),(.05,.65),(.02,.7),(0,.7)],12)
for i in range(3):K.box('rosso',-NW+.12,-NW+.42,.135,.45,6.75+i*.4,6.75+i*.4+.3);K.box('nero',-NW+.2,-NW+.26,.45,.5,6.85+i*.4,6.93+i*.4)
for i in range(5):z=5.02+i*.29;K.box('aranc',-NW+.1,-NW+.4,1.435,1.8,z,z+.22);K.box('giallo',-NW+.4,-NW+.405,1.55,1.6,z,z+.22)
for i in range(5):z=6.55+i*.29;K.box(['bianco','blu'][i%2],-NW+.1,-NW+.42,1.435,1.62+.04*(i%3),z,z+.24)
for i in range(6):z=5.05+i*.5;K.lathe(['bianco','giallo','ferro'][i%3],-NW+.3,z,[(0,2.085),(.09,2.085),(.09,2.3),(.04,2.33),(.03,2.38),(0,2.38)],12)
# isola centrale: mulinelli in scatola, secchi, stivali
K.box('blu',-.75,.75,0,.12,2.6,4.8)
for y in(.12,.55,.95):
    q=.7-.18*(y>.5)-.17*(y>.9);K.box('bianco',-q,q,y,y+.03,2.65,4.75)
    for s in(-1,1):
        z=2.7
        while z<4.6:l=R.uniform(.13,.26);h=R.uniform(.1,.26);K.box(CC[R.randint(6)],*sorted((s*(q-.02),s*(q-.2))),y+.03,y+.03+h,z,z+l);K.box('bianco',*sorted((s*(q-.019),s*(q-.021))),y+.03+h*.35,y+.03+h*.65,z+.02,z+l-.02);z+=l+.02
fac(K,'cart','x+',.03,2.7,4.7,1.25,1.6);fac(K,'cart','x-',-.03,2.7,4.7,1.25,1.6);K.box('blu',-.028,.028,.95,1.62,2.68,4.72)
# banco in fondo, cassa, bilancia, vasca delle esche vive
K.box('legno',-1.9,2.6,0,.94,6.5,7.1,size=.4);K.box('blu',-1.98,2.68,.94,1.0,6.44,7.14);fac(K,'fronte','z-',6.495,-1.8,2.5,.18,.86)
K.box('nero',1.6,2.15,1.,1.1,6.65,7.);K.box('nero',1.65,2.1,1.1,1.42,6.92,6.96);fac(K,'schermo','z-',6.915,1.68,2.07,1.13,1.39)
K.box('ferro',.6,1.05,1.,1.06,6.6,6.95);K.box('bianco',.55,1.1,1.1,1.12,6.58,6.97);K.box('ferro',.8,.85,1.06,1.1,6.75,6.8)
K.box('bianco',2.95,NW-.04,0,.75,6.2,8.5);fac(K,'vasca','x-',2.94,6.25,8.45,.76,1.35);fac(K,'vasca','z-',6.19,2.97,NW-.06,.76,1.35);K.box('acqua',2.95,NW-.04,.75,1.28,6.2,8.5);K.box('blu',2.92,NW-.02,1.35,1.4,6.17,8.53);fac(K,'viva','x-',NW-.03,6.3,8.4,1.6,2.1)
# parete di fondo: eliche, taniche, bandiera
K.box('legno',-3.4,2.5,1.15,2.5,ND-.08,ND-.03,size=.5)
def elica(x,y,r,c):
    K.grid(c,[[(x+.05*math.cos(a)*q,y+.05*math.sin(a)*q,ND-.1-d) for a in np.linspace(0,2*math.pi,11)] for q,d in((1,0),(1,.1),(.5,.15),(0,.16))])
    for k in range(3):
        b=k*2.094+.3;pts=[]
        for t in np.linspace(0,1,6):
            L=.04+r*t;wd=.1*math.sin(math.pi*min(1,t*.8+.18))*r/.16;row=[]
            for s in(-1,-.3,.4,1):
                an=b+s*wd/(L+.02)*.55+t*.35;row.append((x+L*math.cos(an),y+L*math.sin(an),ND-.12-.03*s-.015))
            pts.append(row)
        K.grid(c,pts)
for i in range(4):elica(-2.8+i*.62,2.08,.17+.02*(i%2),('nero','ferro','oro','ferro')[i])
ciamb(K,(.35,1.95,ND-.16),.27,.065);ciamb(K,(1.2,1.95,ND-.16),.27,.065,mats=('bianco','blu'));fac(K,'mare','z-',ND-.085,1.65,2.45,1.35,2.35)
for i in range(4):x=-2.95+i*.55;K.box('rosso',x-.2,x+.2,1.22,1.52,ND-.36,ND-.1);K.box('nero',x-.14,x-.06,1.52,1.57,ND-.26,ND-.18)
K.box('legno',-3.4,1.3,1.17,1.21,ND-.4,ND-.03,size=.5);K.box('legno',-3.4,2.5,0,.85,ND-.5,ND-.03,size=.5);K.box('blu',-3.42,2.52,.85,.89,ND-.53,ND-.03)
# rete da pesca e galleggianti sotto il soffitto
for i in range(10):x=-3.6+i*.8;K.tube('corda',[(x,2.92-.16*math.sin(t*math.pi),1.2+5*t) for t in np.linspace(0,1,9)],.006,4)
for j in range(12):
    t=j/11;z=1.2+5*t;K.tube('corda',[(x,2.92-.16*math.sin(t*math.pi)-.02*math.sin((x+3.6)*4),z) for x in np.linspace(-3.6,3.6,13)],.005,4)
for i in range(7):x,z=-3.2+i*1.05,1.6+(i*1.7)%4.2;K.lathe(('aranc','bianco')[i%2],x,z,[(0,2.6),(.06,2.62),(.085,2.69),(.06,2.76),(0,2.78)],10)
LN=[(x,z) for x in(-2.4,2.4) for z in(1.8,4.6,7.6)]
for x,z in LN:K.box('soffb',x-.62,x+.62,NC-.05,NC-.01,z-.1,z+.1);K.box('luce',x-.58,x+.58,NC-.056,NC-.05,z-.07,z+.07)
# ================= immagini
def I_(w,h,bg):im=Image.new('RGB',(w,h),bg);return im,ImageDraw.Draw(im)
def wp(im,q=86):return tex.webp(np.asarray(im,np.float32),q)
def tx():
    o={};q=np.random.RandomState(4);col=[(206,46,46),(24,92,170),(240,190,40),(36,40,46),(30,140,90),(236,120,34),(240,240,236)]
    a=tex.mattoni(512);a=np.asarray(a,np.float32);o['matt']=tex.webp(a[...,:3]*.92,84)
    s=tex.stone(512)if tex.stone.__defaults__ else tex.stone(512);s=np.asarray(s,np.float32)[...,:3];o['pietra']=tex.webp(np.clip(s/s.mean((0,1))*np.array((206,196,176)),0,255),80)
    w=tex.wood(512);w=w/w.mean((0,1));o['legno']=tex.webp(np.clip((1+(w-1)*.7)*np.array((156,104,62)),0,255),82);o['trave']=tex.webp(np.clip((1+(w-1)*.8)*np.array((104,70,44)),0,255),80)
    X=np.arange(512);g=np.where((X%102)<4,.45,1)*(1+.10*np.sin(X//102*2.7));o['assi']=tex.webp(np.clip((1+(w-1)*.7)*np.array((140,100,66))*g[None,:,None],0,255),80)
    Y,X=np.mgrid[0:512,0:512];n=tex.noise(512,512,30,3,3);r=Y//128;off=(r%2)*100;c=((X+off)%512)//171;e=np.minimum(np.minimum(Y%128,127-Y%128),np.minimum(((X+off)%512)%171,170-((X+off)%512)%171));tt=.86+.2*((r*7+c*5)%6)/6
    p=np.ones((512,512,3))*np.array((164,158,148))*(tt*(.86+.26*n)*np.clip(.55+e/7,.55,1))[...,None];o['pav']=tex.webp(p,84)
    p=np.clip((1+(w-1)*.55)*np.array((196,164,122))*np.where((Y%64)<2,.6,1)[...,None]*(1+.07*np.sin(Y//64*3.1))[...,None],0,255);o['pavn']=tex.webp(p,84)
    a=np.ones((128,128,3))*238;a[:3]*=.85;a[:,:3]*=.85;o['soff']=tex.webp(a,80)
    im,d=I_(384,460,(58,40,28));[d.rectangle((j*96+3,0,j*96+92,460),fill=tuple(int(v*(.9+.1*(j%2))) for v in(96,64,40))) for j in range(4)];[d.rectangle((0,y,384,y+26),fill=(44,44,46)) for y in(50,220,390)];[d.ellipse((x-7,y+6,x+7,y+20),fill=(96,96,98)) for y in(50,220,390) for x in range(20,384,48)];d.rectangle((189,0,195,460),fill=(20,16,12));o['portone']=wp(im)
    im,d=I_(256,192,(92,62,38));[(d.rounded_rectangle((8,8+j*61,248,62+j*61),4,fill=(132,90,54),outline=(66,42,24),width=3),d.ellipse((116,28+j*61,140,44+j*61),fill=(196,160,80)),d.rectangle((96,14+j*61,160,24+j*61),fill=(232,224,200))) for j in range(3)];o['cassetti']=wp(im)
    im,d=I_(1024,102,(44,28,18));d.rectangle((5,5,1018,96),outline=(204,162,74),width=4);d.text((512,51),"ARMERIA  DELL'ARSENALE",font=FN(1,56),fill=(230,188,96),anchor='mm');o['insegna']=wp(im,90)
    im,d=I_(256,128,(70,84,52));[d.line((0,y,256,y),fill=(58,70,44),width=2) for y in(42,85)];d.text((128,46),'MUNIZIONI',font=FN(1,36),fill=(226,206,120),anchor='mm');d.text((128,92),'ARSENALE · VE',font=FN(1,20),fill=(206,190,120),anchor='mm');o['cassa']=wp(im,88)
    im,d=I_(192,112,(18,40,30));d.text((96,34),'TOTALE',font=FN(1,20),fill=(200,240,214),anchor='mm');d.text((96,74),'0 schei',font=FN(1,30),fill=(130,240,170),anchor='mm');o['schermo']=wp(im)
    # nautica
    im,d=I_(1024,106,BL);d.text((512,42),'NAUTICA  &  PESCA',font=FI(66),fill=(255,255,255),anchor='mm');d.text((512,88),'VIA GARIBALDI  ·  CANNE  ·  ESCHE  ·  ELICHE  ·  TANICHE',font=FN(1,20),fill=(255,214,90),anchor='mm');o['scritta']=wp(im,90)
    def vet(seed,t):
        q=np.random.RandomState(seed);im,d=I_(400,384,(34,52,70));[d.line((0,y,400,y),fill=(40+y//8,62+y//7,84+y//7)) for y in range(384)]
        for i in range(9):x=30+i*42;d.line((x,350,x+30,70),fill=col[q.randint(6)],width=5);d.line((x,350,x+5,300),fill=(200,160,110),width=9);d.ellipse((x-6,268,x+18,292),fill=(180,184,190))
        for i in range(12):x=int(q.uniform(10,360));h=int(q.uniform(24,56));d.rectangle((x,376-h,x+34,376),fill=col[q.randint(7)])
        d.ellipse((290,90,380,180),outline=(240,240,240),width=20);[d.arc((290,90,380,180),b,b+45,fill=(214,40,40),width=20) for b in(0,90,180,270)]
        d.rectangle((30,20,250,70),fill=(250,250,246));d.text((140,45),t,font=FN(1,25),fill=BL,anchor='mm');mk=Image.new('L',(400,384),0);ImageDraw.Draw(mk).polygon([(40,384),(180,0),(250,0),(110,384)],fill=30);im.paste(Image.new('RGB',(400,384),(255,255,255)),(0,0),mk);return im
    o['vetrina']=wp(vet(1,'ESCHE VIVE'));o['vetrinb']=wp(vet(6,'MULINELLI'))
    im,d=I_(200,430,(60,84,104));[d.line((0,y,200,y),fill=(110-y//8,136-y//8,156-y//8)) for y in range(430)];d.rectangle((50,150,150,196),fill=(24,140,80));d.text((100,173),'APERTO',font=FN(1,21),fill=(255,255,255),anchor='mm');o['porta']=wp(im)
    im,d=I_(410,256,(196,214,230));x=0
    while x<410:b=int(q.randint(70,130));c=[(204,142,92),(222,186,128),(196,110,88),(228,206,172)][q.randint(4)];h=int(q.randint(0,40));d.rectangle((x,h,x+b,196),fill=c);[d.rectangle((x+14+k*34,h+26+j*56,x+30+k*34,h+56+j*56),fill=(70,84,78)) for k in range(b//34) for j in range(3)];x+=b
    d.rectangle((0,196,410,256),fill=(182,176,166));o['strada']=wp(im.filter(ImageFilter.GaussianBlur(2.2)))
    im,d=I_(1024,456,(232,236,238));[d.ellipse((x,y,x+4,y+4),fill=(150,156,160)) for x in range(8,1024,24) for y in range(8,456,24)]
    for j in range(5):
        for i in range(17):
            x,y=i*60+8,j*90+8;c=col[q.randint(6)];d.rounded_rectangle((x,y,x+50,y+80),4,fill=(250,250,250),outline=(180,186,190),width=2);d.rectangle((x,y,x+50,y+18),fill=c);k=q.randint(3);c2=col[q.randint(6)]
            if k<2:d.ellipse((x+8,y+38,x+42,y+56),fill=c2);d.polygon([(x+40,y+47),(x+48,y+38),(x+48,y+56)],fill=c2);d.ellipse((x+12,y+43,x+18,y+49),fill=(255,255,255));d.ellipse((x+14,y+45,x+17,y+48),fill=(0,0,0));d.arc((x+18,y+52,x+28,y+68),0,200,fill=(90,90,96),width=2)
            else:d.line((x+25,y+24,x+25,y+52),fill=(120,120,126),width=2);d.ellipse((x+19,y+40,x+31,y+60),fill=c2);d.arc((x+18,y+54,x+32,y+72),0,190,fill=(90,90,96),width=2)
    o['esche']=wp(im,88)
    im,d=I_(300,382,(20,66,110));[d.arc((-60+i*70,300,60+i*70,360),200,340,fill=(120,180,220),width=5) for i in range(7)];d.text((150,50),'LAGUNA',font=FN(1,52),fill=(255,255,255),anchor='mm');d.text((150,96),'pesca e barca',font=FN(0,26),fill=(255,214,90),anchor='mm');d.ellipse((60,150,220,240),fill=(190,204,214));d.polygon([(205,195),(262,150),(262,240)],fill=(160,176,190));d.ellipse((88,178,104,194),fill=(20,20,24));d.arc((100,160,150,230),270,90,fill=(130,146,160),width=4);o['poster']=wp(im,88)
    im,d=I_(512,90,BL);d.text((256,45),'MULINELLI  E  SCATOLE',font=FN(1,34),fill=(255,255,255),anchor='mm');o['cart']=wp(im,90)
    im,d=I_(1024,162,(240,240,234));[(d.rectangle((i*256+8,8,i*256+248,154),fill=c),d.text((i*256+128,81),t,font=FN(1,30),fill=(255,255,255),anchor='mm',align='center')) for i,(t,c) in enumerate((('CANNE',(24,92,170)),('ESCHE',(206,60,46)),('ELICHE',(36,44,54)),('COMPRO\nPESCE',(24,130,84))))];o['fronte']=wp(im,88)
    im,d=I_(512,140,(120,186,206));[d.line((0,y,512,y),fill=(120-y//3,186-y//4,206-y//5)) for y in range(140)];[(d.ellipse((x,y,x+30,y+10),fill=(236,170,130)),d.line((x+30,y+5,x+42,y),fill=(236,170,130),width=2)) for x,y in zip(q.randint(0,470,22),q.randint(40,125,22))];[d.ellipse((x,y,x+6,y+6),outline=(230,246,250)) for x,y in zip(q.randint(0,500,40),q.randint(0,130,40))];o['vasca']=wp(im)
    im,d=I_(512,122,(206,60,46));d.text((256,61),'ESCHE VIVE',font=FN(1,66),fill=(255,255,255),anchor='mm');o['viva']=wp(im,90)
    im,d=I_(256,320,(206,226,234));[(d.polygon([(int(q.uniform(0,256)),int(q.uniform(0,320))) for _ in range(5)],fill=(226,214,176))) for _ in range(4)];[d.line([(int(q.uniform(0,256)),int(q.uniform(0,320))) for _ in range(5)],fill=(90,150,190),width=5) for _ in range(6)];d.rectangle((0,0,256,36),fill=BL);d.text((128,18),'CARTA DELLA LAGUNA',font=FN(1,17),fill=(255,255,255),anchor='mm');o['mare']=wp(im)
    return o
if __name__=='__main__':
    RA=finish(A_,.7);RE=finish(E,2);RN=finish(N_,.7);RN['pavn']=RN.pop('pav');cnt=lambda R_:sum(len(d['F']) for d in R_.values());print('armeria',cnt(RA),'nautica fuori',cnt(RE),'dentro',cnt(RN))
    if '--svelto' in sys.argv:
        for R_ in(RA,RN):
            for d in R_.values():d['E']=np.ones((len(d['V']),3))*.9
    else:emis(RA,ray_of([(RA,0)]),[(x,2.8,z) for x,z in LA],True,72,.5);emis(RN,ray_of([(RN,0)]),[(x+dx,NC-.14,z) for x,z in LN for dx in(-.4,.4)],True,72,.6)
    T_=tx();L=lambda *a:tuple((c/255)**2.2 for c in a)
    col=dict(ferro=L(62,64,68),verdem=L(74,88,56),feltro=L(30,82,56),bronzo=L(150,112,60),luce=(1,.95,.8),blu=L(*BL),bianco=L(240,241,240),muro=L(236,240,240),rosso=L(204,38,36),nero=L(34,36,40),giallo=L(242,196,44),carb=L(70,76,84),verdep=L(36,132,84),aranc=L(240,116,30),oro=L(214,168,72),ottone=L(204,160,84),sughero=L(198,154,104),corda=L(170,180,150),zerbino=L(64,62,60),soffb=L(232,232,230),acqua=L(120,190,206))
    G=('strada','luce','schermo')
    for f,n,R_,un in(('armeria.glb','dentro',RA,True),('nautica-fuori.glb','fuori',RE,False),('nautica-dentro.glb','dentro',RN,True)):
        lu=lambda m,d:(np.ones_like(d['E']) if m in G else np.clip(1-np.exp(-2.1*d['E']),.02,1)) if un else np.ones((len(d['V']),3));im=[k for k in T_ if k in R_];mats=[];p=[];V=[];N=[];Fa=[];Co=[];o=0;ex=lambda:dict(doubleSided=True,**({'extensions':dict(KHR_materials_unlit={})} if un else {}))
        for m,d in R_.items():
            if m in T_:mats.append((m,im.index(m),(1,1,1),ex()));p.append((len(mats)-1,d['V'],None if un else d['N'],d['U'],(lu(m,d)*65535).astype(np.uint16),d['F']))
            else:V.append(d['V']);N.append(d['N']);Fa.append(d['F']+o);o+=len(d['V']);Co.append(lu(m,d)*np.array(col[m]))
        mats.append(('tinte',None,(1,1,1),ex()));p.append((len(mats)-1,np.concatenate(V),None if un else np.concatenate(N),None,(np.clip(np.concatenate(Co),0,1)*65535).astype(np.uint16),np.concatenate(Fa)))
        glb(f,[(n,p)],mats,[T_[k] for k in im]);print(f,round(os.path.getsize(f)/1e6,2),'MB',len(mats),'disegni')
