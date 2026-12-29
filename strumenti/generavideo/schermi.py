import os,json
from PIL import Image
APPS={
'nav':dict(n='Navigatore',i='nav',z=[215,215,430],e=[8,8,414,74]),'navbasso':dict(i='nav',z=[215,690,420],e=[0,722,330,72]),
'plan':dict(n='Scelta del percorso',i='plan',z=[215,170,430],e=[14,88,402,104]),'plantx':dict(i='plan',z=[215,170,430],e=[110,145,108,46]),
'secca':dict(n='Secche sulla mappa',i='secca',b='canali0',z=[215,330,400]),'dash':dict(n='Strumenti',i='dash',z=[215,310,410]),'dashmax':dict(i='dash',z=[260,560,330],e=[213,543,186,84]),'bussola':dict(i='dash',z=[215,250,350],e=[106,148,186,40]),
'eco':dict(i='foto_guida',z=[290,440,310],e=[205,378,190,138]),'cruscotto':dict(n='Cruscotto',i='foto_guida',z=[215,300,430]),'blu':dict(n='Cruscotto blu',i='blu',b='foto_guida',tap=[215,38],z=[215,300,430]),
'marea':dict(n='Marea',i='marea',z=[215,215,430],e=[12,74,406,98]),'mareag':dict(i='marea',z=[215,270,420],e=[12,184,406,184]),'mareamm':dict(i='marea',z=[215,460,410],e=[12,380,406,166]),
'correnti':dict(n='Correnti',i='correnti',b='canali0',z=[215,420,410]),'correntio':dict(i='correnti',b='canali0',z=[190,190,340],e=[10,66,170,70]),
'meteo':dict(n='Meteo',i='meteo',z=[215,200,430],e=[12,76,406,106]),'meteoo':dict(i='meteo',z=[215,470,410],e=[12,410,406,120]),'meteo7':dict(i='meteo',z=[215,680,430]),
'umid':dict(n='Umidità',i='umid',z=[215,220,430],e=[12,76,406,98]),'vento':dict(n='Vento',i='vento',z=[215,330,430]),'ventor':dict(i='vento',z=[200,210,390],e=[20,88,330,30]),
'notte':dict(n='Mappa di notte',i='notte',b='mappa0',z=[215,400,430],tap=[215,430]),
'sos':dict(n='Assistente',i='sos',b='mappa0',tap=[390,596],z=[215,500,430]),'soschiama':dict(i='sos',b='mappa0',tap=[390,596],z=[215,250,420],e=[22,158,386,126]),'sosmanda':dict(i='sos',b='mappa0',tap=[390,596],z=[215,650,420],e=[20,715,390,54]),
'segnala':dict(n='Segnala',i='segnala',z=[215,650,430]),'taxi':dict(n='Taxi',i='taxi',b='mappa0',tap=[390,695],z=[215,430,430]),'fermata':dict(n='Orari battelli',i='fermata',z=[215,630,430]),
'gondole':dict(n='Gondole',i='gondole',z=[215,430,420]),'imposts':dict(i='impost',b='mappa0',tap=[390,646],z=[270,420,330],e=[126,416,220,40]),'impost':dict(n='Strumenti della mappa',i='impost',b='mappa0',tap=[390,646],z=[230,330,400]),
'mappa':dict(n='Mappa di Venezia',i='mappa0',z=[215,430,380]),'mappal':dict(n='Mappa della laguna',i='canali0',z=[215,470,380]),'webcam':dict(n='Webcam',i='webcam',b='mappa0',z=[215,330,410]),
'benz':dict(n='Benzinai',i='benz2',z=[215,270,360],e=[230,194,72,40]),'benzs':dict(n='Prezzi benzina',i='benzs',z=[215,680,430]),'cantieri':dict(n='Cantieri',i='cantieri',b='mappa0',z=[215,520,420]),
'velox':dict(n='Velox',i='velox',b='mappa0',z=[215,370,410]),'canali':dict(n='Canali della laguna',i='canali',b='canali0',z=[215,430,420]),'bricv':dict(n='Bricole',i='bricv',b='bricv0',z=[215,370,360]),
'ospcerca':dict(n='Reparti',i='ospcerca',z=[215,340,430]),'stadio':dict(n='Stadio',i='stadio',z=[215,320,430]),'barche':dict(n='Le tue barche',i='barche',z=[215,600,430]),
'mebarca':dict(n='meBarca',i='mebarca',z=[215,320,430]),'offcalc':dict(n='Officina',i='offcalc',z=[215,610,430],e=[16,503,398,172]),'pescaS2':dict(n='Che pesce è',i='pescaS2',z=[215,270,430]),'pescaB':dict(n='Branzino',i='pescaB',z=[215,235,430]),
'pescaTA':dict(n='Pesca adesso',i='pescaTA',z=[215,330,430]),'pescaC':dict(n='In cucina',i='pescaC',z=[215,330,430]),'pescaR':dict(n='Righello',i='pescaR',z=[215,560,430]),'pesca':dict(n='Pesca',i='pesca',z=[215,330,430]),
'merci':dict(n='Trasporti',i='merci',z=[215,560,430]),'mercip':dict(i='merci',z=[215,600,430],e=[16,620,398,98]),'aziende':dict(n='Aziende',i='aziende',z=[215,600,430]),'servizi':dict(n='Servizi',i='servizi',z=[215,330,430]),
}
o='/home/claude/gv/out/generavideo/schermi/'; os.makedirs(o,exist_ok=True)
for f in os.listdir(o):
    if not f.startswith('m3_'): os.remove(o+f)
U=sorted({x[k] for x in APPS.values() for k in('i','b') if k in x}); t=0
for u in U:
    p=f'/tmp/cap/{u}.png'
    if not os.path.exists(p): print('MANCA',u); continue
    m=Image.open(p).convert('RGB'); 
    if m.width<1000: print('piccola',u,m.size)
    if m.width>1075: m=m.resize((1075,2150),Image.LANCZOS)
    m.save(o+u+'.webp',quality=80,method=6); t+=os.path.getsize(o+u+'.webp')
json.dump(APPS,open('/home/claude/gv/assets/apps.json','w'),ensure_ascii=False,separators=(',',':')); json.dump([u for u in U],open('/home/claude/gv/assets/usate.json','w')); print(len(U),t//1024,'KB')
