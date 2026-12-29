from mezzi import *
setta(-11,11,-1.,3.5,2.1)
sheer=lambda x:.72+.50*np.clip((np.asarray(x,float)-0)/10.6,0,1)**1.9+.05*np.clip((-np.asarray(x,float)-6)/4.6,0,1)**2
A=base_atlante('270','4.1  MURANO','270','VE 9270','#eeeee8')
A.scritta('targa',0,1260,420,84,'VE 9270','#2b4e41','#f0eee2',72)
def tinta():
    a,XX,YY=dipingi_lato(A,512,[(lambda x:x*0+.10,'#6a2b20'),(sheer,'#2b4e41')],sheer,.85,chiaro='#f1f1ec',cole=(-4.6,-.9,2.9),seed=21,ruggine=[(2.4,1.25,.45,.05,.6),(.3,1.2,.4,.05,.5),(-6.8,.72,.5,.04,.35),(5.3,.8,.6,.05,.4)])
    k=(XX>8.45+(YY-.2)*.55)&(YY<sheer(XX)-.02)&(YY>.12);a[k]=hexc('#e6e3d6')*(1-.1*rumore(512,2048,30,4)[k][:,None])
    for (rx,w,f) in((9.35,.05,.8),(10.35,.07,.9),(8.95,.04,.5)):
        j=np.clip(1-np.abs(XX-rx-(YY-.5)*.5)/w,0,1)*(YY<sheer(XX))*(YY>.1)*f;a[:]=a*(1-j[...,None])+hexc('#b5661c')*j[...,None]
