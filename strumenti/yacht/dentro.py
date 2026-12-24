exec(open('base.py').read())
TW,TH=2048,1024
def R(x,y,w,h,i=3): return((x+i)/TW,(y+i)/TH,(x+w-i)/TW,(y+h-i)/TH)
at=Image.new('RGB',(TW,TH),(236,232,224));arr=lambda a:Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def flat(x,y,w,h,a,b,f=6,fy=None): at.paste(arr(lerp(c(*a),c(*b),noise(w,h,f,fy or f,3))),(x,y));return R(x,y,w,h)
PAR=flat(0,0,200,160,(236,230,220),(244,240,232));ROV=flat(204,0,240,160,(178,138,96),(214,178,134),3,40);NOC=flat(448,0,240,160,(84,54,36),(126,84,56),3,40);CRE=flat(692,0,120,120,(222,214,200),(240,234,224),50);BLU=flat(816,0,120,120,(24,42,82),(38,60,108),40);CUO=flat(940,0,120,120,(150,90,50),(178,112,66),12)
OTT=flat(1064,0,120,120,(178,138,68),(232,198,122));ACC=flat(1188,0,120,120,(150,158,166),(228,232,236));NER=flat(1312,0,120,120,(20,22,26),(40,43,48));BIA=flat(1436,0,120,120,(236,238,240),(250,251,252));VER=flat(1560,0,120,120,(40,84,34),(98,140,62),20);GRI=flat(1684,0,120,120,(96,102,110),(124,130,138),30);TOR=flat(1808,0,120,120,(150,166,176),(186,198,206),30);ROS=flat(1932,0,110,120,(122,24,34),(158,40,48),30)
def marmo(w,h,b,v,s): n=noise(w,h,3,3,5);k=np.abs(noise(w,h,4,4,5)-.5);a=lerp(c(*b),c(*[q*.94 for q in b]),n);a=lerp(a,c(*v),np.exp(-(k/.018)**2)*s);return lerp(a,c(*v),np.exp(-(np.abs(noise(w,h,7,7,4)-.52)/.012)**2)*s*.5)
at.paste(arr(marmo(300,240,(242,240,236),(150,146,140),.65)),(0,164));MAR=R(0,164,300,240);at.paste(arr(marmo(300,240,(36,40,46),(170,150,116),.55)),(304,164));MAN=R(304,164,300,240)
LUM=flat(608,164,100,100,(255,240,210),(255,248,228));LUA=flat(608,268,100,60,(255,206,130),(255,222,160));AMB=flat(712,164,80,100,(232,176,96),(255,226,170));ACQ=flat(796,164,80,100,(132,200,206),(206,240,240));RSA=flat(880,164,80,100,(232,164,176),(252,216,222));SPE=flat(1664,676,120,130,(196,212,220),(224,234,238),2);INX=flat(1788,676,120,130,(172,179,185),(192,199,204),2,60);VTR=flat(712,268,248,60,(150,186,196),(196,220,226));ACQP=flat(608,332,352,72,(40,150,176),(130,214,224),16)
# libri, bottiglie, cibo
i=Image.new('RGB',(512,240),(70,46,32));d=ImageDraw.Draw(i);q=np.random.default_rng(3);pal=[(150,40,40),(30,60,110),(210,190,150),(40,90,70),(190,140,60),(60,60,66),(230,226,214)]
for y in range(3):
    x=4
    while x<500:
        w=int(q.integers(6,15));h=int(q.integers(50,68));d.rectangle([x,y*80+74-h,x+w,y*80+74],fill=pal[q.integers(7)]);x+=w+1 if q.random()>.08 else w+22
at.paste(i,(964,164));LIB=R(964,164,512,240)
i=Image.new('RGB',(400,240),(44,30,24));d=ImageDraw.Draw(i)
for y in range(3):
    for x in range(8,396,22):
        k=[(30,70,40),(90,50,20),(200,170,90),(60,20,26),(180,200,196)][q.integers(5)];d.rectangle([x,y*80+30,x+13,y*80+74],fill=k);d.rectangle([x+4,y*80+12,x+9,y*80+30],fill=k);d.rectangle([x,y*80+46,x+13,y*80+60],fill=(232,224,204))
