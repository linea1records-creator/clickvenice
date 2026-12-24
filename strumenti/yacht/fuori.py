exec(open('base.py').read())
TW,TH=2048,1024
def R(x,y,w,h,i=3): return((x+i)/TW,(y+i)/TH,(x+w-i)/TW,(y+h-i)/TH)
at=Image.new('RGB',(TW,TH),(240,242,244));arr=lambda a:Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def flat(x,y,w,h,a,b,f=6): at.paste(arr(lerp(c(*a),c(*b),noise(w,h,f,f,3))),(x,y));return R(x,y,w,h)
# scafo: colore secondo la quota (da -2,2 a 9,4)
Yb,Yt=-2.2,9.4;H=1024;yv=np.linspace(Yt,Yb,H,dtype=np.float32)[:,None]*np.ones((1,256),np.float32);n=noise(256,H,5,6,4);st=noise(256,H,3,60,3)
a=lerp(c(11,22,50),c(30,52,98),np.clip((yv+1)/10,0,1)**1.3);a=lerp(a,c(86,122,168),np.exp(-((yv-1.0-(n-.5)*1.2)/.55)**2)*.40);a=lerp(a,c(60,92,140),ss(.5,.8,st)*np.clip(1-yv/5,0,1)*.35)
a[(yv[:,0]<.62)&(yv[:,0]>.34)]=c(236,238,240);a[yv[:,0]<=.34]=c(16,18,24);a[yv[:,0]<-.05]=c(96,26,28);at.paste(arr(a),(0,0));HULL=(4/TW,0,252/TW,1)
hv=lambda y:np.clip((Yt-y)/(Yt-Yb),.002,.998)
BIA=flat(260,0,250,200,(233,236,239),(248,250,251));SOF=flat(260,204,250,100,(214,218,222),(228,231,234));ACC=flat(260,308,120,120,(150,158,166),(224,230,234));NER=flat(384,308,126,120,(20,22,26),(40,43,48));CRE=flat(260,432,120,120,(222,214,200),(242,236,226),50);BLU=flat(384,432,126,120,(20,40,84),(34,58,108),40);TEA=flat(260,556,120,120,(150,104,62),(186,136,88),20);GRI=flat(384,556,126,120,(92,98,106),(120,126,134));VER=flat(260,680,120,100,(40,84,34),(92,136,60),20);ORO=flat(384,680,126,100,(176,136,66),(222,186,110));RED=flat(260,784,120,80,(190,30,34),(220,50,52));LUM=flat(384,784,126,80,(255,226,170),(255,240,206))
CARE=flat(1828,0,200,120,(52,56,62),(74,79,86),4)
def t300(x):
    i=Image.new('RGB',(480,228),(63,68,74));d=ImageDraw.Draw(i);f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',170);d.text((40,18),'300',font=f,fill=(240,242,244));d.rectangle([40,204,430,214],fill=(196,40,46));at.paste(Image.new("RGB",(190,96),(63,68,74)),(x-10,121));at.paste(i.resize((160,76),Image.LANCZOS),(x,124));return R(x,124,160,76,0)
T300=t300(1828);T300D=(T300[2],T300[1],T300[0],T300[3])
NAV=flat(260,868,250,60,(14,28,62),(20,36,76))
# vetrate: quattro lastre con riflesso del cielo
GL=[]
for k in range(4):
    X,Y_=np.meshgrid(np.linspace(0,1,128,dtype=np.float32),np.linspace(0,1,256,dtype=np.float32));n=noise(128,256,3,3,3)
    g=lerp(c(66,90,112),c(18,26,36),ss(0,.62,Y_+(n-.5)*.5));g=lerp(g,c(132,164,188),ss(.05,.0,np.abs(X*.55+Y_-.35-.15*k)-.09)*.35);g=lerp(g,c(52,44,36),ss(.6,1,Y_)*.45);g[:,:3]=g[:,-3:]=c(10,12,15);g[:4]=g[-4:]=c(10,12,15);at.paste(arr(g),(516+k*132,0));GL.append(R(516+k*132,0,128,256,0))
# eliporto
h=Image.new('RGB',(1024,1024),(62,68,76));d=ImageDraw.Draw(h);d.ellipse([20,20,1004,1004],outline=(240,240,238),width=26);d.ellipse([190,190,834,834],outline=(238,196,46),width=34)
for r_ in([390,340,446,684],[578,340,634,684],[440,486,584,540]):d.rectangle(r_,fill=(244,244,242))
h=np.asarray(h.resize((512,512),Image.LANCZOS),np.float32)*(.9+.2*noise(512,512,60,60,3))[...,None];at.paste(arr(h),(516,262));PAD=R(516,262,512,512,1)
def nome(t,w,h_,bg,fg,ft='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',sp=1):
    i=Image.new('RGB',(w*3,h_*3),bg);d=ImageDraw.Draw(i);f=ImageFont.truetype(ft,int(h_*3*.62));t=(' '*0).join(t);b=d.textbbox((0,0),t,font=f);k=min(1,w*3*.94/(b[2]-b[0]));f=ImageFont.truetype(ft,int(h_*3*.62*k));b=d.textbbox((0,0),t,font=f);d.text((w*1.5-(b[0]+b[2])/2,h_*1.5-(b[1]+b[3])/2),t,font=f,fill=fg);return i.resize((w,h_),Image.LANCZOS)
at.paste(nome('S E R E N I S S I M A',760,72,(18,32,70),(226,192,118)),(1060,0));NM1=R(1060,0,760,72,0);at.paste(nome('V E N E Z I A',380,48,(18,32,70),(226,192,118)),(1060,76));NM2=R(1060,76,380,48,0)
ns=np.asarray(nome('S E R E N I S S I M A',640,60,(0,0,0),(255,255,255)),np.float32)[...,:1]/255;NB=None
# tenda del beach club illuminato (dietro la vetrata di poppa)
b=Image.new('RGB',(760,240),(52,40,30));d=ImageDraw.Draw(b)
for k in range(5):d.rectangle([k*152+3,4,k*152+148,236],fill=(96,74,52));d.rectangle([k*152+3,4,k*152+148,26],fill=(255,226,170));d.rectangle([k*152+3,150,k*152+148,236],fill=(70,52,38));d.rounded_rectangle([k*152+20,150,k*152+130,205],12,fill=(206,198,184))
b=b.resize((760,240));at.paste(b,(1060,130));BEACH=R(1060,130,760,240,1)
# nome sulla prua: stesso blu dello scafo a quella quota
bg=a[int(hv(6.9)*H),128];rb=np.stack([a[int(hv(q)*H),128] for q in np.linspace(7.25,6.65,60)])[:,None]*np.ones((1,640,1),np.float32);nb=lerp(rb.astype(np.float32),c(232,236,242),ns[...,0]);at.paste(arr(nb).resize((672,92)),(1044,360));at.paste(arr(nb),(1060,376));NB=R(1060,376,640,60,0)
at.save('atlas.png')
tk=noise(256,256,3,40,4);t=lerp(c(158,112,70),c(196,150,102),tk);
for k in range(0,256,32):t[k:k+3]=c(44,34,28);t[k+3:k+32]*=.93+.14*rs.random()
tkw=webp(arr(t),84)
FAR=False;PORTE={k:Y() for k in('acqua','principale','armatore','comando')};lvp=lambda y:'principale' if y<5 else 'armatore' if y<9 else 'comando'
xst=PC([-2.2,-.8,0,3,6,9.4],[37.5,41.2,42.4,43.6,44.3,45.]);YS=lambda x:PC([-38.5,4,8,15,22,36,45],[5.,5.,5.1,8.2,8.3,8.6,9.1])(np.clip(x,-38.5,45))
MB=lambda x:PC([-38.5,-30,-15,0,45],[6.75,7.2,7.5,7.5,7.5])(x)
def hp(X0,y,sd=1):   # punto dello scafo: X0 posizione al bordo, y quota
    X0=np.asarray(X0,float);y=np.asarray(y,float);X0,y=np.broadcast_arrays(X0,y);xs=xst(np.clip(y,-2.2,9.4));x=np.where(X0<12,X0,12+(X0-12)*(xs-12)/33.);u=np.clip((X0-(-2))/47.,0,1);p=np.interp(y,[-2.2,0,4,9],[1.75,2.0,2.7,3.7]);w=MB(np.minimum(X0,0))*(1-u**p)**(.92)
    w=w*np.interp(y,[-2.2,-1.5,-.5,.5,2.5],[.0,.72,.93,.97,1.]);return np.stack([x,y,sd*w],-1)
