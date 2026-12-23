# Vigili del Fuoco di Venezia, sede centrale sul rio di Ca' Foscari: cavana con quattro archi, loggia, ali (stesso riferimento di caf.py)
import re,json
src=open(__file__.replace('vvf.py','caf.py')).read();i=src.index('# ============ PALAZZO: facciata');exec(src[:i])
j=src.index('def camino(');exec(src[j:src.index('\n',j)]);j=src.index('def padiglione(');exec(src[j:src.index('padiglione([S1,S0')]);
TILE.update(scura=3.2,cemento=3.,griglia=1.);SC='scura'
OUT=[(52.78,3.52),(53.14,1.65),(53.58,1.73),(55.44,-4.49),(53.66,-4.98),(53.55,-4.36),(49.11,-5.82),(47.26,.17),(44.04,-.57),(45.78,-6.95),(44.56,-7.28),(42.45,-7.93),(40.82,-1.39),(32.93,-2.65),(33.48,-21.01),(32.34,-55.7),(34.78,-64.5),(37.22,-63.77),(42.44,-62.3),(42.2,-61.52),(47.42,-60.06),(47.65,-60.99),(68.41,-55.43),(69.96,-55.02),(74.85,-54.42),(74.62,-53.79),(95.71,-48.23),(95.59,-47.68),(100.8,-46.22),(101.03,-46.84),(108.8,-44.79),(107.4,-39.65),(94.24,-18.33),(64.16,-26.34),(58.39,-27.9),(49.62,-30.11),(47.07,-30.84),(44.93,-18.99),(44.11,-15.72),(46.99,-14.83),(47.45,-15.92),(55.43,-13.32),(58.7,-26.02),(73.79,-21.77),(76.34,-21.04),(97.87,-15.16),(94.91,-9.26),(91.49,-3.05),(82.84,-5.96),(85.4,-14.76),(80.18,-16.15),(79.95,-15.37),(72.62,-16.87),(71.55,-11.49),(77.33,-10.33),(75.03,-4.65),(72.86,.4),(69.64,9.35),(62.31,7.31),(61.33,5.5),(60.11,5.25),(59.66,5.71),(58.46,3.82),(54.31,6.12)]
INN=[[(60.97,-47.71),(59.68,-42.8),(60.79,-42.48),(58.7,-34.77),(46.38,-38.19),(46.09,-51.32)],[(96.26,-38.38),(86.94,-22.79),(85.05,-23.28),(85.52,-25.15),(70.32,-29.16),(73.35,-40.29),(76.78,-39.32),(77.72,-43.29)]]
MM=Polygon(OUT,INN).buffer(0);a,b=(32.34,-55.7),(33.48,-21.01);MV,LV=frame(a,b)
W_=lambda s,z:tuple((MV@A((s,0,z,1)))[[0,2]])
FR=Polygon([W_(0,.1),W_(LV,.1),W_(LV,-13),W_(0,-13)]);GI_=Polygon([(30,-21.0),(33.48,-21.01),(43.5,-20),(48,-14),(50,2),(30,2)]).intersection(MM);WE=Polygon([(30,-66),(32.34,-55.7),W_(0,-9.5),(44,-60),(44,-66)]).intersection(MM).difference(FR);RE=MM.difference(unary_union([FR,GI_,WE]).buffer(.01))
HF=16.9;HO=12.6;HG_=9.6;YD=-1.6
# ============ corpo generico (ali, corti) ============
def corpi(G,h,rows,m=IN,passo=3.5,salta=lambda p,q:False):
    for g in getattr(G,'geoms',[G]):
        if g.geom_type!='Polygon' or g.area<4:continue
        g=orient(g.simplify(.12),-1)     # esterno orario visto dall'alto (x a destra, z in giu')
        for nr,ring in enumerate([g.exterior]+list(g.interiors)):
            R=list(ring.coords)
            if nr==0:
                a=sum(R[i][0]*R[i+1][1]-R[i+1][0]*R[i][1] for i in range(len(R)-1));R=R if a<0 else R[::-1]
            else:
                a=sum(R[i][0]*R[i+1][1]-R[i+1][0]*R[i][1] for i in range(len(R)-1));R=R if a>0 else R[::-1]
            for p,q in zip(R[:-1],R[1:]):
                if salta(p,q):continue
                L=math.dist(p,q)
                if L<.05:continue
                mid=Point((p[0]+q[0])/2,(p[1]+q[1])/2);n=int(L/passo) if mid.distance(MM.boundary)<.3 else 0
                M,_=frame(p,q)
                def f():
                    global HOL
                    for (y0,ys,k,hw) in rows:
                        for i in range(n):
                            x=(i+.5)*L/n;g_=luce_(k,x,y0,ys,hw);HOL.append(g_);estr(B,P,g_.buffer(.13,join_style=2,mitre_limit=2).difference(g_),0,.05);ps=list(orient(g_).exterior.coords);B.grid(IN,[[(u,v,z) for u,v in ps] for z in(.05,-.2)],crease=45);x0,yy0,x1,y1=g_.bounds;B.poly('finestra',ps[:-1],fr=lambda u,v:(u,v,-.2),uv=lambda u,v:((u-x0)/(x1-x0),1-(v-yy0)/(y1-yy0)))
                    muro(B,m,sbox(0,YD if n else 0,L,h),cell=3.);B.sweep(P,[(0,0),(L,0)],[(0,h-.3),(.12,h-.24),(.32,h-.05),(.32,h),(-.2,h+.02)],size=9)
                B.at(M,f)
        g=orient(g);B.poly('coppi',list(g.exterior.coords)[:-1],[list(r.coords)[:-1] for r in g.interiors],fr=lambda u,v:(u,h+.02,v),to=(50,99,-30))
