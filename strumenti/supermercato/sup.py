# Supermercato «Super Bricola» (nome inventato, nessun marchio vero), uguale per tutti i punti: facciata e interno 14 x 12 m. Origine = centro della porta sul filo della facciata.
# FUORI: x lungo la facciata, z verso chi guarda. DENTRO: z verso il fondo, x a sinistra entrando. Misure uguali in `SUP` di gtvenice.js. Uso: python3 sup.py (scrive i due glb qui).
import sys,math,os,io,numpy as np
sys.path.insert(0,'../foscari')
from gk import *
import gk,tex
exec(open('../michelangelo/mich.py').read().split('# ============ luce ============')[1].split('def tx():')[0].replace('/(3.2 if inside else 5),0,1)**.7','/2.2,0,1)*.6+.4'))
import trimesh
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FN=lambda b,s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
FI=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf',s) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf') else FN(1,s)
R=np.random.RandomState(11);VE=(22,116,66);AR=(244,142,32)
TILE=dict(pav=2.4,mattonelle=1.2,legno=1.3,muro=2.)
# faccia piana vista da chi guarda: n = verso della faccia, c = quota sull'asse, a0-a1 = estensione, uv = riquadro (u0,v0,u1,v1)
def fac(K,m,n,c,a0,a1,y0,y1,uv=(0,0,1,1),tilt=0):
    l,r=(a1,a0) if n in('x+','z-') else (a0,a1);u0,v0,u1,v1=uv
    P=(lambda a,y,t:(c+t,y,a)) if n[0]=='x' else (lambda a,y,t:(a,y,c+t));s=-1 if n[1]=='-' else 1
    K.quad(m,P(l,y0,0),P(r,y0,0),P(r,y1,-s*tilt),P(l,y1,-s*tilt),uv=((u0,v1),(u1,v1),(u1,v0),(u0,v0)),to=P((a0+a1)/2,(y0+y1)/2+tilt*3,s*9))
# ---------------- prodotti: [nome, larghezza, altezza]; il disegno è nella tavola 8 x 8
PR=[('pasta_b',.13,.24),('pasta_r',.13,.24),('pasta_g',.13,.24),('riso',.12,.20),('passata',.085,.22),('pelati',.085,.12),('ceci',.085,.12),('lenticchie',.085,.12),
 ('olio',.085,.29),('aceto',.075,.26),('caffe',.11,.17),('te',.15,.10),('bisc_g',.19,.24),('bisc_r',.19,.24),('bisc_b',.19,.24),('cereali',.19,.29),
 ('marmell',.085,.12),('crema',.09,.13),('ciocc_r',.17,.09),('ciocc_b',.17,.09),('caram_r',.15,.21),('caram_g',.15,.21),('caram_v',.15,.21),('chips_r',.2,.27),
 ('chips_g',.2,.27),('cracker',.2,.15),('farina',.12,.2),('zucch',.12,.19),('sale',.1,.17),('acqua',.09,.31),('cola',.09,.31),('aranc',.09,.31),
 ('energy',.065,.17),('energy2',.065,.17),('succo_a',.08,.2),('succo_p',.08,.2),('latte',.09,.23),('yog_f',.08,.09),('yog_b',.08,.09),('burro',.13,.07),
 ('formag',.17,.11),('mozz',.14,.13),('uova',.24,.09),('deters_b',.16,.29),('deters_g',.16,.29),('carta',.24,.24),('sham_v',.075,.2),('sham_a',.075,.2),
 ('vino_r',.08,.31),('vino_b',.08,.31),('birra',.07,.23),('tonno',.12,.06),('sugo',.085,.15),('merend_g',.21,.16),('merend_r',.21,.16),('wafer',.19,.08),
 ('piselli',.18,.22),('spinaci',.18,.22),('pizza',.27,.27),('gelato',.17,.11),('the_v',.09,.27),('pane_c',.24,.13),('fette',.21,.13),('miele',.085,.13)]
IX={p[0]:i for i,p in enumerate(PR)};DM={p[0]:p[1:] for p in PR}
def cella(n):i=IX[n];e=.004;return(i%8/8+e,i//8/8+e,(i%8+1)/8-e,(i//8+1)/8-e)
BOT={'olio','aceto','acqua','cola','aranc','the_v','sham_v','sham_a','vino_r','vino_b','birra'};TON={'passata','pelati','ceci','lenticchie','marmell','crema','energy','energy2','yog_f','yog_b','sugo','miele'}
def tondo(K,q,n,c,a,w,y,h):
    """bottiglia o barattolo: mezzo giro a 4 facce, il disegno della tavola gli gira attorno"""
    s=1 if n[1]=='+' else -1;R_=w/2;m=a+R_;u0,v0,u1,v1=cella(q);sx=(1 if n in('x-','z+') else -1)
    prof=[(0,1,1),(.70,1,.30),(.86,.40,.13),(.92,.34,.11),(.925,.40,.085),(1,.40,.02)] if q in BOT else [(0,.97,1),(.03,1,.97),(.95,1,.05),(1,.94,.02)]
    def P(r,t,yy):
        l=math.sin(t)*R_*r*sx;d=c-s*(R_-math.cos(t)*R_*r);return (d,y+h*yy,m+l) if n[0]=='x' else (m+l,y+h*yy,d)
    A_=[-math.pi/2+math.pi*i/4 for i in range(5)]
    for (y0_,r0,w0),(y1_,r1,w1) in zip(prof,prof[1:]):
        for i in range(4):
            f=lambda k:u0+(u1-u0)*k/4;g=lambda k:v0+(v1-v0)*k
            K.quad('prod',P(r0,A_[i],y0_),P(r0,A_[i+1],y0_),P(r1,A_[i+1],y1_),P(r1,A_[i],y1_),uv=((f(i),g(w0)),(f(i+1),g(w0)),(f(i+1),g(w1)),(f(i),g(w1))),to=P(60,(A_[i]+A_[i+1])/2,(y0_+y1_)/2))
    r=prof[-1][1];t=(u0+(u1-u0)*.45,v0+(v1-v0)*.03);cc=P(0,0,1)
    K.quad('prod',P(r,A_[0],1),P(r,A_[2],1),P(r,A_[4],1),(cc[0]-(s*R_*r if n[0]=='x' else 0),cc[1],cc[2]-(s*R_*r if n[0]!='x' else 0)),uv=(t,t,t,t),to=(cc[0],99,cc[2]))
def fila(K,n,c,a0,a1,y,nomi,prof=.2,hmax=9,lampo=False):
    """una mensola di prodotti veri uno accanto all'altro (davanti e sopra), a gruppi della stessa marca"""
    s=1 if n[1]=='+' else -1;a=a0+.02;g=int(R.randint(len(nomi)))
    while a<a1-.05:
        q=nomi[g%len(nomi)];g+=1;w,h=DM[q];h=min(h,hmax);k=int(R.randint(3,6)) if w<.12 else int(R.randint(2,4))
        for i in range(k):
            if a+w>a1:break
            b=c-s*(R.uniform(0,.02)+(.09 if R.rand()<.05 else 0));
            if q in BOT or q in TON:tondo(K,q,n,b,a,w,y,h);a+=w+.004;continue
            fac(K,'prod',n,b,a,a+w,y,y+h,cella(q))
            u0,v0,u1,v1=cella(q)
            for e_ in([a] if i==0 else [])+([a+w] if i==k-1 or a+w*2+.006>a1 else []):   # fianchi ai capi del gruppo
                l_=(u0+(u1-u0)*.05,v0+(v1-v0)*.5);w_=99 if e_>a else -99
                if n[0]=='x':K.quad('prod',(b,y,e_),(b-s*prof,y,e_),(b-s*prof,y+h,e_),(b,y+h,e_),uv=(l_,)*4,to=(b,y,e_+w_))
                else:K.quad('prod',(e_,y,b),(e_,y,b-s*prof),(e_,y+h,b-s*prof),(e_,y+h,b),uv=(l_,)*4,to=(e_+w_,y,b))
            t=(u0+(u1-u0)*.45,v0+(v1-v0)*.5,u0+(u1-u0)*.55,v0+(v1-v0)*.56)
            if n[0]=='x':K.quad('prod',(b,y+h,a),(b,y+h,a+w),(b-s*prof,y+h,a+w),(b-s*prof,y+h,a),uv=((t[0],t[3]),(t[2],t[3]),(t[2],t[1]),(t[0],t[1])),to=(b,99,a))
            else:K.quad('prod',(a,y+h,b),(a+w,y+h,b),(a+w,y+h,b-s*prof),(a,y+h,b-s*prof),uv=((t[0],t[3]),(t[2],t[3]),(t[2],t[1]),(t[0],t[1])),to=(a,99,b))
            a+=w+.006
        a+=.012
def prezzi(K,n,c,a0,a1,y):
    s=1 if n[1]=='+' else -1;fac(K,'prezzi',n,c+s*.004,a0,a1,y-.045,y,(0,0,(a1-a0)/2.4,1))
# ---------------- fuori: 6,4 x 3,1 m
K=E=Kit(TILE);W=6.4;H=2.62
K.box('allum',-W/2,W/2,0,H,0,.06)
fac(K,'vetrina','z+',.10,-W/2+.12,-1.12,.5,2.36);fac(K,'vetrinb','z+',.10,1.12,W/2-.12,.5,2.36)
fac(K,'porta','z+',.08,-.98,.98,.03,2.36)
for x in(-W/2+.06,-1.06,1.06,W/2-.06):K.box('allum',x-.05,x+.05,0,2.44,.06,.17)
for x in(-.98,-.03,.93):K.box('allum',x,x+.05,.02,2.36,.08,.12)
K.box('allum',-W/2,W/2,2.36,2.46,.06,.18);K.box('pietra',-W/2,-1.06,0,.5,.06,.16);K.box('pietra',1.06,W/2,0,.5,.06,.16);K.box('scuro',-.9,.9,2.36,2.46,.18,.22)
K.box('verde',-W/2-.06,W/2+.06,2.5,3.16,.05,.24);fac(K,'scritta','z+',.246,-W/2,W/2,2.52,3.14);K.box('arancio',-W/2-.06,W/2+.06,2.44,2.5,.05,.28)
K.box('scuro',W/2-.03,W/2+.02,3.42,3.47,0,.34);K.box('scuro',W/2-.03,W/2+.02,4.05,4.1,0,.34);K.box('verde',W/2-.07,W/2+.06,3.32,4.2,.32,1.2)
for s in(-1,1):fac(K,'cesto','x+' if s>0 else 'x-',W/2-.005+s*.07,.35,1.17,3.35,4.17)
# ---------------- dentro
K=I=Kit(TILE);HW=7.;D=12.;C=3.1
K.poly('pav',[(-HW,0),(HW,0),(HW,D),(-HW,D)],fr=lambda u,v:(u,0,v),uv=lambda u,v:(u/2.4,v/2.4),cell=.75,size=.4,to=(0,99,3))
K.poly('soff',[(-HW,0),(HW,0),(HW,D),(-HW,D)],fr=lambda u,v:(u,C,v),uv=lambda u,v:(u/1.2,v/1.2),cell=.9,size=.6,to=(0,0,3))
def muro(a,b,y0=0,y1=C,m='muro'):
    n=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])/.6)+1);ys=np.linspace(y0,y1,max(2,int((y1-y0)/.5)+1));K.grid(m,[[(a[0]+(b[0]-a[0])*t,y,a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,n)] for y in ys],to=(0,1.4,6))
