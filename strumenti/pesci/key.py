import pdfplumber,re,json
pdf=pdfplumber.open('/mnt/user-data/uploads/3932afc7-ClickandFish_Book_ita.pdf')
entries=[]
for pi in range(26,52):
    p=pdf.pages[pi]
    ws=[w for w in p.extract_words() if w['top']<780]
    nums=[w for w in ws if w['x0']<76 and re.fullmatch(r'\d{1,3}',w['text'])]
    if not nums: continue
    rows=[{'n':int(w['text']),'y':w['top'],'L':[],'R':[],'pg':pi,'img':[]} for w in nums]
    for w in ws:
        if w in nums: continue
        r=min(rows,key=lambda r:abs((w['top'])-r['y']))
        (r['R'] if w['x0']>=430 else r['L']).append(w)
    for im in p.images:
        cy=(im['top']+im['bottom'])/2
        r=min(rows,key=lambda r:abs(cy-r['y']))
        r['img'].append([round(im['x0']),round(im['top']),round(im['x1']),round(im['bottom'])])
    for r in rows:
        L=' '.join(w['text'] for w in sorted(r['L'],key=lambda w:(round(w['top']/4),w['x0'])))
        R=' '.join(w['text'] for w in sorted(r['R'],key=lambda w:(round(w['top']/4),w['x0'])))
        entries.append({'n':r['n'],'testo':L,'va':R,'pg':pi,'img':r['img']})
# group couplets
K={}
for e in entries:
    va=e['va']; tgt={'a':int(va)} if re.fullmatch(r'\d+',va) else {'specie':re.sub(r'\s*\(?[A-Z][^()]*\d{4}\)?$','',va).strip(),'full':va}
    K.setdefault(e['n'],[]).append({'testo':e['testo'],**tgt,'pg':e['pg'],'img':e['img']})
print(len(K), max(K))
bad=[k for k,v in K.items() if len(v)<2]
print('single',bad)
for k in list(K)[:3]: print(k,K[k])
json.dump(K,open('key.json','w'),ensure_ascii=False,indent=1)
sp=sorted({o['specie'] for v in K.values() for o in v if 'specie' in o}); print(len(sp)); print(sp)
