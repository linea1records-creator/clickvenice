import json,cv2,numpy as np,math,gzip,base64,io
R='/home/claude/clickvenice/'; src=open('prep.py').read(); i=src.index("D=json.load(open(R+'dati/acqua.json'))")
ns={'json':json,'np':np,'gzip':gzip,'base64':base64,'R':R,'math':math}
blk=src[i:]; blk=blk[:blk.index("\n\n")] if "\n\n" in blk[:1500] else blk
fn=[]; 
for l in blk.split('\n'):
    if fn and l and not l[0].isspace() and len(fn)>1 and not l.startswith('def tile'): break
    fn.append(l)
exec('\n'.join(fn),ns); D=ns['D']; tile=ns['tile']
ks=[tuple(map(int,k.split('/')[-2:])) for k in D]; x0=min(k[0] for k in ks);x1=max(k[0] for k in ks);y0=min(k[1] for k in ks);y1=max(k[1] for k in ks); print(x0,x1,y0,y1,len(ks))
G=np.ones(((y1-y0+1)*512,(x1-x0+1)*512),np.uint8)
for k in D:
    x,y=map(int,k.split('/')[-2:]); G[(y-y0)*512:(y-y0+1)*512,(x-x0)*512:(x-x0+1)*512]=tile(k)
land=(1-G).astype(np.uint8)
n=2**14
# secche e bordi di canale non sono terra: si confronta con la carta dei fondali
FGJ=json.load(open(R+'dati/server-fondogrid.json')); fg=np.frombuffer(base64.b64decode(FGJ['b64']),np.uint8).reshape(FGJ['H'],FGJ['W'])
hh,ww=land.shape
lo=(np.arange(ww)+.5)/512+x0; lo=lo/n*360-180; la=np.degrees(np.arctan(np.sinh(np.pi*(1-2*((np.arange(hh)+.5)/512+y0)/n))))
ci=((lo-FGJ['lng0'])/(FGJ['lng1']-FGJ['lng0'])*FGJ['W']).astype(int); ri=((FGJ['lat0']-la)/(FGJ['lat0']-FGJ['lat1'])*FGJ['H']).astype(int)
ok=(ci>=0)&(ci<FGJ['W']); ok2=(ri>=0)&(ri<FGJ['H'])
wet=np.zeros(land.shape,np.uint8); q=(fg!=255).astype(np.uint8); wet[np.ix_(ok2,ok)]=q[np.ix_(ri[ok2],ci[ok])]
ke=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)); op=cv2.morphologyEx(land,cv2.MORPH_OPEN,ke)
nc,lab,st,_=cv2.connectedComponentsWithStats(op,connectivity=4); sw=np.bincount(lab.ravel(),wet.ravel(),nc); fr=sw/np.maximum(1,st[:,4])
for (nm,a,o) in [('sgiorgio',45.4290,12.3435),('secca',45.4222,12.3440),('sanserv',45.4186,12.3570),('sant',45.4285,12.3650),('giud',45.4255,12.328),('smich',45.4475,12.3475)]:
    X=int(((o+180)/360*n-x0)*512); Y=int(((1-math.asinh(math.tan(math.radians(a)))/math.pi)/2*n-y0)*512); l=lab[Y,X]; print(nm,l,round(fr[l],2) if l else '-',st[l,4])
via=np.zeros(nc,bool)
for a,o in [(45.4222,12.3440),(45.4224,12.3460),(45.4240,12.3480)]:
    X=int(((o+180)/360*n-x0)*512); Y=int(((1-math.asinh(math.tan(math.radians(a)))/math.pi)/2*n-y0)*512); via[lab[Y,X]]=True
dt=cv2.distanceTransform(op,cv2.DIST_L2,3); mx=np.zeros(nc); np.maximum.at(mx,lab.ravel(),dt.ravel()); via|=mx<8
via[0]=False; land=(op&~via[lab]).astype(np.uint8)
land=cv2.dilate(land,np.ones((3,3),np.uint8))&(1-G)
cv2.imwrite('/tmp/l2.png',cv2.resize(land[(5862-y0)*512:(5869-y0)*512]*255,None,fx=.3,fy=.3,interpolation=cv2.INTER_AREA))
def sm(c):
    p=c[:,0,:].astype(np.float32)
    p=cv2.approxPolyDP(p[:,None,:],.6,True)[:,0,:]
    x=x0+(p[:,0]+ox+.5)/512; y=y0+(p[:,1]+oy+.5)/512; r=[[round(float(a)/n*360-180,6),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*float(b)/n)))),6)] for a,b in zip(x,y)]; r.append(r[0]); return r
F=[]
B=cv2.GaussianBlur((land*255).astype(np.uint8),(0,0),.9); land=(B>127).astype(np.uint8)
for oy in range(0,land.shape[0],256):
  for ox in range(0,land.shape[1],256):
    t=land[oy:oy+258,ox:ox+258]
    if not t.any(): continue
    C,H=cv2.findContours(t,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    for i,c in enumerate(C):
        if H[0][i][3]>=0 or cv2.contourArea(c)<10: continue
        rings=[sm(c)]; j=H[0][i][2]
        while j>=0:
            if cv2.contourArea(C[j])>6: rings.append(sm(C[j]))
            j=H[0][j][0]
        if len(rings[0])>3: F.append({'type':'Feature','properties':{},'geometry':{'type':'Polygon','coordinates':[r for r in rings if len(r)>3]}})
json.dump({'type':'FeatureCollection','features':F},open('real/terra.json','w'),separators=(',',':'))
import os; print(len(F),os.path.getsize('real/terra.json'))
