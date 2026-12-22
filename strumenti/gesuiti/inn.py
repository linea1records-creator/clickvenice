import sys,math,numpy as np,os,json
from gk import *
import tex,trimesh
TILE=dict(bianco=3.,damasco=1.5,pavimento=3.4,oro=5.2,orol=2.,verde=1.2,legno=1.4,scuro=1.,luce=1.)
import gk;gk.LR,gk.LC=5,3
K=Kit(TILE);BI='bianco';DA='damasco'
W=6.9;YB=1.15;YK=8.9;YA=10.0;YE=11.95;YS=13.2;ZN0,ZN1=-29.9,-1.4;ZX=-43.7;ZXC=(ZN0+ZX)/2;XT=12.4;XC=5.0;ZC=-54.3;ZJ=-44.6;OP=4.25
ARCH=[6.0,14.7,23.4];AH=2.35;AI=6.35
def frame(p,q):
    d=A(q)-A(p);L=np.linalg.norm(d);d/=L;M=np.eye(4);M[0,0],M[2,0]=d;M[0,2],M[2,2]=-d[1],d[0];M[0,3],M[2,3]=p;return M,L
def arcp(cx,y0,ys,r,n=16,r2=None):r2=r2 or r;return [(cx-r,y0),(cx+r,y0)]+[(cx+r*math.cos(a),ys+r2*math.sin(a)) for a in np.linspace(0,math.pi,n+1)]
BASE=[(.07,0),(.07,.24),(.02,.30),(0,.34),(0,.92),(.03,.95),(.09,1.02),(.09,1.08),(0,1.15),(-.4,1.16)]
def lesena(s0,s1,d=.28,top=YA):
    c=(s0+s1)/2;h=(s1-s0)/2
    K.box(BI,s0,s1,YB,YK-.15,-.02,d,skip='bud',size=2.4);K.sweep(BI,[(s0,0),(s0,d),(s1,d),(s1,0)],[(.07,YB),(.09,YB+.07),(.07,YB+.14),(.03,YB+.17),(.05,YB+.23),(.0,YB+.28)],ends=False)
    K.sweep('orol',[(s0,0),(s0,d),(s1,d),(s1,0)],[(0,YK-.16),(.03,YK-.12),(.03,YK+.0),(0,YK+.04)],ends=False);leafcap(K,BI,(c,0),0,YA-YK,YK,flat=(h,d))
FH=1.7
def dam(s0,s1,y0=YB,y1=YA,d=.03,fr=True):
    w=s1-s0;n=max(1,round(w/1.0))/1. if w>1.25 else 1;T=w/max(1,round(w/1.05));yt=y1-(FH if fr else 0)
    nx=max(1,math.ceil(w/.9));ny=math.ceil((yt-y0)/.9)
    S_=np.linspace(s0,s1,nx+1);Y=np.linspace(y0,yt,ny+1);K.grid(DA,[[(s,y,d) for s in S_] for y in Y],[[((s-s0)/T,-(y-yt)/(2*T)) for s in S_] for y in Y])
    if fr:
        Y=np.linspace(yt,y1,3);r=max(1,round(w/1.05));K.grid('frangia',[[(s,y,d) for s in S_] for y in Y],[[((s-s0)/w*r*.5,(y1-y)/FH) for s in S_] for y in Y])
def colonna(x,z,y0,y1,r,m=BI,cap=1.05,tv=2.,n=16,leaf=True):
    K.box(BI,x-r*1.3,x+r*1.3,y0,y0+.1,z-r*1.3,z+r*1.3,skip='d');K.lathe(BI,x,z,[(r*1.28,y0+.1),(r*1.32,y0+.17),(r*1.12,y0+.24),(r*1.16,y0+.32),(r,y0+.38)],n)
    H=np.linspace(y0+.38,y1-cap,8);K.lathe(m,x,z,[(r*(1-.12*((h-y0)/(y1-y0))**2),h) for h in H],n,uvs=(2,2.2) if m==DA else None)
    if leaf:leafcap(K,BI,(x,z),r*.88,cap,y1-cap)
    else:K.lathe(BI,x,z,[(r*.86,y1-cap),(r*1.0,y1-cap*.8),(r*.95,y1-cap*.75),(r*1.0,y1-cap*.5),(r*1.35,y1-cap*.12),(r*1.4,y1)],n)
    K.lathe(BI,x,z,[(r*.85,y1-cap),(r*.95,y1-cap*.4),(r*1.3,y1)],8)
def zocc(s0,s1,br):  # base con risalti
    P=[(s0,0)]
    for a,b,o in br:P+=[(a,P[-1][1] if 0 else .05),(a,o),(b,o),(b,.05)]
    P=[(s0,.05)]+P[1:]+[(s1,.05)];Q=[P[0]]
    for p in P[1:]:
        if abs(p[0]-Q[-1][0])+abs(p[1]-Q[-1][1])>1e-3:Q.append(p)
    K.sweep(BI,Q,BASE)
ENT=[]   # percorso continuo della trabeazione (mondo)
def ent(p,q,br):
    M,L=frame(p,q);n=M[:3,2][[0,2]];d=M[:3,0][[0,2]];o0=.10
    ENT.append(('c',A(p),A(q),d,n,br))
def parete(p,q,br,f):
    ent(p,q,br);M,L=frame(p,q);K.at(M,lambda:f(L))
def balaustra(s0,s1,d,y0=.0,h=.95):
    K.box(BI,s0,s1,y0,y0+.16,d-.16,d+.16,skip='d');K.box(BI,s0,s1,y0+h-.13,y0+h,d-.17,d+.17);n=max(2,round((s1-s0)/.24))
    for i in range(n):
        x=s0+(i+.5)*(s1-s0)/n;K.lathe(BI,x,d,[(.05,y0+.16),(.05,y0+.22),(.085,y0+.36),(.075,y0+.44),(.035,y0+.62),(.05,y0+.74),(.06,y0+h-.13)],6)
    for x in(s0,s1):K.box(BI,x-.15,x+.15,y0,y0+h+.04,d-.19,d+.19,skip='d')
def quadro(x0,x1,y0,y1,d,i,arc=False,fr='orol'):
    u=lambda a:(i%4+.02+.96*(a-x0)/(x1-x0))/4
    if arc:
        r=(x1-x0)/2;K.poly('quadri',arcp((x0+x1)/2,y0,y1-r,r,10),fr=lambda a,b:(a,b,d+.02),uv=lambda a,b:(u(a),1-(b-y0)/(y1-y0)))
        o=arcp((x0+x1)/2,y0-.12,y1-r,r+.14,10);p=arcp((x0+x1)/2,y0,y1-r,r,10);K.grid(fr,[[(a,b,d) for a,b in o+o[:1]],[(a,b,d+.10) for a,b in o+o[:1]],[(a,b,d+.10) for a,b in p+p[:1]],[(a,b,d+.02) for a,b in p+p[:1]]],crease=30)
    else:
        K.quad('quadri',(x0,y0,d+.02),(x1,y0,d+.02),(x1,y1,d+.02),(x0,y1,d+.02),uv=((u(x0),1),(u(x1),1),(u(x1),0),(u(x0),0)))
        for a,b,c,e in((x0-.1,x1+.1,y0-.1,y0),(x0-.1,x1+.1,y1,y1+.1),(x0-.1,x0,y0,y1),(x1,x1+.1,y0,y1)):K.box(fr,a,b,c,e,d,d+.08,skip='b')
FG={}
def st(key,x,y,z,h,ry=0,m=BI,**k):
    if key not in FG:FG[key]=fig(**k)
    v,f,n=FG[key];K.at(T3(x,y,z,ry,h),lambda:K.add(m,v,f,v[:,:2]*h/3,n))
