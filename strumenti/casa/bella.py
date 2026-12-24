# Interno della CASA BELLA (richiesta di Pietro): 15 x 12 m, piano terra = magazzino con due invasi, primo piano = appartamento, scala fino all'altana. Uno solo per tutte.
# Usa base.py e i mobili di dentro.py (stesse funzioni, misure cambiate). Esce casa-bella.glb (nodi terra, primo, scala, vista, vetro, vetrod) e sol-bella.js (CASB_S, CASB_PT, CASB_CAV per gtvenice.js).
import os,ast,sys
QUI=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[QUI,os.path.join(QUI,'..','foscari')]
exec(compile(open(os.path.join(QUI,'base.py')).read().replace('W,D,T,Y1,C0,C1=10.4,8.4,.3,3.3,3.0,6.1','W,D,T,Y1,C0,C1=15.,12.,.3,3.9,3.6,7.0').replace('u-5.2','u-7.5').replace('u0-5.2,u1-5.2','u0-7.5,u1-7.5'),'base','exec'))
SRC=open(os.path.join(QUI,'dentro.py')).read();TR=ast.parse(SRC)
def prendi(*nomi):
    for n in TR.body:
        if isinstance(n,ast.FunctionDef) and n.name in nomi:
            for q in ast.walk(n):   # triangoli più grandi: il file resta sotto i 3 MB
                if isinstance(q,ast.keyword) and q.arg=='size' and n.name in("tra","anta","fin") and isinstance(q.value,ast.Constant):q.value.value=1.5
                if isinstance(q,ast.keyword) and q.arg=="cell":q.value.value=.72
            exec(compile(ast.Module([n],[]),'dentro:'+n.name,'exec'),globals())
K=Casa(dict(terrazzo=1.6,cemento=3.,matt=2.,piab=.6,piaz=.6,piag=.8,parq=1.6,**{k:3. for k in('mb','crema','azz','salvia','mvs','spal','spalm','rosa','ocra','blup','fuori','marmos')},**{k:1.1 for k in('legno','legnos','legnoc','soffl','trave','batt','verdel','verdes','cass','noce','noces')}))
V=Casa({});X=Casa({});R=np.random.RandomState(6);SOL=[];PTV=[]
def sol(u0,u1,v0,v1,y0,y1):
    if K.xf is not None:dx,dy,dz=K.xf[0][3],K.xf[1][3],K.xf[2][3];u0+=dx;u1+=dx;v0-=dz;v1-=dz
    SOL.append([round(float(q),2) for q in(u0,u1,v0,v1,y0,y1)])
Y=Y1
prendi('I_','quadro','immagini','pav','fac','est','tra','anta','bat','fin','presa','radi','cornice','lampa','foglie','mob','tt','giacca','tan')
def immagini2():
    it=immagini();[it.pop(k) for k in('cal','regata','est')]
    im,d=I_(300,200,(28,26,30));p=np.random.RandomState(8)   # quadro grande astratto-lagunare
    for k in range(60):x=int(p.randint(-40,300));y=int(p.randint(0,200));d.rectangle((x,y,x+int(p.randint(20,130)),y+int(p.randint(2,16))),fill=[(206,150,70),(40,90,110),(190,70,50),(226,206,160),(24,50,70),(120,160,160)][p.randint(6)])
    d.ellipse((190,30,238,78),fill=(240,196,96));it['qg']=im.filter(ImageFilter.GaussianBlur(1.2))
    im,d=I_(300,190,(232,222,196))   # pianta di Venezia (disegnata)
    P=[(20,96),(48,60),(92,44),(132,52),(168,34),(214,44),(250,70),(284,104),(262,128),(222,120),(196,140),(150,132),(110,146),(70,128),(38,122)];d.polygon(P,fill=(206,176,124),outline=(90,70,44));d.line([(44,92),(84,74),(112,86),(120,108),(98,122),(120,130),(160,116),(200,118)],fill=(120,160,170),width=7);d.polygon([(70,152),(150,146),(210,152),(150,164)],fill=(206,176,124),outline=(90,70,44));d.text((150,16),'VENETIA',font=FN(1,17),fill=(90,60,40),anchor='mm');[d.line((x,176,x+16,172),fill=(120,150,160)) for x in range(20,280,30)];it['mappa']=im
    return it