tra=lambda p,q,a,b:math.dist(p,a)+math.dist(q,b)<1.5 or math.dist(p,b)+math.dist(q,a)<1.5
RW=[(1.2,3.0,'r',.45),(5.3,7.4,'r',.45),(9.0,10.9,'r',.45)]
corpi(RE,HO,RW)
corpi(GI_,HG_,[(1.0,2.5,'r',.42),(5.6,7.6,'r',.45)],'giallo',2.7)
# ============ ala a ovest: intonaco, finestra ad arco col balconcino (foto 3) ============
WA_,WB_=(34.78,-64.5),(32.34,-55.7)
corpi(WE,HF,RW+[(12.6,15.2,'r',.45)],salta=lambda p,q:tra(p,q,WA_,WB_))
MO,LO=frame(WA_,WB_)
def bal2(x0,x1,y,sp,mens):   # balaustra coi balaustri panciuti
    B.box(P,x0,x1,y-.28,y,0,sp,skip='b');B.box(P,x0-.06,x1+.06,y-.08,y+.02,0,sp+.06,skip='b');B.box(P,x0,x1,y+.88,y+1.04,sp-.30,sp+.02);n=len(mens)-1
    for i,x in enumerate(mens):
        B.box(P,x-.2,x+.2,y,y+.9,sp-.29,sp,skip='du');B.box(P,x-.22,x+.22,y-.92,y-.28,0,sp-.12,skip='bu');B.box(P,x-.22,x+.22,y-.5,y-.28,sp-.13,sp+.02,skip='bu')
    for a_,b_ in zip(mens[:-1],mens[1:]):
        k=max(2,round((b_-a_-.4)/.29))
        for i in range(k):D.lathe(P,a_+.2+(b_-a_-.4)*(i+.5)/k,sp-.14,[(.075,y+.02),(.05,y+.1),(.105,y+.3),(.10,y+.38),(.04,y+.66),(.075,y+.78),(.08,y+.88)],7)
    for x in(x0+.14,x1-.14):
        for i in range(2):D.lathe(P,x,.18+i*.27,[(.075,y+.02),(.05,y+.1),(.105,y+.3),(.10,y+.38),(.04,y+.66),(.075,y+.78),(.08,y+.88)],7)
        B.box(P,x-.14,x+.14,y+.88,y+1.04,0,sp-.3,skip='bf')
def ovest():
    global HOL
    c=LO/2
    for u in(-2.3,2.3):
        fin(B,'r',c+u,1.7,4.6,.72,w=.22,d=.08,cross=False);B.box('tapparella',c+u-.72,c+u+.72,1.7,4.6,-.2,-.1,skip='b');fin(B,'o',c+u,6.5,9.3,.72,w=.26,d=.10,sill=False);fin(B,'r',c+u,12.5,15.1,.66,w=.2,d=.08,sill=False)
        bal2(c+u-1.15,c+u+1.15,6.3,.55,[c+u-.95,c+u+.95]);bal2(c+u-1.15,c+u+1.15,12.3,.55,[c+u-.95,c+u+.95])
    muro(B,IN,sbox(0,YD,LO,HF),cell=1.2);B.box(P,0,LO,YD,.9,0,.12,skip='bd')
    for y in(4.9,6.0,8.9,12.0):B.box(P,0,LO,y,y+.24,0,.05,skip='b')
    B.sweep(P,[(0,0),(LO,0)],CORN,size=3)
