import json,numpy as np
from scipy import ndimage as nd
J=json.load(open('yacht-solidi.json'));ST=.05;R=.24
ING={'acqua':(-37,0),'principale':(-26,0),'armatore':(-19.2,0),'comando':(-12.4,2.8)}
METE={'acqua':dict(beach=(-31,0),spa=(-22,-3.5),palestra=(-24,3),corridoio=(-15,0),magazzino=(-13,3),deposito=(-13,-3),sauna=(-18.2,-4.2),scala=(-6.2,1.35-.27) if 0 else (-5,-4)),
'principale':dict(salone=(-22,2.6),pranzo=(-13.4,3.6),atrio=(-5,3),scala=(-5.0,1.5),ascensore=(-4,.9),cucina=(-2,1.3),cantina=(-.5,-1.4),ospite1=(5.8,2.3),bagno1=(4.4,3.6),ospite2=(11.1,2.3),bagno2=(9.7,3.6),ospite3=(5.8,-2.3),bagno3=(4.4,-3.6),ospite4=(11.1,-2.3),bagno4=(9.7,-3.6)),
'armatore':dict(salotto=(-11.8,2.8),atrio=(-5,3),scala=(-5,1.5),studio=(-1,1.4),biblioteca=(1.4,-1.3),suite=(14.8,1.2),cabina=(7.6,2.4),bagno=(6.8,-2)),
'comando':dict(bar=(-12.4,-2),atrio=(-5,2.8),comandante=(-1.4,1.8),radio=(-1.2,-1.6),plancia=(7,2),timone=(9.45,0))}
for n,m in METE.items():
    c=np.array(J['contorno'][n]);x0=c[0,0]-.5;xs=np.arange(x0,c[-1,0]+.5,ST);zs=np.arange(-7.2,7.2,ST);X,Z=np.meshgrid(xs,zs,indexing='ij');w=np.interp(X,c[:,0],c[:,1]);f=(np.abs(Z)<w-R)&(X>c[0,0]+R)&(X<c[-1,0]-R)
    y=J['ponti'][n]['pavimento']
    for a,b,e,g,y0,y1 in J['solidi'][n]:
        if y1-y<.25 or y0-y>1.6:continue
        dx=np.maximum(np.maximum(a-X,X-b),0);dz=np.maximum(np.maximum(e-Z,Z-g),0);f&=np.hypot(dx,dz)>=R
    L,_=nd.label(f);ix=lambda p:(int((p[0]-x0)/ST),int((p[1]+7.2)/ST));q=L[ix(ING[n])];res={}
    for k,p in m.items():
        i,j=ix(p);w_=L[max(0,i-8):i+9,max(0,j-8):j+9];res[k]='ok' if q and (w_==q).any() else 'NO'
    print(n,'ingresso',q>0,res)
