# Pizzeria (facciata + interno col forno a legna), Ferramenta (facciata + interno), Centro scommesse e Cambio valuta (solo facciate), plateatico e pizze. Nomi generici, nessun marchio vero.
# Origine = centro della porta sul filo della facciata; DENTRO z verso il fondo, x a sinistra entrando. Solidi uguali in `NEG.pizza` / `NEG.ferramenta` di gtvenice.js. Uso: python3 altri.py [--svelto]
exec(open('cibo.py').read().split("if __name__=='__main__':")[0])
tx_cibo=tx;TILE.update(matton=1.2,forato=1.2,pann=1.5,blus=2.,mos=.8)
RJ=np.random.RandomState(21)
# ================= PIZZERIA: interno 7,6 x 8 m
W,D,C=3.8,8.,3.05;K,w=base(W,D,C,'muro','travi');PZ=K;TP=[(-2.55,2.1),(2.55,2.1),(-2.55,4.05),(2.55,4.05)]
w((-W,0),(-W,D));w((W,0),(W,D));w((-W,D),(W,D));w((-W,0),(-1.7,0));w((1.7,0),(W,0));w((-1.7,0),(1.7,0),2.4,C)
for a0,a1 in((-1.7,-.56),(.56,1.7)):w((a0,0),(a1,0),0,.8);fac(K,'strada','z+',0,a0,a1,.8,2.4)
fac(K,'strada','z+',0,-.5,.5,.05,2.34);[K.box('vinol',x-.04,x+.04,0,2.42,-.02,.09) for x in(-1.7,-.54,.54,1.7)];K.box('vinol',-1.74,1.74,2.36,2.46,-.02,.1);K.box('zerbino',-.7,.7,0,.012,.2,1.0)
for x0,x1,q0,q1 in((-W,-W+.05,0,D),(W-.05,W,0,D)):K.box('matton',x0,x1,0,1.1,q0,q1,size=.5);K.box('legno',x0-.02,x1+.02,1.1,1.15,q0,q1)
for z in(1.2,3.,4.8,6.6):K.box('trave',-W,W,C-.2,C,z-.09,z+.09,size=.5)
def pizza(K,x,y,z,r,k,fette=0):
    n=22;K.lathe('pasta',x,z,[(0,y+.004),(r*.9,y+.004),(r,y+.014),(r*.985,y+.032),(r*.9,y+.03),(r*.86,y+.018)],n);K.lathe(('rosso','crema','rosso','crema','rosso')[k%5],x,z,[(r*.875,y+.018),(r*.5,y+.021),(0,y+.021)],n);q=np.random.RandomState(k*7+3)
    for i in range(9):a=i*2.4;d=r*(.18+.55*((i*.618)%1));K.lathe('mozza',x+d*math.cos(a),z+d*math.sin(a),[(r*.17*q.uniform(.7,1.15),y+.0212),(r*.1,y+.027),(0,y+.028)],8)
    c=('foglia','salame','oliva','prosc','salame')[k%5]
    for i in range(4 if k==0 else 9):
        a=i*2.4+1;d=r*(.12+.6*((i*.618+.3)%1));X,Z=x+d*math.cos(a),z+d*math.sin(a)
        if c=='foglia':K.lathe(c,X,Z,[(r*.1,y+.03),(r*.05,y+.036),(0,y+.036)],6)
        elif c=='oliva':K.lathe(c,X,Z,[(r*.055,y+.024),(r*.05,y+.036),(0,y+.036)],7)
        elif c=='prosc':K.box(c,X-r*.13,X+r*.13,y+.026,y+.034,Z-r*.07,Z+r*.07)
        else:K.lathe(c,X,Z,[(r*.12,y+.026),(r*.115,y+.033),(0,y+.033)],10)
for i,(x,z) in enumerate(TP):
    y=tavolo(K,x,z,.4);[sedia(K,x,z+s*.68,s) for s in(-1,1)]
    for s in(-1,1):piatto(K,x,y,z+s*.2,.165);pizza(K,x,y+.02,z+s*.2,.145,i*2+(s>0));calice(K,x+.3*s,y,z+.05*s,.13,vino=('birra','cola')[(i+(s>0))%2])
    K.lathe('verdeb',x-.27,z,[(0,y),(.03,y),(.032,y+.12),(.012,y+.17),(.012,y+.21),(0,y+.21)],9)
# banco: mattoni, marmo, vetrina con le teglie al taglio
K.box('matton',-W,W,0,1.02,5.55,6.15,size=.5);K.box('marmoc',-W,W,1.02,1.08,5.45,6.2);a,b=-3.4,-.4
K.box('acciaio',a,b,1.08,1.13,5.62,6.12,size=.5)
for i in range(4):
    x=a+.38+i*.75;K.box('nero',x-.34,x+.34,1.13,1.15,5.66,6.08);K.box('pasta',x-.32,x+.32,1.15,1.172,5.68,6.06);K.box(('rosso','crema','rosso','crema')[i],x-.295,x+.295,1.172,1.178,5.705,6.035)
    for u in range(5):
        for v in range(3):K.box('mozza',x-.27+u*.12,x-.2+u*.12,1.178,1.184,5.73+v*.11,5.79+v*.11);K.lathe(('foglia','salame','oliva','prosc')[i],x-.2+u*.11,5.78+v*.1,[(.022,1.184),(.02,1.19),(0,1.19)],7)
for x in(a,b-.015):[K.box('acciaiot',x,x+.015,1.08,1.5,z,z+.015) for z in(5.62,6.1)]
K.box('acciaiot',a,b,1.49,1.51,5.62,6.115);K.box('luce',a+.05,b-.05,1.478,1.488,5.84,5.9);K.box('nero',.9,1.35,1.08,1.18,5.7,6.05);K.box('nero',.95,1.3,1.18,1.46,5.98,6.01);fac(K,'schermo','z+',6.015,.97,1.28,1.2,1.44)
[K.box('cartone',2.0,2.42,1.08+i*.045,1.12+i*.045,5.62,6.04) for i in range(9)];[K.box('cartone',2.6,3.02,1.08+i*.045,1.12+i*.045,5.64,6.06) for i in range(5)]
# forno a legna: base in mattoni, cupola, bocca col fuoco, canna fumaria
ox,oz=2.35,7.02;K.box('matton',ox-.95,ox+.95,0,.95,oz-.62,D-.03,size=.5);K.box('marmoc',ox-1.0,ox+1.0,.95,1.0,oz-.72,D-.03);R0=.9
K.lathe('mos',ox,oz+.2,[(R0,1.0),(R0,1.3)]+[(R0*math.cos(t),1.3+.72*math.sin(t)) for t in np.linspace(.12,math.pi/2,9)],28,uvs=None);cil(K,'matton',(ox,1.9,oz+.25),(ox,C,oz+.25),.17,14)
B=[(ox-.36*math.cos(t),1.0+.0+.12+.34*math.sin(t)) for t in np.linspace(0,math.pi,13)];zf=oz-.74
K.poly('nero',[(ox-.36,1.0)]+B+[(ox+.36,1.0)],fr=lambda u,v:(u,v,zf-.004),to=(ox,1.2,0))
for p,q in zip([(ox-.36,1.0)]+B,B+[(ox+.36,1.0)]):
    f=1.3;P=lambda r,z_:(ox+(r[0]-ox)*f,1.0+(r[1]-1.0)*f,z_);K.quad('matton',(p[0],p[1],zf-.03),(q[0],q[1],zf-.03),P(q,zf-.03),P(p,zf-.03),to=(ox,1.2,0));K.quad('matton',P(p,zf-.03),P(q,zf-.03),P(q,oz-.3),P(p,oz-.3),to=((p[0]-ox)*99,99,oz))