CORN=[(0,HF-1.1),(.10,HF-1.05),(.10,HF-.8),(.2,HF-.72),(.2,HF-.5),(.5,HF-.42),(.5,HF-.24),(.66,HF-.05),(.66,HF),(-.4,HF+.05)]
B.at(MO,ovest)
# ============ facciata della cavana ============
Q0,BA=1.3,(LV-2.6)/15;ARC=[6.2,12.85,19.4,29.3];RI,RO=2.55,3.22;YSP=.95
def cavana():
    global HOL
    # archi: buchi nel muro di pietra scura
    H4=[Polygon([(c-RI,-3),(c+RI,-3)]+[(c+RI*math.cos(t),YSP+RI*math.sin(t)) for t in np.linspace(0,math.pi,25)]) for c in ARC];HOL+=H4
    muro(B,SC,sbox(Q0,YD,LV-Q0,6.1),cell=.8)
    for c in ARC:
        # ghiera chiara con la modanatura, piedritti e sottarco
        t=np.linspace(0,math.pi,25);O=lambda r:[(c+r,YD)]+[(c+r*math.cos(a),YSP+r*math.sin(a)) for a in t]+[(c-r,YD)]
        lim=lambda L:[(min(max(x,c-3.3),c+3.3),y) for x,y in L]
        B.grid(P,[[(x,y,z) for x,y in O(r)] for r,z in((RO,0),(RO,.18),(RO-.10,.22),(RO-.20,.15),(RI+.08,.12),(RI,.09),(RI,-.0))],flip=False,crease=35,size=1.2)
        B.grid('soffio',[[(x,y,z) for x,y in O(RI)] for z in(0,-.55,-1.1)],flip=False,crease=60,to=(c,.4,-.5) if 0 else None,size=1.2)
        # chiave a voluta
        pr=[(.10,YSP+RI-.28),(.36,YSP+RI-.24),(.46,YSP+RI-.06),(.36,YSP+RI+.12),(.32,YSP+RI+.35),(.48,YSP+RI+.55),(.56,YSP+RI+.78),(.50,YSP+RI+.92),(.10,YSP+RI+.95)]
        for q,w in(((-.34),.68),):
            B.grid(P,[[(c+k,y,z) for k in(-.30,.30)] for z,y in pr],crease=50);[B.poly(P,[(z,y) for z,y in pr],fr=lambda u,v:(c+k,v,u),flip=k>0) for k in(-.30,.30)]
        B.box(P,c-.46,c+.46,YSP+RI+.95,YSP+RI+1.12,0,.66,skip='b')
        for k in(-.2,.2):
            D.tube(P,[(c+k+.10*math.cos(a)*(1-a/9),YSP+RI+.68+.13*math.sin(a)*(1-a/9),.58) for a in np.linspace(0,7,14)],.035,5);D.tube(P,[(c+k+.09*math.cos(a)*(1-a/9),YSP+RI-.05+.11*math.sin(a)*(1-a/9),.46) for a in np.linspace(0,7,14)],.03,5)
    B.lathe('arancio',ARC[1]+.15,.4,[(.10,YSP+RI+1.12),(.10,YSP+RI+1.32),(.06,YSP+RI+1.40),(0,YSP+RI+1.42)],8)
    # cantonali di bugne lisce, fascia, cornici
    for x0,x1 in((0,Q0),(LV-Q0,LV)):
        for i in range(34):
            y=YD+i*.55
            if y<HF-1.2:B.box(P,x0,x1,y,min(y+.53,HF-1.1),-.05,.14,skip='bd',size=3)
        B.quad(SC,(x0,YD,.10),(x1,YD,.10),(x1,HF-1,.10),(x0,HF-1,.10))
    B.box(P,Q0,LV-Q0,4.45,4.78,0,.10,skip='b',size=2)
    XM=[Q0+.12+(LV-2*Q0-.24)*i/15 for i in range(16)];bal2(Q0-.1,LV-Q0+.1,6.3,1.05,XM)
    for i in range(15):
        x=Q0+BA*(i+.5);cieca=i in(2,5)
        fin(B,'o',x,6.35,9.9,.60,w=.24,d=.09,sill=False);g=luce_('r',x,12.75,15.2,.58);HOL.append(g)
        ps=list(orient(g).exterior.coords);B.grid(P,[[(u,v,z) for u,v in ps] for z in(.0,-.5)],crease=45);B.poly('finestra2',ps[:-1],fr=lambda u,v:(u,v,-.5),uv=lambda u,v:((u-x+.58)/1.16,1-(v-12.75)/2.45));estr(B,P,g.buffer(.24,join_style=2,mitre_limit=2).difference(g),0,.06)
        if cieca:B.poly(IN,list(luce_('o',x,6.35,9.9,.60).exterior.coords)[:-1],fr=lambda u,v:(u,v,-.30),to=(x,8,9))
    muro(B,IN,sbox(Q0,6.1,LV-Q0,HF-.6),cell=.9)
    B.box(P,Q0,LV-Q0,11.55,11.85,0,.06,skip='b',size=2);B.box(P,Q0,LV-Q0,12.45,12.72,0,.10,skip='b',size=2);B.sweep(P,[(0,0),(LV,0)],CORN,size=2.5)
    # grata a ventaglio sul balcone
    x=Q0+BA*8
    for a in np.linspace(-.1,math.pi/2+.1,11):D.tube('ferro',[(x,7.3,.3),(x+.0,7.3+1.7*math.sin(a),.3+1.7*math.cos(a))],.014,3)
    for r in(.6,1.15,1.6):D.tube('ferro',[(x,7.3+r*math.sin(a),.3+r*math.cos(a)) for a in np.linspace(0,math.pi/2,8)],.014,3)
    D.tube('ferro',[(Q0+.25,4.3,.14),(Q0+.25,-1.2,.14)],.03,4)
