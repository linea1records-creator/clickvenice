# Interno: piano terra = magazzino (3 m), scala interna larga 1,25 m, primo piano = appartamento (2,8 m). Lo stesso per le due case.
from base import *
K=Casa(dict(terrazzo=1.6,cemento=3.,matt=2.,piab=.6,piaz=.6,piag=.8,**{k:3. for k in('mb','crema','azz','salvia','mvs','spal','spalm')},**{k:1.1 for k in('legno','legnos','legnoc','soffl','trave','batt','verdel','verdes','cass')}))
WIN=[q for q in WIN if q[:2]!=('L',4.15)]   # dietro l'attaccapanni: fuori resta la finestra finta
V=Casa({});R=np.random.RandomState(6)
SOL=[];PTV=[]
def sol(u0,u1,v0,v1,y0,y1):SOL.append([round(q,2) for q in(u0,u1,v0,v1,y0,y1)])
Y=Y1
# ---------- immagini
def I_(w,h,bg):im=Image.new('RGB',(w,h),bg);return im,ImageDraw.Draw(im)
def quadro(k,w=192,h=140):
    r=np.random.RandomState(k);Yy,Xx=np.mgrid[0:h,0:w].astype(np.float32);t=Yy/h;A0,B0=[((238,196,150),(150,176,196)),((250,214,140),(214,120,90)),((190,214,226),(120,160,190)),((60,74,110),(220,150,110))][k%4]
    a=A(B0)*(1-t)[...,None]*1.0+A(A0)*t[...,None];im=Image.fromarray(np.clip(a,0,255).astype(np.uint8));d=ImageDraw.Draw(im);hz=int(h*.6)
    d.rectangle((0,hz,w,h),fill=[(86,128,140),(150,104,92),(74,120,132),(44,60,88)][k%4])
    x=0
    while x<w:
        b=int(r.randint(10,26));q=int(r.randint(10,34));c=[(196,130,90),(222,190,140),(176,96,80),(210,170,130)][r.randint(4)];d.rectangle((x,hz-q,x+b,hz),fill=c);[d.rectangle((x+3+j*6,hz-q+5,x+5+j*6,hz-q+10),fill=(60,50,50)) for j in range(b//7)];x+=b
    cx=int(w*(.3+.4*r.rand()));d.rectangle((cx-4,hz-66,cx+4,hz),fill=(180,96,74));d.polygon([(cx-5,hz-66),(cx+5,hz-66),(cx,hz-84)],fill=(96,130,110))
    for j in range(26):y=int(hz+3+r.rand()*(h-hz-4));x=int(r.rand()*w);d.line((x,y,x+int(r.randint(8,26)),y),fill=(200,200,190))
    if k%2==0:
        gx,gy=int(w*.62),int(h*.8);d.line((gx-34,gy-6,gx-24,gy,gx+26,gy,gx+38,gy-12),fill=(20,18,22),width=4);d.line((gx+16,gy-24,gx+16,gy-2),fill=(30,26,30),width=3);d.line((gx+20,gy-18,gx+34,gy+14),fill=(60,44,34),width=1)
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(.9)),np.float32)*(.86+.28*cv2.resize(tex.noise(256,256,40,k,3),(w,h)))[...,None];return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def immagini():
    it={}
    for k in range(4):it['q%d'%k]=quadro(k)
    # televisore: laguna al tramonto con un vaporetto
    im=quadro(1,320,184);d=ImageDraw.Draw(im);d.rectangle((90,128,210,146),fill=(240,240,236));d.rectangle((90,138,210,142),fill=(20,20,20));d.rectangle((104,116,190,128),fill=(230,230,224));d.rectangle((8,8,60,26),fill=(180,30,30));d.text((34,17),'TG VE',font=FN(1,13),fill=(255,255,255),anchor='mm');it['tv']=im
    im,d=I_(200,170,(24,25,27))
    for x,y,r in((55,50,30),(145,50,24),(55,120,24),(145,120,34)):
        for q in(r,r-8):d.ellipse((x-q,y-q,x+q,y+q),outline=(120,122,126),width=4)
        d.line((x-r-8,y,x+r+8,y),fill=(70,72,76),width=5);d.line((x,y-r-8,x,y+r+8),fill=(70,72,76),width=5);d.ellipse((x-9,y-9,x+9,y+9),fill=(60,60,62))
    it['fuochi']=im
    im,d=I_(180,200,(226,226,222));d.rectangle((10,48,170,186),fill=(28,28,30));d.rectangle((26,72,154,164),fill=(58,48,40));d.rectangle((18,54,162,60),fill=(180,180,182));[d.ellipse((18+j*32,14,38+j*32,34),fill=(50,50,52)) for j in range(5)];it['forno']=im
    im,d=I_(180,220,(240,241,242));d.rectangle((0,0,180,44),fill=(224,227,230));d.rectangle((10,8,66,36),fill=(200,206,212));d.ellipse((92,8,120,36),fill=(180,184,190));d.rectangle((130,12,168,32),fill=(30,50,60));d.ellipse((32,66,148,182),fill=(150,154,160));d.ellipse((44,78,136,170),fill=(46,58,70));d.arc((52,86,128,162),200,280,fill=(170,190,205),width=5);it['lava']=im
    # pannello degli attrezzi
    im,d=I_(480,230,(176,136,90))
    for x in range(12,480,16):
        for y in range(10,230,16):d.ellipse((x-1,y-1,x+1,y+1),fill=(96,70,44))
    st=(168,172,178);rs=(186,40,36);bl=(40,44,50)
    for k in range(7):x=24+k*20;L=60+k*9;d.line((x,24,x,24+L),fill=st,width=6);d.ellipse((x-7,16,x+7,30),fill=st);d.ellipse((x-7,18+L,x+7,32+L),fill=st);d.ellipse((x-3,20,x+3,26),fill=(176,136,90))
    d.line((190,24,190,130),fill=(150,100,56),width=8);d.rectangle((170,20,212,40),fill=bl);d.line((236,30,236,120),fill=(150,100,56),width=8);d.polygon([(218,24),(254,20),(254,44),(240,40),(218,40)],fill=st)
    for k in range(5):x=280+k*17;d.rectangle((x-5,20,x+5,56),fill=[rs,(230,180,40),(40,90,170),rs,(230,180,40)][k]);d.line((x,56,x,100),fill=st,width=3)
    d.polygon([(376,30),(462,46),(462,54),(376,72)],fill=st);d.rectangle((362,26,382,78),fill=(150,96,50));
    for c,x in((rs,300),((40,90,170),346)):d.line((x,130,x-9,196),fill=c,width=8);d.line((x+8,130,x+17,196),fill=c,width=8);d.polygon([(x-3,132),(x+11,132),(x+7,112),(x+1,112)],fill=st)
    d.arc((390,100,450,160),0,360,fill=(220,120,30),width=9);d.arc((398,108,442,152),0,360,fill=(200,100,24),width=6);d.rectangle((30,160,150,172),fill=(230,180,40));d.rectangle((80,161,96,171),fill=(180,220,120));d.line((190,150,260,205),fill=st,width=7);d.line((190,205,260,150),fill=(120,124,130),width=7);it['attrezzi']=im
    im,d=I_(150,210,(250,248,240));d.rectangle((0,0,150,96),fill=(210,90,40));d.text((75,30),'REGATA',font=FN(1,26),fill=(255,250,235),anchor='mm');d.text((75,58),'STORICA',font=FN(1,24),fill=(255,250,235),anchor='mm');d.rectangle((0,80,150,150),fill=(60,120,140));d.line((20,128,40,134,110,134,132,120),fill=(20,20,24),width=5);[d.line((44+j*20,108,44+j*20,134),fill=(250,250,250),width=4) for j in range(4)];d.text((75,180),'VENEZIA',font=FN(1,20),fill=(40,40,40),anchor='mm');it['regata']=im
    im,d=I_(120,170,(250,250,246));d.rectangle((0,0,120,70),fill=(90,150,180));d.polygon([(0,70),(40,30),(70,60),(95,38),(120,70)],fill=(70,110,90));d.rectangle((0,70,120,90),fill=(180,30,30));d.text((60,80),'DICEMBRE',font=FN(1,14),fill=(255,255,255),anchor='mm');[d.text((13+(j%7)*16,102+(j//7)*14),str(j+1),font=FN(0,9),fill=(170,20,20) if j%7==5 else (30,30,30),anchor='mm') for j in range(31)];it['cal']=im
    # porta interna in legno a specchi
    im,d=I_(150,315,(226,220,204))
    for y0,y1 in((22,140),(168,294)):d.rectangle((22,y0,128,y1),outline=(176,168,150),width=3);d.rectangle((30,y0+8,120,y1-8),fill=(232,227,212),outline=(196,188,170));
    d.ellipse((130,150,142,162),fill=(170,130,60));it['porta']=im
    im,d=I_(256,120,(70,48,32));x=3
    while x<250:w=int(R.randint(7,17));h=int(R.randint(74,112));c=[(150,40,40),(40,70,110),(210,190,140),(60,96,70),(200,120,50),(230,226,214),(90,50,70),(40,40,46)][R.randint(8)];d.rectangle((x,118-h,x+w-1,118),fill=c);d.rectangle((x+1,124-h+6,x+w-2,124-h+12),fill=tuple(min(255,int(v*1.35)) for v in c));x+=w
    it['libri']=im
    im,d=I_(256,170,(150,48,44));d.rectangle((8,8,247,161),outline=(226,196,140),width=5);d.rectangle((20,20,235,149),outline=(40,56,84),width=4)
    for j in range(5):x=36+j*46;d.polygon([(x,85),(x+20,40),(x+40,85),(x+20,130)],fill=[(40,56,84),(206,160,90)][j%2],outline=(226,196,140));d.ellipse((x+12,77,x+28,93),fill=(226,196,140))
    it['tappeto']=im.filter(ImageFilter.GaussianBlur(.7))
    im,d=I_(120,150,(236,236,232));d.rectangle((4,4,115,145),outline=(170,170,166),width=2);d.rectangle((14,30,106,80),fill=(210,214,216));[(d.rectangle((18+j*15,38,29+j*15,72),fill=(40,42,46)),d.rectangle((21+j*15,46,26+j*15,56),fill=(230,230,230) if j else (30,160,60))) for j in range(6)];d.polygon([(60,96),(44,128),(76,128)],fill=(240,200,30),outline=(20,20,20));it['quadroel']=im
    im,d=I_(64,64,(246,246,242));d.rectangle((3,3,60,60),outline=(206,206,200),width=2);[d.ellipse((x-4,28,x+4,36),fill=(40,40,40)) for x in(18,32,46)];it['presa']=im;im,d=I_(64,64,(246,246,242));d.rectangle((3,3,60,60),outline=(206,206,200),width=2);d.rectangle((18,12,46,52),fill=(252,252,250),outline=(190,190,186));it['inter']=im
    im,d=I_(200,64,(206,40,36));d.text((100,32),'ESTINTORE',font=FN(1,24),fill=(255,255,255),anchor='mm');it['est']=im
    im=Image.fromarray(np.clip(np.linspace(150,232,190)[:,None,None]*np.ones((190,150,3))*A((.93,.98,1.02)),0,255).astype(np.uint8));d=ImageDraw.Draw(im);d.line((20,170,90,40),fill=(246,250,252),width=9);d.line((52,176,116,60),fill=(240,246,250),width=4);it['specchio']=im
    im,d=I_(150,200,(150,170,190));d.rectangle((0,120,150,200),fill=(96,130,120));d.ellipse((50,40,100,96),fill=(226,184,150));d.rectangle((36,96,114,200),fill=(60,70,110));d.pieslice((44,30,106,80),180,360,fill=(90,60,40));it['ritratto']=im.filter(ImageFilter.GaussianBlur(1.6))
    im,d=I_(230,170,(214,208,192))
    for k,(t,c) in enumerate((('OLIO 2T',(30,110,70)),('GRASSO',(200,60,40)),('CANDELE',(40,80,150)),('VERNICE',(230,170,40)))):x=6+k*56;d.rectangle((x,66,x+50,168),fill=c);d.rectangle((x+4,84,x+46,118),fill=(248,246,236));d.text((x+25,101),t,font=FN(1,9),fill=(20,20,20),anchor='mm');d.rectangle((x+14,52,x+36,66),fill=(60,60,62))
    it['lattine']=im
    return it
AT=atlante(immagini(),1024)
def pav(m,ext,holes,y,su=True,size=.5):K.poly(m,ext,holes,fr=lambda u,v:PT(u,y,v),cell=.55,size=size,uv=lambda u,v:(u/K.tile.get(m,2),v/K.tile.get(m,2)),to=PT(5,99 if su else -99,4))
def fac(m,a,b,y0,y1,to,holes=(),size=.5):   # parete dritta da a a b in pianta
    L=math.hypot(b[0]-a[0],b[1]-a[1]);f=lambda s,y:PT(a[0]+(b[0]-a[0])*s/L,y,a[1]+(b[1]-a[1])*s/L);t=K.tile.get(m,2.)
    K.poly(m,[(0,y0),(L,y0),(L,y1),(0,y1)],[rec(*h) for h in holes],fr=f,cell=.55,size=size,uv=lambda s,y:(s/t+a[0]*.13,-y/t),to=PT(to[0],(y0+y1)/2,to[1]))
Q=[(0,0),(W,0),(W,D),(0,D)]
# ---------- pavimenti e soffitti
pav('cemento',Q,[],0);BU=[(7.15,3.95),(9.15,3.95),(9.15,2.9),(W+.001,2.9),(W+.001,5.2),(7.15,5.2)]
pav('terrazzo',[(0,0),(W,0),(W,2.9),(9.15,2.9),(9.15,3.95),(7.15,3.95),(7.15,5.2),(W,5.2),(W,D),(0,D)],[],Y)
pav('soffl',[(0,0),(9.1,0),(9.1,3.9),(7.1,3.9),(7.1,5.25),(W,5.25),(W,D),(0,D)],[],C0,False);pav('mb',[(9.15,0),(W,0),(W,2.9),(9.15,2.9)],[],C0,False);pav('mb',Q,[],C1,False)
# ---------- muri esterni visti da dentro, con i vani delle finestre
def est(l,m,a0,a1,y0,y1):
    hs=[(a-a0,y,w,h) for q,a,y,w,h in WIN if q==l and a>=a0-.01 and a+w<=a1+.01 and y>=y0 and y+h<=y1]
    g={'F':((a0,0),(a1,0),(5,50)),'B':((a0,D),(a1,D),(5,-50)),'L':((0,a0),(0,a1),(50,4)),'R':((W,a0),(W,a1),(-50,4))}[l];fac(m,g[0],g[1],y0,y1,g[2],hs)
est('F','matt',0,9.05,0,C0);est('F','mvs',9.15,W,0,1.25);est('F','mb',9.15,W,1.25,C0);est('B','matt',0,W,0,C0);est('L','matt',0,D,0,C0);est('R','matt',5.3,D,0,C0)
est('R','mvs',0,2.0,0,1.25);est('R','mb',0,2.9,1.25,C0)
fac('mb',(W,2.9),(W,5.2),0,C1,(-50,4),[(4.15-2.9,3.45,.85,1.3)])
est('F','piab',0,1.75,Y,C1);est('L','piab',0,3.85,Y,C1);est('F','crema',1.85,W,Y,C1);est('R','crema',0,2.8,Y,C1);est('L','mb',3.95,5.2,Y,C1);est('L','azz',5.3,D,Y,C1);est('B','azz',0,5.3,Y,C1);est('B','salvia',5.4,9.4,Y,C1)
# ---------- tramezzi: due facce, con le porte
def tra(o,q,a0,a1,y0,y1,mA,mB,por=(),th=.1,so=True):   # o='u': muro a v=q lungo u; o='v': muro a u=q lungo v. mA verso il basso (v o u minori), mB verso l'alto
    H=[(p[0]-a0,y0,p[1]-p[0],p[2]) for p in por];
    for m,s in((mA,-1),(mB,1)):
        if m:
            c=q+s*th/2;P_=((a0,c),(a1,c),(5,c+s*50)) if o=='u' else ((c,a0),(c,a1),(c+s*50,4));fac(m,*P_[:2],y0,y1,P_[2],H)
    xs=[a0]+[z for p in por for z in(p[0],p[1])]+[a1]
    for i in range(0,len(xs),2):
        if so and xs[i+1]-xs[i]>.02:sol(*((xs[i],xs[i+1],q-th/2,q+th/2) if o=='u' else (q-th/2,q+th/2,xs[i],xs[i+1])),y0-.3 if y0>1 else -1,y1)
    for p in por:   # stipiti e architrave in legno
        a,b,h=p[:3];e=.02
        def bx(m,x0,x1,yy0,yy1,g0,g1):K.B(m,*((x0,x1,yy0,yy1,g0,g1) if o=='u' else (g0,g1,yy0,yy1,x0,x1)),size=.6)
        for x0,x1 in((a-.001,a+.03),(b-.03,b+.001)):bx('stip',x0,x1,y0,y0+h,q-th/2-e,q+th/2+e)
        bx('stip',a,b,y0+h-.03,y0+h,q-th/2-e,q+th/2+e)
        for s in(-1,1):
            g=sorted((q+s*(th/2),q+s*(th/2+.02)))
            for x0,x1,yy0,yy1 in((a-.08,a,y0,y0+h+.08),(b,b+.08,y0,y0+h+.08),(a,b,y0+h,y0+h+.08)):bx('stip',x0,x1,yy0,yy1,*g)
        if so and h<2.7:sol(*((a,b,q-th/2,q+th/2) if o=='u' else (q-th/2,q+th/2,a,b)),y0+h,y1)
def anta(o,q,x0,x1,y,fl):   # anta aperta, appoggiata al muro accanto alla porta; q = filo, fl = verso della stanza
    g=sorted((q,q+fl*.04));K.B('stip',*((x0,x1,y+.01,y+2.07,*g) if o=='u' else (*g,y+.01,y+2.07,x0,x1)),size=.8);K.pic('porta',('+' if fl>0 else '-')+('v' if o=='u' else 'u'),x0,x1,y+.02,y+2.06,q+fl*.042)
# terra
tra('v',9.1,0,3.95,0,C0,'matt','mb',[(.55,1.65,2.12)]);tra('u',3.9,7.05,9.05,0,C0,'matt',None);tra('u',5.25,7.05,W,0,C0,None,'matt');tra('v',7.1,3.85,5.3,0,C0,'matt',None);fac('mb',(W,2.0),(W,2.9),0,1.25,(-50,2))
fac('mb',(9.15,2.9),(9.15,3.95),C0,Y,(50,3));sol(9.05,9.15,2.85,3.95,2.8,Y)
fac('mb',(7.15,3.95),(9.15,3.95),0,Y,(8,50));fac('mb',(7.15,5.2),(W,5.2),0,Y,(8,-50));fac('mb',(9.15,2.9),(W,2.9),C0,Y,(9,50))
sol(7.15,W,5.2,5.3,-1,Y);sol(7.15,9.15,3.85,3.95,-1,Y)
# primo piano
tra('u',3.9,0,9.1,Y,C1,None,'mb',[(.45,1.45,2.1),(4.8,6.2,2.2)],so=True)
fac('piab',(0,3.85),(1.75,3.85),Y,C1,(1,-50),[(.45,Y,1.,2.1)]);fac('crema',(1.85,3.85),(9.05,3.85),Y,C1,(5,-50),[(2.95,Y,1.4,2.2)])
tra('v',1.8,0,3.85,Y,C1,'piab','crema');tra('v',9.1,2.85,3.85,Y,C1,'crema','mb');tra('u',2.85,9.1,W,Y,C1,'crema','mb')
tra('u',5.25,0,W,Y,C1,'mb',None,[(3.4,4.4,2.1),(5.8,6.8,2.1)]);fac('azz',(0,5.3),(5.3,5.3),Y,C1,(2,50),[(3.4,Y,1,2.1)]);fac('salvia',(5.4,5.3),(9.4,5.3),Y,C1,(7,50),[(.4,Y,1,2.1)])
tra('v',5.35,5.3,D,Y,C1,'azz','salvia');tra('v',9.45,5.3,D,Y,C1,'salvia',None)
anta('u',5.3,2.38,3.38,Y,1);anta('u',5.3,6.86,7.86,Y,1);anta('v',1.85,2.6,3.6,Y,1) if 0 else None;anta('u',3.85,1.45,1.75,Y,-1) if 0 else None
K.B('stip',.44,.48,Y+.01,Y+2.07,2.86,3.84,size=.8);K.pic('porta','+u',2.86,3.84,Y+.02,Y+2.06,.482);sol(.0,.5,2.9,3.85,Y-.1,Y+2.1)   # porta del bagno aperta verso dentro, accostata
K.B('stip',9.38,9.40,Y,Y+2.12,6.3,7.4,size=.6);K.pic('porta','-u',6.4,7.3,Y+.02,Y+2.06,9.378)   # ripostiglio chiuso
anta('v',9.05,1.72,2.7,0,-1)
# ---------- battiscopa e fascia di smalto della scala
def bat(l):
    for q in l:K.B('batt',*q,size=1.)
b=.015;h=(Y,Y+.09)
bat([(1.85,W,*h,0,b),(1.85,1.85+b,*h,0,3.85),(1.85,4.72,*h,3.85-b,3.85),(6.28,9.05,*h,3.85-b,3.85),(9.05-b,9.05,*h,2.8,3.85),(9.05,W,*h,2.8-b,2.8),(0,b,*h,5.3,D),(0,5.3,*h,D-b,D),(5.3-b,5.3,*h,5.3,D),(0,2.36,*h,5.3,5.3+b),(4.48,5.3,*h,5.3,5.3+b),(5.4,5.4+b,*h,5.3,D),(5.4,9.4,*h,D-b,D),(9.4-b,9.4,*h,7.4,D),(9.4-b,9.4,*h,5.3,6.3),(7.88,9.4,*h,5.3,5.3+b),(5.4,5.72,*h,5.3,5.3+b),
 (0,.37,*h,3.95,3.95+b),(1.53,4.72,*h,3.95,3.95+b),(6.28,7.15,*h,3.95,3.95+b),(0,3.32,*h,5.2-b,5.2),(4.48,5.72,*h,5.2-b,5.2),(6.88,7.15,*h,5.2-b,5.2)])
# ---------- scala: 9 + 9 alzate da 18,3 cm, pedate in pietra, corrimano
al=Y/18
for i in range(9):   # prima rampa, verso il fondo
    y=al*(i+1);v=1.95+.25*i
    if i<8:K.B('pietra',9.15,W,y-.04,y,v-.02,v+.25,size=.4);K.B('alz',9.15,W,y-al,y-.04,v,v+.02,size=.5)
    else:K.B('pietra',9.15,W,y-.04,y,v-.02,5.2,size=.5);K.B('alz',9.15,W,y-al,y-.04,v,v+.02,size=.5)
for i in range(9):
    y=al*(10+i);u=9.15-.25*i
    if i<8:K.B('pietra',u-.25,u+.02,y-.04,y,3.95,5.2,size=.4)
    else:K.B('pietra',u-.16,u+.02,y-.03,y+.004,3.95,5.2,size=.4)
    K.B('alz',u-.02,u,y-al,y-.04,3.95,5.2,size=.5)
def corr(pts):
    K.tb('legnoc',pts,.026,8)
    for i in range(len(pts)-1):
        for t in(.12,.88):
            p=A(pts[i])*(1-t)+A(pts[i+1])*t;w=(p[0]+.05,p[1]-.05,p[2]) if abs(pts[i][0]-W)<.2 and abs(pts[i+1][0]-W)<.2 else (p[0],p[1]-.05,p[2]+.05);K.tb('ferro',[tuple(p),w],.008,4)
corr([(W-.055,.95,1.7),(W-.055,1.03,1.95),(W-.055,2.60,3.95),(W-.055,2.62,5.12)]);corr([(W-.1,2.60,5.145),(9.25,2.62,5.145),(7.15,4.32,5.145),(6.95,4.32,5.145)])
# fascia di smalto grigioverde lungo la scala (a filo muro, segue la rampa)
def smalto(P_,to):K.grid('mvs',[[PT(u,y0+(y1-y0)*t,v) for u,v,y0,y1 in P_] for t in(0,.5,1)],to=PT(to[0],2,to[1]),size=.5)
smalto([(W-.004,v,(v-1.95)/2*1.65-.1,(v-1.95)/2*1.65+1.25) for v in np.linspace(1.95,3.95,6)],(-50,3));smalto([(W-.004,v,1.55,2.9) for v in(3.95,4.6,5.2)],(-50,3))
smalto([(u,5.196,1.65+(9.15-u)/2*1.65-.1,1.65+(9.15-u)/2*1.65+1.25) for u in np.linspace(9.15,7.15,6)],(8,-50));smalto([(u,5.196,1.55,2.9) for u in(W,9.8,9.15)],(8,-50));smalto([(u,3.954,1.65+(9.15-u)/2*1.65-.1,1.65+(9.15-u)/2*1.65+1.25) for u in np.linspace(9.15,7.15,6)],(8,50))
smalto([(9.154,v,-.0 if v<1.95 else (v-1.95)/2*1.65-.1,1.25 if v<1.95 else (v-1.95)/2*1.65+1.25) for v in(1.68,1.95,2.45,2.95,3.45,3.95)],(50,3));smalto([(9.154,v,0,1.25) for v in(0,.52)],(50,3))
for q in((0,1.95,0),):K.B('batt',W-b,W,0,.09,0,1.95)
# ringhiera in cima alla scala
# ---------- finestre viste da dentro: spallette, telaio, vetro quasi invisibile, davanzale, tende
def fin(l,a,y,w,h,ten):
    su=y>3.4
    for aa in(a,a+w):
        c=[P2(l,aa,yy,dd) for yy,dd in((y,0),(y,-.12),(y+h,-.12),(y+h,0))];K.quad('spal' if su else 'spalm',*c,to=P2(l,a+w/2,y+h/2,-.05),size=.5)
    for yy in(y,y+h):K.quad('spal' if su else 'spalm',P2(l,a,yy,0),P2(l,a+w,yy,0),P2(l,a+w,yy,-.12),P2(l,a,yy,-.12),to=P2(l,a+w/2,y+h/2,-.05),size=.5)
    K.L2('pietra',l,a-.05,a+w+.05,y-.035,y,-.11,.07 if su else .03,size=.4)
    t=.05;tm='telb'
    for q in((a,a+w,y,y+t),(a,a+w,y+h-t,y+h),(a,a+t,y,y+h),(a+w-t,a+w,y,y+h))+(((a+w/2-.03,a+w/2+.03,y,y+h),) if w>.65 else ())+(((a,a+w,y+h*.68,y+h*.68+.03),) if h>1.1 else ()):K.L2(tm,l,*q,-.15,-.09)
    if w>.65 and su:K.L2('ottone',l,a+w/2-.012,a+w/2+.012,y+h*.42,y+h*.42+.12,-.09,-.07)
    p=[P2(l,a+t,y+t,-.12),P2(l,a+w-t,y+t,-.12),P2(l,a+w-t,y+h-t,-.12),P2(l,a+t,y+h-t,-.12)];V.quad('vetro',*p,to=P2(l,a+w/2,y+h/2,5));
    if ten:   # tende ai lati su un bastone
        mt,lu=ten;K.tube('ferro',[P2(l,a-.28,y+h+.14,.1),P2(l,a+w+.28,y+h+.14,.1)],.012,6)
        for s in(-1,1):
            x0=a-.24 if s<0 else a+w+.24;x1=x0-s*.34;G=[];G2=[]
            for i in range(6):
                f=i/5;r=[];nip=1-.35*math.sin(math.pi*min(1,f*1.25))*.6
                for j in range(15):
                    q=j/14;xx=x0+(x1-x0)*q*nip;r.append(P2(l,xx,y+h+.13-lu*f,.09+.035*math.sin(q*22)))
                G.append(r)
            K.grid(mt,G,size=9,to=P2(l,a+w/2,y,50));K.grid(mt,G,size=9,to=P2(l,a+w/2,y,-50))
TEN={2:0}
for l,a,y,w,h in WIN:
    ten=None
    if y>4.1 and w>.9 and h>1.3:ten=('tend1',1.75) if l=='F' else ('tend2',1.75) if a<5 else None
    if l=='F' and w<.8 and y>4:ten=None
    fin(l,a,y,w,h,ten)
# ================= MAGAZZINO
for u in(1.05,2.7,4.35,6.0,):K.B('trave',u,u+.18,2.78,C0,0,D,size=.6)
for u in(7.65,):K.B('trave',u,u+.18,2.78,C0,0,3.85,size=.6);K.B('trave',u,u+.18,2.78,C0,5.3,D,size=.6)
K.B('trave',9.3,9.48,2.78,C0,5.3,D,size=.6)
# portone da dentro
a,bb,hh=POR;K.B('spalm',a,a,0,hh,-.18,0)
for s in(-1,1):
    m=(a+bb)/2;x0,x1=(a,m-.006) if s<0 else (m+.006,bb)
    for k in range(7):K.B('verdel',x0+(x1-x0)*k/7,x0+(x1-x0)*(k+1)/7-.007,.04,hh-.02,-.17,-.13,size=.6)
    for yy in(.2,1.2,2.2):K.B('verdes',x0+.02,x1-.02,yy,yy+.13,-.13,-.09,size=.5)
    n=10;K.xf=None
    K.tb('verdes',[(x0+.1 if s<0 else x1-.1,.34,-.105),(x1-.1 if s<0 else x0+.1,1.2,-.105)],.05,4)
K.B('ferro',a+.35,bb-.35,1.05,1.11,-.09,-.055)
for x in(a+.6,bb-.6):K.B('ferro',x-.03,x+.03,.98,1.18,-.10,-.045)
for aa in(a,bb):K.quad('spalm',PT(aa,0,0),PT(aa,0,-.18),PT(aa,hh,-.18),PT(aa,hh,0),to=PT(4,1,-.1),size=.5)
K.quad('spalm',PT(a,hh,0),PT(bb,hh,0),PT(bb,hh,-.18),PT(a,hh,-.18),to=PT(4,0,-.1),size=.5);K.quad('cemento',PT(a,.002,0),PT(bb,.002,0),PT(bb,.002,-.18),PT(a,.002,-.18),to=PT(4,9,-.1),size=.5)
fac('matt',(9.05,0),(9.05,.001),0,.01,(0,0)) if 0 else None
# porta dell'appartamento da dentro
a,bb,hh=POD
for aa in(a,bb):K.quad('spal',PT(aa,0,0),PT(aa,0,-.13),PT(aa,hh,-.13),PT(aa,hh,0),to=PT(9.7,1,-.1),size=.5)
K.quad('spal',PT(a,hh,0),PT(bb,hh,0),PT(bb,hh,-.13),PT(a,hh,-.13),to=PT(9.7,0,-.1),size=.5);K.quad('pietra',PT(a,.092,0),PT(bb,.092,0),PT(bb,.092,-.2),PT(a,.092,-.2),to=PT(9.7,9,0),size=.5) if 0 else None
K.B('verdel',a,bb,0,2.13,-.17,-.13,size=.6)
for y0,y1 in((.25,.9),(1.05,1.95)):
    for q in((a+.16,a+.2,y0,y1),(bb-.2,bb-.16,y0,y1),(a+.16,bb-.16,y0,y0+.04),(a+.16,bb-.16,y1-.04,y1)):K.B('verdes',*q,-.13,-.11)
K.B('ottone',a+.09,a+.13,.98,1.14,-.13,-.10);K.B('telv',a,bb,2.13,2.2,-.18,-.12);V.quad('vetro',PT(a,2.2,-.15),PT(bb,2.2,-.15),PT(bb,hh,-.15),PT(a,hh,-.15),to=PT(9.7,2,9))
for k in range(1,3):K.B('telv',a+k*(bb-a)/3-.02,a+k*(bb-a)/3+.02,2.2,hh,-.17,-.13)
K.B('zerb',9.42,10.12,0,.014,.18,.66)
K.pic('quadroel','+u',.16,.44,1.5,1.85,9.152);K.pic('inter','+u',.06,.13,1.12,1.19,9.156)
# banco da lavoro a sinistra
K.B('legno',0,.72,.86,.93,1.0,3.6,size=.3)
for v in(1.06,3.42):
    for u in(.05,.6):K.B('legnos',u,u+.09,0,.86,v,v+.12,size=.4)
K.B('legnos',.05,.66,.22,.26,1.06,3.54,size=.4);K.B('legnos',.05,.09,.7,.86,1.06,3.54,size=.4);K.B('legnos',.62,.66,.74,.86,1.06,3.54,size=.4)
sol(0,.72,1.0,3.6,-1,.95);K.pic('attrezzi','+u',1.25,3.35,1.2,2.2,.03);K.B('legnos',0,.026,1.17,2.23,1.22,3.38,size=.5)
# morsa, cassetta degli attrezzi, barattoli, trapano, lampada
K.B('verdeo',.42,.66,.93,1.05,1.12,1.3);K.B('ferro',.3,.8,1.02,1.12,1.16,1.26);K.B('ferro',.52,.60,1.0,1.2,1.10,1.32);K.tb('ferro',[(.8,1.06,1.21),(.95,1.06,1.21)],.014,6);K.tb('ferro',[(.94,1.06,1.10),(.94,1.06,1.32)],.009,5)
K.B('rosso',.18,.46,.93,1.10,2.0,2.5);K.B('rossos',.17,.47,1.10,1.16,1.99,2.51);K.tb('ferro',[(.32,1.16,2.12),(.32,1.23,2.14),(.32,1.23,2.36),(.32,1.16,2.38)],.010,5)
K.pic('lattine','+u',2.68,3.3,.93,1.24,.14);K.B('c4',.0,.13,.93,1.2,2.7,3.28)
for k,(v,c) in enumerate(((2.75,'c1'),(2.92,'c5'),(3.1,'c4'))):K.cyl(c,.36,v,[(0,.93),(.05,.93),(.05,1.05),(.0,1.06)],10)
K.cus('c5',.38,.60,.95,1.12,3.28,3.36,.5,8,4);K.B('c5',.42,.50,.93,1.02,3.3,3.36)
for v in(1.4,2.6):K.B('cass',.12,.6,.28,.52,v,v+.55,size=.4);K.B('buio',.16,.56,.50,.525,v+.03,v+.52)
# scaffale in fondo a sinistra
def scaff(u0,u1,v0,v1,ys,h):
    for u in(u0,u1-.04):
        for v in(v0,v1-.04):K.B('grigiom',u,u+.04,0,h,v,v+.04)
    for y in ys:K.B('legno',u0,u1,y,y+.035,v0,v1,size=.4)
    sol(u0,u1,v0,v1,-1,h)
scaff(.25,3.85,7.9,8.36,(.14,.62,1.10,1.58),1.94)
r=R
def sc(y,items):
    x=.32
    for t in items:
        w_=t[1]
        if t[0]=='box':K.B(t[2],x,x+w_,y,y+t[3],7.96,8.3,size=.5);K.B('nastro',x+w_*.44,x+w_*.56,y+t[3],y+t[3]+.002,7.96,8.3) if t[2]=='carton' else None
        elif t[0]=='lat':K.cyl(t[2],x+w_/2,8.1,[(0,y),(w_/2,y),(w_/2,y+t[3]),(w_/2-.012,y+t[3]+.004),(0,y+t[3]+.004)],12)
        elif t[0]=='pic':K.B('c4',x,x+w_,y,y+t[3],8.12,8.3);K.pic(t[2],'-v',x,x+w_,y,y+t[3],8.118)
        elif t[0]=='para':K.cus(t[2],x,x+w_,y,y+.2,8.0,8.2,.55,8,6)
        x+=w_+t[4] if len(t)>4 else w_+.05
sc(.175,[('box',.62,'carton',.36),('box',.45,'cass',.28),('lat',.3,'c2',.34),('lat',.3,'c2',.34),('box',.7,'carton',.30),('box',.5,'c4',.32)])
sc(.655,[('lat',.2,'c1',.24),('lat',.2,'c5',.24),('lat',.2,'c4',.24),('pic',.6,'lattine',.38),('box',.5,'rosso',.26),('para',.6,'para'),('box',.5,'carton',.34)])
sc(1.135,[('box',.5,'blub',.3),('box',.42,'c4',.22)])   # il resto del ripiano è vuoto (posto per oggetti)
sc(1.615,[('box',.55,'carton',.26),('para',.62,'arancio'),('para',.62,'arancio'),('box',.4,'carton',.2),('lat',.2,'c3',.2)])
PTV+=[('ripiano del magazzino',2.6,1.135,8.13,180,'ripiano'),('parete del magazzino',.02,1.7,4.7,90,'parete')]
# cavalletti per i motori (il motore lo mette il gioco)
CAV=[(5.0,7.62),(6.15,7.62),(7.3,7.62),(8.45,7.62)]
for u,v in CAV:
    for s in(-1,1):
        K.tb('rossom',[(u+s*.30,.05,v-.42),(u+s*.10,.92,v+.04),(u+s*.30,.05,v+.42)],.02,6);K.cyl('gomma',u+s*.30,v-.42,[(.0,0),(.05,.0),(.05,.05),(0,.055)],8);K.cyl('gomma',u+s*.30,v+.42,[(.0,0),(.05,.0),(.05,.05),(0,.055)],8);K.tb('rossom',[(u+s*.27,.18,v-.36),(u+s*.27,.18,v+.36)],.014,6)
    K.B('legno',u-.2,u+.2,.72,1.0,v+.0,v+.05,size=.4);K.tb('rossom',[(u-.28,.2,v),(u+.28,.2,v)],.014,6);sol(u-.33,u+.33,v-.45,v+.48,-1,1.0)
# taniche, remi, cime, parabordi, carrello
def tan(u,v,m,h=.36,w=.32,d=.17,ry=0):
    K.cus(m,u-w/2,u+w/2,0.,h,v-d/2,v+d/2,.22,8,6);K.tb(m,[(u-.09,h-.02,v),(u-.09,h+.05,v),(u+.05,h+.05,v),(u+.05,h-.02,v)],.017,6);K.cyl('buio',u+.10,v,[(0,h-.02),(.03,h-.02),(.03,h+.035),(0,h+.04)],8)
for u,v,m in((.32,3.95,'rossot'),(.32,4.18,'rossot'),(.72,3.98,'verdet'),(.30,5.35,'rossot'),(.66,5.30,'blut')):tan(u,v,m)
sol(0,.92,3.62,4.32,-1,.45);sol(0,.86,5.18,5.48,-1,.45)
K.cyl('blub',.5,6.0,[(0,0),(.27,0),(.29,.02),(.28,.3),(.295,.31),(.28,.32),(.28,.58),(.29,.6),(.27,.62),(0,.6)],16);K.cyl('buio',.4,6.1,[(0,.6),(.03,.6),(.03,.64),(0,.645)],8);sol(.2,.8,5.7,6.3,-1,.65)
def remo(u,lean,h=2.55,m='legnoc'):
    v0,v1=3.55,3.80;K.tb(m,[(u,.02,v0),(u+lean,h,v1)],.021,7);p=lambda t,du:(u+lean*t+du,.02+(h-.02)*t,v0+(v1-v0)*t-.012);G=[[PT(*p(t,-w)),PT(*p(t,0)),PT(*p(t,w))] for t,w in((.0,.035),(.03,.062),(.2,.06),(.3,.03),(.34,.012))];K.grid(m,G,size=9,to=PT(u,1,-50));K.grid('remor',[[ (q[0],q[1],q[2]+.0) for q in g] for g in G[:3]],size=9,to=PT(u,1,50));K.tb('remor',[p(.30,0),p(.345,0)],.024,7)
for k in range(4):remo(7.35+k*.2,.03*(k-1.5))
sol(7.15,8.2,3.42,3.86,-1,2.6)
for y in(1.95,):K.B('legnos',7.2,8.15,y,y+.07,3.80,3.85,size=.4);[K.B('legnos',7.24+k*.2,7.27+k*.2,y,y+.07,3.70,3.80) for k in range(5)]
def cima(v,y,m,rr=.17):   # rotolo appeso alla parete u = 7,05
    K.tb('ferro',[(7.05,y+rr+.03,v),(6.95,y+rr+.03,v),(6.94,y+rr+.07,v)],.009,5)
    for k in range(4):q=rr*(1-.04*k);K.tb(m,[(7.0-.022*k,y+q*1.15*math.cos(t),v+q*.78*math.sin(t)) for t in np.linspace(0,2*math.pi,19)],.013,5)
    K.tb(m,[(6.95,y+rr*.9,v-.04),(6.93,y,v),(6.95,y-rr*.9,v+.03)],.016,5)
cima(4.12,1.75,'corda');cima(4.55,1.78,'cordab',.19);cima(4.98,1.74,'corda',.16)
for v,m in((4.2,'para'),(4.45,'parab'),(4.95,'para')):K.cus(m,6.84,7.02,.62,1.18,v-.09,v+.09,.55,10,8);K.tb('cordab',[(6.93,1.17,v),(7.0,1.42,v)],.006,4)
sol(6.82,7.05,4.0,5.15,.5,1.3)
u,v=9.75,6.75   # carrello a mano
for s in(-1,1):
    K.tb('blum',[(u+s*.2,.16,v+.05),(u+s*.2,1.15,v+.34),(u+s*.12,1.22,v+.42)],.017,6);K.xf=T3(*PT(u+s*.27,.15,v+.12),rz=math.pi/2);K.lathe('gomma',0,0,[(0,-.035),(.1,-.035),(.145,-.03),(.15,0),(.145,.03),(.1,.035),(0,.035)],16);K.lathe('grigiom',0,0,[(0,-.04),(.06,-.04),(.06,.04),(0,.04)],10);K.xf=None
for y in(.35,.65,.95):K.tb('blum',[(u-.2,y,v+.05+(y-.16)*.29),(u+.2,y,v+.05+(y-.16)*.29)],.013,6)
K.B('blum',u-.22,u+.22,.03,.045,v-.28,v+.08);K.B('carton',u-.2,u+.2,.05,.38,v-.26,v+.04,size=.4);K.B('carton',u-.17,u+.17,.38,.62,v-.22,v+.06,size=.4);sol(9.42,10.1,6.42,7.2,-1,1.1)
K.cyl('rosso',8.88,.22,[(0,.35),(.08,.35),(.085,.4),(.085,.8),(.05,.88),(.025,.9),(.025,.95),(0,.96)],12);K.pic('est','+v',8.72,9.02,1.15,1.25,.012);K.tb('buio',[(8.88,.93,.22),(8.80,.9,.24),(8.79,.6,.27)],.012,5)
K.pic('regata','+v',1.95,2.4,1.35,1.98,.012);K.pic('presa','+u',.55,.63,1.05,1.13,.012) if 0 else None;K.pic('presa','+v',5.7,5.78,1.05,1.13,.012);K.pic('inter','+v',5.82,5.9,1.05,1.13,.012)
K.tb('grigiom',[(5.8,1.13,.02),(5.8,2.9,.02),(5.8,2.93,1.9)],.010,5)
NEON=[(2.0,2.3),(5.1,2.3),(2.0,6.1),(5.1,6.1),(8.5,6.6)]
for u,v in NEON:K.B('grigiom',u-.65,u+.65,2.9,2.96,v-.06,v+.06);K.B('neon',u-.62,u+.62,2.855,2.9,v-.022,v+.022);K.tb('ferro',[(u-.5,2.96,v),(u-.5,3.0,v)],.006,4);K.tb('ferro',[(u+.5,2.96,v),(u+.5,3.0,v)],.006,4)
PTV+=[('parete verso il portone',6.2,1.9,.02,0,'parete'),('angolo del magazzino',9.9,0,7.95,180,'terra'),('centro del magazzino',3.4,0,4.6,0,'terra')]
# ================= APPARTAMENTO
def presa(f,a,d,n='presa',y=None):K.pic(n,f,a,a+.085,Y+(y or .28),Y+(y or .28)+.085,d)
def radi(f,a,w_,d):   # radiatore a colonne
    n=int(w_/.075)
    for k in range(n):
        q=a+k*.075;g=sorted((d*1.,d+(.12 if f[0]=='+' else -.12)))
        g=[g[0]+(.03 if f[0]=='+' else 0),g[1]-(0 if f[0]=='+' else .03)]
        (K.cus('radi',q,q+.062,Y+.13,Y+.72,*g,.5,8,5) if f[1]=='v' else K.cus('radi',*g,Y+.13,Y+.72,q,q+.062,.5,8,5))
def cornice(n,f,a0,a1,y0,y1,d,m='legnoc',e=.03,p=.022):
    s=1 if f[0]=='+' else -1;g=sorted((d,d+s*p));bx=lambda x0,x1,yy0,yy1:K.B(m,x0,x1,yy0,yy1,*g) if f[1]=='v' else K.B(m,*g,yy0,yy1,x0,x1)
    for q in((a0-e,a0,y0-e,y1+e),(a1,a1+e,y0-e,y1+e),(a0,a1,y0-e,y0),(a0,a1,y1,y1+e)):bx(*q)
    K.pic(n,f,a0,a1,y0,y1,d+s*.008)
def lampa(u,v,y,tipo):
    K.cyl('ottone',u,v,[(0,C1),(.05,C1),(.05,C1-.03),(0,C1-.035)][::-1],10);K.tb('ferro',[(u,C1,v),(u,y+.1,v)],.006,4)
    if tipo=='murano':
        K.cyl('ottone',u,v,[(0,y-.06),(.03,y-.04),(.045,y),(.02,y+.05),(.03,y+.09),(0,y+.12)],10)
        for k in range(5):
            t=k*2*math.pi/5+.3;c,s=math.cos(t),math.sin(t);K.tb('vetrom',[(u+.03*c,y,v+.03*s),(u+.12*c,y-.05,v+.12*s),(u+.21*c,y-.01,v+.21*s),(u+.23*c,y+.05,v+.23*s)],.011,6);K.cyl('paral',u+.23*c,v+.23*s,[(.012,y+.05),(.04,y+.07),(.055,y+.12),(.065,y+.155)],10);K.cyl('lampad',u+.23*c,v+.23*s,[(0,y+.07),(.028,y+.10),(.02,y+.14),(0,y+.15)],8)
    else:
        K.cyl('paral',u,v,[(.17,y-.07),(.16,y),(.09,y+.08),(.03,y+.10),(0,y+.10)],16);K.cyl('parali',u,v,[(.165,y-.068),(.155,y),(.09,y+.07),(0,y+.08)][::-1],16);K.cyl('lampad',u,v,[(0,y-.05),(.04,y-.02),(.03,y+.03),(0,y+.05)],10)
# --- soggiorno: divano, tv, tappeto, libreria, quadri
K.pic('tappeto','su',2.35,3.95,.75,2.65,Y+.012)
K.xf=T3(0,0,.1)
K.B('divs',3.92,4.86,Y+.08,Y+.30,.66,2.64,size=.5)
for v0,v1 in((.86,1.64),(1.66,2.44)):K.cus('div',3.86,4.62,Y+.28,Y+.47,v0,v1,.28,10,6);K.cus('div',4.50,4.80,Y+.40,Y+.86,v0,v1,.32,10,6)
for v0,v1 in((.60,.86),(2.44,2.70)):K.cus('divs',3.88,4.88,Y+.06,Y+.62,v0,v1,.25,10,6)
K.cus('divs',4.70,4.90,Y+.06,Y+.80,.62,2.68,.2,10,6);K.cus('cusr',4.30,4.52,Y+.46,Y+.82,.92,1.28,.45,10,6);K.cus('cusb',4.30,4.52,Y+.46,Y+.80,2.05,2.4,.45,10,6)
for u in(3.98,4.78):
    for v in(.72,2.55):K.B('legnos',u,u+.05,Y,Y+.08,v,v+.05)
sol(3.86,4.92,.50,2.60,Y-.1,Y+.85)
K.xf=None
K.B('legnoc',1.86,2.28,Y+.08,Y+.46,.75,2.65,size=.4);K.B('legno',1.86,2.30,Y+.46,Y+.49,.73,2.67,size=.4);[K.B('buio',2.279,2.281,Y+.11,Y+.43,v,v+.006) for v in(1.38,2.01)];[K.B('ottone',2.28,2.295,Y+.27,Y+.29,v,v+.1) for v in(1.25,1.45,2.05)];[K.B('legnos',u,u+.05,Y,Y+.08,v,v+.05) for u in(1.9,2.2) for v in(.8,2.55)];sol(1.85,2.30,.73,2.67,Y-.1,Y+.5)
K.B('buio',1.98,2.03,Y+.56,Y+1.17,1.2,2.24);K.pic('tv','+u',1.22,2.22,Y+.585,Y+1.15,2.032);K.B('buio',1.93,2.12,Y+.49,Y+.505,1.52,1.92);K.B('buio',1.98,2.01,Y+.5,Y+.58,1.67,1.77)
K.cyl('cotto',2.05,.92,[(0,Y+.49),(.05,Y+.49),(.07,Y+.60),(.075,Y+.61),(.06,Y+.61),(0,Y+.60)],10)
def foglie(u,y,v,r_,n):
    for k in range(n):
        t=R.uniform(0,6.28);L=R.uniform(.5,1)*r_;e=R.uniform(.35,1.2);dx,dz=math.cos(t),math.sin(t);w_=.05*r_/.3;G=[]
        for s,wd in((0,.1),(.35,1),(.7,.8),(1,.02)):
            c=(u+dx*L*math.cos(e)*s,y+L*(math.sin(e)*s-.35*s*s),v+dz*L*math.cos(e)*s);G.append([PT(c[0]-dz*w_*wd,c[1],c[2]+dx*w_*wd),PT(c[0],c[1]-.012*wd,c[2]),PT(c[0]+dz*w_*wd,c[1],c[2]-dx*w_*wd)])
        m=['foglia','foglia2'][k%2];K.grid(m,G,size=9,to=PT(u,99,v));K.grid(m,G,size=9,to=PT(u,-99,v))
foglie(2.05,Y+.6,.92,.26,16)
cornice('q0','+u',1.02,1.72,Y+1.45,Y+1.96,1.852);cornice('q2','+u',1.95,2.4,Y+1.5,Y+1.83,1.852)
# vaso grande e lampada da terra
K.cyl('cotto',2.2,.36,[(0,Y),(.13,Y),(.19,Y+.32),(.2,Y+.33),(.2,Y+.37),(.17,Y+.37),(.16,Y+.33),(0,Y+.33)],14);foglie(2.2,Y+.36,.36,.72,26);sol(2.0,2.4,.16,.56,Y-.1,Y+.6)
K.cyl('ferro',4.55,.32,[(0,Y),(.13,Y),(.13,Y+.02),(.012,Y+.03),(.012,Y+1.45),(0,Y+1.45)],12);K.cyl('paral',4.55,.32,[(.17,Y+1.36),(.11,Y+1.64)],16);K.cyl('parali',4.55,.32,[(.11,Y+1.64),(.168,Y+1.36)],16);sol(4.42,4.68,.19,.45,Y-.1,Y+1.4)
# mensola con libri sulla parete del corridoio
K.B('legno',2.3,3.9,Y+1.3,Y+1.33,3.60,3.85,size=.4);K.pic('libri','-v',2.35,3.1,Y+1.33,Y+1.62,3.66);K.B('c4',2.35,3.1,Y+1.33,Y+1.62,3.665,3.84);cornice('ritratto','-v',3.3,3.46,Y+1.36,Y+1.58,3.70,'ottone',.012,.01)
PTV+=[('mensola del soggiorno',3.7,Y+1.33,3.72,180,'ripiano'),('parete sopra la mensola',3.1,Y+2.05,3.84,180,'parete'),('mobile della TV',2.1,Y+.49,2.42,90,'ripiano')]
radi('+v',3.0,.95,0);radi('+v',5.8,.95,0)
# tavolo e quattro sedie
K.xf=T3(0,0,.06)
K.B('legno',6.62,7.52,Y+.72,Y+.755,.62,2.02,size=.3);K.B('legnos',6.70,7.44,Y+.63,Y+.72,.70,1.94,size=.5)
for u in(6.68,7.40):
    for v in(.68,1.90):K.cyl('legno',u+.03,v+.03,[(0,Y),(.022,Y),(.03,Y+.1),(.024,Y+.2),(.036,Y+.45),(.036,Y+.72),(0,Y+.72)],8)
sol(6.62,7.52,.56,1.96,Y-.1,Y+.76)
def sedia(u,v,s):   # s = +1: schienale verso u maggiori
    b=.2
    for du in(-b,b):
        for dv in(-b,b):bk=du*s>0;K.B('legno',u+du-.018,u+du+.018,Y,Y+(.92 if bk else .44),v+dv-.018,v+dv+.018)
    K.B('paglia',u-b-.02,u+b+.02,Y+.43,Y+.465,v-b-.02,v+b+.02,size=.2);[K.B('legno',u+s*b-.010,u+s*b+.010,Y+yy,Y+yy+.06,v-b,v+b) for yy in(.58,.70,.82)];[K.B('legno',u-b,u+b,Y+.2,Y+.22,v+dv-.01,v+dv+.01) for dv in(-b,b)]
    sol(u-.22,u+.22,v-.28,v+.16,Y-.1,Y+.9)
sedia(6.42,.98,-1);sedia(6.42,1.66,-1);sedia(7.72,.98,1);sedia(7.72,1.66,1)
K.cyl('cera',7.07,1.32,[(0,Y+.757),(.10,Y+.757),(.17,Y+.82),(.175,Y+.83),(.16,Y+.825),(.09,Y+.775),(0,Y+.77)],16)
for k,(du,dv,m) in enumerate(((.04,.02,'arancio'),(-.05,.03,'arancio'),(.0,-.05,'limone'),(.03,.07,'mela'))):K.cus(m,7.07+du-.04,7.07+du+.04,Y+.79,Y+.87,1.32+dv-.04,1.32+dv+.04,1.,8,6)
K.xf=None
# --- cucina: L lungo il muro a destra e il tramezzo
K.pav=None
def mob(u0,u1,v0,v1,f,ante,cass=()):   # mobile basso con ante crema
    s={'-u':(-1,0),'-v':(0,-1)}[f];K.B('mobz',u0+(.05 if f=='-u' else 0),u1,Y,Y+.1,v0+(.05 if f=='-v' else 0),v1);K.B('mob',u0,u1,Y+.1,Y+.86,v0,v1,size=.5)
    for a,b_,y0,y1 in ante:
        e=.006
        if f=='-u':K.B('ante',u0-.018,u0,Y+y0,Y+y1,a+e,b_-e);K.B('ottone',u0-.035,u0-.018,Y+y1-.07,Y+y1-.05,(a+b_)/2-.05,(a+b_)/2+.05)
        else:K.B('ante',a+e,b_-e,Y+y0,Y+y1,v0-.018,v0);K.B('ottone',(a+b_)/2-.05,(a+b_)/2+.05,Y+y1-.07,Y+y1-.05,v0-.035,v0-.018)
mob(9.8,W,.0,1.92,'-u',[(.02,.5,.12,.84),(.5,.96,.12,.84),(.96,1.44,.12,.84),(1.44,1.92,.66,.84),(1.44,1.92,.4,.64),(1.44,1.92,.12,.38)])
K.B('marmo',9.76,W,Y+.86,Y+.90,0,1.92,size=.3);K.B('marmo',9.76,W,Y+.86,Y+.90,2.50,2.8,size=.3);mob(9.8,W,2.5,2.8,'-u',[(2.51,2.79,.12,.84)])
K.B('grigioc',9.8,W,Y+.05,Y+.89,1.93,2.49);K.pic('forno','-u',1.94,2.48,Y+.12,Y+.80,9.795);K.pic('fuochi','su',9.82,10.36,1.95,2.47,Y+.893);K.tb('acciaio',[(9.77,Y+.62,2.0),(9.77,Y+.62,2.42)],.010,5)
sol(9.76,W,0,2.8,Y-.1,Y+.95)
# lavello sotto la finestra, rubinetto, piastrelle, pensili e cappa
K.B('acciaio',9.92,10.30,Y+.892,Y+.906,1.0,1.55);K.B('acciaios',9.96,10.26,Y+.905,Y+.9075,1.04,1.51);K.tb('acciaio',[(10.33,Y+.9,1.27),(10.33,Y+1.12,1.27),(10.27,Y+1.17,1.27),(10.16,Y+1.14,1.27)],.012,6)
fac('piaz',(W-.006,0),(W-.006,2.8),Y+.90,Y+1.17,(-50,1));fac('piaz',(W-.006,1.92),(W-.006,2.8),Y+1.17,Y+1.62,(-50,1));fac('piaz',(W-.006,0),(W-.006,.92),Y+1.17,Y+1.42,(-50,1))
K.B('mob',10.05,W,Y+1.42,Y+2.1,.02,.86,size=.5);[K.B('ante',10.032,10.05,Y+1.43,Y+2.09,a,a+.41) for a in(.03,.445)];[K.B('ottone',10.015,10.032,Y+1.48,Y+1.50,a,a+.09) for a in(.32,.47)]
K.quad('acciaio',PT(9.95,Y+1.62,1.93),PT(9.95,Y+1.62,2.49),PT(10.2,Y+1.95,2.33),PT(10.2,Y+1.95,2.09),to=PT(0,Y+2,2.2));K.quad('acciaio',PT(9.95,Y+1.62,1.93),PT(W,Y+1.62,1.93),PT(W,Y+1.95,2.09),PT(10.2,Y+1.95,2.09),to=PT(10,Y+1.7,-9));K.quad('acciaio',PT(9.95,Y+1.62,2.49),PT(W,Y+1.62,2.49),PT(W,Y+1.95,2.33),PT(10.2,Y+1.95,2.33),to=PT(10,Y+1.7,19));K.B('acciaio',9.95,W,Y+1.56,Y+1.62,1.93,2.49);K.B('acciaio',10.2,W,Y+1.95,C1,2.09,2.33)
K.cyl('mokag',10.02,2.10,[(0,Y+.90),(.05,Y+.90),(.042,Y+.98),(.034,Y+1.0),(.045,Y+1.09),(.0,Y+1.115)],8);K.cyl('rosso',10.12,2.35,[(0,Y+.9),(.09,Y+.9),(.095,Y+1.02),(.1,Y+1.03),(0,Y+1.05)],14);K.tb('buio',[(10.03,Y+1.0,2.35),(9.9,Y+1.02,2.35)],.012,5)
for k,m in enumerate(('c1','c3','c4')):K.cyl(m,10.27,.22+k*.15,[(0,Y+.9),(.05,Y+.9),(.05,Y+1.03+.02*k),(0,Y+1.05+.02*k)],10)
K.B('legno',10.02,10.3,Y+.90,Y+.92,.66,.9);PTV+=[('piano della cucina',10.05,Y+.90,1.72,270,'ripiano')]
# frigorifero e dispensa sul tramezzo
K.cus('bianco',8.38,9.0,Y+.02,Y+1.78,3.22,3.84,.12,10,6);K.B('grigioc',8.40,8.98,Y+1.18,Y+1.19,3.215,3.23);K.B('grigioc',8.43,8.455,Y+.75,Y+1.1,3.19,3.22);K.B('grigioc',8.43,8.455,Y+1.25,Y+1.5,3.19,3.22);K.pic('cal','-v',8.6,8.78,Y+1.33,Y+1.58,3.214);sol(8.36,9.05,3.2,3.85,Y-.1,Y+1.8)
mob(7.42,8.34,3.27,3.85,'-v',[(7.43,7.88,.12,.84),(7.88,8.33,.12,.84)]);K.B('marmo',7.39,8.36,Y+.86,Y+.90,3.23,3.85,size=.3);sol(7.39,8.36,3.23,3.85,Y-.1,Y+.95);fac('piaz',(7.39,3.844),(8.36,3.844),Y+.90,Y+1.42,(8,-50))
K.B('mob',7.42,8.34,Y+1.42,Y+2.1,3.52,3.85,size=.5);[K.B('ante',a,a+.445,Y+1.43,Y+2.09,3.502,3.52) for a in(7.43,7.885)]
K.B('buio',7.52,7.98,Y+.90,Y+1.18,3.42,3.80);K.B('grigioc',7.54,7.84,Y+.93,Y+1.15,3.41,3.42)   # microonde
K.cyl('bianco',8.18,3.6,[(0,Y+.9),(.06,Y+.9),(.075,Y+1.05),(.07,Y+1.12),(0,Y+1.13)],10)
lampa(7.07,1.32,5.25,'murano');lampa(3.1,1.9,5.35,'murano')
for f,a,d in(('+u',2.75,1.853),('-v',4.45,3.847),('+v',7.6,.003)):presa(f,a,d)
presa('-v',6.36,3.847,'inter',1.12);presa('-v',7.25,3.838,'presa',1.05)
# --- corridoio: attaccapanni, scarpe, quadri
K.B('legno',0,.03,Y+1.55,Y+1.68,4.05,5.1,size=.4);[K.tb('ottone',[(.03,Y+1.62,v),(.09,Y+1.60,v),(.10,Y+1.65,v)],.009,5) for v in(4.15,4.4,4.65,4.9)]
def giacca(v,m,h_=.85,w_=.40):
    G=[]
    for i,(s,k) in enumerate(((0,.18),(.06,.55),(.14,.95),(.5,1.0),(1,1.06))):
        G.append([PT(.05+.09*math.sin(math.pi*t)*(.5+.5*min(1,s*6))+.012*math.sin(t*19),Y+1.62-h_*s,v+(t-.5)*w_*k) for t in np.linspace(0,1,9)])
    K.grid(m,G,size=9,to=PT(50,Y+1,v));
giacca(4.17,'giac1');giacca(4.62,'giac2',.72,.38);giacca(4.93,'giac3',.95,.32)
K.B('legnoc',0,.30,Y+.02,Y+.05,4.08,5.08,size=.4);K.B('legnoc',0,.30,Y+.25,Y+.28,4.08,5.08,size=.4);[K.B('legnoc',0,.30,Y,Y+.44,v,v+.03) for v in(4.06,5.07)];K.B('legno',0,.31,Y+.43,Y+.46,4.05,5.11,size=.4)
def scarpa(y,v,m,s=1):
    for dv in(-.055,.055):K.cus(m,.04,.27*s+.03,y,y+.055,v+dv-.042,v+dv+.042,.55,8,4);K.cus(m,.04,.15,y+.02,y+.115,v+dv-.038,v+dv+.038,.55,8,4)
for y,v,m in((.05,4.25,'giac1'),(.05,4.52,'rosso'),(.05,4.8,'buio'),(.28,4.25,'bianco'),(.28,4.55,'blub'),(.28,4.86,'cotto')):scarpa(Y+y,v,m)
sol(0,.33,4.03,5.13,Y-.1,Y+1.7)
cornice('q1','+v',2.3,2.95,Y+1.32,Y+1.8,3.952);cornice('regata','+v',3.5,3.84,Y+1.28,Y+1.76,3.952,'buio',.018);cornice('q3','-v',4.75,5.35,Y+1.35,Y+1.79,5.198)
lampa(2.6,4.57,5.62,'c');lampa(5.6,4.57,5.62,'c');presa('+v',1.62,3.953,'inter',1.12);presa('-v',3.2,5.197,'inter',1.12);presa('+v',6.5,3.953)
PTV+=[('parete del corridoio',1.8,Y+1.55,5.19,180,'parete')]
# --- camera: letto matrimoniale, comodini, armadio
K.B('legnoc',0.02,.08,Y+.1,Y+1.08,5.98,7.66,size=.4);[K.B('legnoc',.02,.10,Y,Y+1.14,v,v+.07,size=.4) for v in(5.95,7.62)];K.B('legnoc',.05,2.06,Y+.14,Y+.30,6.0,7.64,size=.4);K.B('legnoc',2.02,2.08,Y+.0,Y+.46,5.98,7.66,size=.4)
K.cus('lenz',.08,2.04,Y+.27,Y+.52,6.02,7.62,.16,12,6);K.cus('coperta',.62,2.09,Y+.31,Y+.585,5.96,7.68,.18,14,8);K.cus('lenz',.60,.86,Y+.52,Y+.60,5.97,7.67,.3,12,6)
for v0,v1 in((6.1,6.78),(6.86,7.54)):K.cus('cuscin',.12,.56,Y+.48,Y+.66,v0,v1,.42,12,6)
G=[[PT(1.45+.5*t+.02*math.sin(s*9),Y+.60+.012*math.sin(s*14+t*3),5.93+1.78*s) for s in np.linspace(0,1,16)] for t in(0,.33,.66,1)];K.grid('plaid',G,size=9,to=PT(1.5,99,7))
for s,v in((-1,5.955),(1,7.685)):K.grid('plaid',[[PT(1.45+.5*t,Y+.60-h_,v+s*.008*math.sin(t*12)) for t in np.linspace(0,1,8)] for h_ in(0,.14,.27)],size=9,to=PT(1.7,Y,v+s*50))
sol(0,2.1,5.92,7.70,Y-.1,Y+.6);sol(0,.12,5.92,7.7,Y,Y+1.1)
for v0 in(5.42,7.80):
    K.B('legnoc',.02,.42,Y+.12,Y+.5,v0,v0+.44,size=.4);K.B('legno',.0,.44,Y+.5,Y+.525,v0-.01,v0+.45,size=.4);[K.B('buio',.4205,.422,Y+.31,Y+.314,v0+.02,v0+.42)];[K.B('ottone',.42,.436,Y+yy,Y+yy+.02,v0+.17,v0+.27) for yy in(.22,.4)];[K.B('legnoc',u,u+.04,Y,Y+.12,v,v+.04) for u in(.04,.36) for v in(v0+.02,v0+.38)]
    sol(0,.45,v0-.02,v0+.46,Y-.1,Y+.55)
K.cyl('cera',.2,5.64,[(0,Y+.525),(.06,Y+.525),(.03,Y+.56),(.045,Y+.62),(.018,Y+.70),(0,Y+.70)],12);K.cyl('paral',.2,5.64,[(.13,Y+.70),(.08,Y+.88)],14);K.cyl('parali',.2,5.64,[(.08,Y+.88),(.128,Y+.70)],14)
PTV+=[('comodino a destra',.22,Y+.525,8.02,90,'ripiano'),('parete sopra il letto',.02,Y+1.75,6.82,90,'parete')]
K.B('legnoc',4.68,5.29,Y+.08,Y+2.18,5.95,8.0,size=.5);K.B('legno',4.62,5.29,Y+2.18,Y+2.25,5.91,8.04,size=.5);K.B('legnos',4.72,5.29,Y,Y+.08,5.97,7.98)
for k in range(3):
    v0=5.97+k*.675;K.B('legno',4.665,4.68,Y+.12,Y+2.14,v0+.006,v0+.665,size=.7)
    if k==1:K.B('legnoc',4.655,4.665,Y+.2,Y+2.06,v0+.06,v0+.61);K.pic('specchio','-u',v0+.09,v0+.58,Y+.24,Y+2.02,4.653)
    else:[K.B('legnoc',4.655,4.665,Y+a,Y+b_,v0+.07,v0+.60,size=.5) for a,b_ in((.24,.98),(1.08,2.02))]
    K.B('ottone',4.64,4.655,Y+.96,Y+1.12,v0+(.05 if k!=0 else .60),v0+(.065 if k!=0 else .615))
sol(4.62,5.3,5.9,8.05,Y-.1,Y+2.25)
radi('-v',2.6,.95,D);lampa(2.9,6.8,5.3,'murano');cornice('q2','+v',1.0,1.65,Y+1.35,Y+1.83,5.302);presa('+u',5.32,.003);presa('+v',4.55,5.303,'inter',1.12);presa('-v',4.2,D-.003)
K.pic('tappeto','su',2.3,3.9,6.2,7.4,Y+.012)
# --- stanza vuota (da riempire più avanti)
radi('-v',6.9,.95,D);lampa(7.4,6.85,5.62,'c');presa('+v',8.0,5.303,'inter',1.12);presa('-v',8.3,D-.003);presa('+u',7.9,5.403)
PTV+=[('stanza vuota: parete lunga',5.42,Y+1.5,6.85,90,'parete'),('stanza vuota: centro',7.4,Y,6.7,0,'terra'),('stanza vuota: angolo',8.95,Y,7.95,180,'terra'),('stanza vuota: parete della finestra',8.75,Y+1.5,8.38,180,'parete')]
# --- bagno
pav('piag',[(0,0),(1.75,0),(1.75,3.85),(0,3.85)],[],Y+.006)
K.B('cera',0,.92,Y,Y+.12,0,.92);K.B('cerab',.06,.86,Y+.119,Y+.1205,.06,.86);K.cyl('acciaio',.46,.46,[(0,Y+.121),(.05,Y+.121),(.05,Y+.126),(0,Y+.127)][::-1],10)
K.tb('acciaio',[(.04,Y+.95,.3),(.04,Y+2.0,.3),(.14,Y+2.08,.3),(.24,Y+2.05,.3)],.012,6);K.cyl('acciaio',.26,.3,[(0,Y+2.06),(.02,Y+2.06),(.09,Y+2.0),(.09,Y+1.985),(0,Y+1.985)][::-1],12);K.B('acciaio',.02,.07,Y+.98,Y+1.04,.22,.38)
V.quad('vetrod',PT(.03,Y+.12,.90),PT(.92,Y+.12,.90),PT(.92,Y+1.95,.90),PT(.03,Y+1.95,.90),to=PT(.4,Y,9));V.quad('vetrod',PT(.90,Y+.12,.0),PT(.90,Y+.12,.42),PT(.90,Y+1.95,.42),PT(.90,Y+1.95,.0),to=PT(9,Y,.2))
for u,v in((.90,.90),(.90,.42),(.02,.90)):K.B('acciaio',u-.012,u+.012,Y+.12,Y+1.96,v-.012,v+.012)
K.B('acciaio',0,.92,Y+1.94,Y+1.965,.89,.91);K.B('acciaio',.89,.91,Y+1.94,Y+1.965,0,.92);sol(0,.93,0,.93,Y-.1,Y+1.95)
K.xf=T3(-.08,0,0);K.cus('cera',.0,.18,Y+.42,Y+.82,1.18,1.60,.2,10,6);K.cus('cera',.12,.60,Y+.0,Y+.40,1.23,1.55,.5,12,8);K.cus('cera',.14,.62,Y+.37,Y+.44,1.20,1.58,.55,14,4);K.cus('acciaio',.07,.11,Y+.81,Y+.835,1.36,1.42,.5,8,4);K.xf=None;sol(0,.54,1.17,1.61,Y-.1,Y+.8)
K.cus('cera',0,.50,Y+.70,Y+.88,1.88,2.50,.28,14,6);K.cus('cerab',.10,.44,Y+.862,Y+.885,1.96,2.42,.6,14,4);K.cus('cera',.05,.24,Y,Y+.74,2.08,2.30,.35,10,6);K.tb('acciaio',[(.07,Y+.87,2.19),(.07,Y+1.0,2.19),(.12,Y+1.02,2.19),(.2,Y+.98,2.19)],.012,6);sol(0,.52,1.87,2.51,Y-.1,Y+.9)
cornice('specchio','+u',1.95,2.43,Y+1.12,Y+1.42,.004,'legnoc',.02);K.B('bianco',0,.10,Y+1.06,Y+1.075,1.92,2.46)
K.B('bianco',1.15,1.74,Y+.02,Y+.85,.02,.62,size=.6);K.pic('lava','+v',1.16,1.73,Y+.06,Y+.83,.624);sol(1.13,1.75,0,.63,Y-.1,Y+.9)
K.cyl('c4',1.33,.3,[(0,Y+.85),(.05,Y+.85),(.05,Y+1.02),(.03,Y+1.05),(0,Y+1.06)],10);K.B('blub',1.5,1.68,Y+.85,Y+1.05,.2,.42)
[K.tb('acciaio',[(1.70,Y+y_,1.35),(1.70,Y+y_,1.85)],.010,6) for y_ in(1.35,)];K.grid('asci',[[PT(1.685+.008*math.sin(t*15),Y+1.36-h_,1.38+.44*t) for t in np.linspace(0,1,9)] for h_ in(0,.3,.62)],size=9,to=PT(-50,Y,1.6))
K.B('plaid2',.62,1.12,Y+.007,Y+.022,1.75,2.55);lampa(.95,2.0,5.66,'c');presa('-u',2.2,1.747,'presa',1.1);presa('-u',2.55,1.747,'inter',1.12)
# --- cima della scala
lampa(9.78,4.55,5.62,'c');cornice('q0','-v',8.1,8.75,Y+1.2,Y+1.67,5.198);lampa_v=(9.78,2.75,1.15)
K.cyl('ferro',9.78,1.2,[(0,C0),(.09,C0),(.09,C0-.03),(0,C0-.03)][::-1],10);K.cyl('lampad',9.78,1.2,[(0,C0-.17),(.06,C0-.15),(.085,C0-.09),(.07,C0-.03)],12)
# ================= luce e uscita
def tt():
    N=512;o={};n=tex.noise
    def seminato(seed):   # terrazzo veneziano: scaglie di marmo a tre misure, senza cuciture
        r=np.random.RandomState(seed);a=np.ones((N,N,3),np.float32)*(196,180,160);PC=[(232,224,208),(176,92,70),(120,112,104),(214,176,132),(92,84,78),(206,150,120),(240,236,226)]
        for cnt,s0,s1 in((1500,2,4),(520,4,8),(110,8,13)):
            for _ in range(cnt):
                x,y=r.randint(N),r.randint(N);s=r.uniform(s0,s1);k=r.randint(5,8);t=np.sort(r.uniform(0,6.28,k));p=np.stack([x+np.cos(t)*s*r.uniform(.7,1,k),y+np.sin(t)*s*r.uniform(.7,1,k)],1);c=(A(PC[r.randint(7)])*r.uniform(.86,1.08)).tolist()
                for dx in(-N,0,N):
                    for dy in(-N,0,N):
                        if -20<x+dx<N+20 and -20<y+dy<N+20:cv2.fillPoly(a,[np.round((p+(dx,dy))*16).astype(np.int32)],c,cv2.LINE_AA,4)
        return a*(.93+.12*n(N,N,4,seed,4))[...,None]
    o['terrazzo']=tex.webp(seminato(4),84)
    a=np.ones((N,N,3),np.float32)*(158,154,146)*(.80+.34*n(N,N,5,31,6))[...,None];a*=(1-.28*np.clip(n(N,N,3,37,5)*3-1.75,0,1))[...,None];cr=np.abs(n(N,N,4,41,5)-.5)<.0032;a[cr]*=.72;o['cemento']=tex.webp(a*(.94+.1*n(N,N,120,3,2))[...,None],82)
    m=tex.mattoni(N);g=np.clip(n(N,N,5,17,5)*2.6-1.2,0,.6)[...,None];o['mattoni']=tex.webp(m*(1-g)+np.array((214,200,180),np.float32)*g,84)
    w=tex.wood(256);w=np.transpose(w,(0,1,2));o['legno']=tex.webp(np.clip(w/w.mean((0,1))*182*.38+182*.62,0,255),84)
    o['muro']=tex.webp(np.ones((256,256,3),np.float32)*244*(.955+.07*n(256,256,6,9,5))[...,None],84)
    a=np.ones((256,256,3),np.float32)*240;Yy,Xx=np.mgrid[0:256,0:256]/256;e=np.minimum(np.minimum((Xx*4)%1,1-(Xx*4)%1),np.minimum((Yy*4)%1,1-(Yy*4)%1));v=np.random.RandomState(3).rand(4,4)[(Yy*4).astype(int),(Xx*4).astype(int)];a*=(.95+.06*v)[...,None];a=np.where((e<.022)[...,None],A((176,172,164)),a*(1+.05*np.clip(1-np.abs(e-.06)/.03,0,1))[...,None]);o['piast']=tex.webp(a,86)
    o['marmo']=tex.webp(tex.marble(256,256,9,(232,228,220),(160,156,150),.5,6),82);o['atl']=wp(AT,88);return o
if __name__=='__main__':
    TX=tt();o=(255,255,255);C=lambda *c:(None,c);L=lambda *c:('legno',c);M=lambda *c:('muro',c)
    MAT=dict(terrazzo=('terrazzo',o),cemento=('cemento',o),matt=('mattoni',(255,246,236)),atl=('atl',o),marmo=('marmo',o),pietra=('marmo',(250,244,232)),alz=('marmo',(214,206,192)),
      mb=M(250,247,238),crema=M(248,232,196),azz=M(206,222,228),salvia=M(220,228,206),mvs=M(150,170,156),spal=M(248,244,234),spalm=M(212,200,182),piab=('piast',(236,246,250)),piaz=('piast',(150,196,214)),piag=('piast',(166,176,184)),soffl=L(204,160,112),trave=L(150,106,70),
      legno=L(232,180,122),legnos=L(150,104,66),legnoc=L(186,120,74),stip=M(246,238,218),batt=L(190,150,110),verdel=L(78,132,92),verdes=L(62,108,76),telb=C(244,240,228),telv=C(48,88,60),ferro=C(52,52,54),ottone=C(206,166,92),rosso=C(186,40,36),rossos=C(140,28,26),verdeo=C(52,100,78),grigiom=C(150,156,160),carton=C(190,148,98),nastro=C(214,190,140),cass=L(214,168,110),buio=C(30,31,34),
      c1=C(40,120,80),c2=C(220,218,208),c3=C(230,180,50),c4=C(226,222,210),c5=C(222,126,40),blub=C(44,88,150),para=C(236,236,232),parab=C(40,76,150),arancio=C(240,120,34),rossom=C(190,46,38),gomma=C(34,34,36),rossot=C(200,44,38),verdet=C(56,110,74),blut=C(50,90,160),remor=C(236,232,220),corda=C(214,196,158),cordab=C(240,238,230),blum=C(40,84,140),neon=(None,o),zerb=C(104,84,62),
      tend1=C(244,236,214),tend2=C(222,196,160),div=C(96,124,132),divs=C(80,106,116),cusr=C(206,96,62),cusb=C(238,216,166),cotto=C(182,100,66),foglia=C(66,120,56),foglia2=C(96,146,70),paral=C(255,238,206),parali=(None,(255,246,222)),lampad=(None,(255,250,232)),vetrom=C(230,170,120),paglia=C(214,178,110),cera=C(248,248,244),cerab=C(232,234,232),limone=C(244,212,60),mela=C(190,50,44),mob=M(240,230,206),mobz=C(90,80,68),ante=M(250,240,216),grigioc=C(206,208,210),acciaio=C(190,194,198),acciaios=C(150,154,158),bianco=C(244,244,240),mokag=C(176,178,182),
      giac1=C(52,72,98),giac2=C(206,160,60),giac3=C(120,56,50),lenz=C(248,246,238),cuscin=C(250,248,242),coperta=C(198,210,214),plaid=C(170,66,52),plaid2=C(120,166,176),asci=C(236,150,110),radi=C(244,242,234),vetro=C(206,226,234),vetrod=C(214,232,236))
    S_=finish(K,1.2);RV=finish(V,9);ray=raggi(S_,('lampad','parali','neon','paral'))
    LA=[(PT(u,2.80,v),1.05,5.6) for u0,v in NEON for u in(u0-.35,u0+.35)]+[(PT(9.78,2.7,1.2),1.1,4.4)]
    LA+=[(PT(7.07,5.2,1.32),1.9,5.),(PT(3.1,5.3,1.9),1.9,5.),(PT(2.6,5.5,4.57),1.1,4.4),(PT(5.6,5.5,4.57),1.1,4.4),(PT(2.9,5.25,6.8),1.9,5.),(PT(7.4,5.5,6.85),1.7,5.),(PT(.95,5.5,2.0),1.3,4.4),(PT(9.78,5.5,4.55),1.5,5.),(PT(4.55,Y+1.5,.32),.5,2.4),(PT(.2,Y+.8,5.64),.35,2.)]
    luce(S_,ray,LA,True)
    for d in RV.values():d['E']=np.ones_like(d['V'])*9
    def parti(f):   # triangoli scelti dal baricentro (u, y, v)
        o={}
        for m,d in S_.items():
            c=d['V'][d['F']].mean(1);k=f(c[:,0]+5.2,c[:,1],-c[:,2]-T)
            if not k.any():continue
            q,i=np.unique(d['F'][k],return_inverse=True);o[m]=dict(V=d['V'][q],N=d['N'][q],U=d['U'][q],E=d['E'][q],F=i.reshape(-1,3))
        return o
    sc=lambda u,y,v:(u>7.06)&(v>-.2)&(v<5.31)&((u>9.06)|(v>3.86))&((y<3.31)|(v>2.88))
    N_=[('terra',parti(lambda u,y,v:~sc(u,y,v)&(y<3.15))),('primo',parti(lambda u,y,v:~sc(u,y,v)&(y>=3.15))),('scala',parti(sc)),('vetro',{'vetro':RV['vetro']}),('vetrod',{'vetrod':RV['vetrod']})]
    scrivi('casa-dentro.glb',N_,MAT,TX,True,('neon','lampad','parali'))
    js='const CAS_S = '+json.dumps(SOL,separators=(',',':'))+';\nconst CAS_PT = '+json.dumps([list(p) for p in PTV],ensure_ascii=False,separators=(',',':'))+';\nconst CAS_CAV = '+json.dumps(CAV)+';';open('sol.js','w').write(js);print(len(SOL),'solidi',len(PTV),'punti vuoti',len(js))
