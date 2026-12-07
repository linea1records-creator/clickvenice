import json, math, heapq
W=[]
for ln in open('/tmp/rail/st.txt'):
    ln=ln.strip()
    if not ln: continue
    k,ref,use,lay,ns,gs=ln.split('|')
    W.append(dict(k=k,ref=ref,use=use,lay=int(lay),n=[int(x) for x in ns.split(',')],g=[[float(a) for a in p.split()] for p in gs.split(',')]))
def d(a,b): return math.hypot((a[0]-b[0])*111320,(a[1]-b[1])*111320*math.cos(math.radians(45.44)))
pos={}; adj={}
for w in W:
    if w['k']!='rail': continue
    for i,(n,p) in enumerate(zip(w['n'],w['g'])):
        pos[n]=p
        if i:
            m=w['n'][i-1]; L=d(pos[m],p)
            adj.setdefault(n,[]).append((m,L)); adj.setdefault(m,[]).append((n,L))
# tracce per binario: nodi in ordine (est -> ovest)
tr={}
for w in W:
    if w['k']=='rail' and w['ref'] and w['ref']!='53': tr.setdefault(w['ref'],[]).append(w)
TGT=1067747753
def dij(s,t,pen):
    D={s:0}; P={}; q=[(0,s)]
    while q:
        c,u=heapq.heappop(q)
        if u==t: break
        if c>D[u]: continue
        for v,L in adj.get(u,[]):
            nc=c+L+pen.get((u,v),0)
            if nc<D.get(v,1e18): D[v]=nc; P[v]=u; heapq.heappush(q,(nc,v))
    if t not in D: return None
    p=[t]
    while p[-1]!=s: p.append(P[p[-1]])
    return p[::-1]
bridge=[[45.473705,12.254016],[45.47147,12.258173],[45.470109,12.263537],[45.469932,12.264625],[45.464227,12.280368],[45.460304,12.287343],[45.452474,12.301248],[45.449503,12.306535],[45.449066,12.307306],[45.447836,12.309492],[45.446525,12.312145],[45.445292,12.314334]]
out={'binari':{}, 'rotaie':[], 'marciapiedi':[]}
for ref,ws in tr.items():
    # nodo est: il nodo del binario con longitudine massima
    nodes=[n for w in ws for n in w['n']]
    e=max(nodes,key=lambda n: pos[n][1])
    # percorso: preferisci restare sul binario (lati del binario costano meno)
    own=set()
    for w in ws:
        for a,b in zip(w['n'],w['n'][1:]): own.add((a,b)); own.add((b,a))
    pen={}
    for u in adj:
        for v,L in adj[u]:
            if (u,v) not in own: pen[(u,v)]=L*0.5
    p=dij(e,TGT,pen)
    if not p: print('NO', ref); continue
    pts=[pos[n] for n in p]
    # quanto è lungo il pezzo "proprio" (marciapiede)
    own_len=0
    for a,b in zip(p,p[1:]):
        if (a,b) in own: own_len+=d(pos[a],pos[b])
        else: break
    full=pts+bridge[::-1]
    out['binari'][ref]={'p':[[round(x,6) for x in q] for q in full],'lun':round(own_len)}
    print(ref, round(own_len), len(full))
for w in W:
    if w['k']=='rail': out['rotaie'].append([[round(x,6) for x in q] for q in w['g']])
    elif w['k']=='platform' and len(w['g'])<10: out['marciapiedi'].append({'r':w['ref'].replace(';',' · '),'p':w['g']})
out['ponte']=bridge
json.dump(out,open('/home/claude/clickvenice/dati/binari.json','w'),separators=(',',':'))
