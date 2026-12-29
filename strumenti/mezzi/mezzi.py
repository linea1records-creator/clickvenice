import sys, bk
from bk import *
TINTE=dict(bianco='#f2f2ee',crema='#eadfbd',grigio='#aeb4b6',grigios='#6d7478',nero='#17191a',gomma='#1c1f20',scuro='#1a2328',interno='#dcdcd2',soffitto='#e6e5dd',verde='#2c5f49',verdes='#22403a',teal='#1c7d69',rosso='#d8241c',rossos='#a81913',corda='#e2dccb',arancio='#ee5a1c',sedile='#2f7d57',sediles='#245f44',legno='#a5713c',giallo='#e6b218',inox='#c9cdce',allu='#a9afb1',bronzo='#a07a3a',antiv='#6b2a1f',linoleum='#5f686b',luce='#ffe9b8',lverde='#25d07a',lrosso='#ff3a2a',blu='#1f5fa8',schermo='#10314a',strisce='#d6b21d',vetro='#223038')
bk.MAT.update(lverde='luce',lrosso='luce')
class Mezzo: pass
def lin(x,a,b): 
    k=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return k*k*(3-2*k)
def cont(xs,xb,hw,a,pa,b,qb,pb=2.,n=54):
    u=staz(n if not bk.LOD else 18,.97);return Contorno(xs+(xb-xs)*u,hw*sag(u,a,pa,b,qb,pb))
def pezzo(c,a,b,n=12,ins=0):
    x=np.unique(np.r_[a,c.x[(c.x>a)&(c.x<b)],b]);x=x if len(x)>3 else np.linspace(a,b,4);return Contorno(x,np.maximum(.001,c.wx(x)-ins))
def coda(c,ins,x0,fine):
    L,_=c.loop(ins);n=len(c.x);S=L[:n];Q=L[n:]
    if fine>0:s=S[S[:,0]>x0+.02];s=np.vstack([[x0,np.interp(x0,S[:,0],S[:,1])],s]);p=np.vstack([s,(s*[1,-1])[::-1]])
    else:s=S[S[:,0]<x0-.02];s=np.vstack([s,[x0,np.interp(x0,S[:,0],S[:,1])]]);p=np.vstack([(s*[1,-1])[::-1],s])
    d=np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>1e-4];return Curva(p[d])
def fascia(W,y0,y1,n=40):   # poligono lungo una Curva fra y0(x) e y1(x)
    q=np.unique(np.r_[W.t,np.linspace(W.t[0],W.t[-1],n)]) if not bk.LOD else W.t;x=np.interp(q,W.t,W.p[:,0]);return Polygon(np.r_[np.c_[q,y0(x)],np.c_[q,y1(x)][::-1]]).buffer(0)
def scafo(liv,sheer,bott='bottazzo',sp=.08,hb=.13,mb='nero'):
    """liv=[(y, Contorno)] dal basso; l'ultimo segue la linea del bottazzo"""
    cs=[(c,0) for _,c in liv];ys=[y for y,_ in liv[:-1]]+[sheer];anello(cs,ys,'lato');tappo(liv[0][1],0,liv[0][0],'antiv',-1)
    c=liv[-1][1];f=sheer
    pr=[(0,-hb),(-sp*.8,-hb+.02),(-sp,-hb*.6),(-sp,-.02),(-sp*.75,.0),(.05,.0)]
    if bk.LOD:pr=[(0,-hb),(-sp,-hb*.5),(-sp,0),(.05,0)]
    anello([(c,i) for i,_ in pr],[(lambda x,d=d:f(x)+d) for _,d in pr],mb)
class Piano:
    def __init__(s,a0,a1,b0,b1,y0,y1):  # a=basso, b=alto (x,z), da sinistra a destra visti da fuori
        s.a0,s.a1,s.b0,s.b1=map(lambda v:np.asarray(v,float),(a0,a1,b0,b1));s.y0,s.y1=y0,y1;s.L=np.linalg.norm(s.a1-s.a0)
        t=np.r_[(s.a1-s.a0)[0],0,(s.a1-s.a0)[1]];m=(s.b0+s.b1-s.a0-s.a1)/2;v=np.r_[m[0],y1-y0,m[1]];s.n=nrm(np.cross(t,v))
        if s.n@A3(-t[2],0,t[0])<0:s.n=-s.n
    def P(s,q,y,off=0.):
        q,y=np.broadcast_arrays(np.asarray(q,float),np.asarray(y,float));u=(q.ravel()/s.L)[:,None];k=((y.ravel()-s.y0)/(s.y1-s.y0))[:,None];a=s.a0*(1-u)+s.a1*u;b=s.b0*(1-u)+s.b1*u;p=a*(1-k)+b*k;return np.c_[p[:,0],y.ravel(),p[:,1]]+s.n*off
    def N(s,q,y): return np.tile(s.n,(len(np.ravel(q)),1))