for i,(dx,h,r) in enumerate(((-.17,.24,.075),(-.05,.32,.09),(.09,.27,.08),(.2,.18,.06))):K.lathe('fuoco',ox+dx,zf-.012,[(0,1.02),(r,1.05),(r*.8,1.0+h*.5),(0,1.0+h)],7);K.lathe('luce',ox+dx,zf-.02,[(0,1.02),(r*.5,1.05),(r*.35,1.0+h*.4),(0,1.0+h*.65)],6)
[cil(K,'trave',(ox-.28+.1*i,1.03,zf-.03),(ox-.2+.1*i,1.05,zf+.02),.03,6) for i in range(5)];[cil(K,'legno',(ox-.72+i*.16,.18+j*.16,oz-.625),(ox-.72+i*.16,.18+j*.16,oz-.5),.07,8) for i in range(10) for j in range(4)]
cil(K,'legnoc',(.95,.02,7.75),(1.05,1.9,7.9),.018,6);K.box('acciaiot',.87,1.21,1.88,2.28,7.86,7.875)
# retro: piano di marmo con le palline d'impasto, listino, scaffale
K.box('legno',-W,.7,0,.9,D-.65,D-.04,size=.5);K.box('marmoc',-W,.7,.9,.95,D-.7,D-.04)
for i in range(5):
    for j in range(2):K.lathe('impasto',-3.2+i*.2,D-.5+j*.2,[(.0,.95),(.075,.96),(.08,.99),(.05,1.02),(0,1.03)],12)
K.lathe('impasto',-1.6,D-.38,[(0,.955),(.2,.955),(.21,.965),(.19,.975),(0,.97)],20);cil(K,'legnoc',(-1.2,.98,D-.55),(-.75,.98,D-.3),.03,8);[K.lathe('acciaiot',-.4+i*.26,D-.35,[(0,.96),(.09,.96),(.11,1.05),(.1,1.05),(.08,.97)],14) for i in range(3)];[K.lathe(('rosso','mozza','foglia')[i],-.4+i*.26,D-.35,[(.1,1.035),(0,1.045)],12) for i in range(3)]
fac(K,'piast','z-',D-.02,-W,W,.95,1.5,(0,0,9.5,.7));K.box('legno',-3.35,.35,1.55,2.62,D-.07,D-.03);fac(K,'listino','z-',D-.075,-3.3,.3,1.6,2.57)
for s,z,m in((1,3.05,'quadro3'),(-1,3.05,'napoli'),(1,5.0,'quadro2')):c=s*(W-.03);K.box('legno',*sorted((c,c-s*.03)),1.5,2.2,z-.5,z+.5);fac(K,m,'x-' if s>0 else 'x+',c-s*.034,z-.46,z+.46,1.54,2.16)
LPZ=[(x,1.95,z) for x,z in TP]+[(x,2.0,5.7) for x in(-2.4,-.4,1.6)]+[(0,2.3,7.0),(ox,1.25,zf-.35),(ox,1.2,zf-.2)]
for x,_,z in LPZ[:7]:lampada(K,x,z,C,1.95,'rossom')
# ================= PIZZE: un nodo ciascuna sul suo piatto
PIZZE={}
for i,n in enumerate(('margherita','diavola','marinara','prosciutto','vegetariana')):K=Kit(TILE);piatto(K,0,0,0,.18);pizza(K,0,.016,0,.158,i);PIZZE[n]=K
K=Kit(TILE);K.box('cartone',-.12,.12,0,.006,-.12,.12);K.poly('pasta',[(-.09,-.1),(.09,-.1),(0,.11)],fr=lambda u,v:(u,.02,v),to=(0,9,0));K.poly('rosso',[(-.07,-.075),(.07,-.075),(0,.095)],fr=lambda u,v:(u,.023,v),to=(0,9,0));K.box('pasta',-.092,.092,.006,.034,-.115,-.09);[K.lathe('mozza',x,z,[(.017,.024),(0,.029)],7) for x,z in((-.03,-.05),(.03,-.04),(0,.02))];PIZZE['trancio']=K
# ================= FERRAMENTA: interno 8 x 8 m
W,D,C=4.,8.,3.1;K,w=base(W,D,C,'muro','travi');FI_=K
w((-W,0),(-W,D));w((W,0),(W,D));w((-W,D),(W,D));w((-W,0),(-1.85,0));w((1.85,0),(W,0));w((-1.85,0),(1.85,0),2.4,C)
for a0,a1 in((-1.85,-.56),(.56,1.85)):w((a0,0),(a1,0),0,.8);fac(K,'strada','z+',0,a0,a1,.8,2.4)
fac(K,'strada','z+',0,-.5,.5,.05,2.34);[K.box('verdel',x-.04,x+.04,0,2.42,-.02,.09) for x in(-1.85,-.54,.54,1.85)];K.box('verdel',-1.89,1.89,2.36,2.46,-.02,.1);K.box('zerbino',-.7,.7,0,.012,.2,1.0)
COLT=('rosso','blub','verdeb','giallo','arancf','bianco','ferro')
def barattolo(K,x,y,z,r,h,c):K.lathe('acciaiot',x,z,[(0,y+h),(r*.86,y+h),(r*.9,y+h+.008),(r,y+h),(r,y+h-.02)],14);K.lathe(c,x,z,[(r*.99,y+h-.02),(r*.99,y+.015)],14);K.lathe('acciaiot',x,z,[(r,y+.015),(r,y)],14)
for s in(-1,1):   # scaffali lungo i lati
    X=lambda d:s*(W-.05-d);bx=lambda m,d0,d1,y0,y1,z0,z1,**k:K.box(m,*sorted((X(d0),X(d1))),y0,y1,z0,z1,**k)
    for z in np.arange(.7,5.3,1.5):bx('legno',0,.52,0,2.45,z-.02,z+.02,size=.5)
    for j,y in enumerate((.1,.55,1.0,1.45,1.9,2.35)):
        bx('legno',0,.5,y,y+.03,.7,5.2,size=.5)
        if j==5:continue
        z=.8
        while z<5.05:
            t=(j+int(z*7)+(s>0))%6;y1=y+.03
            if abs(((z-.7)%1.5))<.07 or 1.5-((z-.7)%1.5)<.2:z+=.1;continue
            if t<2:r=RJ.uniform(.07,.095);barattolo(K,X(.28),y1,z+r,r,RJ.uniform(.16,.24),COLT[RJ.randint(6)]);z+=2*r+.03
            elif t<4:b=RJ.uniform(.14,.24);h=RJ.uniform(.1,.26);bx(('cartone','blub','arancf','giallo')[RJ.randint(4)],.08,.42,y1,y1+h,z,z+b);bx('bianco',.42,.424,y1+h*.3,y1+h*.7,z+.02,z+b-.02);z+=b+.02
            else:K.lathe(('giallo','arancf','ferro','verdeb')[RJ.randint(4)],X(.27),z+.1,[(.05,y1),(.1,y1),(.105,y1+.07),(.1,y1+.14),(.05,y1+.14),(.045,y1+.07)],14);z+=.24
    K.box('verdel',*sorted((X(0),X(.5))),2.45,2.62,.68,5.22,size=.5)