AT=atlante(immagini2(),1024)
def vista(w=1024,h=400):   # il canale dal balcone: palazzi, cielo e acqua (disegnato)
    r=np.random.RandomState(21);im=Image.new('RGB',(w*2,h*2));d=ImageDraw.Draw(im);H=int(h*2*.60)
    for y in range(h*2):t=min(1,y/H);d.line((0,y,w*2,y),fill=tuple(int(a*(1-t)+b*t) for a,b in zip((112,164,206),(238,226,204))))
    im=im.filter(ImageFilter.GaussianBlur(3));d=ImageDraw.Draw(im)
    for k in range(14):x,y=r.randint(0,w*2),r.randint(40,260);[d.ellipse((x+i*34-50,y-r.randint(8,22),x+i*34+50,y+18),fill=(246,240,230)) for i in range(r.randint(2,6))]
    im=im.filter(ImageFilter.GaussianBlur(7));d=ImageDraw.Draw(im)
    d.rectangle((1500,H-420,1548,H),fill=(176,104,84));d.rectangle((1492,H-440,1556,H-400),fill=(226,216,200));d.polygon([(1494,H-440),(1554,H-440),(1524,H-540)],fill=(112,144,126))
    d.pieslice((300,H-430,520,H-210),180,360,fill=(150,160,164));d.rectangle((318,H-322,502,H-200),fill=(220,212,198));d.rectangle((400,H-468,420,H-424),fill=(210,204,192))
    x=-10
    while x<w*2:
        b=int(r.randint(96,190));q=int(r.randint(170,290));c=A([(206,132,96),(226,190,136),(196,96,78),(232,214,180),(214,160,128),(180,92,70),(222,176,110)][r.randint(7)])
        d.rectangle((x,H-q,x+b,H),fill=tuple(c.astype(int)));d.rectangle((x-3,H-q-7,x+b+3,H-q),fill=(230,222,206));d.polygon([(x-5,H-q-7),(x+b+5,H-q-7),(x+b-14,H-q-34),(x+14,H-q-34)],fill=(170,88,62))
        n=max(2,b//34);st=b/n;got=r.rand()<.55
        for j,fy in enumerate(range(H-q+20,H-58,62)):
            for i in range(n):
                cx=x+st*(i+.5);d.rectangle((cx-10,fy,cx+10,fy+36),fill=(236,228,212));d.rectangle((cx-7,fy+3,cx+7,fy+34),fill=(52,58,64))
                if got:d.polygon([(cx-10,fy+2),(cx+10,fy+2),(cx,fy-13)],fill=(236,228,212));d.polygon([(cx-6,fy+4),(cx+6,fy+4),(cx,fy-6)],fill=(52,58,64))
                elif r.rand()<.8:d.rectangle((cx-19,fy+2,cx-10,fy+35),fill=(58,96,74));d.rectangle((cx+10,fy+2,cx+19,fy+35),fill=(58,96,74))
        d.rectangle((x,H-16,x+b,H),fill=(200,190,172));d.rectangle((x+b*.4,H-46,x+b*.6,H),fill=(60,44,36));x+=b+int(r.randint(0,5))
    wt=np.asarray(im,np.float32).copy();hh=h*2-H;ref=wt[H-hh:H][::-1];Yy,Xx=np.mgrid[0:hh,0:w*2].astype(np.float32);dx=(np.sin(Yy*.09+np.sin(Xx*.006)*1.5)*(3+Yy*.05)+np.sin(Xx*.02+Yy*.05)*3).astype(np.float32);ref=cv2.remap(ref.astype(np.float32),np.clip(Xx+dx,0,w*2-1),Yy,cv2.INTER_LINEAR);ref=cv2.GaussianBlur(ref,(0,0),3,sigmaY=9);k=np.clip(.45+Yy/hh*.4,0,1)[...,None];wt[H:]=ref*(1-k)+A((74,134,118))*k*(1+.05*np.sin(Yy*.16+np.sin(Xx*.011)*2)+.03*np.sin(Yy*.31+Xx*.013))[...,None]
    return np.clip(cv2.resize(wt,(w,h),interpolation=cv2.INTER_AREA),0,255)
Q=[(0,0),(W,0),(W,D),(0,D)]
UG,GW,GH=6.0,3.5,3.1   # portone sull'acqua: centro, larghezza, altezza (in gtvenice.js: CASB.ug)
INV=[4.1,7.9]         # i due invasi
WIN=[('F',1.05,Y+1.0,.9,1.2),('F',4.0,Y+.95,1.1,1.45),('F',7.0,Y+1.05,1.1,1.3),('F',8.9,Y+1.05,1.1,1.3),('F',1.0,1.7,1.1,1.0),('F',5.2,1.7,1.1,1.0),('F',9.4,1.7,1.1,1.0),
 ('L',8.0,Y+.9,1.1,1.5),('L',2.2,Y+1.5,.8,.8),('L',7.6,1.9,1.1,.9),('B',1.8,Y+.9,1.1,1.5),('B',13.1,Y+.9,1.1,1.5),('R',8.6,Y+.9,1.1,1.5),('R',9.0,1.9,1.1,.9),('B',11.6,1.9,1.4,.9),('R',.6,Y+.9,.9,1.4)]
PF=(6.2,10.6,Y,2.75)   # polifora del salone
def vani(l,a0,a1,y0,y1):return [(a-a0,y,w,h) for q,a,y,w,h in WIN if q==l and a>=a0-.01 and a+w<=a1+.01 and y>=y0 and y+h<=y1]
def est2(l,m,a0,a1,y0,y1,extra=()):
    g={'F':((a0,0),(a1,0),(5,50)),'B':((a0,D),(a1,D),(5,-50)),'L':((0,a0),(0,a1),(50,4)),'R':((W,a0),(W,a1),(-50,4))}[l];fac(m,g[0],g[1],y0,y1,g[2],vani(l,a0,a1,y0,y1)+list(extra))
CX=12.2;CV=6.0;SV=1.8   # nucleo della scala: u > CX, v < CV
# ---------- pavimenti e soffitti
pav('cemento',Q,[],0)
tutto=[(0,0),(W,0),(W,SV),(CX,SV),(CX,CV+.1),(W,CV+.1),(W,D),(0,D)]
pav('parq',tutto,[],Y,size=.7)
pav('soffl',[(0,0),(CX,0),(CX,CV+.1),(W,CV+.1),(W,D),(0,D)],[],C0,False,size=.8);pav('mb',[(CX,0),(W,0),(W,SV),(CX,SV)],[],C0,False)
SA=[(4.9,6.4),(12.1,6.4),(12.1,D),(4.9,D)]
pav('mb',[(0,0),(CX,0),(CX,6.35),(0,6.35)],[],C1,False,size=.8);pav('mb',[(0,6.35),(4.85,6.35),(4.85,D),(0,D)],[],C1,False,size=.8);pav('soffl',SA,[],C1,False,size=.6);pav('mb',[(12.15,6.05),(W,6.05),(W,D),(12.15,D)],[],C1,False,size=.8);CC=9.7;pav('mb',[(CX,0),(W,0),(W,CV),(CX,CV)],[],CC,False)
pav('terrazzo',[(q[0]+(.02 if i in(0,3) else -.02),q[1]+(.02 if i<2 else -.02)) for i,q in enumerate(SA)],[],Y+.004);pav('terrazzo',[(3.12,5.1),(10.7,5.1),(10.7,0),(12.1,0),(12.1,6.32),(2.05,6.32),(2.05,4.02),(3.02,4.02)],[],Y+.004);pav('terrazzo',[(CX,0),(W,0),(W,SV),(CX,SV)],[],Y+.004)
pav('marmos',[(6.05,.0),(10.6,0),(10.6,5.0),(6.05,5.0)],[],Y+.004);pav('piag',[(0,0),(3.05,0),(3.05,3.9),(0,3.9)],[],Y+.004)
# ---------- muri esterni da dentro
est2('F','matt',0,CX-.1,0,C0);est2('F','ocra',CX,W,0,Y1,[(13.85-CX,0,1.,2.55)]);est2('L','matt',0,D,0,C0);est2('R','matt',CV+.1,D,0,C0);est2('B','matt',0,W,0,C0,[(UG-GW/2,0,GW,GH)])
est2('R','ocra',0,CV,0,CC);est2('F','ocra',CX,W,Y1,CC)
est2('F','piab',0,3.05,Y,C1);est2('L','piab',0,3.9,Y,C1);est2('F','salvia',3.1,5.95,Y,C1);est2('F','crema',6.05,10.6,Y,C1);est2('F','rosa',10.7,12.1,Y,C1)
est2('L','crema',4.0,6.3,Y,C1);est2('L','blup',6.4,D,Y,C1);est2('B','blup',0,4.8,Y,C1);est2('B','rosa',4.9,12.1,Y,C1,[(PF[0]-4.9,Y,PF[1]-PF[0],PF[3])]);est2('B','azz',12.2,W,Y,C1);est2('R','azz',6.1,D,Y,C1)
# ---------- tramezzi
c=Y
tra('v',12.15,0,6.1,0,C0,'matt','ocra',[(.4,1.5,2.25)]);fac('matt',(12.09,6.1),(12.21,6.1),0,C0,(12,50));tra('u',6.05,CX,W,0,C0,'ocra','matt');fac('ocra',(CX,SV),(13.5,SV),0,C0,(13,-50),[(.2,0,.8,1.95)]);K.pic('porta','-v',12.4,13.2,0,1.95,SV-.002);sol(CX,13.5,SV,SV+.1,-1,2.6)
tra('v',12.15,0,6.05,Y,C1,'rosa','ocra',[(.4,1.5,2.3)]);fac('ocra',(CX,0),(CX,CV),C1,CC,(50,3));fac('ocra',(CX,CV),(W,CV),C0,CC,(13,-50));fac('ocra',(CX,0),(CX,CV),C0,Y,(50,3))
tra('u',6.05,12.2,W,Y,C1,None,'azz')
tra('u',3.95,0,3.05,Y,C1,'piab','rosa',[(2.12,2.98,2.1)]);tra('v',3.1,0,5.05,Y,C1,None,'salvia');fac('piab',(3.05,0),(3.05,3.9),Y,C1,(-50,2));fac('rosa',(3.05,4.0),(3.05,5.1),Y,C1,(-50,4.5))
tra('v',2.0,4.0,6.35,Y,C1,'crema','rosa');tra('u',5.05,3.1,10.65,Y,C1,None,'rosa',[(3.45,4.35,2.1),(6.9,8.9,2.45)]);fac('salvia',(3.15,5.0),(5.95,5.0),Y,C1,(5,-50),[(.3,Y,.9,2.1)]);fac('crema',(6.05,5.0),(10.6,5.0),Y,C1,(8,-50),[(.85,Y,2.,2.45)])
tra('v',6.0,0,5.0,Y,C1,'salvia','crema');tra('v',10.65,0,5.05,Y,C1,'crema','rosa',[(3.3,4.4,2.45)])
tra('u',6.35,0,12.1,Y,C1,None,None,[(.75,1.6,2.1),(2.9,3.8,2.1),(6.6,9.2,2.55)])
fac('crema',(0,6.3),(1.95,6.3),Y,C1,(1,-50),[(.75,Y,.85,2.1)]);fac('rosa',(2.05,6.3),(12.1,6.3),Y,C1,(7,-50),[(.85,Y,.9,2.1),(4.55,Y,2.6,2.55)]);fac('blup',(0,6.4),(4.8,6.4),Y,C1,(2,50),[(.75,Y,.85,2.1),(2.9,Y,.9,2.1)]);fac('rosa',(4.9,6.4),(12.1,6.4),Y,C1,(8,50),[(1.7,Y,2.6,2.55)])
tra('v',4.85,6.4,D,Y,C1,'blup','rosa');tra('v',12.15,6.1,D,Y,C1,'rosa','azz',[(6.85,7.75,2.1)])
anta('u',6.4,3.84,4.74,Y,1);anta('v',12.2,7.79,8.69,Y,1);anta('u',5.0,4.4,5.3,Y,-1);anta('v',.02,4.6,5.4,Y,1) if 0 else None
b_=.015;h=(Y,Y+.13)
bat([(4.9,6.52,*h,6.4,6.4+b_),(9.28,12.1,*h,6.4,6.4+b_),(4.9,4.9+b_,*h,6.4,D),(12.1-b_,12.1,*h,7.83,D),(4.9,6.15,*h,D-b_,D),(10.65,12.1,*h,D-b_,D),(0,b_,*h,6.4,D),(0,4.8,*h,D-b_,D),(4.8-b_,4.8,*h,6.4,D),(12.2,W,*h,D-b_,D),(W-b_,W,*h,6.1,D),(12.2,W,*h,6.1,6.1+b_),(12.2,12.2+b_,*h,8.7,D),
 (3.15,3.15+b_,*h,0,5.0),(3.15,5.95,*h,0,b_),(5.95-b_,5.95,*h,0,5.0),(10.7,10.7+b_,*h,0,3.2),(12.1-b_,12.1,*h,1.6,6.3),(10.7,12.1,*h,0,b_),(4.45,6.8,*h,5.1,5.1+b_),(9.0,10.7,*h,5.1,5.1+b_),(9.3,12.1,*h,6.3-b_,6.3),(3.9,6.5,*h,6.3-b_,6.3)])
# ---------- scala: 11 + 11 alzate fino al primo piano, 17 fino all'altana
al=1.95/11
for i in range(11):
    y=al*(i+1);v=SV+.27*i;K.B('pietra',13.7,W,y-.04,y,v-.02,v+.27 if i<10 else CV,size=.6);K.B('alz',13.7,W,y-al,y-.04,v,v+.02,size=.7)
K.B('pietra',CX,13.7,1.91,1.95,4.5,CV,size=.6);K.B('alz',CX,13.7,1.8,1.91,4.48,4.5)
for i in range(11):
    y=1.95+al*(i+1);v=4.5-.27*i;K.B('pietra',CX,13.5,y-.04,y+(.004 if i==10 else 0),(v-.27 if i<10 else v-.12),v+.02,size=.6);K.B('alz',CX,13.5,y-al,y-.04,v-.02,v,size=.7)
K.grid('mb',[[PT(u,1.78+(4.5-v)/2.7*1.95-.02,v) for v in np.linspace(4.5,SV,5)] for u in(CX,13.5)],size=.8,to=PT(13,-9,3));K.grid('mb',[[PT(u,-.16+(v-SV)/2.7*1.95,v) for v in np.linspace(SV+.3,4.5,5)] for u in(13.7,W)],size=.8,to=PT(14,-9,3));K.quad('mb',PT(CX,1.8,4.5),PT(W,1.8,4.5),PT(W,1.8,CV),PT(CX,1.8,CV),to=PT(14,-9,5),size=.8)
a3=3.4/17
for i in range(17):
    y=Y+a3*(i+1);v=SV+.2*i;K.B('noce',13.7,W,y-.045,y,v-.02,v+.2 if i<16 else CV,size=.6);K.B('mb',13.7,W,y-a3,y-.045,v,v+.02,size=.9)
K.grid('mb',[[PT(u,Y-.12+(v-SV)/3.2*3.4,v) for v in np.linspace(SV,5.0,5)] for u in(13.7,W)],size=.8,to=PT(14,-9,3));K.quad('mb',PT(13.7,7.2,5),PT(W,7.2,5),PT(W,7.2,CV),PT(13.7,7.2,CV),to=PT(14,-9,5),size=.8)
# spina tra le rampe, ringhiera con balaustri e corrimano
fac('ocra',(13.7,SV),(13.7,4.5),0,Y+.0,(50,3));fac('ocra',(13.5,SV),(13.5,4.5),0,Y+.95,(-50,3));K.quad('ocra',PT(13.5,0,SV),PT(13.7,0,SV),PT(13.7,Y,SV),PT(13.5,Y,SV),to=PT(13.6,1,-9),size=.5);K.quad('ocra',PT(13.5,0,4.5),PT(13.7,0,4.5),PT(13.7,Y,4.5),PT(13.5,Y,4.5),to=PT(13.6,1,19),size=.5)
K.B('noce',13.47,13.73,Y+.95,Y+1.0,SV-.05,4.55,size=.5);K.quad('ocra',PT(13.5,Y,SV),PT(13.7,Y,SV),PT(13.7,Y+.95,SV),PT(13.5,Y+.95,SV),to=PT(13.6,5,-9),size=.5);sol(13.5,13.7,SV,4.5,-1,Y+.95)
K.quad('ocra',PT(13.7,Y,SV),PT(13.7,Y,4.5),PT(13.7,Y+.95,4.5),PT(13.7,Y+.95,SV),to=PT(19,5,3),size=.8)
f3=lambda v:Y+min(3.4,(v-SV)/3.2*3.4)
K.tb('noce',[(13.76,f3(2.6)+.95,2.6),(13.76,f3(5)+.98,5.05),(13.76,7.3+.98,CV)],.03,8)
for v in np.arange(2.7,6.0,.2):K.cyl('ferro',13.76,v,[(.011,f3(v)-.05),(.011,f3(v)+.93)],5)
for m,pp in(('noce',[(W-.07,.95,1.6),(W-.07,2.87,4.5),(W-.07,2.9,5.9)]),('noce',[(12.27,2.9,5.9),(12.27,2.9,4.5),(12.27,Y+.95,1.75)]),('noce',[(W-.07,Y+.95,1.6),(W-.07,7.3+.95,5.0),(W-.07,7.3+.95,5.9)])):K.tb(m,pp,.026,8)
# uscita sull'altana: porticina in legno con l'oblo', in cima
K.B('noce',13.75,13.85,7.3,9.35,CV-.06,CV);K.B('noce',14.85,14.95,7.3,9.35,CV-.06,CV);K.B('noce',13.75,14.95,9.35,9.45,CV-.06,CV);K.B('verdel',13.85,14.85,7.3,9.35,CV-.035,CV,size=.6);[K.B('verdes',13.95,14.75,y,y+.1,CV-.055,CV-.035) for y in(7.5,8.2,9.15)];K.B('ottone',13.93,13.97,8.28,8.42,CV-.08,CV-.035);V.quad('vetro',PT(14.0,8.4,CV-.05),PT(14.7,8.4,CV-.05),PT(14.7,9.1,CV-.05),PT(14.0,9.1,CV-.05),to=PT(14.3,8,0))
# ---------- finestre
for l,a,y,w,hh in WIN:
    ten=None
    if y>3.9 and w>1. and l+str(a) in('L8.0','B1.8'):ten=('tend3',2.35)
    elif y>3.9 and w>1. and l+str(a) in('B13.1','R8.6'):ten=('tend1',2.35)
    elif l+str(a)=='F4.0':ten=('tend2',2.3)
    fin(l,a,y,w,hh,ten)
# ================= PIANO TERRA: magazzino
for v in(3.0,6.0,9.0):K.B('trave',0,CX-.1,3.32,C0,v-.12,v+.12,size=.8)
for v in(9.0,):K.B('trave',CX-.1,W,3.32,C0,v-.12,v+.12,size=.8)
for v in(4.2,8.2):K.B('acciaios',1.6,10.4,3.12,3.32,v-.05,v+.05,size=2.);K.B('acciaios',1.6,10.4,3.10,3.125,v-.09,v+.09,size=2.);K.B('acciaios',1.6,10.4,3.31,3.33,v-.09,v+.09,size=2.)   # vie di corsa della trave della gru
# stipiti in pietra del portone e soglia
for a in(UG-GW/2,UG+GW/2):K.quad('pietra',PT(a,0,D),PT(a,0,D+T),PT(a,GH,D+T),PT(a,GH,D),to=PT(UG,1,D+.1),size=.6);s=-1 if a<UG else 1;K.B('pietra',*sorted((a,a+s*.18)),0,GH+.18,D-.03,D,size=.6)
K.B('pietra',UG-GW/2,UG+GW/2,GH,GH+.18,D-.03,D,size=.6);K.quad('pietra',PT(UG-GW/2,GH,D),PT(UG+GW/2,GH,D),PT(UG+GW/2,GH,D+T),PT(UG-GW/2,GH,D+T),to=PT(UG,0,D+.1),size=.6);K.quad('pietra',PT(UG-GW/2,.004,D-.25),PT(UG+GW/2,.004,D-.25),PT(UG+GW/2,.004,D+T),PT(UG-GW/2,.004,D+T),to=PT(UG,9,D),size=.5)
sol(UG-GW/2,UG+GW/2,D-.05,D+.3,-1,GH)
for a in(UG-GW/2-.1,UG+GW/2+.02):K.B('gialln',a,a+.08,.0,.004,9.9,D-.25,size=.5)
# invasi: telaio su ruote, due selle imbottite
for u in INV:
    for s in(-1,1):K.B('blum',u+s*.62-.05,u+s*.62+.05,.14,.24,4.9,9.5,size=.8);[K.lathe('gomma',*PT(u+s*.62,0,v)[::2],[(0,0),(.05,0),(.075,.03),(.075,.11),(.05,.14),(0,.14)],10) for v in(5.1,9.3)]
    for v in(5.7,8.6):
        K.B('blum',u-.7,u+.7,.2,.3,v-.06,v+.06)
        for s in(-1,1):K.B('blum',u+s*.62-.045,u+s*.62+.045,.24,.62,v-.045,v+.045);K.xf=T3(*PT(u+s*.42,.50,v),rz=s*.42);K.box('blub',-.26,.26,-.05,.04,-.09,.09);K.box('gomma',-.27,.27,.035,.06,-.1,.1);K.xf=None
    K.B('blum',u-.05,u+.05,.18,.26,4.9,9.5,size=.8)
# banco attrezzi (due tratti), pannello, morsa, cassettiera
def banco(v0,v1):
    K.B('noce',0,.78,.88,.95,v0,v1,size=.4)
    for v in(v0+.06,v1-.17):
        for u in(.05,.62):K.B('noces',u,u+.11,0,.88,v,v+.11,size=.5)
    K.B('noces',.05,.7,.22,.26,v0+.08,v1-.08,size=.5);K.B('noces',.66,.7,.74,.88,v0+.08,v1-.08,size=.5);sol(0,.78,v0,v1,-1,.97)
banco(1.3,5.6);K.pic('attrezzi','+u',1.5,3.6,1.25,2.25,.032);K.B('noces',0,.028,1.22,2.28,1.47,3.63,size=.6);K.pic('attrezzi','+u',3.75,5.4,1.45,2.24,.032);K.B('noces',0,.028,1.42,2.27,3.72,5.43,size=.6)
K.B('verdeo',.46,.70,.95,1.07,1.5,1.7);K.B('ferro',.32,.84,1.04,1.14,1.55,1.65);K.B('ferro',.55,.63,1.02,1.22,1.48,1.72);K.tb('ferro',[(.84,1.09,1.6),(1.0,1.09,1.6)],.014,6);K.tb('ferro',[(.99,1.09,1.49),(.99,1.09,1.71)],.009,5)
K.B('rosso',.16,.46,.95,1.13,2.5,3.05);K.B('rossos',.15,.47,1.13,1.19,2.49,3.06);K.pic('lattine','+u',4.6,5.3,.95,1.3,.16);K.B('c4',0,.15,.95,1.28,4.62,5.28)
for k,(v,m) in enumerate(((4.0,'c1'),(4.18,'c5'),(4.36,'c4'))):K.cyl(m,.34,v,[(0,.95),(.055,.95),(.055,1.08),(.0,1.09)],10)
K.B('rossos',.06,.62,.0,.80,5.75,6.6);[K.B('rosso',.62,.64,y,y+.2,5.78,6.57) for y in(.08,.32,.56)];[K.B('acciaio',.64,.66,y+.13,y+.15,5.95,6.4) for y in(.08,.32,.56)];K.B('buio',.04,.64,.80,.84,5.73,6.62);sol(0,.66,5.73,6.62,-1,.86)
# compressore, estintore, taniche, cime
K.xf=T3(*PT(.5,.42,8.0+1.2),rx=math.pi/2);K.lathe('rosso',0,0,[(0,-.45),(.15,-.44),(.2,-.36),(.2,.36),(.15,.44),(0,.45)],14);K.xf=None;K.B('buio',.34,.66,.62,.84,8.95,9.45);[K.B('buio',.46,.54,0,.25,v,v+.05) for v in(8.95,9.42)];sol(.2,.8,8.7,9.7,-1,.9)
for u,v,m in((.32,10.2,'rossot'),(.32,10.5,'rossot'),(.75,10.25,'verdet'),(.32,10.85,'blut')):tan(u,v,m)
sol(0,1.0,10.05,11.0,-1,.45)
# cavalletti per 8 motori lungo la facciata (il motore lo mette il gioco)
CAV=[(round(2.7+1.08*k,2),.86) for k in range(8)]
for u,v in CAV:
    for s in(-1,1):
        K.tb('rossom',[(u+s*.30,.05,v+.42),(u+s*.10,.92,v-.04),(u+s*.30,.05,v-.42)],.02,5);[K.cyl('gomma',u+s*.30,v+q,[(.0,0),(.05,.0),(.05,.05),(0,.055)],7) for q in(-.42,.42)];K.tb('rossom',[(u+s*.27,.18,v-.36),(u+s*.27,.18,v+.36)],.014,5)
    K.B('legno',u-.2,u+.2,.72,1.0,v-.05,v,size=.4);K.tb('rossom',[(u-.28,.2,v),(u+.28,.2,v)],.014,5);sol(u-.33,u+.33,v-.48,v+.45,-1,1.0)
# scaffali per lift ed eliche dietro la scala e a destra
def scaf(u0,u1,v0,v1,ys,hh,n=1,o='u'):
    L=u1-u0 if o=='u' else v1-v0
    for k in range(n+1):
        t=k*L/n
        for z in(0,1):
            uu,vv=(u0+min(t,L-.05),v0 if z==0 else v1-.05) if o=='u' else (u0 if z==0 else u1-.05,v0+min(t,L-.05));K.B('grigiom',uu,uu+.05,0,hh,vv,vv+.05,size=1.)
    for y in ys:K.B('noce',u0,u1,y,y+.04,v0,v1,size=.5)
    sol(u0,u1,v0,v1,-1,hh)
scaf(12.3,14.9,6.14,6.62,(.14,.72,1.30,1.88),2.3,2);scaf(14.5,14.98,7.3,8.9,(.14,.72,1.30,1.88),2.3,1,'v');scaf(14.5,14.98,10.2,11.85,(.14,.72,1.30,1.88),2.3,1,'v')
for u,y,m,w_,hh in((12.4,.18,'carton',.6,.4),(13.1,.18,'cass',.5,.32),(13.75,.18,'carton',.55,.36),(14.4,.18,'c4',.42,.4)):K.B(m,u,u+w_,y,y+hh,6.2,6.56,size=.6)
for v,y,m,w_,hh in((7.4,.18,'carton',.6,.4),(8.15,.18,'blub',.55,.32),(10.3,.18,'cass',.6,.36),(11.05,.18,'carton',.6,.42),(10.32,.76,'c4',.5,.34),(7.42,.76,'rosso',.5,.3)):K.B(m,14.54,14.92,y,y+hh,v,v+w_,size=.6)
SLIFT=[(12.62+.52*k,1.34,6.38) for k in range(5)];SELI=[(12.62+.52*k,1.92,6.38) for k in range(5)]
K.cus('para',12.35,12.55,2.32,2.9,6.2,6.4,.55,8,6) if 0 else None
# carrello portattrezzi, parabordi e remi alla parete di fondo
def remo(u,lean,hh=2.6):
    K.tb('legnoc',[(u,.02,11.68),(u+lean,hh,11.93)],.021,6);p=lambda t,du:(u+lean*t+du,.02+(hh-.02)*t,11.68+.25*t-.012);G=[[PT(*p(t,-w)),PT(*p(t,0)),PT(*p(t,w))] for t,w in((.0,.035),(.03,.062),(.2,.06),(.3,.03),(.34,.012))];K.grid('legnoc',G,size=9,to=PT(u,1,-50));K.grid('remor',G[:3],size=9,to=PT(u,1,50))
for k in range(4):remo(1.0+k*.22,.03*(k-1.5))
sol(.85,1.85,11.6,12,-1,2.6)
for u,m in((2.3,'para'),(2.6,'parab'),(2.9,'para')):K.cus(m,u-.09,u+.09,.75,1.32,11.76,11.95,.55,8,6);K.tb('cordab',[(u,1.31,11.86),(u,1.6,11.97)],.006,4)
sol(2.15,3.05,11.74,12,.6,1.4)
K.pic('quadroel','-v',10.6,11.0,1.45,1.95,11.99);K.pic('presa','-v',11.1,11.18,1.05,1.13,11.99)
K.B('grigiom',8.1,8.3,1.2,1.5,11.92,12);K.B('rosso',8.16,8.24,1.38,1.44,11.905,11.92);K.B('c1',8.16,8.24,1.26,1.32,11.905,11.92)   # pulsantiera della gru
NEON=[(2.0,2.0),(6.0,2.0),(10.0,2.0),(2.0,7.4),(6.0,7.4),(10.0,7.4),(2.0,10.8),(10.0,10.8),(13.4,8.2),(13.4,11.0)]
for u,v in NEON:K.B('grigiom',u-.65,u+.65,3.26,3.31,v-.07,v+.07);K.B('neon',u-.62,u+.62,3.22,3.26,v-.025,v+.025);[K.tb('ferro',[(u+s,3.31,v),(u+s,3.6,v)],.006,4) for s in(-.5,.5)]
PTV+=[('banco attrezzi',.4,.95,3.4,90,'ripiano'),('banco: fondo',.4,.95,5.2,90,'ripiano'),('scaffale a destra, alto',14.72,1.34,8.1,270,'ripiano'),('scaffale a destra, cima',14.72,1.92,8.1,270,'ripiano'),('scaffale in fondo, medio',14.72,1.34,11.0,270,'ripiano'),('scaffale in fondo, cima',14.72,1.92,11.0,270,'ripiano'),('parete del magazzino',.02,1.8,8.2,90,'parete') if 0 else ('parete sopra il compressore',.02,2.2,9.6,90,'parete'),('parete accanto al portone',9.6,1.9,11.98,180,'parete'),('angolo del magazzino',11.4,0,11.3,180,'terra'),('centro del magazzino',10.6,0,6.2,0,'terra'),('spazio davanti agli scaffali',12.9,0,9.6,0,'terra'),('parete della facciata',8.2,2.1,.02,0,'parete')]
# ingresso di sotto
hh=2.55
for aa in(13.85,14.85):K.quad('spal',PT(aa,0,0),PT(aa,0,-.13),PT(aa,hh,-.13),PT(aa,hh,0),to=PT(14.35,1,-.1),size=.5)
K.quad('spal',PT(13.85,hh,0),PT(14.85,hh,0),PT(14.85,hh,-.13),PT(13.85,hh,-.13),to=PT(14.35,0,-.1),size=.5);K.B('noce',13.85,14.85,0,2.13,-.17,-.13,size=.6)
for y0,y1 in((.2,.9),(1.05,1.98)):
    for q in((14.0,14.04,y0,y1),(14.66,14.70,y0,y1),(14.0,14.7,y0,y0+.04),(14.0,14.7,y1-.04,y1)):K.B('noces',*q,-.13,-.11)
K.B('ottone',13.93,13.97,.98,1.14,-.13,-.10);K.B('noces',13.85,14.85,2.13,2.2,-.18,-.12);V.quad('vetro',PT(13.85,2.2,-.15),PT(14.85,2.2,-.15),PT(14.85,hh,-.15),PT(13.85,hh,-.15),to=PT(14.3,2,9))
pav('terrazzo',[(CX,0),(W,0),(W,SV),(CX,SV)],[],.004);K.B('zerb',13.95,14.75,.004,.018,.12,.66);cornice('mappa','+u',.3,.36,0,.01,CX+.01) if 0 else None;cornice('q3','-v',12.45,13.25,2.15,2.7,SV-.003,'ottone',.03) if 0 else None
# ================= PRIMO PIANO
def cors(u0,u1,v0,v1,m='tap1',m2='tap2'):K.B(m,u0,u1,Y+.005,Y+.016,v0,v1,size=.6);K.B(m2,u0+.12,u1-.12,Y+.016,Y+.019,v0+.12,v1-.12,size=.6)
def murano(u,v,y,n=8,r_=.55,m='vetrom'):   # lampadario di Murano a due giri
    K.cyl('ottone',u,v,[(0,C1-.035),(.05,C1-.03),(.07,C1),(0,C1)],12);K.tb('ottone',[(u,C1,v),(u,y+.35,v)],.008,5)
    K.cyl(m,u,v,[(0,y-.22),(.03,y-.2),(.05,y-.15),(.03,y-.1),(.09,y-.05),(.13,y+.02),(.09,y+.08),(.04,y+.12),(.07,y+.18),(.09,y+.24),(.05,y+.3),(.02,y+.38),(0,y+.4)],16)
    for q,(nn,rr,dy) in enumerate(((n,r_,0),(n//2,r_*.6,.2))):
        for k in range(nn):
            t=k*2*math.pi/nn+q*.4;c_,s=math.cos(t),math.sin(t);p=lambda f,yy:(u+rr*f*c_,y+dy+yy,v+rr*f*s)
            K.tb(m,[p(.12,.02),p(.35,-.1),p(.65,-.13),p(.92,-.04),p(1,.05)],.013,6);g=p(1,0);K.cyl('vetrob',g[0],g[2],[(.0,g[1]+.04),(.05,g[1]+.05),(.07,g[1]+.08),(.0,g[1]+.075)],10);K.cyl('lampad',g[0],g[2],[(0,g[1]+.07),(.018,g[1]+.09),(.026,g[1]+.15),(.012,g[1]+.21),(0,g[1]+.24)],8)
            a=p(.55,-.2);K.cus('vetrob',a[0]-.018,a[0]+.018,a[1]-.05,a[1]+.05,a[2]-.018,a[2]+.018,1.,4,3)
def divano(u0,v0,L,o,m='velv',ms='velvs'):   # schienale verso -v (o=1) o +v (o=-1); lungo u
    P=.95;f=lambda a,b_:sorted((v0+o*a,v0+o*b_));K.B(ms,u0,u0+L,Y+.08,Y+.28,*f(.05,P-.03),size=.6);n=max(2,round(L/.85));st=(L-.36)/n
    for k in range(n):x=u0+.18+k*st;K.cus(m,x+.01,x+st-.01,Y+.26,Y+.47,*f(.24,P),.28,10,6);K.cus(m,x+.01,x+st-.01,Y+.42,Y+.88,*f(.1,.36),.32,10,6)
    for x in(u0,u0+L-.2):K.cus(ms,x,x+.2,Y+.06,Y+.64,*f(0,P),.25,8,6)
    K.cus(ms,u0+.02,u0+L-.02,Y+.06,Y+.82,*f(0,.2),.2,10,6)
    for x in(u0+.08,u0+L-.13):
        for a in(.08,P-.13):q=f(a,a+.05);K.B('ottone',x,x+.05,Y,Y+.08,*q)
    q=f(0,P);sol(u0,u0+L,*q,Y-.1,Y+.85)
def poltrona(u,v,rot,m='ocrav'):
    K.xf=T3(*PT(u,0,v),ry=rot);o_=K.B;bx=lambda mm,x0,x1,y0,y1,z0,z1,**k:K.box(mm,x0,x1,y0,y1,z0,z1,**k)
    M=K.xf;K.xf=T3(PT(u,0,v)[0],0,PT(u,0,v)[2],ry=rot)
    def cu(mm,x0,x1,y0,y1,z0,z1,e):
        g=[];c_=A(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));hh=A((x1-x0,y1-y0,z1-z0))/2;sg=lambda x,p:np.sign(x)*np.abs(x)**p
        for i in range(7):
            f=-math.pi/2+math.pi*i/6;g.append([(c_[0]+hh[0]*sg(math.cos(f),e)*sg(math.cos(a),e),c_[1]+hh[1]*sg(math.sin(f),e),c_[2]+hh[2]*sg(math.cos(f),e)*sg(math.sin(a),e)) for a in np.linspace(0,2*math.pi,21)])
        K.grid(mm,g,crease=60,size=9)
    cu(m,-.38,.38,Y+.22,Y+.46,-.36,.36,.3);cu(m,-.40,.40,Y+.3,Y+.92,-.46,-.2,.35);cu(m,-.46,-.28,Y+.2,Y+.62,-.4,.36,.35);cu(m,.28,.46,Y+.2,Y+.62,-.4,.36,.35)
    for x in(-.32,.32):
        for z in(-.3,.28):K.lathe('noces',x,z,[(0,Y),(.018,Y),(.028,Y+.24),(0,Y+.24)],6)
    K.xf=None;sol(u-.44,u+.44,v-.44,v+.44,Y-.1,Y+.85)
# --- salone: travi, camino, divani, polifora, lampadario
for u in np.arange(5.5,12.,.95):K.B('trave',u-.09,u+.09,6.74,C1,6.4,D,size=.9)
K.B('trave',4.9,12.1,6.56,6.78,9.08,9.34,size=.9);[K.B('trave',u,u+.18,6.36,6.6,9.1,9.32) for u in(4.9,11.92)]
murano(8.4,9.2,5.55,10,.62)
K.pic('tappeto','su',6.9,9.9,8.1,10.5,Y+.012);divano(7.1,7.45,2.6,1);divano(5.35,8.2,0.01,1) if 0 else None;poltrona(6.35,9.35,-math.pi/2) if 0 else None;poltrona(10.45,8.7,-math.pi*.62);poltrona(10.4,10.0,-math.pi*.42)
K.cus('cusr',7.35,7.72,Y+.47,Y+.84,7.75,7.95,.45,8,5);K.cus('ocrav',9.05,9.42,Y+.47,Y+.84,7.75,7.95,.45,8,5)
K.B('marmo',7.75,9.05,Y+.36,Y+.40,8.95,9.65,size=.3);[K.B('ottone',u,u+.035,Y+.016,Y+.36,v,v+.035) for u in(7.8,8.965) for v in(9.0,9.565)];K.B('ottone',7.8,9.0,Y+.32,Y+.345,9.0,9.02);K.B('ottone',7.8,9.0,Y+.32,Y+.345,9.58,9.6);sol(7.75,9.05,8.95,9.65,Y-.1,Y+.42)
K.cyl('vetrob',8.15,9.3,[(0,Y+.40),(.06,Y+.40),(.13,Y+.47),(.15,Y+.5),(.12,Y+.485),(0,Y+.42)],14);[K.B(m,8.5+k*.01,8.78,Y+.40+k*.03,Y+.43+k*.03,9.1+k*.01,9.42,size=.5) for k,m in enumerate(('c5','blub','c4'))]
# camino in marmo sulla parete della camera
K.B('marmo',4.9,5.16,Y,Y+1.12,8.55,8.8,size=.5);K.B('marmo',4.9,5.16,Y,Y+1.12,9.75,10.0,size=.5);K.B('marmo',4.9,5.18,Y+.95,Y+1.16,8.5,10.05,size=.5);K.B('marmo',4.9,5.26,Y+1.16,Y+1.21,8.42,10.13,size=.5);K.B('buio',4.9,4.93,Y,Y+.95,8.8,9.75);K.B('pietra',4.9,5.5,Y+.0,Y+.03,8.5,10.05,size=.5);K.B('crema',4.9,5.1,Y+1.21,C1,8.7,9.85,size=.8)
for k in range(3):K.xf=T3(*PT(5.05,Y+.1+(.09 if k==2 else 0),9.1+k*.16 if k<2 else 9.2),rx=math.pi/2,ry=.1*k);K.lathe('legnos',0,0,[(0,-.25),(.055,-.25),(.055,.25),(0,.25)],8);K.xf=None
for k in range(7):K.grid('fuoco',[[PT(5.06,Y+.12+(.22+.1*math.sin(k*2.1))*t,9.0+k*.085+(z-.5)*.09*(1-t)) for z in(0,1)] for t in(0,.5,1)],size=9,to=PT(50,Y,9));
sol(4.9,5.28,8.42,10.13,Y-.1,C1);cornice('qg','+u',8.78,9.77,Y+1.5,Y+2.16,5.104,'ottone',.04,.03)
# libreria a parete verso la seconda camera, tv su mobile basso
K.B('noces',11.76,12.1,Y,Y+2.5,8.7,11.6,size=.8);
for k in range(3):
    v0=8.76+k*.95
    for y in(.08,.55,1.02,1.49,1.96):K.B('buio',11.755,11.761,Y+y,Y+y+.43,v0,v0+.88);r_=(k*2+int(y*4))%4;K.pic('libri','-u',v0+.03,v0+(.84 if r_ else .5),Y+y+.005,Y+y+.32,11.752) if not(k==1 and y==1.02) else None
sol(11.74,12.1,8.7,11.6,Y-.1,Y+2.5);K.cyl('vetrom',11.68,9.95,[(0,Y+1.03),(.05,Y+1.03),(.09,Y+1.14),(.05,Y+1.25),(.07,Y+1.32),(0,Y+1.3)],12) if 0 else None
K.B('noce',4.92,5.36,Y+.1,Y+.5,10.45,11.75,size=.5);K.B('marmo',4.9,5.38,Y+.5,Y+.53,10.43,11.77,size=.4);sol(4.9,5.38,10.43,11.77,Y-.1,Y+.55);K.B('buio',4.93,4.97,Y+.75,Y+1.42,10.5,11.7);K.pic('tv','+u',10.52,11.68,Y+.77,Y+1.4,4.973)
K.cyl('cotto',5.35,6.85,[(0,Y),(.16,Y),(.23,Y+.4),(.25,Y+.42),(.25,Y+.47),(.2,Y+.47),(.19,Y+.42),(0,Y+.42)],14);foglie(5.35,Y+.45,6.85,.95,30);sol(5.1,5.6,6.6,7.1,Y-.1,Y+.8)
K.cyl('ottone',11.7,6.85,[(0,Y),(.15,Y),(.15,Y+.02),(.012,Y+.03),(.012,Y+1.55),(0,Y+1.55)],12);K.cyl('paral',11.7,6.85,[(.2,Y+1.45),(.13,Y+1.75)],16);K.cyl('parali',11.7,6.85,[(.13,Y+1.75),(.198,Y+1.45)],16);sol(11.55,11.85,6.7,7.0,Y-.1,Y+1.5)
cornice('mappa','+v',10.0,11.1,Y+1.35,Y+2.05,6.403,'noces',.045,.03);cornice('q1','+v',5.75,6.3,Y+1.5,Y+1.9,6.403,'ottone',.03)
# polifora: quattro archi a sesto acuto con colonne di marmo, balcone con i balaustri
def polif():
    u0,u1,y0,hh=PF;n=4;st=(u1-u0)/n;H=[]
    def arco(c_,w,ys,yt):   # contorno di un arco inflesso
        r_=w/2;L=[(c_-r_,y0+.0),(c_+r_,y0+.0),(c_+r_,ys)];L+=[(c_+r_*(1-t**1.5)*1.0,ys+(yt-ys)*(1-(1-t)**1.7)**.85) for t in(.15,.3,.45,.6,.75,.88)];L+=[(c_,yt)];return L+[(2*c_-x,y) for x,y in L[:1:-1]]
    for k in range(n):H.append(arco(u0+st*(k+.5),st-.2,y0+1.72,y0+2.45))
    for dv,to in((0,-50),(-.0,50)):pass
    for v,to in((D-.0,-50),(D+T,99)):K.poly('pietra',[(u0,y0),(u1,y0),(u1,y0+hh),(u0,y0+hh)],[[(x,max(y,y0+.001)) for x,y in q] for q in H],fr=lambda s,y,v=v:PT(s,y,v),cell=.5,size=.5,uv=lambda s,y:(s/2,-y/2),to=PT(8,5,to))
    for q in H:
        for i in range(1,len(q)):K.quad('pietra',PT(q[i-1][0],q[i-1][1],D),PT(q[i][0],q[i][1],D),PT(q[i][0],q[i][1],D+T),PT(q[i-1][0],q[i-1][1],D+T),to=PT(sum(p[0] for p in q)/len(q),y0+1.2,D+.15),size=.5) if i!=1 else None
        K.quad('pietra',*[PT(x,y0+.004,v) for x,v in((q[0][0],D-.05),(q[1][0],D-.05),(q[1][0],D+T),(q[0][0],D+T))],to=PT(8,99,D),size=.5)
    for k in range(n+1):
        x=u0+st*k;K.cyl('marmoc',min(max(x,u0+.09),u1-.09),D-.03,[(0,y0),(.12,y0),(.12,y0+.08),(.085,y0+.13),(.072,y0+.2),(.066,y0+1.45),(.08,y0+1.5),(.075,y0+1.54),(.13,y0+1.7),(.14,y0+1.78),(0,y0+1.78)],14)
        sol(max(u0,x-.1),min(u1,x+.1),D-.1,D+T,Y-.1,Y+2.75)
    for k in(0,3):x=u0+st*k;V.quad('vetro',PT(x+.1,y0,D+.12),PT(x+st-.1,y0,D+.12),PT(x+st-.1,y0+2.4,D+.12),PT(x+.1,y0+2.4,D+.12),to=PT(8,5,0));sol(x,x+st,D+.05,D+T,Y-.1,Y+2.7);K.B('noces',x+.1,x+st-.1,Y+.0,Y+.12,D+.09,D+.15);[K.B('noces',xx,xx+.045,Y,Y+1.9,D+.09,D+.15) for xx in(x+.1,x+st-.145)]
    b0,b1,bv=5.8,11.0,13.35;K.B('pietra',b0-.05,b1+.05,Y-.22,Y+.0,D+T,bv+.05,size=.5);K.B('pietra',b0,b1,Y+.86,Y+.98,bv-.2,bv+.02,size=.5);[K.B('pietra',x,x+.2,Y+.86,Y+.98,D+T,bv,size=.5) for x in(b0,b1-.2)]
    prof=[(.05,0),(.05,.08),(.03,.12),(.062,.34),(.028,.66),(.05,.74),(.05,.86)]
    for x in np.arange(b0+.3,b1-.2,.235):K.cyl('pietra',x,bv-.09,[(a,Y+b_) for a,b_ in prof],6)
    for v in(D+.52,D+.75,D+.98):[K.cyl('pietra',x,v,[(a,Y+b_) for a,b_ in prof],6) for x in(b0+.1,b1-.1)]
    for x in(b0+.1,b1-.1):K.B('pietra',x-.12,x+.12,Y,Y+1.02,bv-.21,bv+.03,size=.5)
    sol(b0,b1,bv-.22,bv+.1,Y-.1,Y+1.);sol(b0-.1,b0+.2,D+T,bv,Y-.1,Y+1.);sol(b1-.2,b1+.1,D+T,bv,Y-.1,Y+1.)
    for x in(6.25,10.55):K.cyl('cotto',x,bv-.42,[(0,Y),(.12,Y),(.17,Y+.28),(.18,Y+.33),(0,Y+.31)],12);foglie(x,Y+.33,bv-.42,.36,14);K.cus('gerani',x-.14,x+.14,Y+.42,Y+.62,bv-.56,bv-.28,.7,8,6);sol(x-.2,x+.2,bv-.62,bv-.2,Y-.1,Y+.6)
polif()
# panorama: muro di fuori, canale e palazzi
fac('fuori',(-1.6,D+T),(18.4,D+T),0,9.5,(8,99),[(PF[0]+1.6,Y,PF[1]-PF[0],PF[3]),(4.25+1.6,.004,3.5,3.1)],size=2.)
N_=26;G=[];UVS=[]
for y,vv in((-1.,1.),(14.,0.)):
    r_=[]
    for i in range(N_+1):t=math.pi*i/N_;r_.append(PT(8.4-10*math.cos(t),y,D+T+10*math.sin(t)))
    G.append(r_)
for i in range(N_):X.quad('vista',G[0][i],G[0][i+1],G[1][i+1],G[1][i],uv=((i/N_,1),((i+1)/N_,1),((i+1)/N_,0),(i/N_,0)),to=PT(8.4,5,D+1))
for i in range(N_):X.quad('vista',G[1][i],G[1][i+1],PT(8.4,14,D+T),PT(8.4,14,D+T),uv=((i/N_,.02),((i+1)/N_,.02),(.5,.0),(.5,.0)),to=PT(8.4,5,D+1));X.quad('vista',G[0][i],G[0][i+1],PT(8.4,-1,D+T),PT(8.4,-1,D+T),uv=((i/N_,.99),((i+1)/N_,.99),(.5,.97),(.5,.97)),to=PT(8.4,5,D+1))
# --- cucina con isola di marmo, forno e cappa
mob(6.62,10.0,.0,.62,'-v',()) if 0 else None
def basi(u0,u1,v0,v1,f,n):   # mobili bassi blu con maniglie d'ottone; f = lato delle ante
    K.B('buio',u0+.04,u1-.04,Y,Y+.1,v0+.04,v1-.04);K.B('cuci',u0,u1,Y+.1,Y+.88,v0,v1,size=.7);L=(u1-u0) if f[1]=='v' else (v1-v0)
    for k in range(n):
        a=(u0 if f[1]=='v' else v0)+L*k/n+.012;e=a+L/n-.024
        for y0,y1 in((.13,.62),(.65,.86)):
            if f[1]=='v':q=v1 if f[0]=='+' else v0;s=1 if f[0]=='+' else -1;K.B('cucia',a,e,Y+y0,Y+y1,*sorted((q,q+s*.018)),size=.8);K.B('ottone',(a+e)/2-.07,(a+e)/2+.07,Y+y1-.05,Y+y1-.03,*sorted((q+s*.018,q+s*.04)))
            else:q=u1 if f[0]=='+' else u0;s=1 if f[0]=='+' else -1;K.B('cucia',*sorted((q,q+s*.018)),Y+y0,Y+y1,a,e,size=.8);K.B('ottone',*sorted((q+s*.018,q+s*.04)),Y+y1-.05,Y+y1-.03,(a+e)/2-.07,(a+e)/2+.07)
basi(6.05,6.67,.0,1.65,'+u',3);basi(6.05,6.67,2.35,4.95,'+u',5);basi(6.67,10.6,0,.62,'+v',7)
K.B('marmo',6.05,6.70,Y+.88,Y+.92,0,1.66,size=.4);K.B('marmo',6.05,6.70,Y+.88,Y+.92,2.34,4.97,size=.4);K.B('marmo',6.7,10.6,Y+.88,Y+.92,0,.65,size=.4);sol(6.05,6.7,0,4.97,Y-.1,Y+.95);sol(6.05,10.6,0,.65,Y-.1,Y+.95)
K.B('acciaio',6.05,6.72,Y+.04,Y+.92,1.67,2.33);K.pic('forno','+u',1.7,2.3,Y+.12,Y+.84,6.724);K.pic('fuochi','su',6.1,6.68,1.7,2.3,Y+.924);K.tb('ottone',[(6.76,Y+.66,1.75),(6.76,Y+.66,2.25)],.011,5)
fac('piaz',(6.056,0),(6.056,4.97),Y+.92,Y+1.55,(50,2));fac('piaz',(6.05,.006),(6.95,.006),Y+.92,Y+1.55,(8,50));fac('piaz',(8.15,.006),(8.85,.006),Y+.92,Y+1.55,(8,50));fac('piaz',(10.05,.006),(10.6,.006),Y+.92,Y+1.55,(8,50));fac('piaz',(6.056,1.5),(6.056,2.5),Y+1.55,Y+1.9,(50,2))
G=[[PT(6.05,Y+1.62,1.5),PT(6.62,Y+1.62,1.5),PT(6.62,Y+1.62,2.5),PT(6.05,Y+1.62,2.5)],[PT(6.05,Y+2.05,1.72),PT(6.4,Y+2.05,1.72),PT(6.4,Y+2.05,2.28),PT(6.05,Y+2.05,2.28)],[PT(6.05,C1,1.76),PT(6.34,C1,1.76),PT(6.34,C1,2.24),PT(6.05,C1,2.24)]];K.grid('rame',G,size=.6,to=PT(50,Y+2,2));K.B('ottone',6.05,6.64,Y+1.55,Y+1.63,1.48,2.52)
for v0,v1 in((.02,1.4),(2.6,4.95)):
    K.B('cuci',6.05,6.4,Y+1.55,Y+2.4,v0,v1,size=.7);n=round((v1-v0)/.47)
    for k in range(n):a=v0+(v1-v0)*k/n+.01;K.B('cucia',6.4,6.418,Y+1.57,Y+2.38,a,a+(v1-v0)/n-.02,size=.8);K.B('ottone',6.418,6.436,Y+1.62,Y+1.75,a+.03,a+.045)
K.cus('acciaio',9.95,10.62,Y+.02,Y+2.05,3.98,4.68,.1,10,6) if 0 else None
K.B('acciaio',9.92,10.6,Y+.04,Y+2.05,2.55,3.22,size=.8);K.B('buio',9.915,9.921,Y+.75,Y+.76,2.56,3.21);K.B('ottone',9.88,9.9,Y+.95,Y+1.6,2.62,2.64);K.B('cuci',9.92,10.6,Y,Y+2.4,.66,2.54,size=.7);[K.B('cucia',9.902,9.92,Y+y0,Y+y1,a,a+.60,size=.8) for a in(.68,1.3,1.92) for y0,y1 in((.12,1.2),(1.23,2.38))];[K.B('ottone',9.88,9.902,Y+1.0,Y+1.15,a,a+.02) for a in(1.2,1.34,2.44)];sol(9.9,10.6,.6,3.24,Y-.1,Y+2.4)
K.B('acciaio',7.75,8.45,Y+.921,Y+.93,.12,.52);K.B('acciaios',7.8,8.4,Y+.93,Y+.932,.16,.48);K.tb('ottone',[(8.1,Y+.92,.07),(8.1,Y+1.22,.07),(8.1,Y+1.28,.14),(8.1,Y+1.22,.26)],.013,7)
K.B('cuci',7.5,9.0,Y+.08,Y+.88,2.05,3.05,size=.6);K.B('buio',7.54,8.96,Y,Y+.08,2.1,3.0);[K.B('cucia',7.5+k*.5+.012,7.5+k*.5+.488,Y+.13,Y+.86,2.032,2.05,size=.8) for k in range(3)];[K.B('ottone',7.5+k*.5+.2,7.5+k*.5+.3,Y+.79,Y+.81,2.01,2.032) for k in range(3)];K.B('marmo',7.3,9.2,Y+.88,Y+.94,1.98,3.32,size=.35);sol(7.3,9.2,1.98,3.32,Y-.1,Y+.95)
K.quad('marmo',PT(7.31,Y+.0,1.98),PT(7.31,Y+.9,1.98),PT(7.31,Y+.9,3.32),PT(7.31,Y+.0,3.32),to=PT(-9,Y,2),size=.5);K.B('marmo',7.3,7.36,Y,Y+.9,1.98,3.32,size=.5);K.B('marmo',9.14,9.2,Y,Y+.9,1.98,3.32,size=.5)
def sgab(u,v):K.cyl('noce',u,v,[(0,Y+.62),(.17,Y+.62),(.18,Y+.65),(.17,Y+.68),(0,Y+.67)],14);[K.tb('ottone',[(u+a*.1,Y+.63,v+b*.1),(u+a*.17,Y,v+b*.17)],.011,5) for a in(-1,1) for b in(-1,1)];K.tb('ottone',[(u+.15*math.cos(t),Y+.22,v+.15*math.sin(t)) for t in np.linspace(0,2*math.pi,13)],.008,4);sol(u-.17,u+.17,v-.17,v+.17,Y-.1,Y+.68)
for u in(7.75,8.25,8.75):sgab(u,3.62)
K.cyl('cera',8.6,2.6,[(0,Y+.942),(.12,Y+.942),(.2,Y+1.02),(.21,Y+1.03),(.19,Y+1.025),(.1,Y+.96),(0,Y+.955)],16);[K.cus(m,8.6+du-.045,8.6+du+.045,Y+.98,Y+1.07,2.6+dv-.045,2.6+dv+.045,1.,8,6) for du,dv,m in((.06,.03,'arancio'),(-.06,.04,'limone'),(0,-.06,'mela'),(.02,.08,'arancio'))];K.B('noce',7.5,7.95,Y+.94,Y+.965,2.3,2.58,size=.4)
for u in(7.8,8.7):K.tb('ferro',[(u,C1,2.62),(u,Y+2.05,2.62)],.005,4);K.cyl('rame',u,2.62,[(.14,Y+1.8),(.12,Y+1.9),(.05,Y+2.02),(.0,Y+2.07)],14);K.cyl('lampad',u,2.62,[(0,Y+1.79),(.04,Y+1.81),(.035,Y+1.87),(0,Y+1.9)],10)
K.cyl('mokag',6.35,1.95,[(0,Y+.93),(.05,Y+.93),(.042,Y+1.01),(.034,Y+1.03),(.045,Y+1.12),(.0,Y+1.145)],8);K.cyl('rame',6.5,2.16,[(0,Y+.93),(.1,Y+.93),(.105,Y+1.05),(0,Y+1.06)],14);[K.cyl(m,6.2,3.0+k*.15,[(0,Y+.92),(.05,Y+.92),(.05,Y+1.06+.02*k),(0,Y+1.08+.02*k)],10) for k,m in enumerate(('c4','c5','c2'))]
# --- camera grande: letto, comodini, comò, tappeto
K.xf=T3(0,0,-1.9-.0);v_=0
def letto(u0,vc,Lw,m='velb',mc='coperta2'):   # testata sul muro u=0
    K.xf=None;a,b=vc-Lw/2,vc+Lw/2;K.cus(m,u0,u0+.14,Y+.2,Y+1.35,a-.12,b+.12,.14,10,8);[K.cus(m,u0+.1,u0+.19,Y+.62,Y+1.3,a-.06+(Lw+.12)/4*k+.01,a-.06+(Lw+.12)/4*(k+1)-.01,.3,8,5) for k in range(4)]
    K.B('noces',u0+.1,u0+2.12,Y+.1,Y+.3,a-.02,b+.02,size=.5);K.cus('lenz',u0+.1,u0+2.12,Y+.27,Y+.56,a,b,.14,12,6);K.cus(mc,u0+.72,u0+2.17,Y+.3,Y+.63,a-.06,b+.06,.18,14,8);K.cus('lenz',u0+.68,u0+.98,Y+.56,Y+.65,a-.05,b+.05,.3,12,5)
    n=2 if Lw>1.3 else 1;w=Lw/n;[K.cus('cuscin',u0+.2,u0+.66,Y+.53,Y+.74,a+w*k+.06,a+w*(k+1)-.06,.42,10,6) for k in range(n)];K.cus('cusr' if n>1 else 'blub',u0+.5,u0+.74,Y+.56,Y+.8,vc-.28,vc+.28,.45,10,6)
    G=[[PT(u0+1.45+.55*t,Y+.645+.012*math.sin(s*14+t*3),a-.07+(Lw+.14)*s) for s in np.linspace(0,1,14)] for t in(0,.5,1)];K.grid('plaid',G,size=9,to=PT(1.5,99,vc))
    for s,v in((-1,a-.075),(1,b+.075)):K.grid('plaid',[[PT(u0+1.45+.55*t,Y+.645-q,v+s*.008*math.sin(t*12)) for t in np.linspace(0,1,6)] for q in(0,.15,.3)],size=9,to=PT(1.7,Y,v+s*50))
    sol(u0,u0+2.18,a-.08,b+.08,Y-.1,Y+.65);sol(u0,u0+.2,a-.12,b+.12,Y,Y+1.35)
def comod(u0,v0,l=1):
    K.B('noce',u0+.02,u0+.44,Y+.14,Y+.52,v0,v0+.5,size=.5);K.B('marmo',u0,u0+.46,Y+.52,Y+.55,v0-.02,v0+.52,size=.4);[K.B('ottone',u0+.44,u0+.46,Y+y,Y+y+.02,v0+.18,v0+.32) for y in(.24,.42)];[K.B('ottone',u,u+.03,Y,Y+.14,v,v+.03) for u in(u0+.05,u0+.38) for v in(v0+.03,v0+.44)];sol(u0,u0+.46,v0-.02,v0+.52,Y-.1,Y+.6)
    if l:K.cyl('vetrom',u0+.22,v0+.25,[(0,Y+.55),(.07,Y+.55),(.05,Y+.6),(.09,Y+.7),(.03,Y+.8),(0,Y+.8)],12);K.cyl('paral',u0+.22,v0+.25,[(.15,Y+.8),(.1,Y+1.0)],14);K.cyl('parali',u0+.22,v0+.25,[(.1,Y+1.0),(.148,Y+.8)],14)
letto(0,10.2,1.75);comod(0,8.72 if 0 else 8.7) if 0 else None;comod(0,11.4);comod(0,8.55)
cors(2.0,4.2,9.0,11.4);K.B('noce',4.32,4.8,Y+.12,Y+.95,8.0,9.7,size=.6);K.B('marmo',4.3,4.8,Y+.95,Y+.98,7.98,9.72,size=.4);[K.B('noces',4.305,4.32,Y+y,Y+y+.24,v,v+.82,size=.7) for y in(.15,.42,.69) for v in(8.02,8.86)];[K.B('ottone',4.285,4.305,Y+y+.11,Y+y+.13,v+.34,v+.48) for y in(.15,.42,.69) for v in(8.02,8.86)];sol(4.3,4.8,7.98,9.72,Y-.1,Y+1.)
cornice('specchio','-u',8.45,9.25,Y+1.25,Y+2.1,4.797,'ottone',.05,.03);murano(2.4,9.3,5.85,6,.4,'vetrov');K.cus('velb',2.3,2.72,Y+.12,Y+.46,9.6,10.9,.2,10,6) if 0 else None
cornice('q0','+v',.0+4.0,4.6,Y+1.45,Y+1.88,6.403) if 0 else None;poltrona(3.9,11.2,-math.pi*.72,'ocrav')
# cabina armadio
for v0,v1 in((4.02,4.6),):
    K.B('noces',0,1.95,Y,Y+.08,v0,v1,size=.7);K.B('noces',0,1.95,Y+2.3,Y+2.36,v0,v1,size=.7);[K.B('noces',u,u+.03,Y,Y+2.36,v0,v1,size=.7) for u in(0,.63,1.28,1.92)];K.B('noces',0,1.95,Y+.08,Y+2.3,v0,v0+.02,size=.8);sol(0,1.95,v0,v1,Y-.1,Y+2.3)
    for a in(.03,.66):K.tb('ottone',[(a,Y+1.95,v0+.3),(a+.6,Y+1.95,v0+.3)],.012,6);[K.cus(['giac1','giac2','lenz','giac3','c4','velb','cotto'][(k+int(a*3))%7],a+.05+k*.076,a+.11+k*.076,Y+(.85 if k%3 else .65),Y+1.88,v0+.08,v0+.52,.3,6,5) for k in range(7)]
    for y in(.08,.5,.95,1.4,1.85):K.B('noces',1.31,1.92,Y+y,Y+y+.025,v0,v1,size=.7);[K.cus(m,1.35,1.88,Y+y+.03+j*.075,Y+y+.105+j*.075,v0+.1,v0+.5,.25,8,4) for j,m in enumerate((('c4','velb','ocrav'),('lenz','giac1'),('cotto','salviav','c2'),('giac3','c4'),('blub','lenz'))[int(y*2.2)%5])]
K.B('noces',0,.36,Y+.02,Y+.5,4.75,6.1,size=.6) if 0 else None;cornice('specchio','-u',4.9,5.6,Y+.2,Y+1.95,1.947,'ottone',.03);K.cus('velv',.25,.85,Y+.1,Y+.45,5.0,5.6,.3,10,6);sol(.2,.9,4.95,5.65,Y-.1,Y+.45);lampa(1.0,5.3,6.6,'c')
# --- seconda camera: letto singolo, scrivania, mensole
K.xf=None
def lett2():
    a,b=12.35,13.35;K.B('noce',a,b,Y+.08,Y+.32,9.75,11.9,size=.6);K.B('noce',a,b,Y+.1,Y+1.05,11.88,11.95,size=.6);K.cus('lenz',a+.02,b-.02,Y+.3,Y+.55,9.78,11.86,.15,10,6);K.cus('coperta',a-.02,b+.02,Y+.32,Y+.6,9.72,11.2,.18,10,6);K.cus('cuscin',a+.16,b-.16,Y+.52,Y+.7,11.36,11.8,.42,10,6);sol(a,b,9.72,12,Y-.1,Y+.62)
lett2();K.B('noce',14.35,W,Y+.72,Y+.76,7.0,8.4,size=.5);[K.B('ferro',u,u+.03,Y,Y+.72,v,v+.03) for u in(14.38,14.94) for v in(7.05,8.32)];sol(14.35,W,7.0,8.4,Y-.1,Y+.78);K.B('buio',14.86,14.89,Y+.85,Y+1.25,7.35,8.0);K.pic('tv','-u',7.37,7.98,Y+.87,Y+1.23,14.858);K.B('buio',14.8,14.9,Y+.76,Y+.77,7.55,7.8)
poltrona(13.95,7.7,-math.pi/2 if 0 else math.pi/2,'velb') if 0 else None;K.B('noce',12.21,12.5,Y+1.3,Y+1.335,9.0,10.6,size=.5);K.pic('libri','+u',9.05,9.75,Y+1.335,Y+1.62,12.46);K.B('c4',12.21,12.455,Y+1.335,Y+1.62,9.05,9.75);cornice('q2','+u',10.9,11.5,Y+1.5,Y+1.94,12.203);cors(13.5,14.6,9.2,11.0,'velb','lenz');lampa(13.6,9.0,6.5,'c');radi('-v',13.15,.95,D)
def sedia2(u,v,s,mm='velv'):   # sedia imbottita: schienale verso u (s=1) o -u
    K.cus(mm,u-.24,u+.24,Y+.38,Y+.5,v-.24,v+.24,.3,10,5);K.cus(mm,u+s*.2-.04,u+s*.2+.05,Y+.45,Y+.95,v-.22,v+.22,.3,8,6);[K.lathe('noces',*PT(u+a*.19,0,v+b*.19)[::2],[(0,Y),(.013,Y),(.02,Y+.4),(0,Y+.4)],6) for a in(-1,1) for b in(-1,1)];sol(u-.24,u+.24,v-.24,v+.24,Y-.1,Y+.9)
sedia2(13.95,7.7,-1,'velb')
# --- studio
K.B('noce',3.9,5.3,Y+.74,Y+.79,1.0,1.75,size=.4);K.B('noces',3.94,4.3,Y,Y+.74,1.04,1.71,size=.6);K.B('noces',4.92,5.26,Y,Y+.74,1.04,1.71,size=.6);K.B('noces',4.3,4.92,Y+.3,Y+.74,1.04,1.07,size=.6);[K.B('ottone',u,u+.1,Y+y,Y+y+.015,1.71,1.725) for u in(4.07,5.04) for y in(.2,.44,.64)];sol(3.9,5.3,1.0,1.75,Y-.1,Y+.8)
K.cyl('ottone',5.1,1.2,[(0,Y+.79),(.08,Y+.79),(.08,Y+.81),(.01,Y+.82),(.01,Y+1.12),(0,Y+1.12)],10);K.B('verdeo',5.0,5.2,Y+1.12,Y+1.2,1.12,1.28);K.B('grigioc',4.4,4.78,Y+.79,Y+.8,1.2,1.48);K.B('buio',4.4,4.78,Y+.8,Y+1.04,1.18,1.195);K.B('c4',4.05,4.27,Y+.79,Y+.83,1.25,1.55)
poltrona(4.6,.52,0,'cuoio')
K.B('noces',5.62,5.95,Y,Y+2.5,1.9,4.6,size=.8)
for k in range(3):
    v0=1.95+k*.88
    for y in(.08,.55,1.02,1.49,1.96):K.B('buio',5.612,5.621,Y+y,Y+y+.43,v0,v0+.82);K.pic('libri','-u',v0+.02,v0+(.8 if (k+int(y*3))%3 else .5),Y+y+.005,Y+y+.32,5.608) if not(k==1 and y in(.55,1.02)) else None
sol(5.6,5.95,1.9,4.6,Y-.1,Y+2.5);cornice('mappa','+u',2.3,3.5,Y+1.2,Y+1.96,3.153,'noces',.05,.03);cors(3.5,5.4,2.2,4.2);lampa(4.55,2.6,6.45,'c')
# --- bagno con vasca
K.xf=None;vas=lambda y,a,b:[PT(.52+a*np.sign(math.cos(t))*abs(math.cos(t))**.75,Y+y,1.8+b*np.sign(math.sin(t))*abs(math.sin(t))**.75) for t in np.linspace(0,2*math.pi,25)]
K.grid('cera',[vas(.1,.22,.6),vas(.16,.3,.72),vas(.4,.38,.85),vas(.6,.42,.92),vas(.63,.42,.92),vas(.63,.37,.86),vas(.58,.34,.82)],size=9,crease=60,to=None);K.grid('cerab',[vas(.60,.35,.84),vas(.35,.30,.74),vas(.22,.24,.62),vas(.2,.01,.02)],size=9,crease=60,to=PT(.52,9,1.8));[K.cyl('ottone',u,v,[(0,Y),(.03,Y),(.04,Y+.1),(0,Y+.12)],8) for u in(.3,.74) for v in(1.2,2.4)];K.tb('ottone',[(.06,Y,1.8),(.06,Y+.85,1.8),(.1,Y+.95,1.8),(.24,Y+.93,1.8),(.27,Y+.86,1.8)],.014,7);sol(.05,.95,.85,2.75,Y-.1,Y+.65)
K.B('noce',.95,2.1,Y+.35,Y+.82,.02,.5,size=.5) if 0 else None;K.B('noce',1.75 if 0 else 2.5,3.04,Y+.3,Y+.82,.9,2.3,size=.5);K.B('marmo',2.47,3.05,Y+.82,Y+.86,.87,2.33,size=.4);K.cus('cera',2.56,2.96,Y+.84,Y+.97,1.3,1.9,.4,12,5);K.cus('cerab',2.6,2.92,Y+.95,Y+.975,1.34,1.86,.6,12,4);K.tb('ottone',[(3.0,Y+.86,1.6),(3.0,Y+1.12,1.6),(2.94,Y+1.15,1.6),(2.84,Y+1.1,1.6)],.012,6);sol(2.47,3.05,.87,2.33,Y-.1,Y+.95);cornice('specchio','-u',1.15,2.05,Y+1.2,Y+2.05,3.047,'ottone',.04,.03)
K.xf=T3(2.0,0,0) if 0 else None;K.cus('cera',.35,.75,Y+.4,Y+.82,.02,.2,.2,8,6);K.cus('cera',.38,.72,Y,Y+.4,.14,.66,.5,12,7);K.cus('cera',.36,.74,Y+.37,Y+.44,.16,.68,.55,12,4);sol(.33,.77,0,.68,Y-.1,Y+.8)
K.B('plaid2',1.1,1.75,Y+.007,Y+.022,1.3,2.3);[K.tb('ottone',[(.02,Y+y,3.0),(.02,Y+y,3.6)],.011,6) for y in(1.2,.8)];[K.grid(m,[[PT(.045+.008*math.sin(t*15),Y+y-q,3.05+.5*t) for t in np.linspace(0,1,7)] for q in(0,.18,.36)],size=9,to=PT(50,Y,3)) for y,m in((1.2,'asci'),(.8,'lenz'))];lampa(1.5,1.9,6.5,'c')
# --- corridoio e galleria: quadri, console, applique
K.B('noce',11.72,12.1,Y+.76,Y+.8,3.2,4.6,size=.5);[K.B('noce',11.76,11.8,Y,Y+.76,v,v+.04) for v in(3.26,4.5)];K.B('noce',11.76,12.08,Y+.68,Y+.76,3.24,4.56,size=.5);sol(11.7,12.1,3.2,4.6,Y-.1,Y+.82);cornice('specchio','-u',3.45,4.35,Y+1.2,Y+2.1,12.097,'ottone',.05,.03);K.cyl('vetrom',11.92,3.45,[(0,Y+.8),(.05,Y+.8),(.1,Y+.95),(.05,Y+1.08),(.08,Y+1.16),(0,Y+1.13)],12)
cornice('q0','+u',.6,1.4,Y+1.3,Y+1.88,10.703,'ottone',.035);cornice('q2','+u',1.8,2.6,Y+1.3,Y+1.88,10.703,'ottone',.035);cornice('q3','+v',5.0,5.8,Y+1.3,Y+1.88,5.103,'noces',.035);cornice('q1','-v',4.6,5.6,Y+1.25,Y+1.95,6.297,'noces',.035);cornice('ritratto','-v',10.6,11.1,Y+1.3,Y+1.95,6.297,'ottone',.05)
cors(11.0,11.55,.4,6.0);cors(3.4,10.2,5.4,6.0) ;lampa(11.4,2.0,6.5,'c');lampa(11.4,5.0,6.5,'c');lampa(5.4,5.7,6.5,'c');lampa(2.5,5.0,6.5,'c');giacca(4.35,'giac1') if 0 else None
for f,a,d in(('+v',10.0,6.403),('-v',5.6,D-.003),('+u',7.0,.003)):presa(f,a,d)
presa('+v',9.45,6.403,'inter',1.12);presa('+v',2.7,6.403,'inter',1.12)
K.cyl('ottone',13.6,.9,[(0,C0-.035),(.1,C0-.03),(.1,C0),(0,C0)],10);K.cyl('lampad',13.6,.9,[(0,C0-.2),(.07,C0-.17),(.1,C0-.1),(.08,C0-.03)],12);murano(13.6,.95,6.1,5,.28) if 0 else None
K.tb('ottone',[(13.6,CC,3.4),(13.6,6.9,3.4)],.008,5);K.cyl('vetrob',13.6,3.4,[(.05,6.55),(.17,6.62),(.2,6.74),(.12,6.88),(.03,6.94)],14);K.cyl('lampad',13.6,3.4,[(0,6.6),(.07,6.65),(.08,6.74),(0,6.84)],10)
PTV+=[('tavolino del salone',8.75,Y+.49,9.3,0,'ripiano'),('mensola del camino',5.06,Y+1.21,8.6,90,'ripiano'),('mensola del camino, destra',5.06,Y+1.21,9.95,90,'ripiano'),('libreria del salone',11.8,Y+1.05,10.15,270,'ripiano'),('mobile della TV',5.1,Y+.53,11.6,90,'ripiano'),('parete del salone, sinistra',5.3,Y+1.6,11.98,180,'parete'),('parete del salone, destra',11.3,Y+1.6,11.98,180,'parete'),('angolo del salone',11.5,Y,8.1,270,'terra'),('balcone',8.4,Y,12.9,180,'terra'),
 ('isola della cucina',7.7,Y+.965,2.45,0,'ripiano'),('piano della cucina',6.35,Y+.92,3.9,90,'ripiano'),('piano sotto la finestra',9.4,Y+.92,.3,0,'ripiano'),('parete della cucina',10.58,Y+1.6,4.7,270,'parete'),
 ('comò della camera',4.55,Y+.98,8.3,270,'ripiano'),('comodino della finestra',.22,Y+.55,11.9,90,'ripiano') if 0 else ('comò, a destra',4.55,Y+.98,9.4,270,'ripiano'),('parete sopra il letto',.02,Y+1.9,10.2,90,'parete'),('angolo della camera',.6,Y,7.2,90,'terra'),('panca della cabina',.55,Y+.45,5.3,90,'ripiano'),
 ('mensola della seconda camera',12.35,Y+1.335,10.2,90,'ripiano'),('scrivania della seconda camera',14.6,Y+.76,8.15,270,'ripiano'),('angolo della seconda camera',14.5,Y,11.4,180,'terra'),('parete della seconda camera',14.98,Y+1.6,10.6,270,'parete'),
 ('scrivania dello studio',4.15,Y+.83,1.4,180,'ripiano'),('libreria dello studio',5.7,Y+1.05,3.25,270,'ripiano'),('libreria dello studio, bassa',5.7,Y+.58,3.25,270,'ripiano'),('angolo dello studio',3.6,Y,4.5,90,'terra'),
 ('mobile del bagno',2.7,Y+.86,2.15,270,'ripiano'),('console della galleria',11.9,Y+.8,4.3,270,'ripiano'),('fondo della galleria',11.4,Y,.4,0,'terra'),('parete del corridoio',9.6,Y+1.6,5.11,0,'parete')]
def parq(N=512):   # parquet a spina di pesce (listelli 1:4, si ripete ogni 8)
    U=16;w=tex.wood(256);w=w/w.mean((0,1))*A((176,116,68))*.42+A((176,116,68))*.58;Yy,Xx=np.mgrid[0:N,0:N];x=(Xx+.5)/N*U;y=(Yy+.5)/N*U;i=np.floor(x).astype(int);j=np.floor(y).astype(int);k=(i-j)%8;o=k<4;m=(7-k)
    al=np.where(o,k+x-i,m+y-j);tr=np.where(o,y-j,x-i);pi=np.where(o,i-k,i)%U;pj=np.where(o,j,j-m)%U;rn=np.random.RandomState(5).rand(U,U,3)[pi,pj]
    a=w[((tr*18+rn[...,0]*230).astype(int))%256,((al*34+rn[...,1]*200).astype(int))%256]*(.84+.3*rn[...,2])[...,None];e=np.minimum(np.minimum(tr,1-tr),np.minimum(al,4-al));return (a*np.clip(.55+e/.05*.45,.55,1)[...,None]).astype(np.float32)
if __name__=='__main__':
    TX=tt();TX['parq']=tex.webp(parq(),82);TX['vista']=tex.webp(vista(),80);o=(255,255,255);C=lambda *c:(None,c);L=lambda *c:('legno',c);M=lambda *c:('muro',c)
    MT=[n for n in ast.walk(TR) if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='MAT'][0];exec(ast.get_source_segment(SRC,MT))
    MAT.update(parq=('parq',o),vista=('vista',o),rosa=M(234,196,168),ocra=M(240,212,160),blup=M(168,188,200),salvia=M(196,206,176),crema=M(250,234,202),fuori=M(214,132,96),marmos=('marmo',(236,226,208)),marmoc=('marmo',(240,176,150)),noce=L(150,96,58),noces=L(112,70,44),acciaios=C(120,126,132),gialln=C(230,180,40),velv=C(44,104,92),velvs=C(36,84,76),velb=C(66,92,130),ocrav=C(212,150,60),salviav=C(140,160,120),cuoio=C(140,78,44),tend3=C(206,190,166),cuci=C(48,74,92),cucia=C(58,88,108),rame=C(206,122,80),tap1=C(150,50,44),tap2=C(200,164,110),vetrom=C(240,176,120),vetrov=C(150,196,180),vetrob=C(238,240,236),coperta2=C(222,214,198),gerani=C(206,40,46),fuoco=(None,(255,150,50)),soffl=L(196,146,98),trave=L(132,88,56),batt=M(244,238,226))
    S_=finish(K,2.0);RV=finish(V,9);RX=finish(X,99);ray=raggi(S_,('lampad','parali','neon','paral','vetrob','vetrom','vetrov'))
    LA=[(PT(u0,3.15,v),1.7,6.4) for u0,v in NEON]+[(PT(13.6,3.3,.9),1.3,4.6),(PT(13.6,6.4,3.4),2.2,6.5),(PT(14.2,9.3,4.6),.8,4.)]
    LA+=[(PT(8.4,5.35,9.2),3.4,7.5),(PT(7.8,Y+1.7,2.62),1.0,4.),(PT(8.7,Y+1.7,2.62),1.0,4.),(PT(8.3,6.7,1.6),1.7,5.5),(PT(2.4,5.7,9.3),2.3,6.),(PT(13.6,6.4,9.0),2.0,5.5),(PT(4.55,6.35,2.6),1.9,5.5),(PT(1.5,6.4,1.9),1.7,5.),(PT(1.0,6.5,5.3),.9,3.5),(PT(11.4,6.4,2.0),1.2,4.6),(PT(11.4,6.4,5.0),1.2,4.6),(PT(5.4,6.4,5.7),1.2,4.6),(PT(2.5,6.4,5.0),.9,4.),(PT(5.2,Y+.4,9.27),.7,2.6),(PT(11.7,Y+1.6,6.85),.5,2.4),(PT(.24,Y+.95,11.65),.35,2.),(PT(.24,Y+.95,8.8),.35,2.),(PT(8.4,Y+1.8,12.9),1.6,3.2)]
    luce(S_,ray,[(p_,w_*1.18,r_) for p_,w_,r_ in LA],True,n=64,amb=.5)
    for d in RV.values():d['E']=np.ones_like(d['V'])*9
    for d in RX.values():d['E']=np.ones_like(d['V'])*9
    d=S_['fuori'];d['E']=np.ones_like(d['V'])*.8
    print(sorted(((len(d['F']),m) for m,d in S_.items()),reverse=True)[:32])
    def parti(f):
        o={}
        for m,d in S_.items():
            c=d['V'][d['F']].mean(1);k=f(c[:,0]+7.5,c[:,1],-c[:,2]-T)
            if not k.any():continue
            q,i=np.unique(d['F'][k],return_inverse=True);o[m]=dict(V=d['V'][q],N=d['N'][q],U=d['U'][q],E=d['E'][q],F=i.reshape(-1,3))
        return o
    sc=lambda u,y,v:(u>12.19)&(v>-.2)&(v<6.01)
    N_=[('terra',parti(lambda u,y,v:~sc(u,y,v)&(y<3.68))),('primo',parti(lambda u,y,v:~sc(u,y,v)&(y>=3.68))),('scala',parti(sc)),('vista',RX),('vetro',{'vetro':RV['vetro']})]
    g0=scrivi.__globals__['glb']   # oggetti piccoli senza immagine: colori a 8 bit (il file resta sotto 3 MB)
    scrivi.__globals__['glb']=lambda pa,no,ma,im:g0(pa,[(n,[(m,V,NN,U,np.round(C/257).astype(np.uint8) if U is None else C,F) for m,V,NN,U,C,F in ps]) for n,ps in no],ma,im)
    scrivi('casa-bella.glb',N_,MAT,TX,True,('neon','lampad','parali','vista','fuoco','vetrob'))
    js='const CASB_S = '+json.dumps(SOL,separators=(',',':'))+';\nconst CASB_PT = '+json.dumps([[p[0]]+[round(float(x),2) for x in p[1:5]]+[p[5]] for p in PTV],ensure_ascii=False,separators=(',',':'))+';\nconst CASB_CAV = '+json.dumps(CAV)+', CASB_LIFT = '+json.dumps([[round(float(z),2) for z in q] for q in SLIFT])+', CASB_ELI = '+json.dumps([[round(float(z),2) for z in q] for q in SELI])+';';open('sol-bella.js','w').write(js);print(len(SOL),'solidi',len(PTV),'punti vuoti',len(js),{k:len(v) for k,v in TX.items()})