def scost(pts,d,chiuso=False):   # allarga una spezzata aperta di d (verso fuori)
    p=np.asarray(pts,float);T=nrm(np.diff(p,axis=0));n=np.c_[-T[:,1],T[:,0]];o=[]
    d=np.broadcast_to(d,(len(p)-1,)).astype(float)
    for i in range(len(p)):
        if i==0:o.append(p[0]+n[0]*d[0])
        elif i==len(p)-1:o.append(p[-1]+n[-1]*d[-1])
        else:
            A=np.array([n[i-1],n[i]]);b=np.array([n[i-1]@p[i]+d[i-1],n[i]@p[i]+d[i]]);o.append(np.linalg.solve(A,b) if abs(np.linalg.det(A))>1e-3 else p[i]+n[i]*d[i])
    return np.array(o)
def cabina(pts,y0,y1,lean,fin,yw,m,mi='interno',r=.07,barre=(),guarn='gomma',sp=.05,passo=.8,fori={}):
    """facce piane; lean = spostamento in alto per lato (+ fuori); fin[i] = [(m0,m1)...] in metri lungo il lato"""
    p=np.asarray(pts,float);t=scost(p,lean);Ws=[]
    for i in range(len(p)-1):
        W=Piano(p[i],p[i+1],t[i],t[i+1],y0,y1);Ws.append(W);f=[]
        for a,b in fin.get(i,[]):
            a=a if a>=0 else W.L+a;b=b if b>0 else W.L+b;f.append(Polygon([(a,yw[0]),(b,yw[0]),(b,yw[1]),(a,yw[1])]).buffer(-r,join_style=2).buffer(r,quad_segs=3 if not bk.LOD else 1))
        parete(W,sbox(0,y0,W.L,y1),f,m,mi,sp,passo,guarn=guarn,barre=barre,fori=fori.get(i,()))
    return Ws,t
def simm(l): l=[tuple(a) for a in l];return l+[(x,-z) for x,z in l[::-1]]
def piastra(pts,y,sp,m,msotto='soffitto',r=.25,bev=.03,bomb=0): # tetto piatto stondato
    pg=Polygon(pts).buffer(-r).buffer(r,quad_segs=5 if not bk.LOD else 1);extr(Polygon([(z,x) for x,z in pg.exterior.coords]),(0,y,0),(0,0,1),(1,0,0),sp,m,bev,msotto);return pg
# ---------- accessori ----------
def salvagente(c,ax,R=.36,r=.062): torus(c,ax,R,r,'arancio',26,8,'bianco')
def zattera(c,l=1.9,w=1.15,h=.38,ry=0,str_=2):
    R=rot(ry);c=np.asarray(c,float)
    if bk.LOD:box(c+A3(0,h/2,0),(l/2,h/2,w/2),'rosso',R,'xXYzZ');return
    o=rr(w,l,.2);fo=rr(w-.62,l-.62,.12)
    lob=unary_union([o.buffer(-.03)]+[Point(s*(w/2-.16),y).buffer(.18,quad_segs=2) for s in(-1,1) for y in np.linspace(-l/2+.2,l/2-.2,5)]).difference(fo).simplify(.012)
    for k in range(str_):extr(lob,c+A3(0,k*h/str_,0),R[:,2],R[:,0],h/str_-.02,'rosso',.025)
    q=np.array(LineString(o.buffer(.03).exterior.coords).segmentize(.15).coords)[:-1,:2];per=np.arange(len(q));yy=h*.62-.09*np.abs(np.sin(per*np.pi/5.))
    tube(c+q[:,:1]*R[:,2]+q[:,1:2]*R[:,0]+np.c_[0*yy,yy,0*yy],.013,'corda',3,close=True)
def sedia(c,ry,m='sedile',n=1,w=.44):
    R=rot(ry);c=np.asarray(c,float)
    for k in range(n):
        p=c+R[:,2]*(k-(n-1)/2)*w
        rbox(p+R@A3(0,.42,0),(.2,.025,w*.46),m,R,.06,.012);RB=R@rot(0,.16);rbox(p+R@A3(-.235,.70,0),(.02,.27,w*.45),m,RB,.015,.01)
        if k in(0,n-1):box(p+R@A3(0,.2,0),(.13,.2,.018),'grigios',R,'xXzZ')
    if not bk.LOD:tube([c+R@A3(-.29,.97,-n*w/2+.05),c+R@A3(-.3,1.03,-n*w/2+.12),c+R@A3(-.3,1.03,n*w/2-.12),c+R@A3(-.29,.97,n*w/2-.05)],.013,'inox',5)