# isola centrale: cassettini di viti, taniche rosse, eliche
K.box('legno',-.6,.6,0,.86,2.0,4.3,size=.5);K.box('legnoc',-.64,.64,.86,.9,1.96,4.34,size=.5)
for s,n in((-1,'x-'),(1,'x+')):[fac(K,'cassv',n,s*.604,2.05+i*.56,2.05+i*.56+.54,.08,.82) for i in range(4)]
def tanica(K,x,y,z,h,c='rosso'):K.box(c,x-.12,x+.12,y,y+h,z-.08,z+.08);K.box(c,x-.1,x+.1,y+h,y+h+.03,z-.06,z+.06);K.tube(c,[(x-.07,y+h+.02,z),(x-.06,y+h+.075,z),(x+.04,y+h+.075,z),(x+.05,y+h+.02,z)],.012,6);K.lathe('nero',x+.085,z,[(.022,y+h+.02),(.022,y+h+.06),(0,y+h+.06)],8);[K.box(c,x-.1,x+.1,y+h*.3+i*h*.18,y+h*.3+i*h*.18+.02,z-.086,z+.086) for i in range(3)]
[tanica(K,-.32+i*.32,.9,2.3,(.24,.3,.36)[i]) for i in range(3)]
def elica(K,c,r,m='acciaiot'):
    x,y,z=c;K.lathe(m,0,0,[]) if 0 else cil(K,m,(x,y,z-.05),(x,y,z+.05),r*.24,12)
    for i in range(3):
        a=i*2*math.pi/3+.3;P=lambda q,b,t:(x+q*math.cos(a+b),y+q*math.sin(a+b),z+t);K.grid(m,[[P(r*q,bb*(.55 if q>.4 else .3),-.045*bb*q) for bb in(-1,-.4,.4,1)] for q in(.2,.45,.7,.9)]);K.grid(m,[[P(r*q,bb*(.55 if q>.4 else .3),-.045*bb*q+.006) for bb in(1,.4,-.4,-1)] for q in(.2,.45,.7,.9)])
for i in range(2):K.box('legnoc',-.35+i*.7-.02,-.35+i*.7+.02,.9,1.0,2.93,2.97);elica(K,(-.35+i*.7,1.17,2.95),.17,('ottone','acciaiot')[i])
[K.box('legno',-.55+j*.38,-.2+j*.38,.9,1.0,3.3+i*.32,3.58+i*.32,size=.4) for i in range(3) for j in range(3)];[K.lathe(('ferro','ottone','acciaiot')[(i+j)%3],-.375+j*.38,3.44+i*.32,[(.13,1.0),(.08,1.03),(0,1.04)],9) for i in range(3) for j in range(3)]
# banco e parete degli attrezzi
K.box('legno',-2.6,2.6,0,.95,5.75,6.3,size=.4);K.box('legnoc',-2.66,2.66,.95,1.0,5.69,6.36,size=.4);[fac(K,'cassv','z-',5.744,-2.5+i*1.0,-1.52+i*1.0,.1,.9) for i in range(5)]
K.box('nero',1.2,1.65,1.0,1.1,5.9,6.25);K.box('nero',1.25,1.6,1.1,1.38,6.18,6.21);fac(K,'schermo','z+',6.215,1.27,1.58,1.12,1.36);cil(K,'ferro',(-1.6,1.0,6.05),(-1.6,1.12,6.05),.07,10);K.box('acciaiot',-1.8,-1.4,1.12,1.135,5.9,6.2)
fac(K,'forato','z-',D-.03,-3.8,3.8,.95,2.5,(0,0,6.3,1.3));K.box('verdel',-3.9,3.9,2.5,2.9,D-.12,D-.03,size=.5);fac(K,'insegnaf','z-',D-.125,-1.8,1.8,2.53,2.87);K.box('legno',-W,W,0,.9,D-.5,D-.04,size=.5);K.box('legnoc',-W,W,.9,.94,D-.54,D-.04,size=.5)
def attr(K,k,x,y,z):
    q=k%7
    if q==0:cil(K,'legnoc',(x,y-.3,z),(x,y,z),.014,6);K.box('ferro',x-.07,x+.06,y-.01,y+.035,z-.018,z+.018)                  # martello
    elif q==1:K.poly('acciaiot',[(x-.03,y),(x+.03,y+.0),(x+.05,y-.4),(x-.05,y-.36)],fr=lambda u,v:(u,v,z),to=(x,y,0));K.box('arancf',x-.05,x+.05,y,y+.1,z-.014,z+.014)   # sega
    elif q==2:cil(K,'acciaiot',(x,y-.3,z),(x,y-.02,z),.012,6);K.lathe('acciaiot',x,z,[],8) if 0 else K.tube('acciaiot',[(x+.035*math.cos(t),y+.02+.035*math.sin(t),z) for t in np.linspace(-1,4.2,9)],.011,5)  # chiave
    elif q==3:cil(K,('rosso','giallo','blub')[k%3],(x,y-.1,z),(x,y,z),.018,7);cil(K,'acciaiot',(x,y-.28,z),(x,y-.1,z),.006,5)     # cacciavite
    elif q==4:[cil(K,'rosso',(x+s*.05,y-.26,z),(x+s*.012,y-.08,z),.011,5) for s in(-1,1)];K.box('ferro',x-.022,x+.022,y-.08,y,z-.01,z+.01)                     # pinza
    elif q==5:K.tube(('arancf','blub','verdeb')[k%3],[(x+.1*math.cos(t),y-.13+.13*math.sin(t),z-.012*(t/9)) for t in np.linspace(0,18.8,40)],.011,5)              # corda
    else:K.box('giallo',x-.05,x+.05,y-.13,y+.03,z-.04,z+.02);K.box('nero',x-.02,x+.02,y-.28,y-.13,z-.03,z+.01);cil(K,'ferro',(x-.13,y-.02,z-.01),(x-.05,y-.02,z-.01),.012,6)     # trapano
