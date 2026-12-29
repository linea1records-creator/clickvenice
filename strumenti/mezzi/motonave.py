from mezzi import *
setta(-15.4,15.4,-1.3,8.2,3.)
sheer=lambda x:.72+1.12*np.clip((np.asarray(x,float)-3)/12,0,1)**1.7+.10*np.clip((-np.asarray(x,float)-9)/6,0,1)**2
A=base_atlante('CANALETTO','12  BURANO','CANALETTO','VE 8911','#eeeee8')
dipingi_lato(A,512,[(lambda x:x*0+.14,'#6a2b20'),(sheer,'#2b4e41'),(lambda x:sheer(x)+.10,'#4b7a64')],sheer,.9,chiaro='#f2f2ee',cole=(-13.8,-7.4,-.8,3.4,8.0),seed=41,
  ruggine=[(6.6,2.1,1.0,.10,.75),(6.95,2.0,.9,.06,.7),(7.4,2.1,1.0,.12,.5),(6.2,1.9,.8,.05,.6),(8.1,2.1,.8,.06,.4),(13.6,1.9,.9,.05,.5),(-6.05,1.4,.6,.03,.6),(-13.9,1.5,.7,.06,.6),(1.6,1.4,.5,.05,.5)])
dipingi_piano(A,'tetto',520,280,'#e4e5e0',0,51,.8);dipingi_piano(A,'ponte',810,280,'#5f7a6d',0,53)
def fn():
    c=cont(-15,15,2.8,.07,2.5,.68,1.45,2.05)
    liv=[(-1.0,cont(-13.2,11.6,1.8,.09,2.,.5,1.05)),(-.75,cont(-13.6,12.0,2.4,.08,2.,.52,1.1)),(-.2,cont(-14.2,12.7,2.62,.07,2.2,.6,1.22)),(.35,cont(-14.6,13.5,2.72,.07,2.4,.64,1.35)),(.9,c)]
    scafo(liv,sheer,mb='verdes',sp=.09,hb=.14)
    dk=.80;fl=.62;dp=lambda x:np.maximum(dk,sheer(x)-.02)
    tappo(pezzo(c,3.4,15,ins=.05),0,dp,'ponte');tappo(pezzo(c,-13.8,3.4,ins=.12),0,dk-.02,'linoleum');tappo(pezzo(c,-15,-13.8,ins=.05),0,dk+.05,'ponte')
    wf=lambda x:c.wx(x)-.06;b0=lambda x:sheer(x)-.02
    # murata di prua che scende e si raccorda al fianco
    top=lambda x:np.maximum(1.12,sheer(x)+.06+.72*lin(x,5.3,7.0)-.12*np.clip((np.asarray(x,float)-12)/3,0,1))
    B=coda(c,.05,9.0,1);parete(B,fascia(B,b0,top),(),'lato','bianco',.05,.45);C=np.linspace(B.t[0],B.t[-1],34);tube(B.P(C,top(np.interp(C,B.t,B.p[:,0])),-.025),.035,'bianco',7)
    yt=3.36;ya=3.72;lean=lambda y:np.clip(np.asarray(y,float)-1.6,0,9)*.05
    for sg,lt in((1,'dx'),(-1,'sx')):
        q=lambda x:sg*x;W=Fianco(wf,sg,lean);W0=Fianco(lambda x:c.wx(x)-.05,sg)
        xs=np.linspace(3.4,9.0,20);parete(W0,px(sg,[(a,b0(a)) for a in xs]+[(a,top(a)) for a in xs[::-1]]),(),'lato','bianco',.05,.5);tube(W0.P(q(xs),top(xs),-.02),.035,'corda' if 0 else 'bianco',7)
        def tq(a,b,y0,y1,r,off=.012,V=W0): qa,qb=sorted((q(a),q(b)));targa(V,qa,qb,y0,y1,r,off)
        # nome inclinato lungo la murata
        xa,xb=(9.3,12.7);r=REG['nome'];n=12;xx=np.linspace(xa,xb,n) if sg>0 else np.linspace(xb,xa,n);lo=[W0.P(q(xx),sheer(xx)+d,.015) for d in(.13,.56)];u=np.linspace(r[0],r[2],n);grid(np.array(lo),'scritte',ref=(0,0,sg),UV=np.r_[np.c_[u,u*0+r[3]],np.c_[u,u*0+r[1]]])
        # murate della passerella
        for x0,x1 in((2.2,3.4),(-.8,.5)):
            xs=np.linspace(x0,x1,4);parete(W,px(sg,[(a,b0(a)) for a in xs]+[(a,1.92) for a in xs[::-1]]),(),'lato','bianco',.05);tube(W.P(q(xs),xs*0+1.92,-.025),.034,'bianco',7)
        cancello(sg,W,.5,2.2,dk,1.88,lt);soglia(c,sg,.5,2.2,dk+.012)
        for a in(3.0,2.27,.43,-.2,-.72):nervatura(W,q(a),sheer(a),1.75,m='bianco')
        for a in(2.65,.1):matassa(W,q(a),1.88,.66,.05);z=sg*(wf(a)-.15);[tube([(a+d,dk,z),(a+d,2.02,z)],.055,'verde',8) for d in(-.1,.1)]
        for a in(2.2,.5):tube([(a,dk,sg*(wf(a)-.09)),(a,yt,sg*(wf(a)-.17))],.034,'bianco',8)
        # fianco della cabina di poppa
        fin=[(-2.75,-1.4),(-4.2,-3.1),(-5.55,-4.4),(-8.25,-7.75),(-9.5,-8.4),(-10.8,-9.72),(-12.05,-11.0),(-13.25,-12.25),(-13.72,-13.42)]
        F=[finx(sg,a,b,1.78,2.84,.08) for a,b in fin];D=finx(sg,-6.72,-6.18,1.75,2.84,.09)
        xs=np.linspace(-13.95,-.8,24);pg=[(a,b0(a)) for a in xs]+[(-.8,2.35)]+[(-.8+.5*(1-np.cos(t)),2.75+.61*np.sin(t)) for t in np.linspace(0,np.pi/2,6)]+[(-.3,yt),(-13.95,yt)]
        parete(W,px(sg,pg),F,'lato','interno',.06,.6,(1.6,3.0),barre=(.3,)) if 0 else parete(W,px(sg,pg),F+[D],'lato','interno',.06,.6,(1.6,3.0),barre=())
        for f_ in F[:3]+F[4:8]:
            if not bk.LOD:x0,y0,x1,y1=f_.bounds;p_=sbox(x0,2.09,x1,2.135).intersection(f_);lamina(W,p_,'bianco',-.012,2);bordi(W,p_,'bianco',-.03,-.012,2)
        if not bk.LOD:
            dr=affinity.scale(rr(.78,2.28,.09,-6.45,2.0),sg,1,origin=(0,0));o_=dr.difference(dr.buffer(-.035));lamina(W,o_,'grigio',.018,2);bordi(W,o_,'grigio',0,.018,2);tube(W.P([q(-6.12)]*2,[1.9,2.15],.05),.014,'inox',5)
            tube(W.P([q(-7.05)]*2,[1.4,2.8],.06),.016,'inox',5)
        tq(-4.1,-3.75,1.05,1.4,'griglia',V=W);tq(-8.7,-8.4,1.05,1.4,'griglia',V=W);tq(-7.55,-7.2,2.2,2.75,'avviso',V=W);tq(3.62,3.86,2.5,2.74,'carrozzina',.02,V=Fianco(lambda x:0*x+2.63,sg,lambda y:np.clip(np.asarray(y,float)-1.9,0,9)*.055)) if 0 else None
        for a in(-2.9,-5.0,-9.3,-12.2,4.5):pinna(W,q(a),sheer(a)-.01,.4)
        for a in(-13.2,-11.4,-9.6,-7.8,-6.0,-4.2,-2.4):zattera((a,3.56,sg*1.78),1.68,1.0,.33,str_=1)
        qa,qb=sorted((q(3.9),q(5.35)));V=Fianco(lambda x:0*np.asarray(x,float)+2.70,sg);parete(V,sbox(qa-.05,1.33,qb+.05,1.71),(),'gomma','gomma',.045,2);targa(V,qa,qb,1.37,1.67,'led',.012)
        fanale((6.0,6.72,sg*1.9),'lverde' if sg>0 else 'lrosso')
        bitta((12.3,float(dp(12.3)),sg*.9),h=.3);bitta((-14.4,dk+.05,sg*1.1),h=.3)
    # cabina di prua
    p=simm([(3.4,2.66),(8.35,2.5),(10.5,1.95),(11.7,.95)])
    cabina(p,1.05,1.95,0,{},(0,1),'bianco',passo=1.)
    F0=[(.42,1.78),(2.02,3.38),(3.6,4.82)]
    W2,t=cabina(p,1.95,ya,[-.07,-.12,-.55,-.62,-.55,-.12,-.07],{0:F0,1:[(.18,1.95)],2:[(.2,-.2)],3:[(.12,.9),(-.9,-.12)],4:[(.2,-.2)],5:[(-1.95,-.18)],6:[(-4.82,-3.6),(-3.38,-2.02),(-1.78,-.42)]},(2.12,3.3),'bianco',barre=(.3,),r=.1)
    e=scost(t,.06);piastra(e,ya,.09,'bianco',r=.12,bev=.03);paratia(3.4,2.62,dk,ya,-1,[(-2.3,-.7,1.8,3.0),(.7,2.3,1.8,3.0)],(-.5,.5,2.95),'bianco')
    # plancia alta
    g=simm([(4.95,1.42),(7.9,1.42),(9.1,.85)]);yp=ya+.09;ym=5.12;yk=6.5
    cabina(g,yp,ym,0,{},(0,1),'grigio');cabina(g,ym,yk,[.3,.36,.4,.36,.3],{0:[(.1,1.4),(1.55,-.1)],1:[(.09,-.09)],2:[(.1,-.1)],3:[(.09,-.09)],4:[(.1,-1.55),(-1.4,-.1)]},(ym+.1,yk-.12),'grigio',barre=())
    paratia(4.95,1.42,yp,yk,-1,[(-1.25,-.55,5.2,6.35),(.55,1.25,5.2,6.35)],None,'grigio')
    T=[(2.75,1.35),(3.5,1.95),(8.3,2.05),(9.75,1.25),(10.0,.6),(10.0,-.6),(9.75,-1.25),(8.3,-2.05),(3.5,-1.95),(2.75,-1.35)];piastra(T,yk,.14,'teal','bianco',r=.35,bev=.05)
    for s in(-1,1):
        salvagente((7.35,4.5,s*1.5),(0,0,s),.37);salvagente((5.45,4.5,s*1.5),(0,0,s),.37);box((6.4,4.55,s*1.43),(.27,.36,.012),'verde');rbox((9.2,5.7,s*1.62),(.05,.2,.1),'nero');tube([(8.8,5.9,s*1.35),(9.2,5.85,s*1.62)],.015,'nero',5)
        tube(curva([(4.0,yp,s*2.45),(4.0,yp+.5,s*2.45),(4.4,yp+.55,s*2.45),(8.2,yp+.55,s*2.4),(8.4,yp,s*2.35)],14) if 0 else np.array([(4.0,yp,s*2.4),(4.0,yp+.12,s*2.4),(8.2,yp+.12,s*2.35),(8.2,yp,s*2.35)]),.02,'bianco',6)
        tube([(9.6,ym+.2,s*.35),(9.72,ym+.75,s*.15)],.012,'nero',5)
    # torre del fumaiolo inclinata e albero
    def torre(z,h0,h1,x0,x1,l0,l1,w0,w1,m):
        a=[A3(x0-l0/2,h0,-w0/2),A3(x0+l0/2,h0,-w0/2),A3(x0+l0/2,h0,w0/2),A3(x0-l0/2,h0,w0/2)];b=[A3(x1-l1/2,h1,-w1/2),A3(x1+l1/2,h1,-w1/2),A3(x1+l1/2,h1,w1/2),A3(x1-l1/2,h1,w1/2)];ce=(sum(a)+sum(b))/8
        for i in range(4):j=(i+1)%4;m_=(a[i]+a[j])/2-(sum(a)/4);quad(a[i],a[j],b[j],b[i],m,m_)
        quad(*b,m,(0,1,0))
    X=lambda y:4.35-(y-yp)*.135
    torre(0,yp,9.3,X(yp),X(9.3),1.15,.95,.95,.78,'bianco');torre(0,9.3,9.75,X(9.3),X(9.75),.93,.9,.76,.74,'nero');torre(0,9.75,10.1,X(9.75),X(10.1),.95,.92,.78,.76,'bianco');torre(0,10.1,10.18,X(10.1),X(10.18),1.05,1.05,.86,.86,'nero')
    tube([(X(9.6),9.62,.0),(X(9.6)-.75,9.72,0),(X(9.6)-1.15,9.66,0)],.15,'nero',10);tube([(X(10.2),10.15,.18),(X(10.2)-.3,10.5,.18)],.07,'nero',8);tube([(X(10.2),10.15,-.18),(X(10.2)-.3,10.5,-.18)],.07,'nero',8)
    if not bk.LOD:
        for s in(-1,1):
            for k in range(5):box((X(8.7+k*.09),8.7+k*.09,s*.405),(.3,.022,.012),'grigios')
    M=lambda y:(X(yp)+.72-(y-yp)*.105)
    for s in(-1,1):tube([(M(6.6),6.6,s*.16),(M(11.6),11.6,s*.09)],.035,'bianco',6)
    tube([(M(11.4),11.4,0),(M(13.4),13.4,0)],.05,'bianco',8,r2=.03);fanale((M(13.4),13.4,0));box((M(12.2),12.2,0),(.04,.03,.55),'bianco');box((M(11.6),11.6,0),(.14,.02,.16),'bianco')
    if not bk.LOD:
        for y in np.arange(6.9,11.5,.3):tube([(M(y),y,-.15),(M(y),y,.15)],.014,'bianco',5,cap=False)
        for y in np.arange(6.9,10.3,.9):tube([(M(y),y,0),(X(y)+.4,y,0)],.025,'bianco',5,cap=False)
    fanale((M(12.2),12.23,.5));fanale((M(12.2),12.23,-.5),'lrosso');antenna((M(12.2),12.2,.3),1.1);antenna((M(12.2),12.2,-.3),.8)
    # mensola del radar con i fori
    if not bk.LOD:
        br=Polygon([(4.9,7.0),(5.4,7.0),(6.9,7.62),(6.9,7.75),(5.0,7.75)]).difference(unary_union([Point(5.35,7.42).buffer(.12),Point(5.75,7.5).buffer(.09),Point(6.1,7.58).buffer(.07)]))
        for z in(-.2,.18):extr(br,(0,0,z),(1,0,0),(0,1,0),.025,'bianco')
    box((6.0,7.77,0),(1.05,.025,.26),'bianco');box((5.0,7.2,0),(.1,.57,.2),'bianco');radar((6.6,7.79,0),2.1,piede=.22)
    faro((9.6,6.86,0),r=.14);box((7.6,6.7,.9),(.35,.09,.3),'bianco');antenna((8.4,6.64,1.2),1.7);antenna((8.4,6.64,-1.2),1.2)
    # paratie e tetto lungo
    paratia(-.8,wf(-.8)-.06,dk-.05,yt,1,[(-2.4,-.8,1.8,3.0),(.8,2.4,1.8,3.0)],(-.6,.6,2.95),'bianco')
    paratia(-13.95,wf(-13.95)-.02,sheer(-14),yt,-1,[(-2.0,-.65,1.75,2.85),(.65,2.0,1.75,2.85)],(-.42,.42,2.85),'bianco')
    u=staz(34,.8) if not bk.LOD else staz(12,.8);ct=Contorno(-14.35+18.0*u,2.74*sag(u,.035,2.6,.995,3.,3.));tetto(ct,yt,sp=.12,bomb=.1,mb='bianco')
    # poppa
    S=coda(c,.05,-14.0,-1);ts=lambda x:sheer(x)+.3;parete(S,fascia(S,b0,ts),(),'lato','bianco',.05,.5);C=np.linspace(S.t[0],S.t[-1],24);ringhiera(S.P(C,ts(np.interp(C,S.t,S.p[:,0])),-.03),.7,'bianco','bianco',3,.9)
    for s in(-1,1):targa(S,s*1.35-.62,s*1.35+.62,.95,1.13,'targaS')
    tube([(-14.75,1.2,0),(-15.0,2.9,0)],.02,'legno',6)
    # prua: argano, ancora, faro
    y=float(dp(12.8));tube([(12.9,y,0),(12.9,y+.4,0)],.12,'grigios',10);tube([(12.9,y+.32,-.4),(12.9,y+.32,.4)],.13,'nero',10);rbox((11.95,2.35,-1.2) if 0 else (12.4,y+.12,-.35),(.18,.12,.16),'bianco');faro((13.9,float(top(13.9))+.12,0),r=.1);box((13.8,float(top(13.8))-.05,0),(.05,.02,.6),'bianco')
    for s in(-1,1):torus((14.25,float(sheer(14.25))+.42,s*(c.wx(14.25)-.02)),(.75,0,s),.10,.03,'nero',14,6)
    if not bk.LOD:
        with nodo('interni'):
            plancia(8.3,yp,1.05)
            for i in range(13):
                x=-1.7-i*.92
                if -6.95<x<-5.9:continue
                for s in(-1,1):sedia((x,dk-.02,s*1.86),0,n=3,w=.44);sedia((x,dk-.02,s*.44),0,n=1,w=.42) if i%2 else None
            for i in range(6):
                for s in(-1,1):sedia((4.4+i*.85,dk if i<4 else float(sheer(4.4+i*.85)),s*1.75),0,n=3 if i<4 else 2,w=.44)
            for x in(-1.4,-4.4,-7.4,-10.4,-13.2):
                for s in(-1,1):tube([(x,dk,s*.95),(x,yt,s*.95)],.02,'inox',6,cap=False)
            for x in(-2.5,-5.5,-8.5,-11.5,5.,7.5):box((x,(yt if x<0 else ya)-.02,0),(.6,.02,.09),'luce')
            for s in(-1,1):box((3.0,1.1,s*1.3),(.25,.3,.6),'legno')
    elica(-12.6,-.62,.5);timone(-13.45,-1.2,-.1,.75)
    return dict(atlante=A.img(),pivot=dict(radar=(6.6,7.79+.41,0),elica=(-12.6,-.62,0),timone=(-13.3,-.1,0),cancello_dx=(1.35,dk,wf(1.35)),cancello_sx=(1.35,dk,-wf(1.35))),
      punti=dict(punto_pilota=(7.45,yp,0),punto_salita_dx=(1.35,dk,2.1),punto_salita_sx=(1.35,dk,-2.1),punto_scia=(-14.8,0,0),punto_prua=(14.9,0,0),punto_fumo=(2.5,9.7,0)))
if __name__=='__main__':costruisci('motonave',fn,mx=.75)
