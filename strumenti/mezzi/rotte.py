# Rotte dei mezzi ACTV nel gioco: dall'acqua vera (dati/acqua.json), dalle fermate (gtvenice/linee-actv.json) e dai tracciati (dati/tratte-battelli.json)
# -> gtvenice/rotte-actv.json. Vuole numpy, scipy, scikit-image, opencv. Uso: python3 rotte.py [immagine di controllo.jpg]
import json,base64,gzip,sys,os,numpy as np,cv2
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter,gaussian_filter1d as g1,map_coordinates as mc
from skimage.graph import MCP_Geometric
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
D=json.load(open('dati/acqua.json'));F=json.load(open('gtvenice/linee-actv.json'));TR=json.load(open('dati/tratte-battelli.json'))
N=16384*512;X0,Y0=8748*512,5860*512;W,H=12*512,9*512;PX=40075016*np.cos(np.radians(45.44))/N
M=np.zeros((H,W),np.uint8)
for k,b in D.items():
    x,y=map(int,k.split('/'));x=(x-8748)*512;y=(y-5860)*512
    if 0<=x<W and 0<=y<H:M[y:y+512,x:x+512]=np.unpackbits(np.frombuffer(gzip.decompress(base64.b64decode(b)),np.uint8),bitorder='little').reshape(512,512)
def en(la,lo):   # metri: est, nord (origine nell'angolo in alto)
    r=np.radians(la);return np.array([((lo+180)/360*N-X0)*PX,-((1-np.log(np.tan(r)+1/np.cos(r))/np.pi)/2*N-Y0)*PX])
def ll(P):
    P=np.asarray(P);n=np.pi-2*np.pi*(-P[...,1]/PX+Y0)/N;return np.stack([np.degrees(np.arctan(np.sinh(n))),(P[...,0]/PX+X0)/N*360-180],-1)
FER={k:en(v[2],v[3]) for k,v in F['f'].items()}
DT=edt(M)*PX;DS=gaussian_filter(DT,2.2)
O=M.copy()
for p in FER.values():
    c=(int(p[0]/PX),int(-p[1]/PX))
    if 0<=c[0]<W and 0<=c[1]<H:cv2.circle(O,c,2,0,-1)
DO=edt(O)*PX
L=np.ones((H,W),np.uint8)
for p in TR.values():cv2.polylines(L,[np.array([en(*q[:2])/PX*[1,-1] for q in p]).astype(np.int32)],False,0,1)
DL=edt(L)*PX
def at(A,P):P=np.atleast_2d(P);return mc(A,[-P[:,1]/PX-.5,P[:,0]/PX-.5],order=1,mode='nearest')
def strada(a,b,larga):
    c=np.array([a,b])/PX*[1,-1];m=260;x0,y0=np.maximum(0,c.min(0).astype(int)-m);x1,y1=np.minimum([W,H],c.max(0).astype(int)+m);s=(slice(y0,y1),slice(x0,x1))
    C=1+14*np.exp(-DO[s]/9)+np.where(DO[s]<larga,60,0)+np.where(M[s]==0,4000,0)+np.clip((DL[s]-35)/60,0,3)
    i=lambda p:(int(-p[1]/PX)-y0,int(p[0]/PX)-x0);g=MCP_Geometric(C);g.find_costs([i(a)],[i(b)]);T=np.array(g.traceback(i(b)),float);return np.c_[(T[:,1]+x0+.5)*PX,-(T[:,0]+y0+.5)*PX]
def ris(P,p=1.):
    P=np.asarray(P);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];k=np.r_[True,np.diff(d)>1e-6];s=np.linspace(0,d[-1],max(2,int(d[-1]/p)+1));return np.c_[np.interp(s,d[k],P[k,0]),np.interp(s,d[k],P[k,1])]
def liscia(P,s):
    if len(P)<8:return P
    a=2*P[0]-P[1:][:int(4*s)][::-1];b=2*P[-1]-P[:-1][-int(4*s):][::-1];return g1(np.vstack([a,P,b]),s,axis=0)[len(a):len(a)+len(P)]
