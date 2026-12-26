# scrive i file fissi della beta partendo dagli export di Supabase
import json,gzip,base64,hashlib,re,glob,sys
R=sys.argv[1]+'/dati/'; I=sys.argv[2]+'/'
bus=json.load(open(R+'actv-bus.json'))
print('bus md5',hashlib.md5(json.dumps(bus['trips'],ensure_ascii=False).encode()).hexdigest())
def w(n,o):
    s=json.dumps(o,ensure_ascii=False,separators=(',',':'));open(R+n,'w').write(s);print(n,len(s.encode()),'compresso',len(gzip.compress(s.encode())))
g={d['key']:d['pack'] for d in json.load(open(I+'gtfs.json'))}
w('orari-battelli.json',{k:{x:v for x,v in g[k].items() if x!='orari'} for k in ('actv_gtfs','alilaguna_gtfs')})
w('tratte-battelli.json',{d['key']:d['pts'] for d in json.load(open(I+'vap.json'))})
A={d['key']:d['pack'] for d in json.load(open(I+'acqua.json'))}
un=lambda b:bytearray(gzip.decompress(base64.b64decode(b))) if b else bytearray(32768)
T={};m=0
for k,p in A.items():
    if not k.startswith('acqua14_'):continue
    _,x,y=k.split('_');e=A.get('acquaedit14_%s_%s'%(x,y));b=p['b']
    if e and (e.get('k') or e.get('o')):
        W,K,O=un(b),un(e.get('k')),un(e.get('o'));W=bytes((a|o)&~c&255 for a,o,c in zip(W,O,K));b=base64.b64encode(gzip.compress(W,9,mtime=0)).decode();m+=1
    assert len(un(b))==32768
    T[x+'/'+y]=b
print('tessere',len(T),'corrette a mano',m); w('acqua.json',T)
for f in glob.glob('/tmp/claude-tool-results/*/*'):
    j=json.load(open(f))
    if 'result' not in j or len(j['result'])<800000: continue
    d=json.loads(re.search(r'<untrusted-data-[\w-]+>\n(\[.*\])\n</untrusted',j['result'],re.S)[1])
    if d[0]['key'] in('canali','fondali','fondogrid'):
        for r in d: print(r['key'],list(r['pack'])); w('server-'+r['key']+'.json',r['pack'])