B.at(MV,cavana)
# ============ interno della cavana (foto 1, 3 e 4) ============
D0,D1,YC=1.1,10.6,5.35;S0_,S1_=2.6,LV-2.0
MURI=[9.52,16.12,24.35]
def dentro():
    N='cavana'
    q=lambda a,b,c,d,to,m=N:B.quad(m,a,b,c,d,to=to,size=1.3)
    mid=(LV/2,2,-6)
    q((S0_,YD,-D0),(S0_,YD,-D1-2.6),(S0_,YC,-D1-2.6),(S0_,YC,-D0),mid);q((S1_,YD,-D0),(S1_,YD,-D1-2.6),(S1_,YC,-D1-2.6),(S1_,YC,-D0),mid);q((S0_,0,-D1-2.4),(S1_,0,-D1-2.4),(S1_,YC,-D1-2.4),(S0_,YC,-D1-2.4),mid);q((S0_,YC,-D0),(S1_,YC,-D0),(S1_,YC,-D1-2.6),(S0_,YC,-D1-2.6),mid)
    # facciata vista da dentro
    g=sbox(S0_,YD,S1_,YC).difference(unary_union([Polygon([(c-RI,-3),(c+RI,-3)]+[(c+RI*math.cos(t),YSP+RI*math.sin(t)) for t in np.linspace(0,math.pi,25)]) for c in ARC]));
    for h in getattr(g,'geoms',[g]):h=orient(h);B.poly(N,list(h.exterior.coords)[:-1],fr=lambda u,v:(u,v,-D0),flip=True,cell=1.1)
    # setti con due archi verso la campata accanto
    for s in MURI:
        g=sbox(D0,YD,D1+2.4,YC)
        for c in(3.4,8.0):g=g.difference(Polygon([(c-1.75,-3),(c+1.75,-3)]+[(c+1.75*math.cos(t),2.3+1.75*math.sin(t)) for t in np.linspace(0,math.pi,17)]))
        g=orient(g);e=list(g.exterior.coords);
        for x,sx in((s-.32,-1),(s+.32,1)):B.poly(N,e[:-1],fr=lambda u,v:(x,v,-u),to=(x+sx*50,2,-6),cell=1.1)
        B.grid(N,[[(x,v,-u) for u,v in e] for x in(s-.32,s+.32)],crease=45,flip=False,size=1.3)
    for z in(-3.4,-5.7,-8.0,-10.4):B.box(N,S0_,S1_,YC-.32,YC,z-.16,z+.16,skip='ulr',size=2)
    # banchina di cemento in fondo, passerelle di grigliato, pali
    B.box('cemento',S0_,S1_,YD,.02,-D1-2.5,-D1,skip='bdlr',size=1.6)
    for x0,x1 in PASS:
        B.box('griglia',x0,x1,-.02,.05,-D1,-2.0,skip='u');B.grid('griglia',[[(x,.055,z) for x in(x0,x1)] for z in(-2.0,-D1)],[[(x,z) for x in(x0,x1)] for z in(-2.0,-D1)],to=(x0,9,-5))
        for z in(-2.4,-5.0,-7.8):
            for x in(x0+.08,x1-.08):B.lathe('palo',x,z,[(.06,-1.9),(.06,0)],6)
    for x,z in((4.9,-2.3),(7.9,-2.6),(11.2,-2.3),(14.6,-2.5),(27.6,-2.4),(31.0,-2.6),(18.0,-2.4),(21.0,-2.4)):B.lathe('grigio',x,z,[(.055,-1.9),(.055,3.4),(0,3.42)],7)
    for x in(6.2,12.85,19.4,29.3):B.box('lampada',x-.55,x+.55,YC-.42,YC-.34,-6.9,-6.7);
    for x,w in((5.2,1.6),(20.4,1.8)):B.box('legno',x-w/2,x+w/2,.02,2.3,-D1-2.42,-D1-2.34,skip='b')
    NAV.append(1)