hw=lambda x:hp(np.minimum(x,45),np.full(np.shape(x),0)+YS(x)-.4)[...,2]
def deckw(y,inn=.17):   # mezza larghezza interna dello scafo a quota y in funzione di x vero
    X=np.linspace(-38.5,45,300);P=hp(X,np.full(300,y));return lambda x:np.maximum(0,np.interp(x,P[:,0],P[:,2])-inn)
GA=(-9.,2.);GY=(.75,3.3)   # vano del tender
def scafo(m,door):
    X=np.unique(np.r_[np.linspace(-38.5,10,9 if FAR else 20),GA,np.linspace(10,45,9 if FAR else 26)]);Yf=[-2.2,-1.5,-.6,.0,.35,.75,2.,3.3,4.2];K=len(Yf)
    for sd in(1,-1):
        rows=[]
        for y in Yf:rows.append(hp(X,y,sd))
        for f in(.5,1.):rows.append(hp(X,4.2+(YS(X)-4.2)*f,sd))
        P=np.array(rows);U=np.dstack([HULL[0]+(HULL[2]-HULL[0])*((P[...,0]+39)/84.5),hv(P[...,1])])
        if sd<0 or FAR:m.surf(P,U,(0,-.05,sd))
        else:
            a,b=[int(np.argmin(abs(X-g))) for g in GA];r0,r1=Yf.index(.75),Yf.index(3.3)
            m.surf(P[:,:a+1],U[:,:a+1],(0,-.05,1));m.surf(P[:,b:],U[:,b:],(0,-.05,1));m.surf(P[:r0+1,a:b+1],U[:r0+1,a:b+1],(0,-.05,1));m.surf(P[r1:,a:b+1],U[r1:,a:b+1],(0,-.05,1));door.surf(P[r0:r1+1,a:b+1],U[r0:r1+1,a:b+1],(0,0,1));Q=P[r0:r1+1,a:b+1].copy();Q[...,2]-=.14;door.surf(Q,m.uvg(Q.shape[0],Q.shape[1],BIA),(0,0,-1))
            for w_ in(0,-1):door.surf([P[r0:r1+1,a:b+1][:,w_],Q[:,w_]],m.uvg(2,Q.shape[0],BIA),(-1 if w_==0 else 1,0,0))
            door.surf([P[r0,a:b+1],Q[0]],m.uvg(2,Q.shape[1],BIA),(0,-1,0))
        # impavesata: dentro bianca, capo di banda in teak
        E=hp(X,YS(X),sd);I=E.copy();I[:,2]=sd*np.maximum(0,abs(E[:,2])-.2);yd=np.where(X<12.9,4.,7.2);D=hp(X,yd,sd);D[:,2]=sd*np.maximum(0,abs(D[:,2])-.2);D[:,1]=yd-.02
        m.surf([I,D],m.uvg(2,len(X),BIA),(0,0,-sd));C=E.copy();C[:,1]+=.05;C2=I.copy();C2[:,1]+=.05;C[:,2]+=sd*.05;m.surf([E,C],m.uvg(2,len(X),TEA),(0,0,sd));m.surf([C,C2],m.uvg(2,len(X),TEA),(0,1,0))
        if not FAR:
            m.sweep(hp(np.linspace(-38.5,44.6,40),3.55,sd)+[0,0,sd*.02],.07,ACC,5,False)
    # specchio di poppa
    y=np.array([-2.2,-1.5,-.6,0,.35,.75,2,3.3,4.2,5.]);w=hp(np.full(10,-38.5),y)[:,2];P=[np.c_[np.full(10,-38.5),y,k*w] for k in(-1,0,1)] if FAR else [];U=[np.c_[np.full(10,mid(BIA)[0]),np.full(10,mid(BIA)[1])]]*3;m.surf(P,np.array(U),(-1,0,0)) if FAR else None
    if not FAR:
        for sd in(1,-1):m.surf([np.c_[np.full(10,-38.5),y,sd*4.45+0*y],np.c_[np.full(10,-38.5),y,sd*np.maximum(4.46,w)]],np.array(U[:2]),(-1,0,0))
        m.q((-38.5,3.38,-4.45),(-38.5,3.38,4.45),(-38.5,5,4.45),(-38.5,5,-4.45),BIA,(-1,0,0));m.q((-38.5,-2.2,-4.45),(-38.5,-2.2,4.45),(-38.5,.96,4.45),(-38.5,.96,-4.45),BIA,(-1,0,0))
    m.q((-38.3,4,6.4),(-38.3,4,-6.4),(-38.3,5,-6.4),(-38.3,5,6.4),BIA,(1,0,0));m.bx((-38.4,5.03,0),(.14,.03,6.7),TEA)
def scafo_dett(m,f):
    for sd in(1,-1):   # finestre dello scafo
        L=[(-34.5+4.1*k,3.0,1.55,2.75) for k in range(6)]+[(6.2+3.9*k,3.0,1.6,2.8) for k in range(6)]+[(17.2+3.3*k,2.5,4.85,6.1) for k in range(4)]
        for i,(x,w,y0,y1) in enumerate(L):
            xs=np.linspace(x,x+w,2 if FAR else 4);ys=np.linspace(y0,y1,2 if FAR else 3);P=np.array([hp(xs,np.full(len(xs),q),sd) for q in ys]);O=P+[0,0,sd*.03];g=GL[i%4];f.surf(O[::-1],f.uvg(len(ys),len(xs),g),(0,0,sd))
        if FAR:continue
        P=hp(np.linspace(27.5,35.5,8),6.95,sd);xs=np.linspace(29.5,36,9);G_=np.array([hp(xs,np.full(9,q),sd)+[0,0,sd*.035] for q in(7.25,6.65)]);u=np.linspace(NB[0],NB[2],9);u=u if sd>0 else u[::-1];m.surf(G_,np.array([np.c_[u,np.full(9,NB[1])],np.c_[u,np.full(9,NB[3])]]),(0,0,sd))
        a=hp(np.array([39.]),5.2,sd)[0];m.cush(a+[0,0,sd*.02],(1.3,1.1,.2),NER,12,6,1);m.sweep([a+[0,.4,sd*.12],a+[0,-.1,sd*.16],a+[.05,-.5,sd*.12]],[.07,.09,.07],ACC,6);m.sweep([a+[-.45,-.25,sd*.14],a+[0,-.55,sd*.14],a+[.45,-.25,sd*.14]],[.03,.1,.03],ACC,6)
