"""Carta fissa del gioco: imbarcaderi, canali, bricole (gtvenice/carta.json) e secca con la marea a 20 cm (gtvenice/secca.png), dai file in dati/.
Se si rilancia alzare i ?v= in gtvenice.js e in GTV_ASSETS (app.js)."""
import json,base64,struct,zlib,math
R='/home/claude/clickvenice/'
g=json.load(open(R+'dati/server-fondogrid.json'));z=base64.b64decode(g['b64']);W,H=g['W'],g['H'];T=20
Z=[None if v==255 else g['off']+v*g['step'] for v in z]
RAMP=[(-1,(141,110,99)),(0,(183,28,28)),(30,(229,57,53)),(50,(255,109,0)),(75,(255,152,0)),(100,(176,140,0)),(110,(199,160,0)),(120,(222,182,0)),(130,(240,204,0)),(140,(255,224,30)),(150,(255,238,88)),(160,(244,247,130)),(170,(218,240,140)),(180,(190,230,150)),(190,(160,218,160)),(200,(128,222,234))]
def ramp(cm):
    for i in range(1,len(RAMP)):
        if cm<RAMP[i][0]:
            a,ca=RAMP[i-1];b,cb=RAMP[i];a0=max(a,0);f=(cm-a0)/(b-a0) if b>a0 else 0
            return ca if cm>=100 else tuple(round(ca[k]+(cb[k]-ca[k])*f) for k in range(3))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
K=3   # la griglia e' di 75 m: ingrandita con curve morbide, fasce a tinta piena senza righe scure
A=np.array([np.nan if v is None else v*100+T for v in Z],float).reshape(H,W);m=np.isnan(A)
A=A[tuple(nd.distance_transform_edt(m,return_distances=False,return_indices=True))]
q=lambda a:np.asarray(Image.fromarray(a.astype('f4')).resize((W*K,H*K),Image.BICUBIC))
V=q(nd.gaussian_filter(A,.7));ok=(q((~m).astype(float))>.5)&(V<200)
livelli=[-999,0,25,50,75,100,120,140,160,180,200];im=np.zeros((H*K,W*K,4),'u1')
for a,b in zip(livelli,livelli[1:]):
    s=ok&(V>=a)&(V<b);im[s]=((120,12,12) if b<=0 else ramp((a+b)/2))+(255,)
Image.fromarray(im).quantize(16,method=2).save(R+'gtvenice/secca.png',optimize=True)
b=json.load(open(R+'dati/server-bricole.json'))['p'];c=json.load(open(R+'dati/server-canali.json'))
f=[x for x in json.load(open(R+'fermate.json'))['p'] if str(x[0]).startswith('5')]
import re
o={'secca':{'cm':T,'lat0':g['lat0'],'lat1':g['lat1'],'lng0':g['lng0'],'lng1':g['lng1']},'b':[[round(p[0]*1e5),round(p[1]*1e5)] for p in b],'n':c['n'],'c':[[w[0],[round(v/10) for v in w[2]]] for w in c['w']],
 'f':[[round(x[2]*1e5),round(x[3]*1e5),re.sub(r'\s*"[A-Z]"\s*$','',x[1])] for x in f]}
json.dump(o,open(R+'gtvenice/carta.json','w'),separators=(',',':'),ensure_ascii=False)
print(len(o['b']),len(o['c']),len(o['f']),o['f'][:2],[len(w) for w in c['w'][:5]],set(w[1] for w in c['w']))
