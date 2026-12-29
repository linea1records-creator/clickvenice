import io,base64,json
from playwright.sync_api import sync_playwright
from PIL import Image,ImageDraw
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    p=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page(); p.on('pageerror',lambda e:print('ERR',str(e)[:300])); p.on('console',lambda m:m.type=='error' and print('CON',m.text[:300]))
    p.goto('http://localhost:8123/generavideo/'); p.wait_for_function('window.GV'); p.wait_for_timeout(600); p.screenshot(path='/tmp/v1.png',full_page=True)
    JS='''async ([n,comb,fin,w,h])=>{const V=GV.monta(Object.assign({},GV.P,{fun:[n],comb:{[n]:comb},fin,formato:h>w?"v":w>h?"o":"q",seme:n+comb[0]*7+comb[1]*3}));await GV.schermiDi(V);const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d'),o=[];for(const s of V.shots.slice(0,2)){GV.fotogramma(g,w,h,s.t0+(s.t1-s.t0)*.72,V,{});o.push(c.toDataURL('image/jpeg',.85))}return {o,dur:V.dur,nome:V.nome,n:V.shots.length}}'''
    for blocco,ns in enumerate([[801,802,803],[804,805],[806,807]]):
        W,H=200,356; o=Image.new('RGB',(12*W//1,len(ns)*H))
        for r,n in enumerate(ns):
            for i in range(6):
                x=p.evaluate(JS,[n,[i,i],i,W,H]); 
                if i==0 and r==0: print(x['nome'],round(x['dur'],1),x['n'])
                for j,d in enumerate(x['o']): o.paste(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))),((i*2+j)*W,r*H))
        o.save(f'/tmp/tm{blocco}.jpg',quality=85)
    print(p.evaluate("['ecoscandaglio','marea','benzina','vaporetto','3d','velox','marea e correnti','navigatore'].map(q=>q+': '+GV.cercaF(q).slice(0,3).map(x=>x.f.t).join(', ')+' / '+GV.argomenti(q).map(f=>f.t))"))
    b.close()