for r,y in enumerate((2.38,1.95,1.5)):[attr(K,i+r*3,-3.6+i*.36,y,D-.07) for i in range(21)]
[cil(K,'legnoc',(-3.55+i*.14,.95,D-.62),(-3.6+i*.16,2.3,D-.12),.014,6) for i in range(4)]
LFE=[(s*2.3,2.6,z) for s in(-1,1) for z in(1.6,3.6)]+[(0,2.6,3.1),(-1.5,2.6,6.6),(1.5,2.6,6.6)]
for x,_,z in LFE:K.box('ferro',x-.08,x+.08,C-.06,C,z-.55,z+.55);K.box('luce',x-.05,x+.05,C-.075,C-.06,z-.5,z+.5)
# ================= FACCIATE
def telaio(K,m,W,xs,H=2.4,z=.17):
    for x in xs:K.box(m,x-.07,x+.07,0,H,.07,z,size=.3)
K=PF_=Kit(TILE);W=4.2;H=3.1;K.box('perl',-W/2,W/2,0,H,0,.08,size=.5);fac(K,'vetp1','z+',.1,-W/2+.14,-.6,.8,2.3);fac(K,'vetp2','z+',.1,.6,W/2-.14,.8,2.3);fac(K,'portap','z+',.1,-.46,.46,.04,2.3);telaio(K,'vinol',W,(-W/2+.07,-.53,.53,W/2-.07))
for a0,a1 in((-W/2+.14,-.6),(.6,W/2-.14)):K.box('matton',a0,a1,0,.74,.07,.16,size=.4);K.box('marmoc',a0-.02,a1+.02,.74,.8,.07,.24);K.box('vinol',a0,a1,1.82,1.86,.09,.14)
K.box('vinol',-W/2-.04,W/2+.04,2.4,2.88,.06,.2,size=.4);fac(K,'scrittap','z+',.204,-W/2,W/2,2.42,2.86);tenda(K,'verdeb',W-.1,2.92,3.22,.8)
cil(K,'ferro',(W/2-.2,2.32,.1),(W/2-.2,2.32,.78),.012,5);yy=1.98   # insegna tonda a forma di pizza, sporgente
for s in(-1,1):
    xx=W/2-.2+s*.022;K.poly('scrittatonda',[(.45+.25*math.cos(t),yy+.25*math.sin(t)) for t in np.linspace(0,2*math.pi,25)[:-1]],fr=lambda u,v:(xx,v,u),uv=lambda u,v:((u-.2)/.5 if s<0 else 1-(u-.2)/.5,1-(v-yy+.25)/.5),to=(xx+s*9,yy,.45))
K.tube('ferro',[(W/2-.2,yy+.25*math.sin(t),.45+.25*math.cos(t)) for t in np.linspace(0,2*math.pi,25)],.026,6)
[K.box('legno',-1.52+s*.0-.27+q,-1.52-.27+q+.04,.0,.96,.42+.0,.46) for s in(0,) for q in(0,.5)];K.box('legno',-1.79,-1.25,.2,.98,.4,.43);fac(K,'lavp','z+',.432,-1.76,-1.28,.24,.95)
K=SF=Kit(TILE);W=4.4;H=3.15;K.box('pann',-W/2,W/2,0,H,0,.08,size=.6);fac(K,'quote1','z+',.12,-W/2+.12,-.62,.34,2.36);fac(K,'quote2','z+',.12,.62,W/2-.12,.34,2.36);fac(K,'portas','z+',.12,-.5,.5,.03,2.36);telaio(K,'nerom',W,(-W/2+.06,-.56,.56,W/2-.06),2.44,.2)
for a0,a1 in((-W/2+.12,-.62),(.62,W/2-.12)):K.box('nerom',a0,a1,0,.34,.07,.2,size=.4);K.box('ledv',a0,a1,.33,.35,.2,.21)
K.box('nerom',-W/2-.04,W/2+.04,2.44,3.1,.06,.3,size=.4);fac(K,'scrittas','z+',.304,-W/2,W/2,2.5,3.04);K.box('ledv',-W/2-.04,W/2+.04,2.42,2.44,.28,.31);K.box('ledv',-W/2-.04,W/2+.04,3.1,3.12,.28,.31);K.box('ferro',.36,.39,.9,1.5,.14,.19)
cil(K,'ferro',(-W/2+.15,2.2,.1),(-W/2+.15,2.2,.72),.012,5);[fac(K,'scrittaban',n,-W/2+.15+s*.03,.2,.7,1.62,2.16) for s,n in((1,'x+'),(-1,'x-'))];K.box('nerom',-W/2+.122,-W/2+.178,1.6,2.18,.19,.71)
K=CF=Kit(TILE);W=3.3;H=3.05;K.box('perl',-W/2,W/2,0,H,0,.08,size=.5);K.box('blus',-W/2,W/2,0,2.42,.06,.12,size=.6);fac(K,'sportello','z+',.125,-.95,.5,.95,2.2);fac(K,'cambi','z+',.125,.66,W/2-.1,.9,2.2)
for x in(-1.0,.55):K.box('acciaio',x-.05,x+.05,.9,2.26,.1,.2,size=.3)
K.box('acciaio',-1.05,.6,2.2,2.28,.1,.2,size=.3);K.box('marmoc',-1.1,.65,.88,.95,.1,.42);K.box('acciaio',-.42,-.02,.95,.97,.14,.4);[K.box('acciaio',x-.03,x+.03,.5,.88,.12,.3) for x in(-.9,.45)];K.box('blus',-W/2,W/2,0,.2,.12,.15,size=.4);K.box('giallo',-W/2,W/2,.7,.74,.12,.128)
K.box('giallo',-W/2-.04,W/2+.04,2.42,2.92,.06,.24);fac(K,'scrittac','z+',.245,-W/2,W/2,2.44,2.9);fac(K,'orario','z+',.125,-W/2+.08,-1.1,1.2,1.75)
cil(K,'ferro',(-W/2+.16,2.3,.1),(-W/2+.16,2.3,.66),.012,5);[fac(K,'scrittaeuro',n,-W/2+.16+s*.03,.18,.62,1.8,2.26) for s,n in((1,'x+'),(-1,'x-'))];K.box('giallo',-W/2+.132,-W/2+.188,1.78,2.28,.16,.64)
K=EF=Kit(TILE);W=4.4;H=3.1;K.box('perl',-W/2,W/2,0,H,0,.08,size=.5);fac(K,'vetf1','z+',.1,-W/2+.14,-.6,.8,2.3);fac(K,'vetf2','z+',.1,.6,W/2-.14,.8,2.3);fac(K,'portab','z+',.1,-.46,.46,.04,2.3);telaio(K,'verdel',W,(-W/2+.07,-.53,.53,W/2-.07))
for a0,a1 in((-W/2+.14,-.6),(.6,W/2-.14)):K.box('verdel',a0,a1,0,.74,.07,.15,size=.3);K.box('verdel',a0-.02,a1+.02,.74,.8,.07,.22,size=.3)
K.box('verdel',-W/2-.04,W/2+.04,2.4,2.9,.06,.2,size=.4);fac(K,'scrittaf','z+',.204,-W/2,W/2,2.42,2.88);K.box('ottone',-W/2-.05,W/2+.05,2.9,2.93,.06,.23)
K.lathe('acciaiot',-1.75,.42,[(.15,0),(.19,.42),(.2,.43),(.185,.42),(.145,.02),(0,.02)],16)   # secchio con le scope
for i,c in enumerate(('rosso','verdeb','giallo','blub')):
    a=i*1.6;x,z=-1.75+.07*math.cos(a),.42+.07*math.sin(a);X,Z=-1.75+.17*math.cos(a),.4+.13*math.sin(a);cil(K,'legnoc',(x,.05,z),(X,1.15,Z),.012,5);K.box(c,X-.14,X+.14,1.13,1.19,Z-.03,Z+.03);K.box('paglia',X-.135,X+.135,1.19,1.33,Z-.025,Z+.025)
