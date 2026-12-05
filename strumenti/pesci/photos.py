import pdfplumber,json,re
pdf=pdfplumber.open('/mnt/user-data/uploads/3932afc7-ClickandFish_Book_ita.pdf')
S=[x['sci'] for x in json.load(open('raw.json'))]
hdr=[]
for pi in range(52,98):
    p=pdf.pages[pi]
    lines=p.extract_text_lines() if hasattr(p,'extract_text_lines') else []
    for L in lines:
        t=L['text'].strip()
        for s in S:
            if re.match(re.escape(s.replace(' sp.',' sp'))+r'\.?( |$)',t) and L['x0']<70:
                hdr.append((pi,L['top'],s))
print(len(hdr))
res={}
for pi in sorted({h[0] for h in hdr}):
    p=pdf.pages[pi]; hs=sorted([h for h in hdr if h[0]==pi],key=lambda h:h[1])
    for im in p.images:
        if im['x1']-im['x0']<60: continue
        # species whose header is closest above the image top
        above=[h for h in hs if h[1]<=im['top']+25]
        h=above[-1] if above else None
        if not h:
            prev=[x for x in hdr if x[0]<pi]
            if not prev: continue
            h=prev[-1]
        res.setdefault(h[2],[]).append((pi,[im['x0'],im['top'],im['x1'],im['bottom']]))
print(len(res), [s for s in S if s not in res])
json.dump(res,open('photos.json','w'))
