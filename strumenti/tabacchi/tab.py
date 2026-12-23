# Tabaccheria uguale per tutte (richiesta di Pietro): vetrina con l'insegna T e interno. Origine = centro della porta sul filo della facciata.
# FUORI: x lungo la facciata, z verso chi guarda. DENTRO: x a destra entrando… z verso il fondo. Misure uguali in `TAB` di gtvenice.js.
import sys,math,os,io,json,numpy as np
sys.path.insert(0,'../foscari')
from gk import *
import gk,tex
exec(open('../michelangelo/mich.py').read().split('# ============ luce ============')[1].split('def tx():')[0].replace('/(3.2 if inside else 5),0,1)**.7','/1.8,0,1)*.62+.38').replace('q=np.array(p)-v','q=np.array(p)-v'))   # sfera, ray_of, emis, alfa, scr
import trimesh
from PIL import Image,ImageDraw,ImageFont
TILE=dict(pav=1.2,legno=1.3,muro=2.,bianco=3.)
FN=lambda b,s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',s)
# ---------------- fuori
K=E=Kit(TILE);W=3.5;H=2.72
K.box('telaio',-W/2,W/2,0,H,0,.10)
def pan(m,x0,x1,y0,y1,z,U=((0,1),(1,1),(1,0),(0,0))):K.quad(m,(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),uv=U,to=(0,1,99))
pan('vetrina',-W/2+.1,-.5,.42,2.08,.105);pan('vetrinb',.5,W/2-.1,.42,2.08,.105);pan('porta',-.42,.42,.04,2.08,.105)
for a,b in((-W/2+.04,-W/2+.1),(-.52,-.44),(.44,.52),(W/2-.1,W/2-.04)):K.box('telaio',a,b,.0,2.14,.1,.15)
K.box('telaio',-W/2,W/2,2.08,2.14,.1,.16);K.box('telaio',-W/2,W/2,.34,.42,.1,.17);K.box('ottone',.3,.34,.9,1.25,.13,.17)
K.box('blu',-W/2-.05,W/2+.05,2.16,2.70,.08,.2);pan('scritta',-W/2,W/2,2.18,2.68,.205)
# insegna T a bandiera, a sbalzo, luminosa sui due lati
K.box('ferro',-W/2-.02,-W/2+.03,2.95,3.0,0,.32);K.box('ferro',-W/2-.02,-W/2+.03,3.55,3.6,0,.32)
K.box('blu',-W/2-.06,-W/2+.07,2.78,3.78,.3,.98)
for s in(-1,1):
    x=-W/2+.005+s*.07;a,b=(.32,.96) if s<0 else (.96,.32);K.quad('T',(x,2.8,a),(x,2.8,b),(x,3.76,b),(x,3.76,a),uv=((0,1),(1,1),(1,0),(0,0)),to=(x+s*9,3,.6))
# ---------------- dentro: 9 x 7,2 m, alto 2,75
K=I=Kit(TILE);HW=4.5;D=7.2;C=2.75
K.poly('pav',[(-HW,0),(HW,0),(HW,D),(-HW,D)],fr=lambda u,v:(u,0,v),uv=lambda u,v:(u/1.2,v/1.2),cell=.6,size=.3,to=(0,99,3))
K.poly('soff',[(-HW,0),(HW,0),(HW,D),(-HW,D)],fr=lambda u,v:(u,C,v),uv=lambda u,v:(u/1.2,v/1.2),cell=.6,size=.4,to=(0,0,3))
def muro(a,b,y0=0,y1=C):
    n=max(2,int(math.hypot(b[0]-a[0],b[1]-a[1])/.4)+1);ys=np.linspace(y0,y1,max(2,int((y1-y0)/.4)+1));K.grid('muro',[[(a[0]+(b[0]-a[0])*t,y,a[1]+(b[1]-a[1])*t) for t in np.linspace(0,1,n)] for y in ys],to=(0,1.4,3.5))