def poppa(m,tk,f):
    w=outline(-45.2,-38.5,6.76,1.6,.01);x=np.r_[-45.2+1.6*(1-np.cos(np.linspace(0,np.pi/2,3 if FAR else 8))),np.linspace(-43,-38.5,3)];x=np.unique(x);z=w(x);z[-1]=6.76
    wf=lambda q:np.interp(q,x,z);R_=np.vstack([np.c_[x[::-1],z[::-1]],np.c_[x,-z]]);tk.floor(x,wf,.95,lambda p:np.c_[p[:,0]/3,p[:,2]/2]);n=len(R_);ys=[-1.1,.0,.35,.8,.95];P=[np.c_[R_[:,0]+(0 if y>-.5 else 0),np.full(n,y),R_[:,1]*(1 if y>-.5 else .85)] for y in ys];m.surf(P,np.array([np.c_[np.full(n,.05),hv(np.full(n,min(y,.5) if y<.4 else 2.))] for y in ys]),('c',(-40,0,0)))
    for sd in(1,-1):
        if not FAR:
            for k in range(12):m.bx((-42.35+k*.345,.95+(k+1)*.127,sd*5.68),(.1725+.02,(k+1)*.127,.8),BIA,0,'xzZ');tk.bx((-42.35+k*.345,.95+(k+1)*.254+.012,sd*5.68),(.18,.012,.8),(0,0,.12,.75),0,'xY')
        else:m.q((-42.5,.95,sd*4.6),(-42.5,.95,sd*6.1),(-38.5,4,sd*6.1),(-38.5,4,sd*4.6),BIA,(-1,1,0))
        # ala di fianco alla scala, blu fuori
        m.poly([(-38.5,.4),(-38.5,5.05),(-39.3,4.95),(-41.2,3.6),(-43.0,1.9),(-44.0,1.05),(-44.0,.4)],sd*6.62,.26,NAV)
    m.q((-38.56,.98,-4.45),(-38.56,.98,4.45),(-38.56,3.35,4.45),(-38.56,3.35,-4.45),BEACH,(-1,0,0)) if FAR else None
    if not FAR:PORTE['acqua'].q((-38.56,.98,-4.45),(-38.56,.98,4.45),(-38.56,3.35,4.45),(-38.56,3.35,-4.45),BEACH,(-1,0,0))
    if FAR:return
    for k in range(6):m.bx((-38.62,2.16,-4.45+k*1.78),(.04,1.2,.04),ACC)
    m.bx((-38.62,3.4,0),(.06,.05,4.5),ACC)
    m.q((-38.55,4.05,-3.2),(-38.55,4.05,3.2),(-38.55,4.66,3.2),(-38.55,4.66,-3.2),NM1,(-1,0,0));m.q((-38.55,3.6,-1.5),(-38.55,3.6,1.5),(-38.55,3.98,1.5),(-38.55,3.98,-1.5),NM2,(-1,0,0))
    for z in(-2.6,-.9,.9,2.6):lettino(m,(-41.6,.95,z),np.pi)
    for sd in(1,-1):m.sweep([(-45.0,.95,sd*4.2),(-45.0,1.75,sd*4.2),(-45.35,1.75,sd*4.2),(-45.35,-.9,sd*4.2)],.03,ACC,5);m.sweep([(-45.0,.95,sd*3.7),(-45.0,1.75,sd*3.7),(-45.35,1.75,sd*3.7),(-45.35,-.9,sd*3.7)],.03,ACC,5)
def lettino(m,p,r):
    if FAR:return
    p=np.array(p,float);k,t=np.cos(r),np.sin(r);Q=lambda a,b,c_:p+[a*k+c_*t,b,-a*t+c_*k];m.bx(Q(0,.13,0),(.95,.13,.33),TEA,r);m.bx(Q(-.25,.27,0),(.68,.07,.31),CRE,r)
    A=[Q(.43,.27,s*.31) for s in(-1,1)];B=[Q(.95,.62,s*.31) for s in(-1,1)];nn=np.array(Q(-.5,1,0))-p;m.q(A[0],A[1],B[1],B[0],CRE,nn);m.q(A[0]-[0,.12,0],A[1]-[0,.12,0],B[1]-[0,.12,0],B[0]-[0,.12,0],CRE,-nn);m.bx(Q(.72,.53,0),(.13,.05,.2),BLU,r)
def cus(m,o,sz,uv,r=.22):
    nu,nv=20,6;t=np.linspace(0,2*np.pi,nu+1)+np.pi/4;f=np.linspace(-np.pi/2,np.pi/2,nv+1);sp=lambda x,k:np.sign(x)*np.abs(x)**k
    P=np.array([[(sp(np.cos(b),.3)*sp(np.cos(a),r),sp(np.sin(b),.45),sp(np.cos(b),.3)*sp(np.sin(a),r)) for a in t] for b in f])*np.array(sz)/2+np.array(o);o=np.array(o,float)
    U=np.tile(mid(uv),(nv+1,nu+1,1))+np.dstack([(P[...,0]-o[0])*.012,(P[...,1]-o[1])*.02]);m.surf(P,U,('c',o))
def divano(m,p,l,r,col=None):   # schienale verso -z locale, lungo l
    if FAR:return
    p=np.array(p,float);k,t=np.cos(r),np.sin(r);Q=lambda a,b,c_:p+[a*k+c_*t,b,-a*t+c_*k];col=col or CRE
    m.bx(Q(0,.13,0),(l/2,.11,.45),TEA,r);n=max(1,round(l/.95))
    for i in range(n):
        a=-l/2+(i+.5)*l/n;cus(m,Q(a,.34,.05),(l/n*.99 if abs(k)>.5 else .85,.26,.85 if abs(k)>.5 else l/n*.99),col);cus(m,Q(a,.62,-.33),(l/n*.97 if abs(k)>.5 else .24,.5,.24 if abs(k)>.5 else l/n*.97),col)
        if i%2==0:cus(m,Q(a,.58,-.14),(.42 if abs(k)>.5 else .14,.36,.14 if abs(k)>.5 else .42),BLU)
def tavolo(m,p,a,b,h=.72,sedie=0,vetta=None):
    if FAR:return
    p=np.array(p,float);m.bx(p+[0,h,0],(a,.03,b),vetta or TEA);m.bx(p+[0,h/2,0],(a*.45,h/2-.03,b*.3),ACC)
    for i in range(sedie):
        x=-a+(i+.5)*2*a/sedie
        for sd in(1,-1):
            q=p+[x,0,sd*(b+.42)];m.bx(q+[0,.42,0],(.25,.05,.25),CRE);m.bx(q+[0,.7,sd*.24],(.25,.25,.04),CRE);m.bx(q+[0,.19,0],(.19,.19,.19),TEA,0)
def pianta(m,p,s=1.):
    if FAR:return
    p=np.array(p,float);m.tube(p,p+[0,.6*s,0],.2*s,.3*s,BIA,10);r=np.random.default_rng(int(abs(p[0]*31+p[2]*7)))
    for i in range(9):
        a=i*2.4;l=r.uniform(.35,.6)*s;m.sweep([p+[0,.55*s,0],p+[np.cos(a)*l*.5,.55*s+l*1.1,np.sin(a)*l*.5],p+[np.cos(a)*l,.55*s+l*1.15,np.sin(a)*l]],[.02,.09*s,.01],VER,4,False,.3)