muro((-HW,0),(-HW,D));muro((HW,0),(HW,D));muro((-HW,D),(HW,D))
for a,b in((-HW,-5),(5,HW)):muro((a,0),(b,0))
muro((-5,0),(5,0),2.4,C);muro((-5,0),(-1.05,0),0,.5);muro((1.05,0),(5,0),0,.5)
for x0,x1 in((-5,-3),(-3,-1.05),(1.05,3),(3,5)):fac(K,'strada','z+',0,x0,x1,.5,2.4,((x0+5)/10,0,(x1+5)/10,1))
fac(K,'strada','z+',0,-1.05,1.05,.04,2.4,(.4,0,.6,1.15))
for x in(-5,-3,-1.06,1.0,2.96,4.94):K.box('allum',x,x+.07,0,2.44,-.02,.08)
K.box('allum',-5,5,2.38,2.48,-.02,.1);K.box('allum',-.03,.03,0,2.4,0,.05);K.box('zerbino',-1,1,0,.012,.12,1.5)
for a in((-HW,-HW+.02,0,D),(HW-.02,HW,0,D),(-HW,HW,D-.02,D)):K.box('verde',a[0],a[1],0,.12,a[2],a[3])
for a in((-HW,-HW+.015,0,D),(HW-.015,HW,0,D),(-HW,HW,D-.015,D)):K.box('verde',a[0],a[1],2.42,2.72,a[2],a[3])
# scaffalature doppie: x centro, z 5,6-9,8, alte 1,8
def gondola(x,sinistra,destra,testa):
    z0,z1=5.6,9.8;K.box('grigio',x-.03,x+.03,.1,1.8,z0,z1,size=.7);K.box('scuro',x-.42,x+.42,0,.12,z0,z1)
    for i,y in enumerate((.12,.50,.84,1.16,1.47)):
        e=.45 if i==0 else .38;K.box('bianco',x-e,x+e,y,y+.03,z0,z1,size=.7)
        for n,L in(('x-',sinistra),('x+',destra)):
            s=1 if n=='x+' else -1;prezzi(K,n,x+s*e,z0,z1,y+.03);fila(K,n,x+s*(e-.015),z0+.03,z1-.03,y+.03,L[i%len(L)],.2,.30)
    for z in(z0,z1):K.box('verde',x-.45,x+.45,0,1.86,z-.02,z+.02)
    K.box('verde',x-.05,x+.05,1.8,1.86,z0,z1)
    K.box('bianco',x-.45,x+.45,.1,.14,z0-.42,z0);K.box('scuro',x-.43,x+.43,0,.1,z0-.40,z0)
    for y in(.14,.52,.88,1.2):
        K.box('bianco',x-.45,x+.45,y-.02,y+.01,z0-.40,z0-.02);prezzi(K,'z-',z0-.40,x-.45,x+.45,y+.01);fila(K,'z-',z0-.385,x-.44,x+.44,y+.01,testa,.2,.30)
    fac(K,'offerta','z-',z0-.03,x-.45,x+.45,1.5,1.86)