def bitta(c,m='nero',h=.26,r=.055):
    c=np.asarray(c,float);box(c+A3(0,.012,0),(.2,.012,.09),m)
    for s in(-.1,.1):tube([c+A3(s,0,0),c+A3(s,h,0)],r,m,8);tube([c+A3(s,h-.05,0),c+A3(s,h,0)],r*1.35,m,8)
def pinna(W,q,y0,h=.36,sp=.1,l=.13):   # parabordo a cuneo nero
    if bk.LOD:return
    a=W.P([q-l,q+l,q-l*.55,q+l*.55],[y0,y0,y0+h,y0+h],0);n=W.N([q],[y0])[0];b=a+n*np.array([[sp],[sp],[.02],[.02]]);
    quad(b[0],b[1],b[3],b[2],'gomma',n);quad(a[0],b[0],b[2],a[2],'gomma',a[0]-a[1]);quad(a[1],b[1],b[3],a[3],'gomma',a[1]-a[0]);quad(b[2],b[3],a[3],a[2],'gomma',(0,1,0))
def nervatura(W,q,y0,y1,l=.34,m='lato',sp=.025): # costola triangolare della murata
    if bk.LOD:return
    p0,p1=W.P([q,q],[y0,y1],.0);n=W.N([q],[y0])[0];t=nrm(W.P([q+.05],[y0])[0]-W.P([q-.05],[y0])[0]);b=p0+n*.16
    for s in(-1,1):
        o=t*sp*s;quad(p0+o,b+o,p1+n*.02+o,p1+o,m,t*s)
    quad(b-t*sp,b+t*sp,p1+n*.02+t*sp,p1+n*.02-t*sp,m,n)
def ringhiera(P,h,m='bianco',mt=None,n=3,passo=.7,r=.018):
    P=np.asarray(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];f=lambda s:np.c_[[np.interp(s,t,P[:,i]) for i in range(3)]].T
    if bk.LOD:tube(P+A3(0,h,0),.03,mt or m,3);return
    for k in range(1,n+1):tube(P+A3(0,h*k/n,0),r if k<n else r*1.45,(mt or m) if k==n else m,6)
    for s in np.linspace(0,t[-1],max(2,int(t[-1]/passo)+1)):p=f(np.array([s]))[0];tube([p,p+A3(0,h,0)],r,m,6,cap=False)
def matassa(W,q,y,l=.62,off=.03): # cima appesa alla murata
    if bk.LOD:return
    for k in range(4):
        d=.05+.028*k;a=np.linspace(0,1,9);qq=q-d*np.cos(np.pi*a)*1.;yy=y-(l+.05*(k%2))*np.sin(np.pi*a)**.7;tube(W.P(qq,yy,off+.012*k),.014,'corda',5,cap=False)
    tube(W.P([q-.16,q+.16],[y,y],off+.03),.03,'corda',6)
def faro(c,ax=(1,0,0),r=.11,m='bianco'):
    c=np.asarray(c,float);ax=nrm(ax);tube([c-ax*.14,c-ax*.1,c],r*.75,m,12,r2=r);disco(c+ax*.004,ax,r*.88,'luce',14);tube([c-ax*.07-A3(0,.22,0),c-ax*.07],.02,'grigios',5)
def fanale(c,m='luce',b='nero'): 
    c=np.asarray(c,float);tube([c,c+A3(0,.05,0)],.05,b,8);tube([c+A3(0,.05,0),c+A3(0,.14,0)],.042,m,8);tube([c+A3(0,.14,0),c+A3(0,.17,0)],.05,b,8)
def antenna(c,h,r=.012,m='bianco'): 
    if not bk.LOD:tube([c,np.asarray(c,float)+A3(0,h,0)],r,m,5,r2=r*.4)