def solaio(m,tk,xa,xf,w,y,th=.42,xt=None,sof=True,cut=None):   # soletta con bordo arrotondato, teak sopra
    R_=loop(xa,xf,w);n=len(R_);cx=(xa+xf)/2
    if FAR:R_=R_[np.r_[0:n-1:3,n-1]];n=len(R_)
    def off(d):
        T=np.gradient(R_,axis=0);T[0]=T[-1]=R_[1]-R_[-2];T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;N=np.c_[-T[:,1],T[:,0]];s_=np.sign((N*(R_-[cx,0])).sum());return R_+N*s_*d
    P=[np.c_[off(d)[:,0],np.full(n,y+h),off(d)[:,1]] for d,h in((-.06,.03),(0,-.04),(.02,-th*.5),(-.12,-th*.9),(-.3,-th))];m.surf(P[::-1],m.uvg(5,n,BIA),('c',(cx,y-.2,0)))
    x=np.unique(np.r_[xa+(1-np.cos(np.linspace(0,np.pi/2,6)))*1.2,np.linspace(xa+1.4,xf-4,5 if FAR else 16),xf-4+4*np.sin(np.linspace(0,np.pi/2,5 if FAR else 10))])
    tk.floor(np.unique(np.r_[x[x<=(xt or xf)],xt or xf]),lambda q:np.maximum(0,w(q)-.05),y+.03,TK);tk.floor(np.linspace(xt,-11.9,3),lambda q:np.maximum(0,w(q)-.05),y+.03,TK) if False else None;m.floor(x,lambda q:np.maximum(0,w(q)-.3),y-th,lambda p:np.c_[np.full(len(p),mid(SOF)[0]),np.full(len(p),mid(SOF)[1])],-1)
def casa(m,f,xa,xf,w,y0,y1,lean=.25,sill=.42,fas=.35,step=2.0):   # parete: zoccolo bianco, vetrata, fascia
    R_=loop(xa,xf,w,step*(2.2 if FAR else 1));cx=(xa+xf)/2;n=len(R_)
    def ring(y):k=(y-y0)/(y1-y0)*lean;return np.c_[cx+(R_[:,0]-cx)*(1-k/((xf-xa)/2)*np.where(R_[:,0]>cx,2.6,1)),np.full(n,y),R_[:,1]*(1-k/6)]
    A,B,C,D=ring(y0),ring(y0+sill),ring(y1-fas),ring(y1);
    if FAR:m.surf([A,B],m.uvg(2,n,BIA),('c',(cx,y0,0)))
    else:
        m.surf([A[1:-1],B[1:-1]],m.uvg(2,n-2,BIA),('c',(cx,y0,0)));PORTE[lvp(y0)].surf([A[:2],B[:2]],m.uvg(2,2,BIA),(-1,0,0));PORTE[lvp(y0)].surf([A[-2:],B[-2:]],m.uvg(2,2,BIA),(-1,0,0))
        for q in(A[1],A[-2]):m.bx((q[0]-.02,(y0+y1-fas)/2,q[2]),(.07,(y1-fas-y0)/2,.07),ACC)
    m.surf([C,D],m.uvg(2,n,BIA),('c',(cx,y1,0)))
    for i in range(n-1):
        a,b,d,e=B[i],B[i+1],C[i+1],C[i];M_=(a+b)/2;ref=np.array((M_[0]-np.clip(M_[0],xa+5,xf-6),0,M_[2]));(PORTE[lvp(y0)] if not FAR and i in(0,n-2) else f).q(a,b,d,e,GL[(i*7+int(y0))%4],ref+1e-6)
def ringhiera(m,v,pts,y,h=1.0):   # lastre di vetro e corrimano
    P=np.array(pts,float)
    if FAR:return
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];k=max(1,round(s[-1]/1.7));t=np.linspace(0,s[-1],k*2+1);Q=np.c_[np.interp(t,s,P[:,0]),np.full(len(t),y+h),np.interp(t,s,P[:,1])]
    m.sweep(Q,.032,ACC,5);v.surf([Q-[0,h-.06,0],Q-[0,.05,0]],np.zeros((2,len(Q),2)),(0,0,1))
    for q in Q[::2]:m.tube(q-[0,h,0],q,.018,.018,ACC,4)
def strisce(g,x0,x1,wo,wi,y,uvf,n=14):   # due strisce ai lati della casa
    x=np.linspace(x0,x1,4 if FAR else n)
    for sd in(1,-1):
        a=np.minimum(wi(x)-.12,wo(x));P=[np.c_[x,np.full(len(x),y),sd*(a+(wo(x)-a)*k)] for k in(0,.5,1)];g.surf(P,np.array([uvf(p) for p in P]),(0,1,0))
TK=lambda p:np.c_[p[:,0]/3,p[:,2]/2]
def scala(m,tk,xa,xb,z,y0,y1,w=.6):
    if FAR:m.q((xa,y0,z-w),(xa,y0,z+w),(xb,y1,z+w),(xb,y1,z-w),BIA,(-1,1,0));return
    n=14
    for k in range(n):x=xa+(k+.5)*(xb-xa)/n;y=y0+(k+1)*(y1-y0)/n;tk.bx((x,y-.02,z),((xb-xa)/n*.6,.025,w),(0,0,.1,.6))
    for sd in(1,-1):m.poly([(xa,y0),(xa+.35,y0),(xb,y1-.32),(xb,y1),(xb-.1,y1)],z+sd*(w+.04),.06,BIA);m.sweep([(xa+.1,y0,z+sd*w),(xa+.1,y0+.95,z+sd*w),(xb,y1+1.0,z+sd*w)],.024,ACC,5)