tan=lambda P:(lambda d:d/np.maximum(1e-9,np.linalg.norm(d,axis=1,keepdims=True)))(np.gradient(P,axis=0))
def dubins(p,h,q,k,R):   # p,h -> q,k (versori); prova le sei forme, rende i percorsi dal più corto
    out=[];a0,a1=np.arctan2(h[1],h[0]),np.arctan2(k[1],k[0]);cen=lambda p,a,s:p+R*np.array([-np.sin(a),np.cos(a)])*s
    def arco(c,t0,t1,s):
        d=(t1-t0)*s%(2*np.pi);n=max(2,int(d*R)+1);t=t0+s*np.linspace(0,d,n);return c+R*np.c_[np.cos(t),np.sin(t)]
    for s in(1,-1):
        for e in(1,-1):
            c,d=cen(p,a0,s),cen(q,a1,e);v=d-c;l=np.hypot(*v);f=np.arctan2(v[1],v[0])
            if s!=e:
                if l<2*R:continue
                f+=s*np.arcsin(2*R/l)
            t0=a0-s*np.pi/2;t1=f-s*np.pi/2;A=arco(c,t0,t1,s);B=arco(d,f-e*np.pi/2,a1-e*np.pi/2,e);Q=np.vstack([A,B]);out.append(Q)
    return sorted(out,key=lambda Q:np.linalg.norm(np.diff(Q,axis=0),axis=1).sum())
def fila(linea,da,a,vieta=()):   # fermate della linea da un nome all'altro, nel verso giusto
    for q in F['l']:
        if q[0]!=linea:continue
        for p in q[2]:
            n=[F['f'][str(i)][0] for i in p];I=[i for i,x in enumerate(n) if x.startswith(da)];J=[i for i,x in enumerate(n) if x.startswith(a)]
            for i in I:
                for j in J:
                    if j>i:return [str(k) for k in p[i:j+1] if F['f'][str(k)][0] not in vieta]
    raise SystemExit(('non trovata',linea,da,a))
