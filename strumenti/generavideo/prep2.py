import json,re
src=open('prep.py').read(); src=src.replace("json.dump({'w'","0 and json.dump({'w'"); exec(src)
# laguna intera, 1/4
xs=range(8747,8760); ys=range(5859,5880)
def t2(k): return tile(k) if k in D else np.full((512,512),9,np.uint8)
rows=[]
for y in ys: rows.append(np.hstack([t2(f'{x}/{y}')[::4,::4] for x in xs]))
G=np.vstack(rows); print('laguna',G.shape,'mancanti',(G==9).mean())

H,Wd=G.shape; yy,xx=np.mgrid[0:H,0:Wd]
land=np.where(G==9,(xx<128)|(yy<128)|((xx>1150)&(yy<256))|((xx>1400)&(yy<512))|((xx<384)&(yy>1270)),G==0)
op=N.binary_opening(land,iterations=2); land=N.binary_dilation(op,iterations=2)&land
Image.fromarray((land*255).astype(np.uint8)).convert('1').save('assets/laguna.png')
def pl(la,lo):
    n=2**14; return [round(((lo+180)/360*n-8747)*128),round(((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n-5859)*128)]
LU={'Venezia':(45.4360,12.3350),'Piazzale Roma':(45.4382,12.3187),'Aeroporto Marco Polo':(45.5046,12.3390),'Mestre':(45.4826,12.2320),'Murano':(45.4570,12.3530),'Burano':(45.4855,12.4170),'Lido':(45.4177,12.3683),'Tronchetto':(45.4402,12.3064),'Chioggia':(45.2190,12.2790),'Pellestrina':(45.2720,12.3010),'Bocca di Lido':(45.4260,12.4260),'Malamocco':(45.3380,12.3200),'Ponte':(45.4760,12.2760)}
LU={k:pl(*v) for k,v in LU.items()}
# alternative vere: si vietano i tratti della prima strada
def path2(a,b,ban):
    best=set(); st=[max(adj,key=lambda k:len(adj[k]))]; best.add(st[0])
    while st:
        u=st.pop()
        for v,_ in adj[u]:
            if v not in best: best.add(v); st.append(v)
    f=lambda z:min(best,key=lambda k:math.hypot((k[0]-z[0])*111320,(k[1]-z[1])*78300)); a,b=f(a),f(b); h=[(0,a)];ds={a:0};pv={}
    while h:
        d,u=heapq.heappop(h)
        if u==b: break
        if d>ds[u]: continue
        for v,w in adj[u]:
            w2=w*(6 if (u,v) in ban or (v,u) in ban else 1)
            if d+w2<ds.get(v,1e9): ds[v]=d+w2;pv[v]=u;heapq.heappush(h,(d+w2,v))
    r=[b]
    while r[-1]!=a: r.append(pv[r[-1]])
    r=r[::-1]; return r,sum(math.hypot((p[0]-q[0])*111320,(p[1]-q[1])*78300) for p,q in zip(r,r[1:]))
def pk(r,l): return {'m':round(l),'p':[round(v) for z in r for v in pr(*z)]}
a,b=(45.4391,12.3177),(45.4322,12.3390); r1,l1=path2(a,b,set()); e1=set(zip(r1,r1[1:])); r2,l2=path2(a,b,e1); r3,l3=path2(a,b,e1|set(zip(r2,r2[1:])))
k=len(r1)*2//5; r4,l4=path2(r1[k],b,set(zip(r1[k:],r1[k+1:])))
print('alt',round(l1),round(l2),round(l3),'devia',round(l4),len(r4))
X={'A':pk(r1,l1),'B':pk(r2,l2),'C':pk(r3,l3),'R':pk(r4,l4),'k':k/len(r1)}
old=json.load(open('assets/mappa.json')); old['alt']=X; old['lu']=LU; json.dump(old,open('assets/mappa.json','w'),separators=(',',':'),ensure_ascii=False)
v=Image.new('RGB',(X1-X0,Y1-Y0),(37,160,165)); L=Image.open('assets/terra.png').convert('L'); v.paste((16,38,63),mask=L); dr=ImageDraw.Draw(v)
for q,c in [('A',(255,90,94)),('B',(255,196,46)),('C',(255,255,255)),('R',(180,80,255))]: p=X[q]['p']; dr.line(list(zip(p[::2],p[1::2])),fill=c,width=8)
v.save('/tmp/alt.png')