S1=outline(-32,24,7.42,1.8,.01);S2=outline(-21,16.5,6.75,1.6,8,2.2);S3=outline(-14.5,12.6,5.7,1.5,8,2.2)
H1=outline(-27,14,5.75,.6,.01);H2=outline(-20,17.2,5.7,.8,7.5,2.3);H3=outline(-13.2,13.4,4.75,.8,7,2.2);HT=outline(-4.8,6.2,3.7,1.,4,2.2)
def sopra(m,tk,f,v,w_):
    X=np.r_[np.linspace(-38.3,13,6 if FAR else 20)];dm=deckw(4.);tk.floor(X[X<-26.95] if not FAR else np.linspace(-38.3,-26.9,4),dm,4.,TK);tk.floor(np.array([-27.2,-26.85]),dm,4.,TK);strisce(tk,-26.85,13,dm,H1,4.,TK);df=deckw(7.2);x=np.linspace(12.6,43.6,7 if FAR else 22);tk.floor(x[x>17.3] if not FAR else np.linspace(17.2,43.6,6),df,7.2,TK);strisce(tk,12.6,17.25,df,H2,7.2,TK,8)
    for sd in(1,-1):m.q((12.8,4,sd*5.6),(12.8,4,sd*7.3),(12.8,7.2,sd*7.3),(12.8,7.2,sd*5.6),BIA,(-1,0,0))
    casa(m,f,-27,14,H1,4.03,6.8,.0);casa(m,f,-20,17.2,H2,7.23,10.0,.22);casa(m,f,-13.2,13.4,H3,10.43,13.2,.34,.8,.3)
    # soletta del ponte armatore: davanti si unisce al ponte di prua
    ws=lambda q:np.minimum(S1(np.minimum(q,20)),7.42);xa,xf=-32,13.2;xx=np.unique(np.r_[xa+1.8*(1-np.cos(np.linspace(0,np.pi/2,3 if FAR else 8))),np.linspace(xa+1.8,xf,5 if FAR else 18)]);z=ws(xx);R_=np.vstack([np.c_[xx[::-1],z[::-1]],np.c_[xx,-z]]);n=len(R_)
    m.surf([np.c_[R_[:,0]*1,np.full(n,y),R_[:,1]*k] for y,k in((6.78,.965),(6.84,.99),(7.0,1.002),(7.16,1.),(7.23,.992))],m.uvg(5,n,BIA),('c',(-10,7,0)));tk.floor(np.unique(np.r_[xx[xx<-20],-19.85]),lambda q:ws(q)-.05,7.23,TK);strisce(tk,-19.85,xf,lambda q:ws(q)-.05,H2,7.23,TK);m.floor(xx,lambda q:ws(q)-.2,6.78,lambda p:np.c_[np.full(len(p),mid(SOF)[0]),np.full(len(p),mid(SOF)[1])],-1)
    solaio(m,tk,-21,16.5,S2,10.4,.42,-13.05,cut=(H3,-13.05,13.4));solaio(m,tk,-14.5,12.6,S3,13.6,.42)
    strisce(tk,-13.05,-8,lambda q:S2(q)-.06,H3,10.43,TK,4);cu_=lambda p:np.tile(mid(BIA),(len(p),1));strisce(m,-8,13.3,lambda q:np.maximum(0,S2(q)-.06),H3,10.43,cu_,16);m.floor(np.linspace(13.2,16.4,5),lambda q:np.maximum(0,S2(q)-.06),10.43,cu_)
    # ringhiere
    def bordo(W,xa,xb,d,ov):x=np.unique(np.r_[xa+1.6*(1-np.cos(np.linspace(0,np.pi/2,8))),np.linspace(xa+1.7,xb,12)]);z=W(x)-d;return x,z
    for W,xa,xb,y,zs in((ws,-31.9,9.5,7.23,5.75),(S2,-20.9,8.4,10.43,5.1),(S3,-14.4,11.4,13.63,4.05)):
        x,z=bordo(W,xa,xb,.14,0);
        for sd in(1,-1):ringhiera(m,v,np.c_[x,sd*z][z>zs+.62],y)
        ringhiera(m,v,[(xa+.14,-(zs-.62)),(xa+.14,zs-.62)],y)
    # scale esterne a poppa, una per lato
    for sd in(1,-1):scala(m,tk,-36.6,-32,sd*5.75,4.,7.23);scala(m,tk,-25.4,-21,sd*5.1,7.23,10.43);scala(m,tk,-18.7,-14.5,sd*4.05,10.43,13.63)
    # montanti inclinati lungo i camminamenti
    for sd in(1,-1):
        for x in(-29.5,-13,3.5):m.poly([(x,4.9),(x+1.1,4.9),(x+2.5,6.85),(x+.6,6.85)],sd*7.12,.22,BIA)
        for x in(-17.5,):m.poly([(x,7.2),(x+.7,7.2),(x+2.2,10.0),(x+.9,10.0)],sd*6.2,.2,BIA)
        for x in(-3.9,3.2):m.poly([(x,13.6),(x+.9,13.6),(x+1.9,16.45),(x+.4,16.45)],sd*3.2,.2,BIA)
        m.poly([(-11.5,10.4),(-10.4,10.4),(-9.3,13.2),(-11.6,13.2)],sd*5.35,.2,BIA)
    # tettuccio e albero
    R_=loop(-4.8,6.2,HT);R_=R_[::3] if FAR else R_;R_=np.vstack([R_,R_[:1]]) if FAR else R_;n=len(R_);m.surf([np.c_[.7+(R_[:,0]-.7)*k,np.full(n,y),R_[:,1]*k] for y,k in((16.4,.93),(16.45,.99),(16.6,1.),(16.72,.97))],m.uvg(4,n,BIA),('c',(.7,16.5,0)));xh=np.linspace(-4.8,6.2,12);cu=lambda p:np.tile(mid(BIA),(len(p),1));m.floor(xh,lambda q:HT(q)*.97,16.72,cu);m.floor(xh,lambda q:HT(q)*.93,16.4,lambda p:np.tile(mid(SOF),(len(p),1)),-1)
    m.poly([(-1.6,16.7),(2.2,16.7),(.9,18.6),(.5,20.8),(-.4,20.8),(-.5,18.6)],0,.55,BIA)
    for sd in(1,-1):
        m.cush((-2.6,17.55,sd*2.0),(1.7,1.7,1.7),BIA,8 if FAR else 16,5 if FAR else 10,1);m.tube((-2.6,16.7,sd*2),(-2.6,17,sd*2),.5,.45,BIA,10)
        if not FAR:m.bx((.1,19.1,sd*.9),(.35,.06,.9),BIA);m.tube((.1,19.1,sd*1.6),(.1,19.4,sd*1.6),.1,.08,BIA,8);m.sweep([(-.2,20.5,sd*.4),(-.25,22.6,sd*.5)],[.03,.01],BIA,5);m.sweep([(3,16.7,sd*2.4),(2.8,19.4,sd*2.4)],[.035,.012],BIA,5);m.cush((.1,19.5,sd*1.6),(.55,.5,.55),BIA,12,7,1)
    m.bx((1.7,18.05,0),(.09,.09,1.35),BIA);m.tube((1.7,17.6,0),(1.7,17.95,0),.2,.18,BIA,10);m.bx((.1,20.95,0),(.06,.1,.06),LUM)
    # piscina con vasca rialzata e bordo in vetro
    x0,x1,zz,y=-12.2,-6.2,2.5,13.63;m.bx((x1+.15,y+.55,0),(.15,.55,zz+.3),BIA);[m.bx(((x0+x1)/2,y+.55,sd*(zz+.15)),((x1-x0)/2,.55,.15),BIA) for sd in(1,-1)];v.q((x0,y+.05,-zz),(x0,y+.05,zz),(x0,y+1.1,zz),(x0,y+1.1,-zz),(0,0,0,0),(-1,0,0));w_.surf([[(x0+.02,y+1.0,-zz),(x1,y+1.0,-zz)],[(x0+.02,y+1.0,zz),(x1,y+1.0,zz)]],np.array([[(0,0),(1.5,0)],[(0,1.2),(1.5,1.2)]]),(0,1,0));w_.surf([[(x0+.03,y+.06,-zz),(x0+.03,y+.06,zz)],[(x0+.03,y+1.,-zz),(x0+.03,y+1.,zz)]],np.array([[(0,0),(1.2,0)],[(0,.25),(1.2,.25)]]),(-1,0,0))
    if FAR:return
    for sd in(1,-1):
        m.bx((x1+.75,y+.2 if sd>0 else y+.4,0),(.45,.2 if sd>0 else .4,.6) if sd>0 else (.2,.4,.6),BIA);None
        for k in range(3):lettino(m,(-10.6+k*1.9,y,sd*4.62),np.pi/2*sd)
    # idromassaggio a prua del ponte sole
    m.tube((8.9,y,0),(8.9,y+.75,0),1.75,1.7,BIA,24);t=np.linspace(0,2*np.pi,25);m.surf([np.c_[8.9+1.7*np.cos(t),np.full(25,y+.75),1.7*np.sin(t)],np.c_[8.9+1.4*np.cos(t),np.full(25,y+.75),1.4*np.sin(t)]],m.uvg(2,25,TEA),(0,1,0));w_.raw([(8.9,y+.68,0)]+[(8.9+1.42*np.cos(a),y+.68,1.42*np.sin(a)) for a in t],[(0,1,0)]*26,[(.5,.5)]+[(.5+.4*np.cos(a),.5+.4*np.sin(a)) for a in t],[q for j in range(24) for q in(0,1+j,2+j)],True)
    divano(m,(1.2,y,-2.7),4.6,0);divano(m,(1.2,y,2.7),4.6,np.pi);tavolo(m,(1.2,y,-1.3),.7,.4,.4);tavolo(m,(1.2,y,1.3),.7,.4,.4);m.bx((-3.6,y+.55,0),(.35,.55,1.5),BIA);m.bx((-3.6,y+1.13,0),(.45,.03,1.6),TEA)
    # salotti e tavoli sui ponti di poppa
    divano(m,(-35.9,4.03,0),5.6,-np.pi/2*-1);tavolo(m,(-34.2,4.03,0),.5,1.3,.42);divano(m,(-31,4.03,-3.2),3,0);divano(m,(-31,4.03,3.2),3,np.pi);tavolo(m,(-30.6,4.03,0),1.4,.6,.74,3)
    tavolo(m,(-26.2,7.26,0),1.9,.7,.74,5);divano(m,(-30.4,7.26,0),4.6,np.pi/2);tavolo(m,(-29.1,7.26,0),.4,1.1,.4);pianta(m,(-31.2,7.26,3.6),1.2);pianta(m,(-31.2,7.26,-3.6),1.2);pianta(m,(-20.6,7.26,3.4),1.1);pianta(m,(-20.6,7.26,-3.4),1.1)
    divano(m,(-19.6,10.46,0),4,np.pi/2);tavolo(m,(-16.6,10.46,0),1.1,.6,.74,3);pianta(m,(-13.9,10.46,3.2));pianta(m,(-13.9,10.46,-3.2));pianta(m,(-37.4,4.03,3.9),1.1);pianta(m,(-37.4,4.03,-3.9),1.1)
    # terrazza privata dell'armatore e prua
    divano(m,(19.9,7.2,2.6),2.8,-np.pi/2);divano(m,(19.9,7.2,-2.6),2.8,-np.pi/2);tavolo(m,(19.0,7.2,0),.5,.5,.42)
    for sd in(1,-1):
        m.tube((38.5,7.2,sd*.9),(38.5,7.95,sd*.9),.3,.3,ACC,12);m.tube((38.5,7.95,sd*.9),(38.5,8.05,sd*.9),.42,.42,ACC,12);m.disc((38.5,8.05,sd*.9),.42,ACC,1,12);m.sweep([(38.8,7.45,sd*.9),(40.2,7.3,sd*.9),(41.0,7.22,sd*.7)],.07,GRI,5)
        for x in(36,40.6):m.bx((x,7.27,sd*(2.4 if x<38 else 1.3)),(.4,.05,.12),ACC);[m.tube((x+e,7.3,sd*(2.4 if x<38 else 1.3)),(x+e,7.6,sd*(2.4 if x<38 else 1.3)),.07,.09,ACC,8) for e in(-.25,.25)]
    m.sweep([(43.6,8.9,0),(43.7,10.6,0)],[.05,.03],BIA,6)