SCALA=.8
MOD=dict(vaporetto=dict(L=23.2,B=4.48,v=4.6,dw=14,off=7,R=(14,11,9,7)),battello=dict(L=21.5,B=3.9,v=6.6,dw=13,off=12,R=(18,14,11,8)),motonave=dict(L=30.2,B=5.8,v=6.4,dw=22,off=14,R=(24,18,14,11)))
def rotta(nome,mod,gambe):
    m=MOD[mod];hb=m['B']*SCALA/2;ids=[]
    for g in gambe:ids+=g if not ids or ids[-1]!=g[0] else g[1:]
    cap=set()
    for g in gambe:cap.add(g[-1]);cap.add(g[0])
    if len(ids)>1 and ids[0]==ids[-1]:ids=ids[:-1]
    n=len(ids);pun=[]
    for i in ids:   # punto d'attracco: fuori dal pontone verso l'acqua aperta
        p=FER[i];e=4.;gr=np.array([at(DS,p+[e,0])[0]-at(DS,p-[e,0])[0],at(DS,p+[0,e])[0]-at(DS,p-[0,e])[0]]);gr/=np.linalg.norm(gr)+1e-9;k=0
        while at(DT,p+gr*k)[0]<hb+1.5 and k<30:k+=1
        pun.append((p+gr*(max(k,2.7+hb+.55)),gr))
    G=[strada(pun[i][0]+pun[i][1]*9,pun[(i+1)%n][0]+pun[(i+1)%n][1]*9,hb+4) for i in range(n)];G=[liscia(ris(g),9) for g in G];pose=[]
    for i in range(n):
        a,b=G[i-1],G[i];ka,kb=min(40,len(a)-1),min(40,len(b)-1);da=a[-1]-a[-1-ka];db=b[kb]-b[0];da/=np.linalg.norm(da)+1e-9;db/=np.linalg.norm(db)+1e-9;gr=pun[i][1];t=np.array([-gr[1],gr[0]]);u=da if da@db<-.2 else da+db;pose.append((pun[i][0],t*(1 if t@u>=0 else -1),da@db<-.2))
    tot=[];S=[];s0=0
    for i in range(n):
        p,h,gir=pose[i];q,k,_=pose[(i+1)%n];C=G[i];T=tan(C);nr=np.c_[T[:,1],-T[:,0]];cl=at(DO,C);o=np.clip((cl-hb-5)*.5,0,m['off']);o=g1(o,12,mode='nearest');C=C+nr*o[:,None]
        l=len(C);best=None
        for R in m['R']:
            for f0 in(.25,.4,.55,.12):
                A=int(min(max(30,l*f0),130)) if l>60 else l//3;B_=l-1-int(min(60,l*.33));B_=max(B_,A+2);A=min(A,l-3)
                a0=p+h*(5 if gir else 9);T2=tan(C)
                if not gir:cand=[np.vstack([a0,C[A][None]])]
                else:cand=dubins(a0,h,C[A],T2[A],R)
                for c in cand:
                    P=np.vstack([p[None],a0[None],c,C[A:B_],(q-k*9)[None],q[None]]);P=ris(P);w=5 if gir else 8;Q=liscia(P,w);t=tan(Q);x=0
                    for u in np.linspace(-.5,.5,7):
                        for sd in(-1,0,1):
                            Z=Q+t*(m['L']*SCALA*u)+np.c_[-t[:,1],t[:,0]]*(hb*sd);bad=(at(DT,Z)<.6);bad[:14]=False;bad[-14:]=False;x+=bad.sum()
                    x=x*10+len(Q)*.05+(at(DO,Q)[14:-14]<hb+1).sum()*4
                    if best is None or x<best[0]:best=(x,Q)
                if not gir:continue
            if best and best[0]<200:break
        S.append((s0,ids[i],1 if (pun[i][1]@[-h[1],h[0]])<0 else -1,best[0]-len(best[1])*.05));Q=best[1];tot.append(Q[:-1]);s0+=len(Q)-1
    P=np.vstack(tot);P=np.vstack([P,P[:1]]);l=len(P);ds=np.linalg.norm(np.diff(P,axis=0),axis=1)
    U=np.vstack([P[-13:-1],P,P[1:13]]);t=tan(g1(U,3,axis=0))[12:-12];hd=np.unwrap(np.arctan2(t[:,0],t[:,1]))
    cu=np.abs(np.gradient(hd))/np.maximum(.2,np.gradient(np.r_[0,np.cumsum(ds)]));cu=g1(cu,4,mode='wrap');v=np.minimum(m['v'],np.sqrt(.32/np.maximum(cu,1e-4)));v=np.maximum(v,.9);st=[s for s,_,_,_ in S]
    for s in st+[l-1]:v[s]=.12
    for _ in range(2):
        for i in range(1,l):v[i]=min(v[i],np.sqrt(v[i-1]**2+2*.30*ds[i-1]))
        for i in range(l-2,-1,-1):v[i]=min(v[i],np.sqrt(v[i+1]**2+2*.26*ds[i]))
    tm=np.r_[0,np.cumsum(ds/np.maximum(.12,(v[1:]+v[:-1])/2))];ex=np.zeros(l);A=[];fer=[]
    R_=[]
    for i in range(l):
        if i in st:
            j=st.index(i);z=tm[i]+len(fer)*m['dw'];R_.append((P[i],hd[i],z));R_.append((P[i],hd[i],z+m['dw']));fer.append([round(z+m['dw']/2,1),S[j][1],S[j][2]])
        else:R_.append((P[i],hd[i],tm[i]+len(fer)*m['dw']))
    Z=np.array([[*a,np.degrees(b),c] for a,b,c in R_]);keep=[0];i=0
    while i<len(Z)-1:
        j=i+1;step=1
        while j+step<len(Z):
            k=j+step
            if k-i>160:break
            f=((Z[i+1:k,3]-Z[i,3])/max(1e-6,Z[k,3]-Z[i,3]))[:,None];I=Z[i]*(1-f)+Z[k]*f;E=np.abs(I-Z[i+1:k])
            if np.hypot(E[:,0],E[:,1]).max()>.22 or E[:,2].max()>1.6:break
            j=k
        keep.append(j);i=j
    Z=Z[keep];Lq=np.round(ll(Z[:,:2])*1e6).astype(int);h=np.round(Z[:,2]*2).astype(int);t10=np.round(Z[:,3]*10).astype(int);R=np.c_[Lq,h,t10];d=np.diff(R,axis=0,prepend=np.zeros((1,4),int))
    print(nome,mod,'km %.1f'%(ds.sum()/1000),'giro min %.0f'%(Z[-1,3]/60),'punti',len(Z),'fermate',n);[print('   attenzione',F['f'][i][:2],'->',F['f'][S[(j+1)%n][1]][:2],round(x)) for j,(_,i,_,x) in enumerate(S) if x>20]
    return dict(n=nome,m=mod,T=round(float(Z[-1,3]),1),p=d.ravel().tolist(),f=fer),P,Z