muro((-HW,0),(-HW,D));muro((HW,0),(HW,D));muro((-HW,D),(HW,D));muro((-HW,0),(-3.4,0));muro((3.4,0),(HW,0));muro((-3.4,0),(3.4,0),2.2,C);muro((-3.4,0),(-.55,0),0,.45);muro((.55,0),(3.4,0),0,.45)
def pin(m,x0,x1,y0,y1,z=.0,d=1):K.quad(m,(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),uv=((0,1),(1,1),(1,0),(0,0)) if d>0 else ((1,1),(0,1),(0,0),(1,0)),to=(0,1,3.5))
pin('strada',-3.4,-.6,.45,2.2);pin('strada',.6,3.4,.45,2.2);pin('strada2',-.5,.5,.06,2.14)
for x in(-3.42,-.58,.54,3.38):K.box('telaio',x,x+.06,0,2.24,-.02,.06)
K.box('telaio',-3.42,3.44,2.18,2.26,-.02,.07);K.box('telaio',-3.42,-.55,.42,.5,-.02,.1);K.box('telaio',.55,3.44,.42,.5,-.02,.1);K.box('ottone',-.42,-.38,.9,1.25,.02,.07);K.box('zerbino',-.8,.8,0,.012,.15,1.05)
for a,b in(((-HW,-HW+.02,0,D),0),((HW-.02,HW,0,D),0),((-HW,HW,D-.02,D),0)):K.box('telaio',a[0],a[1],0,.1,a[2],a[3])
# bancone: x -3,2..2,2, z 4,55..5,2 ; passaggio a destra
Z0,Z1=4.55,5.2
K.box('legno',-3.2,2.2,0,.98,Z0,Z1,size=.4);K.box('marmo',-3.28,2.28,.98,1.03,Z0-.08,Z1+.05,size=.4);K.box('blu',-3.2,2.2,.1,.2,Z0-.012,Z0);K.box('blu',2.2,2.3,0,.98,Z1-.0,D)
pin('fronte',-3.1,2.1,.24,.94,Z0-.006,-1)
# sopra: cassa, espositori di accendini e cartine, bilancia, pos
K.box('scuro',-.1,.42,1.03,1.12,4.72,5.1);K.box('scuro',-.02,.36,1.12,1.46,4.98,5.03);pin('schermo',.0,.34,1.15,1.43,5.035,-1);K.box('scuro',.62,.74,1.03,1.09,4.6,4.8)
R=np.random.RandomState(3);COL=['c1','c2','c3','c4','c5','c6']
for x0 in(-2.9,-2.2,1.2):
    K.box('scuro',x0,x0+.55,1.03,1.07,4.62,5.0)
    for r in range(3):
        y=1.07+.12*r;K.box('scuro',x0,x0+.55,y,y+.03,4.66+.1*r,4.78+.1*r)
        for i in range(8):K.box(COL[(i+r*3)%6],x0+.03+.063*i,x0+.075+.063*i,y+.03,y+.13,4.69+.1*r,4.73+.1*r)
# scaffale dietro il banco: pacchetti senza marca
K.box('legno',-3.6,2.0,0,.9,D-.42,D-.02,size=.5);K.box('marmo',-3.62,2.02,.9,.93,D-.44,D-.02,size=.5)
pin('pacchi',-3.5,-.9,1.0,2.3,D-.16,-1);pin('pacchi',-.7,1.9,1.0,2.3,D-.16,-1)
for x in(-3.6,-.86,1.92):K.box('legno',x,x+.08,.93,2.36,D-.3,D-.02,size=.5)
for i in range(6):K.box('legno',-3.55,1.95,.97+i*.26,.99+i*.26,D-.28,D-.1,size=.5)
K.box('blu',-3.6,2.0,2.36,2.68,D-.32,D-.02);pin('testata',-3.5,1.9,2.38,2.66,D-.325,-1)
# parete sinistra: cartoleria, riviste e biglietti; destra: frigo delle bibite e distributore
def lato(m,x,z0,z1,y0,y1):
    s=1 if x<0 else -1;a,b=(z0,z1) if s>0 else (z1,z0);K.quad(m,(x,y0,a),(x,y0,b),(x,y1,b),(x,y1,a),uv=((1,1),(0,1),(0,0),(1,0)) if 1 else None,to=(0,1,(z0+z1)/2))