PADC=(28.2,8.62,0)
def eliporto(m,tk):
    if not FAR:
        for k in range(6):m.bx((20.72+k*.24,7.2+(k+1)*.1185,0),(.14,(k+1)*.1185,.62),BIA);tk.bx((20.72+k*.24,7.2+(k+1)*.237+.006,0),(.14,.008,.62),(0,0,.1,.6),0,'xY')
        for sd in(1,-1):m.sweep([(20.6,7.2,sd*.68),(20.6,8.2,sd*.68),(21.95,9.55,sd*.68),(21.95,8.62,sd*.68)],.022,ACC,5)
    x,y,_=PADC;r=6.3;n=14 if FAR else 40;t=np.linspace(0,2*np.pi,n+1);C=lambda r_,y_:np.c_[x+r_*np.cos(t),np.full(n+1,y_),r_*np.sin(t)]
    cx,cy=mid(PAD);hh=(PAD[2]-PAD[0])/2;vv=(PAD[3]-PAD[1])/2;rr=np.linspace(0,1,5);P=[C(r*q+.0001,y) for q in rr];U=[np.c_[cx+hh*q*np.sin(t),cy-vv*q*np.cos(t)] for q in rr];m.surf(P,np.array(U),(0,1,0))
    m.surf([C(r,y),C(r+.06,y-.12),C(r-.1,y-.35),C(r-1.6,y-.6),C(3.2,7.2)],m.uvg(5,n+1,BIA),('c',(x,y+2,0)))
    if FAR:return
    m.surf([C(r+.05,y-.2),C(r+1.0,y-.02)],m.uvg(2,n+1,NER),(0,1,0));m.surf([C(r+.05,y-.21),C(r+1.0,y-.03)],m.uvg(2,n+1,NER),(0,-1,0));m.sweep(C(r+1.0,y-.02),.03,ACC,4,False)
    for k in range(12):a=k*np.pi/6;m.cush((x+(r-.12)*np.cos(a),y+.03,(r-.12)*np.sin(a)),(.16,.1,.16),LUM,8,4,1)
def garage(m):
    a,b=GA;y0,y1=GY;z=6.9;zi=1.5;m.q((a,y0,zi),(b,y0,zi),(b,y1+.2,zi),(a,y1+.2,zi),BIA,(0,0,1));m.q((a,y0,zi),(a,y0,7.6),(a,y1,7.5),(a,y1,zi),SOF,(1,0,0));m.q((b,y0,zi),(b,y0,7.6),(b,y1,7.5),(b,y1,zi),SOF,(-1,0,0));m.q((a,y0,zi),(b,y0,zi),(b,y0,7.45),(a,y0,7.45),GRI,(0,1,0));m.q((a,y1,zi),(b,y1,zi),(b,y1,7.5),(a,y1,7.5),SOF,(0,-1,0))
    for x in(-6,-1.):m.bx((x,y1-.03,4.4),(.9,.02,.1),LUM);
    for x in(-5.6,-1.4):m.bx((x,y0+.16,4.3),(.1,.16,1.0),NER)
def bracci():   # due travi estraibili (scorrono verso +z)
    m=Y()
    for x in(-6.4,-.6):m.bx((x,3.17,4.3),(.1,.1,2.6),ORO);m.bx((x,3.05,4.35),(.16,.05,.2),NER)
    return m