up=dict(armL=((-.22,.70,.08),(-.16,.90,.16)),armR=((.22,.66,.08),(.12,.62,.2)));up2=dict(armL=((-.2,.66,.08),(-.07,.70,.18)),armR=((.2,.66,.08),(.06,.72,.18)))
putto=lambda i:dict(seed=70+i,wings=1,seat=1,beard=0,tris=440,turn=(-.4,.4)[i%2],**(up if i%2 else up2));santo=lambda i:dict(seed=80+i,beard=i%2,tris=1100,turn=(.3,-.3)[i%2],**(up2 if i%2 else dict(armL=((-.24,.66,.06),(-.33,.80,.12)),armR=((.19,.60,.04),(.06,.55,.15)))))
def altare(c,d,w,h,i,colm='verde',statua=False):   # edicola d'altare: c centro, d parete, w mezza larghezza
    for k in range(2):K.box(BI,c-w-.5+.3*k,c+w+.5-.3*k,.16*k,.16*(k+1),d,d+1.75-.35*k,skip='bd')
    y=.32;K.box(BI,c-w*.72,c+w*.72,y,y+.95,d,d+.75,skip='bd');K.box('verde',c-w*.55,c+w*.55,y+.18,y+.78,d+.75,d+.77,skip='b');K.box(BI,c-w*.8,c+w*.8,y+.95,y+1.07,d,d+.88,skip='b');K.box(BI,c-w,c+w,0,y+1.35,d,d+.42,skip='bd');K.box('verde',c-w*.95,c-w*.62,y+.4,y+1.2,d+.42,d+.44,skip='b');K.box('verde',c+w*.62,c+w*.95,y+.4,y+1.2,d+.42,d+.44,skip='b')
    b=y+1.35;yc=b+h*.62;r=w*.105
    K.box(BI,c-w*1.02,c+w*1.02,b,yc+.02,d,d+.12,skip='b')
    for S in(-1,1):
        colonna(c+S*w*.80,d+.48,b,yc,r,colm,.55,n=12,leaf=False)
    P=[(c-w*1.05,d),(c-w*1.05,d+.72),(c-w*.55,d+.72),(c-w*.55,d+.36),(c+w*.55,d+.36),(c+w*.55,d+.72),(c+w*1.05,d+.72),(c+w*1.05,d)];K.sweep(BI,P,[(-.5,yc),(0,yc),(0,yc+.2),(.05,yc+.24),(0,yc+.28),(0,yc+.5),(.08,yc+.55),(.2,yc+.62),(.22,yc+.72),(-.3,yc+.74)],ends=False)
    if statua:
        r2=w*.5;K.poly('verde',arcp(c,b+.1,yc-r2-.1,r2,10),fr=lambda a,q:(a,q,d+.14));st('s%d'%(i%2),c,b+.35,d+.45,(yc-b)*.80,0,**santo(i));K.box(BI,c-.45,c+.45,b,b+.36,d+.1,d+.85,skip='b')
    else:quadro(c-w*.52,c+w*.52,b+.12,yc-.12,d+.12,i,True)
    yt=yc+.72   # timpano curvo spezzato + cartella
    for S in(-1,1):
        a0,a1=(.30,1.0) if S>0 else(-1.0,-.30);R=w*1.28;cy=yt-R*math.cos(1.0)
        G=[[(c+(R+o)*math.sin(a),cy+(R+o)*math.cos(a),d+z) for a in np.linspace(a0,a1,8)] for o,z in((-.22,0),(-.22,.5),(-.06,.62),(.04,.68),(.04,0))];K.grid(BI,G);
        for a,fl in((a0,True),(a1,False)):K.poly(BI,[(-.22,0),(-.22,.5),(-.06,.62),(.04,.68),(.04,0)],fr=lambda o,z:(c+(R+o)*math.sin(a),cy+(R+o)*math.cos(a),d+z),flip=fl)
        st('p%d'%(0 if S>0 else 1),c+S*w*.62,yt+w*.12,d+.42,w*.62,-S*.4,**putto(0 if S>0 else 1))
    K.box(BI,c-w*.3,c+w*.3,yt,yt+w*.75,d,d+.35,skip='b');K.box('orol',c-w*.2,c+w*.2,yt+w*.12,yt+w*.58,d+.35,d+.39,skip='b');K.lathe(BI,c,d+.2,[(w*.34,yt+w*.75),(w*.36,yt+w*.8),(w*.1,yt+w*.95),(0,yt+w*1.0)],8)
def confess(c,d):
    L='legno';K.box(L,c-1.15,c+1.15,0,.16,d,d+1.0,skip='bd')
    hs=[arcp(x,.35,1.75,r,8) for x,r in((-.76,.27),(0,.33),(.76,.27))];K.poly(L,[(-1.1,.16),(1.1,.16),(1.1,2.45),(-1.1,2.45)],hs,fr=lambda u,v:(c+u,v,d+.9))
    for h in hs:K.grid(L,[[(c+x,y,d+z) for x,y in h+h[:1]] for z in(.9,.78)],crease=50)
    K.box('scuro',c-1.08,c+1.08,.2,2.4,d+.5,d+.55,skip='bud');K.box(L,c-1.1,c+1.1,.16,2.45,d,d+.9,skip='bdf')
    for x in(-1.08,-.42,.42,1.08):K.box(L,c+x-.06,c+x+.06,.16,2.45,d+.88,d+.98,skip='b')
    K.sweep(L,[(c-1.12,d),(c-1.12,d+.95),(c+1.12,d+.95),(c+1.12,d)],[(-.3,2.44),(0,2.44),(.03,2.55),(.14,2.62),(.16,2.70),(-.6,2.72)],ends=False)
    for S in(-1,1):   # timpano a volute + croce
        G=[[(c+S*x,y+h,d+z) for x,y in zip(np.linspace(1.15,.22,9),2.72+.55*np.linspace(0,1,9)**1.7)] for h,z in((0,.2),(0,.95),(.10,1.0),(.13,.2))];K.grid(L,G,flip=S>0);K.poly(L,[(c+S*x,y) for x,y in list(zip(np.linspace(1.15,.22,9),2.72+.55*np.linspace(0,1,9)**1.7))+[(.22,2.7)]],fr=lambda u,v:(u,v,d+.8))
        K.lathe(L,c+S*1.02,d+.8,[(.07,2.72),(.1,2.8),(.05,2.88),(.09,2.98),(0,3.08)],7)
    K.box(L,c-.16,c+.16,2.7,3.15,d+.5,d+.9,skip='b');K.lathe(L,c,d+.7,[(.2,3.15),(.1,3.22),(.13,3.32),(0,3.42)],8);K.box(L,c-.02,c+.02,3.4,3.75,d+.68,d+.72);K.box(L,c-.1,c+.1,3.56,3.61,d+.68,d+.72)
def finestra(h2,y0,ys,cx,z,tiers=4,cols=3,to=None):   # vetro acceso + telaio, piano locale z
    p=arcp(cx,y0,ys,h2,8,h2*.35);top=ys+h2*.35;K.poly('luce',p,fr=lambda u,v:(u,v,z),to=to)
    for i in range(1,cols):x=cx-h2+2*h2*i/cols;K.box('scuro',x-.035,x+.035,y0,top-.05,z+.02,z+.08,skip='b')
    for j in range(1,tiers):y=y0+(top-y0)*j/tiers;K.box('scuro',cx-h2,cx+h2,y-.03,y+.03,z+.02,z+.07,skip='b')
    return p
WIN=[]
GO=((0,0),(0,.16),(.10,.18),(.14,.08),(.24,.08),(.28,.13),(.36,.13),(.40,.05),(.56,.05),(.60,.11),(.70,.12),(.74,0))
def cornarco(cx,ys,r,d,m=BI,prof=((0,0),(0,.10),(.12,.10),(.14,.05),(.30,.05),(.32,.12),(.42,.14),(.44,0)),n=18):
    G=[[(cx-(r+o)*math.cos(a),ys+(r+o)*math.sin(a),d+z) for a in np.linspace(0,math.pi,n+1)] for o,z in prof];K.grid(m,G)
