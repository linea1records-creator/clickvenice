import base64,json,os,re,hashlib,shutil
from PIL import Image,ImageDraw
S='/home/claude/gv/';b=lambda p:base64.b64encode(open(p,'rb').read()).decode(); R=lambda f:open(S+'src/'+f,encoding='utf8').read()
h=R('pagina2.html'); mux=open(S+'lib/node_modules/mp4-muxer/build/mp4-muxer.js').read()
lic='/*! mp4-muxer, MIT License, Copyright (c) 2023 Vanilagy */\n'
A={k:f'data:image/{e};base64,'+b(S+f'assets/{k}.{e}') for k,e in [('terra','png'),('laguna','png'),('tvg','webp'),('tvgm','webp'),('cv','webp')]}
js=R('scene.js')+R('scene2.js')+R('scene3.js').replace('%%APPS%%',R('../assets/apps.json'))+R('dati.js')+R('temi.js')+R('suono.js')+R('motore2.js')+R('ui2.js').replace('%%ARCHIVIO%%',R('archivio.js'))
for k,v in [('FONT','data:font/woff2;base64,'+b('/home/claude/avicollipietro-coder/clickvenice/gtvenice/exo2-700.woff2')),('MUX',lic+mux.replace('</script','<\\/script')),('MAPPA',open(S+'assets/mappa.json',encoding='utf8').read()),('ASSET',json.dumps(A)),('JS',js)]: h=h.replace('%%'+k+'%%',v)
o=S+'out/generavideo/'; os.makedirs(o,exist_ok=True); open(o+'index.html','w',encoding='utf8').write(h)
for x in os.listdir(S+'assets/m3'): shutil.copy(S+'assets/m3/'+x,o+'schermi/'+x)
SCH=sorted(os.listdir(o+'schermi')); ver=hashlib.sha1(h.encode()+b''.join(open(o+'schermi/'+x,'rb').read() for x in SCH)).hexdigest()[:8]
open(o+'sw.js','w').write('''// Genera Video: funziona da sola, anche senza rete
const C = "genera-video-%s", F = ["./", "index.html", "manifest.webmanifest", "icona-192.png", "icona-512.png", "icona-180.png"].concat(%s.map(x => "schermi/" + x + ".webp"));
self.addEventListener("install", e => e.waitUntil(caches.open(C).then(c => c.addAll(F.map(u => new Request(u, { cache: "reload" })))).then(() => self.skipWaiting())));
self.addEventListener("activate", e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith("genera-video-") && x !== C).map(x => caches.delete(x)))).then(() => self.clients.claim())));
self.addEventListener("fetch", e => { if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(C).then(c => c.match(e.request.mode === "navigate" ? "index.html" : e.request, { ignoreSearch: true })).then(r => r || fetch(e.request).then(n => { if (n.ok){ const k = n.clone(); caches.open(C).then(c => c.put(e.request.mode === "navigate" ? "index.html" : e.request, k)); } return n; }))); });
'''%(ver,json.dumps([x[:-5] for x in SCH])))
json.dump({"name":"Genera Video","short_name":"Genera Video","description":"Crea video promozionali sul telefono, anche senza rete","id":"./","start_url":"./","scope":"./","display":"standalone","background_color":"#10263f","theme_color":"#10263f","lang":"it","icons":[{"src":"icona-192.png","sizes":"192x192","type":"image/png"},{"src":"icona-512.png","sizes":"512x512","type":"image/png"},{"src":"icona-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}]},open(o+'manifest.webmanifest','w'),indent=1)
N=2048;i=Image.new('RGB',(N,N),'#10263f');d=ImageDraw.Draw(i);d.rounded_rectangle((470,560,1578,1488),190,fill='#ff595e');d.polygon([(880,770),(880,1278),(1300,1024)],fill='#fff')
import math
for y,c in[(1640,'#25a0a5')]: d.line([(x,y+34*math.sin((x-470)/88)) for x in range(520,1530,6)],fill=c,width=62,joint='curve')
for s in(512,192,180): i.resize((s,s),Image.LANCZOS).save(o+f'icona-{s}.png')
print(len(h)//1024,'KB',ver)