def tender():   # motoscafo chiuso, 9 x 2,8 m, origine al centro sul pelo dell'acqua
    m=Y();ST=np.array([-4.5,-4,-2,0,2,3.4,4.2,4.6]);w=PC(ST,[1.22,1.3,1.4,1.4,1.2,.75,.32,.05]);sh=PC(ST,[.82,.84,.88,.95,1.05,1.15,1.2,1.22]);ke=PC(ST,[-.35,-.42,-.48,-.48,-.4,-.05,.55,1.1]);x=np.linspace(-4.5,4.6,8 if FAR else 26)
    ky=hv(3.);nu=lambda y:np.where(y<.1,hv(-.3),np.where(y<.2,hv(.5),hv(4.5+y)))
    for sd in(1,-1):
        rows=[np.c_[x,ke(x),0*x],np.c_[x,ke(x)*.45+.02,sd*w(x)*.86],np.c_[x,np.maximum(.16,ke(x)*.5+.5*sh(x)*.4),sd*w(x)*.93],np.c_[x,sh(x)*.6+.0,sd*w(x)*.985],np.c_[x,sh(x),sd*w(x)]];m.surf(rows,np.array([np.c_[np.full(len(x),.06),hv(np.full(len(x),q))] for q in(-.4,.2,.5,2.2,3.6)]),(0,-.3,sd));m.sweep(np.c_[x,sh(x),sd*(w(x)+.01)],.035,ACC,5,False)
    m.floor(x[x>=1.9] if not FAR else np.array([1.9,3.4,4.6]),lambda q:w(q),1.1,lambda p:np.tile(mid(BIA),(len(p),1)));m.surf([[(-4.5,-.35,0),(-4.5,-.1,-1.05),(-4.5,.82,-1.22)],[(-4.5,-.35,0),(-4.5,-.1,1.05),(-4.5,.82,1.22)]],m.uvg(2,3,NAV),(-1,0,0))
    X=np.linspace(-4.45,2,6);m.floor(X,lambda q:w(q)-.02,.86,lambda p:np.tile(mid(TEA),(len(p),1)))
    o=outline(-2.5,2.7,1.18,.3,1.9,2.3);R_=loop(-2.5,2.7,o,.75);n=len(R_);lv=[(.86,0,0),(1.12,.02,.0),(1.74,.40,.12),(1.87,.5,.16)];rg=[np.c_[np.where(R_[:,0]>0,R_[:,0]-a*np.clip(R_[:,0]/2.7,0,1)*1.9,R_[:,0]+a*.25),np.full(n,y),R_[:,1]*(1-b)] for y,a,b in lv];m.surf(rg[:2],m.uvg(2,n,BIA),('c',(0,1,0)))
    for i in range(n-1):a,b=rg[1][i],rg[1][i+1];M_=(a+b)/2;m.q(a,b,rg[2][i+1],rg[2][i],GL[i%4],np.array((M_[0]-np.clip(M_[0],-1.8,1.),0.2,M_[2])))
    m.surf(rg[2:],m.uvg(2,n,BIA),('c',(0,1.3,0)));P=rg[3];cc=P[:-1].mean(0)+[0,.06,0];m.raw(np.vstack([cc,P]),[(0,1,0)]*(n+1),[mid(BIA)]*(n+1),[q for i in range(n-1) for q in(0,1+i,2+i)],True)
    m.bx((-3.95,1.05,0),(.35,.2,1.0),CRE);m.bx((-4.25,1.3,0),(.09,.28,1.0),CRE);m.bx((-4.56,.72,0),(.08,.12,.95),NER)
    for sd in(1,-1):m.bx((-4.72,.3,sd*1.02),(.24,.035,.2),TEA)
    if not FAR:
        for sd in(1,-1):m.sweep([(2.2,1.2,sd*1.0),(2.6,1.5,sd*.9),(3.6,1.62,sd*.55),(4.3,1.6,0)],.02,ACC,5);m.cush((2.9,1.13,sd*.45),(.3,.08,.2),ACC,8,4,1)
        m.cush((-1.4,1.93,0),(.42,.16,.42),BIA,12,6,1)
    return m
def motore():   # fuoribordo da 300 CV; origine sul perno di sollevamento (asse z), elica verso il basso
    m=Y();sup=lambda t,k:np.sign(t)*np.abs(t)**k;t=np.linspace(0,2*np.pi,19)
    L=[(.12,-.30,.40,.24),(.20,-.34,.46,.29),(.45,-.36,.48,.30),(.72,-.34,.47,.29),(.90,-.28,.42,.25),(.98,-.16,.30,.16)]   # quota, davanti, dietro, mezza larghezza
    P=np.array([np.c_[-((a+b)/2+(b-a)/2*sup(np.cos(t),.7))-.12,np.full(19,y)-.06*np.clip(np.cos(t),0,1)*(y>.8),w*sup(np.sin(t),.7)] for y,a,b,w in L]);m.surf(P,m.uvg(6,19,CARE),('c',(-.17,.5,0)));p=P[-1][:-1];m.raw(np.vstack([p.mean(0)+[0,.02,0],p]),[(0,1,0)]*19,[mid(CARE)]*19,[q for j in range(18) for q in(0,1+j,1+(j+1)%18)],True)
    m.sweep(np.c_[P[1][:,0],P[1][:,1]+.015,P[1][:,2]*1.01],.016,ACC,4,False)
    for sd in(1,-1):
        a,b=(-.02,-.42);z=sd*.306;m.q((a,.50,z),(b,.50,z),(b,.69,z*.985),(a,.69,z*.985),T300 if sd<0 else T300D,(0,0,sd))
    m.sweep([(-.18,.14,0),(-.18,-.1,0),(-.2,-.55,0),(-.24,-.86,0)],[.2,.15,.11,.09],CARE,10,True,.55);m.bx((-.30,-.60,0),(.24,.018,.15),CARE);m.sweep([(.02,-.98,0),(-.1,-.98,0),(-.35,-.98,0),(-.52,-.98,0)],[.02,.085,.095,.06],CARE,10);m.poly([(-.08,-1.03),(-.3,-1.03),(-.34,-1.26),(-.22,-1.26)],0,.03,CARE)
    m.bx((.02,.0,0),(.08,.16,.17),NER);m.bx((-.04,-.22,0),(.07,.1,.12),NER)
    for k in range(3):
        a=k*2*np.pi/3+.4;d=np.array((0,np.cos(a),np.sin(a)));e=np.array((0,-np.sin(a),np.cos(a)));c0=np.array((-.5,-.98,0))
        A,B,C_,D_=c0+d*.05-e*.03+[.04,0,0],c0+d*.05+e*.05-[.05,0,0],c0+d*.2+e*.09-[.05,0,0],c0+d*.2-e*.06+[.03,0,0];m.q(A,B,C_,D_,ACC,(1,0,0));m.q(A,B,C_,D_,ACC,(-1,0,0))
    return m
def passerella():   # dalla banchina alla spiaggetta di poppa; origine a terra, piano che sale verso +z
    m=Y();P=lambda k,y,z:(k,y,z);m.q((-.65,.56,0),(.65,.56,0),(.65,1.02,4.4),(-.65,1.02,4.4),TEA,(0,1,0));m.q((-.65,.46,0),(.65,.46,0),(.65,.92,4.4),(-.65,.92,4.4),ACC,(0,-1,0))
    for sd in(1,-1):
        m.q((sd*.65,.46,0),(sd*.65,1.02-.1,4.4),(sd*.65,1.02,4.4),(sd*.65,.56,0),ACC,(sd,0,0));m.sweep([(sd*.62,.55,.1),(sd*.62,1.5,.1),(sd*.62,1.95,4.3),(sd*.62,1.0,4.3)],.024,ACC,5);m.sweep([(sd*.62,1.02,.1),(sd*.62,1.5,4.3)],.015,ACC,4);m.tube((sd*.62,.75,2.2),(sd*.62,1.74,2.2),.018,.018,ACC,5)
    return m