K.box('legno',-HW,-HW+.38,0,.5,.7,4.0,size=.5);lato('riviste',-HW+.14,.75,3.95,.55,2.15);K.box('legno',-HW,-HW+.2,2.15,2.22,.7,4.0,size=.5)
for y in(.52,1.05,1.6):K.box('legno',-HW+.12,-HW+.3,y,y+.04,.7,4.0,size=.5)
K.box('bianco',HW-.72,HW,0,2.1,1.0,2.7);lato('frigo',HW-.725,1.06,2.64,.18,1.85);lato('frigot',HW-.725,1.06,2.64,1.87,2.08)
K.box('blu',HW-.5,HW,.0,1.85,3.05,3.85);lato('macch',HW-.505,3.08,3.82,.06,1.8)
lato('poster',HW-.01,4.15,5.05,.9,2.2);lato('divieto',HW-.01,5.3,6.1,1.1,1.9);lato('poster',-HW+.01,4.4,5.3,.9,2.2)
# due isole con caramelle e souvenir
def isola(x,z):
    K.box('bianco',x-.62,x+.62,0,.14,z-.32,z+.32);K.box('bianco',x-.6,x+.6,.14,1.36,z-.02,z+.02)
    for y in(.14,.55,.96):
        K.box('bianco',x-.62,x+.62,y,y+.03,z-.3,z+.3)
        for s in(-1,1):
            for i in range(9):
                h=R.uniform(.14,.27);K.box(COL[R.randint(6)],x-.57+.128*i,x-.57+.128*i+.1,y+.03,y+.03+h,*sorted((z+s*.09,z+s*.24)))
    K.box('blu',x-.62,x+.62,1.36,1.42,z-.04,z+.04)
