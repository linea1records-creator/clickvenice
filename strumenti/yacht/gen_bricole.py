import numpy as np, cv2, json, struct
from scipy.spatial import ConvexHull
rs=np.random.default_rng(7)
H=5.9; Y0=-1.5; S=1024
# ---------- atlante: legno 0..640 px (u ripete 2 volte attorno al palo), resto nella colonna di destra
def noise(w,h,fx,fy,oct=4,wrap=True):
    out=np.zeros((h,w),np.float32);a=1;t=0
    for o in range(oct):
        nx=max(2,int(fx*2**o));ny=max(2,int(fy*2**o)); g=rs.random((ny+3,nx),dtype=np.float32)
        g=np.concatenate([g[:,-2:],g,g[:,:3]],1)
        X,Y=np.meshgrid(np.linspace(0,nx,w,endpoint=False,dtype=np.float32)+2,np.linspace(0,ny,h,dtype=np.float32)+1)
        out+=a*cv2.remap(g,X,Y,cv2.INTER_CUBIC);t+=a;a*=.5
    return out/t
W=640
def lerp(a,b,t): return a+(b-a)*t[...,None]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
c=lambda *v:np.array(v,np.float32)
yy=np.linspace(H,Y0,S,dtype=np.float32)[:,None]*np.ones((1,W),np.float32)
big=noise(W,S,5,7,4); streak=noise(W,S,46,5,4); fine=noise(W,S,150,14,3); blot=noise(W,S,9,14,4)
edge=noise(W,S,14,3,4)-.5
y=yy+edge*1.1
grey=lerp(c(150,138,122),c(206,199,186),ss(.35,.65,streak)); brown=lerp(c(74,57,44),c(128,104,82),ss(.3,.7,streak))
col=lerp(grey,brown,ss(H-1.75,H-.55,y+ (big-.5)*2.2))
col=lerp(col,brown*.95,ss(.55,.75,blot)*.55)
# sbiancato (sale) sopra la marea, poi bruno-ruggine, alghe verdi e nero bagnato
col=lerp(col,c(214,210,200)*np.ones_like(col),(ss(1.45,1.9,y)*(1-ss(2.5,3.9,y)))*.45)
rust=lerp(c(58,42,24),c(112,78,38),ss(.3,.7,blot)); col=lerp(col,rust,1-ss(1.45,1.62,y))
alg=lerp(c(52,58,14),c(104,112,30),ss(.3,.75,noise(W,S,30,30,3))); col=lerp(col,alg,(1-ss(.45,1.0,y))*ss(.3,.55,big+.12))
col=lerp(col,c(26,27,16)*np.ones_like(col),(1-ss(.05,.42,y))*.8)
# fenditure verticali
cr=np.zeros((S,W),np.float32)
for i in range(120):
    x=rs.integers(0,W);y0=rs.integers(-60,S-60);L=int(rs.uniform(60,420));w=rs.uniform(.8,3.2);xx=float(x)
    for k in range(0,L,4):
        xx+=rs.normal(0,.45);ww=w*np.sin(np.pi*(k+2)/L)
        for sh in(-W,0,W): cv2.line(cr,(int(xx+sh),y0+k),(int(xx+sh),y0+k+4),1.0,max(1,int(round(ww))),cv2.LINE_AA)
cr=cv2.GaussianBlur(cr,(0,0),.7)
hl=np.roll(cr,2,1); col=col*(1-.68*np.clip(cr,0,1))[...,None]+(hl*(1-cr)*14)[...,None]
col*=(.76+.48*fine)[...,None]
# scoli di ruggine sotto le fasce di ferro
B1,B2=.755*H,.595*H
for b in(B1,B2):
    d=b-yy; col=lerp(col,c(112,70,38)*np.ones_like(col),(d>0)*np.exp(-np.clip(d,0,9)/.32)*ss(.45,.72,noise(W,S,28,2,3))*.65)