at.paste(i,(1480,164));BOT=R(1480,164,400,240)
i=Image.new('RGB',(160,240),(30,22,18));d=ImageDraw.Draw(i)
for y in range(12,240,24):
    for x in range(14+(y//24%2)*11,160,22):d.ellipse([x-8,y-8,x+8,y+8],fill=(52,60,40) if (x+y)%3 else (90,24,30));d.ellipse([x-3,y-3,x+3,y+3],fill=(150,120,80))
at.paste(i,(1884,164));CAN=R(1884,164,160,240)
# quadri originali: laguna astratta
QD=[]
for k in range(4):
    w,h=300,200;Y_=np.linspace(0,1,h,dtype=np.float32)[:,None]*np.ones((1,w),np.float32);n=noise(w,h,3,9,4);A=[((250,196,130),(210,110,90),(30,60,90)),((190,214,226),(236,228,210),(40,110,120)),((30,36,70),(110,70,110),(16,26,52)),((236,226,206),(214,170,110),(120,96,70))][k];a=lerp(c(*A[0]),c(*A[1]),np.clip(Y_*1.9+(n-.5)*.5,0,1));a=lerp(a,c(*A[2]),ss(.55,.6,Y_+(n-.5)*.08));im=arr(a);d=ImageDraw.Draw(im);hz=int(h*.57)
    for x,b in((40,14),(70,26),(84,60),(120,18),(150,32),(200,20),(236,44),(262,16)):d.rectangle([x,hz-b,x+(5 if b>40 else 18),hz],fill=tuple(int(v*.55) for v in A[2]))
    for _ in range(26):y=int(q.uniform(hz+4,h-4));x=int(q.uniform(0,w-60));d.line([(x,y),(x+int(q.uniform(12,60)),y)],fill=A[0],width=2)
    d.rectangle([0,0,w-1,h-1],outline=(36,30,26),width=5);at.paste(im,(k*304,408));QD.append(R(k*304,408,w,h,0))
# schermi: plancia (carta, radar, motori) e tv
def sch(x,f):
    im=Image.new('RGB',(200,200),(8,16,24));f(ImageDraw.Draw(im));at.paste(im,(x,408));return R(x,408,200,200,0)
def s1(d):
    d.rectangle([0,0,200,200],fill=(28,84,104));d.polygon([(0,40),(60,20),(110,50),(90,90),(30,100),(0,80)],fill=(204,190,140));d.polygon([(130,120),(200,90),(200,200),(150,190)],fill=(204,190,140));d.line([(20,190),(80,130),(120,100),(160,20)],fill=(255,120,60),width=4);d.polygon([(112,96),(128,92),(122,108)],fill=(255,255,255))
def s2(d):
    for r in(30,60,90):d.ellipse([100-r,100-r,100+r,100+r],outline=(40,200,120),width=2)
    d.line([(100,100),(170,44)],fill=(90,255,160),width=3)
    for x,y in((60,70),(140,130),(120,50),(70,150)):d.ellipse([x-5,y-5,x+5,y+5],fill=(90,255,160))
def s3(d):
    for k,cl in enumerate(((90,200,255),(90,200,255),(255,190,80),(120,230,140))):x,y=52+(k%2)*96,54+(k//2)*96;d.arc([x-38,y-38,x+38,y+38],140,400,fill=(60,76,88),width=8);d.arc([x-38,y-38,x+38,y+38],140,300-k*20,fill=cl,width=8);d.rectangle([x-14,y+16,x+14,y+22],fill=(220,230,236))
def s4(d):
    d.rectangle([0,0,200,200],fill=(18,40,74));d.rectangle([0,110,200,200],fill=(18,84,100));d.ellipse([130,40,166,76],fill=(255,214,150));d.polygon([(30,124),(120,124),(110,140),(42,140)],fill=(236,238,240));d.polygon([(76,118),(76,50),(112,118)],fill=(250,250,250))
SC=[sch(1220+204*k,f) for k,f in enumerate((s1,s2,s3,s4))]
T_=Image.new('RGB',(900,600),(26,42,84));d=ImageDraw.Draw(T_)
for q_,cl in ((14,(206,170,104)),(26,(26,42,84)),(58,(206,170,104)),(64,(232,222,202))):d.rectangle([q_,q_,900-q_,600-q_],fill=cl)
for k_ in range(24):
    for y_ in(42,558):x_=60+k_*34;d.polygon([(x_,y_),(x_+11,y_-9),(x_+22,y_),(x_+11,y_+9)],fill=(214,184,126))
for k_ in range(14):
    for x_ in(42,858):y_=76+k_*34;d.polygon([(x_,y_-11),(x_+9,y_),(x_,y_+11),(x_-9,y_)],fill=(214,184,126))
for k_,cl in enumerate(((26,42,84),(206,170,104),(142,44,50),(232,222,202),(26,42,84),(206,170,104))):a_,b_=250-k_*42,170-k_*28;d.polygon([(450-a_,300),(450,300-b_),(450+a_,300),(450,300+b_)],fill=cl)
for sx_ in(1,-1):
    for sy_ in(1,-1):
        for k_ in range(4):o_=100-k_*24;d.polygon([(450+sx_*376,300+sy_*226),(450+sx_*(376-o_*1.4),300+sy_*226),(450+sx_*376,300+sy_*(226-o_))],fill=((26,42,84),(206,170,104),(142,44,50),(232,222,202))[k_])
at.paste(T_.resize((300,200),Image.LANCZOS),(0,612));TAP=R(0,612,300,200,0);h=lerp(c(214,206,190),c(190,180,162),(np.indices((200,300)).sum(0)%24<2).astype(np.float32)*.8);h[:8]=h[-8:]=c(40,58,96);h[:,:8]=h[:,-8:]=c(40,58,96);at.paste(arr(h),(304,612));TAC=R(304,612,300,200,0)
i=Image.new('RGB',(400,200),(28,24,22));d=ImageDraw.Draw(i)
for x in range(20,390,9):
    b=30+int(40*abs(np.sin(x*.7))+q.integers(0,34));d.polygon([(x,176),(x+9,176-b),(x+20,176)],fill=(255,120+int(q.integers(0,90)),30));d.polygon([(x+5,176),(x+10,176-b//2),(x+15,176)],fill=(255,226,130))
d.rectangle([0,176,400,200],fill=(60,52,48));at.paste(i,(608,612));FUO=R(608,612,400,200,0)
VES=Image.new('RGB',(400,200),(70,48,34));d=ImageDraw.Draw(VES);d.rectangle([0,16,400,20],fill=(220,190,120))
for x in range(10,390,15):h=int(q.integers(90,150));d.rounded_rectangle([x,22,x+11,22+h],3,fill=[(238,236,230),(30,44,80),(60,62,68),(180,160,130),(120,30,40),(200,206,212)][q.integers(6)])
at.paste(VES,(1012,612));VES=R(1012,612,400,200,0)
PIAN=Image.new('RGB',(400,60),(248,248,244));d=ImageDraw.Draw(PIAN)
for k in range(36):
    d.line([(k*11.1,0),(k*11.1,60)],fill=(120,120,120),width=1)
    if k%7 not in(2,6):d.rectangle([k*11.1+8,0,k*11.1+14,38],fill=(16,16,18))
at.paste(PIAN,(1416,612));PIAN=R(1416,612,400,60,0);SEM=flat(1416,676,120,130,(120,98,80),(150,126,104),24);PIZ=flat(1540,676,120,130,(228,226,220),(240,238,234),3)
at.save('atlas2.png')
# pavimenti ripetuti
def par():
    a=np.zeros((512,512,3),np.float32)
    for k in range(8):
        o=int(rs.integers(0,512));n=noise(512,64,3,16,4);l=lerp(c(176,134,92),c(214,176,130),np.clip(n*1.2-.1,0,1))*(.92+.16*rs.random());l[:2]=l[:2]*.55;l[:,o:o+2]*=.55;a[k*64:k*64+64]=l
    return arr(a)
def mpv():
    a=np.zeros((512,512,3),np.float32)
    for i_ in range(2):
        for j_ in range(2):t=marmo(256,256,(238,234,228),(168,156,140),.5);t[:2]=t[:,:2]=c(188,180,168);a[i_*256:i_*256+256,j_*256:j_*256+256]=t
    return arr(a)
def moq(): a=lerp(c(196,186,172),c(216,208,196),noise(256,256,120,120,2));return arr(a)
exec(open('fuori.py').read()[open('fuori.py').read().index("MB=lambda"):open('fuori.py').read().index("GA=(-9.")].replace('\n','\n')) if False else None
F_=open('fuori.py').read();exec(F_[F_.index("xst=PC("):F_.index("GA=(-9.")])
H1=outline(-27,14,5.75,.6,.01);H2=outline(-20,17.2,5.7,.8,7.5,2.3);H3=outline(-13.2,13.4,4.75,.8,7,2.2)
# ---------- ponte: raccoglie le parti per materiale, con riferimento locale
SOL={}
class P_(Y):
    rot=0;org=np.zeros(3);D=None
    def raw(s,p,n,t,i,fix=False):
        k,q=np.cos(s.D.r),np.sin(s.D.r);T=np.array([[k,0,q],[0,1,0],[-q,0,k]]);super().raw(np.asarray(p,float)@T.T+s.D.o,np.asarray(n,float)@T.T,t,i,fix)
    def q(s,a,b,c_,d,uv,ref,sub=1.1):   # quadrilatero suddiviso, per avere la luce morbida
        a,b,c_,d=[np.array(v,float) for v in(a,b,c_,d)];nu=max(1,int(np.ceil(max(np.linalg.norm(b-a),np.linalg.norm(c_-d))/sub)));nv=max(1,int(np.ceil(max(np.linalg.norm(d-a),np.linalg.norm(c_-b))/sub)));n=np.cross(b-a,d-a);n/=np.linalg.norm(n)+1e-12
        if n.dot(ref)<0:n=-n
        U,V_=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1));U,V_=U[...,None],V_[...,None];P=((1-U)*(1-V_)*a+U*(1-V_)*b+U*V_*c_+(1-U)*V_*d).reshape(-1,3);T=np.c_[uv[0]+(uv[2]-uv[0])*U.ravel(),uv[3]+(uv[1]-uv[3])*V_.ravel()];w=nu+1
        s.raw(P,[n]*len(P),T,[z for i in range(nv) for j in range(nu) for z in(i*w+j,i*w+j+1,(i+1)*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j)],True)
class Ponte:
    def __init__(s,nome,y,h):
        s.nome,s.y,s.h=nome,y,h;s.r=0;s.o=np.zeros(3);SOL[nome]=[]
        for k in('a','parquet','marmo','moquette','luci','vetro','soffitto'):
            m=P_();m.D=s;setattr(s,k,m)
    def at(s,x,z,r=0,y=0): s.o=np.array((x,s.y+y,z),float);s.r=r;return s.a
    def sol(s,x0,x1,z0,z1,y0=0,y1=1.):
        k,q=np.cos(s.r),np.sin(s.r);p=np.array([(x*k+z*q+s.o[0],-x*q+z*k+s.o[2]) for x in(x0,x1) for z in(z0,z1)]);SOL[s.nome].append([round(float(v),2) for v in(p[:,0].min(),p[:,0].max(),p[:,1].min(),p[:,1].max(),s.o[1]+y0,s.o[1]+y1)])
SMI=.16
def pav(d,x0,x1,z0,z1,W,mat='parquet',buco=None,y=.0,bs=None):   # pavimento e soffitto di una stanza, ritagliati sul fianco
    d.at(0,0);xs=np.unique(np.r_[np.arange(x0,x1,.9),x1]);g=getattr(d,mat)
    def st(xs,z0,z1):
        nonlocal g
        lo=np.maximum(z0,-(W(xs)-SMI));hi=np.minimum(z1,W(xs)-SMI);n=max(2,int((z1-z0)/.9)+1);P=np.array([np.c_[xs,np.full(len(xs),y),lo+(hi-lo)*k] for k in np.linspace(0,1,n)]);u=2.2 if mat!='moquette' else 1.6;g.surf(P,np.dstack([P[...,0]/u,P[...,2]/u]),(0,1,0));Q=P.copy();Q[...,1]=d.h;return Q
    def parti(q):
        if not q:return [(xs,z0,z1)]
        a,b,e,f=q;return [(np.unique(np.r_[np.arange(x0,a,.9),a]),z0,z1),(np.unique(np.r_[np.arange(b,x1,.9),x1]),z0,z1),(np.linspace(a,b,4),z0,e),(np.linspace(a,b,4),f,z1)]
    ok=lambda x,e,f:x[-1]-x[0]>.02 and f-e>.02
    for x,e,f in parti(buco):
        if ok(x,e,f):st(x,e,f)
    g=P_();g.D=d
    for x,e,f in parti(bs):
        if ok(x,e,f):Q=st(x,e,f);d.soffitto.surf(Q,np.tile(mid(PIZ),Q.shape[:2]+(1,)),(0,-1,0))
def fianco(d,xa,xf,W,sill=.42,fas=.38,step=2.0,uv=None):   # parete esterna vista da dentro: zoccolo, montanti, fascia
    d.at(0,0);R_=loop(xa,xf,lambda x:np.maximum(0,W(x)-SMI),step);n=len(R_);A=lambda y:np.c_[np.clip(R_[:,0],xa+SMI,xf-SMI),np.full(n,y),R_[:,1]];h=d.h;ce=('c',((xa+xf)/2,1.2,0));u=uv or PAR
    for y0,y1,uu in((0,sill,ROV),(h-fas,h,PAR)):
        a,b=A(y0),A(y1)
        for i in range(1,n-2) if y0==0 else range(n-1):m_=(a[i]+a[i+1])/2;d.a.q(a[i],a[i+1],b[i+1],b[i],uu,np.array(((xa+xf)/2,m_[1],0))-m_+1e-6)
    a=A(sill);cx=(xa+xf)/2;I=np.c_[cx+(a[:,0]-cx)*.985,a[:,1],a[:,2]*.965];d.a.surf([a[1:-1],I[1:-1]],d.a.uvg(2,n-2,ROV),(0,1,0))
    for i in range(1,n-1):p=A(sill)[i];d.a.tube(p,p+[0,h-fas-sill,0],.035,.035,ACC,5)
    # luce nascosta lungo il soffitto
    b=A(h-fas+.02);J=np.c_[cx+(b[:,0]-cx)*.988,b[:,1],b[:,2]*.972];d.luci.surf([b,J],np.tile(mid(LUA),(2,n,1)),(0,1,0));d.a.surf([J,J+[0,.07,0]],d.a.uvg(2,n,PAR),ce)
def muro(d,x0,z0,x1,z1,porte=(),W=None,uv=PAR,uv2=None,sp=.06):   # parete interna; porte = (da, a) lungo il muro
    d.at(0,0);a=np.array((x0,z0),float);b=np.array((x1,z1),float)
    if W is not None:
        if x0==x1:lim=float(W(np.array([x0]))[0])-SMI;a[1]=np.clip(a[1],-lim,lim);b[1]=np.clip(b[1],-lim,lim)
    L=np.linalg.norm(b-a);t=(b-a)/L;nn=np.array((-t[1],t[0]));P=lambda s,y,o:np.array((a[0]+t[0]*s+nn[0]*o,y,a[1]+t[1]*s+nn[1]*o));N=lambda k:np.array((nn[0]*k,0,nn[1]*k));h=d.h;cur=0;sg=[]
    for p,q in sorted(porte):sg.append((cur,p,0,h));sg.append((p,q,2.15,h));cur=q
    sg.append((cur,L,0,h))
    for s0,s1,y0,y1 in sg:
        if s1-s0<.02:continue
        for k,u in((1,uv),(-1,uv2 or uv)):d.a.q(P(s0,y0,k*sp),P(s1,y0,k*sp),P(s1,y1,k*sp),P(s0,y1,k*sp),u,N(k))
        if y0>0:d.a.q(P(s0,y0,-sp),P(s1,y0,-sp),P(s1,y0,sp),P(s0,y0,sp),uv,(0,-1,0))
        else:
            for s_,k in((s0,-1),(s1,1)):d.a.q(P(s_,0,-sp),P(s_,0,sp),P(s_,y1 if y1<h else h,sp),P(s_,h,-sp),uv,np.array((t[0]*k,0,t[1]*k)))
            e0,e1=P(s0,0,-sp),P(s1,0,sp);SOL[d.nome].append([round(float(v),2) for v in(min(e0[0],e1[0]),max(e0[0],e1[0]),min(e0[2],e1[2]),max(e0[2],e1[2]),d.y,d.y+h)])
            for k in(1,-1):d.a.q(P(s0,0,k*(sp+.012)),P(s1,0,k*(sp+.012)),P(s1,.1,k*(sp+.012)),P(s0,.1,k*(sp+.012)),NOC,N(k),3)
    for p,q in porte:   # stipiti
        for s_ in(p,q):
            for k in(1,-1):d.a.q(P(s_-.05,0,k*(sp+.02)),P(s_+.05,0,k*(sp+.02)),P(s_+.05,2.2,k*(sp+.02)),P(s_-.05,2.2,k*(sp+.02)),NOC,N(k),3)
        for k in(1,-1):d.a.q(P(p-.05,2.15,k*(sp+.02)),P(q+.05,2.15,k*(sp+.02)),P(q+.05,2.25,k*(sp+.02)),P(p-.05,2.25,k*(sp+.02)),NOC,N(k),3)
# ---------- arredi (davanti = +x locale)
def cus(m,o,sz,uv,r=.24,nu=16,nv=6):
    t=np.linspace(0,2*np.pi,nu+1)+np.pi/4;f=np.linspace(-np.pi/2,np.pi/2,nv+1);sp=lambda x,k:np.sign(x)*np.abs(x)**k;P=np.array([[(sp(np.cos(b),.3)*sp(np.cos(a),r),sp(np.sin(b),.45),sp(np.cos(b),.3)*sp(np.sin(a),r)) for a in t] for b in f])*np.array(sz)/2+np.array(o);o=np.array(o,float);U=np.tile(mid(uv),(nv+1,nu+1,1))+np.dstack([(P[...,0]-o[0])*.01,(P[...,1]-o[1])*.02]);m.surf(P,U,('c',o))
def divano(d,x,z,r,l,uv=CRE,cu=BLU):
    m=d.at(x,z,r);d.sol(-.48,.48,-l/2-.15,l/2+.15,0,.8);m.bx((0,.13,0),(.44,.1,l/2),NOC);n=max(1,round(l/.95))
    for i in range(n):
        a=-l/2+(i+.5)*l/n;cus(m,(.06,.34,a),(.82,.24,l/n*.985),uv);cus(m,(-.33,.63,a),(.24,.46,l/n*.97),uv)
        if i%2==0:cus(m,(-.13,.6,a+.1),(.15,.36,.4),cu,.4)
    for s in(1,-1):cus(m,(0,.38,s*(l/2+.1)),(.88,.5,.2),uv)
def poltrona(d,x,z,r,uv=CUO):
    m=d.at(x,z,r);d.sol(-.4,.4,-.42,.42,0,.8);cus(m,(.04,.36,0),(.7,.2,.6),uv);cus(m,(-.3,.62,0),(.18,.62,.72),uv,.4);[cus(m,(.0,.46,s*.36),(.72,.3,.12),uv,.4) for s in(1,-1)];[m.tube((a,0,b),(a,.27,b),.014,.022,OTT,5) for a in(-.28,.28) for b in(-.28,.28)]
def tavolino(d,x,z,a,b,uv=MAR,h=.38):
    m=d.at(x,z);d.sol(-a,a,-b,b,0,h);m.bx((0,h,0),(a,.025,b),uv);m.bx((0,h*.5,0),(a*.6,h*.5-.03,b*.6),NOC);m.cush((a*.3,h+.09,b*.2),(.18,.14,.18),AMB,10,6,1);m.bx((-a*.3,h+.045,-b*.25),(.15,.02,.11),BLU)
def tappeto(d,x,z,a,b,uv=TAC): d.at(x,z).q((-a,.012,-b),(a,.012,-b),(a,.012,b),(-a,.012,b),uv,(0,1,0))
def lampada(d,x,z,h=1.55,y=0):
    m=d.at(x,z,0,y);m.tube((0,0,0),(0,.03,0),.13,.13,OTT,12);m.disc((0,.03,0),.13,OTT,1,12);m.tube((0,.03,0),(0,h,0),.012,.012,OTT,5);d.luci.tube((0,h-.12,0),(0,h+.16,0),.2 if h>1 else .13,.13 if h>1 else .08,LUM,12)
def murano(d,x,z,r=.7,n=8,drop=.35):   # lampadario di Murano: bracci in vetro ambra, acqua e rosa
    m=d.at(x,z,0,d.h);m.tube((0,-drop,0),(0,0,0),.012,.012,OTT,5);m.cush((0,-.02,0),(.24,.05,.24),OTT,10,4,1);y=-drop
    for k,(a,b,uv) in enumerate(((.18,.16,AMB),(.12,.22,ACQ),(.2,.12,AMB),(.1,.16,RSA))):y-=b*.8;d.luci.cush((0,y,0),(a,b,a),uv,10,6,1)
    for i in range(n):
        a=i*2*np.pi/n;e=np.array((np.cos(a),0,np.sin(a)));Q=[e*.05+[0,-drop-.3,0],e*r*.45+[0,-drop-.46,0],e*r*.85+[0,-drop-.34,0],e*r+[0,-drop-.16,0]];d.luci.sweep(Q,[.018,.02,.018,.014],AMB if i%2 else ACQ,5,False);d.luci.sweep([Q[3],Q[3]+[0,.03,0],Q[3]+[0,.1,0]],[.02,.055,.035],RSA if i%2 else AMB,7,False);d.luci.tube(Q[3]+[0,.05,0],Q[3]+[0,.17,0],.016,.01,LUM,5);d.luci.cush(e*r*.62+[0,-drop-.52,0],(.05,.1,.05),ACQ if i%2 else RSA,6,4,1)
def pianta(d,x,z,s=1.):
    m=d.at(x,z);d.sol(-.25*s,.25*s,-.25*s,.25*s,0,1.2);m.tube((0,0,0),(0,.5*s,0),.17*s,.24*s,BIA,12);m.disc((0,.47*s,0),.22*s,SEM,1,10);r=np.random.default_rng(int(abs(x*31+z*7)))
    for i in range(10):a=i*2.4;l=r.uniform(.3,.5)*s;m.sweep([(0,.45*s,0),(np.cos(a)*l*.5,.45*s+l*1.3,np.sin(a)*l*.5),(np.cos(a)*l,.45*s+l*1.45,np.sin(a)*l)],[.02,.08*s,.01],VER,4,False,.3)
def quadro(d,x,z,r,k,w=1.3,h=.86,y=1.55): d.at(x,z,r).bx((.02,y,0),(.02,h/2,w/2),QD[k%4],0,'X');d.a.bx((.012,y,0),(.018,h/2+.02,w/2+.02),NER,0,'xyYzZ')
def sedia(d,x,z,r,uv=CRE):
    m=d.at(x,z,r);d.sol(-.24,.24,-.24,.24,0,.9);cus(m,(0,.45,0),(.48,.1,.48),uv,.3,12,4);cus(m,(-.23,.74,0),(.08,.52,.46),uv,.3,12,4);[m.tube((a,0,b),(a*.9,.42,b*.9),.012,.02,NOC,5) for a in(-.2,.2) for b in(-.2,.2)]
def tavolo(d,x,z,lx,lz,n,uv=NOC,piatti=True):   # sedie sui due lati lunghi (lungo z)
    m=d.at(x,z);d.sol(-lx,lx,-lz,lz,0,.76);m.bx((0,.74,0),(lx,.03,lz),uv);[m.bx((0,.36,s*lz*.55),(lx*.4,.36,.1),OTT) for s in(1,-1)]
    for i in range(n):
        q=-lz+(i+.5)*2*lz/n
        for s in(1,-1):
            if piatti:
                m=d.at(x,z);m.tube((s*(lx-.24),.77,q),(s*(lx-.24),.785,q),.11,.14,BIA,12);m.disc((s*(lx-.24),.783,q),.135,BIA,1,12);m.tube((s*(lx-.45),.77,q+.12),(s*(lx-.45),.93,q+.12),.018,.035,VTR,6);[m.bx((s*(lx-.24),.775,q+e),(.09,.004,.008),ACC) for e in(-.17,.17)]
            sedia(d,x+s*(lx+.32),z+q,np.pi if s>0 else 0)
    if piatti:
        for q in(-lz*.5,0,lz*.5):m=d.at(x,z+q);m.tube((0,.77,0),(0,.9,0),.05,.08,ACQ,8);[m.cush((.07*np.cos(k*1.3),.98+.03*(k%3),.07*np.sin(k*1.3)),(.09,.08,.09),RSA if k%2 else BIA,6,4,1) for k in range(6)]
def letto(d,x,z,r,w=1.8,uv=BIA,cop=BLU,test=2.6):
    m=d.at(x,z,r);l=2.1;d.sol(0,l+.1,-w/2,w/2,0,.6);m.bx((l/2,.15,0),(l/2,.13,w/2-.03),NOC);cus(m,(l/2+.03,.4,0),(l,.3,w),uv,.14);cus(m,(l*.72,.5,0),(l*.5,.16,w+.05),cop,.14);[cus(m,(.33,.64,s*w*.25),(.4,.2,w*.42),uv,.4) for s in(1,-1)];[cus(m,(.62,.62,s*w*.17),(.18,.32,.42),CUO,.4) for s in(1,-1)]
    n=max(3,int(test/.5))
    for i in range(n):cus(m,(.0,.85,-test/2+(i+.5)*test/n),(.1,1.2,test/n*.97),CRE,.18,12,6)
    for s in(1,-1):
        zz=s*(w/2+.32);m=d.at(x,z,r);d.sol(0,.45,zz-.24,zz+.24,0,.5);m.bx((.24,.26,zz),(.21,.22,.24),ROV);m.bx((.455,.32,zz),(.01,.012,.09),OTT);k,q=np.cos(r),np.sin(r);lampada(d,x+.22*k+zz*q,z-.22*q+zz*k,.42,.48)
def armadio(d,x,z,r,l,h=2.4,uv=ROV,aperto=False):
    m=d.at(x,z,r);d.sol(0,.6,-l/2,l/2,0,h)
    if aperto:
        n=max(1,round(l/1.4));m.bx((.02,h/2,0),(.02,h/2,l/2),NOC);[m.bx((.3,h/2,-l/2+k*l/n),(.3,h/2,.025),NOC) for k in range(n+1)];m.bx((.3,h,0),(.3,.025,l/2),NOC);m.bx((.3,.32,0),(.29,.3,l/2-.02),ROV)
        for k in range(n):m.q((.32,.66,-l/2+k*l/n+.04),(.32,.66,-l/2+(k+1)*l/n-.04),(.32,h-.12,-l/2+(k+1)*l/n-.04),(.32,h-.12,-l/2+k*l/n+.04),VES,(1,0,0));m.bx((.595,.32,-l/2+(k+.5)*l/n),(.01,.01,.12),OTT);d.luci.bx((.5,h-.05,-l/2+(k+.5)*l/n),(.02,.01,l/n/2-.06),LUM)
    else:
        m.bx((.3,h/2,0),(.3,h/2,l/2),uv);n=max(2,round(l/.55))
        for k in range(1,n):m.bx((.601,h/2,-l/2+k*l/n),(.003,h/2-.03,.004),NER)
        for k in range(n):m.bx((.615,1.05,-l/2+(k+(.88 if k%2==0 else .12))*l/n),(.01,.16,.01),OTT)
def parete(d,x,z,r,l,h,uv,prof=.35,rip=0): m=d.at(x,z,r);d.sol(0,prof,-l/2,l/2,0,h);m.bx((prof/2,h/2,0),(prof/2,h/2,l/2),NOC,0,'xzZY');asp=(uv[2]-uv[0])*TW/((uv[3]-uv[1])*TH);n=max(1,round(l/(h*asp)));[(m.q((prof-.02,.05,-l/2+k*l/n+.03),(prof-.02,.05,-l/2+(k+1)*l/n-.03),(prof-.02,h-.05,-l/2+(k+1)*l/n-.03),(prof-.02,h-.05,-l/2+k*l/n+.03),uv,(1,0,0)),m.bx((prof,h/2,-l/2+k*l/n),(.02,h/2,.02),NOC)) for k in range(n)];m.bx((prof,h/2,-l/2+.02),(.02,h/2,.02),NOC);m.bx((prof,h/2,l/2-.02),(.02,h/2,.02),NOC)
def tv(d,x,z,r,w=1.9,y=1.5): m=d.at(x,z,r);m.bx((.03,y,0),(.03,w*.29,w/2),NER);d.luci.q((.065,y-w*.27,-w/2+.03),(.065,y-w*.27,w/2-.03),(.065,y+w*.27,w/2-.03),(.065,y+w*.27,-w/2+.03),SC[3],(1,0,0))
def camino(d,x,z,r,w=2.4):
    m=d.at(x,z,r);d.sol(0,.4,-w/2,w/2,0,d.h);h=d.h
    m.bx((.2,h/2,0),(.2,h/2,w/2),MAN,0,'zZ');m.q((.4,0,-w/2),(.4,0,w/2),(.4,.35,w/2),(.4,.35,-w/2),MAN,(1,0,0));m.q((.4,.85,-w/2),(.4,.85,w/2),(.4,h,w/2),(.4,h,-w/2),MAN,(1,0,0));[m.q((.4,.35,s*w/2),(.4,.35,s*w*.38),(.4,.85,s*w*.38),(.4,.85,s*w/2),MAN,(1,0,0)) for s in(1,-1)];d.luci.q((.2,.35,-w*.38),(.2,.35,w*.38),(.2,.85,w*.38),(.2,.85,-w*.38),FUO,(1,0,0));m.bx((.41,.35,0),(.02,.015,w*.39),OTT);m.bx((.41,.85,0),(.02,.015,w*.39),OTT);k,q=np.cos(r),np.sin(r);tv(d,x+.4*k,z-.4*q,r,1.7,1.62)
def bancone(d,x,z,r,l,uv=MAN,sg=3,h=1.08):   # bar: davanti +x, sgabelli davanti
    m=d.at(x,z,r);d.sol(-.32,.32,-l/2,l/2,0,h);m.bx((0,h/2,0),(.28,h/2,l/2-.04),ROV);m.bx((.0,h,0),(.38,.03,l/2),uv);d.luci.bx((.29,h-.08,0),(.01,.02,l/2-.08),LUA);d.luci.bx((.29,.06,0),(.01,.02,l/2-.08),LUA)
    for i in range(sg):
        a=-l/2+(i+.5)*l/sg;m=d.at(x,z,r);d.sol(.55,.95,a-.2,a+.2,0,.8);m.tube((.75,0,a),(.75,.7,a),.02,.02,OTT,6);m.disc((.75,.02,a),.2,OTT,1,12);cus(m,(.75,.75,a),(.38,.1,.38),CUO,.6,12,4);m.sweep([(.75,.24,a+.16),(.91,.24,a),(.75,.24,a-.16),(.59,.24,a),(.75,.24,a+.16)],.01,OTT,4,False)
    for i in range(3):m=d.at(x,z,r);m.tube((-.1,h+.03,-l*.3+i*.16),(-.1,h+.18,-l*.3+i*.16),.02,.04,VTR,6)
def piano(d,x,z,r):
    m=d.at(x,z,r);d.sol(-1.0,.95,-.75,.75,0,1.);t=np.array([(.55,-.74),(.55,.74),(.1,.74),(-.35,.62),(-.75,.3),(-1.05,-.1),(-1.1,-.45),(-.9,-.74),(.55,-.74)]);n=len(t);m.surf([np.c_[t[:,0],np.full(n,.66),t[:,1]],np.c_[t[:,0],np.full(n,.98),t[:,1]]],m.uvg(2,n,NER),('c',(-.2,.8,0)))
    for y,o in((.98,(0,1,0)),(.66,(0,-1,0))):m.raw(np.vstack([[-.2,y,0],np.c_[t[:-1,0],np.full(n-1,y),t[:-1,1]]]),[o]*n,[mid(NER)]*n,[q for i in range(n-1) for q in(0,1+i,1+(i+1)%(n-1))],True)
    m.poly([(0,0),(1.0,1.0),(1.03,.98),(.04,0)],0,.01,NER);L=np.array([(.2,1.0,-.74),(-.35,1.0,-.74),(-1.0,1.0,-.4),(-.6,1.0,.4)]);A=[(.35,.99,-.74),(-.9,.99,-.74),(-.9,1.62,-1.02),(.35,1.62,-1.02)];m.q(*A,NER,(0,.3,1));m.q(*A,NER,(0,-.3,-1));m.tube((-.3,.98,.5),(-.3,1.45,-.9),.012,.012,OTT,4)
    m.bx((.74,.68,0),(.2,.04,.74),NER);m.q((.58,.725,-.62),(.92,.725,-.62),(.92,.725,.62),(.58,.725,.62),NER,(0,1,0));P=[(.92,.73,-.62),(.92,.73,.62),(.64,.73,.62),(.64,.73,-.62)];m.q(*P,PIAN,(0,1,0));[m.tube((a,0,b),(a,.66,b),.03,.05,NER,7) for a,b in((.4,-.6),(.4,.6),(-.7,0))];cus(m,(1.35,.46,0),(.36,.1,.8),NER,.3,12,4);[m.tube((1.35+a,0,b),(1.35+a,.42,b),.015,.015,NER,5) for a in(-.12,.12) for b in(-.3,.3)]
def lavabo(d,x,z,r,l,n=1):
    m=d.at(x,z,r);d.sol(0,.55,-l/2,l/2,0,.88);m.bx((.27,.55,0),(.26,.28,l/2),NOC);m.bx((.28,.85,0),(.28,.03,l/2+.02),MAR)
    for i in range(n):
        a=-l/2+(i+.5)*l/n;m.sweep([(.3,.86,a),(.3,.9,a),(.3,.98,a)],[.12,.19,.21],BIA,14,False);m.disc((.3,.9,a),.18,ACQ,1,14);m.sweep([(.05,.88,a),(.05,1.1,a),(.12,1.14,a),(.2,1.1,a)],.013,OTT,5);m.bx((.012,1.6,a),(.012,.42,min(.42,l/n*.42)),SPE);d.luci.bx((.03,2.06,a),(.02,.02,min(.4,l/n*.4)),LUM)
def wc(d,x,z,r): m=d.at(x,z,r);d.sol(0,.65,-.2,.2,0,.8);cus(m,(.36,.24,0),(.6,.36,.38),BIA,.6);cus(m,(.36,.43,0),(.52,.05,.38),BIA,.7);m.bx((.05,.75,0),(.04,.28,.24),BIA)
def doccia(d,x,z,r,a=1.,b=1.2):   # angolo: vetro davanti
    m=d.at(x,z,r);d.sol(0,a,-b/2-.03,-b/2+.03,0,2);m.bx((a/2,.03,0),(a/2,.03,b/2),MAN);d.vetro.q((a,.06,-b/2),(a,.06,b*.05),(a,2.1,b*.05),(a,2.1,-b/2),(0,0,0,0),(1,0,0));[d.vetro.q((0,.06,s*b/2),(a,.06,s*b/2),(a,2.1,s*b/2),(0,2.1,s*b/2),(0,0,0,0),(0,0,1)) for s in(-1,)];m.sweep([(.04,1.0,0),(.04,2.2,0),(.3,2.25,0)],.014,OTT,5);m.tube((.36,2.2,0),(.36,2.235,0),.15,.15,OTT,12);m.disc((.36,2.2,0),.15,ACC,-1,12)
def vasca(d,x,z,r,l=1.9):
    m=d.at(x,z,r);d.sol(-.45,.45,-l/2,l/2,0,.6);t=np.linspace(0,2*np.pi,25);E=lambda a,b,y:np.c_[a*np.cos(t),np.full(25,y)+.07*np.abs(np.sin(t))**3*(y>.4),b*np.sin(t)];m.surf([E(.32,l*.4,0),E(.42,l*.47,.3),E(.46,l*.5,.58)],m.uvg(3,25,BIA),('c',(0,.3,0)));m.surf([E(.46,l*.5,.58),E(.4,l*.46,.58)],m.uvg(2,25,BIA),(0,1,0));m.surf([E(.4,l*.46,.58),E(.34,l*.42,.3)],m.uvg(2,25,BIA),(0,1,0));e=E(.37,l*.44,.42);e[:,1]=.44;d.a.raw(np.vstack([[0,.44,0],e]),[(0,1,0)]*26,[mid(ACQP)]+[(mid(ACQP)[0]+.05*np.cos(a),mid(ACQP)[1]+.02*np.sin(a)) for a in t],[q for j in range(24) for q in(0,1+j,2+j)],True);m.sweep([(-.6,0,0),(-.6,.95,0),(-.45,1.0,0),(-.3,.92,0)],.016,OTT,5)
def cucina(d,x0,x1,z0,z1):   # lungo la murata (z1) e la parete (x1), isola al centro
    s=1 if z1>0 else -1;l=x1-x0;cx=(x0+x1)/2;r=np.pi/2*s;zw=z1
    m=d.at(cx,zw,r);d.sol(0,.65,-l/2,l/2,0,.92);m.bx((.31,.44,0),(.3,.43,l/2),NOC);m.bx((.32,.9,0),(.33,.025,l/2),MAR);n=round(l/.6)
    for k in range(1,n):m.bx((.612,.45,-l/2+k*l/n),(.003,.38,.004),NER)
    m.bx((.62,.78,0),(.008,.012,l/2-.1),OTT);m.bx((.33,.915,-l*.2),(.22,.012,.34),ACC);m.sweep([(.1,.92,-l*.2),(.1,1.28,-l*.2),(.22,1.33,-l*.2),(.3,1.25,-l*.2)],.016,OTT,6)
    # colonna forni e frigo sulla parete di prua
    zz=abs(z1)-1.0;m=d.at(x1,s*(abs(z1)-.65-1.3),np.pi);d.sol(0,.65,-1.3,1.3,0,2.4);m.bx((.31,1.2,0),(.31,1.2,1.3),NOC);m.bx((.63,1.2,s*-.75*-1),(.012,1.1,.5),INX);m.bx((.63,1.2,s*-.75*-1),(.02,1.1,.006),NER)
    for y in(.95,1.6):m.bx((.63,y,s*.0-s*.75),(.012,.28,.3),NER);d.luci.bx((.644,y-.03,-s*.75),(.002,.14,.22),LUA);m.bx((.665,y+.21,-s*.75),(.012,.012,.26),ACC)
    zc=(z0+z1)/2-s*.1;m=d.at(cx-.35,zc);a,b=l*.31,.55;d.sol(-a,a,-b,b,0,.94);m.bx((0,.44,0),(a-.05,.44,b-.08),ROV);m.bx((0,.91,0),(a,.035,b),MAR);[m.bx((s_*(a-.0),.44,0),(.03,.44,b),MAR) for s_ in(1,-1)];m.bx((.25,.948,0),(.42,.005,.28),NER)
    for p,q in((.05,-.12),(.45,-.12),(.05,.13),(.45,.13)):m.sweep([(p+.09*np.cos(t),.954,q+.09*np.sin(t)) for t in np.linspace(0,6.283,13)],.004,GRI,4,False)
    m.tube((.05,.955,-.12),(.05,1.08,-.12),.1,.1,ACC,14);m.disc((.05,1.08,-.12),.1,ACC,1,14);m.tube((-.55,.945,0),(-.55,1.0,0),.1,.17,ACQ,12);[m.cush((-.55+.08*np.cos(k*1.6),1.03,.08*np.sin(k*1.6)),(.1,.1,.1),(AMB,ROS,VER)[k%3],7,5,1) for k in range(5)]
    m.tube((.25,1.95,0),(.25,d.h,0),.14,.14,ACC,12);m.tube((.25,1.85,0),(.25,1.97,0),.42,.14,ACC,16);[(m.tube((p,1.85,-.3*0),(p,d.h,0),.006,.006,OTT,4),d.luci.cush((p,1.78,0),(.16,.2,.16),(AMB,ACQ)[k%2],10,6,1)) for k,p in enumerate((-.75,-.45))]
    for k in range(3):q=-s*(b+.35);m=d.at(cx-.35,zc);d.sol(-.7+k*.6-.18,-.7+k*.6+.18,q-.18,q+.18,0,.7);m.tube((-.7+k*.6,0,q),(-.7+k*.6,.62,q),.018,.018,OTT,6);m.disc((-.7+k*.6,.02,q),.17,OTT,1,10);cus(m,(-.7+k*.6,.66,q),(.36,.09,.36),CRE,.6,12,4)
C0=(-6.25,-.3);BU=(-7.65,-4.85,-1.7,1.1);LF=(-3.9,-2.7)
def nucleo(d,sotto=True,sopra=True):   # scala a chiocciola e ascensore di vetro, stessi punti su ogni ponte
    if sopra:
        m=d.at(*C0);H_={'acqua':3.07,'principale':3.21,'armatore':3.2}[d.nome];n=16;m.tube((0,0,0),(0,H_+1.0,0),.07,.07,OTT,10)
        for k in range(n):
            a0,a1=np.pi*.5+k*2*np.pi*.86/n,np.pi*.5+(k+1.12)*2*np.pi*.86/n;y=(k+1)*H_/n;p=lambda r_,a,y_:(r_*np.cos(a),y_,r_*np.sin(a));A=[p(.07,a0,y),p(1.3,a0,y),p(1.3,a1,y),p(.07,a1,y)];B=[(q[0],q[1]-.05,q[2]) for q in A];m.q(*A,ROV,(0,1,0));m.q(*B,ROV,(0,-1,0));m.q(B[0],B[1],A[1],A[0],LUA,(A[0][0]-A[3][0],0,A[0][2]-A[3][2]));m.q(B[1],B[2],A[2],A[1],NOC,(np.cos(a0),0,np.sin(a0)));m.q(B[3],B[2],A[2],A[3],NOC,(A[3][0]-A[0][0],0,A[3][2]-A[0][2]))
        a=np.linspace(np.pi*.5,np.pi*.5+2*np.pi*.88,34);y=np.interp(a,[a[0],a[-1]],[.2,H_+.15]);Q=np.c_[1.32*np.cos(a),y,1.32*np.sin(a)];m.sweep(Q+[0,.95,0],.026,OTT,6);d.vetro.surf([Q,Q+[0,.92,0]],np.zeros((2,34,2)),('c',(0,1.5,0)));d.sol(-.15,.15,-.15,.15,0,d.h)
        SOL[d.nome+'_scala']=dict(centro=[C0[0],C0[1]],raggio=1.3,y0=d.y,y1=d.y+H_,da=90,gradi=310)
    if sotto:   # parapetto attorno al vuoto
        a,b,e,f=BU;m=d.at(0,0)
        for p,q in(((a,e),(b,e)),((a,e),(a,f)),((b,e),(b,.0))):
            P=[(p[0],0,p[1]),(q[0],0,q[1]),(q[0],1.0,q[1]),(p[0],1.0,p[1])];d.vetro.q(*P,(0,0,0,0),(1,0,.01));m.tube(P[3],P[2],.025,.025,OTT,6);SOL[d.nome].append([min(p[0],q[0])-.04,max(p[0],q[0])+.04,min(p[1],q[1])-.04,max(p[1],q[1])+.04,d.y,d.y+1.05])
        m.tube((a,0,f),(b,0,f),.03,.03,OTT,5)
    x,z=LF;w=.78;m=d.at(x,z);d.sol(-w,w,-w,w,0,d.h);m.bx((0,.02,0),(w,.02,w),MAR)
    for s in(1,-1):
        for t in(1,-1):m.bx((s*w,d.h/2,t*w),(.035,d.h/2,.035),OTT)
        d.vetro.q((-w,.04,s*w),(w,.04,s*w),(w,d.h,s*w),(-w,d.h,s*w),(0,0,0,0),(0,0,s));d.vetro.q((s*w,.04,-w),(s*w,.04,w),(s*w,d.h,w),(s*w,d.h,-w),(0,0,0,0),(s,0,0))
    m.bx((0,2.2,w),(w,.03,.03),OTT);d.luci.disc((0,d.h-.03,0),.4,LUM,-1,16);m.bx((w+.02,1.1,w+.02),(.02,.12,.05),ACC);d.luci.bx((w+.045,1.14,w+.02),(.003,.03,.03),LUA)
def pianerottolo(d):
    m=d.at(0,0);A=[(-5.62,0,.12),(-4.85,0,.12),(-4.85,0,1.1),(-5.62,0,1.1)];d.marmo.q(*A,(0,0,.4,.45),(0,1,0));m.q(*[(x,-.12,z) for x,_,z in A],BIA,(0,-1,0));m.q((-5.62,-.12,.12),(-5.62,-.12,1.1),(-5.62,0,1.1),(-5.62,0,.12),OTT,(-1,0,0));m.q((-5.62,-.12,.12),(-4.85,-.12,.12),(-4.85,0,.12),(-5.62,0,.12),OTT,(0,0,-1))
def faretti(d,x0,x1,z0,z1,p=1.9):
    for x in np.arange(x0+p/2,x1,p):
        for z in np.arange(z0+p/2,z1,p):d.at(0,0);d.luci.disc((x,d.h-.012,z),.07,LUM,-1,8)
def camera(d,x0,x1,s,W,k,cop):   # camera ospiti: s = lato; porta sul corridoio a x0+0,6
    z=lambda v:s*v;zi=.75;zo=float(np.min(W(np.linspace(x0,x1,5))))-SMI;xb=x0+2.05
    muro(d,xb,s*(zi+1.25),xb,s*zo,[(.2,1.05)] if s>0 else [(.2,1.05)],W);muro(d,x0,s*(zi+1.25),xb,s*(zi+1.25),())
    letto(d,x1-.12,s*(zi+zo)/2+s*.1,np.pi,1.7,cop=cop,test=2.5);quadro(d,x1-.08,s*(zi+zo)/2+s*.1,np.pi,k,1.2,.55,1.95);tappeto(d,x1-1.7,s*(zi+zo)/2+s*.1,1.1,1.45)
    armadio(d,(xb+x1)/2-.3+0*k,s*(zi+.0)+s*0,-np.pi/2*s,1.6) if False else None
    armadio(d,x0+1.12+.0,s*(zi+1.19),np.pi/2*s,1.2,2.3) if False else None
    armadio(d,xb+2.0,s*(zi+.0),-np.pi/2*s,1.6);poltrona(d,xb+.6,s*(zo-.75),(.6 if s<0 else -.6)*-1 if False else np.pi/4*s,CUO);lampada(d,xb+1.35,s*(zo-.45));tv(d,xb+.07,s*(zi+zo)/2+s*.9,0,1.1,1.5)
    # bagno
    xm=(x0+xb)/2;lavabo(d,x0+.07,s*(zi+2.05),0,1.0);wc(d,x0+.07,s*(zi+3.0),0);doccia(d,x0+1.0,s*zo,np.pi/2*s,1.0,1.75);murano(d,(xb+x1)/2-.3,s*(zi+zo)/2,.4,6,.12);faretti(d,x0,xb,*sorted((s*zi,s*zo)),1.6)
PASSO=3.2
LISTA=[]
# ===== ponte acqua: beach club, palestra, spa
d=Ponte('acqua',.97,2.6);W=lambda x:np.interp(x,[-38.5,-34,-30,-24,-9],[6.35,6.5,6.7,6.85,6.9]);d1=d;W1=W
pav(d,-38.35,-27.,-6.6,6.6,W,'parquet');pav(d,-27,-17.5,-6.9,-.8,W,'marmo');pav(d,-27,-17.5,.8,6.9,W,'parquet');pav(d,-27,-9.1,-.8,.8,W,'parquet',(-7.65,-4.85,-1.7,1.1) if False else None);pav(d,-17.5,-9.1,.8,6.9,W,'marmo');pav(d,-17.5,-9.1,-6.9,-.8,W,'marmo');pav(d,-9.1,-2.6,-6.9,1.35,W,'marmo',bs=BU)
def murata(d,x0,x1,W,sd,win):
    d.at(0,0);xs=np.unique(np.r_[np.arange(x0,x1,1.1),x1]);z=sd*(W(xs)-SMI)
    for i in range(len(xs)-1):d.a.q((xs[i],0,z[i]),(xs[i+1],0,z[i+1]),(xs[i+1],d.h,z[i+1]),(xs[i],d.h,z[i]),PAR,(0,0,-sd))
    for a in win:
        zz=sd*(float(min(W(a-.1),W(a+3.1)))-SMI-.03);d.luci.q((a,.62,zz),(a+3,.62,zz),(a+3,1.78,zz),(a,1.78,zz),QD[1],(0,0,-sd));[d.a.bx((a+e,1.2,zz),(.04,.64,.03),NOC) for e in(0,3)];[d.a.bx((a+1.5,y,zz),(1.54,.04,.03),NOC) for y in(.6,1.8)]
WI=[-34.5+4.1*k for k in range(6)]
for sd in(1,-1):murata(d,-38.35,-9.1 if sd>0 else -2.6,W,sd,WI)
muro(d,-27,-6.6,-27,6.6,[(5.95,7.25)],W,ROV,PAR);muro(d,-27,-.8,-9.1,-.8,[(2.,2.9),(11.3,12.2)]);muro(d,-27,.8,-9.1,.8,[(5.,5.9),(11.3,12.2)]);muro(d,-17.5,-6.9,-17.5,-.8,(),W);muro(d,-17.5,.8,-17.5,6.9,(),W);muro(d,-9.1,.8,-9.1,6.9,(),W);muro(d,-9.1,1.4,-2.6,1.4,());muro(d,-2.6,-6.9,-2.6,1.4,(),W);muro(d,-9.1,-6.9,-9.1,-.8,(),W)
# specchio di poppa: vetrata aperta sul beach club
d.at(0,0);[d.a.bx((-38.4,1.2,z),(.05,1.2,.05),ACC) for z in(-4.45,-2.67,-.89,.89,2.67,4.45)];[d.vetro.q((-38.4,0,a),(-38.4,0,a+1.78),(-38.4,2.4,a+1.78),(-38.4,2.4,a),(0,0,0,0),(1,0,0)) for a in(-4.45,-2.67,.89,2.67)];[d.a.q((-38.33,0,s*4.45),(-38.33,0,s*6.3),(-38.33,2.6,s*6.3),(-38.33,2.6,s*4.45),PAR,(1,0,0)) for s in(1,-1)]
bancone(d,-29.6,2.6,np.pi,3.4,MAR,4);parete(d,-27.08,3.1,np.pi,4.4,2.2,BOT);parete(d,-27.08,-3.6,np.pi,3.4,2.2,LIB);divano(d,-33,-5.3,-np.pi/2,3.8);divano(d,-33,5.3,np.pi/2,3.8);tavolino(d,-33,-3.9,.8,.4);tavolino(d,-33,3.9,.8,.4);tappeto(d,-33,-4.2,2.2,1.4);tappeto(d,-33,4.2,2.2,1.4);[poltrona(d,-35.7+0*k,z,0 if k else 0,CRE) for k,z in enumerate((-1.2,1.2))];tavolino(d,-34.5,0,.35,.35);pianta(d,-37.6,5.4,1.3);pianta(d,-37.6,-5.4,1.3);murano(d,-33.5,0,.9,10,.2);faretti(d,-38,-27.2,-5.5,5.5,2.2)
# palestra (dritta)
for k in range(3):
    m=d.at(-25.6+k*1.5,5.2,-np.pi/2);d.sol(-1,.9,-.42,.42,0,1.3);m.bx((0,.12,0),(.95,.1,.4),NER);m.bx((-.05,.225,0),(.8,.008,.26),GRI);[m.tube((.8,.2,s*.36),(.62,1.3,s*.36),.03,.025,ACC,6) for s in(1,-1)];m.bx((.64,1.32,0),(.05,.14,.36),NER);d.luci.q((.585,1.22,-.22),(.585,1.22,.22),(.585,1.42,.22),(.585,1.42,-.22),SC[2],(-1,0,0))
m=d.at(-20.3,4.9,0);d.sol(-.7,.7,-.4,.4,0,1.2);cus(m,(0,.46,0),(1.3,.12,.34),NER,.3);[m.bx((a,.2,0),(.04,.2,.18),ACC) for a in(-.45,.45)];[m.tube((-.5,0,s*.5),(-.5,1.15,s*.5),.025,.025,ACC,6) for s in(1,-1)];m.tube((-.5,1.15,-.95),(-.5,1.15,.95),.014,.014,ACC,6);[m.tube((-.5,1.15,s*(.78+e)),(-.5,1.15,s*(.82+e)),.2,.2,NER,14) for s in(1,-1) for e in(0,.06)];[[m.raw([(-.5,1.15,s*.9)]+[(-.5+.2*np.cos(t),1.15+.2*np.sin(t),s*.9) for t in np.linspace(0,6.283,15)],[(0,0,s)]*16,[mid(NER)]*16,[q for j in range(14) for q in(0,1+j,2+j)],True)] for s in(1,-1)]
m=d.at(-17.6,3.4,np.pi);d.sol(0,.5,-1.2,1.2,0,1.);[m.bx((.25,y,0),(.22,.03,1.2),ACC) for y in(.35,.8)];[(m.tube((.12,y+.1,z),(.38,y+.1,z),.022,.022,ACC,5),[m.tube((a,y+.1,z),(a+.09,y+.1,z),.07,.07,NER,8) for a in(.08,.33)],[m.disc((a,y+.1,z),.001,NER,1,3) for a in(.08,)]) for y in(.35,.8) for z in np.linspace(-1,1,7)];d.at(0,0).q((-26.9,.3,.87),(-22.2,.3,.87),(-22.2,2.3,.87),(-26.9,2.3,.87),SPE,(0,0,1));faretti(d,-27,-17.5,.8,6.6,2)
# spa (sinistra): lettini per massaggi, sauna, vasca
for x in(-25.4,-23.2):m=d.at(x,-4.9,np.pi/2);d.sol(-1,1,-.38,.38,0,.8);m.bx((0,.36,0),(.75,.33,.24),ROV);cus(m,(0,.74,0),(1.95,.14,.72),CRE,.2);cus(m,(-.78,.84,0),(.3,.12,.5),BIA,.4);cus(m,(.4,.83,0),(.5,.08,.5),BLU,.3)
m=d.at(-19.2,-4.7,0);d.sol(-1.55,1.6,-2.0,2.0,0,2.3) if False else None;muro(d,-20.8,-6.7,-20.8,-2.6,(),W,ROV,ROV,.05);d.at(0,0);d.vetro.q((-20.8,0,-2.6),(-17.56,0,-2.6),(-17.56,2.2,-2.6),(-20.8,2.2,-2.6),(0,0,0,0),(0,0,1));SOL['acqua'].append([-20.8,-18.7,-2.64,-2.56,.97,3.2]);[d.a.bx((-19.2,.22+k*.4,-6.1+k*0+(.0 if k else .55)),(1.52,.2+k*.18 if 0 else .2,.45),ROV) for k in(0,1)];d.sol(-20.75,-17.6,-6.7,-5.1,0,.9);d.a.bx((-18.1,.4,-3.2),(.3,.4,.3),NER);[d.a.cush((-18.1+.15*np.cos(k*2),.84,-3.2+.15*np.sin(k*2)),(.17,.12,.17),GRI,6,4,1) for k in range(6)];d.luci.bx((-19.2,1.5,-6.66),(1.4,.02,.02),LUA);faretti(d,-27,-21,-6.4,-.8,2);pianta(d,-21.6,-6.1,1.1)
# lavanderia e cella, magazzino moto d'acqua
armadio(d,-17.4,3.8,0,4.6,2.3,INX);armadio(d,-9.2,3.8,np.pi,4.6,2.3,INX);armadio(d,-13.3,-6.65,-np.pi/2,7.5,2.2,BIA);[ (d.at(-13.2+k*.95,-1.0,np.pi/2) and None, d.a.bx((.33,.45,0),(.32,.44,.42),BIA), d.a.sweep([(.66,.5+.22*np.cos(t),.22*np.sin(t)) for t in np.linspace(0,6.283,15)],.03,ACC,5,False), d.sol(0,.65,-.42,.42,0,.9)) for k in range(2)];faretti(d,-17.5,-9.1,.8,6.6,2.2);faretti(d,-17.5,-9.1,-6.6,-.8,2.2);faretti(d,-27,-9.1,-.8,.8,1.6);quadro(d,-9.02+.0,-4,0,2);nucleo(d,False,True);pianta(d,-3.2,-5.9);divano(d,-6.2,-6.1,-np.pi/2,2.6)
# ===== ponte principale
d=Ponte('principale',4.04,2.70);W=H1;BM=BU;d2=d
pav(d,-27+SMI,-14.2,-5.6,5.6,W,'parquet');pav(d,-14.2,-8.6,-5.6,5.6,W,'parquet');pav(d,-8.6,-3.,-5.6,5.6,W,'marmo',BU,bs=BU);pav(d,-3,14-SMI,-.7,.7,W,'moquette');pav(d,-3,3.2,.7,5.6,W,'marmo');pav(d,-3,3.2,-5.6,-.7,W,'parquet')
for s in(1,-1):
    for a,b in((3.2,8.5),(8.5,13.84)):
        z=sorted((s*.7,s*5.6));pav(d,a+2.05,b,*z,W,'moquette');pav(d,a,a+2.05,*sorted((s*1.95,s*5.6)),W,'marmo');pav(d,a,a+2.05,*sorted((s*.7,s*1.95)),W,'moquette')
fianco(d,-27,14,W)
muro(d,-14.2,-5.6,-14.2,5.6,[(1.0,2.9),(8.3,10.2)],W);muro(d,-8.6,-5.6,-8.6,5.6,[(1.0,2.6),(8.6,10.2)],W);muro(d,-3,-5.6,-3,5.6,[(4.95,6.25)],W)
for s in(1,-1):
    muro(d,-3,s*.7,13.84,s*.7,[(2.6,3.6),(6.35,7.25),(11.65,12.55)],None,PAR,PAR);
    for x in(3.2,8.5):muro(d,x,s*.7,x,s*5.6,(),W)
# salone
divano(d,-20.6,-3.9,-np.pi/2,4.6);divano(d,-20.6,1.1,np.pi/2,4.6);tavolino(d,-20.6,-1.4,1.1,.55);tappeto(d,-20.6,-1.4,3.1,2.1);poltrona(d,-24.4,-2.3,0);poltrona(d,-24.4,-.5,0);poltrona(d,-17.3,-2.3,np.pi);poltrona(d,-17.3,-.5,np.pi);camino(d,-14.28,0,np.pi,2.6);piano(d,-24.3,3.7,-.5);bancone(d,-17.2,3.4,np.pi,2.6,MAN,3);parete(d,-14.28,3.0-.3,np.pi,1.5,2.1,BOT);murano(d,-20.6,-1.4,1.15,12,.25);pianta(d,-26.2,-5.0,1.3);pianta(d,-26.2,5.0,1.1);lampada(d,-23.5,-4.7);lampada(d,-17.6,-4.7);quadro(d,-14.13-.15,-2.35,np.pi,0,1.4,.9);faretti(d,-27,-14.3,-5.5,5.5,2.4)
# pranzo per 12
tavolo(d,-11.4,0,.72,2.7,6);murano(d,-11.4,-1.35,.62,8,.12);murano(d,-11.4,1.35,.62,8,.12);tappeto(d,-11.4,0,2.0,3.4,TAC);armadio(d,-11.4,-5.55,-np.pi/2,3.2,.95,NOC);armadio(d,-11.4,5.55,np.pi/2,3.2,.95,NOC);[ (d.at(-12.2+k*.8,s*5.25,0,.95) and None,d.a.sweep([(0,0,0),(0,.12,0),(0,.28,0),(0,.36,0)],[.05,.11,.07,.09],(AMB,ACQ,RSA)[k],10)) for k in range(3) for s in(1,-1)];quadro(d,-14.12,0,0,1,2.2,1.1,1.5);quadro(d,-8.68,0,np.pi,3,2.2,1.1,1.5)
nucleo(d);pianerottolo(d);divano(d,-5.8,-5.0,-np.pi/2,2.2);pianta(d,-8.1,4.9,1.2);pianta(d,-3.5,4.9,1.2);pianta(d,-3.5,-4.9,1.2);poltrona(d,-5.0,4.6,np.pi/2);poltrona(d,-6.8,4.6,np.pi/2);quadro(d,-3.08,-4.3,np.pi,2);quadro(d,-3.08,2.6,np.pi,0);faretti(d,-8.6,-3,1.4,5.4,1.9);faretti(d,-8.6,-3,-5.4,-1.9,1.9)
cucina(d,-2.94,3.14,.76,5.58);faretti(d,-3,3.2,.7,5.5,1.6)
# cantina vini e dispensa
parete(d,.1,-5.55,-np.pi/2,5.6,2.3,CAN);parete(d,3.13,-3.1,np.pi,3.6,2.3,CAN);parete(d,-2.93,-3.1,0,3.6,2.3,BOT);m=d.at(.1,-3.0);d.sol(-.5,.5,-.5,.5,0,1.);m.tube((0,0,0),(0,.95,0),.22,.16,NOC,12);m.tube((0,.95,0),(0,1.0,0),.5,.5,NOC,20);m.disc((0,1.0,0),.5,NOC,1,20);[m.tube((a,1.0,b),(a,1.16,b),.018,.036,VTR,7) for a,b in((.2,.1),(-.1,.24),(-.2,-.1))];m.tube((.05,1.0,-.2),(.05,1.2,-.2),.04,.04,VER,8);m.tube((.05,1.2,-.2),(.05,1.32,-.2),.016,.014,VER,6);murano(d,.1,-3.0,.4,6,.1);faretti(d,-3,3.2,-5.4,-.7,1.6)
for i,(s,x,cop) in enumerate(((1,3.2,BLU),(1,8.5,ROS),(-1,3.2,TOR),(-1,8.5,CUO))):camera(d,x,x+5.3,s,W,i,cop)
faretti(d,-3,13.8,-.7,.7,1.4);quadro(d,13.76,0,np.pi,1,.9,1.1);[quadro(d,-2.2+0*k,0,0,k) for k in()]
# ===== ponte armatore
d=Ponte('armatore',7.25,2.68);W=H2;d3=d
pav(d,-20+SMI,-8.6,-5.55,5.55,W,'parquet');pav(d,-8.6,-3,-5.55,5.55,W,'marmo',BU,bs=BU);pav(d,-3,8.4,-.75,.75,W,'moquette');pav(d,-3,2.4,.75,5.55,W,'parquet');pav(d,-3,2.4,-5.55,-.75,W,'parquet');pav(d,2.4,8.4,.75,5.55,W,'moquette');pav(d,2.4,8.4,-5.55,-.75,W,'marmo');pav(d,8.4,17.02,-5.55,5.55,W,'moquette')
fianco(d,-20,17.2,W);muro(d,-8.6,-5.55,-8.6,5.55,[(1.,2.6),(8.5,10.1)],W);muro(d,-3,-5.55,-3,5.55,[(4.9,6.2)],W);muro(d,2.4,.75,2.4,5.55,(),W);muro(d,2.4,-5.55,2.4,-.75,(),W);muro(d,8.4,-5.55,8.4,5.55,[(.95,1.85),(4.9,6.2),(9.25,10.15)],W,NOC,PAR)
muro(d,-3,.75,8.4,.75,[(2.2,3.1)]);muro(d,-3,-.75,8.4,-.75,[(2.2,3.1)])
# salotto cinema
divano(d,-13.2,0,np.pi,4.6,BLU,CUO);divano(d,-15.8,-3.9,-np.pi/2,3.0,BLU,CUO);divano(d,-15.8,3.9,np.pi/2,3.0,BLU,CUO);tavolino(d,-15.6,0,.55,1.0,MAN);tappeto(d,-15.4,0,2.0,3.0,TAP);bancone(d,-10.6,-3.4,np.pi,2.4,MAR,3);parete(d,-8.68,-2.2,np.pi,1.6,2.2,BOT);camino(d,-8.68,.6,np.pi,2.2);poltrona(d,-10.9,3.5,np.pi/2+.6);poltrona(d,-9.6,4.6,np.pi*.75);pianta(d,-19.2,4.6,1.3);pianta(d,-19.2,-4.6,1.3);lampada(d,-17.8,-4.7);lampada(d,-17.8,4.7);murano(d,-15.4,0,1.05,12,.2);faretti(d,-20,-8.7,-5.3,5.3,2.3)
nucleo(d);pianerottolo(d);divano(d,-5.8,-4.95,-np.pi/2,2.2);pianta(d,-3.5,4.8,1.2);pianta(d,-3.5,-4.8,1.2);quadro(d,-3.08,-4.3,np.pi,3);quadro(d,-3.08,2.6,np.pi,1);poltrona(d,-6,4.6,np.pi/2);faretti(d,-8.6,-3,1.4,5.4,1.9);faretti(d,-8.6,-3,-5.4,-1.9,1.9)
# studio (dritta) e biblioteca (sinistra)
m=d.at(.4,3.5);d.sol(-.45,.45,-1.0,1.0,0,.78);m.bx((0,.75,0),(.45,.03,1.0),NOC);[m.bx((0,.37,s*.8),(.38,.36,.16),NOC) for s in(1,-1)];m.bx((-.05,.95,.3),(.012,.16,.27),NER);d.luci.q((.0-.03,.81,.05),(-.03,.81,.55),(-.03,1.09,.55),(-.03,1.09,.05),SC[0],(1,0,0));m.bx((-.05,.79,.3),(.1,.01,.1),ACC);lampada(d,.4,2.8,.4,.78);poltrona(d,1.4,3.5,np.pi,CUO);parete(d,2.33,3.4,np.pi,3.6,2.4,LIB);poltrona(d,-1.6,3.0,0);poltrona(d,-1.6,4.3,0);tappeto(d,0,3.5,1.8,1.5,TAP);quadro(d,-2.93,3.6,0,2,1.6,.9);murano(d,-.2,3.4,.5,8,.12)
parete(d,-2.93,-3.3,0,3.8,2.4,LIB);parete(d,2.33,-3.3,np.pi,3.8,2.4,LIB);divano(d,-.3,-4.95,-np.pi/2,2.4,CUO,CRE);tavolino(d,-.3,-3.5,.6,.35,NOC);poltrona(d,-1.2,-2.1,np.pi/2);poltrona(d,.6,-2.1,np.pi/2);murano(d,-.3,-3.4,.5,8,.12);tappeto(d,-.3,-3.5,1.6,1.3,TAC)
# cabina armadio (dritta)
armadio(d,5.4,5.5,np.pi/2,5.6,2.4,ROV,True);armadio(d,2.47,3.0,0,3.0,2.4,ROV,True);armadio(d,5.6,.82,-np.pi/2,3.4,2.4,ROV,True);m=d.at(5.7,3.1);d.sol(-.9,.9,-.4,.4,0,.9);m.bx((0,.44,0),(.86,.43,.36),NOC);m.bx((0,.89,0),(.9,.025,.4),MAR);cus(m,(.4,.97,.05),(.3,.1,.22),CUO,.4);m.tube((-.4,.915,0),(-.4,1.05,0),.05,.08,ACQ,8);d.at(8.33,1.5,np.pi).bx((.02,1.2,0),(.02,1.,.4),SPE);murano(d,5.7,3.1,.45,8,.1);faretti(d,2.6,8.2,1.4,5,1.8)
# bagno in marmo (sinistra)
d.at(0,0);[d.a.q(*p,MAR,n_) for p,n_ in(([(2.47,0,-5.5),(2.47,0,-.82),(2.47,d.h,-.82),(2.47,d.h,-5.5)],(1,0,0)),([(2.47,0,-.82),(8.33,0,-.82),(8.33,d.h,-.82),(2.47,d.h,-.82)],(0,0,-1)))] if False else None
vasca(d,5.6,-4.3,np.pi/2,2.0);lavabo(d,4.9,-.82,np.pi/2,2.4,2);wc(d,2.47,-1.7,0);doccia(d,2.47,-4.7,0,1.3,1.5);cus(d.at(7.4,-3.2),(0,.25,0),(.5,.45,.5),CRE,.8);pianta(d,7.9,-5.0,1.);murano(d,5.6,-3.4,.55,8,.1);tappeto(d,5.4,-2.4,1.1,.5,TAC);faretti(d,2.6,8.2,-5.2,-1,1.8)
# suite
letto(d,8.52,0,0,2.2,BIA,BLU,4.2) if False else None
xs_=12.0;m=d.at(xs_-.18,0);d.sol(-.1,.1,-2.6,2.6,0,1.5);m.bx((0,.75,0),(.08,.75,2.6),NOC);m.bx((0,1.52,0),(.1,.02,2.62),OTT);letto(d,xs_-.02,0,0,2.2,BIA,BLU,4.4);tappeto(d,13.6,0,2.3,2.4);divano(d,10.75,-3.7,-np.pi/2,2.0,CRE,CUO);tavolino(d,10.75,-2.5,.5,.3);poltrona(d,10.15,4.55,np.pi*.4);poltrona(d,11.3,3.9,np.pi*.75);tavolino(d,10.5,3.45,.3,.3);m=d.at(xs_-.32,0,np.pi);d.sol(0,.5,-1.2,1.2,0,.8);m.bx((.22,.72,0),(.24,.03,1.2),ROV);[m.bx((.22,.36,s*1.0),(.2,.35,.14),ROV) for s in(1,-1)];m.sweep([(.02,1.12+.3*np.cos(t),.3*np.sin(t)) for t in np.linspace(0,6.283,21)],.02,OTT,5,False);sedia(d,10.9,0,0);murano(d,13.9,0,.95,12,.15);lampada(d,11.9,-3.2);cus(d.at(14.45,0),(0,.24,0),(.5,.4,1.8),CUO,.3);pianta(d,15.3,-2.9,1.);pianta(d,15.3,2.9,1.);faretti(d,8.6,15.5,-4.4,4.4,2.2);faretti(d,-3,8.4,-.75,.75,1.4);quadro(d,8.48,3.0,0,0,1.3,.9);quadro(d,8.48,-2.9,0,2,1.3,.9)
# ===== ponte comando
d=Ponte('comando',10.45,2.68);W=H3;d4=d
pav(d,-13.2+SMI,-8.6,-4.6,4.6,W,'parquet');pav(d,-8.6,-3,-4.6,4.6,W,'marmo',BU);pav(d,-3,3,-.7,.7,W,'moquette');pav(d,-3,3,.7,4.6,W,'moquette');pav(d,-3,3,-4.6,-.7,W,'parquet');pav(d,3,13.24,-4.6,4.6,W,'parquet')
fianco(d,-13.2,13.4,W,.8,.3);muro(d,-8.6,-4.6,-8.6,4.6,[(.8,2.4),(6.8,8.4)],W);muro(d,-3,-4.6,-3,4.6,[(3.95,5.25)],W);muro(d,3,-4.6,3,4.6,[(3.95,5.25)],W);[muro(d,-3,s*.7,3,s*.7,[(.7,1.6)]) for s in(1,-1)]
bancone(d,-10.4,0,np.pi,2.8,MAN,3);parete(d,-8.68,0,np.pi,3.0,2.2,BOT);murano(d,-11.6,0,.7,8,.12);pianta(d,-12.6,3.8,1.);pianta(d,-12.6,-3.8,1.);poltrona(d,-9.6,-3.6,np.pi*.8);faretti(d,-13,-8.7,-4.4,4.4,2)
nucleo(d,True,False);pianerottolo(d);divano(d,-5.8,-4.05,-np.pi/2,2.2);pianta(d,-3.5,3.9,1.1);quadro(d,-3.08,2.4,np.pi,2);quadro(d,-3.08,-4.0,np.pi,0) if False else None;faretti(d,-8.6,-3,1.4,4.4,1.8)
# cabina del comandante e sala radio
letto(d,2.92,2.7,np.pi,1.5,cop=TOR,test=2.2);armadio(d,-2.93,3.2,0,2.0,2.3);tappeto(d,.9,2.7,1.,1.2);tv(d,-.6,.78,-np.pi/2,1.,1.6);m=d.at(-1.2,-4.5,-np.pi/2);d.sol(0,.6,-1.5,1.5,0,.8);m.bx((.3,.74,0),(.3,.03,1.5),NOC);[(m.bx((.12,1.1,z),(.03,.24,.36),NER),d.luci.q((.155,.88,z-.33),(.155,.88,z+.33),(.155,1.32,z+.33),(.155,1.32,z-.33),SC[k],(1,0,0))) for k,z in enumerate((-.9,0,.9))];sedia(d,-1.2,-3.4,np.pi/2,NER);parete(d,2.93,-2.8,np.pi,2.6,2.2,LIB)
# plancia
a=np.linspace(-1.05,1.05,8);cz=lambda k,r:(4.7+r*np.cos(k),r*np.sin(k)*.62)
for i in range(7):
    k0,k1=a[i],a[i+1];p=lambda r,k,y:(cz(k,r)[0],y,cz(k,r)[1]);m=d.at(0,0);km=(k0+k1)/2;nn=np.array((-np.cos(km),0,-np.sin(km)))
    m.q(p(5.4,k0,0),p(5.4,k1,0),p(5.3,k1,.86),p(5.3,k0,.86),NOC,nn);m.q(p(5.3,k0,.86),p(5.3,k1,.86),p(5.75,k1,1.0),p(5.75,k0,1.0),NER,(0,1,0));m.q(p(5.75,k0,1.0),p(5.75,k1,1.0),p(5.95,k1,1.42),p(5.95,k0,1.42),NER,nn+[0,.4,0]);m.q(p(5.95,k0,1.42),p(5.95,k1,1.42),p(6.3,k1,1.36),p(6.3,k0,1.36),NER,(0,1,0));m.q(p(6.3,k0,0),p(6.3,k1,0),p(6.3,k1,1.36),p(6.3,k0,1.36),NER,-nn)
    e=.12*(k1-k0);S_=SC[(0,1,2,0,1,2,0)[i]];L_=lambda r_,y_,w_:np.array(p(r_,k0,y_))*(1-w_)+np.array(p(r_,k1,y_))*w_;of=np.array(nn)*.012+[0,.006,0];d.luci.q(L_(5.769,1.04,.88 if 0 else .12)+of,L_(5.769,1.04,.88)+of,L_(5.936,1.39,.88)+of,L_(5.936,1.39,.12)+of,S_,nn+[0,.4,0]);[m.cush(p(5.5,k0+(j+1)*(k1-k0)/5,.96),(.04,.03,.04),(ROS,VER,OTT,ACC)[j],5,3,1) for j in range(4)]
for k in np.linspace(-1,1,9):x,z=cz(k,5.8);SOL['comando'].append([round(x-.45,2),round(x+.5,2),round(z-.36,2),round(z+.36,2),10.45,11.9])
m=d.at(9.75,0);m.sweep([(.1,1.02+.17*np.cos(t),.17*np.sin(t)) for t in np.linspace(0,6.283,21)],.016,CUO,6,False);[m.tube((.1,1.02,0),(.1,1.02+.16*np.cos(t),.16*np.sin(t)),.01,.01,ACC,4) for t in(0,2.1,4.2)];m.tube((.1,1.02,0),(.35,.98,0),.02,.02,ACC,5)
for z in(-1.25,1.25):
    m=d.at(8.6,z);d.sol(-.4,.4,-.4,.4,0,1.4);m.tube((0,0,0),(0,.5,0),.07,.07,ACC,8);m.disc((0,.02,0),.3,ACC,1,14);cus(m,(0,.58,0),(.62,.16,.6),CUO,.3);cus(m,(-.3,1.0,0),(.16,.8,.56),CUO,.35);[cus(m,(.02,.8,s*.33),(.5,.08,.1),CUO,.4) for s in(1,-1)]
divano(d,5.0,-3.7,-np.pi/2,2.6,BLU,CRE);tavolino(d,5.0,-2.4,.6,.35,NOC,.6);m=d.at(5.0,3.6);d.sol(-1.1,1.1,-.5,.5,0,.95);m.bx((0,.46,0),(1.05,.45,.45),NOC);m.bx((0,.92,0),(1.1,.025,.5),ROV);d.luci.q((-.9,.95,-.42),(.9,.95,-.42),(.9,.95,.42),(-.9,.95,.42),SC[0],(0,1,0));quadro(d,3.08,-2.6,0,1);quadro(d,3.08,2.6,0,3);faretti(d,3,11,-4,4,2.2);faretti(d,-3,3,-.7,.7,1.4);faretti(d,-3,3,.8,4.4,1.8);faretti(d,-3,3,-4.4,-.8,1.8)
# vano scala chiuso, da disegnare quando si vede un ponte solo
VANI={}
for d,giu,su in((d1,0,1),(d2,1,1),(d3,1,1),(d4,1,0)):
    m=P_();m.D=d;d.at(0,0);a,b,e,f=BU
    for on,y0,y1,yf,o in((su,d.h,d.h+2.9,d.h+2.9,-1),(giu,-2.95,0,-2.95,1)):
        if not on:continue
        for A_,B_,n_ in(((a,e),(b,e),(0,0,1)),((a,f),(b,f),(0,0,-1)),((a,e),(a,f),(1,0,0)),((b,e),(b,f),(-1,0,0))):m.q((A_[0],y0,A_[1]),(B_[0],y0,B_[1]),(B_[0],y1,B_[1]),(A_[0],y1,A_[1]),PAR,n_)
        m.q((a,yf,e),(b,yf,e),(b,yf,f),(a,yf,f),PIZ if o<0 else MAR,(0,o,0))
    VANI[d.nome]=m.out()
# ---------- luce nei vertici e file
Ms=[];col={};MT=dict(a=0,parquet=1,marmo=2,moquette=3,luci=4,vetro=5,soffitto=0)
for d in(d1,d2,d3,d4):
    d.o=np.zeros(3);d.r=0
    parts=[(k,getattr(d,k).out()) for k in('a','parquet','marmo','moquette','luci','vetro','soffitto') if getattr(d,k).k];oc=[(k,o) for k,o in parts if k not in('luci','vetro')];A=[1-(1-q_)*.62 for q_ in ao([o for _,o in oc],1.7,40)]
    for (k,o),a in zip(oc,A):
        n=o[1];f=.80+.14*n[:,1]+.07*n[:,0]*.6+.05*np.abs(n[:,2]);f=np.where(n[:,1]<-.5,.92,f);col['ponte_%s%s'%(d.nome,'' if k=='a' else '_'+k)]=np.clip(a*f*1.12,0,1)
    vn=VANI[d.nome];Ms.append(('ponte_%s_vano'%d.nome,vn,0));col['ponte_%s_vano'%d.nome]=np.clip(.62+.2*np.abs(vn[1][:,2])+.1*vn[1][:,1],0,1)
    for k,o in parts:Ms.append(('ponte_%s%s'%(d.nome,'' if k=='a' else '_'+k),o,MT[k]))
b=lambda t,r,**k:dict(pbrMetallicRoughness=dict(baseColorTexture=dict(index=t),metallicFactor=0,roughnessFactor=r),**k)
mats=[dict(name='arredi',**b(0,.6)),dict(name='parquet',**b(1,.6)),dict(name='marmo',**b(2,.3)),dict(name='moquette',**b(3,.95)),dict(name='luci',**b(0,.5)),dict(name='vetro',alphaMode='BLEND',doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=[.7,.86,.9,.2],metallicFactor=0,roughnessFactor=.05))]
nodi=[('entra_beach_club',(-37.6,.97,0)),('entra_salone',(-26.2,4.04,0)),('entra_armatore',(-19.2,7.25,0)),('entra_comando',(-12.6,10.45,0))]+[('ascensore_'+q.nome,(LF[0],q.y,-1.45)) for q in(d1,d2,d3,d4)]+[('timone',(9.0,10.45,0))]
scrivi('yacht-dentro.glb',Ms,mats,[(webp(at,84),0),(webp(par(),82),1),(webp(mpv(),82),1),(webp(moq(),78),1)],nodi,{},col,'yacht interni GTVenice')
json.dump(dict(nota='solidi [x0,x1,z0,z1,y0,y1] in coordinate dello yacht (metri); *_scala = chiocciola',ponti={d.nome:dict(pavimento=d.y,soffitto=round(d.y+d.h,2)) for d in(d1,d2,d3,d4)},ascensore=[LF[0],LF[1]],contorno={d.nome:[[round(float(x),2),round(float(w(np.array([x]))[0]-SMI),2)] for x in np.linspace(a,b,24)] for d,w,a,b in((d1,W1,-38.35,-2.6),(d2,H1,-26.84,13.84),(d3,H2,-19.84,17.04),(d4,H3,-13.04,13.24))},solidi=SOL),open('yacht-solidi.json','w'),separators=(',',':'))