def radar(c,l=1.6,nome='radar',piede=.28):
    c=np.asarray(c,float);tube([c,c+A3(0,piede,0)],.11,'bianco',10,r2=.09);rbox(c+A3(0,piede+.08,0),(.16,.09,.13),'bianco')
    p=c+A3(0,piede+.19,0)
    if bk.LOD:box(p+A3(0,.05,0),(.05,.05,l/2),'bianco');return p
    with nodo(nome):tube([p,p+A3(0,.06,0)],.05,'grigio',8);rbox(p+A3(0,.12,0),(.055,.06,l/2),'bianco',None,.03);box(p+A3(.057,.12,0),(.003,.028,l/2-.06),'grigios')
    return p
def plancia(x,y,w,ry=0):   # consolle, timone, leve e sedile
    box((x+.18,y+.5,0),(.24,.5,w),'grigios');R=rot(0,.35);box((x+.12,y+1.05,0),(.3,.03,w),'nero',R)
    for z in(-w*.55,w*.5):box((x+.17,y+1.13,z),(.12,.004,.17),'schermo',R)
    torus((x-.2,y+.98,-.05),(-1,.45,0),.23,.018,'nero',18,6);tube([(x-.2,y+.98,-.05),(x+.05,y+.88,-.05)],.03,'inox',6)
    for a in range(3):
        d=rot(0,-.42)@A3(0,np.cos(a*2.1)*.22,np.sin(a*2.1)*.22);tube([A3(x-.2,y+.98,-.05),A3(x-.2,y+.98,-.05)+d],.012,'inox',5)
    for z in(.3,.38):tube([(x,y+1.05,z),(x-.05,y+1.22,z)],.012,'inox',5);tube([(x-.05,y+1.2,z),(x-.055,y+1.25,z)],.025,'nero',6)
    tube([(x-.85,y,0),(x-.85,y+.55,0)],.05,'grigios',8);rbox((x-.85,y+.6,0),(.22,.05,.23),'nero');rbox((x-1.07,y+.92,0),(.04,.3,.21),'nero',rot(0,.1),.03)
def elica(x,y,r=.42,xt=None):
    c=A3(x,y,0);tube([c+A3(1.8,.12,0),c],.045,'inox',8);
    if bk.LOD:return
    with nodo('elica'):
        tube([c+A3(-.14,0,0),c+A3(.1,0,0)],.05,'bronzo',10,r2=.085)
        for k in range(4):
            a=k*np.pi/2;u=np.linspace(.12,1,6);wd=.17*np.sin(np.pi*np.clip(u,.0,.97))**.6+.02;P=[]
            for s in(-1,1):
                tw=.95-.55*u;P.append(np.c_[s*wd*np.sin(tw),u*r*np.cos(a)-s*wd*np.cos(tw)*np.sin(a),u*r*np.sin(a)+s*wd*np.cos(tw)*np.cos(a)])
            P=np.array(P)+c;grid(P+A3(.006,0,0),'bronzo',ref=(1,0,0));grid(P-A3(.006,0,0),'bronzo',ref=(-1,0,0))
def timone(x,y0,y1,l=.62):
    def f():extr(Polygon([(-l*.7,y0),(l*.3,y0),(l*.3,y1),(-l*.55,y1)]),(x,0,-.025),(1,0,0),(0,1,0),.05,'antiv',.012);tube([(x,y1,0),(x,y1+.45,0)],.04,'inox',6)
    if bk.LOD:f()
    else:
        with nodo('timone'):f()
def cancello(sg,W,x0,x1,y0,y1,lato):  # cancelletto scorrevole
    def f():
        q0,q1=sorted((sg*x0,sg*x1));parete(W2,sbox(q0-.03,y0+.12,q1+.03,y1),(),'bianco','bianco',.03,2);tube(W2.P([q0,q1],[y1,y1],-.015),.026,'inox',7)
        if not bk.LOD:
            for a in(.25,.5,.75):tube(W2.P([q0+.05,q1-.05],[y0+.12+(y1-y0-.12)*a]*2,.012),.012,'inox',5)
    W2=Fianco(lambda x:W.wf(x)-.1,sg)
    if bk.LOD:f()
    else:
        with nodo('cancello_'+lato):f()
def soglia(c,sg,x0,x1,y,off=.0): # gradino giallo e nero
    w=lambda x:c.wx(x)-.03+off
    r=REG['soglia'];P=np.array([[(x,y+.012,sg*(w(x)-.36)) for x in(x0,x1)],[(x,y+.012,sg*(w(x)+.05)) for x in(x0,x1)]]);U=np.array([[(r[0],r[1]),(r[2],r[1])],[(r[0],r[3]),(r[2],r[3])]]);grid(P,'bianco',ref=(0,1,0),UV=U.reshape(-1,2))
    P=np.array([[(x,y+.012,sg*(w(x)+.05)) for x in(x0,x1)],[(x,y-.12,sg*(w(x)+.05)) for x in(x0,x1)]]);grid(P,'bianco',ref=(0,0,sg),UV=U.reshape(-1,2))