at=np.full((S,S,3),120,np.float32); at[:,:W]=np.clip(col,0,255)
def put(x,y,w,h,im): at[y:y+h,x:x+w]=im
# testa del palo (anelli)
gx,gy=np.meshgrid(np.linspace(-1,1,256),np.linspace(-1,1,256)); r=np.hypot(gx,gy)+ (noise(256,256,4,4)-.5)*.16; an=np.arctan2(gy,gx)
rg=.5+.5*np.sin(r*62); e=np.clip(rg*.35+noise(256,256,30,30)*.75,0,1).astype(np.float32); ec=lerp(c(66,54,44),c(140,124,104),e)
for a in rs.uniform(-3.1,3.1,9): ec*=(1-.6*np.exp(-((np.angle(np.exp(1j*(an-a))))*r*42)**2)*(r<.95))[...,None]
put(704,0,256,256,ec)
# ferro zincato
m=noise(320,192,8,5,5);st=noise(320,192,60,3,3); me=lerp(c(120,128,130),c(178,184,184),ss(.3,.7,m*.6+st*.4)); me=lerp(me,c(122,78,46),ss(.62,.76,noise(320,192,12,8,4))*.7); put(704,272,320,192,me)
# palo lampione verde-azzurro
g=noise(320,128,10,6,4); put(704,480,320,128,lerp(c(66,98,102),c(102,136,138),g))
# cartello bianco
p=lerp(c(206,206,200),c(240,240,236),noise(160,112,5,5));p[:4]=p[-4:]=c(150,150,146);p[:,:4]=p[:,-4:]=c(150,150,146);put(704,624,160,112,p)
# cassetta grigio-rosata
b=lerp(c(150,132,128),c(182,164,158),noise(144,112,5,5)); b[8:12]=c(100,92,90);b[-12:-8]=c(100,92,90);b[:,8:12]=c(100,92,90);b[:,-12:-8]=c(100,92,90);put(880,624,144,112,b)
# vetro
put(704,752,320,160,lerp(c(196,204,196),c(240,240,226),np.linspace(0,1,160,dtype=np.float32)[:,None]*np.ones((1,320),np.float32)))
put(704,928,320,96,lerp(c(46,60,62),c(70,86,88),noise(320,96,8,4)))
at=np.clip(at,0,255).astype(np.uint8); cv2.imwrite('atlas.png',at[...,::-1]); ok,wb=cv2.imencode('.webp',at[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,84]); wb=wb.tobytes()
def R(x,y,w,h,i=5): return ((x+i)/S,(y+i)/S,(x+w-i)/S,(y+h-i)/S)
END=R(704,0,256,256);IRON=R(704,272,320,192);POST=R(704,480,320,128);SIGN=R(704,624,160,112,0);BOX=R(880,624,144,112,0);GLASS=R(704,752,320,160);DARK=R(704,928,320,96)
class M:
    def __init__(s): s.p=[];s.n=[];s.t=[];s.i=[];s.k=0
    def grid(s,P,UV,flip=False):   # griglia liscia righe x colonne
        P=np.asarray(P,float);a,b=P.shape[:2]
        du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0)
        if np.allclose(P[:,0],P[:,-1]): x=(P[:,1]-P[:,-2])/2;du[:,0]=du[:,-1]=x
        n=np.cross(dv,du);n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-12
        if flip:n=-n
        s.raw(P.reshape(-1,3),n.reshape(-1,3),np.asarray(UV).reshape(-1,2),[q for i in range(a-1) for j in range(b-1) for q in ((i*b+j,i*b+j+1,(i+1)*b+j,i*b+j+1,(i+1)*b+j+1,(i+1)*b+j) )],True)
    def raw(s,p,n,t,i,fix=False):
        p=np.asarray(p,float);n=np.asarray(n,float);i=np.asarray(i).reshape(-1,3)
        if fix:
            f=np.cross(p[i[:,1]]-p[i[:,0]],p[i[:,2]]-p[i[:,0]]); w=(f*n[i].mean(1)).sum(1)<0; i[w]=i[w][:,[0,2,1]]
        s.p.append(p);s.n.append(n);s.t.append(np.asarray(t,float));s.i.append(i+s.k);s.k+=len(p)
    def quad(s,a,b,c_,d,uv):
        n=np.cross(np.subtract(b,a),np.subtract(d,a));n=n/np.linalg.norm(n);u0,v0,u1,v1=uv
        s.raw([a,b,c_,d],[n]*4,[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],[0,1,2,0,2,3],True)
    def box(s,o,X,Y,Z,uv):
        o=np.array(o,float);X,Y,Z=[np.array(q,float) for q in(X,Y,Z)]
        for A,B,C in((X,Y,Z),(-X,Y,-Z),(Z,Y,-X),(-Z,Y,X),(X,Z,-Y),(X,-Z,Y)): s.quad(o-A-B+C,o+A-B+C,o+A+B+C,o-A+B+C,uv)
    def tube(s,a,b,ra,rb,uv,n=8,rows=2):
        a=np.array(a,float);b=np.array(b,float);d=(b-a)/np.linalg.norm(b-a);q=np.cross(d,[1,0,0] if abs(d[0])<.8 else [0,0,1]);q/=np.linalg.norm(q);w=np.cross(d,q)
        P=[];U=[]
        for k in range(rows):
            f=k/(rows-1);P.append([a+(b-a)*f+(ra+(rb-ra)*f)*(np.cos(t)*q+np.sin(t)*w) for t in np.linspace(0,2*np.pi,n+1)]);U.append([(uv[0]+(uv[2]-uv[0])*j/n,uv[3]+(uv[1]-uv[3])*f) for j in range(n+1)])
        P=np.array(P); du=np.array([[-np.sin(t)*q+np.cos(t)*w for t in np.linspace(0,2*np.pi,n+1)]]*rows)
        nn=np.array([[np.cos(t)*q+np.sin(t)*w-d*(rb-ra)/np.linalg.norm(b-a) for t in np.linspace(0,2*np.pi,n+1)]]*rows);nn/=np.linalg.norm(nn,axis=2,keepdims=True);c1=n+1
        s.raw(P.reshape(-1,3),nn.reshape(-1,3),np.array(U).reshape(-1,2),[q for i in range(rows-1) for j in range(n) for q in(i*c1+j,i*c1+j+1,(i+1)*c1+j,i*c1+j+1,(i+1)*c1+j+1,(i+1)*c1+j)],True)
    def disc(s,o,r,uv,up=1,n=8):
        t=np.linspace(0,2*np.pi,n,endpoint=False);P=[o]+[(o[0]+r*np.cos(a),o[1],o[2]+r*np.sin(a)) for a in t];cx,cy=(uv[0]+uv[2])/2,(uv[1]+uv[3])/2;h=(uv[2]-uv[0])/2;g=(uv[3]-uv[1])/2
        s.raw(P,[(0,up,0)]*(n+1),[(cx,cy)]+[(cx+h*np.cos(a),cy+g*np.sin(a)) for a in t],[q for j in range(n) for q in(0,1+j,1+(j+1)%n)],True)
    def out(s): return np.concatenate(s.p).astype('<f4'),np.concatenate(s.n).astype('<f4'),np.concatenate(s.t).astype('<f4'),np.concatenate(s.i).astype('<u2').ravel()