isola(-1.75,2.35);isola(1.55,2.35)
LU=[(x,z) for x in(-2.7,0,2.7) for z in(1.4,3.6,6.1)]
for x,z in LU:K.box('soffb',x-.62,x+.62,C-.05,C-.01,z-.1,z+.1);K.box('luce',x-.58,x+.58,C-.056,C-.05,z-.07,z+.07)
# ---------------- texture
def I_(w,h,bg):im=Image.new('RGB',(w,h),bg);return im,ImageDraw.Draw(im)
def wp(im,q=86):return tex.webp(np.asarray(im,np.float32),q)
PC=[(196,40,44),(30,76,150),(236,236,232),(28,28,32),(24,120,80),(214,166,60),(120,60,130),(230,110,40),(90,160,210)]
def tx():
    o={};rr=np.random.RandomState(8)
    im,d=I_(256,384,(16,58,140));d.rectangle((10,10,246,374),outline=(255,255,255),width=7);d.text((128,196),'T',font=FN(1,300),fill=(255,255,255),anchor='mm');o['T']=wp(im,90)
    im,d=I_(1024,146,(16,58,140));d.text((512,60),'TABACCHI',font=FN(1,92),fill=(255,255,255),anchor='mm');d.text((512,124),'VALORI BOLLATI  ·  BIGLIETTI ACTV',font=FN(1,26),fill=(255,220,90),anchor='mm');o['scritta']=wp(im,90)
    def vet(t,seed):
        r=np.random.RandomState(seed);im,d=I_(320,384,(58,52,44))
        for y in range(0,384):c=int(60+70*(1-y/384));d.line((0,y,320,y),fill=(c+30,c+22,c))
        for y in(150,250,345):
            d.rectangle((8,y,312,y+7),fill=(120,84,50))
            x=14
            while x<296:w=int(r.randint(14,34));h=int(r.randint(24,66));d.rectangle((x,y-h,x+w,y-1),fill=PC[r.randint(9)]);d.rectangle((x+2,y-h+4,x+w-2,y-h+11),fill=(245,240,228));x+=w+5
        d.rectangle((40,14,280,74),fill=(250,248,240));d.text((160,44),t,font=FN(1,20),fill=(16,58,140),anchor='mm',align='center',spacing=3)
        d.polygon([(0,384),(120,0),(170,0),(50,384)],fill=None);q=Image.new('RGB',(320,384),(255,255,255));mk=Image.new('L',(320,384),0);ImageDraw.Draw(mk).polygon([(30,384),(150,0),(215,0),(95,384)],fill=34);im.paste(q,(0,0),mk);return im
    o['vetrina']=wp(vet('CARNET ACTV\n10 CORSE',3));o['vetrinb']=wp(vet('CARTINE\nACCENDINI',5))
    im,d=I_(160,384,(52,46,40))
    for y in range(384):c=int(120-60*y/384);d.line((0,y,160,y),fill=(c+30,c+20,c))
    d.rectangle((38,150,122,196),fill=(24,128,70));d.text((80,173),'APERTO',font=FN(1,17),fill=(255,255,255),anchor='mm');d.rectangle((44,214,116,250),fill=(250,250,250));d.text((80,232),'TIRARE',font=FN(1,13),fill=(30,30,30),anchor='mm');o['porta']=wp(im)
    N=512;Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N;e=np.minimum(np.minimum((X*2)%1,1-(X*2)%1),np.minimum((Y*2)%1,1-(Y*2)%1));n=tex.noise(N,N,40,5,2);sp=(tex.noise(N,N,120,2,9)>.62)
    a=np.ones((N,N,3),np.float32)*(206,196,180)*(.9+.14*n)[...,None];a=np.where(sp[...,None],a*.86,a);a*=np.clip(e/.008,.72,1)[...,None];o['pav']=tex.webp(a,82)
    a=np.ones((256,256,3),np.float32)*(238,238,234);Y,X=np.mgrid[0:256,0:256]/256;e=np.minimum(np.minimum((X*2)%1,1-(X*2)%1),np.minimum((Y*2)%1,1-(Y*2)%1));a*=np.clip(.8+e/.03*.2,.8,1)[...,None];o['soff']=tex.webp(a,80)
    w=tex.wood(256);w=w.mean((0,1))+(w-w.mean((0,1)))*.4;o['legno']=tex.webp(w/w.mean((0,1))*np.array((166,116,72)),82);o['marmo']=tex.webp(tex.marble(256,256,9,(226,222,214),(150,146,140),.5,6),80)
    def strada(w,seed):
        r=np.random.RandomState(seed);im,d=I_(w,256,(196,214,230));x=0
        while x<w:b=int(r.randint(70,130));c=[(204,142,92),(222,186,128),(196,110,88),(228,206,172)][r.randint(4)];h=int(r.randint(0,40));d.rectangle((x,h,x+b,196),fill=c);[d.rectangle((x+14+k*34,h+26+j*56,x+30+k*34,h+56+j*56),fill=(70,84,78)) for k in range(b//34) for j in range(3)];x+=b
        d.rectangle((0,196,w,256),fill=(182,176,166));from PIL import ImageFilter;return im.filter(ImageFilter.GaussianBlur(2.2))
    o['strada']=wp(strada(410,2));o['strada2']=wp(strada(128,6))
    im,d=I_(512,256,(236,232,222))
    for j in range(5):
        x=2;y=j*51
        d.rectangle((0,y,512,y+50),fill=(70,48,32))
        while x<506:
            c=PC[rr.randint(9)]
            for k in range(int(rr.randint(1,4))):
                if x>500:break
                d.rectangle((x,y+7,x+15,y+42),fill=c);d.rectangle((x,y+7,x+15,y+16),fill=tuple(min(255,int(v*1.2+16)) for v in c));d.rectangle((x+1,y+28,x+14,y+41),fill=(238,238,234));d.line((x+3,y+32,x+12,y+32),fill=(40,40,40));d.line((x+3,y+36,x+12,y+36),fill=(40,40,40));x+=17
    o['pacchi']=wp(im,88)
    im,d=I_(1024,64,(16,58,140));d.text((512,32),'TABACCHI  ·  CARTINE  ·  CARNET ACTV  ·  VALORI BOLLATI',font=FN(1,27),fill=(255,255,255),anchor='mm');o['testata']=wp(im,90)
    im,d=I_(1024,140,(240,236,226))
    for i,(t,c) in enumerate((('CARNET ACTV\n10 corse · 10 schei',(0,120,170)),('CARTINE\ncorte e lunghe',(200,60,40)),('BENVENUTI',(16,58,140)),('ACCENDINI\nFILTRI',(210,140,30)))):x=i*256;d.rectangle((x+10,10,x+246,130),fill=c);d.text((x+128,70),t,font=FN(1,21 if '\n' in t else 32),fill=(255,255,255),anchor='mm',align='center',spacing=8)
    o['fronte']=wp(im,88)
    im,d=I_(512,256,(110,80,54))
    for j in range(3):
        x=4
        while x<500:w=int(rr.randint(34,52));c=PC[rr.randint(9)];y=j*85+4;d.rectangle((x,y,x+w,y+74),fill=c);d.rectangle((x+4,y+5,x+w-4,y+17),fill=(250,244,230));d.ellipse((x+w//2-10,y+26,x+w//2+10,y+46),fill=tuple(255-v//2 for v in c));d.rectangle((x+5,y+54,x+w-8,y+57),fill=(240,240,240));x+=w+4
    o['riviste']=wp(im,86)
    im,d=I_(320,336,(214,232,240))
    for j in range(5):
        y=j*67+60;d.rectangle((0,y,320,y+6),fill=(150,160,168))
        for i in range(15):c=PC[(i//3+j*2)%9];x=6+i*21;d.rectangle((x,y-40,x+14,y),fill=c);d.rectangle((x+4,y-52,x+10,y-40),fill=c);d.rectangle((x,y-26,x+14,y-14),fill=(250,250,250))
    d.rectangle((156,0,163,336),fill=(60,66,72));o['frigo']=wp(im,86);im,d=I_(320,48,(196,34,40));d.text((160,24),'BIBITE FRESCHE',font=FN(1,26),fill=(255,255,255),anchor='mm');o['frigot']=wp(im,88)
    im,d=I_(192,448,(16,58,140));d.text((96,40),'ACTV',font=FN(1,44),fill=(255,255,255),anchor='mm');d.rectangle((24,80,168,190),fill=(200,226,236));d.text((96,135),'RICARICA\nE BIGLIETTI',font=FN(1,18),fill=(16,58,140),anchor='mm',align='center');[d.rectangle((40+38*(i%3),214+34*(i//3),68+38*(i%3),238+34*(i//3)),fill=(230,230,226)) for i in range(9)];d.rectangle((50,350,142,364),fill=(10,10,14));o['macch']=wp(im,88)
    im,d=I_(288,416,(0,128,176));d.text((144,56),'CARNET ACTV',font=FN(1,32),fill=(255,255,255),anchor='mm');d.text((144,160),'10',font=FN(1,130),fill=(255,216,70),anchor='mm');d.text((144,252),'CORSE IN VAPORETTO',font=FN(1,19),fill=(255,255,255),anchor='mm');d.rectangle((30,286,258,350),fill=(255,216,70));d.text((144,318),'10 SCHEI',font=FN(1,40),fill=(20,40,60),anchor='mm');d.text((144,382),'in fermata: 2 schei a corsa',font=FN(1,16),fill=(255,255,255),anchor='mm');o['poster']=wp(im,90)
    im,d=I_(256,256,(248,248,244));d.ellipse((58,18,198,158),outline=(200,24,30),width=16);d.text((128,88),'18',font=FN(1,62),fill=(20,20,20),anchor='mm');d.text((128,204),'VIETATA LA VENDITA\nDI TABACCO AI MINORI',font=FN(1,18),fill=(20,20,20),anchor='mm',align='center');o['divieto']=wp(im,90)
    im,d=I_(128,96,(20,40,70));d.text((64,48),'TOTALE\n0 schei',font=FN(1,20),fill=(130,240,170),anchor='mm',align='center');o['schermo']=wp(im)
    return o
if __name__=='__main__':
    RE=finish(EE:=E,2);RI=finish(I,.5);cnt=lambda R_:sum(len(d['F']) for d in R_.values());print('fuori',cnt(RE),'dentro',cnt(RI))
    emis(RI,ray_of([(RI,0)]),[(x+dx,C-.12,z) for x,z in LU for dx in(-.35,.35)],True,72,.62)
    T_=tx();im=list(T_);L=lambda *a:tuple((c/255)**2.2 for c in a)
    col=dict(telaio=L(66,44,30),blu=L(16,58,140),ottone=L(204,160,84),ferro=L(40,42,44),muro=L(240,232,212),bianco=L(238,238,236),scuro=L(34,35,38),zerbino=L(70,60,52),soffb=L(230,230,228),luce=(1,1,.96),c1=L(206,46,46),c2=L(34,92,170),c3=L(240,196,60),c4=L(46,140,84),c5=L(244,240,230),c6=L(232,120,48))
    G=('strada','strada2','luce','schermo');ms=[];mats=[]
    def prs(R_,un):
        o=[]
        for m,d in R_.items():
            if m not in ms:ms.append(m);mats.append((m,im.index(m) if m in T_ else None,col.get(m,(1,1,1)),dict(doubleSided=True,**({'extensions':dict(KHR_materials_unlit={})} if un else {}))))
            e=(np.ones_like(d['E']) if m in G else np.clip(1-np.exp(-2.1*d['E']),.02,1)) if un else np.ones((len(d['V']),3))
            o.append((ms.index(m),d['V'],None if un else d['N'],d['U'] if m in T_ else None,(e*65535).astype(np.uint16),d['F']))
        return o
    glb('tabacchi-fuori.glb',[('fuori',prs(RE,False))],mats,[T_[k] for k in im if k in('T','scritta','vetrina','vetrinb','porta')]) if 0 else None
    # due file: ognuno con le sue sole immagini
    for f,n,R_,un in(('tabacchi-fuori.glb','fuori',RE,False),('tabacchi-dentro.glb','dentro',RI,True)):
        im=[k for k in T_ if k in R_];ms.clear();mats.clear();glb(f,[(n,prs(R_,un))],mats,[T_[k] for k in im]);print(f,round(os.path.getsize(f)/1e6,2),'MB',len(ms),'disegni')