# ============ META' DESTRA (specchiata) ============
SIDE=[0]
def meta(S):
    SIDE[0]=S;EN=S>0
    # --- navata
    def nave(L):
        hs=[arcp(c,0,AI,AH) for c in ARCH];K.poly(BI,[(0,0),(L,0),(L,YA+.1),(0,YA+.1)],hs,fr=lambda u,v:(u,v,0),cell=.8)
        for i,(a,b) in enumerate([(0,3.65),(8.35,12.35),(17.05,21.05),(25.75,L)]):
            zocc(a,b,[(a,a+.92,.30),(b-.92,b,.30)]);lesena(a+.02,a+.9);lesena(b-.9,b-.02);dam(a+.92,b-.92)
        for i,c in enumerate(ARCH):
            cornarco(c,AI,AH,0)
            for T in(-1,1):   # pilastrino, imposta e spessore
                x=c+T*AH;K.sweep(BI,[(x-T*.0,-.9),(x,.0),(x+T*.42,.0)] if T>0 else[(x+T*.42,.0),(x,.0),(x,-.9)],[(0,AI-.35),(.03,AI-.33),(.03,AI-.2),(.10,AI-.12),(.14,AI-.04),(.14,AI+.02),(0,AI+.04)],flip=T>0 and False,ends=False)
                K.quad(BI,(x,0,0),(x,0,-.9),(x,AI,-.9),(x,AI,0),uv=((0,2),(.3,2),(.3,0),(0,0)),size=1.2,to=(c,3,-.45))
            t=np.linspace(0,math.pi,19);K.grid('fascia',[[(c-AH*math.cos(a),AI+AH*math.sin(a),z) for a in t] for z in(0,-.9)],[[(a/math.pi*1,v) for a in t] for v in(.0,.5)],to=(c,AI-3,-.45))
            K.lathe(BI,c,.12,[(.02,AI+AH-.1),(.2,AI+AH+.05),(.16,AI+AH+.3),(.24,AI+AH+.62),(.22,AI+AH+.7)],8)   # chiave
            # cappella
            D=-5.35;w=2.75
            for x,to in((c-w,(c,3,-3)),(c+w,(c,3,-3))):
                Y=np.linspace(0,7.6,9);Z=np.linspace(-.9,D,6);K.grid(DA,[[(x,y,z) for z in Z] for y in Y],[[((z+.9)/1.48,-y/2.9) for z in Z] for y in Y],to=to)
            Y=np.linspace(0,9.4,10);X=np.linspace(c-w,c+w,6);K.grid(DA,[[(x,y,D) for x in X] for y in Y],[[((x-c)/1.1,-y/2.2) for x in X] for y in Y],to=(c,3,0));K.poly(BI,[(c-w,0),(c+w,0),(c+w,10),(c-w,10)],[arcp(c,-.0,AI,AH)],fr=lambda u,v:(u,v,-.9),to=(c,3,-3),cell=1.2)
            K.sweep(BI,[(c-w,-.9),(c-w,D),(c+w,D),(c+w,-.9)][::1],[(0,6.9),(.05,6.95),(.05,7.2),(.22,7.4),(.24,7.55),(0,7.6)],ends=False,flip=False)
            a_=np.linspace(0,math.pi,13);K.grid('oro',[[(c-w*math.cos(a),7.6+(w-.9)*math.sin(a),z) for a in a_] for z in np.linspace(-.9,D,5)],[[(a*w/4.2,z/4.2) for a in a_] for z in np.linspace(-.9,D,5)],to=(c,4,-3))
            K.poly('orol',[(c-w,7.55)]+[(c-w*math.cos(a),7.6+(w-.9)*math.sin(a)) for a in a_]+[(c+w,7.55)],fr=lambda u,v:(u,v,D+.02),to=(c,4,0))
            altare(c,D,1.55,4.4,i+(0 if EN else 3),'verde' if i%2 else BI,statua=(i==1 and EN))
            balaustra(c-AH+.16,c-.7,-.45);balaustra(c+.7,c+AH-.16,-.45)
            # lampada appesa
            yb=4.3;K.tube('scuro',[(c+AH+.2,AI+.7,.75),(c+AH+.2,yb+.75,.75)],.014,4);K.tube('scuro',[(c+AH+.2,AI+.7,0),(c+AH+.2,AI+.78,.4),(c+AH+.2,AI+.7,.75)],.03,4)
            K.lathe('orol',c+AH+.2,.75,[(.0,yb-.32),(.05,yb-.25),(.03,yb-.18),(.17,yb),(.2,yb+.12),(.13,yb+.2),(.15,yb+.3)],10)
            for q in range(3):
                g=q*2.09;K.tube('orol',[(c+AH+.2+.15*math.sin(g),yb+.3,.75+.15*math.cos(g)),(c+AH+.2,yb+.78,.75)],.008,3)
        confess(1.82,.36);confess(19.05,.36)
        if EN:confess(10.35,.36)
        for a,b in((1.0,2.65),(9.4,11.3),(18.1,20.0)):quadro((a+b)/2-.32,(a+b)/2+.32,4.35,4.8,.05,3)
    parete((W,ZN0),(W,ZN1),[(a,b,.30) for a,b in((0,.92),(2.73,3.65),(8.35,9.27),(11.43,12.35),(17.05,17.97),(20.13,21.05),(25.75,26.67),(27.58,28.5))],nave)
    # --- transetto verso la navata
    def tb(L):
        dw=.85;K.poly(BI,[(0,0),(L,0),(L,YA+.1),(0,YA+.1)],fr=lambda u,v:(u,v,0),cell=1.);zocc(0,L,[(.0,.9,.30),(L-.92,L,.30)]);lesena(.02,.88);lesena(L-.9,L-.02);dam(.92,L-.94)
        c=L/2-.1;K.box('legno',c-.85,c+.85,0,2.9,0,.42,skip='bd')
        for x in(-.42,.42):
            for y0,y1 in((.3,1.3),(1.45,2.7)):K.box('legno',c+x-.3,c+x+.3,y0,y1,.42,.46,skip='b')
        K.box(BI,c-1.05,c-.85,0,3.1,0,.5,skip='bd');K.box(BI,c+.85,c+1.05,0,3.1,0,.5,skip='bd');K.box(BI,c-1.15,c+1.15,2.9,3.25,0,.58,skip='b');quadro(c-.8,c+.8,4.3,6.7,.05,2)
    parete((XT,ZN0),(W,ZN0),[(0,.9,.30),(4.58,5.5,.30)],tb)
    # --- testata del transetto
    def tc(L):
        c=L/2;K.poly(BI,[(0,0),(L,0),(L,YA+.1),(0,YA+.1)],fr=lambda u,v:(u,v,0),cell=1.2);B=[(0,.9,.30),(3.3,4.2,.30),(L-4.2,L-3.3,.30),(L-.9,L,.30)];zocc(0,L,B)
        for a,b,_ in B:lesena(a+.02,b-.02)
        dam(.9,3.3);dam(4.2,L-4.2);dam(L-3.3,L-.9);altare(c,.06,2.3,6.0,0 if EN else 1,'verde',statua=EN);balaustra(c-3.3,c-.8,3.2);balaustra(c+.8,c+3.3,3.2)
        for s in(c-3.3,c+3.3):K.box(BI,s-.15,s+.15,0,.95,.3,3.2,skip='d')
        for a in(2.1,L-2.1):quadro(a-.7,a+.7,3.6,6.2,.05,1)
        confess(2.1,.36) if EN else None
        # lunetta con finestra
        w=[arcp(c,14.0,17.0,1.6,8,.56)];K.poly('oro',arcp(c,YS-.05,YS,W,24),w,fr=lambda u,v:(u,v,.02),cell=1.3,uv=lambda u,v:((u-c)/4.2,-v/4.2));finestra(1.6,14.0,17.0,c,-.25);G=[[(x,y,z) for x,y in w[0]+w[0][:1]] for z in(.02,-.25)];K.grid('orol',G,crease=50);cornarco(c,YS,W-.75,.02,'orol',GO)
        WIN.append((S*(XT+.25),ZXC,14.0,17.5,1.6,(-S,0)))
    parete((XT,ZX),(XT,ZN0),[(0,.9,.30),(3.3,4.2,.30),(9.6,10.5,.30),(12.9,13.8,.30)],tc)
    # --- parete verso il presbiterio
    def td(L):
        c=5.55;r=1.75;ai=5.6;K.poly(BI,[(0,0),(L,0),(L,YA+.1),(0,YA+.1)],[arcp(c,0,ai,r)],fr=lambda u,v:(u,v,0),cell=.8);zocc(0,c-r-.02,[(1.75,2.75,.30)]);zocc(c+r+.02,L,[(L-.85,L,.30)]);lesena(1.78,2.72);lesena(L-.83,L-.02);dam(.62,1.72);dam(2.78,c-r-.45,YB,YA)
        colonna(.18,.42,YB,YA,.42,DA);K.box(BI,-.4,.76,0,YB,0,1.0,skip='bd');cornarco(c,ai,r,0)
        for T in(-1,1):K.quad(BI,(c+T*r,0,0),(c+T*r,0,-.9),(c+T*r,ai,-.9),(c+T*r,ai,0),size=1.5,to=(c,2,-.4))
        t=np.linspace(0,math.pi,15);K.grid('fascia',[[(c-r*math.cos(a),ai+r*math.sin(a),z) for a in t] for z in(0,-.9)],[[(a/math.pi*1,v) for a in t] for v in(0,.5)],to=(c,ai-2,-.4))
        D=-5.;w=2.4;Z=np.linspace(-.9,D,5)
        for x in(c-w,c+w):K.grid(DA,[[(x,y,z) for z in Z] for y in np.linspace(0,7.4,8)],[[(z/1.48,-y/2.9) for z in Z] for y in np.linspace(0,7.4,8)],to=(c,3,-3))
        X=np.linspace(c-w,c+w,5);K.grid(DA,[[(x,y,D) for x in X] for y in np.linspace(0,9.,9)],[[((x-c)/1.2,-y/2.4) for x in X] for y in np.linspace(0,9.,9)],to=(c,3,0));K.poly(BI,[(c-w,0),(c+w,0),(c+w,9.5),(c-w,9.5)],[arcp(c,0,ai,r)],fr=lambda u,v:(u,v,-.9),to=(c,3,-3),cell=1.3)
        a_=np.linspace(0,math.pi,11);K.grid('oro',[[(c-w*math.cos(a),7.3+1.6*math.sin(a),z) for a in a_] for z in Z],[[(a*w/4.2,z/4.2) for a in a_] for z in Z],to=(c,4,-3));altare(c,D,1.4,4.2,2 if EN else 3,BI)
        # angelo su mensola
        K.lathe(BI,1.18,.05,[(.05,2.8),(.2,3.0),(.34,3.3),(.42,3.42),(.42,3.5),(0,3.5)],10);st('ang',1.18,3.48,.38,2.25,.3,seed=90,wings=1,beard=0,tris=1300,turn=-.3,**up2)
    parete((OP,ZX),(XT,ZX),[(-.35,.72,.86),(1.75,2.75,.30),(7.3,8.15,.30)],td)
    # --- spalla dell'arco e presbiterio
    parete((OP,ZJ),(OP,ZX),[],lambda L:(K.quad(BI,(0,0,0),(L,0,0),(L,YA+.1,0),(0,YA+.1,0),size=1.3)))
    parete((XC,ZJ),(OP,ZJ),[],lambda L:(K.quad(BI,(0,0,0),(L,0,0),(L,YA+.1,0),(0,YA+.1,0),size=1.3)))
    def tf(L):
        K.poly(BI,[(0,0),(L,0),(L,YA+.1),(0,YA+.1)],fr=lambda u,v:(u,v,0),cell=1.2);B=[(0,.8,.30),(4.3,5.1,.30)];zocc(0,L,B)
        for a,b,_ in B:lesena(a+.02,b-.02)
        dam(.8,4.3);dam(5.1,L-.95);colonna(L-.5,.42,YB,YA,.42,DA);K.box(BI,L-1.05,L,0,YB,0,.95,skip='bd');quadro(1.5,3.6,3.2,6.4,.05,0)
    parete((XC,ZC),(XC,ZJ),[(0,.8,.30),(4.3,5.1,.30),(8.7,9.7,.86)],tf)
    def tg(L):
        K.poly(BI,[(0,0),(L,0),(L,YA+.1),(0,YA+.1)],fr=lambda u,v:(u,v,0),cell=1.2);zocc(0,L,[(L-.85,L,.30)]);lesena(L-.83,L-.02);dam(0,L-.85)
    parete((0,ZC),(XC,ZC),[(4.15,5.0,.30)],tg)
    # --- controfacciata
    def th(L):
        K.poly(BI,[(0,0),(L-1.7,0),(L-1.7,5.2),(L,5.2),(L,YA+.1),(0,YA+.1)],fr=lambda u,v:(u,v,0),cell=1.);zocc(0,L-1.75,[(0,.92,.30),(3.7,4.6,.30)]);lesena(.02,.9);lesena(3.72,4.58);dam(.92,3.7);dam(4.62,L,6.4,YA)
        K.box(BI,L-2.1,L-1.7,0,5.2,0,.35,skip='bd');K.box(BI,L-2.3,L,5.2,5.75,0,.5,skip='br');K.box(BI,L-2.45,L,5.75,5.95,0,.7,skip='br');quadro(1.5,3.1,3.4,6.0,.05,1 if EN else 2)
        # bussola di legno
        K.box('legno',L-1.7,L,0,3.9,-.05,.9,skip='bdr');K.box('legno',L-1.8,L,3.9,4.1,-.05,1.0,skip='br')
        for x0,x1 in((L-1.55,L-.98),(L-.9,L-.06)):
            for y0,y1 in((.25,1.35),(1.5,2.6),(2.75,3.7)):K.box('legno',x0,x1,y0,y1,.9,.94,skip='b')
        K.box(BI,L-1.7,L,4.0,5.2,-.05,.05,skip='br')
        # acquasantiera
        K.lathe(BI,L-3.0,1.0,[(.24,0),(.24,.1),(.1,.2),(.09,.7),(.16,.8),(.4,1.0),(.42,1.06),(.36,1.05),(.1,.95)],12)
    parete((W,ZN1),(0,ZN1),[(0,.92,.30),(3.7,4.6,.30)],th)