# pali: (angolo in pianta, quanto più basso, raggio, uv di partenza)
VAR={'A':dict(p=[(90,0,.36,0),(212,.05,.36,.31),(328,.18,.33,.62)],rt=.36,rb=.86),
     'B':dict(p=[(75,0,.32,.15),(200,.14,.33,.5),(318,.3,.31,.8)],rt=.34,rb=.66)}
def axis(pl,v,y):
    a=np.radians(pl[0]);r=v['rb']+(v['rt']-v['rb'])*(y/H);return np.array([r*np.cos(a),y,r*np.sin(a)])
def rad(pl,y): # si assottiglia salendo ed è un po' mangiato alla marea
    return pl[2]*(1.06-.16*np.clip(y/H,-.3,1)-.07*np.exp(-((y-.55)/.35)**2))
def pole(m,pl,v,ns,rows,sd,far=False,y0=Y0,infl=0,uvf=None):
    q=np.random.default_rng(sd);top=H-pl[1];ph=q.uniform(0,6.28,5);t=np.linspace(0,2*np.pi,ns+1)
    ys=np.r_[np.linspace(y0,top-.2,rows)];P=[];U=[]
    out=np.radians(pl[0])
    def ring(y,sc,tilt):
        o=axis(pl,v,y);w=1+(0 if far else 1)*(.035*np.sin(2*t+ph[0]+y*.5)+.028*np.sin(3*t+ph[1]-y*.9)+.02*np.sin(7*t+ph[2])+.015*np.sin(5*t+ph[3]+y*2))
        r=rad(pl,y)*w*sc+infl;h=tilt*np.cos(t-out)
        return np.c_[o[0]+r*np.cos(t),y-h,o[2]+r*np.sin(t)]
    for yv in ys: P.append(ring(yv,1,0));U.append([(((pl[3]+j/ns)*W*.5+0)/S,(H-yv)/(H-Y0)) for j in range(ns+1)])
    k=.1 # testa smussata, tagliata verso l'esterno
    P.append(ring(top-k,1,k*.6));P.append(ring(top-.02,.8,k*.8))
    for yv in(top-k,top-.02):U.append([(((pl[3]+j/ns)*W*.5)/S,max(.002,(H-yv)/(H-Y0))) for j in range(ns+1)])
    U=np.array(U)
    if uvf is not None:U=np.array([[ (uvf[0]+(uvf[2]-uvf[0])*j/ns,uvf[1]+(uvf[3]-uvf[1])*i/len(P)) for j in range(ns+1)] for i in range(len(P))])
    m.grid(np.array(P),U)
    L=P[-1][:-1];c0=L.mean(0)+[0,.02,0];cx,cy=(END[0]+END[2])/2,(END[1]+END[3])/2;h=(END[2]-END[0])/2
    nrm=np.array([np.cos(out)*.35,1,np.sin(out)*.35]);nrm/=np.linalg.norm(nrm)
    m.raw(np.vstack([c0,L]),[nrm]*(ns+1),[(cx,cy)]+[(cx+h*np.cos(a),cy+h*np.sin(a)) for a in t[:-1]],[z for j in range(ns) for z in(0,1+j,1+(j+1)%ns)],True)
