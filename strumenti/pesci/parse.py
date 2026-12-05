import re,json
t=open('/tmp/cf.txt').read()
notes=t[t.index('Note alle specie\n'):t.index('Bibliografia\n') if 'Bibliografia\n' in t else None]
idx=t[t.index('Indice delle specie'):].replace('\f','')
sci=[]
for m in re.finditer(r'^([A-Z][a-z]+ [a-z]+(?: [a-z]+)?(?: sp\.)?)\.?[ \t]*(\(?[^.\n]*?\d{4}\)?)?[ \t]*\.{3,}',idx,re.M):
    sci.append((re.sub(r' sp\.?$',' sp.',m.group(1).strip()),(m.group(2) or '').strip()))
print(len(sci))
# remove page numbers and form feeds
lines=[l for l in notes.split('\n') if not re.fullmatch(r'\s*\d{1,3}\s*',l)]
body='\n'.join(lines).replace('\f','')
# find headers
pos=[]
for s,a in sci:
    k=re.escape(s)
    m=re.search(r'^'+k+r'\.?( [^\n]*)?\n',body,re.M)
    if not m: print('NOHDR',s)
    pos.append((m.start(),s,a,m))
pos.sort()
out=[]
F=['Dimensioni e caratteri distintivi','Dimensioni e caratteri specifici','Distribuzione in Italia','Distribuzione','Habitat preferenziali','Biologia [Rr]iproduttiva','Alimentazione','Autoctonia e norme di tutela']
KEY=['dimensioni','dimensioni','distribuzione','distribuzione','habitat','riproduzione','alimentazione','tutela']
for i,(p,s,a,m) in enumerate(pos):
    end=pos[i+1][0] if i+1<len(pos) else len(body)
    blk=body[p:end]
    hl=blk.split('\n',2)
    nome=hl[1].strip()
    txt=hl[2] if len(hl)>2 else ''
    # collapse layout: lines contain text possibly followed by big whitespace (image col) - just strip
    txt=' '.join(x.strip() for x in txt.split('\n') if x.strip())
    txt=re.sub(r'\s+',' ',txt)
    txt=re.sub(r'(\w)- (\w)',lambda mm: mm.group(1)+mm.group(2) if mm.group(2).islower() else mm.group(0),txt)
    d={'sci':s,'autore':a.strip('() '),'nome':nome}
    # split by field names
    pat='('+'|'.join(f if '[' in f else re.escape(f) for f in F)+')'
    parts=re.split(pat,txt)
    pre=parts[0].strip()
    if pre: d['nota_iniziale']=pre
    for j in range(1,len(parts),2):
        nm=parts[j].replace('Riproduttiva','riproduttiva').replace('Biologia riproduttiva','Biologia [Rr]iproduttiva'); d[KEY[F.index(nm)]]=parts[j+1].strip()
    out.append(d)
json.dump(out,open('/tmp/cfw/raw.json','w'),ensure_ascii=False,indent=1)
for d in out: print(d['sci'],'|',d['nome'],'|',[k for k in KEY if k in d], len(d.get('dimensioni','')))