K.mirror(meta)
# trabeazione continua (una volta sola, poi specchiata)
def trab():
    P=[]
    segs=ENT[:len(ENT)//2];order=[7,6,4+1,4,3,2,1,0] if 0 else None
    # ordine del giro: G, F, (XC->OP a ZJ), E, D, C, B, A, H
    G=[segs[i] for i in(7,6,5,4,3,2,1,0,8)]
    def path(o0,k):
        L=[]
        for _,p,q,d,n,br in G:
            ln=np.linalg.norm(q-p);pts=[(0,o0)]
            for a,b,o in br:
                a=max(a,-.0);b=min(b,ln)
                if a<=1e-6:pts=[(0,o*k+o0)]
                else:pts+=[(a,o0),(a,o*k+o0)]
                if b>=ln-1e-6:pts+=[(ln,o*k+o0)]
                else:pts+=[(b,o*k+o0),(b,o0)]
            if pts[-1][0]<ln-1e-6:pts+=[(ln,o0)]
            L.append((p,d,n,pts))
        # raccorda gli angoli intersecando le rette dei tratti contigui
        out=[]
        for i,(p,d,n,pts) in enumerate(L):
            W_=[p+d*s+n*o for s,o in pts]
            if i>0:
                p0,d0,n0,pt0=L[i-1];a=p0+n0*pt0[-1][1];b=p+n*pts[0][1];M=np.c_[d0,-d];t=np.linalg.solve(M,b-a);X=a+d0*t[0];out[-1]=X;W_[0]=X
                out+=W_[1:]
            else:out+=W_
        r=[out[0]]
        for q in out[1:]:
            if np.linalg.norm(q-r[-1])>1e-3:r.append(q)
        return r
    p=path(.06,1.0)
    K.sweep(BI,p,[(-.5,YA),(0,YA),(0,YA+.16),(.03,YA+.17),(.03,YA+.36),(.08,YA+.42),(.10,YA+.50),(.0,YA+.53)],ends=False,size=2.5)
    K.sweep(DA,p,[(0,YA+.53),(0,YA+1.12)],ends=False,uvt=1.2,size=2.)
    K.sweep(BI,p,[(0,YA+1.12),(.05,YA+1.15),(.08,YA+1.24),(.08,YA+1.42),(.46,YA+1.46),(.46,YA+1.62),(.52,YA+1.66),(.62,YA+1.82),(.62,YA+1.88),(-.2,YE)],ends=False,size=2.5)
    # mensoline
    for a,b in zip(p[:-1],p[1:]):
        L=np.linalg.norm(b-a);
        if L<.5:continue
        d=(b-a)/L;n=np.array([-d[1],d[0]]);k=max(1,round(L/.52));M=np.eye(4);M[0,0],M[2,0]=d;M[0,2],M[2,2]=n;M[0,3],M[2,3]=a
        def f():
            for i in range(k):x=(i+.5)*L/k;K.box(BI,x-.08,x+.08,YA+1.26,YA+1.45,.06,.42,skip='bu')
        K.at(M,f)
    q=path(-.06,.75);K.sweep('attico',q,[(0,YE-.02),(0,YS-.12)],ends=False,uvt=1.,size=2.2);K.sweep('orol',q,[(0,YS-.12),(.08,YS-.08),(.10,YS),(-.4,YS+.02)],ends=False,size=2.5)
K.mirror(lambda S:trab())
# ============ VOLTE ============
U=5.2
def ring(cx,cz,rx,rz,y,fy,rr,m,n=40,dy=0):   # cornice ovale che segue la volta fy(x,z)
    t=np.linspace(0,2*math.pi,n+1);c=[]
    for a in t:c.append((cx+rx*math.sin(a),0,cz+rz*math.cos(a)))
    G=[]
    for q in np.linspace(0,2*math.pi,7):
        G.append([(x+rr*math.cos(q)*math.sin(a),fy(x,z)-dy+rr*.8*math.sin(q),z+rr*math.cos(q)*math.cos(a)) for (x,_,z),a in zip(c,t)])
    P=A(G);ctr=P.mean(0);N=P-ctr[None];N/=np.linalg.norm(N,axis=2)[:,:,None]+1e-9;K.grid(m,P,[[(a*3,q) for a in t] for q in np.linspace(0,1,7)],N,flip=True)
def ovale(cx,cz,rx,rz,fy,m,uvf,dy=.06):
    t=np.linspace(0,2*math.pi,33);G=[];UU=[]
    for r in np.linspace(.001,1,6):
        G.append([(cx+rx*r*math.sin(a),fy(cx+rx*r*math.sin(a),cz+rz*r*math.cos(a))-dy,cz+rz*r*math.cos(a)) for a in t]);UU.append([uvf(r*math.sin(a),r*math.cos(a)) for a in t])
    K.grid(m,G,UU,to=(cx,0,cz),crease=80)
fv=lambda x,z:YS+math.sqrt(max(0,W*W-x*x))
LZ=[ZN0+c for c in ARCH];LH,LY=1.95,3.5
zs=sorted(set([ZN0,ZN1]+[round(c+LH*math.sin(t),4) for c in LZ for t in np.linspace(-math.pi/2,math.pi/2,13)]+[ZN0+1.8,ZN0+3.0,ZN0+9.5,ZN0+11.,ZN0+18,ZN0+20]))
def volta(S):
    G=[];UU=[]
    for z in zs:
        c=min(LZ,key=lambda q:abs(q-z));e=max(0,1-((z-c)/LH)**2);yl=LY*math.sqrt(e);pc=math.asin(yl/W);ph=np.linspace(pc,math.pi/2,13);G.append([(W*math.cos(p),YS+W*math.sin(p),z) for p in ph]);UU.append([((math.pi/2-p)*W/U+.5,z/U) for p in ph])
    K.grid('oro',G,UU,to=(0,8,ZN0+14),crease=50)
    for c in LZ:
        tt=np.linspace(-math.pi/2,math.pi/2,13);G=[];UU=[]
        for t in tt:
            z=c+LH*math.sin(t);yl=LY*math.cos(t);pc=math.asin(yl/W);x0=W*math.cos(pc);G.append([(x,YS+yl,z) for x in np.linspace(x0,W+.35,5)]);UU.append([(t,x/2) for x in np.linspace(x0,W+.35,5)])
        K.grid('orol',G,UU,to=(4,8,c),crease=50)
        for d,rr in((0,.10),):K.tube(BI,[(W*math.cos(math.asin(LY*math.cos(t)/W))-.03,YS+LY*math.cos(t)-.05,c+LH*math.sin(t)) for t in tt],.10,5)
        o=[(-LH,YS-.02),(LH,YS-.02)]+[(LH*math.sin(t),YS+LY*math.cos(t)) for t in tt[::-1]];w=arcp(0,13.75,15.5,.85,8,.35);K.poly('oro',o,[w],fr=lambda u,v:(W+.33,v,c+u),to=(0,14,c),uv=lambda u,v:(u/2.4,-v/2.4),cell=.9)
        M,_=frame((W+.5,c-1),(W+.5,c+1));K.at(M,lambda:finestra(.85,13.75,15.5,1.,0,3,2));K.grid('orol',[[(W+q,y,c+u) for u,y in w+w[:1]] for q in(.33,.5)],to=(W+.4,14.8,c),crease=50);WIN.append((S*(W+.45),c,13.75,15.8,.85,(-S,0)))
    # costoloni
    for z0,z1 in((ZN0,ZN0+.0),):pass
    for zc,wd,o in((ZN0+.55,1.1,.22),(ZN0+10.35,1.7,.13),(ZN0+19.05,1.7,.13),(ZN1-.6,1.2,.13)):
        ph=np.linspace(0,math.pi/2,15)
        for a,b,r0,r1,m,v0,v1 in((zc-wd/2,zc+wd/2,W-o,W-o,'fascia',0,.5),(zc-wd/2,zc-wd/2,W,W-o,'orol',0,.1),(zc+wd/2,zc+wd/2,W-o,W,'orol',0,.1)):
            K.grid(m,[[(r*math.cos(p),YS+r*math.sin(p),z) for p in ph] for z,r in((a,r0),(b,r1))],[[(p/math.pi*2.5,v) for p in ph] for v in(v0,v1)],to=(0,YS,zc) if a!=b else None,flip=False)
K.mirror(volta)
for c,i in zip([ZN0+6.0,ZN0+14.7,ZN0+23.4],(0,1,2)):
    ovale(0,c,3.3,1.75,fv,'affresco',lambda u,v,i=i:(.5+.48*u*(1 if i%2 else -1),.5+.48*v),.10);ring(0,c,3.38,1.83,0,fv,.17,BI,dy=.1);ring(0,c,3.72,2.15,0,fv,.07,'orol',dy=.06)
# volta a vela con catino (crociera e presbiterio)
def vela(cz,a,rise,m,fx,fz,mir,aff,uvf):
    G=[];UU=[]
    t=np.linspace(0,2*math.pi,65)
    for k in np.linspace(0,1,7):
        row=[];uu=[]
        for p in t:
            q=((p+math.pi/4)%(math.pi/2))-math.pi/4;R=a/math.cos(q);r=R+(a-R)*k;y=YS+math.sqrt(max(0,2*a*a-r*r));row.append((r*math.sin(p),y,cz+r*math.cos(p)));uu.append((p/(2*math.pi)*8*a/6.9,-y/U))
        G.append(row);UU.append(uu)
    K.grid('oro',G,UU,to=(0,YS-4,cz),crease=60)
    y0=YS+a
    for s in range(4):      # triangoli di stucco nei pennacchi
        p0=math.pi/4+s*math.pi/2;pts=[]
        for u,k in [(-.62,.90),(-.3,.86),(0,.84),(.3,.86),(.62,.90),(.42,.62),(.2,.40),(0,.22),(-.2,.40),(-.42,.62),(-.62,.90)]:
            p=p0+u*.95;q=((p+math.pi/4)%(math.pi/2))-math.pi/4;R=a/math.cos(q);r=R+(a-R)*k;pts.append((r*.985*math.sin(p),YS+math.sqrt(max(0,2*a*a-r*r))*.985,cz+r*.985*math.cos(p)))
        pts=A(pts);n_=len(pts)-1;fine_=[]
        for i in range(n_):
            p0_,p1_,p2_,p3_=pts[(i-1)%n_],pts[i],pts[i+1],pts[(i+2) if i+2<=n_ else 1]
            for q in np.linspace(0,1,4)[:-1]:fine_.append(.5*(2*p1_+(p2_-p0_)*q+(2*p0_-5*p1_+4*p2_-p3_)*q*q+(3*p1_-p0_-3*p2_+p3_)*q**3))
        fine_.append(fine_[0]);K.tube(BI,fine_,.11*a/6.9,5)
    prof=[(a+.0,y0-.25),(a-.10,y0-.22),(a-.14,y0-.05),(a-.32,y0),(a-.34,y0+.12),(a-.16,y0+.2),(a-.12,y0+.42)]
    K.grid('orol',[[(r*math.sin(p),y,cz+r*math.cos(p)) for p in t] for r,y in prof],[[(p*3,y) for p in t] for r,y in prof],to=(0,y0-6,cz),crease=50)
    y1=y0+.40;b=a-.12;f=lambda x,z:y1+rise*math.sqrt(max(0,1-(x*x+(z-cz)**2)/(b*b)))
    G=[];UU=[]
    for r in(1,.985,.95,.88,.78,.66,.5,.3,.02):G.append([(b*r*math.sin(p),f(b*r*math.sin(p),cz+b*r*math.cos(p)),cz+b*r*math.cos(p)) for p in t]);UU.append([(p/(2*math.pi)*6,(1-r)*1.05*a/6.9+.05) for p in t])
    K.grid('oro',G,UU,to=(0,y0-6,cz),crease=80);ovale(0,cz,fx,fz,f,aff,uvf,.12);ring(0,cz,fx+.12,fz+.12,0,f,.24*a/6.9,BI,48,.12);ring(0,cz,fx+.5,fz+.5,0,f,.09,'orol',48,.08)
vela(ZXC,W,1.9,None,2.75,3.5,1,'cupola',lambda u,v:(.5+.49*u,.5-.49*v))
vela(-49.35,4.72,.9,None,1.9,2.3,1,'affresco',lambda u,v:(.5+.48*v,.5+.48*u))
def lun(S):   # lunette ai lati del presbiterio
    K.poly('oro',arcp(-49.35,YS-.05,YS,4.72,24),fr=lambda u,v:(4.72,v,u),to=(0,14,-49.35),uv=lambda u,v:((u+49.35)/3.6,-v/3.6),cell=1.1);K.poly(BI,[(4.6,ZC),(5.3,ZC),(5.3,ZJ),(4.6,ZJ)],fr=lambda u,v:(u,YS,v),to=(0,30,-49))
    for z in(-51.4,-47.3):K.box('orol',4.55,4.72,YS+.5,YS+2.6,z-.6,z+.6,skip='r')
K.mirror(lun)
# archi della crociera, botti del transetto, arco trionfale, fondo
def botte(S):
    ph=np.linspace(0,math.pi,25);X=np.linspace(W,XT,6)
    K.grid('oro',[[(x,YS+W*math.sin(p),ZXC-W*math.cos(p)) for p in ph] for x in X],[[(p*W/U,x/U) for p in ph] for x in X],to=(9.5,8,ZXC))
    for a,b,r0,r1,m,v0,v1 in((W-.1,W+1.1,W-.25,W-.25,'fascia',0,.5),(W-.1,W-.1,W,W-.25,'orol',0,.1),(W+1.1,W+1.1,W-.25,W,'orol',0,.1)):K.grid(m,[[(x,YS+r*math.sin(p),ZXC-r*math.cos(p)) for p in ph] for x,r in((a,r0),(b,r1))],[[(p/math.pi*2.5,v) for p in ph] for v in(v0,v1)],to=(9.5,8,ZXC) if a!=b else None,flip=False)
    f=lambda x,z:YS+math.sqrt(max(0,W*W-(z-ZXC)**2));ovale(10.2,ZXC,1.35,2.6,f,'affresco',lambda u,v:(.5+.48*v,.5+.48*u),.08);ring(10.2,ZXC,1.42,2.68,0,f,.15,BI,40,.08)
K.mirror(botte)
o=arcp(0,YS-.02,YS,W,28)
K.poly('oro',o,[arcp(0,YS-.01,YS,OP,24)[2:]],fr=lambda u,v:(u,v,ZX),cell=1.1,uv=lambda u,v:(u/U+.5,-v/U));cornarco(0,YS,OP,ZX,'orol',GO)
ph=np.linspace(0,math.pi,29)
K.grid('fascia',[[(-OP*math.cos(p),YS+OP*math.sin(p),z) for p in ph] for z in(ZX,ZJ)],[[(p/math.pi*2,v) for p in ph] for v in(0,.5)],to=(0,YS,-44))
K.poly('orol',arcp(0,YS-.02,YS,5.0,24),[arcp(0,YS-.01,YS,OP,24)[2:]],fr=lambda u,v:(u,v,ZJ),to=(0,14,-50))
w=arcp(0,13.6,16.3,1.15,8,.3);K.poly('oro',arcp(0,YS-.02,YS,5.0,24),[w],fr=lambda u,v:(u,v,ZC),cell=1.1,uv=lambda u,v:(u/U+.5,-v/U));K.at(T3(0,0,ZC-.3),lambda:finestra(1.15,13.6,16.3,0,0,4,4));K.grid('orol',[[(x,y,z) for x,y in w+w[:1]] for z in(ZC,ZC-.3)],crease=50);cornarco(0,YS,4.15,ZC,'orol',GO);WIN.append((0,ZC-.25,13.6,16.6,1.15,(0,1)))
w=arcp(0,14.2,17.2,1.25,8,.3);K.poly('oro',arcp(0,YS-.02,YS,W,28),[w],fr=lambda u,v:(u,v,ZN1),cell=1.2,to=(0,14,-10),uv=lambda u,v:(u/U+.5,-v/U));M,_=frame((1,ZN1+.3),(-1,ZN1+.3));K.at(M,lambda:finestra(1.25,14.2,17.2,1,0,4,3));K.grid('orol',[[(x,y,z) for x,y in w+w[:1]] for z in(ZN1,ZN1+.3)],to=(0,15.8,ZN1+.15),crease=50);WIN.append((0,ZN1+.25,14.2,17.5,1.25,(0,-1)))
# ============ PAVIMENTO ============
def pav(x0,x1,z0,z1,y=0,c=.85):
    X=np.linspace(x0,x1,max(2,round((x1-x0)/c)+1));Z=np.linspace(z0,z1,max(2,round((z1-z0)/c)+1));K.grid('pavimento',[[(x,y,z) for x in X] for z in Z],[[(x/3.4+.5,z/3.4) for x in X] for z in Z],to=(0,50,-20))
pav(-12.6,12.6,ZN0+.02,ZN1+.05) if 0 else None
pav(-W-.95,W+.95,ZN0,ZN1+.3);pav(-XT,XT,ZX-.9,ZN0);pav(-5.2,5.2,ZC,ZX-.9)
def pc(S):
    for c in LZ:pav(W+.9,W+5.5,c-2.8,c+2.8,.004)
    pav(OP+2.9,OP+8.1,ZX-5.1,ZX-.85,.004)
K.mirror(pc)
# ============ BANCHI ============
def banco(S):
    x0,x1=1.2,4.15
    for i in range(19):
        z=ZN0+3.2+i*1.22   # guarda l'altare (-z)
        L='legno';K.box(L,x0,x1,.46,.51,z-.02,z+.36);K.box(L,x0+.04,x1-.04,.55,.90,z+.40,z+.43);K.box(L,x0-.03,x1+.03,.90,.95,z+.32,z+.56)   # sedile, schienale, leggio
        K.box(L,x0,x1,.17,.22,z+.62,z+.82);K.box(L,x0-.02,x1+.02,0,.07,z-.06,z+.86,skip='d')
        prof=[(-.05,.07),(.10,.07),(.12,.40),(.36,.40),(.33,.07),(.80,.07),(.80,.16),(.50,.24),(.47,.55),(.50,.90),(.36,.90),(.38,.52),(-.04,.52),(-.07,.45),(-.0,.36)]
        for x in(x0,x1-.06):
            for q,to in((x,(x-9,.5,z)),(x+.06,(x+9,.5,z))):K.poly(L,prof,fr=lambda u,v:(q,v,z+u),to=to)
            K.grid(L,[[(q,v,z+u) for u,v in prof+prof[:1]] for q in(x,x+.06)],flip=False,crease=30)
K.mirror(banco)
# ============ PRESBITERIO ============
for i in range(3):K.box(BI,-OP+.02,OP-.02,.16*i,.16*(i+1),ZX-1.2 if 0 else -47.0,-44.0+.0-.35*i+.6,skip='bd') if 0 else None
def bal(S):balaustra(.95,OP-.65,-42.6)
K.mirror(bal);K.box('scuro',-.8,.8,0,.9,-42.66,-42.54,skip='d')
def tort(x,z,y0,y1,r):
    n=10;H=34;G=[];UU=[]
    for i in range(H+1):
        t=i/H;y=y0+.28+(y1-y0-.75)*t;a=t*2*math.pi*4.2;e=.26*r;rr=r*(1-.12*t);G.append([(x+e*math.cos(a)+rr*(1+.10*math.cos(2*(q+a)))*math.sin(q),y,z+e*math.sin(a)+rr*(1+.10*math.cos(2*(q+a)))*math.cos(q)) for q in np.linspace(0,2*math.pi,n+1)]);UU.append([(q/6.28*1.,-y/1.2) for q in np.linspace(0,2*math.pi,n+1)])
    K.grid('verde',G,UU,crease=80);K.lathe(BI,x,z,[(r*1.5,y0),(r*1.55,y0+.1),(r*1.2,y0+.16),(r*1.3,y0+.24),(r*1.05,y0+.3)],12);K.lathe(BI,x,z,[(r*.9,y1-.5),(r*1.1,y1-.45),(r*1.0,y1-.40),(r*1.35,y1-.28),(r*1.15,y1-.22),(r*1.7,y1-.06),(r*1.75,y1)],12)
AZ=-49.6
def alt(S):
    for x,z in((1.35,-.55),(1.95,.15),(2.58,.42),(3.2,.05),(2.25,-1.35)):tort(x,AZ+z,3.05,6.55,.19)
K.mirror(alt)
pl=[(-3.65,AZ-1.9),(-3.65,AZ+.35),(-3.05,AZ+.85),(-1.75,AZ+.85),(-1.05,AZ-.10),(1.05,AZ-.10),(1.75,AZ+.85),(3.05,AZ+.85),(3.65,AZ+.35),(3.65,AZ-1.9)]
K.sweep(BI,pl,[(.10,0),(.10,.3),(0,.36),(0,1.15),(.08,1.2),(.12,1.32),(0,1.38),(0,2.75),(.05,2.8),(.13,2.92),(.13,3.02),(-.3,3.05)],size=1.2);K.poly(BI,pl,fr=lambda u,v:(u,3.04,v),flip=True)
for a,b in zip(pl[:-1],pl[1:]):   # specchiature verdi
    M,L=frame(a,b);n=max(1,round(L/.55))
    def f():
        for i in range(n):
            x0,x1=(i+.16)*L/n,(i+.84)*L/n
            K.box('verde',x0,x1,.5,1.02,0,.03,skip='b');K.box('verde',x0,x1,1.55,2.6,0,.03,skip='b')
    K.at(M,f)
en=[(-3.6,AZ-1.9),(-3.6,AZ+.28),(-3.0,AZ+.75),(-1.75,AZ+.75),(-1.15,AZ-.1),(-1.0,AZ-.25),(1.0,AZ-.25),(1.15,AZ-.1),(1.75,AZ+.75),(3.0,AZ+.75),(3.6,AZ+.28),(3.6,AZ-1.9)]
K.sweep(BI,en,[(-1.1,6.55),(0,6.55),(0,6.75),(.04,6.78),(0,6.82),(0,7.12),(.08,7.18),(.26,7.26),(.28,7.42),(.36,7.5),(.36,7.56),(-1.3,7.62)],size=1.4);K.sweep('verde',en,[(.012,6.84),(.012,7.1)])
K.poly(BI,en,fr=lambda u,v:(u,6.56,v),flip=False)
# arco centrale con la nicchia, volute, tamburo e cupolino a squame
CZ=AZ-.75
for S in(-1,1):
    for x,z,dx,dz in((2.75,.75+.75,-.55,-.2),(3.3,.1+.75,-.75,-.1),(2.7,-.8,-.55,.2),(1.55,1.35,-.15,-.25)):
        p=[(S*(x+dx*t*1.25),7.6+1.55*t+.18*math.sin(t*6.28),CZ+z+dz*t*2.2) for t in np.linspace(0,1,9)];K.tube(BI,p,np.linspace(.17,.12,9),6);K.lathe(BI,S*x,CZ+z,[(.0,7.55),(.26,7.62),(.3,7.8),(.2,7.98),(0,8.02)],8);K.lathe(BI,p[-1][0],p[-1][2],[(0,8.95),(.2,9.02),(.24,9.2),(0,9.35)],8)
K.grid(BI,[[(-(.95+o)*math.cos(p),7.62+(.95+o)*math.sin(p)*1.15,AZ+z) for p in np.linspace(0,math.pi,17)] for o,z in((0,-.5),(0,.28),(.1,.34),(.28,.34),(.34,.24),(.34,-.5))]);K.poly('scuro',arcp(0,7.6,7.62,.95,12,1.09),fr=lambda u,v:(u,v,AZ-.3));st('pc',0,7.62,AZ+.0,.95,0,**putto(2))
t=[(2.0,8.9),(2.06,8.98),(2.02,9.1),(1.86,9.14),(1.86,9.42),(1.96,9.48),(2.08,9.58),(2.08,9.66),(1.9,9.7)];K.lathe(BI,0,CZ,t,32)
K.poly(BI,[(2.0*math.sin(a),2.0*math.cos(a)) for a in np.linspace(0,2*math.pi,25)[:-1]],fr=lambda u,v:(u,8.92,CZ+v),to=(0,0,CZ))
h=np.linspace(0,1,11);K.lathe('squame',0,CZ,[(1.88*math.cos(q*1.42)**.92,9.7+2.75*math.sin(q*math.pi/2)) for q in h],32,uvs=(4,2.75),crease=70)
for k in range(8):
    a=k*math.pi/4;K.tube(BI,[(1.9*math.cos(q*1.42)**.92*math.sin(a),9.7+2.76*math.sin(q*math.pi/2),CZ+1.9*math.cos(q*1.42)**.92*math.cos(a)) for q in h],.05,4)
K.lathe(BI,0,CZ,[(.42,12.4),(.44,12.5),(.34,12.55),(.30,12.62),(.30,13.25),(.42,13.32),(.42,13.4),(.26,13.46),(.1,13.85),(.05,13.95),(.12,14.05),(0,14.15)],12)
for k in range(6):K.at(T3(0,0,CZ,k*math.pi/3),lambda:K.box('scuro',-.09,.09,12.68,13.18,.24,.315,skip='b'))
K.box(BI,-.025,.025,14.1,14.6,CZ-.02,CZ+.02);K.box(BI,-.15,.15,14.36,14.41,CZ-.02,CZ+.02)
# Trinita' sul globo, tabernacolo, mensa
st('dio',-.38,4.15,AZ-.35,1.9,.25,seed=101,seat=1,beard=1,tris=1700,turn=.25,**up2);st('cri',.42,4.1,AZ-.30,1.85,-.25,seed=102,seat=1,beard=1,tris=1700,turn=-.25,armL=((-.22,.66,.08),(-.20,.52,.18)),armR=((.2,.62,.08),(.13,.72,.16)))
K.lathe(BI,0,AZ-.2,[(.62*math.sin(q),3.75-.62*math.cos(q)) for q in np.linspace(0,math.pi,11)],16,crease=80)
K.at(T3(.05,4.2,AZ-.05,0,1,.28),lambda:(K.box(BI,-.05,.05,0,2.35,-.04,.04),K.box(BI,-.5,.5,1.55,1.66,-.04,.04)))
for S in(-1,1):st('p%d'%(0 if S>0 else 1),S*.95,3.05,AZ+.02,1.1,-S*.3,**putto(0 if S>0 else 1))
def nube(x,y,z,r,sd):
    R=np.random.RandomState(sd);c=[(R.uniform(-1,1)*r,R.uniform(-.2,.35)*r,R.uniform(-.35,.35)*r) for _ in range(8)]
    def f(P_):
        d=1e3
        for q in c:d=smin(d,np.linalg.norm(P_-A(q),axis=-1)-r*.42,r*.12)
        return d
    v,F,n=sdfmesh(f,(-1.6*r,-.8*r,-.9*r),(1.6*r,.9*r,.9*r),r/16,500);K.at(T3(x,y,z),lambda:K.add(BI,v,F,v[:,:2]/3,n))
nube(0,4.0,AZ-.45,.75,3)
K.sweep(BI,[(-.55,AZ-.1),(-.55,AZ+.75),(.55,AZ+.75),(.55,AZ-.1)],[(.06,1.3),(.06,1.42),(0,1.48),(0,2.5),(.05,2.55),(.12,2.66),(-.3,2.68)]);K.box('orol',-.24,.24,1.6,2.35,AZ+.75,AZ+.79,skip='b')
for S in(-1,1):K.lathe('verde',S*.42,AZ+.82,[(.07,1.5),(.06,2.5)],8)
K.lathe(BI,0,AZ+.4,[(.45,2.66),(.42,2.8),(.3,3.0),(.1,3.12),(.12,3.2),(0,3.3)],12)
for i in range(3):K.box(BI,-2.6+.28*i,2.6-.28*i,.14*i,.14*(i+1),AZ+.7,AZ+3.1-.36*i,skip='bd')
K.box(BI,-1.35,1.35,.42,1.3,AZ+.75,AZ+1.55,skip='bd');K.box(BI,-1.5,1.5,1.3,1.42,AZ+.7,AZ+1.68,skip='b')
for x0,x1 in((-1.2,-.5),(-.4,.4),(.5,1.2)):K.box('verde',x0,x1,.56,1.18,AZ+1.55,AZ+1.57,skip='b')
for x in(-1.25,-.95,-.68,.68,.95,1.25):K.lathe('orol',x,AZ+.95,[(.09,1.42),(.07,1.48),(.025,1.54),(.04,1.68),(.02,1.74),(.05,1.9),(.055,1.93),(.02,1.94)],8);K.lathe('cera',x,AZ+.95,[(.018,1.94),(.018,2.32),(0,2.34)],6)
# ============ PULPITO (a sinistra guardando l'altare) ============
def pulp():
    c,d=10.35,.55
    K.lathe(BI,c,d,[(.0,2.0),(.10,2.05),(.16,2.2),(.10,2.32),(.30,2.6),(.62,2.95),(.95,3.2),(1.02,3.3),(1.02,3.4),(.90,3.46),(.88,3.5),(.88,4.25),(.98,4.32),(1.06,4.42),(1.06,4.5),(.9,4.52)],20)
    K.lathe(DA,c,d,[(.895,3.52),(.895,4.22)],20,uvs=(6,1.6))
    K.box(BI,c-.75,c+.75,2.6,7.0,0,.12,skip='b');K.grid('velluto',[[(c+.62*math.sin(a)*(1+.05*math.sin(a*14)),y,.18+.34*math.cos(a)*(1+.10*math.sin(a*14))) for a in np.linspace(-1.5,1.5,41)] for y in(4.5,5.4,6.4)],crease=60)
    K.lathe(BI,c,d,[(.2,6.38),(1.1,6.42),(1.2,6.52),(1.28,6.7),(1.28,6.78),(1.15,6.84),(.95,7.0),(.72,7.4),(.5,7.65),(.42,7.9),(.46,7.98),(.3,8.05),(.22,8.3),(0,8.32)],20)
    for i in range(20):
        a=i*2*math.pi/20;K.lathe('orol',c+1.2*math.sin(a),d+1.2*math.cos(a),[(0,6.2),(.05,6.26),(.07,6.4),(.08,6.52)],6)
    st('s1',c,8.28,d,1.35,0,**santo(1))
M,_=frame((W,ZN0),(W,ZN1));K.xf=np.diag([-1.,1,1,1])@M;pulp();K.xf=None
# ============ LUCE ============
ALB=dict(bianco=(.80,.78,.73),damasco=(.50,.53,.50),frangia=(.42,.36,.26),pavimento=(.52,.44,.32),oro=(.62,.42,.17),orol=(.60,.38,.12),fascia=(.62,.48,.28),fascia2=(.62,.48,.28),attico=(.6,.45,.24),verde=(.08,.12,.10),legno=(.16,.08,.04),quadri=(.12,.09,.06),affresco=(.45,.42,.36),cupola=(.45,.38,.3),scuro=(.02,.02,.02),luce=(0,0,0),squame=(.6,.6,.56),velluto=(.25,.03,.03),cera=(.8,.75,.6))
def bake(R,n=96):
    ms=list(R);off=np.cumsum([0]+[len(R[m]['V']) for m in ms]);V=np.concatenate([R[m]['V'] for m in ms]);N=np.concatenate([R[m]['N'] for m in ms]);F=np.concatenate([R[m]['F']+o for m,o in zip(ms,off)]);fm=np.concatenate([np.full(len(R[m]['F']),i) for i,m in enumerate(ms)]);alb=A([ALB[m] for m in ms])
    ray=trimesh.Trimesh(V,F,process=False).ray;O_=V+N*.035;E=np.zeros((len(V),3));sky=A((1.0,1.02,1.06))
    rs=np.random.RandomState(1)
    for x,z,y0,y1,h2,nn in WIN:   # finestre: cielo + un po' di sole verso il basso
        nn=A((nn[0],0,nn[1]));tg=np.cross(nn,[0,1,0]);ar=2*h2*(y1-y0);ns=10
        for k in range(ns):
            u,v=(k%2+rs.rand())/2*2-1,(k//2+rs.rand())/5;p=A((x,y0+(y1-y0)*v,z))+tg*u*h2*.95+nn*.12;D=p-O_;d=np.linalg.norm(D,axis=1);D/=d[:,None];c1=(D*N).sum(1);c2=-(D@nn);ok=(c1>.01)&(c2>.01);i=np.flatnonzero(ok)
            hit=ray.intersects_first(O_[i],D[i]);loc_ok=hit<0
            # colpisce il vetro stesso o niente = visibile
            j=i[(hit<0)|(fm[hit]==ms.index('luce'))];E[j]+=(c1[j]*c2[j]/np.maximum(d[j]**2,.5)*ar/ns*13.)[:,None]*sky
    LM=[((0,2.8,AZ+1.9),1.5),((-2.8,3.4,AZ+2.2),1.4),((2.8,3.4,AZ+2.2),1.4)]+[((S*(W+3.4),4.6,c),2.6) for S in(-1,1) for c in LZ]+[((S*9.8,5.,ZX-2.6),2.4) for S in(-1,1)]+[((S*10.2,5.5,ZXC),1.7) for S in(-1,1)]+[((S*3.1,3.6,-43.2),1.6) for S in(-1,1)]
    for p,I in LM:
        D=A(p)-O_;d=np.linalg.norm(D,axis=1);i=np.flatnonzero(d<14);Dn=D[i]/d[i,None];c=(Dn*N[i]).sum(1);k=c>0;i,Dn,c=i[k],Dn[k],c[k];t=ray.intersects_location(O_[i],Dn,multiple_hits=False);b=np.full(len(i),1e9);b[t[1]]=np.linalg.norm(t[0]-O_[i][t[1]],axis=1);k=b>d[i]-.05;i,c=i[k],c[k];E[i]+=(c/np.maximum(d[i]**2,.35)*I)[:,None]*A((1.,.84,.62))
    r=np.sqrt((np.arange(n)+.5)/n);ph=np.arange(n)*2.39996;L=np.c_[r*np.cos(ph),r*np.sin(ph),np.sqrt(1-r*r)];t=np.where(np.abs(N[:,1:2])<.9,[[0,1,0]],[[1,0,0]]);T=np.cross(t,N);T/=np.linalg.norm(T,axis=1)[:,None];B=np.cross(N,T)
    H=np.zeros((len(V),n),np.int32);C=40000
    for a in range(0,len(V),C):
        s=slice(a,a+C);an=rs.rand(len(V[s]))*6.28;ca,sa=np.cos(an)[:,None],np.sin(an)[:,None];lx=L[None,:,0]*ca-L[None,:,1]*sa;ly=L[None,:,0]*sa+L[None,:,1]*ca;d=lx[...,None]*T[s][:,None]+ly[...,None]*B[s][:,None]+L[None,:,2:3]*N[s][:,None];H[s]=ray.intersects_first(np.repeat(O_[s][:,None],n,1).reshape(-1,3),d.reshape(-1,3)).reshape(-1,n)
    fa=alb[fm];I=np.zeros_like(E)
    for _ in range(5):
        X=((E+I)[F].mean(1))*fa;X=np.r_[X,[[.0,.0,.0]]];I=X[H].mean(1)
    # liscia un po' l'indiretta per non lasciare puntini
    from scipy.sparse import coo_matrix
    e=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]];key=np.c_[np.round(V*500),np.round(N*4)].astype(np.int64);_,g=np.unique(key,axis=0,return_inverse=True);g=g.ravel();ng=g.max()+1;M=coo_matrix((np.ones(len(e)*2),(np.r_[g[e[:,0]],g[e[:,1]]],np.r_[g[e[:,1]],g[e[:,0]]])),shape=(ng,ng)).tocsr();cn=np.maximum(np.bincount(g,minlength=ng),1);dg=np.asarray(M.sum(1)).ravel()+1e-9
    def sm(Q,k):
        q=np.stack([np.bincount(g,Q[:,i],ng) for i in range(3)],1)/cn[:,None]
        for _ in range(k):q=q*.5+.5*(M@q)/dg[:,None]
        return q[g]
    E=sm(E,1)+sm(I,3);print('luce',np.percentile(E.mean(1),[5,25,50,75,95]).round(3));return {m:E[off[i]:off[i+1]] for i,m in enumerate(ms)}
if __name__=='__main__':
    R=finish(K,2.2,dict(orol=3,legno=4,luce=9,quadri=3,affresco=1.5));print({m:len(d['F']) for m,d in R.items()},sum(len(d['F']) for d in R.values()),sum(len(d['V']) for d in R.values()))
    np.save('inn_R.npy',np.array([R],dtype=object),allow_pickle=True);Q=bake(R);np.save('inn_Q.npy',np.array([Q],dtype=object),allow_pickle=True)