def hull(v,y,off,n=20):
    pts=np.concatenate([[(axis(p,v,y)[0]+(rad(p,y)+off)*np.cos(a),axis(p,v,y)[2]+(rad(p,y)+off)*np.sin(a)) for a in np.linspace(0,2*np.pi,n,endpoint=False)] for p in v['p']])
    return pts[ConvexHull(pts).vertices]
def band(m,v,y,h=.075,th=.03,n=20):
    lo,hi=hull(v,y-h,.035,n),hull(v,y+h,.035,n);k=len(lo)
    # stesso numero di punti: riproietto il giro alto dal basso
    ang=np.arctan2(lo[:,1],lo[:,0]);
    def at(pts,a):
        d=np.array([np.cos(a),np.sin(a)]);best=0
        for i in range(len(pts)):
            p,q=pts[i],pts[(i+1)%len(pts)];e=q-p;D=d[0]*-e[1]+d[1]*e[0]
            if abs(D)<1e-9:continue
            tt=(p[0]*-e[1]+p[1]*e[0])/D;u=(d[0]*p[1]-d[1]*p[0])/D
            if -1e-6<=u<=1+1e-6 and tt>best:best=tt
        return d*best
    hi=np.array([at(hi,a) for a in ang]);lo=np.vstack([lo,lo[:1]]);hi=np.vstack([hi,hi[:1]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(lo,axis=0),axis=1))];s=s/s[-1]
    P=lambda q,yy,f=1.:np.c_[q[:,0]*f,np.full(len(q),yy),q[:,1]*f]
    uu=lambda vv:np.c_[IRON[0]+(IRON[2]-IRON[0])*s,np.full(len(s),IRON[1]+(IRON[3]-IRON[1])*vv)]
    m.grid([P(lo,y-h),P(hi,y+h)],[uu(1),uu(0)])
    fi=1-.07
    a=len(lo)
    for q,yy,nn in((hi,y+h,1),(lo,y-h,-1)):
        m.raw(np.vstack([P(q,yy),P(q,yy,fi)]),[(0,nn,0)]*(2*a),np.vstack([uu(.1),uu(.3)]),[z for j in range(a-1) for z in(j,j+1,a+j,j+1,a+j+1,a+j)],True)
