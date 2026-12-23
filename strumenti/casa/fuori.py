# Esterni della casa: Baia del Re (ocra rovinato, mattoni in basso) e Sant'Elena (rosso mattone, cornici chiare)
from base import *
K=None
EAVE,SL,RID=6.4,math.tan(math.radians(22)),6.4+4.5*math.tan(math.radians(22))
MW,MH=11.,8.4
def facciata(var,NW=1664,seed=3):
    NH=int(NW*MH/MW);s=NW/MW;n=lambda c,k,o=5:cv2.resize(tex.noise(1024,1024,c,seed+k,o),(NW,NH),interpolation=cv2.INTER_LINEAR);Y=(1-np.mgrid[0:NH,0:NW][0]/NH)*MH;X=np.mgrid[0:NH,0:NW][1]/s;Y=Y.astype(np.float32);X=X.astype(np.float32)
    R=np.random.RandomState(seed)
    # mattoni veri 25 x 5,5 cm + malta
    br=np.ones((NH,NW,3),np.float32)*(178,164,146);h=.068*s;w=.262*s
    for r in range(int(NH/h)+1):
        for k in range(-1,int(NW/w)+1):
            c=A((166,92,66))*R.uniform(.74,1.16)*A((1,R.uniform(.9,1.08),R.uniform(.88,1.1)));x=int((k+(r%2)*.5)*w);y=int(r*h);cv2.rectangle(br,(x+1,y+1),(int(x+w-2),int(y+h-2)),c.tolist(),-1)
    br*=(.78+.42*n(60,9,4))[...,None]
    base=A((206,152,82) if var=='baia' else (166,74,58));a=np.ones((NH,NW,3),np.float32)*base
    a*=(.84+.30*n(5,1,6))[...,None];a=tex.mix(a,np.ones_like(a)*(base*.5+A((225,205,170))*.5),np.clip(n(7,2,5)*2.2-1.15,0,.55 if var=='baia' else .3))
    a*=(.95+.09*n(160,4,2))[...,None]
    # colature sotto i davanzali e la gronda
    st=np.zeros((NH,NW),np.float32)
    for x0,yb in [(q[1]+T,q[2]) for q in WIN if q[0]=='F']+[(2.2,3.6),(5,6.3),(8,6.3),(10,6.3)]:
        for k in range(7):
            x=x0+R.uniform(-.1,1.05);L=R.uniform(.5,1.7);d=np.exp(-((X-x-.02*np.sin(Y*5+k))/(R.uniform(.02,.06)))**2);st=np.maximum(st,d*np.clip((Y-(yb-L))/L,0,1)*(Y<yb)*R.uniform(.25,.6))
    a*=(1-(.42 if var=='baia' else .28)*st)[...,None]
    q=n(4,6,6);q2=n(22,7,5)
    if var=='baia':
        lim=.95+(q-.5)*2.4+(q2-.5)*.75;up=np.clip((n(6,11,6)+.18*(q2-.5)-.665)*16,0,1)*np.clip((5.2-Y)/2.5,0,1);m=np.clip(np.maximum((lim-Y)*14,up),0,1)
    else:
        lim=.42+(q-.5)*1.1+(q2-.5)*.4;m=np.clip(np.maximum((lim-Y)*14,np.clip((n(6,12,6)+.2*(q2-.5)-.76)*16,0,1)*np.clip((4-Y)/2,0,1)),0,1)
    # bordo dell'intonaco: ombra e strato chiaro
    e=np.clip(cv2.GaussianBlur(m,(0,0),5)*2,0,1)-m;a=tex.mix(a,np.ones_like(a)*(214,200,176),np.clip(e,0,1)*.65);sh=np.clip(cv2.GaussianBlur(np.roll(1-m,(3,2),(0,1)),(0,0),2.2),0,1)
    im=tex.mix(a,br*(1-.42*sh)[...,None],m)
    # umidità: fascia scura con il salnitro sopra
    um=np.clip(1.25+(q2-.5)*1.1+(q-.5)*.9-Y,0,1);im*=(1-.40*np.clip(um*1.5,0,1))[...,None]*(1-np.array((.02,-.03,.05),np.float32)*np.clip(um*2,0,1)[...,None]);sa=np.exp(-((um-.1)/.09)**2)*n(40,13,3);im=tex.mix(im,np.ones_like(im)*(226,218,200),np.clip(sa*.55,0,.5))
    im*=(1-.45*np.clip((.22+(q2-.5)*.3-Y)/.2,0,1))[...,None]
    return np.clip(im,0,255)