giu=lambda *a,**k:[fila(*a,**k)]
# n = quanti mezzi sulla rotta. Andata e ritorno usano pontili diversi, così due battelli non si trovano mai nello stesso posto.
PIANO=[('canalgrande','vaporetto',8,'5031 5191 5132 5037 5040 5041 5044 5045 5048 5052 5053 5013 5054 5051 5047 5043 5042 5166 5138 5036 5035 5034'),
 ('giudecca','vaporetto',5,'5076 5021 5081 5022 5050 5139 5083 5049 5129 5082 5118'),
 ('fondamente','battello',7,'5094 5116 5115 5019 5020 5060 5058 5059 5061 5062 5114 5018 5004'),
 ('servolo','battello',2,'5152 5078 5079'),('santerasmo','battello',4,'5087 5091 5093 5092 5610'),
 ('burano','motonave',6,'5086 5096 5101 5068 5108 5069 5113'),('sabbioni','motonave',3,'5070 5002')]
if __name__=='__main__':
    O_=[];DIS=[];DIZ={};CO={}
    for nome,mod,n,ids in PIANO:
        ids=ids.split();r,P,Z=rotta(nome,mod,[ids+[ids[0]]]);r['q']=n;O_.append(r);DIS.append((mod,P,r));DIZ[nome]=Z
    # due mezzi della stessa rotta non devono toccarsi: si prova quanti metterne e di quanto sfalsarli
    def pos(Z,t):t=np.mod(t,Z[-1,3]);return np.stack([np.interp(t,Z[:,3],Z[:,i]) for i in range(3)],-1)
    def tocca(a,b,ma,mb,g=1.):   # rettangoli orientati (assi separatori)
        A=[(ma['L']*SCALA/2+g/2,ma['B']*SCALA/2+g/2),(mb['L']*SCALA/2+g/2,mb['B']*SCALA/2+g/2)];d=b[...,:2]-a[...,:2];U=[]
        for q in(a,b):h=np.radians(q[...,2]);U+=[np.stack([np.sin(h),np.cos(h)],-1),np.stack([np.cos(h),-np.sin(h)],-1)]
        s=np.full(d.shape[:-1],-1e9)
        for u in U:r=sum(A[k//2][k%2]*np.abs((U[k]*u).sum(-1)) for k in range(4));s=np.maximum(s,np.abs((d*u).sum(-1))-r)
        return s<0
    for (nome,mod,n,_),r in zip(PIANO,O_):
        Z=DIZ[nome];T=Z[-1,3];best=None
        for q in(n,n-1,n+1,n-2,n+2):
            if q<2:continue
            t=np.arange(0,T/q,1.);x=0
            for j in range(1,q):x+=tocca(pos(Z,t),pos(Z,t+T*j/q),MOD[mod],MOD[mod]).sum()
            print('  ',nome,q,'secondi a contatto',x)
            if best is None or x<best[0]:best=(int(x),q)
            if x==0:break
        r['q']=best[1]
    t=np.arange(0,4*3600,3.);L_=[(r['n'],MOD[r['m']],DIZ[r['n']],r['T']*j/r['q']) for r in O_ for j in range(r['q'])]
    for i in range(len(L_)):
        for j in range(i):
            if L_[i][0]!=L_[j][0]:
                x=tocca(pos(L_[i][2],t+L_[i][3]),pos(L_[j][2],t+L_[j][3]),L_[i][1],L_[j][1],0).sum()*3
                if x:CO[L_[i][0]+'/'+L_[j][0]]=CO.get(L_[i][0]+'/'+L_[j][0],0)+int(x)
    print('incroci tra rotte diverse, secondi a contatto in 4 ore:',CO)
    mm={k:[round(v['L']*SCALA,2),round(v['B']*SCALA,2)] for k,v in MOD.items()}
    json.dump(dict(fonte='Fermate e tracciati ACTV (GTFS), acqua da OpenStreetMap',k=[1e6,1e6,2,10],r=O_),open('gtvenice/rotte-actv.json','w'),separators=(',',':'));print(os.path.getsize('gtvenice/rotte-actv.json')//1024,'KB')
    if len(sys.argv)>1:
        im=cv2.cvtColor((M*150+60).astype(np.uint8),cv2.COLOR_GRAY2BGR);im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
        for mod,P,r in DIS:cv2.polylines(im,[(P/PX*[2,-2]).astype(np.int32)],False,dict(vaporetto=(0,170,255),battello=(0,0,255),motonave=(255,80,0))[mod],2,cv2.LINE_AA)
        for p in FER.values():cv2.circle(im,tuple((p/PX*[2,-2]).astype(int)),3,(0,120,0),-1)
        cv2.imwrite(sys.argv[1],im)