for i in range(3):K.lathe('acciaiot',1.35,.42,[(.12,0+i*.05),(.17,.28+i*.05),(.175,.29+i*.05),(.16,.28+i*.05)],16)
for s in(-1,1):K.box('legnoc',1.82+s*.17-.02,1.82+s*.17+.02,0,1.95,.24,.28)
for i in range(6):K.box('legnoc',1.65,1.99,.25+i*.3,.29+i*.3,.24,.28)
for i in range(3):tanica(K,.85+i*.0,.0+i*.0,.4,.32) if i==0 else None
elica(K,(-1.15,.32,.32),.2,'ottone')
# ================= PLATEATICO: tavolino con quattro sedie, ombrellone, fioriera (solo tinte: un materiale)
PL={}
K=Kit(TILE);K.lathe('ferro',0,0,[(0,.0),(.24,0),(.24,.025),(.04,.05),(.03,.7),(0,.7)],14);K.lathe('bianco',0,0,[(0,.7),(.38,.7),(.385,.715),(.38,.735),(0,.735)],22);K.lathe('verdeb',.0,.0,[(.045,.735),(.05,.79),(.04,.79),(0,.76)],9);[K.lathe('foglia',.03*math.cos(a),.03*math.sin(a),[(0,.78),(.022,.8),(.02,.84),(0,.86)],6) for a in(0,2,4)];K.box('rosso',-.2,-.1,.735,.75,.05,.2)
for i in range(4):
    a=math.pi/4+i*math.pi/2;c,s=math.cos(a),math.sin(a)
    def sed(k,c=c,s=s):
        P=lambda x,y,z:(c*x-s*z,y,s*x+c*z);Q=lambda m,x0,x1,y0,y1,z0,z1:[k.quad(m,*[P(*p) for p in q],to=P(*t)) for q,t in(([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],((x0+x1)/2,99,(z0+z1)/2)),([(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],(-99,y0,z0)),([(x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0)],(99,y0,z0)),([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],(x0,y0,-99)),([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],(x0,y0,99)))]
        Q('paglia',.5,.9,.42,.455,-.2,.2);[Q('ferro',x-.012,x+.012,0,.42,z-.012,z+.012) for x in(.52,.88) for z in(-.18,.18)];[Q('ferro',.87,.894,.42,.88,z-.012,z+.012) for z in(-.18,.18)];[Q('paglia',.872,.892,y,y+.1,-.19,.19) for y in(.56,.72)];Q('ferro',.87,.896,.86,.885,-.192,.192)
    sed(K)
PL['tavolo']=K
K=Kit(TILE);K.box('ferro',-.28,.28,0,.07,-.28,.28);cil(K,'legnoc',(0,.05,0),(0,2.62,0),.026,8);n=8;R1=1.45
for i in range(n):
    a0,a1=(i-.5)*2*math.pi/n,(i+.5)*2*math.pi/n;p=lambda a,r,y:(r*math.cos(a),y,r*math.sin(a));am=(a0+a1)/2
    K.poly('telo',[(0,0),(1,0),(1,1)],fr=lambda u,v:(p(a0,R1,2.2) if (u,v)==(1,0) else p(a1,R1,2.2) if (u,v)==(1,1) else (0,2.66,0)),to=(math.cos(am)*4,9,math.sin(am)*4));K.poly('telo',[(0,0),(1,0),(1,1)],fr=lambda u,v:(p(a0,R1,2.195) if (u,v)==(1,0) else p(a1,R1,2.195) if (u,v)==(1,1) else (0,2.65,0)),to=(0,-9,0))
    [K.quad('telo',p(a0,R1,2.2),p(a1,R1,2.2),p(a1,R1+.01,2.05),p(a0,R1+.01,2.05),to=(math.cos(am)*q,2.1,math.sin(am)*q)) for q in(9,-.0001)];cil(K,'legnoc',(0,2.6,0),p(a0,R1-.03,2.18),.009,4)
PL['ombrellone']=K
K=Kit(TILE);K.box('legno_t',-.5,.5,0,.42,-.17,.17);K.box('ferro',-.52,.52,.4,.44,-.19,.19);K.box('terra',-.47,.47,.43,.45,-.14,.14)
for i in range(16):x=-.43+i*.057;z=.05*math.sin(i*2.3);h=.16+.07*math.sin(i*1.7);K.lathe('foglia',x,z,[(0,.44),(.06,.5),(.07,.5+h*.5),(.03,.48+h),(0,.5+h)],6);K.lathe(('rosso','bianco','rosa')[i%3],x+.02,z+.03,[(.0,.49+h),(.03,.5+h),(.02,.53+h),(0,.535+h)],6)
PL['fioriera']=K
# ================= immagini
def tx2():
    o=tx_cibo();q=np.random.RandomState(8);w_=tex.wood(512);w_=w_/w_.mean((0,1));L_=lambda c,k=.35:np.clip((1+(w_-1)*k)*np.array(c),0,255)
    im,d=I_(512,512,(176,164,148))
    for r in range(16):
        for k in range(-1,9):v=q.uniform(.86,1.12);d.rectangle((k*64+(r%2)*32+2,r*32+2,k*64+(r%2)*32+61,r*32+29),fill=tuple(int(c*v) for c in(172,86,58)))
    o['matton']=wp(im.filter(ImageFilter.GaussianBlur(.7)),82)
    im,d=I_(256,256,(150,54,36));[d.rectangle((x+1,y+1,x+14,y+14),fill=tuple(int(c*q.uniform(.8,1.15)) for c in((176,52,34),(206,96,44),(226,176,92),(152,40,32))[q.randint(4)])) for x in range(0,256,16) for y in range(0,256,16)];o['mos']=wp(im,82)
    im,d=I_(256,256,(214,204,184));[d.ellipse((x+12,y+12,x+20,y+20),fill=(96,88,78)) for x in range(0,256,32) for y in range(0,256,32)];o['forato']=wp(im,82)
    o['pann']=tex.webp(L_((38,46,62),.1),80);o['nerom']=tex.webp(L_((24,28,36),.1),80);o['blus']=tex.webp(L_((26,64,128),.08),80)
    im,d=I_(1024,276,(40,34,32));d.text((512,34),'LE NOSTRE PIZZE',font=FS(38),fill=(246,226,170),anchor='mm')
    for i,(a,b) in enumerate((('Margherita','pomodoro, mozzarella, basilico'),('Marinara','pomodoro, aglio, origano'),('Diavola','salame piccante'),('Prosciutto','cotto e mozzarella'),('Vegetariana','verdure e olive'),('Trancio','al taglio, da asporto'))):x=40+(i%2)*500;y=88+(i//2)*62;d.text((x,y),a,font=FS(27),fill=(250,244,226),anchor='lm');d.text((x,y+27),b,font=FN(0,16),fill=(206,190,164),anchor='lm')
    o['listino']=wp(im,88)
    im,d=I_(384,260,(250,176,120));[d.line((0,y,384,y),fill=(250-y//5,190-y//3,130+y//4)) for y in range(150)];d.polygon([(40,150),(150,58),(176,66),(196,56),(330,150)],fill=(110,92,128));d.rectangle((0,150,384,260),fill=(60,104,142));[d.line((q.randint(0,340),y,q.randint(40,384),y),fill=(230,170,130),width=2) for y in range(158,256,9)];d.ellipse((264,40,300,76),fill=(255,236,170));o['napoli']=wp(im)
    def vetp(seed):   # sala calda col forno acceso
        im,d=I_(300,300,(96,56,36));[d.line((0,y,300,y),fill=(168-y//4,104-y//5,60-y//8)) for y in range(300)];d.pieslice((70,70,250,270),180,360,fill=(150,70,46));d.rectangle((70,170,250,226),fill=(128,60,40));d.pieslice((124,128,196,212),180,360,fill=(30,16,12));d.rectangle((124,168,196,186),fill=(30,16,12));[d.polygon([(x-10,184),(x+10,184),(x+q.randint(-5,5),184-h)],fill=c) for x,h,c in((144,30,(255,130,30)),(160,44,(255,180,60)),(178,28,(255,130,30)),(160,24,(255,240,170)))];d.rectangle((0,226,300,236),fill=(226,216,196))
        for cx in(46,150,254):d.ellipse((cx-40,240,cx+40,268),fill=(222,166,96));d.ellipse((cx-33,243,cx+33,263),fill=(204,58,36));[d.ellipse((cx+u-6,250+v,cx+u+6,256+v),fill=(252,244,220)) for u,v in((-18,0),(2,3),(18,-2),(-4,-5))]
        [(d.line((x,0,x,46),fill=(40,30,26),width=2),d.polygon([(x-22,64),(x+22,64),(x+8,46),(x-8,46)],fill=(150,34,36)),d.ellipse((x-10,60,x+10,74),fill=(255,240,190))) for x in(70,230)]
        mk=Image.new('L',(300,300),0);ImageDraw.Draw(mk).polygon([(30,300),(150,0),(198,0),(78,300)],fill=28);im.paste(Image.new('RGB',(300,300),(255,255,255)),(0,0),mk);return wp(im,84)
    o['vetp1']=vetp(1);o['vetp2']=vetp(2)
    def porta(c,t,g=(150,104,62)):
        im,d=I_(180,400,c);d.rectangle((22,24,158,270),fill=g);[d.line((24,y,156,y),fill=tuple(max(0,v+16-y//6) for v in g)) for y in range(26,270)];d.rectangle((22,300,158,378),outline=tuple(int(v*.7) for v in c),width=5);d.rectangle((40,120,140,156),fill=(250,246,232));d.text((90,138),t,font=FN(1,17),fill=c,anchor='mm');d.ellipse((160,206,172,218),fill=(226,184,96));return wp(im)
    o['portap']=porta((112,28,34),'APERTO')
    im,d=I_(1024,107,(150,28,28));d.text((512,53),'P I Z Z E R I A',font=FS(66),fill=(255,240,210),anchor='mm')
    for s in(-1,1):x=512+s*400;d.ellipse((x-34,19,x+34,87),fill=(232,176,100));d.ellipse((x-27,26,x+27,80),fill=(214,60,38));[d.ellipse((x+u-7,53+v-7,x+u+7,53+v+7),fill=(255,248,228)) for u,v in((-12,-8),(10,-10),(0,12))];[d.line((x,53,x+33*math.cos(a),53+33*math.sin(a)),fill=(150,28,28),width=2) for a in np.linspace(0,2*math.pi,7)[:-1]]
    o['scrittap']=wp(im,90)
    im,d=I_(200,200,(232,176,100));d.ellipse((4,4,196,196),fill=(226,164,86));d.ellipse((20,20,180,180),fill=(214,60,38));[d.ellipse((x-15,y-13,x+15,y+13),fill=(255,248,228)) for x,y in((64,60),(136,56),(150,120),(58,132),(104,152))];[d.ellipse((x-12,y-6,x+12,y+6),fill=(54,128,56)) for x,y in((100,44),(44,96),(158,88))];d.rectangle((22,80,178,120),fill=(255,248,232));d.text((100,100),'PIZZA',font=FN(1,40),fill=(170,30,26),anchor='mm');o['scrittatonda']=wp(im,88)
    im,d=I_(180,266,(34,38,36));d.text((90,34),'FORNO',font=FS(34),fill=(250,236,200),anchor='mm');d.text((90,70),'A LEGNA',font=FS(26),fill=(250,236,200),anchor='mm');d.polygon([(40,112),(140,112),(90,210)],fill=(224,166,92));d.polygon([(50,122),(130,122),(90,198)],fill=(214,64,40));[d.ellipse((x-9,y-8,x+9,y+8),fill=(255,248,228)) for x,y in((74,136),(106,140),(90,166))];d.text((90,240),'anche da asporto',font=FN(0,16),fill=(210,220,200),anchor='mm');o['lavp']=wp(im,86)
    # scommesse: quote inventate, squadre inventate
    im,d=I_(1024,126,(14,18,28));d.text((512,63),'CENTRO SCOMMESSE',font=FI(74),fill=(255,214,40),anchor='mm');[d.polygon([(x,100),(x+22,26),(x+34,26),(x+12,100)],fill=(40,200,120)) for x in(20,48,946,974)];o['scrittas']=wp(im,90)
    def quote(k):
        im,d=I_(330,460,(12,18,30));d.rectangle((0,0,330,54),fill=(20,110,72));d.text((165,27),('CALCIO','REGATE')[k],font=FI(32),fill=(255,255,255),anchor='mm')
        P=(('Laguna - Terraferma','Castello - Cannaregio','Lido - Murano','Burano - Giudecca','Dorsoduro - San Polo'),('Regata Storica','Gondolini a due remi','Caorline','Pupparini','Vogalonga'))[k]
        for i,t in enumerate(P):
            y=70+i*58;d.rectangle((8,y,322,y+50),fill=(24,34,52) if i%2 else (30,42,64));d.text((16,y+14),t,font=FN(1,15),fill=(230,238,248),anchor='lm');[(d.rectangle((16+j*102,y+26,108+j*102,y+46),fill=(255,206,40)),d.text((62+j*102,y+36),'%.2f'%q.uniform(1.3,6.5),font=FN(1,15),fill=(20,20,20),anchor='mm')) for j in range(3)]
        d.rectangle((0,372,330,460),fill=(8,12,20));d.ellipse((20,386,80,446),fill=(235,60,50));d.ellipse((28,394,72,438),fill=(250,250,250));d.text((50,416),'18+',font=FN(1,20),fill=(200,30,30),anchor='mm');d.text((94,404),'Vietato ai minori',font=FN(1,19),fill=(240,240,240),anchor='lm');d.text((94,430),'Gioca responsabilmente',font=FN(0,15),fill=(190,200,214),anchor='lm');return wp(im,88)
    o['quote1']=quote(0);o['quote2']=quote(1);im,d=I_(200,460,(26,34,50));d.rectangle((14,14,186,446),fill=(40,66,92));[d.line((16,y,184,y),fill=(52+y//12,80+y//14,108+y//14)) for y in range(16,444)];d.polygon([(30,444),(110,16),(140,16),(60,444)],fill=(78,108,136));d.ellipse((66,150,134,218),fill=(240,240,240));d.text((100,184),'18+',font=FN(1,28),fill=(200,30,30),anchor='mm');d.rectangle((30,240,170,276),fill=(20,110,72));d.text((100,258),'APERTO',font=FN(1,24),fill=(255,255,255),anchor='mm');o['portas']=wp(im)
    im,d=I_(200,216,(14,18,28));d.rectangle((6,6,193,209),outline=(255,214,40),width=5);d.text((100,84),'1 X 2',font=FI(54),fill=(255,214,40),anchor='mm');d.text((100,150),'QUOTE',font=FN(1,30),fill=(40,210,130),anchor='mm');o['scrittaban']=wp(im)
    # cambio: valori d'esempio
    im,d=I_(1024,143,(250,206,40));d.text((512,54),'CAMBIO VALUTA',font=FN(1,70),fill=(18,48,110),anchor='mm');d.text((512,115),'CHANGE  ·  EXCHANGE  ·  WECHSEL',font=FN(1,30),fill=(18,48,110),anchor='mm');o['scrittac']=wp(im,90)
    im,d=I_(260,360,(10,20,40));d.text((130,24),'CAMBI · RATES',font=FN(1,22),fill=(255,214,60),anchor='mm')
    BAN={'USD':((190,40,50),(250,250,250),(40,60,120)),'GBP':((30,50,120),(250,250,250),(200,40,50)),'CHF':((210,40,40),(250,250,250),(210,40,40)),'JPY':((250,250,250),(200,40,50),(250,250,250)),'CAD':((210,40,40),(250,250,250),(210,40,40)),'AUD':((30,50,120),(30,50,120),(250,250,250)),'CNY':((210,40,40),(250,210,60),(210,40,40))}
    for i,(k,v) in enumerate((('USD','1,14'),('GBP','0,84'),('CHF','0,96'),('JPY','158,0'),('CAD','1,52'),('AUD','1,69'),('CNY','8,02'))):
        y=48+i*43;d.rectangle((6,y,254,y+37),fill=(20,34,62) if i%2 else (26,44,78));[d.rectangle((14+j*13,y+8,27+j*13,y+29),fill=BAN[k][j]) for j in range(3)];d.text((66,y+19),k,font=FN(1,22),fill=(240,244,250),anchor='lm');d.text((246,y+19),v,font=FN(1,24),fill=(90,240,130),anchor='rm')
    o['cambi']=wp(im,88)
    im,d=I_(436,376,(150,168,180));[d.line((0,y,436,y),fill=(196-y//4,206-y//4,210-y//5)) for y in range(376)];d.rectangle((0,300,436,376),fill=(120,96,72));d.rectangle((40,60,160,190),fill=(236,240,244));[d.text((100,86+j*26),t,font=FN(1,17),fill=(30,60,120),anchor='mm') for j,t in enumerate(('NO','COMMISSION','0%','MINIMUM'))];d.ellipse((236,110,296,176),fill=(218,172,140));d.pieslice((232,98,300,168),180,360,fill=(70,48,36));d.polygon([(196,300),(216,196),(316,196),(336,300)],fill=(34,60,110));d.polygon([(252,196),(280,196),(266,240)],fill=(250,250,250));d.polygon([(262,200),(270,200),(268,236),(264,236)],fill=(200,40,40));[d.rectangle((340+i*24,270-i%2*8,360+i*24,300),fill=c) for i,c in enumerate(((120,170,120),(220,180,110),(120,150,200)))];d.ellipse((206,312,240,346),outline=(240,244,246),width=5);d.line((0,232,436,232),fill=(226,234,238),width=3);mk=Image.new('L',(436,376),0);ImageDraw.Draw(mk).polygon([(60,376),(200,0),(270,0),(130,376)],fill=34);im.paste(Image.new('RGB',(436,376),(255,255,255)),(0,0),mk);o['sportello']=wp(im,86)
    im,d=I_(128,130,(250,250,244));d.text((64,26),'ORARIO',font=FN(1,19),fill=(18,48,110),anchor='mm');d.text((64,62),'9 - 20',font=FN(1,30),fill=(18,48,110),anchor='mm');d.text((64,100),'7 / 7',font=FN(1,24),fill=(200,40,40),anchor='mm');o['orario']=wp(im);im,d=I_(200,210,(18,48,110));[d.text((x,y),t,font=FN(1,76),fill=(250,206,40),anchor='mm') for x,y,t in((56,58,'€'),(144,58,'$'),(56,150,'£'),(144,150,'¥'))];o['scrittaeuro']=wp(im)
    # ferramenta
    im,d=I_(1024,107,(24,62,48));d.text((512,53),'F E R R A M E N T A',font=FS(60),fill=(246,218,140),anchor='mm');[(d.ellipse((x-26,27,x+26,79),fill=(246,218,140)),d.regular_polygon((x,53,16),6,fill=(24,62,48))) for x in(70,954)];o['scrittaf']=wp(im,90);im,d=I_(512,48,(24,62,48));d.text((256,24),'COLORI · UTENSILI · NAUTICA',font=FS(26),fill=(246,218,140),anchor='mm');o['insegnaf']=wp(im,88)
    im,d=I_(256,352,(128,88,54));[(d.rectangle((x*64+3,y*44+3,x*64+60,y*44+40),fill=tuple(int(c*q.uniform(.9,1.08)) for c in(168,120,76))),d.rectangle((x*64+16,y*44+8,x*64+47,y*44+20),fill=(246,240,222)),d.ellipse((x*64+27,y*44+24,x*64+37,y*44+34),fill=(214,170,90))) for x in range(4) for y in range(8)];o['cassv']=wp(im,84)
    def vetf(seed):
        q=np.random.RandomState(seed);im,d=I_(320,300,(120,110,90));[d.line((0,y,320,y),fill=(190-y//4,176-y//4,146-y//5)) for y in range(300)]
        for i in range(9):
            x=18+i*35;k=(i+seed)%4
            if k==0:d.rectangle((x-3,30,x+3,110),fill=(170,120,70));d.rectangle((x-15,22,x+12,38),fill=(70,74,80))
            elif k==1:d.polygon([(x-8,30),(x+8,30),(x+13,116),(x-13,106)],fill=(196,202,208));d.rectangle((x-12,14,x+12,32),fill=(236,130,40))
            elif k==2:d.line((x,34,x,112),fill=(150,156,162),width=6);d.ellipse((x-11,18,x+11,40),outline=(150,156,162),width=7)
            else:d.rectangle((x-6,20,x+6,56),fill=[(200,40,40),(40,90,170),(240,190,40)][q.randint(3)]);d.line((x,56,x,110),fill=(190,196,200),width=4)
        d.rectangle((0,140,320,148),fill=(110,76,48));d.rectangle((0,226,320,234),fill=(110,76,48))
        for y,h in((140,54),(226,60),(300,54)):
            x=8
            while x<296:b=int(q.randint(24,42));c=[(204,48,40),(40,96,170),(46,124,70),(240,190,50),(240,134,40),(232,232,226)][q.randint(6)];h1=h-q.randint(0,20);d.rectangle((x,y-h1,x+b,y-1),fill=c);d.rectangle((x+3,y-h1*.65,x+b-3,y-h1*.3),fill=(250,248,240));x+=b+5
        mk=Image.new('L',(320,300),0);ImageDraw.Draw(mk).polygon([(30,300),(160,0),(210,0),(80,300)],fill=30);im.paste(Image.new('RGB',(320,300),(255,255,255)),(0,0),mk);return wp(im,84)
    o['vetf1']=vetf(3);o['vetf2']=vetf(6);return o
if __name__=='__main__':
    RP=finish(PZ,.75);RF=finish(FI_,.75);RP['semi']=RP.pop('pav');RF['semi']=RF.pop('pav')
    FA={n:finish(k,2) for n,k in dict(pizzeria=PF_,ferramenta=EF,scommesse=SF,cambio=CF).items()};PF={n:finish(k,1) for n,k in PIZZE.items()};PB={n:finish(k,2) for n,k in PL.items()}
    if '--svelto' in sys.argv:
        for R_ in(RP,RF):
            for d in R_.values():d['E']=np.ones((len(d['V']),3))*.9
    else:emis(RP,ray_of([(RP,0)]),LPZ,True,72,.55);emis(RF,ray_of([(RF,0)]),LFE,True,72,.6)
    for R_ in PF.values():
        for d in R_.values():d['E']=np.ones((len(d['V']),3))*(.72+.5*np.clip(d['N'][:,1:2],-.3,1)+.12*np.clip(d['N'][:,:1],-1,1))
    T_=tx2();L=lambda *a:tuple((c/255)**2.2 for c in a)
    col=dict(muro=L(240,226,196),luce=(1,.93,.72),fuoco=L(255,128,30),ferro=L(78,80,84),paglia=L(206,168,100),bianco=L(246,244,238),verdeb=L(46,104,62),zerbino=L(66,56,48),marmoc=L(224,214,196),ottone=L(214,168,84),acciaiot=L(186,192,198),nero=L(30,30,34),vinor=L(116,20,34),vetroc=L(206,224,230),birra=L(236,176,58),cola=L(70,34,24),rosso=L(206,48,36),rossom=L(176,36,38),blub=L(44,84,140),foglia=L(66,126,60),
        pasta=L(226,172,98),crema=L(244,226,176),mozza=L(253,246,224),salame=L(170,44,38),oliva=L(40,40,34),prosc=L(236,150,140),cartone=L(196,154,104),impasto=L(244,232,204),giallo=L(244,196,44),arancf=L(236,124,36),ledv=L(60,240,150),telo=L(238,226,196),legno_t=L(122,82,50),terra=L(70,48,34),rosa=L(236,130,160))
    G=('strada','luce','schermo','fuoco');SOLO_T={'legnoc':L(186,140,92)}
    def scrivi(f,NP,un):
        lu=lambda m,d:(np.ones_like(d['E']) if m in G else np.clip(1-np.exp(-2.1*d['E']),.02,1)) if un else np.ones((len(d['V']),3))
        TT={} if f=='plateatico.glb' else T_;im=[k for k in TT if any(k in R_ for _,R_ in NP)];mats=[];ix={};nodi=[];ex=lambda:dict(doubleSided=True,**({'extensions':dict(KHR_materials_unlit={})} if un else {}))
        def mat(m):
            if m not in ix:ix[m]=len(mats);mats.append((m,im.index(m) if m in im else None,(1,1,1),ex()))
            return ix[m]
        for n,R_ in NP:
            p=[];V=[];N=[];Fa=[];Co=[];o=0
            for m,d in R_.items():
                if m in TT:p.append((mat(m),d['V'],None if un else d['N'],d['U'],(lu(m,d)*65535).astype(np.uint16),d['F']))
                else:
                    c=col.get(m) or SOLO_T.get(m)
                    if not c:raise SystemExit('manca il colore '+m)
                    V.append(d['V']);N.append(d['N']);Fa.append(d['F']+o);o+=len(d['V']);Co.append(lu(m,d)*np.array(c))
            if V:p.append((mat('tinte'),np.concatenate(V),None if un else np.concatenate(N),None,(np.clip(np.concatenate(Co),0,1)*65535).astype(np.uint16),np.concatenate(Fa)))
            nodi.append((n,p))
        glb(f,nodi,mats,[TT[k] for k in im]);print(f,round(os.path.getsize(f)/1e6,2),'MB',len(mats),'materiali',sum(len(d['F']) for _,R_ in NP for d in R_.values()),'triangoli')
    scrivi('pizzeria-dentro.glb',[('dentro',RP)],True);scrivi('ferramenta-dentro.glb',[('dentro',RF)],True);scrivi('pizze.glb',list(PF.items()),True)
    for n,R_ in FA.items():scrivi(n+'-fuori.glb',[('fuori',R_)],False)
    scrivi('plateatico.glb',list(PB.items()),False)
