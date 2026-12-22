"""Rifà gtvenice/linee-actv.json dal GTFS ACTV. Uso: python3 strumenti/linee-actv.py percorsi.json tabelle.json
percorsi.json = [[chiave, indice linea, indice capolinea, "fermate,…", corse], …] e tabelle.json = [{key, r: routes, h: heads, s: stops}], da data_cache:
  select json_agg(json_build_array(key,r,h,seq,n)) from (select key,r,h,seq,count(*) n from (select key, e->>0 r, e->>2 h, (select string_agg(v, ',' order by o)
    from jsonb_array_elements_text(e->3) with ordinality x(v,o) where o%3=1) seq from data_cache, jsonb_array_elements(pack::jsonb->'trips') e where key='actv_gtfs') q group by 1,2,3,4) z;
  select key, pack::jsonb->'routes' r, pack::jsonb->'heads' h, pack::jsonb->'stops' s from data_cache where key='actv_gtfs';"""
import json,sys,re,math
P=json.load(open(sys.argv[1]));G={r['key']:r for r in json.load(open(sys.argv[2]))}
FM={f[0]:f for f in json.load(open('fermate.json'))['p']}
def norm(n):
    n=n.replace('"','').strip();d=''
    n=re.sub(r'\.?\s*A RICHIESTA?$','',n)
    m=re.search(r'\s([A-H])$',n)
    if m:d=m[1];n=n[:m.start()]
    n=re.sub(r'\.(?=[A-Z])','. ',n) if not re.search(r'S\.M\.E',n) else n
    n=re.sub(r'\s+',' ',n).strip()
    return {'Capannone':'S. Erasmo Capannone','Bacini':'Bacini - Arsenale Nord',"S. Elena-Stadio Penzo":"S. Elena - Stadio Penzo"}.get(n,n),d
g=G['actv_gtfs'];ST={}
def dist(a,b):return math.hypot((a[2]-b[2])*111320,(a[3]-b[3])*78100)
F3={k:(norm(f[1]),f) for k,f in FM.items() if k[0]=='5'}
def res(s):   # fermata GTFS -> pontone 3D (stesso id, o stesso nome piu vicino)
    n,d=norm(s[1])
    if s[0] in F3: return s[0]
    c=sorted((dist(s,f),k) for k,((fn,fd),f) in F3.items() if fn==n)
    if c and (c[0][0]<45): return c[0][1]
    ST.setdefault(s[0],[n,d,s[2],s[3]]);return s[0]
L={}
for p in P:
    if p[0]!='actv_gtfs':continue
    r=g['r'][int(p[1])];s=[res(g['s'][int(x)]) for x in p[3].split(',')];L.setdefault(r[1],[r[2],{}])[1].setdefault(tuple(s),0);L[r[1]][1][tuple(s)]+=p[4]
def nm(i):
    if i in F3:
        k=next((x for x in g['s'] if x[0]==i),None);n,d=norm(k[1]) if k else F3[i][0];return n,(d or F3[i][0][1])
    return ST[i][0],ST[i][1]
sub=lambda a,b:(lambda it:all(x in it for x in a))(iter(b))
out=[];used=set()
order=['1','2','2/','3','4.1','4.2','5.1','5.2','6','9','10','11','12','13','14','15','17','20','22','N','NLN','NMU']
assert set(order)==set(L)
for l in order:
    c,V=L[l];keep=[]
    for s,n in sorted(V.items(),key=lambda x:(-len(x[0]),-x[1])):
        q=[nm(i)[0] for i in s]
        if any(sub(q,[nm(i)[0] for i in k]) for k,_ in keep):continue
        keep.append((s,n))
    keep.sort(key=lambda x:-x[1]);out.append([l,'#'+c.lower(),[list(s) for s,_ in keep]]);used|={i for s,_ in keep for i in s}
    print(l,c,len(V),[(nm(s[0])[0],nm(s[-1])[0],len(s),n) for s,n in keep])
# tutte le fermate 3D (anche i pontoni usati solo da corse corte) col loro nome
f={}
names={nm(i)[0] for i in used}
for i in sorted(used|{k for k in F3 if F3[k][0][0] in names or nm(k)[0] in names}):
    n,d=nm(i);la,lo=(F3[i][1][2:4] if i in F3 else ST[i][2:4]);f[i]=[n,d,round(la,6),round(lo,6)]
json.dump({'fonte':'ACTV, orari navigazione (GTFS aperto), 20/11-23/12/2026','f':f,'l':out},open('gtvenice/linee-actv.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(f),'fuori 3D:',ST);print('3D esclusi',[F3[k][0][0] for k in F3 if k not in f]);print(sorted({v[0] for v in f.values()}))