def finestre_div(xs,w): return [(a,a+w) for a in xs]
def paratia(x,w,y0,y1,verso,fin=(),porta=None,m='crema',lato=True):
    """parete trasversale; verso=+1 guarda a prua. fin/porta in coordinate z"""
    W=Piano((x,w),(x,-w),(x,w),(x,-w),y0,y1) if verso>0 else Piano((x,-w),(x,w),(x,-w),(x,w),y0,y1);cv=lambda z:(w-z) if verso>0 else (z+w)
    f=[]
    for z0,z1,a,b in fin:q=sorted((cv(z0),cv(z1)));f.append(Polygon([(q[0],a),(q[1],a),(q[1],b),(q[0],b)]).buffer(-.05,join_style=2).buffer(.05,quad_segs=2))
    fo=[]
    if porta:q=sorted((cv(porta[0]),cv(porta[1])));fo=[sbox(q[0],y0-.01,q[1],porta[2])]
    pg=sbox(0,y0,2*w,y1);parete(W,pg,f,m,'interno',.05,1.2,fori=fo)
    return W
def base_atlante(num,led,nome,targa_ve,cr,mw='43'):
    A=Atlante();A.tinte(TINTE);y=1100
    A.scritta('numero',0,y,360,150,num,cr,'#15181a',150);A.scritta('nome',370,y,900,150,nome,cr,'#15181a',150,'BoldItalic')
    def pt(d,w,h):
        for i in range(-1,h//10+1):
            for j in range(w//10+1):d.point((j*10,i*10),fill=(52,30,8))
    A.scritta('led',1280,y,480,110,led,'#0d0b09','#ff9a1e',92,'Bold',pt)
    def car(d,w,h):
        d.rounded_rectangle((4,4,w-5,h-5),w*.08,outline='white',width=int(w*.03));c='white';u=w/100.
        d.ellipse((41*u,14*u,54*u,27*u),fill=c);d.line([(47*u,30*u),(49*u,54*u),(68*u,54*u),(77*u,76*u),(84*u,73*u)],fill=c,width=int(7*u),joint='curve');d.line([(48*u,41*u),(65*u,41*u)],fill=c,width=int(6*u));d.arc((25*u,42*u,67*u,86*u),30,265,fill=c,width=int(6*u))
    A.scritta('carrozzina',1770,y,128,128,'','#1f62b4','#ffffff',10,fn=car);A.scritta('targa',0,y+160,420,84,targa_ve,TINTE['verdes'] if cr!='x' else cr,'#f0eee2',72)
    def gr(d,w,h):
        for i in range(0,h,16):d.rectangle((6,i+3,w-7,i+12),fill=(70,72,70));d.rectangle((6,i+3,w-7,i+5),fill=(30,32,32))
    A.scritta('griglia',430,y+160,120,170,'',cr,'#000000',10,fn=gr)
    def st(d,w,h):
        for i in range(-2,14):a=i*h*.62;d.polygon([(a,h),(a+h*.31,h),(a+h*1.31,0),(a+h,0)],fill=(24,24,22))
    A.scritta('soglia',560,y+160,460,110,'','#dcb321','#000000',10,fn=st)
    A.scritta('avviso',1030,y+160,90,120,'',"#c8201c",'#ffffff',10,fn=lambda d,w,h:[d.rectangle((w*.15,h*(.14+.13*i),w*(.85-.1*(i%3)),h*(.2+.13*i)),fill='white') for i in range(6)])
    A.scritta('targaS',1130,y+160,420,84,targa_ve,cr,'#15181a',60)
    return A
def costruisci(nome,fn,**k):
    """fn costruisce tutto; la seconda passata fa il modello da lontano"""
    bk.g.d.clear();bk.LOD=False;bk.NODE=nome;inf=fn()
    vic=dict(bk.g.d);bk.g.d.clear();bk.LOD=True;bk.NODE=nome+'_lontano';fn();lon=dict(bk.g.d);bk.LOD=False;bk.g.d.clear()
    for (n,m),v in lon.items():
        if m=='vetro':continue
        bk.g.d.setdefault((nome+'_lontano','scritte' if m=='scritte' else 'vernice'),[]).extend(v)
    bk.g.d.update(vic);scrivi(nome+'.glb',bk.g,inf['atlante'],inf['punti'],inf['pivot'],**k)
