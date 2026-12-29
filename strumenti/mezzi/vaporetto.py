from mezzi import *
setta(-11.8,11.8,-1.,3.9,2.3)
sheer=lambda x:.84+.24*np.clip((np.asarray(x,float)-1)/10.5,0,1)**2+.05*np.clip((-np.asarray(x,float)-6)/5.5,0,1)**2
A=base_atlante('43','1  LIDO S.M.E.','43','VE 8543',TINTE['crema'])
dipingi_lato(A,512,[(lambda x:x*0+.14,'#6a2b20'),(sheer,'#2b4e41'),(lambda x:sheer(x)+.2,'#35614e')],sheer,1.,chiaro=TINTE['crema'],cole=(-6.9,-3.4,4.7,7.6),seed=1,
  ruggine=[(4.55,1.35,.5,.05,.7),(1.1,1.2,.35,.05,.6),(8.6,1.2,.35,.04,.4),(-9.3,1.3,.4,.05,.5),(10.9,.9,.8,.05,.45)])
dipingi_piano(A,'tetto',520,280,'#cfd0ca',86,3,.7);dipingi_piano(A,'ponte',810,280,'#767d7c',0,5)
def fn():
    c=cont(-11.5,11.5,2.13,.10,2.3,.64,1.38,2.1)
    liv=[(-.78,cont(-9.9,9.2,1.25,.12,2.,.5,1.05)),(-.55,cont(-10.4,9.6,1.75,.11,2.,.52,1.1)),(-.1,cont(-10.85,10.05,1.95,.10,2.1,.55,1.15)),(.4,cont(-11.15,10.7,2.04,.10,2.2,.59,1.25)),(.9,c)]
    scafo(liv,sheer);Pn=c
    dk=.86;fl=.52   # ponte e pavimento della cabina
    tappo(pezzo(c,-.25,11.5,ins=.05),0,lambda x:np.maximum(dk,sheer(x)-.05),'ponte');tappo(pezzo(c,-9.0,-.25,ins=.13),0,fl,'linoleum');tappo(pezzo(c,-11.45,-9.0,ins=.05),0,dk,'ponte')
    cc=Contorno(c.x,np.maximum(0,c.w-.05));wf=lambda x:c.wx(x)-.05;top=lambda x:sheer(x)+.72+.27*(1-lin(x,5.5,6.6))
    yt=3.18;lean=lambda y:np.clip(np.asarray(y,float)-1.9,0,9)*.055
    # murata di prua e di poppa
    B=coda(c,.05,8.2,1);b0=lambda x:sheer(x)-.02
    parete(B,fascia(B,b0,top),(),'lato','crema',.05,.45);C=np.linspace(B.t[0],B.t[-1],30);tube(B.P(C,top(np.interp(C,B.t,B.p[:,0])),-.025),.034,'crema',7)
    S=coda(c,.05,-9.6,-1);ts=lambda x:sheer(x)+.5
    parete(S,fascia(S,b0,ts),(),'lato','crema',.05,.45);C=np.linspace(S.t[0],S.t[-1],26);ringhiera(S.P(C,ts(np.interp(C,S.t,S.p[:,0])),-.03),.5,'crema','legno',3,.75)
    [targa(S,s*1.75-.36,s*1.75+.36,sheer(-11)+.19,sheer(-11)+.49,'numero') for s in(-1,1)]
    for sg,lt in((1,'dx'),(-1,'sx')):
        W=Fianco(wf,sg,lean);q=lambda x:sg*x
        # fianco: prua, passerella, cabina, arco di poppa
        xs=np.linspace(2.75,8.2,20);parete(W,px(sg,[(a,b0(a)) for a in xs]+[(a,top(a)) for a in xs[::-1]]),(),'lato','crema',.05)
        tube(W.P(q(xs),top(xs),-.025),.034,'crema',7)
        xs=np.linspace(-.25,1.25,6);parete(W,px(sg,[(a,b0(a)) for a in xs]+[(a,top(a)) for a in xs[::-1]]),(),'lato','crema',.05);tube(W.P(q(xs),top(xs),-.025),.034,'crema',7)
        cancello(sg,W,1.25,2.75,dk,1.84,lt);soglia(c,sg,1.25,2.75,dk+.01)
        # cabina con arco verso la passerella e verso poppa
        arco=[(-9.6,b0(-9.6)),(-.25,b0(-.25)),(-.25,2.2)]+[(-.25+.6*(1-np.cos(t)),2.55+.63*np.sin(t)) for t in np.linspace(0,np.pi/2,7)]+[(.35,yt),(-9.9,yt)]+[(-9.9+.7*np.sin(t),2.5+.68*np.cos(t)) for t in np.linspace(0.02,np.pi/2,7)]+[(-9.2,1.5),(-9.6,1.42)]
        F=[finx(sg,-8.62+i*1.075,-8.62+i*1.075+.95,1.86,2.86,.07) for i in range(7)]
        parete(W,px(sg,arco),F,'lato','interno',.06,.55,(1.9,2.98),barre=(.36,))
        lamina(W,px(sg,[(-9.,fl),(-.25,fl),(-.25,1.),(-9.,1.)]),'interno',-.06,1.2,(),True)
        # targhe
        def tq(a,b,y0,y1,r,off=.012): qa,qb=sorted((q(a),q(b)));targa(W,qa,qb,y0,y1,r,off)
        tq(8.05,9.35,1.18,1.62,'numero');rl=sorted((q(4.85),q(6.0)))
        parete(Fianco(lambda x:wf(x)+.045,sg),sbox(rl[0]-.05,1.38,rl[1]+.05,1.72),(),'gomma','gomma',.045,2);tq(4.85,6.0,1.42,1.68,'led',.058);tq(4.4,4.62,1.42,1.66,'carrozzina')
        for a in(4.05,3.35,-1.0):tq(a,a+.26,1.25,1.68,'griglia')
        tq(-.62,-.3,2.25,2.7,'avviso')
        for a in(6.25,4.72,3.92,2.8,1.2,.2):nervatura(W,q(a),sheer(a),top(a)-.05)
        for a in(9.3,7.0,-2.6,-4.8,-7.0,-9.2):pinna(W,q(a),sheer(a)-.01)
        for a in(3.1,.72):
            matassa(W,q(a),1.82,.6,.05)
            z=sg*(wf(a)-.13);[tube([(a+d,dk,z),(a+d,1.98,z)],.05,'giallo',8) for d in(-.09,.09)];tube([(a-.18,1.9,z),(a+.18,1.9,z)],.028,'giallo',6)
        salvagente((5.35,1.42,sg*1.86),(0,0,sg),.34)
        # montanti del tetto
        for a in(4.35,3.0,1.0):tube([(a,dk,sg*(wf(a)-.09)),(a,yt+.02,sg*(wf(a)-.16))],.032,'crema',8)
    # cabina di guida grigia
    pts=simm([(4.55,1.78),(5.95,1.78),(6.95,.98)]);n=len(pts)
    cabina(pts,dk,1.98,0,{},(0,1),'grigio',passo=1.5);W2,t=cabina(pts,1.98,yt+.02,[.1,.24,.26,.24,.1],{0:[(.1,-.1)],1:[(.09,-.09)],2:[(.1,.94),(-.94,-.1)],3:[(.09,-.09)],4:[(.1,-.1)]},(2.04,3.08),'grigio',barre=(.2,))
    for z0,z1 in((-1.75,-.45),(.45,1.75)):paratia(4.55,1.8,dk,yt,-1,[(z0+.15,z1-.15,2.0,2.95)],(-.4,.4,2.95),'grigio') if z0<0 else None
    for z in(-.5,.5):tube([(7.23,2.35,z*.6),(7.27,2.9,z)],.012,'nero',5);tube([(7.2,2.1,z*.45),(7.23,2.4,z*.62)],.014,'nero',5)
    with nodo(NODI['i']) if not bk.LOD else nodo(bk.NODE):plancia(6.35,dk,.8)
    for z in(-1,1):rbox((6.55,2.75,z*2.0),(.06,.17,.09),'nero');tube([(6.35,3.0,z*1.8),(6.55,2.9,z*2.)],.014,'nero',5)
    # paratie della cabina
    wc=wf(-.3)-.05
    paratia(-.25,wc,fl,yt,1,[(-1.85,-.62,1.5,2.95),(.62,1.85,1.5,2.95)],(-.5,.5,2.9),'crema');paratia(-9.0,wf(-9.)-.05,fl,yt,-1,[(-1.55,-.6,1.55,2.9),(.6,1.55,1.55,2.9)],(-.48,.48,2.9),'crema')
    # tetto unico
    u=staz(40,.8) if not bk.LOD else staz(14,.8);ct=Contorno(-11.05+(18.95)*u,2.1*sag(u,.075,2.4,.86,2.3,2.4));tetto(ct,yt,sp=.12,bomb=.13)
    # interni
    if not bk.LOD:
        with nodo(NODI['i']):
            for i in range(8):
                x=-1.55-i*.93
                for s in(-1,1):sedia((x,fl,s*1.42),0,n=2)
            for x in(-1.0,-3.3,-5.6,-7.9):
                for s in(-1,1):tube([(x,fl,s*.62),(x,yt,s*.62)],.018,'inox',6,cap=False)
            for s in(-1,1):tube([(-.6,2.62,s*.62),(-8.6,2.62,s*.62)],.016,'inox',6);[box((x,yt-.02,s*.95),(.5,.02,.07),'luce') for x in(-1.8,-4.4,-7.)]
            for s in(-1,1):box((3.7,1.1,s*.55),(.45,.24,.26),'legno');box((.2,1.1,s*1.1),(.2,.24,.3),'rosso') if s>0 else None
    for z in(-1.1,-.55,0,.55,1.1):sedia((-10.15 if abs(z)<1 else -9.75,dk,z*.92),np.pi if 0 else 0,n=1)
    # prua: zattere rosse in piedi, salpancora, bitte, ferro
    for i in range(6):
        x=7.5+i*.2;o=rr(1.3,.86,.12).difference(rr(.62,.3,.08));extr(o,(x,dk+.46,0),(0,0,1),(0,1,0),-.17 if 0 else .17,'rosso',.025)
    for z in(-.35,.35):tube(curva([(7.35,dk+.3,z),(7.4,dk+.93,z),(8.1,dk+.97,z),(8.8,dk+.9,z),(8.82,dk+.3,z)],16),.016,'corda',5)
    for s in(-1,1):bitta((9.4,dk+.1,s*.62));bitta((-10.7,dk,s*.95));fanale((5.6,yt+.17,s*1.93),'lverde' if s>0 else 'lrosso')
    tube([(9.9,dk,0),(9.9,dk+.42,0)],.13,'grigios',10);tube([(9.9,dk+.3,-.22),(9.9,dk+.3,.22)],.11,'nero',10)
    y0=float(top(11.4));tube(curva([(11.44,y0-.5,0),(11.56,y0-.12,0),(11.58,y0+.14,0),(11.47,y0+.32,0),(11.32,y0+.38,0)],12),np.linspace(.06,.025,12),'nero',8)
    torus((11.36,y0-.3,.17),(.5,0,1),.1,.03,'nero',14,6);faro((10.75,y0+.17,.24),r=.085);faro((10.75,y0+.17,-.24),r=.085);box((10.7,y0-.02,0),(.05,.02,.62),'crema')
    # sul tetto
    radar((5.1,yt+.18,0),1.3);tube([(4.2,yt+.15,0),(4.2,yt+1.05,0)],.03,'bianco',7);fanale((4.2,yt+1.05,0));antenna((4.5,yt+.2,.7),1.3);antenna((4.5,yt+.2,-.7),.9)
    for x in(-2.5,-6.2):box((x,yt+.3,0),(.45,.07,.32),'grigio');box((x,yt+.38,0),(.48,.012,.35),'bianco')
    fanale((-10.7,yt+.15,0));faro((7.55,yt+.33,0),r=.1)
    elica(-9.35,-.55,.4);timone(-10.15,-.98,-.15)
    return dict(atlante=A.img(),pivot=dict(radar=(5.1,yt+.18+.47,0),elica=(-9.35,-.55,0),timone=(-10.03,-.15,0),cancello_dx=(2.0,dk,wf(2.)),cancello_sx=(2.0,dk,-wf(2.))),
      punti=dict(punto_pilota=(5.5,dk,0),punto_salita_dx=(2.,dk,1.6),punto_salita_sx=(2.,dk,-1.6),punto_scia=(-11.4,0,0),punto_prua=(11.5,0,0),punto_fumo=(-10.9,.45,.9)))
NODI=dict(i='interni')
if __name__=='__main__':costruisci('vaporetto',fn)