tinta();dipingi_piano(A,'tetto',520,280,'#dcddd9',0,31,.8);dipingi_piano(A,'ponte',810,280,'#8b9090',0,33)
def fn():
    c=cont(-10.65,10.65,1.86,.11,2.3,.60,1.35,2.1)
    liv=[(-.72,cont(-9.0,8.4,1.05,.13,2.,.45,1.05)),(-.5,cont(-9.5,8.8,1.5,.12,2.,.48,1.1)),(-.1,cont(-9.95,9.25,1.70,.11,2.1,.52,1.15)),(.35,cont(-10.3,9.8,1.79,.11,2.2,.56,1.25)),(.8,c)]
    scafo(liv,sheer,mb='bordo',sp=.09,hb=.12)
    dk=.78;fl=.38
    tappo(pezzo(c,2.9,10.65,ins=.02),0,lambda x:sheer(x)-.0,'ponte',bomb=.05);tappo(pezzo(c,-.9,2.9,ins=.06),0,dk,'ponte');tappo(pezzo(c,-8.0,-.9,ins=.2),0,fl,'linoleum')
    tappo(pezzo(c,-10.65,-8.0,ins=.02),0,lambda x:sheer(x)+.0,'tetto',bomb=.02)
    # parabordo nero grosso a prua
    L,_=c.loop(.03);n=len(c.x);S=L[:n];S=S[S[:,0]>7.6];p=np.vstack([S,(S*[1,-1])[::-1][1:]]);yy=sheer(p[:,0])+.10+.03*np.clip((p[:,0]-8)/2,0,1);r=.13*np.clip((p[:,0]-7.4)/.9,.25,1);Q=np.c_[p[:,0],yy,p[:,1]];t_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];T_=np.linspace(0,t_[-1],44);import scipy.ndimage as sn;Q=np.c_[[sn.gaussian_filter1d(np.interp(T_,t_,Q[:,i]),1.3,mode='nearest') for i in range(3)]].T;r=np.interp(T_,t_,r);tube(Q,r,'gomma',10 if not bk.LOD else 8)
    wc=lambda x:c.wx(x)-.13;top=1.98
    for sg,lt in((1,'dx'),(-1,'sx')):
        q=lambda x:sg*x;W=Fianco(wc,sg)
        # murate della passerella
        for x0,x1 in((1.55,2.95),(-.9,.15)):
            xs=np.linspace(x0,x1,5);parete(W,px(sg,[(a,sheer(a)-.02) for a in xs]+[(a,top) for a in xs[::-1]]),(),'lato','bianco',.05,.6);tube(W.P(q(xs),xs*0+top,-.025),.03,'bianco',7)
        cancello(sg,W,.15,1.55,dk,1.92,lt);soglia(c,sg,.15,1.55,dk+.012,-.06)
        for a in(2.55,1.62,.1,-.6):nervatura(W,q(a),sheer(a),1.75,m='bianco')
        for a in(1.95,-.3):matassa(W,q(a),1.9,.62,.05)
        def tq(a,b,y0,y1,r,off=.012,V=W): qa,qb=sorted((q(a),q(b)));targa(V,qa,qb,y0,y1,r,off)
        tq(2.72,2.9,1.45,1.7,'carrozzina');tq(2.12,2.36,1.02,1.4,'griglia');tq(-.86,-.62,1.0,1.38,'griglia')
        # cabina di poppa: fianco inclinato con le finestre grandi, ala obliqua a poppa
        wa=lambda x:c.wx(x)-.15;le=lambda y:np.clip(np.asarray(y,float)-1.1,0,9)*.13;Wa=Fianco(wa,sg,le);yt=2.36;b0=lambda x:sheer(x)-.02
        xs=np.linspace(-8.9,-.9,14);f=lambda t:(-9.35+1.05*np.sin(t),2.36-.0*t)
        pg=[(a,b0(a)) for a in xs]+[(-.9,yt),(-9.25,yt)]+[(-8.72,2.12),(-8.05,1.02),(-8.45,.93),(-8.9,.92)]
        W_=(1.42,1.42,1.18,1.18,1.0);x=-7.55;F=[]
        for w in W_:F.append(finx(sg,x,x+w,1.18,2.12,.09));x+=w+.1
        parete(Wa,px(sg,pg),F,'lato','interno',.05,.55,(1.1,2.2),barre=(.42,));lamina(Wa,px(sg,[(-8,fl),(-.9,fl),(-.9,.95),(-8,.95)]),'interno',-.06,1.2,(),True)
        xs=np.linspace(-9.1,-.9,16);grid(np.array([np.c_[xs,sheer(xs)+.004,sg*(c.wx(xs)-d)] for d in(.24,.0)]),'ponte',ref=(0,1,0))
        tq(-9.05,-8.0,.30,.52,'targa',.05,Fianco(lambda x:c.wx(x)-.055,sg))
        for a in(-1.6,-4.1,-7.7,4.6,6.6):pinna(Fianco(lambda x:c.wx(x)-.02,sg),q(a),sheer(a),.3)
        tq(8.98,9.88,.36,.74,'numero',.012,Fianco(lambda x:np.interp(x,liv[3][1].x,liv[3][1].w)*.55+np.interp(x,c.x,c.w)*.45+.035,sg))
        # corrimano sul tetto di prua
        tube(np.array([(3.2,2.2,sg*1.2),(3.25,2.42,sg*1.2),(5.4,2.40,sg*1.05),(6.3,2.37,sg*.8),(6.35,2.2,sg*.8)]),.014,'inox',5)
        bitta((8.75,sheer(8.75)+.03,sg*.52),h=.24);bitta((-9.75,sheer(-9.75),sg*.75))
    # tuga di prua
    p=simm([(2.9,1.68),(5.0,1.60),(6.7,1.30),(7.9,.72)]);yb=.82
    w5=lambda *a:list(a);cabina(p,yb,1.02,0,{},(0,1),'bianco',passo=.8)
    Wf,t=cabina(p,1.02,2.12,[-.10,-.15,-.30,-.42,-.30,-.15,-.10],{0:w5((.2,.95),(1.08,1.85)),1:w5((.12,.8),(.95,1.6)),2:w5((.28,.95),),3:w5((.12,-.12)),4:w5((-.95,-.28),),5:w5((-1.6,-.95),(-.8,-.12)),6:w5((-1.85,-1.08),(-.95,-.2))},(1.24,1.94),'bianco',guarn='grigio',r=.1)
    pg=Polygon(np.vstack([t]));cx=np.array(pg.exterior.coords)[:-1]
    for i in range(1,5): # tetto bombato grigio a gradoni morbidi
        pass
    ks=[(1,2.12),(1.012,2.15),(.985,2.21),(.90,2.265),(.70,2.32),(.35,2.36),(.0,2.37)]
    P=[];ce=A3(2.9,0);
    for k,y in ks:
        r_=t.copy();r_=np.c_[2.9+(t[:,0]-2.9)*(1-(1-k)*.75),t[:,1]*k];P.append(np.c_[r_[:,0],np.full(len(r_),y),r_[:,1]])
    P=np.array(P);u=np.linspace(0,1,len(t));uu=np.unique(np.r_[u,np.linspace(0,1,22)]);P=np.array([np.c_[[np.interp(uu,u,q_[:,i]) for i in range(3)]].T for q_ in P]);grid(P[:4],'bianco',ref=(0,1,0));grid(P[3:],'ponte',ref=(0,1,0))
    zb=2.12;extr(Polygon([(-1.62,yb),(1.62,yb),(1.55,2.12),(1.1,2.29),(0,2.37),(-1.1,2.29),(-1.55,2.12)]),(2.9,0,0),(0,0,1),(0,1,0),-.04,'bianco')
    # cabina di guida
    g=simm([(2.95,.98),(3.95,.98),(4.55,.72)]);cabina(g,dk if 0 else 2.0,2.38,0,{},(0,1),'bianco');cabina(g,2.38,3.22,[.02,.03,.05,.03,.02],{0:[(.12,-.1)],1:[(.08,-.08)],2:[(.1,-.1)],3:[(.08,-.08)],4:[(.1,-.12)]},(2.44,3.12),'bianco',guarn='grigio')
    paratia(2.95,.98,dk,3.22,-1,[(-.88,-.45,2.1,3.05),(.45,.88,2.1,3.05)],(-.35,.35,2.95),'bianco')
    piastra([(4.95,.85),(4.95,-.85),(4.7,-1.12),(.2,-1.05),(.2,1.05),(4.7,1.12)],3.22,.09,'bianco',r=.1);faro((5.0,3.42,.0),r=.09);faro((5.0,3.42,.2),r=.09);fanale((3.5,3.31,-.98),'lrosso');fanale((3.5,3.31,.98),'lverde')
    for s in(-1,1):tube([(.35,dk,s*.95),(.35,3.23,s*.95)],.028,'bianco',7);tube([(2.0,2.9,s*1.0),(2.0,3.23,s*1.0)],.02,'bianco',5) if 0 else None;rbox((3.5,2.62,s*1.36),(.05,.15,.08),'nero');tube([(3.5,2.62,s*1.0),(3.5,2.62,s*1.3)],.015,'nero',5)
    faro((8.05,1.62,.34),r=.095);faro((8.05,1.62,.12),r=.095);tube([(4.62,2.45,-.2),(4.66,2.85,-.02)],.01,'nero',5)
    # paratie e tetto di poppa
    wa=c.wx(-2.)-.15-.16
    paratia(-.9,wa+.03,fl,2.42,1,[(-1.35,-.5,1.2,2.2),(.5,1.35,1.2,2.2)],(-.42,.42,2.3),'bianco')
    paratia(-8.02,c.wx(-8)-.28,fl,2.42,-1,[(-1.35,-.5,1.05,2.25),(.5,1.35,1.05,2.25)],(-.42,.42,2.3),'interno')
    u=staz(30,.85) if not bk.LOD else staz(12,.85);ct=Contorno(-9.55+9.0*u,(c.wx(-3.)-.22)*sag(u,.10,2.6,.985,3.,3.)*np.where(u<.4,.93+.07*u/.4,1));tetto(ct,2.33,sp=.11,bomb=.12,mb='bianco')
    for x,z in((-6.9,.0),(-4.4,-.45),(-2.6,.4)):zattera((x,2.56,z),2.1,1.35)
    zattera((-9.35,sheer(-9.3)+.10,0),1.3,2.0,.42)
    for s in(-1,1):tube(np.array([(-8.15,1.38,s*1.5),(-8.6,1.38,s*1.47),(-8.85,1.36,s*1.4),(-8.93,1.28,s*1.37),(-8.95,.8,s*1.36)]),.02,'bianco',6)
    box((-1.6,2.62,0),(.3,.08,.3),'grigio');fanale((-9.1,2.52,0));tube([(-.3,3.0,.9),(-.3,3.35,.9)],.02,'bianco',5) if 0 else None
    tube([(1.0,3.3,0),(1.0,4.15,0)],.025,'bianco',7);fanale((1.0,4.15,0));antenna((1.3,3.3,.6),1.2);antenna((1.3,3.3,-.6),.8);radar((2.1,3.3,0),.95,piede=.16)
    if not bk.LOD:
        with nodo('interni'):
            plancia(3.75,1.32,.55)
            box((3.6,1.05,0),(.85,.27,.7),'grigios')
            for i in range(7):
                for s in(-1,1):sedia((-1.6-i*.9,fl,s*1.12),0,n=2,w=.42)
            for i in range(3):
                for s in(-1,1):sedia((3.9+i*.85,.62,s*1.0),0,n=2,w=.4) if i<2 else None
            tappo(pezzo(c,2.95,7.4,ins=.45),0,.84,'linoleum')
            for x in(-1.4,-4.0,-6.6):
                for s in(-1,1):tube([(x,fl,s*.5),(x,2.38,s*.5)],.017,'inox',6,cap=False)
            for x in(-2.6,-5.6):box((x,2.3,0),(.5,.02,.08),'luce')
    for s in(-1,1):sedia((-8.45,sheer(-8.4),s*.75),0,n=2,w=.42)
    elica(-8.55,-.5,.36);timone(-9.25,-.88,-.12,.55)
    return dict(atlante=A.img(),pivot=dict(radar=(2.1,3.3+.35,0),elica=(-8.55,-.5,0),timone=(-9.13,-.12,0),cancello_dx=(.85,dk,wc(.85)),cancello_sx=(.85,dk,-wc(.85))),
      punti=dict(punto_pilota=(2.95,1.32,0),punto_salita_dx=(.85,dk,1.3),punto_salita_sx=(.85,dk,-1.3),punto_scia=(-10.5,0,0),punto_prua=(10.6,0,0),punto_fumo=(-10.4,.35,.7)))
A.tinte(dict(bordo='#a8323a'))
if __name__=='__main__':costruisci('battello',fn)