def onpole(v,k,y,da=0):
    p=v['p'][k];a=np.radians(p[0]+da);o=axis(p,v,y);n=np.array([np.cos(a),0,np.sin(a)]);dn=(axis(p,v,y+.5)-axis(p,v,y-.5));dn/=np.linalg.norm(dn);n=n-dn*n.dot(dn);n/=np.linalg.norm(n);return o+n*rad(p,y),n,dn,np.cross(dn,n)
def wood(v,sd,far=False):
    m=M()
    for i,p in enumerate(v['p']): pole(m,p,v,6 if far else 14,3 if far else 9,sd+i,far)
    if far:
        for y in(B1,B2):
            lo=hull(v,y,.05,6);lo=np.vstack([lo,lo[:1]]);s=np.linspace(0,1,len(lo));m.grid([np.c_[lo[:,0],np.full(len(lo),y-.075),lo[:,1]],np.c_[lo[:,0],np.full(len(lo),y+.075),lo[:,1]]],[np.c_[IRON[0]+(IRON[2]-IRON[0])*s,s*0+IRON[3]],np.c_[IRON[0]+(IRON[2]-IRON[0])*s,s*0+IRON[1]]])
        return m
    for y in(B1,B2):
        band(m,v,y)
        for k in range(3):
            o,n,u,w=onpole(v,k,y);m.tube(o+n*.03,o+n*.1,.045,.04,DARK,6);
            q=o+n*.1; m.quad(q-w*.035-u*.035,q+w*.035-u*.035,q+w*.035+u*.035,q-w*.035+u*.035,DARK)
    o,n,u,w=onpole(v,0,H*.89);m.box(o+n*.035,w*.2,u*.14,n*.02,SIGN)
    o,n,u,w=onpole(v,1,H*.68,20);m.box(o+n*.03,w*.13,u*.2,n*.015,SIGN)
    return m
def lamp(far=False):   # y=0 = appoggio, sulla testa dei pali
    m=M();h=4.7;n=5 if far else 10
    if not far:
        for a in(90,210,330):
            c_,s_=np.cos(np.radians(a)),np.sin(np.radians(a));m.tube((c_*.36,-.42,s_*.36),(c_*.34,0,s_*.34),.035,.035,DARK,6);m.tube((c_*.34,0,s_*.34),(c_*.05,.62,s_*.05),.035,.035,DARK,6);
        m.tube((0,.5,0),(0,.62,0),.11,.11,DARK,n);m.disc((0,.62,0),.11,DARK,1,n)
        m.tube((0,3.05,0),(0,3.1,0),.07,.07,DARK,n)
    m.box((.24,.86,0),(.2,0,0),(0,.24,0),(0,0,.16),BOX)
    m.tube((0,-.4 if far else .45,0),(0,h-.55,0),.065,.05,POST,n)
    m.tube((0,h-.62,0),(0,h-.42,0),.075,.15,POST,n)
    m.tube((0,h-.42,0),(0,h-.36,0),.15,.17,POST,n)
    m.tube((0,h+.24,0),(0,h+.3,0),.42,.43,POST,n if far else 16);m.tube((0,h+.3,0),(0,h+.4,0),.43,.1,POST,n if far else 16)
    m.disc((0,h+.24,0),.42,DARK,-1,n if far else 16);m.disc((0,h+.4,0),.1,POST,1,n)
    if not far:
        for k in range(4):
            a=k*np.pi/2+.4;c_,s_=np.cos(a),np.sin(a);m.tube((c_*.17,h-.36,s_*.17),(c_*.37,h+.25,s_*.37),.014,.014,POST,4)
        for k in range(6):
            a=k*np.pi/3;c_,s_=np.cos(a),np.sin(a);m.tube((c_*.12,h+.36,s_*.12),(c_*.24,h+.86,s_*.24),.01,.006,DARK,3)
    return m