PASS=[(S0_,3.55),(MURI[1]+.32,MURI[1]+1.25),(MURI[2]+.32,MURI[2]+1.3)];NAV=[]
B.at(MV,dentro)
# tetto della facciata (a padiglione basso) e muri del blocco sul resto
padiglione([W_(0,-13),W_(0,0),W_(LV,0),W_(LV,-13)],HF,2.6,ov=.5)
for p,q in((W_(LV,0),W_(LV,-13)),(W_(LV,-13),W_(0,-13)),(W_(0,-13),W_(0,0))):
    M,L=frame(p,q);B.at(M,lambda:B.poly(IN,[(0,8),(L,8),(L,HF-.05),(0,HF-.05)],fr=lambda u,v:(u,v,0),size=3))
for s,z in((5,-8),(15,-9),(28,-8)):x,y=W_(s,z);camino(x,y,HF+.6,2.4)
if __name__=='__main__':
    RB=finish(B,3.6,dict(scura=1.4,finestra=9,finestra2=9,ferro=9,grigio=99,coppi=30,intonaco=4,giallo=4));RD=finish(D,9)
    for nm,R in(('base',RB),('det',RD)):print(nm,{m:len(d['F']) for m,d in R.items()},sum(len(d['F']) for d in R.values()))
    for R_ in(RB,):   # riga netta del colore a 2,45 m
        d=R_['cavana'];V,F,N,U=d['V'],d['F'],d['N'],d['U'];h=2.45;v=V[F];nn=N[F];uv=U[F];o=[]
        for t,n_,u_ in zip(v,nn,uv):
            for sg in(1,-1):
                pts=[]
                for i in range(3):
                    a_,b_=t[i],t[(i+1)%3];da,db=(a_[1]-h)*sg,(b_[1]-h)*sg
                    if da>=0:pts.append((a_,n_[i],u_[i]))
                    if da*db<0:k=da/(da-db);pts.append((a_+(b_-a_)*k,n_[i],u_[i]+(u_[(i+1)%3]-u_[i])*k))
                for i in range(1,len(pts)-1):o+=[(q[0]+A((0,.0,0)),q[1],q[2],sg) for q in(pts[0],pts[i],pts[i+1])]
        d['V']=A([q[0] for q in o]);d['N']=A([q[1] for q in o]);d['U']=A([q[2] for q in o]);d['sg']=A([q[3] for q in o]);d['F']=np.arange(len(o)).reshape(-1,3)
    body=src[src.index('def bake('):src.index("if __name__=='__main__':")];exec(body);bake([RB,RD])
    k=src[src.index('    def matt('):src.index("    tx=dict(")];exec('\n'.join(l[4:] for l in k.split('\n')))
    def scura(N=512):
        a=tex.marble(N,N,7,(150,144,136),(108,104,98),.5,5);R=np.random.RandomState(6);hh=N//6;J=np.zeros((N,N),np.float32)
        for r in range(6):
            xs=sorted([(R.randint(0,30)+k*N//3+(r%2)*N//6)%N for k in range(3)]);J[r*hh:r*hh+3]=1
            for i,x in enumerate(xs):J[r*hh:(r+1)*hh,x:x+3]=1
            for i in range(3):
                x0,x1=xs[i],xs[(i+1)%3];f=R.uniform(.84,1.12)
                if x1>x0:a[r*hh:(r+1)*hh,x0:x1]*=f
                else:a[r*hh:(r+1)*hh,x0:]*=f;a[r*hh:(r+1)*hh,:x1]*=f
        return a*(1-.30*J)[...,None]*(.86+.28*tex.noise(N,N,30,4,3))[...,None]
    def cav(N=512):return np.array((232,230,222),np.float32)*(.90+.16*tex.noise(N,N,4,13,6))[...,None]
    def grig(N=128):
        a=np.ones((N,N,3),np.float32)*(46,52,40)
        for i in range(0,N,16):a[i:i+4]=(136,140,106);a[:,i:i+3]=(120,126,96)
        return a
    f=finestra();f2=f.copy();mk=(np.abs(f-A((74,34,24))).sum(2)<60);f1=f.copy();f1[mk]=(226,224,216);f2[mk]=(140,74,40);f1=f1*.9+16
    tx=dict(pietra=Wb(tex.stone(),78),scura=Wb(scura(),80),intonaco=Wb(np.array((246,244,238),np.float32)*(.92+.14*tex.noise(512,512,4,3,6))[...,None],76),coppi=Wb(tex.coppi(),80),mattoni=Wb(matt((176,104,78)),76),finestra=Wb(f1,86),finestra2=Wb(f2,86),vetro=Wb(v,80),cavana=Wb(cav(),76),cemento=Wb(tex.marble(256,256,9,(158,152,140),(110,106,98),.5,5),76),griglia=Wb(grig(),86))
    col=dict(legno=(.16,.09,.05),ferro=(.02,.021,.022),scuro=(.012,.012,.013),grigio=(.34,.35,.35),palo=(.20,.19,.17),tapparella=(.62,.25,.05),arancio=(.95,.30,.03),lampada=(1,1,.94))
    AL=dict(giallo='intonaco',soffio='pietra')
    ms=[m for m in dict.fromkeys(list(RB)+list(RD))];im=list(tx);mats=[]
    for m in ms:
        t=AL.get(m,m);mats.append((m,im.index(t) if t in tx else None,col.get(m,(1,1,1)),dict(doubleSided=m=='coppi')))
    def tint(m,V):
        c=np.ones((len(V),3))
        if m=='giallo':c[:]=(.93,.82,.62)
        if m=='cavana':
            y=V[:,1:2];k=(RB['cavana']['sg'][:,None]<0)*1.;c=c*(1-k)+np.array((.48,.64,.61))*k;k=np.clip((.55-y)/.5,0,1);c=c*(1-k)+np.array((.45,.44,.36))*k
        if m in('pietra','scura','soffio','intonaco'):
            y=V[:,1:2];k=np.clip((.35-y)/.55,0,1);c=c*(1-k)+c*np.array((.62,.50,.32))*k;k=np.clip((-.25-y)/.3,0,1);c=c*(1-k)+np.array((.16,.17,.12))*k
        return c
    def prs(R):
        o=[]
        for m,d in R.items():
            a=np.clip(d['ao']/.80,0,1);a=(.74+.26*a) if m in('intonaco','giallo') else (.50+.50*a**1.1) if m in('pietra','scura','soffio') else (.24+.46*np.clip(a*3.2,0,1)) if m in('cavana','cemento','griglia') else np.ones_like(a) if m=='lampada' else .4+.6*a;c=np.stack([a,a**1.04,a**1.1],1)*tint(m,d['V'])*255;o.append((ms.index(m),d['V'],d['N'],d['U'],np.clip(c,0,255).astype(np.uint8),d['F']))
        return o
    # acqua della cavana, solo per Naviga (nel gioco la disegna il gioco)
    P4=[W_(S0_,.3),W_(S1_,.3),W_(S1_,-D1),W_(S0_,-D1)];V=A([(x,.03,z) for x,z in P4]);mats.append(('acqua',None,(.10,.26,.24),{}))
    nav=[(len(ms),V,np.tile([0,1.,0],(4,1)),None,np.full((4,3),255,np.uint8),np.array([(0,1,2),(0,2,3)]))]
    glb('pompieri.glb',[('base',prs(RB)),('det',prs(RD)),('nav',nav)],mats,[tx[k] for k in im]);print(os.path.getsize('pompieri.glb')/1e6,'MB')
    json.dump(dict(out=[list(p) for p in OUT]),open('vvf.json','w'))