def legnov(N=256):   # legno verniciato: venature fini in verticale
    g=cv2.resize(np.random.RandomState(4).rand(5,N//2).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC);n=tex.noise(N,N,5,3,5);return np.ones((N,N,3),np.float32)*205*(.82+.2*g+.16*n)[...,None]
def coppi(N=512):   # 8 file di coppi per lato, ognuno col suo colore, ombra nei canali e sotto il coppo sopra
    Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N;R=np.random.RandomState(2);r=(Y*5).astype(int)%5;c=(X*8).astype(int)%8;t=R.rand(5,8).astype(np.float32)[r,c];hu=R.rand(5,8).astype(np.float32)[r,c];u=(X*8)%1;w=(Y*5)%1
    p=np.sqrt(np.clip(1-((u-.5)/.36)**2,0,1));a=np.array((182,106,74),np.float32)*(.30+.78*p)[...,None]*(.76+.42*t)[...,None];a=tex.mix(a,np.ones_like(a)*(196,160,122)*(.3+.78*p)[...,None],(hu>.72)*.55);a*=(1-.55*np.exp(-w*16))[...,None]*(.9+.18*tex.noise(N,N,30,6,4))[...,None];ml=np.clip(tex.noise(N,N,9,8,5)*2.4-1.35,0,.55);return tex.mix(a,np.ones_like(a)*(96,92,66)*(.4+.6*p)[...,None],ml)
def scuro(N=128,M=384):
    im=np.ones((M,N,3),np.float32)*(48,92,62);Y=np.mgrid[0:M,0:N][0]
    for y0,y1 in((22,176),(206,362)):
        k=((Y[y0:y1,12:N-12]-y0)%11)/11.;im[y0:y1,12:N-12]*=(.5+.75*k)[...,None]
        cv2.rectangle(im,(11,y0-1),(N-12,y1),(28,56,38),2)
    im*=(.84+.3*cv2.resize(tex.noise(256,256,7,5,5),(N,M)))[...,None];cv2.rectangle(im,(0,0),(N-1,M-1),(30,60,40),2);return im
def vetro(seed,ten=True,w=192,h=288):
    r=np.random.RandomState(seed);Y,X=np.mgrid[0:h,0:w].astype(np.float32);a=np.ones((h,w,3),np.float32)*(38,46,52)*(1.25-.5*Y/h)[...,None]
    if ten:
        for s in(0,1):
            xx=X if s==0 else w-1-X;k=(xx<w*(.33+.05*np.sin(Y/h*3)));c=(.78+.2*np.sin(xx/5.2+np.sin(Y/60)))[...,None]*A((214,206,190));a=np.where(k[...,None],c*.72,a)
    a+=(np.clip(1-np.abs((X+Y*.7-w*(.7+.5*r.rand()))/34),0,1)*46)[...,None]*A((.9,1,1.08));im=Image.fromarray(np.clip(a,0,255).astype(np.uint8));return im
def fai(var):
    global K;K=Casa(dict(mattoni=1.,coppi=1.7,pietra=2.,legno=1.2));V=Casa({});CA=Casa({});R=np.random.RandomState(5 if var=='baia' else 8)
    civ,nome=('3060','baia') if var=='baia' else ('1332','elena')
    # atlante
    it={}
    for k in range(3):it['v%d'%k]=vetro(k)
    it['vb']=vetro(7,False,128,192);it['vg']=vetro(9,False,192,128)
    it['scuro']=Image.fromarray(np.clip(scuro(),0,255).astype(np.uint8))
    c=(238,234,222);im=Image.new('RGB',(256,150),c);d=ImageDraw.Draw(im);d.rectangle((5,5,250,144),outline=(20,20,20),width=6);d.text((128,76),civ,font=FN(1,82),fill=(150,24,20) if var=='baia' else (20,20,20),anchor='mm');it['civ']=im
    im=Image.new('RGB',(512,330),(246,242,230));d=ImageDraw.Draw(im);d.rectangle((0,0,512,92),fill=(188,30,28));d.text((256,46),'AFFITTASI',font=FN(1,66),fill=(255,255,255),anchor='mm');d.text((256,132),'Casa con magazzino e riva',font=FN(1,27),fill=(30,30,30),anchor='mm');d.text((256,196),'1.000 schei al mese',font=FN(1,42),fill=(188,30,28),anchor='mm');d.text((256,250),'+ 1.000 di caparra',font=FN(1,34),fill=(30,30,30),anchor='mm');d.text((256,298),'Si visita liberamente',font=FN(0,24),fill=(60,60,60),anchor='mm');it['cart']=im
    im=Image.new('RGB',(96,128),(196,160,84));d=ImageDraw.Draw(im)
    for j,t in enumerate(('AVICOLLI' if 0 else 'INT. 1','MAGAZZ.')):d.rectangle((10,14+j*56,66,40+j*56),fill=(250,248,238));d.text((38,27+j*56),t,font=FN(1,11),fill=(20,20,20),anchor='mm');d.ellipse((72,18+j*56,90,36+j*56),fill=(30,30,30),outline=(240,220,160),width=2)
    it['camp']=im
    im=Image.new('RGB',(128,192),(202,198,186));d=ImageDraw.Draw(im);d.rectangle((3,3,124,188),outline=(120,118,110),width=3);d.rectangle((24,26,104,80),fill=(60,66,70));d.rectangle((34,38,94,56),fill=(210,222,190));d.text((64,47),'04713',font=FN(1,16),fill=(20,30,20),anchor='mm');d.ellipse((100,100,112,112),fill=(60,60,60));d.text((64,140),'GAS',font=FN(1,24),fill=(170,130,20),anchor='mm');it['gas']=im
    im=im.copy();d=ImageDraw.Draw(im);d.rectangle((20,122,110,160),fill=(202,198,186));d.text((64,140),'LUCE',font=FN(1,22),fill=(30,80,150),anchor='mm');it['luce']=im
    AT=atlante(it,1024)
    # muri con i buchi veri
    H={l:[rec(a+(T if 1 else 0),y,w,h) for q,a,y,w,h in WIN if q==l] for l in'FBLR'}
    H['F']+=[rec(POR[0]+T,0,POR[1]-POR[0],POR[2]),rec(POD[0]+T,0,POD[1]-POD[0],POD[2])]
    def muro(l):
        n=11 if l in'FB' else 9;ext=[(0,0),(n,0),(n,EAVE),(0,EAVE)] if l in'FB' else [(0,0),(9,0),(9,EAVE),(4.5,RID),(0,EAVE)]
        fr={'F':lambda a,y:(a-5.5,y,0),'B':lambda a,y:(a-5.5,y,-9),'L':lambda a,y:(-5.5,y,-a),'R':lambda a,y:(5.5,y,-a)}[l];to={'F':(0,2,99),'B':(0,2,-99),'L':(-99,2,-4),'R':(99,2,-4)}[l]
        E=1.1;K.poly('fac',ext,H[l],fr=fr,cell=.55,size=E,uv=(lambda a,y:(a/11,1-y/MH)) if l=='F' else (lambda a,y:(1-a/11,1-y/MH)) if l=='B' else (lambda a,y:(.09+a/11,1-y/MH)) if l=='L' else (lambda a,y:(.93-a/11,1-y/MH)),to=to)
    for l in'FBLR':muro(l)
    pr=(236,230,214)
    def vano(l,a,y,w,h,pav=True):   # spallette fino al filo del telaio (18 cm)
        for m,q in(('spal',(a-.0,a,y,y+h)),('spal',(a+w,a+w,y,y+h))):
            p0,p1=P2(l,q[0],y,-T),P2(l,q[0],y+h,-T+.2);c=P2(l,a+w/2,y+h/2,-T);K.quad(m,(p0[0],y,p0[2]),(p1[0],y,p1[2]),(p1[0],y+h,p1[2]),(p0[0],y+h,p0[2]),to=c)
        for yy in(y,y+h):
            z=[P2(l,a,yy,-T),P2(l,a+w,yy,-T),P2(l,a+w,yy,-T+.2),P2(l,a,yy,-T+.2)];K.quad('spal',*z,to=P2(l,a+w/2,y+h/2,-T))
    F_=lambda l:{'F':'-v','B':'+v','L':'-u','R':'+u'}[l]
    def vpic(KK,n,l,a0,a1,y0,y1,d):   # immagine rivolta fuori sul lato l
        dd={'F':d,'B':D-d,'L':d,'R':W-d}[l];KK.pic(n,F_(l),a0,a1,y0,y1,dd)
    j=0
    for l,a,y,w,h in WIN:
        vano(l,a,y,w,h);su=y>3.4;g=not su
        # telaio bianco/verde, montante e traversa
        t=.05;d0,d1=-T+.13,-T+.18;tm='telb'
        for q in((a,a+w,y,y+t),(a,a+w,y+h-t,y+h),(a,a+t,y,y+h),(a+w-t,a+w,y,y+h))+(((a+w/2-.03,a+w/2+.03,y,y+h),) if w>.65 else ()):K.L2(tm,l,*q,d0-.02,d1)
        if h>1.1 and su:K.L2(tm,l,a,a+w,y+h*.68,y+h*.68+.03,d0-.01,d1)
        vpic(V,('v%d'%(j%3)) if h>1.1 and su else 'vb' if w<h else 'vg',l,a,a+w,y,y+h,-T+.17);j+=1
        # davanzale in pietra d'Istria
        K.L2('pietra',l,a-.09,a+w+.09,y-.075,y,-T-.12,-T+.14,size=.4)
        if var=='elena' and su:   # cornici chiare
            b=.13
            for q in((a-b,a,y-.0,y+h+b),(a+w,a+w+b,y-.0,y+h+b),(a,a+w,y+h,y+h+b)):K.L2('pietra',l,*q,-T-.045,-T+.02,size=.5)
            K.L2('pietra',l,a-b-.05,a+w+b+.05,y+h+b,y+h+b+.055,-T-.1,-T+.01,size=.5)
        elif su:K.L2('pietra',l,a-.06,a+w+.06,y+h,y+h+.10,-T-.02,-T+.02,size=.5)
        if g:   # inferriata
            for k in range(int(w/.13)+1):p=[P2(l,a+.02+(w-.04)*k/int(w/.13),yy,-T+.05) for yy in(y,y+h)];K.tube('ferro',p,.011,5)
            for q in(.33,.67):K.tube('ferro',[P2(l,a,y+h*q,-T+.05),P2(l,a+w,y+h*q,-T+.05)],.012,5)
        else:   # scuri in legno verdi: aperti contro il muro, qualcuno socchiuso
            sw=w/2;off=.15 if var=='elena' else .02
            for s in(-1,1):
                ang=0 if R.rand()<.74 else R.uniform(.35,.8);hx=a-off if s<0 else a+w+off;L_=sw
                def pt(r,yy,q):   # r lungo l'anta dal cardine, q spessore
                    al=s*r*math.cos(ang)-s*q*math.sin(ang);de=-T-.05-r*math.sin(ang)-q*math.cos(ang);return P2(l,hx+al,yy,de)
                y0,y1=y-.01,y+h+.02;r=ATL['scuro']
                for q,to in((.035,-9),(0.,9)):
                    c=[pt(0,y0,q),pt(L_,y0,q),pt(L_,y1,q),pt(0,y1,q)];nm=A(pt(L_/2,y,.5))-A(pt(L_/2,y,0));K.quad('atl',*c,uv=((r[0],r[3]),(r[2],r[3]),(r[2],r[1]),(r[0],r[1])),to=A(c[0])+nm*(40 if to<0 else -40))
                for r0 in(0,L_):
                    c=[pt(r0,y0,0),pt(r0,y0,.035),pt(r0,y1,.035),pt(r0,y1,0)];nm=A(pt(L_/2,y,0));K.quad('verde',*c,to=A(c[0])*2-nm)
                c=[pt(0,y1,0),pt(L_,y1,0),pt(L_,y1,.035),pt(0,y1,.035)];K.quad('verde',*c,to=(c[0][0],99,c[0][2]))
                for yy in(y+.18,y+h-.18):K.tube('ferro',[P2(l,hx-s*.03,yy,-T),P2(l,hx+s*.12,yy,-T-.09)],.012,5)
    # portone a due ante e porta dell'appartamento
    a,b,h=POR;vano('F',a,0,b-a,h);K.L2('pietra','F',a-.16,a,0,h+.16,-T-.05,-T+.04,size=.5);K.L2('pietra','F',b,b+.16,0,h+.16,-T-.05,-T+.04,size=.5);K.L2('pietra','F',a,b,h,h+.16,-T-.05,-T+.04,size=.5);K.L2('pietra','F',a-.05,b+.05,-.02,.035,-T-.12,-T+.2,size=.4)
    d0=-T+.12;m=(a+b)/2
    for s in(-1,1):
        x0,x1=(a+.03,m-.008) if s<0 else (m+.008,b-.03);n=7
        for k in range(n):
            q0=x0+(x1-x0)*k/n;q1=x0+(x1-x0)*(k+1)/n-.008;K.L2('verdel','F',q0,q1,.05,h-.02,d0,d0+.05,size=.6)
        for yy in(.22,1.2,2.2):K.L2('verdes','F',x0+.02,x1-.02,yy,yy+.13,d0-.035,d0,size=.5)
        for yy in(.285,2.265):K.L2('ferro','F',*sorted(((a+.02 if s<0 else b-.02),(a+.72 if s<0 else b-.72))),yy-.03,yy+.03,d0-.048,d0-.035)
        for k in range(5):
            for yy in(.285,1.265,2.265):
                p=P2('F',x0+.12+k*(x1-x0-.24)/4,yy,d0-.04);K.xf=T3(*p,rx=math.pi/2);K.lathe('ferro',0,0,[(.018,-.012),(.018,.0),(.008,.012),(0,.014)],6);K.xf=None
        K.L2('spal','F',a+.03,b-.03,0,.05,d0,d0+.06)
    K.tb('ottone',[(m+.10,1.15,d0-.05),(m+.10,1.15,d0-.11),(m+.10,1.42,d0-.11),(m+.10,1.42,d0-.05)],.013,6);K.L2('ottone','F',m-.13,m-.07,1.0,1.14,d0-.05,d0-.034)
    a,b,h=POD;vano('F',a,0,b-a,h)
    for q in((a-.14,a,0,h+.14),(b,b+.14,0,h+.14),(a,b,h,h+.14)):K.L2('pietra','F',*q,-T-.05,-T+.04,size=.5)
    K.L2('pietra','F',a-.06,b+.06,0,.09,-T-.30,-T+.2,size=.3)
    for q in((a,a+.06,.09,h),(b-.06,b,.09,h),(a,b,2.13,2.2),(a,b,h-.06,h)):K.L2('telv','F',*q,-T+.1,-T+.17)
    vpic(V,'vg','F',a+.06,b-.06,2.2,h-.06,-T+.15)
    for k in range(6):K.tube('ferro',[P2('F',a+.12+k*(b-a-.24)/5,yy,-T+.08) for yy in(2.2,h-.06)],.010,5)
    K.L2('verdel','F',a+.06,b-.06,.1,2.13,-T+.13,-T+.17,size=.6)
    for y0,y1 in((.25,.9),(1.05,1.95)):
        for q in((a+.16,a+.2,y0,y1),(b-.2,b-.16,y0,y1),(a+.16,b-.16,y0,y0+.04),(a+.16,b-.16,y1-.04,y1)):K.L2('verdes','F',*q,-T+.105,-T+.13)
        K.L2('verdel','F',a+.24,b-.24,y0+.08,y1-.08,-T+.115,-T+.13,size=.4)
    K.L2('ottone','F',b-.14,b-.09,.98,1.16,-T+.1,-T+.13);p=P2('F',b-.115,1.06,-T+.07);K.xf=T3(*p,rx=math.pi/2);K.lathe('ottone',0,0,[(.0,.04),(.026,.03),(.03,.01),(.018,-.02),(.012,-.04)],10);K.xf=None
    K.L2('ottone','F',a+.35,b-.35,.98,1.03,-T+.122,-T+.128)
    # lampada sopra la porta, civico, campanello, cassetta, contatori
    m=(a+b)/2;K.tb('ferro',[(m,2.95,-T),(m,3.0,-T-.12),(m,2.98,-T-.26),(m,2.9,-T-.28)],.012,6);K.cyl('ferro',m,-T-.28,[(.0,2.93),(.05,2.9),(.15,2.80),(.155,2.79)],12);K.cyl('lampa',m,-T-.28,[(.02,2.8),(.055,2.77),(.05,2.71),(.0,2.69)],10)
    K.L2('spal','F',a-.48,a-.18,1.86,2.04,-T-.02,-T);vpic(K,'civ','F',a-.48,a-.18,1.86,2.04,-T-.021)
    K.L2('ottone','F',a-.33,a-.19,1.35,1.54,-T-.02,-T);vpic(K,'camp','F',a-.33,a-.19,1.35,1.54,-T-.021)
    q0=8.12
    K.L2('rosso','F',q0+.30,q0+.62,1.12,1.4,-T-.09,-T);K.L2('ferro','F',q0+.34,q0+.58,1.33,1.345,-T-.095,-T-.088)
    for i,n in enumerate(('gas','luce')):K.L2('grigio','F',7.78+i*.0,8.10+i*.0,.45+i*.52,.93+i*.52,-T-.14,-T);vpic(K,n,'F',7.78,8.10,.45+i*.52,.93+i*.52,-T-.141)
    K.tb('giallo',[(7.86,.0,-T-.04),(7.86,.46,-T-.04)],.016,6);K.tb('giallo',[(7.72,.6,-T-.06),(7.72,3.12,-T-.05),(7.70,3.2,-T-.05),(7.5,3.2,-T-.05),(7.5,3.2,-T+.05)],.014,6);K.tb('giallo',[(7.72,.6,-T-.06),(7.79,.6,-T-.06)],.014,6)
    K.tb('grigio',[(8.03,1.45,-T-.03),(8.03,3.35,-T-.03),(2.0,3.42,-T-.03),(-.24,3.42,-T-.03)],.011,5)
    # tetto a due falde in coppi con sporto, travetti e colmo
    ov=.42;ex=.28
    for s in(-1,1):
        zc=-4.5;ze=zc+s*(4.5+ov);ye=EAVE-ov*SL
        for dy,mt in((.13,'coppi'),(0.,'legnos')):
            c=[(-5.5-ex,ye+dy,ze),(5.5+ex,ye+dy,ze),(5.5+ex,RID+dy,zc),(-5.5-ex,RID+dy,zc)];L=math.hypot(4.5+ov,(4.5+ov)*SL);K.quad(mt,*c,uv=((0,L/1.7),((11+2*ex)/1.7,L/1.7),((11+2*ex)/1.7,0),(0,0)),to=(0,99,ze*3) if dy else (0,-99,zc),size=.7)
        K.quad('coppib',(-5.5-ex,ye,ze),(5.5+ex,ye,ze),(5.5+ex,ye+.13,ze),(-5.5-ex,ye+.13,ze),to=(0,0,ze*50+s*50))
        # bocche dei coppi in gronda (mezzi tubi) e travetti
        for k in range(int((11+2*ex)/.2125)):
            x=-5.5-ex+.106+k*.2125;K.xf=T3(x,ye+.115,ze,rx=0);K.poly('coppib',[(.085*math.cos(t),.085*math.sin(t)) for t in np.linspace(0,math.pi,7)],fr=lambda u,v:(u,v,s*.025),to=(0,0,s*50));K.xf=None
        for k in range(12):K.quad('legnos',*[(-5.3+k*.96+o,ye-.0+(-.09 if lo else 0)+(0 if e else 0)+(ov-.04)*SL*(0 if e else 1),ze+(-s*.04 if e else -s*ov)) for o,lo,e in((0,1,1),(0,1,0),(.09,1,0),(.09,1,1))],to=(-5.3+k*.96,-9,ze));[K.quad('legnos',(x,ye+.015,ze-s*.04),(x,ye-.09+.015,ze-s*.04),(x,ye-.09+(ov-.04)*SL,ze-s*ov),(x,ye+(ov-.04)*SL,ze-s*ov),to=(x+q,ye,ze)) for x,q in((-5.3+k*.96,-9),(-5.3+k*.96+.09,9))]
        # grondaia e pluviali
        zg=ze+s*.07;K.tube('rame',[(-5.5-ex,ye+.02,zg),(5.5+ex,ye-.02,zg)],.065,8)
        x=-5.42 if s>0 else 5.3;K.tube('rame',[(x,ye-.02,zg),(x,ye-.14,zg-s*.02),(x,ye-.42,(.07 if s>0 else -9.07)),(x,2.,(.07 if s>0 else -9.07)),(x,.12,(.07 if s>0 else -9.07)),(x,.05,(.16 if s>0 else -9.16))],.042,8)
        for y in(1.,3.2,5.2):K.tube('ferro',[(x-.06,y,.0 if s>0 else -9.),(x-.06,y,.1 if s>0 else -9.1),(x+.06,y,.1 if s>0 else -9.1),(x+.06,y,.0 if s>0 else -9.)],.008,4)
    for x in(-5.5-ex,5.5+ex):   # bordi dei timpani
        for s in(-1,1):K.quad('coppib',(x,EAVE-ov*SL,-4.5+s*(4.5+ov)),(x,EAVE-ov*SL+.13,-4.5+s*(4.5+ov)),(x,RID+.13,-4.5),(x,RID,-4.5),to=(x*9,5,-4.5))
    for k in range(29):K.tube('coppib',[(-5.78+k*.4,RID+.12+.02,-4.5),(-5.78+k*.4+.42,RID+.105+.02,-4.5)],[.115,.1],8)
    # camino veneziano a campana sul fianco della cucina
    cx,cz=5.5,-(2.8+T);w=.36;wf=.26
    K.box('camino',5.5,5.74,3.3,7.2,cz-wf,cz+wf,size=.6,skip='l');K.box('camino',5.02,5.74,6.3,8.35,cz-w,cz+w,size=.5);K.poly('camino',[(-wf,2.9),(wf,2.9),(wf,3.3),(-wf,3.3)],fr=lambda u,y:(5.5+.24*(y-2.9)/.4,y,cz+u),to=(9,0,cz))
    K.box('pietra',4.97,5.79,8.33,8.41,cz-w-.05,cz+w+.05,size=.4)
    K.xf=T3(5.38,0,cz);K.lathe('camino',0,0,[(.30,8.4),(.32,8.6),(.50,9.05),(.55,9.12),(.55,9.2),(.44,9.22),(.42,9.3),(.0,9.34)],20,crease=30);K.xf=None
    # vasi di gerani sui davanzali e a terra
    def pianta(u,y,v,r,n,fi):
        for k in range(n):
            t,p=R.uniform(0,6.28),R.uniform(0,1)**.5*r;q=R.uniform(.045,.085);c=(u+p*math.cos(t),y+R.uniform(0,r*1.1),v+p*math.sin(t)*.7);m=['foglia','foglia2'][k%2] if R.rand()>fi else ['fiore','fiore2'][R.randint(2)]
            P=A(PT(*c));ax=R.randn(3);ax/=np.linalg.norm(ax);b=np.cross(ax,(0,1,.3));b/=np.linalg.norm(b);g=np.cross(ax,b)
            K.add(m,[P+q*b,P+q*g*.8,P-q*b,P-q*g*.8,P+ax*q*.35],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(1,0,4)[::1],(2,1,4)[::1]],size=9)
            K.add(m,[P+q*b,P+q*g*.8,P-q*b,P-q*g*.8],[(2,1,0),(3,2,0)],size=9)
    for wi in(1,3):
        l,a,y,w_,h_=WIN[wi];
        for k in range(3):
            u=a+.17+k*.3;K.cyl('cotto',u,-T-.055,[(.0,y),(.055,y),(.075,y+.13),(.082,y+.13),(.082,y+.155),(.066,y+.155),(.06,y+.13),(0,y+.13)],10);pianta(u,y+.18,-T-.06,.12,26,.34)
    for u,sc in((8.6,1.),(8.95,.8),(5.95,1.1),(2.05,1.2)):
        K.cyl('cotto',u,-T-.36,[(.0,0),(.13*sc,0),(.18*sc,.3*sc),(.2*sc,.3*sc),(.2*sc,.35*sc),(.165*sc,.35*sc),(.16*sc,.3*sc),(0,.3*sc)],14);pianta(u,.4*sc,-T-.36,.26*sc,70,.1 if u>8 else .28)
    # panni stesi: filo su staffe tra due finestre
    y0=4.02;v0=-T-.42;x0,x1=3.0,7.0
    for x in(x0,x1):K.tb('ferro',[(x,y0-.02,-T),(x,y0,v0-.03)],.012,5);K.tb('ferro',[(x,y0-.28,-T),(x,y0-.02,v0+.1)],.009,5)
    for dv in(0,.2):K.tb('filo',[(x0+(x1-x0)*t,y0-.05*math.sin(math.pi*t),v0+dv) for t in np.linspace(0,1,9)],.004,4)
    def panno(m,x,w_,h_,dv,forma=None):
        n,k=9,7;G=[]
        for i in range(k):
            r=[]
            for j_ in range(n):
                t=j_/(n-1);s=i/(k-1);xx=x+w_*(t-.5)*(1 if forma!='m' or s<.32 or 1 else 1)
                if forma=='m':xx=x+(w_ if s<.30 else w_*.60)*(t-.5)
                r.append(PT(xx,y0-.05-h_*s-.0,v0+dv+.035*math.sin(t*7+x*3+s*1.5)*(.3+s)))
            G.append(r)
        K.grid(m,G,size=9,to=PT(x,3,-99));K.grid(m,[[(p[0],p[1],p[2]-.006) for p in r] for r in G],size=9,to=PT(x,3,99))
        for t in(-.42,.42):K.B('molletta',x+w_*t-.01,x+w_*t+.01,y0-.09,y0+.0,v0+dv-.012,v0+dv+.012)
    for a_ in(('p1',3.55,.75,.78,0),('p2',4.35,.52,.56,0,'m'),('p3',5.05,.5,.58,0,'m'),('p4',5.75,.62,.42,0),('p5',6.45,.5,.6,0,'m'),('p1',4.8,1.3,.7,.2),('p6',6.2,.36,.5,.2),('p6',6.65,.34,.5,.2),('p4',3.5,.3,.42,.2)):panno(*a_)
    # tubo dell'acqua, rubinetto e un paio di zoccoletti di pietra
    K.tb('grigio',[(1.95,.0,-T-.03),(1.95,.62,-T-.03),(1.95,.62,-T-.12)],.014,6);K.tb('ottone',[(1.95,.62,-T-.1),(1.95,.60,-T-.18),(1.95,.54,-T-.2)],.013,6)
    if var=='elena':K.L2('pietra','F',-T,POR[0]-.16,0,.0+.16,-T-.03,-T,size=.5);K.L2('pietra','F',POR[1]+.16,POD[0]-.14,0,.16,-T-.03,-T,size=.5);K.L2('pietra','F',-T,W+T,3.18,3.29,-T-.045,-T,size=.6)
    # cartello «Affittasi» davanti alla casa (nodo a parte: sparisce quando è affittata)
    CA.B('legnos',6.32,6.39,0,2.05,-1.78,-1.71);CA.B('legnos',7.21,7.28,0,2.05,-1.78,-1.71);CA.B('legnos',6.28,7.32,1.26,1.98,-1.79,-1.755);CA.pic('cart','-v',6.31,7.29,1.29,1.95,-1.792);CA.pic('cart','+v',6.31,7.29,1.29,1.95,-1.753)
    fa=facciata(var)
    TX=dict(fac=tex.webp(fa,82),coppi=tex.webp(coppi()*(1.02 if var=='elena' else .94),84),pietra=tex.webp(cv2.resize(tex.stone(1024),(256,256),interpolation=cv2.INTER_AREA),82),legno=tex.webp(legnov(),84),atl=wp(AT,88))
    o=(255,255,255);C=lambda *c:(None,c)
    MAT=dict(fac=('fac',o),atl=('atl',o),coppi=('coppi',o),pietra=('pietra',o),spal=C(*((206,176,122) if var=='baia' else (196,150,128))),telb=C(222,216,200),telv=C(40,78,52),verde=C(44,86,58),verdel=('legno',(52,98,66)),verdes=('legno',(42,80,54)),legnos=('legno',(120,82,50)),
      coppib=C(170,98,68),rame=C(112,84,62),ferro=C(42,42,42),ottone=C(196,156,82),lampa=C(255,236,190),rosso=C(158,34,30),grigio=C(176,174,164),giallo=C(214,172,44),camino=C(*((214,186,140) if var=='baia' else (188,112,90))),cotto=C(178,96,62),foglia=C(58,112,48),foglia2=C(84,136,58),fiore=C(214,40,52),fiore2=C(236,110,130),
      filo=C(230,230,226),molletta=C(196,150,90),p1=C(238,238,232),p2=C(52,92,160),p3=C(226,120,44),p4=C(120,170,190),p5=C(196,46,52),p6=C(60,60,68))
    RK=finish(K,1.4);RV=finish(V,9);RC=finish(CA,9)
    # a terra davanti: il terreno fa ombra (contatto)
    g=dict(RK);ray=raggi(RK,('filo',));luce(RK,ray,[],False,48,dist=1.6)
    for d in RK.values():
        y=d['V'][:,1];d['E']=np.clip(.25+.98*d['E'],.3,1.05)*np.clip(.72+y/.5*.28,.72,1)[:,None]
    for r in(RV,RC):
        for d in r.values():d['E']=np.ones_like(d['V'])
    scrivi(f'casa-{nome}.glb',[('fuori',RK),('vetri',RV),('cartello',RC)],MAT,TX,False)
    Image.fromarray(np.clip(fa,0,255).astype(np.uint8)).resize((832,635)).save(f'fac-{nome}.jpg')
if __name__=='__main__':
    for v in(sys.argv[1:] or('baia','elena')):fai(v)