def glass():
    m=M();h=4.7;m.tube((0,h-.36,0),(0,h+.24,0),.155,.355,GLASS,14);return m
def head(v,sd):   # testa colorata per i segnali: bianca, il colore arriva da instanceColor
    m=M()
    for i,p in enumerate(v['p']): pole(m,p,v,10,2,sd+i,True,H-p[1]-.6,.02,(0,0,1,1))
    return m
Ms=[('bricola_A',wood(VAR['A'],1),0),('bricola_B',wood(VAR['B'],11),0),('bricola_A_lontana',wood(VAR['A'],1,True),0),('bricola_B_lontana',wood(VAR['B'],11,True),0),('lampione',lamp(),0),('lampione_lontano',lamp(True),0),('lampione_vetro',glass(),1),('testa_colorata_A',head(VAR['A'],1),2),('testa_colorata_B',head(VAR['B'],11),2)]
bin_=b'';bv=[];ac=[];me=[];no=[]
def add(b,tgt=None):
    global bin_
    while len(bin_)%4:bin_+=b'\0'
    d=dict(buffer=0,byteOffset=len(bin_),byteLength=len(b))
    if tgt:d['target']=tgt
    bv.append(d);bin_+=b;return len(bv)-1
for nm,m,mt in Ms:
    p,n,t,i=m.out();assert np.isfinite(n).all() and len(p)<65535
    A=len(ac);v=[add(x.tobytes(),34962) for x in(p,n,t)]
    ac+=[dict(bufferView=v[0],componentType=5126,count=len(p),type='VEC3',min=p.min(0).tolist(),max=p.max(0).tolist()),dict(bufferView=v[1],componentType=5126,count=len(n),type='VEC3'),dict(bufferView=v[2],componentType=5126,count=len(t),type='VEC2'),dict(bufferView=add(i.tobytes(),34963),componentType=5123,count=len(i),type='SCALAR')]
    me.append(dict(name=nm,primitives=[dict(attributes=dict(POSITION=A,NORMAL=A+1,TEXCOORD_0=A+2),indices=A+3,material=mt)]));no.append(dict(name=nm,mesh=len(me)-1));print(nm,len(i)//3,'tri',p.min(0).round(2),p.max(0).round(2))
iv=add(wb)
T=dict(index=0)
j=dict(asset=dict(version='2.0',generator='bricole GTVenice'),scene=0,scenes=[dict(nodes=list(range(len(no))))],nodes=no,meshes=me,accessors=ac,bufferViews=bv,
 materials=[dict(name='bricola',pbrMetallicRoughness=dict(baseColorTexture=T,metallicFactor=0,roughnessFactor=.9)),dict(name='vetro',pbrMetallicRoughness=dict(baseColorTexture=T,metallicFactor=0,roughnessFactor=.3)),dict(name='testa',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.8))],
 textures=[dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=0)))],images=[dict(bufferView=iv,mimeType='image/webp',name='bricole')],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],extensionsUsed=['EXT_texture_webp'],extensionsRequired=['EXT_texture_webp'])
while len(bin_)%4:bin_+=b'\0'
j['buffers']=[dict(byteLength=len(bin_))];J=json.dumps(j,separators=(',',':')).encode();J+=b' '*(-len(J)%4)
open('bricole.glb','wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(bin_))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(bin_),0x4E4942)+bin_);print(28+len(J)+len(bin_))