DI=[['pasta_b','pasta_r','pasta_g'],['pasta_g','pasta_b','riso'],['passata','pelati','sugo','ceci'],['ceci','lenticchie','pelati','tonno'],['olio','aceto','passata']]
DT=[['farina','zucch','sale','riso'],['caffe','te','miele','marmell'],['fette','cracker','pane_c'],['tonno','lenticchie','ceci','sugo'],['olio','aceto','caffe']]
DO=[['bisc_g','bisc_r','bisc_b'],['cereali','bisc_r','merend_g'],['caram_r','caram_g','caram_v'],['ciocc_r','ciocc_b','wafer','crema'],['merend_g','merend_r','chips_r']]
SN=[['chips_r','chips_g','cracker'],['merend_r','merend_g'],['crema','marmell','miele'],['caram_v','caram_r','caram_g'],['ciocc_b','ciocc_r','wafer']]
CA=[['deters_b','deters_g'],['carta'],['sham_v','sham_a'],['deters_g','deters_b'],['sham_a','sham_v']]
BE=[['acqua'],['vino_r','vino_b'],['birra','the_v'],['vino_b','vino_r'],['cola','aranc']]
gondola(-2.2,DT,DI,['pasta_r','passata','pasta_b']);gondola(.3,DI[::-1],DO,['acqua','cola','aranc']);gondola(2.8,SN,CA,['caram_r','ciocc_r','caram_g','ciocc_b'])
# scaffale a parete a dritta: vini, birre, acqua
K.box('grigio',HW-.06,HW-.02,0,2.05,5,11.2)
for i,y in enumerate((.12,.54,.94,1.32,1.68)):K.box('bianco',HW-.5,HW-.03,y,y+.03,5,11.2,size=.8);prezzi(K,'x-',HW-.5,5,11.2,y+.03);fila(K,'x-',HW-.485,5.03,11.17,y+.03,BE[i],.3,.31)
for z in(4.98,8.1,11.2):K.box('verde',HW-.5,HW-.02,0,2.08,z-.02,z+.02)
# banco surgelati a pozzo
K.box('bianco',4.5,5.35,0,.86,6,9.3,size=.6);K.box('scuro',4.52,5.33,.80,.861,6.02,9.28);K.box('allum',4.47,5.38,.86,.92,5.97,6.05);K.box('allum',4.47,5.38,.86,.92,9.25,9.33);K.box('allum',4.47,4.55,.86,.92,6,9.3);K.box('allum',5.3,5.38,.86,.92,6,9.3);K.box('verde',4.49,5.36,.3,.42,5.99,9.31)
for i in range(11):
    for j in range(3):
        q=('pizza','piselli','spinaci','gelato')[(i//2+j)%4];u0,v0,u1,v1=cella(q);x=4.58+.25*j;z=6.1+.285*i;K.quad('prod',(x,.868+R.uniform(0,.03),z),(x+.23,.868,z),(x+.23,.872,z+.26),(x,.872,z+.26),uv=((u0,v0),(u1,v0),(u1,v1),(u0,v1)),to=(5,99,z))
# frigoriferi a parete in fondo, con le ante a vetro: a sinistra (x+) latticini e uova… bibite a destra
K.box('scuro',-3.25,6.45,0,.14,11.3,D);K.box('bianco',-3.25,6.45,2.12,2.4,11.28,D,size=.8);K.box('bianco',-3.3,-3.22,0,2.4,11.28,D);K.box('bianco',6.42,6.5,0,2.4,11.28,D);K.box('ghiaccio',-3.2,6.42,.14,2.12,D-.12,D-.1,size=.8)
FR=[(-3.2,-.8,[['latte'],['latte','burro','yog_b'],['formag','mozz'],['yog_f','yog_b'],['uova','formag']]),(-.8,1.6,[['uova'],['mozz','formag','burro'],['yog_b','yog_f'],['uova','burro'],['yog_f','yog_b']]),(1.6,4.,[['cola','aranc','acqua'],['succo_a','succo_p'],['energy','energy2'],['energy2','energy'],['birra']]),(4.,6.4,[['acqua','the_v'],['aranc','cola'],['succo_p','succo_a'],['birra','energy'],['energy','energy2']])]
for a,b,L in FR:
    for i,y in enumerate((.16,.55,.93,1.28,1.6,1.9)):
        if i==5:continue
        K.box('ghiaccio',a,b,y,y+.02,11.42,D-.12,size=.8);prezzi(K,'z-',11.42,a,b,y+.02);fila(K,'z-',11.44,a+.03,b-.03,y+.02,L[i],.3,.31)
    K.box('luce',a+.05,b-.05,2.085,2.115,11.4,11.46)
    for x in(a,(a+b)/2-.02,b-.04):K.box('allum',x,x+.04,.14,2.12,11.28,11.33)
    for x in(a+.06,(a+b)/2+.05):K.box('scuro',x,x+.02,.9,1.35,11.24,11.27)
fac(K,'cartelli','z-',11.275,1.6,6.4,2.14,2.38,(0,.75,1,.875));fac(K,'cartelli','z-',11.275,-3.2,1.6,2.14,2.38,(0,.875,1,1))
# ---------------- frutta e verdura: palline vere nelle cassette inclinate
ICO=trimesh.creation.icosphere(subdivisions=1);ICV=ICO.vertices;ICF=ICO.faces[ICO.face_normals[:,1]>-.35]
def palla(m,c,r,sq=(1,1,1),ry=0,rz=0):
    v=ICV*np.array(sq)*r*R.uniform(.92,1.06);cz,sz=math.cos(rz),math.sin(rz);v=np.c_[v[:,0]*cz-v[:,1]*sz,v[:,0]*sz+v[:,1]*cz,v[:,2]];cy,sy=math.cos(ry),math.sin(ry);v=np.c_[v[:,0]*cy+v[:,2]*sy,v[:,1],-v[:,0]*sy+v[:,2]*cy]+np.array(c)
    K.add(m,[tuple(q) for q in v],[tuple(int(k) for k in f) for f in ICF],crease=80)
FRU=dict(mele=('mela',.042,(1,.9,1)),meleg=('melag',.042,(1,.9,1)),arance=('arancia',.044,(1,1,1)),limoni=('limone',.034,(1.3,1,1)),pomod=('pomodoro',.038,(1,.85,1)),patate=('patata',.042,(1.3,.85,1)),melanz=('melanzana',.042,(2.,1,1)),zucch=('zucchina',.026,(3.2,1,1)),carote=('carota',.021,(3.6,1,1)),insal=('insalata',.085,(1,.75,1)),cavolo=('cavolo',.08,(1,.85,1)),banane=('banana',.022,(3.4,1,1)),peper=('peperone',.045,(1,1.1,1)),pere=('pera',.04,(1,1.25,1)),uva=('uva',.017,(1,1,1)))
def cassetta(x0,x1,z0,z1,y,q,verso):
    """cassetta di legno inclinata verso `verso` (asse x: +1/-1)"""
    m,r,sq=FRU[q];lx=x1-x0;pend=.28;yy=lambda x:y+(((x-x0) if verso<0 else (x1-x))/lx)*pend*lx
    for z in(z0,z1-.015):K.quad('legno',(x0,yy(x0)-.05,z),(x1,yy(x1)-.05,z),(x1,yy(x1)+.07,z),(x0,yy(x0)+.07,z),to=(0,1,z+(9 if z==z0 else -9) if 0 else z-9));K.quad('legno',(x0,yy(x0)-.05,z+.012),(x1,yy(x1)-.05,z+.012),(x1,yy(x1)+.07,z+.012),(x0,yy(x0)+.07,z+.012),to=(0,1,z+9))
    b=x1 if verso>0 else x0;K.box('legno',min(b,b-verso*.015),max(b,b-verso*.015),yy(b)-.06,yy(b)+.07,z0,z1);K.quad('scuro',(x0,yy(x0)-.02,z0),(x1,yy(x1)-.02,z0),(x1,yy(x1)-.02,z1),(x0,yy(x0)-.02,z1),to=((x0+x1)/2,99,z0))
    px=r*1.95*(1 if sq[0]<1.5 else 1);pz=r*1.95*(sq[0] if sq[0]>1.2 else 1)*(1.02);nx=max(1,int((lx-.03)/px));nz=max(1,int((z1-z0-.04)/pz))
    for i in range(nx):
        for j in range(nz):
            X=x0+.02+(i+.5)*(lx-.04)/nx+R.uniform(-.12,.12)*r;Z=z0+.03+(j+.5)*(z1-z0-.06)/nz+R.uniform(-.12,.12)*r;palla(m,(X,yy(X)+r*sq[1]*.75+R.uniform(0,.35)*r,Z),r,sq,ry=math.pi/2+R.uniform(-.25,.25) if sq[0]>1.2 else R.uniform(0,6))
    fac(K,'cartellini','x+' if verso>0 else 'x-',b+verso*.004,(z0+z1)/2-.07,(z0+z1)/2+.07,yy(b)-.05,yy(b)+.045,((IXF.index(q)%4)/4,(IXF.index(q)//4)/4,(IXF.index(q)%4+1)/4,(IXF.index(q)//4+1)/4))
IXF=list(FRU)
def banco(x0,x1,z0,z1,verso,alto,basso):
    K.box('legno',x0,x1,0,.5,z0,z1,size=.6);n=len(alto);dz=(z1-z0)/n;m=(x0+x1)/2
    for i in range(n):
        a,b=((x0,m),(m,x1)) if verso>0 else ((m,x1),(x0,m));cassetta(a[0]+.01,a[1]-.01,z0+dz*i+.01,z0+dz*(i+1)-.01,.80,alto[i],verso);cassetta(b[0]+.01,b[1]-.01,z0+dz*i+.01,z0+dz*(i+1)-.01,.56,basso[i],verso)
banco(-6.98,-5.95,1.2,4.4,1,['insal','cavolo','zucch','melanz','peper','pomod'],['carote','patate','zucch','insal','pomod','peper'])
banco(-4.4,-3.8,1.8,4.2,-1,['mele','arance','pere','banane'],['meleg','limoni','uva','banane']);banco(-3.8,-3.2,1.8,4.2,1,['arance','mele','limoni','pere'],['banane','uva','meleg','arance'])
fac(K,'specchio','x+',-HW+.03,1.2,4.4,1.25,1.95,(0,0,1,1))
# pane
K.box('legno',-6.98,-6.2,0,.55,4.7,6.7,size=.6)
for i,y in enumerate((.6,1.02,1.42)):
    K.box('legno',-6.98,-6.2-.1*i,y-.03,y,4.7,6.7,size=.5);K.box('legno',-6.21-.1*i,-6.19-.1*i,y-.03,y+.07,4.7,6.7,size=.5)
    for j in range(9 if i!=1 else 14):
        z=4.8+(1.82/(8 if i!=1 else 13))*j
        for k in range(2):palla(('pane1','pane2')[(j+k)%2],(-6.42-.26*k-.08*i,y+.05,z),.062 if i==1 else .085,(2.1,.8,.8) if i==0 else (1,.75,1) if i==1 else (1.5,.75,1.05),R.uniform(-.2,.2))
for z in(4.68,6.7):K.box('legno',-6.99,-6.3,0,1.75,z-.02,z+.02,size=.5)
# banco carne e pesce, dietro le piastrelle
K.box('bianco',-5.6,-4.6,0,.86,7.2,11,size=.6);K.box('verde',-4.6,-4.585,.12,.3,7.2,11);K.box('allum',-4.63,-4.57,.84,.9,7.2,11);K.box('scuro',-5.58,-4.6,0,.08,7.2,11.01)
K.quad('ghiaccio',(-5.5,.9,7.25),(-4.63,.87,7.25),(-4.63,.87,10.95),(-5.5,.9,10.95),to=(-5,99,9))
fac0=lambda m,z0,z1:K.quad(m,(-4.66,.885,z1),(-4.66,.885,z0),(-5.46,.99,z0),(-5.46,.99,z1),uv=((0,1),(1,1),(1,0),(0,0)),to=(-4,99,z0))
fac0('carne',7.3,9.4);fac0('pesce',9.5,10.9);K.box('allum',-4.64,-4.6,.9,1.26,7.2,7.24);K.box('allum',-4.64,-4.6,.9,1.26,10.96,11);K.box('allum',-4.64,-4.6,1.24,1.27,7.2,11);K.box('ghiaccio',-5.62,-4.6,1.27,1.29,7.2,11,size=.6);K.box('allum',-5.0,-4.96,.9,1.27,9.43,9.47)
muro((-HW+.02,6.9),(-HW+.02,11.98),0,2.4,'mattonelle');muro((-HW,11.97),(-3.3,11.97),0,2.4,'mattonelle');K.box('muro',-7,-5.2,0,2.4,6.86,6.94,size=.6)
K.box('allum',-6.95,-6.5,.84,.9,7.4,10.8);K.box('bianco',-6.95,-6.5,0,.84,7.4,10.8,size=.6);K.box('legno',-6.9,-6.55,.9,.95,8.4,9.1);K.box('scuro',-5.4,-5.15,1.29,1.5,8.3,8.6)
for i in range(5):palla('salame',(-6.8,1.75,7.7+.16*i),.04,(1,3.4,1));K.box('scuro',-6.81,-6.79,1.86,2.0,7.695+.16*i,7.705+.16*i)
K.box('allum',-6.82,-6.78,2.0,2.03,7.5,9.6);palla('prosc',(-6.8,1.68,8.85),.13,(.8,2.1,.95));palla('prosc',(-6.8,1.68,9.25),.13,(.8,2.1,.95))
# casse: x 2-2,7 e 4,3-5, z 1,9-4,2
for x in(2.,4.3):
    K.box('bianco',x,x+.7,0,.84,1.9,4.2,size=.5);K.box('verde',x-.006,x+.706,.5,.62,1.895,4.205);K.box('allum',x-.03,x+.73,.84,.9,1.88,4.22);K.box('gomma',x+.08,x+.62,.9,.912,2.95,4.15);K.box('allum',x+.1,x+.6,.9,.93,1.95,2.5)
    K.box('scuro',x+.18,x+.52,.9,.98,2.58,2.88);K.box('scuro',x+.42,x+.46,.9,1.32,2.7,2.74);K.box('scuro',x+.40,x+.44,1.18,1.46,2.52,2.92);fac(K,'schermo','x+',x+.445,2.54,2.9,1.2,1.44);fac(K,'schermo','x-',x+.395,2.54,2.9,1.2,1.44)
    K.box('scuro',x+.33,x+.37,.9,2.25,1.9,1.94);K.box('verde',x+.12,x+.58,2.1,2.5,1.88,1.96);fac(K,'casse','z+',1.965,x+.12,x+.58,2.1,2.5,(0 if x<3 else .5,0,.5 if x<3 else 1,1));fac(K,'casse','z-',1.875,x+.12,x+.58,2.1,2.5,(0 if x<3 else .5,0,.5 if x<3 else 1,1))
    K.box('scuro',x+.05,x+.65,0,.1,4.22,4.5)
    for i,y in enumerate((.12,.42,.72,.98)):K.box('bianco',x+.05,x+.65,y-.02,y,4.22,4.5);prezzi(K,'z+',4.5,x+.05,x+.65,y);fila(K,'z+',4.485,x+.06,x+.64,y,[['ciocc_r','ciocc_b'],['caram_r','caram_g','caram_v'],['ciocc_b','wafer'],['caram_v','caram_r']][i],.2,.2)
K.box('scuro',3.2,3.55,.0,.5,2.6,2.95);K.box('verde',3.16,3.59,.5,.56,2.56,2.99)
# cestini impilati e carrellino
for i in range(9):y=.02+.055*i;K.box('verde' if i%2 else 'arancio',-1.95-.003*i,-1.5+.003*i,y,y+.045,.5,.84)
K.box('scuro',-1.9,-1.55,.47,.52,.6,.74)
# lampade e cartelli appesi
LU=[(x,z) for x in(-5,-1.7,1.7,5) for z in(1.5,4.2,6.9,9.4)]
for x,z in LU:K.box('soffb',x-.75,x+.75,C-.06,C-.01,z-.11,z+.11);K.box('luce',x-.7,x+.7,C-.066,C-.06,z-.08,z+.08)
def cart(i,x,z,w=1.9):
    h=.34;K.box('scuro',x-w/2+.2,x-w/2+.215,2.62,C,z-.005,z+.005);K.box('scuro',x+w/2-.215,x+w/2-.2,2.62,C,z-.005,z+.005);K.box('verde',x-w/2-.02,x+w/2+.02,2.26,2.64,z-.015,z+.015)
    for n,s in(('z-',-1),('z+',1)):fac(K,'cartelli',n,z+s*.018,x-w/2,x+w/2,2.28,2.62,(0,i/8,.5,(i+1)/8))
def cart2(i,x,z,w=1.9):
    for q in(-1,1):K.box('scuro',x+q*(w/2-.2)-.007,x+q*(w/2-.2)+.007,2.62,C,z-.005,z+.005)
    K.box('verde',x-w/2-.02,x+w/2+.02,2.26,2.64,z-.015,z+.015)
    for n,s in(('z-',-1),('z+',1)):fac(K,'cartelli',n,z+s*.018,x-w/2,x+w/2,2.28,2.62,(.5,i/8,1,(i+1)/8))
cart(0,-4.6,1.7);cart(1,-5.6,5.);cart(2,-4.6,7.3,2.1);cart2(0,-.95,5.5);cart2(1,1.55,5.5);cart2(2,4.,5.5);cart2(3,3.5,4.6,1.6)
# ---------------- immagini
def I_(w,h,bg):im=Image.new('RGB',(w,h),bg);return im,ImageDraw.Draw(im)
def wp(im,q=86):return tex.webp(np.asarray(im,np.float32),q)
def fit(d,t,xy,w,s,col,f=FN,an='mm'):
    while s>6 and d.textlength(t,font=f(1,s) if f is FN else f(s))>w:s-=1
    d.text(xy,t,font=f(1,s) if f is FN else f(s),fill=col,anchor=an)
def tavola():
    S=2;c=128*S;T,_=I_(1024*S,1024*S,(40,42,44));SC=(44,46,48)
    def sacchetto(d,col,t,sub,ill):
        d.rectangle((6*S,4*S,122*S,124*S),fill=col);l=tuple(min(255,int(v*1.25+18)) for v in col);d.rectangle((6*S,4*S,22*S,124*S),fill=l);d.rectangle((6*S,4*S,122*S,12*S),fill=tuple(int(v*.8) for v in col));d.rectangle((12*S,22*S,116*S,52*S),fill=(250,248,240));fit(d,t,(64*S,37*S),98*S,24*S,col if sum(col)<520 else (60,40,20));ill(d);fit(d,sub,(64*S,115*S),100*S,11*S,(255,255,255) if sum(col)<520 else (50,40,30))
    def scatola(d,col,t,sub,ill):
        d.rectangle((3*S,3*S,125*S,125*S),fill=col);d.polygon([(3*S,60*S),(125*S,40*S),(125*S,125*S),(3*S,125*S)],fill=tuple(min(255,int(v*1.18+22)) for v in col));fit(d,t,(64*S,26*S),112*S,26*S,(255,255,255) if sum(col)<560 else (40,60,120));ill(d);fit(d,sub,(64*S,117*S),110*S,10*S,(40,30,20))
    def bott(d,liq,et,t,tappo,collo=26,vet=None):
        w=54*S;x=64*S;sp=38*S
        d.rectangle((0,0,128*S,128*S),fill=liq);d.rectangle((0,0,128*S,13*S),fill=tappo);w=64*S;d.rectangle((x-w+22*S,14*S,x-w+30*S,126*S),fill=tuple(min(255,int(v*1.2+34)) for v in liq));d.rectangle((x-w,58*S,x+w,102*S),fill=et);fit(d,t,(x,80*S),80*S,24*S,(255,255,255) if sum(et)<470 else (30,40,60))
    def barat(d,con,et,t,cop):
        d.rectangle((0,0,128*S,128*S),fill=con);d.rectangle((0,0,128*S,18*S),fill=cop);d.rectangle((20*S,19*S,30*S,126*S),fill=tuple(min(255,int(v*1.2+30)) for v in con));d.rectangle((0,46*S,128*S,100*S),fill=et);fit(d,t,(64*S,73*S),80*S,22*S,(255,255,255) if sum(et)<470 else (90,30,20))
    def latta(d,col,t,sub,ill=lambda d:0):
        d.rectangle((0,0,128*S,128*S),fill=col)
        for i in range(24):k=abs(i-8)/16;d.rectangle((int((6+i*4.83)*S),4*S,int((6+(i+1)*4.83)*S),124*S),fill=tuple(int(v*(1.16-.42*k)) if v*(1.16-.42*k)<255 else 255 for v in col))
        d.rectangle((0,0,128*S,8*S),fill=(196,200,204));d.rectangle((0,120*S,128*S,128*S),fill=(170,174,178));ill(d);fit(d,t,(64*S,36*S),84*S,24*S,(255,255,255));fit(d,sub,(64*S,108*S),104*S,13*S,(255,250,230))
    def tond(n,col,y0=60,y1=104,r=9):
        q=np.random.RandomState(n)
        def f(d):
            for i in range(n):x=q.uniform(18,110);y=q.uniform(y0,y1);d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=tuple(int(v*q.uniform(.82,1.12)) if v*1.12<255 else v for v in col),outline=tuple(int(v*.7) for v in col))
        return f
    def penne(d):
        q=np.random.RandomState(4)
        for i in range(26):x=q.uniform(18,100);y=q.uniform(60,100);a=q.uniform(-.7,.7);dx,dy=math.cos(a)*13,math.sin(a)*13;d.line(((x-dx/2)*S,(y-dy/2)*S,(x+dx)*S,(y+dy)*S),fill=(238,198,112),width=5*S)
    def spag(d):[d.line(((18+i*3)*S,58*S,(16+i*3.1)*S,106*S),fill=(236,196,108) if i%2 else (214,170,84),width=2*S) for i in range(31)]
    def barre(col):
        def f(d):[d.rounded_rectangle(((20+i*24)*S,64*S,(40+i*24)*S,102*S),4*S,fill=col,outline=tuple(int(v*.7) for v in col)) for i in range(4)]
        return f
    nul=lambda d:0;ci=(96,52,30);o={}
    o['pasta_b']=lambda d:sacchetto(d,(24,64,150),'PENNE','500 g',penne);o['pasta_r']=lambda d:sacchetto(d,(190,34,40),'SPAGHETTI','500 g',spag);o['pasta_g']=lambda d:sacchetto(d,(24,120,70),'FUSILLI','INTEGRALI 500 g',tond(26,(170,116,62),60,102,6))
    o['riso']=lambda d:sacchetto(d,(232,214,150),'RISO','VIALONE NANO 1 kg',tond(60,(250,248,236),60,104,4));o['passata']=lambda d:barat(d,(188,30,20),(250,246,236),'PASSATA',(210,40,34));o['pelati']=lambda d:latta(d,(196,34,28),'PELATI','400 g',tond(5,(226,60,36),62,86,13));o['ceci']=lambda d:latta(d,(206,150,50),'CECI','400 g',tond(20,(236,204,140),62,88,7));o['lenticchie']=lambda d:latta(d,(46,110,62),'LENTICCHIE','400 g',tond(34,(134,96,50),62,88,5))
    o['olio']=lambda d:bott(d,(116,120,34),(246,240,214),'OLIO',(30,70,40));o['aceto']=lambda d:bott(d,(70,22,20),(226,206,160),'ACETO',(20,20,20));o['caffe']=lambda d:sacchetto(d,(70,36,24),'CAFFÈ','MACINATO 250 g',tond(26,(110,62,34),60,102,7));o['te']=lambda d:scatola(d,(40,126,84),'TÈ VERDE','25 bustine',tond(8,(150,196,90),62,100,9))
    o['bisc_g']=lambda d:sacchetto(d,(240,176,40),'FROLLINI','700 g',tond(9,(222,160,84),62,98,15));o['bisc_r']=lambda d:sacchetto(d,(180,40,46),'CACAO','BISCOTTI 700 g',tond(9,(108,62,36),62,98,15));o['bisc_b']=lambda d:sacchetto(d,(50,110,180),'AVENA','BISCOTTI 700 g',tond(9,(196,146,90),62,98,15));o['cereali']=lambda d:scatola(d,(244,190,40),'FIOCCHI','cereali 500 g',tond(34,(226,150,50),62,106,8))
    o['marmell']=lambda d:barat(d,(150,24,50),(250,244,226),'FRAGOLE',(230,230,226));o['crema']=lambda d:barat(d,(84,44,24),(250,240,220),'NOCCIOLE',(246,246,240));o['ciocc_r']=lambda d:scatola(d,(170,30,40),'FONDENTE','cioccolato 100 g',barre(ci));o['ciocc_b']=lambda d:scatola(d,(60,100,180),'AL LATTE','cioccolato 100 g',barre((140,86,50)))
    def cara(cs):
        def f(d):
            q=np.random.RandomState(7)
            for i in range(15):x=18+(i%5)*23+q.uniform(-3,3);y=66+(i//5)*16;k=cs[i%len(cs)];d.polygon([((x-10)*S,(y-5)*S),((x-10)*S,(y+5)*S),(x*S,y*S)],fill=k);d.polygon([((x+10)*S,(y-5)*S),((x+10)*S,(y+5)*S),(x*S,y*S)],fill=k);d.ellipse(((x-6)*S,(y-6)*S,(x+6)*S,(y+6)*S),fill=k,outline=(255,255,255))
        return f
    o['caram_r']=lambda d:sacchetto(d,(222,50,90),'CARAMELLE','ALLA FRUTTA',cara([(250,210,40),(80,190,90),(250,130,40)]));o['caram_g']=lambda d:sacchetto(d,(70,160,70),'GOMMOSE','200 g',cara([(230,50,60),(250,200,40),(250,130,170)]));o['caram_v']=lambda d:sacchetto(d,(110,60,160),'LIQUIRIZIA','200 g',cara([(40,30,30),(230,90,150),(250,240,240)]))
    o['chips_r']=lambda d:sacchetto(d,(206,44,40),'PATATINE','CLASSICHE',tond(10,(244,206,96),62,100,14));o['chips_g']=lambda d:sacchetto(d,(60,140,80),'PATATINE','ROSMARINO',tond(10,(240,204,100),62,100,14));o['cracker']=lambda d:scatola(d,(230,120,40),'CRACKERS','non salati',lambda d:[d.rectangle(((14+i*26)*S,60*S,(36+i*26)*S,104*S),fill=(238,206,146),outline=(190,140,70)) for i in range(4)])
    o['farina']=lambda d:sacchetto(d,(236,232,222),'FARINA','TIPO 0 · 1 kg',lambda d:d.ellipse((34*S,58*S,94*S,104*S),fill=(222,190,120)));o['zucch']=lambda d:sacchetto(d,(80,140,200),'ZUCCHERO','1 kg',tond(30,(252,252,252),62,102,6));o['sale']=lambda d:scatola(d,(40,80,150),'SALE','FINO 1 kg',nul)
    o['acqua']=lambda d:bott(d,(176,216,232),(40,120,190),'ACQUA',(40,110,190));o['cola']=lambda d:bott(d,(48,20,14),(196,28,32),'COLA',(200,30,34));o['aranc']=lambda d:bott(d,(246,140,30),(250,240,210),'ARANCIATA',(230,100,20));o['the_v']=lambda d:bott(d,(196,150,60),(60,140,80),'TÈ',(60,140,80))
    ful=lambda k:lambda d:d.polygon([(72*S,50*S),(42*S,84*S),(62*S,84*S),(52*S,104*S),(88*S,70*S),(66*S,70*S)],fill=k)
    o['energy']=lambda d:latta(d,(20,34,70),'SBRINA','ENERGY',ful((90,230,120)));o['energy2']=lambda d:latta(d,(150,156,164),'SBRINA','ZERO',ful((230,60,50)));o['succo_a']=lambda d:scatola(d,(246,150,40),'ARANCIA','succo 100%',tond(4,(250,160,40),64,98,17));o['succo_p']=lambda d:scatola(d,(236,130,110),'PESCA','succo e polpa',tond(4,(250,176,110),64,98,17));o['latte']=lambda d:scatola(d,(50,120,200),'LATTE','fresco intero 1 l',lambda d:d.ellipse((40*S,56*S,88*S,106*S),fill=(255,255,255)))
    o['yog_f']=lambda d:barat(d,(246,220,226),(222,60,96),'FRAGOLA',(236,236,236));o['yog_b']=lambda d:barat(d,(246,246,242),(60,130,200),'BIANCO',(236,236,236));o['burro']=lambda d:scatola(d,(244,214,90),'BURRO','250 g',nul);o['formag']=lambda d:scatola(d,(214,150,50),'MONTASIO','stagionato',lambda d:d.polygon([(24*S,104*S),(104*S,104*S),(104*S,66*S)],fill=(248,220,130)));o['mozz']=lambda d:sacchetto(d,(80,160,210),'MOZZARELLA','125 g',tond(2,(252,252,248),70,94,20));o['uova']=lambda d:scatola(d,(150,170,120),'UOVA','6 fresche',lambda d:[d.ellipse(((8+i*19)*S,58*S,(25+i*19)*S,104*S),fill=(232,190,150),outline=(180,130,90)) for i in range(6)])
    o['deters_b']=lambda d:barat(d,(40,90,180),(250,250,250),'LAVATRICE',(230,120,40));o['deters_g']=lambda d:barat(d,(60,160,90),(250,250,220),'PIATTI',(250,250,250));o['carta']=lambda d:(d.rectangle((3*S,3*S,125*S,125*S),fill=(196,220,236)),[d.ellipse(((8+(i%2)*58)*S,(8+(i//2)*58)*S,(60+(i%2)*58)*S,(60+(i//2)*58)*S),fill=(250,250,250),outline=(180,190,200)) for i in range(4)],fit(d,'CARTA',(64*S,64*S),100*S,28*S,(40,90,170)))
    o['sham_v']=lambda d:bott(d,(130,80,170),(240,230,246),'SHAMPOO',(240,240,240));o['sham_a']=lambda d:bott(d,(60,170,180),(240,250,250),'BAGNO',(240,240,240));o['vino_r']=lambda d:bott(d,(38,20,26),(240,232,210),'ROSSO',(130,20,36));o['vino_b']=lambda d:bott(d,(120,140,70),(246,242,226),'BIANCO',(210,180,90));o['birra']=lambda d:bott(d,(110,58,20),(236,190,60),'BIRRA',(200,170,60));o['tonno']=lambda d:scatola(d,(30,120,170),'TONNO','all’olio 3 x 80 g',nul);o['sugo']=lambda d:barat(d,(176,40,24),(250,240,220),'RAGÙ',(60,110,60))
    o['merend_g']=lambda d:scatola(d,(250,200,60),'MERENDINE','6 pezzi',lambda d:[d.rounded_rectangle(((16+i*34)*S,64*S,(44+i*34)*S,100*S),8*S,fill=(214,150,76)) for i in range(3)]);o['merend_r']=lambda d:scatola(d,(210,70,70),'CROSTATINE','6 pezzi',tond(3,(196,60,40),74,92,15));o['wafer']=lambda d:scatola(d,(120,70,40),'WAFER','nocciola',nul);o['piselli']=lambda d:sacchetto(d,(40,120,70),'PISELLI','SURGELATI',tond(30,(110,190,70),60,102,7));o['spinaci']=lambda d:sacchetto(d,(30,96,56),'SPINACI','SURGELATI',tond(14,(50,130,60),60,102,11));o['pizza']=lambda d:scatola(d,(190,50,40),'PIZZA','margherita',lambda d:(d.ellipse((30*S,44*S,98*S,112*S),fill=(226,150,70)),d.ellipse((36*S,50*S,92*S,106*S),fill=(206,60,36)),tond(5,(250,244,220),62,94,7)(d)));o['gelato']=lambda d:scatola(d,(230,150,180),'GELATO','fragola e panna',tond(3,(250,220,230),68,96,15))
    o['pane_c']=lambda d:sacchetto(d,(200,130,60),'PANCARRÉ','400 g',barre((236,200,140)));o['fette']=lambda d:scatola(d,(230,170,90),'FETTE','biscottate',barre((214,150,80)));o['miele']=lambda d:barat(d,(224,150,30),(250,240,210),'MIELE',(200,160,60))
    for p in PR:
        im,d=I_(c,c,SC);o[p[0]](d);i=IX[p[0]];T.paste(im,((i%8)*c,(i//8)*c))
    return T.resize((1024,1024),Image.LANCZOS)
def tx():
    o={};rr=np.random.RandomState(5);o['prod']=wp(tavola(),88)
    im,d=I_(1024,128,VE);d.text((40,64),'SUPER',font=FI(74),fill=(255,255,255),anchor='lm');x=40+d.textlength('SUPER',font=FI(74))+22;d.text((x,64),'BRICOLA',font=FI(74),fill=(255,196,60),anchor='lm');d.text((1000,46),'SUPERMERCATO',font=FN(1,24),fill=(255,255,255),anchor='rm');d.text((1000,84),'aperto tutti i giorni',font=FN(0,19),fill=(226,244,232),anchor='rm');o['scritta']=wp(im,92)
    def cesto(d,x,y,s,c):
        d.line((x-.3*s,y,x-.08*s,y-.36*s),fill=c,width=int(.07*s));d.line((x+.3*s,y,x+.08*s,y-.36*s),fill=c,width=int(.07*s));d.rectangle((x-.44*s,y-.04*s,x+.44*s,y+.08*s),fill=c);d.polygon([(x-.38*s,y+.12*s),(x+.38*s,y+.12*s),(x+.28*s,y+.44*s),(x-.28*s,y+.44*s)],fill=c)
    im,d=I_(256,256,VE);d.rectangle((8,8,248,248),outline=(255,255,255),width=6);cesto(d,128,118,150,(255,255,255));d.text((128,222),'BRICOLA',font=FN(1,30),fill=(255,196,60),anchor='mm');o['cesto']=wp(im,90)
    TV=tavola()
    def vet(seed,t,sub):
        r=np.random.RandomState(seed);im,d=I_(512,464,(214,214,204))
        for y in range(464):k=y/464;d.line((0,y,512,y),fill=(int(236-70*k),int(236-74*k),int(222-80*k)))
        for x in range(0,512,128):d.rectangle((x+18,16,x+110,26),fill=(255,255,250))
        for j,y in enumerate((130,206,282,358,434)):
            d.rectangle((0,y,512,y+6),fill=(248,248,244));x=0
            while x<512:
                q=int(r.randint(56));w=int(r.randint(26,40));h=int(r.randint(44,64));s=TV.crop((q%8*128+4,q//8*128+3,q%8*128+124,q//8*128+125)).resize((w,h),Image.LANCZOS)
                for k in range(int(r.randint(2,4))):im.paste(s,(x,y-h));x+=w+2
        im=im.filter(ImageFilter.GaussianBlur(1.6));d=ImageDraw.Draw(im);d.rectangle((96,40,416,196),fill=(255,255,255));d.rectangle((96,40,416,82),fill=(206,30,36));d.text((256,61),'OFFERTA',font=FN(1,32),fill=(255,255,255),anchor='mm');fit(d,t,(256,124),296,54,(206,30,36));fit(d,sub,(256,172),296,24,(40,40,40))
        mk=Image.new('L',im.size,0);md=ImageDraw.Draw(mk);md.polygon([(20,464),(190,0),(270,0),(100,464)],fill=30);md.polygon([(330,464),(500,0),(512,0),(512,60),(370,464)],fill=22);im.paste(Image.new('RGB',im.size,(255,255,255)),(0,0),mk);return im
    o['vetrina']=wp(vet(3,'FRUTTA','fresca ogni mattina'),86);o['vetrinb']=wp(vet(9,'CARNE','al banco, tagliata al momento'),86)
    im=vet(14,' ',' ').resize((384,460));d=ImageDraw.Draw(im);im.paste(vet(21,'x','x').crop((0,200,512,464)).resize((384,300)),(0,0));im=im.filter(ImageFilter.GaussianBlur(2.5));d=ImageDraw.Draw(im);d.rectangle((0,300,384,460),fill=(196,190,178))
    for s in(96,288):d.ellipse((s-34,190,s+34,258),fill=VE);cesto(d,s,220,44,(255,255,255))
    d.rectangle((0,276,384,288),fill=AR);o['porta']=wp(im,86)
    N=512;Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N;e=np.minimum(np.minimum((X*4)%1,1-(X*4)%1),np.minimum((Y*4)%1,1-(Y*4)%1));n=tex.noise(N,N,30,5,2);a=np.ones((N,N,3),np.float32)*(224,220,210)*(.93+.1*n)[...,None];ch=((np.floor(X*4)+np.floor(Y*4))%2)[...,None];a*=1-.035*ch;a*=np.clip(.8+e/.02*.2,.8,1)[...,None];o['pav']=tex.webp(a,82)
    a=np.ones((256,256,3),np.float32)*(242,242,238);Y,X=np.mgrid[0:256,0:256]/256;e=np.minimum(np.minimum((X*2)%1,1-(X*2)%1),np.minimum((Y*2)%1,1-(Y*2)%1));a*=np.clip(.84+e/.03*.16,.84,1)[...,None];o['soff']=tex.webp(a,80)
    a=np.ones((256,256,3),np.float32)*(246,248,248);e=np.minimum(np.minimum((X*6)%1,1-(X*6)%1),np.minimum((Y*6)%1,1-(Y*6)%1));a*=np.clip(.82+e/.05*.18,.82,1)[...,None];o['mattonelle']=tex.webp(a,82)
    w=tex.wood(256);w=w.mean((0,1))+(w-w.mean((0,1)))*.4;o['legno']=tex.webp(w/w.mean((0,1))*np.array((186,138,88)),82)
    im,d=I_(1024,256,(200,218,232));x=0
    while x<1024:
        b=int(rr.randint(90,170));c=[(204,142,92),(222,186,128),(196,110,88),(228,206,172)][rr.randint(4)];h=int(rr.randint(0,40));d.rectangle((x,h,x+b,196),fill=c);[d.rectangle((x+16+k*40,h+26+j*56,x+36+k*40,h+58+j*56),fill=(70,84,78)) for k in range(b//42) for j in range(3)];x+=b
    d.rectangle((0,196,1024,256),fill=(184,178,168));o['strada']=wp(im.filter(ImageFilter.GaussianBlur(2.4)))
    im,d=I_(1024,20,(250,250,246))
    for i in range(18):
        x=6+i*57;d.rectangle((x,1,x+42,18),fill=(255,226,60) if i%4==1 else (255,255,255),outline=(120,120,120));d.text((x+21,10),str(int(rr.randint(1,9)))+' sch',font=FN(1,12),fill=(200,20,30) if i%4==1 else (20,20,20),anchor='mm')
    o['prezzi']=wp(im,90)
    im,d=I_(256,104,(206,30,36));d.text((128,40),'OFFERTA',font=FN(1,46),fill=(255,255,255),anchor='mm');d.text((128,82),'DELLA SETTIMANA',font=FN(1,20),fill=(255,226,60),anchor='mm');o['offerta']=wp(im,90)
    im,d=I_(1024,704,VE)
    for i,(l,r_) in enumerate((('ORTOFRUTTA','PASTA E CONSERVE'),('PANE','DOLCI E MERENDE'),('CARNE E PESCE','CASA E IGIENE'),('','CASSE'))):
        for j,t in((0,l),(1,r_)):
            if t:fit(d,t,(j*512+256,i*88+40),470,50,(255,255,255));d.rectangle((j*512+176,i*88+72,j*512+336,i*88+78),fill=AR)
    for i,t in((6,'BIBITE E BEVANDE ENERGETICHE'),(7,'LATTE  ·  FORMAGGI  ·  UOVA')):d.rectangle((0,i*88,1024,(i+1)*88),fill=(28,96,160) if i==6 else VE);fit(d,t,(512,i*88+44),980,52,(255,255,255))
    o['cartelli']=wp(im,90)
    im,d=I_(512,320,(30,34,30))
    for i,q in enumerate(IXF):
        x,y=i%4*128,i//4*80;d.rectangle((x+3,y+3,x+125,y+77),fill=(34,40,36),outline=(230,230,220));t={'mele':'MELE','meleg':'GOLDEN','arance':'ARANCE','limoni':'LIMONI','pomod':'POMODORI','patate':'PATATE','melanz':'MELANZANE','zucch':'ZUCCHINE','carote':'CAROTE','insal':'INSALATA','cavolo':'CAVOLO','banane':'BANANE','peper':'PEPERONI','pere':'PERE','uva':'UVA'}[q];fit(d,t,(x+64,y+24),114,22,(255,255,255));d.text((x+64,y+56),('4' if i in(0,1,2,3,11,13,14) else '6')+' schei',font=FN(1,20),fill=(255,214,70),anchor='mm')
    o['cartellini']=wp(im,90)
    im,d=I_(512,112,(228,240,224));fit(d,'FRUTTA E VERDURA DI SANT’ERASMO',(256,40),480,28,VE);fit(d,'energia che dura',(256,80),300,22,(90,130,60));o['specchio']=wp(im,90)
    # banco: vaschette di carne e pesci sul ghiaccio
    im,d=I_(1024,400,(236,240,242));gr=lambda c,k:tuple(int(max(0,min(255,v*k))) for v in c)
    for i in range(6):
        for j in range(2):
            x,y=i*170+8,j*198+8;d.rounded_rectangle((x,y,x+156,y+182),8,fill=(250,250,250),outline=(190,196,200),width=3);k=(i+j*2)%6;q=np.random.RandomState(i*7+j)
            if k in(0,3):   # bistecche
                for a in range(2):
                    X,Y_=x+12+a*70,y+16;p=[(X+q.uniform(0,8),Y_+20),(X+34,Y_+q.uniform(0,8)),(X+62,Y_+24),(X+60,Y_+104),(X+30,Y_+q.uniform(136,146)),(X+4,Y_+100)];d.polygon(p,fill=(244,222,206));p2=[((a_-X-32)*.84+X+32,(b_-Y_-72)*.86+Y_+72) for a_,b_ in p];d.polygon(p2,fill=(176,36,42));[d.line((X+q.uniform(12,50),Y_+q.uniform(20,60),X+q.uniform(12,50),Y_+q.uniform(70,124)),fill=(232,170,160),width=3) for _ in range(5)]
            elif k==1:d.rounded_rectangle((x+14,y+18,x+142,y+140),16,fill=(196,64,62));[d.line((x+20+a*7,y+24,x+18+a*7+q.uniform(-4,4),y+136),fill=(224,120,112) if a%2 else (170,44,46),width=4) for a in range(18)]
            elif k==2:[d.rounded_rectangle((x+14,y+16+a*24,x+142,y+36+a*24),10,fill=(190,86,76),outline=(140,50,46),width=2) for a in range(5)]
            elif k==4:[(d.ellipse((x+12+a*62,y+20+b*62,x+72+a*62,y+76+b*62),fill=(244,206,176),outline=(214,166,130),width=2)) for a in range(2) for b in range(2)]
            else:[(d.ellipse((x+14+a*44,y+22+b*44,x+54+a*44,y+60+b*44),fill=(170,40,44)),d.ellipse((x+22+a*44,y+28+b*44,x+34+a*44,y+38+b*44),fill=(206,90,86))) for a in range(3) for b in range(3)]
            d.rectangle((x+44,y+148,x+112,y+178),fill=(255,255,255),outline=(60,60,60));d.text((x+78,y+163),'10 sch',font=FN(1,17),fill=(200,20,30),anchor='mm')
    o['carne']=wp(im,88)
    im,d=I_(512,320,(226,238,244));q=np.random.RandomState(3);[d.polygon([(a+q.uniform(-9,9),b+q.uniform(-9,9)) for _ in range(5)],fill=(int(q.uniform(206,255)),)*2+(255,)) for a,b in zip(q.uniform(0,512,900),q.uniform(0,320,900))]
    for i in range(9):
        x=34+(i%5)*98+(48 if i>4 else 0);y=78 if i<5 else 226;c=[(150,166,178),(196,120,100),(120,140,150)][i%3];d.ellipse((x-24,y-62,x+24,y+48),fill=c);d.ellipse((x-9,y-58,x+16,y+38),fill=gr(c,1.35));d.polygon([(x,y+36),(x-22,y+72),(x+22,y+72)],fill=gr(c,.8));d.ellipse((x-14,y-48,x-4,y-38),fill=(250,250,240));d.ellipse((x-11,y-45,x-7,y-41),fill=(10,10,10))
    d.rectangle((206,140,306,176),fill=(255,255,255),outline=(60,60,60));d.text((256,158),'9 schei',font=FN(1,22),fill=(200,20,30),anchor='mm');o['pesce']=wp(im,88)
    im,d=I_(256,128,VE)
    for i in(0,1):d.text((i*128+64,48),str(i+1),font=FN(1,76),fill=(255,255,255),anchor='mm');d.text((i*128+64,108),'CASSA',font=FN(1,22),fill=(255,196,60),anchor='mm')
    o['casse']=wp(im,90);im,d=I_(192,128,(18,44,34));d.text((96,38),'SUPER BRICOLA',font=FN(1,17),fill=(255,255,255),anchor='mm');d.text((96,82),'TOTALE  0',font=FN(1,26),fill=(130,240,170),anchor='mm');o['schermo']=wp(im)
    return o
if __name__=='__main__':
    RE=finish(E,2);RI=finish(I,.7);cnt=lambda R_:sum(len(d['F']) for d in R_.values());print('fuori',cnt(RE),'dentro',cnt(RI),sum(len(d['V']) for d in RI.values()))
    FT=[v[0] for v in FRU.values()]+['pane1','pane2','salame','prosc']
    if '--svelto' in sys.argv:
        for d in RI.values():d['E']=np.ones((len(d['V']),3))*.9
    else:
        emis(RI,ray_of([(RI,0)]),[(x+dx,C-.14,z) for x,z in LU for dx in(-.4,.4)],True,72,.6)
        for m,d in RI.items():
            if m in FT:d['E']=d['E']*(.66+.42*np.clip(d['N'][:,1:2],-.6,1))
    T_=tx();L=lambda *a:tuple((c/255)**2.2 for c in a)
    col=dict(allum=L(176,182,186),verde=L(*VE),arancio=L(*AR),scuro=L(36,38,40),pietra=L(206,198,184),muro=L(244,240,230),bianco=L(240,241,240),grigio=L(196,200,202),ghiaccio=L(226,236,242),gomma=L(26,27,29),zerbino=L(64,62,60),soffb=L(232,232,230),luce=(1,1,.97),
      mela=L(190,30,34),melag=L(214,206,80),arancia=L(244,136,24),limone=L(246,214,50),pomodoro=L(214,40,28),patata=L(196,156,96),melanzana=L(60,26,66),zucchina=L(52,110,44),carota=L(236,120,34),insalata=L(116,176,62),cavolo=L(196,214,150),banana=L(246,206,60),peperone=L(226,60,30),pera=L(186,190,70),uva=L(86,36,88),pane1=L(202,140,72),pane2=L(182,112,50),salame=L(150,60,54),prosc=L(196,128,92))
    G=('strada','luce','schermo');ms=[];mats=[]
    def prs(R_,un):
        o=[]
        for m,d in R_.items():
            if m not in ms:ms.append(m);mats.append((m,im.index(m) if m in T_ else None,col.get(m,(1,1,1)),dict(doubleSided=True,**({'extensions':dict(KHR_materials_unlit={})} if un else {}))))
            e=(np.ones_like(d['E']) if m in G else np.clip(1-np.exp(-2.1*d['E']),.02,1)) if un else np.ones((len(d['V']),3))
            o.append((ms.index(m),d['V'],None if un else d['N'],d['U'] if m in T_ else None,(e*65535).astype(np.uint16),d['F']))
        return o
    # tinte senza immagine: un disegno solo coi colori nei vertici
    def fondi(R_):
        P=[(m,d) for m,d in R_.items() if m not in T_];V=[];N=[];Fa=[];Ee=[];o=0
        for m,d in P:
            e=(np.ones_like(d['E']) if m in G else np.clip(1-np.exp(-2.1*d['E']),.02,1)) if 'E' in d else np.ones((len(d['V']),3))
            V.append(d['V']);N.append(d['N']);Fa.append(d['F']+o);o+=len(d['V']);Ee.append(e*np.array(col[m]));del R_[m]
        return dict(V=np.concatenate(V),N=np.concatenate(N),F=np.concatenate(Fa),C=np.concatenate(Ee))
    for f,n,R_,un in(('supermercato-fuori.glb','fuori',RE,False),('supermercato-dentro.glb','dentro',RI,True)):
        q=fondi(R_);im=[k for k in T_ if k in R_];ms.clear();mats.clear();p=prs(R_,un);mats.append(('tinte',None,(1,1,1),dict(doubleSided=True,**({'extensions':dict(KHR_materials_unlit={})} if un else {}))));p.append((len(mats)-1,q['V'],None if un else q['N'],None,(np.clip(q['C'],0,1)*65535).astype(np.uint16),q['F']))
        glb(f,[(n,p)],mats,[T_[k] for k in im]);print(f,round(os.path.getsize(f)/1e6,2),'MB',len(mats),'disegni')
    Image.open(io.BytesIO(T_['prod'])).save('/tmp/prod.png');Image.open(io.BytesIO(T_['cartelli'])).save('/tmp/cart.png')
