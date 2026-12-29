import json,base64,gzip,math,heapq,io,sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as N
R='/home/claude/avicollipietro-coder/clickvenice/'
# --- logo nuovo: bianco esterno trasparente
o=Image.open('/mnt/user-data/uploads/9850bf00-image.png').convert('RGBA'); al=np.asarray(o)[...,3]/255
ys,xs=np.where(al>.1); print('bbox',xs.min(),ys.min(),xs.max(),ys.max())
full=o.crop((xs.min()-4,ys.min()-4,xs.max()+5,ys.max()+5)); full.thumbnail((720,720)); full.save('assets/tvg.webp',quality=88)
mk=ys<690; mark=o.crop((xs[mk].min()-4,ys[mk].min()-4,xs[mk].max()+5,ys[mk].max()+5)); mark.save('assets/tvgm.webp',quality=88)
cv=Image.open(R+'logo.png').convert('RGBA'); cv.save('assets/cv.webp',quality=90)
# --- mappa
D=json.load(open(R+'dati/acqua.json'))
def tile(k):
    if k not in D: return np.ones((512,512),np.uint8)
    return np.unpackbits(np.frombuffer(gzip.decompress(base64.b64decode(D[k])),np.uint8),bitorder='little').reshape(512,512)
W=np.vstack([np.hstack([tile(f'{x}/{y}') for x in range(8751,8757)]) for y in range(5863,5868)])
X0,Y0,X1,Y1=380,700,2220,2080
land=W==0
op=N.binary_opening(land,iterations=5); land=N.binary_dilation(op,iterations=3)&land
land=land[Y0:Y1,X0:X1]
Image.fromarray((land*255).astype(np.uint8)).convert('1').save('assets/terra.png',optimize=False)
def pr(la,lo):
    n=2**14; x=((lo+180)/360*n-8751)*512-X0; y=((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n-5863)*512-Y0; return x,y
C=json.load(open(R+'dati/server-canali.json')); adj={}; lines=[]
for w in C['w']:
    p=w[2]; P=[(p[i]/1e6,p[i+1]/1e6) for i in range(0,len(p),2)]
    q=[pr(*z) for z in P]
    if any(0<x<X1-X0 and 0<y<Y1-Y0 for x,y in q): lines.append([round(v) for z in q for v in z])
    for A,B in zip(P,P[1:]):
        d=math.hypot((A[0]-B[0])*111320,(A[1]-B[1])*78300); adj.setdefault(A,[]).append((B,d)); adj.setdefault(B,[]).append((A,d))
def path(a,b):
    # rete principale
    seen=set(); best=[]
    for s in adj:
        if s in seen: continue
        st=[s];comp=[]; seen.add(s)
        while st:
            u=st.pop(); comp.append(u)
            for v,_ in adj[u]:
                if v not in seen: seen.add(v); st.append(v)
        if len(comp)>len(best): best=comp
    f=lambda z:min(best,key=lambda k:math.hypot((k[0]-z[0])*111320,(k[1]-z[1])*78300))
    a,b=f(a),f(b); h=[(0,a)];ds={a:0};pv={}
    while h:
        d,u=heapq.heappop(h)
        if u==b: break
        if d>ds[u]: continue
        for v,w in adj[u]:
            if d+w<ds.get(v,1e9): ds[v]=d+w;pv[v]=u;heapq.heappush(h,(d+w,v))
    r=[b]
    while r[-1]!=a: r.append(pv[r[-1]])
    return r[::-1],ds[b]
RT={}
for k,a,b in [('Piazzale Roma → San Marco',(45.4391,12.3177),(45.4322,12.3390)),('Fondamente Nove → Murano',(45.4422,12.3420),(45.4545,12.3520)),('Tronchetto → Zattere',(45.4412,12.3060),(45.4288,12.3270)),('Misericordia → Rialto',(45.4452,12.3345),(45.4381,12.3359)),('San Marco → Lido',(45.4322,12.3395),(45.4183,12.3670))]:
    r,l=path(a,b); RT[k]={'m':round(l),'p':[round(v) for z in r for v in pr(*z)]}; print(k,round(l),len(r))
json.dump({'w':X1-X0,'h':Y1-Y0,'rt':RT,'ln':lines},open('assets/mappa.json','w'),separators=(',',':'),ensure_ascii=False)
v=Image.new('RGB',(X1-X0,Y1-Y0),(30,140,150)); v.paste((16,38,63),mask=Image.fromarray((land*255).astype(np.uint8)))
dr=ImageDraw.Draw(v)
for r in RT.values(): p=r['p']; dr.line(list(zip(p[::2],p[1::2])),fill=(255,90,94),width=7)
f2=mark.copy(); v.paste(f2,(20,900),f2); v.save('/tmp/v.png')