def elicottero():   # origine al centro del rotore, a terra (pattini a y 0)
    m=Y();x=np.linspace(-1.9,2.75,14);w=PC([-1.9,-1.2,0,1.2,2.2,2.75],[.28,.72,.92,.88,.55,.06])(x);yt=PC([-1.9,-1.,0,1.0,2.1,2.75],[1.95,2.2,2.3,2.12,1.55,1.1])(x);yb=PC([-1.9,-1.,0,1.4,2.3,2.75],[1.35,.78,.58,.6,.78,1.02])(x);t=np.linspace(0,2*np.pi,19)
    P=np.array([[(X,(a+b)/2+(a-b)/2*np.sign(np.sin(q))*abs(np.sin(q))**.85,W*np.sign(np.cos(q))*abs(np.cos(q))**.8) for q in t] for X,W,a,b in zip(x,w,yt,yb)]);
    gl=(P[...,0]>.1)&(P[...,1]>1.12);uv=np.zeros(P.shape[:2]+(2,));k=5
    m.surf(P[:6],m.uvg(6,19,BIA),('c',(0,1.4,0)));Q=P[5:];top=[j for j in range(19) if np.sin(t[j])>-.12];lo=[j for j in range(9,19)]
    m.surf(Q[:,0:10],m.uvg(9,10,GL[0]),('c',(0,1.2,0)));m.surf(Q[:,9:19],m.uvg(9,10,NAV),('c',(0,1.4,0)))
    for j in(3,6):m.sweep(P[5:,j]+(P[5:,j]-[0,1.4,0])*.012,.022,BIA,4,False)
    m.sweep(P[5,0:10]*1+[0,0,0],.04,BIA,5,False);m.sweep(np.vstack([P[5:,0],P[-1:,0]]),.025,BIA,4,False);m.sweep(P[5:,9],.025,BIA,4,False)
    m.sweep([(-1.5,1.75,0),(-3.2,1.85,0),(-5.6,2.0,0),(-6.3,2.05,0)],[.32,.2,.12,.09],BIA,10);m.sweep([(-.9,2.2,0),(-.2,2.52,0),(.5,2.42,0),(.9,2.2,0)],[.18,.33,.28,.08],NAV,10);m.poly([(-5.7,2.0),(-6.35,3.1),(-6.75,3.1),(-6.4,2.0),(-6.65,1.35),(-6.3,1.35)],0,.08,NAV);m.bx((-5.0,2.0,0),(.22,.02,.85),NAV);m.tube((0,2.4,0),(0,2.95,0),.09,.07,GRI,8)
    for sd in(1,-1):
        m.sweep([(-1.7,.05,sd*1.05),(1.5,.05,sd*1.05),(1.95,.12,sd*1.05),(2.15,.3,sd*1.05)],.045,GRI,6)
        for X in(-.9,.9):m.sweep([(X,.75,sd*.45),(X,.55,sd*.85),(X,.06,sd*1.05)],.035,GRI,5)
    return m
def rotore(r,n,cw):
    m=Y();m.cush((0,0,0),(.4,.16,.4) if r>2 else(.14,.08,.14),GRI,8,5,1)
    for k in range(n):a=k*2*np.pi/n;d=np.array((np.cos(a),0,np.sin(a)));p=np.array((-np.sin(a),0,np.cos(a)));A,B=d*.12*r/2,d*r;m.q(A-p*cw,A+p*cw,B+p*cw,B-p*cw,NER,(0,1,0));m.q(A-p*cw-[0,.02,0],A+p*cw-[0,.02,0],B+p*cw-[0,.02,0],B-p*cw-[0,.02,0],NER,(0,-1,0))
    return m
def yacht():
    m,tk,f,v,w_,d=Y(),Y(),Y(),Y(),Y(),Y();scafo(m,d);scafo_dett(m,f);poppa(m,tk,f);sopra(m,tk,f,v,w_);eliporto(m,tk)
    if not FAR:garage(m)
    return m,tk,f,v,w_,d
m,tk,f,v,w_,d=yacht()
DP=np.array((-3.5,GY[1],7.5));  # cerniera in alto
D=d.out();D[0][:]=D[0]-DP.astype('<f4')
tn,el=tender(),elicottero();ro=rotore(5.0,3,.13);rc_=rotore(.85,2,.06);p,n_,t,i=rc_.out();rc=(p[:,[0,2,1]].copy(),n_[:,[0,2,1]].copy(),t,i.reshape(-1,3)[:,[0,2,1]].ravel())
O=dict(yacht_scafo=m.out(),yacht_teak=tk.out(),yacht_finestre=f.out(),yacht_ringhiere=v.out(),yacht_acqua=w_.out());AO=ao([O['yacht_scafo'],O['yacht_teak'],O['yacht_finestre']]);col=dict(yacht_scafo=AO[0],yacht_teak=AO[1],yacht_finestre=AO[2]*.5+.5)
for k,g in(('tender',tn),('elicottero',el)):O[k]=g.out();col[k]=ao([O[k]],3.)[0]
O['portellone']=D;[O.__setitem__('porta_'+k,v_.out()) for k,v_ in PORTE.items()];O['passerella']=passerella().out();O['tender_motore_sx']=O['tender_motore_dx']=motore().out();O['bracci']=bracci().out();O['elicottero_rotore']=ro.out();O['elicottero_rotore_coda']=rc
FAR=True;q=yacht();L=Y();
parts=[q[0].out(),q[1].out(),q[2].out()];p=[];
O['yacht_lontano']=parts[0];O['yacht_lontano_teak']=parts[1];O['yacht_lontano_finestre']=parts[2];AF=ao(parts,9,24)
for k,a_ in zip(('yacht_lontano','yacht_lontano_teak','yacht_lontano_finestre'),AF):col[k]=a_
MT=dict(yacht_teak=1,yacht_lontano_teak=1,yacht_finestre=2,yacht_lontano_finestre=2,yacht_ringhiere=3,yacht_acqua=4)
b=lambda t,r,**k:dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=t),metallicFactor=0,roughnessFactor=r),**k)
wt=noise(256,256,10,10,4);wq=lerp(c(24,140,172),c(150,226,232),ss(.45,.75,wt))
mats=[dict(name='yacht',**b(0,.35)),dict(name='teak',**b(1,.8)),dict(name='finestre',**b(0,.08)),dict(name='vetro',alphaMode='BLEND',doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[.62,.78,.86,.24],metallicFactor=0,roughnessFactor=.05)),dict(name='acqua',**b(2,.1))]
pos=dict(passerella=(-42,0,-10.9),portellone=DP,tender=(-2.82,1.23,4.35),tender_motore_sx=(-2.82-4.66,1.23+.74,4.35-.42),tender_motore_dx=(-2.82-4.66,1.23+.74,4.35+.42),elicottero=(PADC[0],PADC[1],0),elicottero_rotore=(PADC[0],PADC[1]+2.97,0),elicottero_rotore_coda=(PADC[0]-6.45,PADC[1]+2.35,.12))
nodi=[('punto_eliporto',PADC),('punto_tender_acqua',(-2.82,0,11.2)),('punto_tender_guida',(-1.82,2.13,4.75)),('punto_garage',(-3.5,.75,2.2)),('punto_beach_club',(-41,.95,0)),('punto_salone',(-28,4.03,0)),('punto_armatore',(-22,7.26,0)),('punto_comando',(-15,10.46,0)),('punto_sole',(-1,13.63,0)),('punto_prua',(38,7.2,0)),('punto_piscina',(-9.2,14.6,0))]
order=['yacht_scafo','yacht_teak','yacht_finestre','yacht_ringhiere','yacht_acqua','portellone',*['porta_'+k for k in PORTE],'passerella','bracci','tender','tender_motore_sx','tender_motore_dx','elicottero','elicottero_rotore','elicottero_rotore_coda','yacht_lontano','yacht_lontano_teak','yacht_lontano_finestre']
scrivi('yacht-fuori.glb',[(k,O[k],MT.get(k,0)) for k in order],mats,[(webp(at),0),(tkw,1),(webp(arr(wq),80),1)],nodi,pos,col)
