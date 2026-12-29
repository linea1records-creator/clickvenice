import sys; sys.path.insert(0,'/home/claude/gv/real'); from a3 import *
import a3
E="()=>{LY.webcam=%s;LY.gondole=%s;try{mkVis()}catch(e){}}"
EV="()=>{const I=n=>isoDay(new Date(Date.now()+n*864e5));EVENTS=[['Notte al Piccolo Mondo','Piccolo Mondo',0],['Serata house','Il Muretto',1],['Capodanno in laguna','Argo 16',4]].map((x,i)=>({id:i+1,title:x[0],kind:'disco',place:x[1],day_from:I(x[2]),day_to:I(x[2]),hour:'23:00',info:'Serata di esempio',lat:45.43,lng:12.33}));eventsAt=Date.now()}"
SET="()=>{const s=document.createElement('style');s.id='nl';s.textContent='#depthLegend{display:none!important}';document.head.append(s)}"
C2=[
 ('webcam',[(SET,100),(ly(),200),(go(13.6,45.4372,12.3335),500),(E%('true','false'),1500)]),
 ('bricv0',[(E%('false','false'),200),(go(15.2,45.4275,12.3555,20,55),2500)]),
 ('bricv',[(ly(bricole=True),200),("()=>{drawBricole();layerVis()}",3500)]),
 ('gondole',[(ly(gondole=True),200),(go(15.3,45.4335,12.3330),500),(E%('false','true'),3500)]),
 ('actv',[(ly(actv=True),200),(E%('false','false'),200),(go(14.2,45.4372,12.3335),7000)]),
 ('foto_guida',[(X,300),(ly(velox=True,canali=True),300),("()=>onPos({coords:{latitude:45.4297,longitude:12.3290,accuracy:4,speed:2.9,heading:78},timestamp:Date.now()})",1200),("()=>{onPos({coords:{latitude:45.42975,longitude:12.32935,accuracy:4,speed:2.9,heading:78},timestamp:Date.now()});openTA()}",3500)]),
 ('marea',[("()=>taTideOpen()",3000)]),('umid',[("()=>taUmidOpen()",2500)]),
 ('blu',[("()=>{let t=document.querySelector('#taTP');t&&t.remove();taColore('#1fb6ff')}",1000)]),('verde',[("()=>taColore('#22e06b')",1000)]),
 ('dash',[("()=>{taColore('#ff2a1f');closeTA();openDash()}",2500)]),
 ('plan',[(X,300),("()=>openPlan({name:'San Marco',lat:45.4335,lng:12.3400})",13000)]),
 ('nav',[("()=>document.querySelector('#rbGo').click()",9000)]),
 ('navalto',[("()=>{setFirstPerson(false)}",3000)]),
 ('piedi',[("()=>{stopNav&&stopNav();store.set('ln_travel','piedi');openPlan({name:'Rialto',lat:45.4380,lng:12.3359})}",9000)]),
 ('taxi',[(X,300),("()=>taxiStart()",2500)]),
 ('benz2',[(X,300),(ly(benzinai=True),200),(go(13.2,45.4365,12.3330),2500)]),
 ('benzs',[("()=>openFuel(FUEL[0])",1500)]),
 ('cants',[(X,200),(ly(cantieri=True),200),("()=>openCantiere(CANTIERI[3])",1500)]),
 ('trsel',[(X,200),("()=>trSel()",1200)]),('trbat',[("()=>trSel('battelli')",1500)]),
 ('fermata',[(X,200),("()=>openFermata('San Marco',45.4325,12.3376)",7000)]),
 ('stadio',[(X,200),("()=>openStadium({full:'Stadio Penzo',k:'stadio'})",2500)]),
 ('servizi',[(X,200),("()=>setMode('ship')",2500)]),
 ('merci',[("()=>merciPick()",1500)]),('aziende',[(X,200),("()=>aziendeOpen()",1500)]),('disco',[(X,200),(EV,100),("()=>openDiscos()",2500)]),
 ('pesca',[(X,200),("()=>fsOpen()",2500)]),('pescaR',[("()=>fsRuler(null)",1500)]),('pescaA',[(X,200),("()=>{fsOpen();fsAlbum()}",2500)]),('pescaB',[(X,200),("()=>{fsOpen();fsBranzin()}",3000)]),('pescaS',[(X,200),("()=>{fsOpen();fsScan()}",2000)]),
 ('officina',[(X,200),("()=>setMode('mybarca')",4000),("()=>openOfficina()",2500)]),
 ('mebarca',[(X,200),("()=>setMode('mybarca')",7000)]),
 ('catalogo',[("()=>bbOpen({})",3000)]),
 ('my',[(X,200),("()=>{const m=document.querySelector('#bbX');setMode('my')}",2500)]),
 ('segnala',[(X,200),("()=>{setMode('nautica');lagForm(45.4297,12.3290)}",2500)]),
 ('scioperi',[(X,200),("()=>openStrikes()",1500)]),
 ('ospedale',[(X,200),("()=>setMode('nautica')",300),(go(17.2,45.4395,12.3420),6000)]),
 ('lavora',[(X,200),("()=>goLavora()",2500)]),
]
def bric():
    import json,math,random
    D=json.load(open(R+'/dati/server-canali.json')); random.seed(4); L=[]
    # coppie di bricole lungo i canali di laguna (posizioni di esempio)
    W=D.get('ways') or D.get('w') or []
    return D

GR=[
 'webcam,bricv0,bricv,gondole,actv,foto_guida,marea,umid,blu,verde,dash'.split(','),
 'plan,nav,navalto'.split(','), ['piedi'], ['taxi'],
 'benz2,benzs,cants,trsel,trbat,fermata,stadio,servizi,merci,aziende,disco'.split(','),
 'pesca,pescaR,pescaA2,pescaB,pescaS2,pescaC'.split(','), ['officina','offcalc'], ['mebarca'], ['catalogo'], ['my','myf','amici'], ['segnala'], 'scioperi,treni,bus,aerei'.split(','), ['ospedale','ospcerca'], ['lavora'], ['food','market'], ['impost'],['mappa0','velox','benz','cantieri','canali0','canali','secca','correnti','notte','swp','meteo','vento','pescaTA','sos','sat0'],
]
D=dict(C); D.update(dict(C2))
OP="()=>{document.querySelector('#nl')&&document.querySelector('#nl').remove()}"
D.update({
 'mappa0':[(SET,50),(ly(),500),(go(13.6,45.4372,12.3335),1500)],'canali0':[(ly(),300),(go(12.3,45.437,12.35),2000)],'canali':[(ly(canali=True),1500)],
 'secca':[(OP,50),(ly(),100),("()=>{INST.water=true;fondoShow();layerVis()}",5000)],
 'correnti':[(SET,50),("()=>{INST.water=false;layerVis();corrShow()}",30000)],
 'notte':[("()=>{LY.correnti=false;try{corrHide()}catch(e){}}",200),(ly(),200),(go(13.6,45.4372,12.3335),500),("()=>{store.set('ln_night','on');NIGHT=true;applyNight(true)}",2500)],
 'swp':[("()=>{store.set('ln_night','off');applyNight(true);openTA()}",3500)],
 'cants':[(X,200),(ly(cantieri=True),200),("()=>openCantiere(CANT.find(c=>/riz|biasin|selva/i.test(c.n||c.nome||''))||CANT[3])",1500)],
 'pescaA2':[("()=>{fsHub();fsHubWire();const b=[...document.querySelectorAll('button')].find(x=>/Album della laguna/.test(x.textContent));b.click()}",3500)],
 'pescaS2':[("()=>{fsPop();fsPop();fsHub();fsHubWire();const b=[...document.querySelectorAll('button')].find(x=>/Cosa ho preso/.test(x.textContent));b.click()}",2500)],
 'pescaC':[("()=>{fsPop();fsPop();const b=[...document.querySelectorAll('button')].find(x=>/Dal secchio/.test(x.textContent));b.click()}",2500)],
 'offcalc':[("()=>{const s=document.querySelector('#sheet .sheet-in,#sheetIn');(s.parentElement).scrollTop=520;s.scrollTop=520}",800)],
 'mbmine':[("()=>document.querySelector('#mbInfo').click()",2500)],
 'myf':[("()=>{setPfTab('friends')}",1500)],'amici':[("()=>{try{setPfTab('stati')}catch(e){}}",1500)],
 'treni':[(X,200),("()=>trGo('treni','stl')",5000)],'bus':[(X,200),("()=>{document.querySelector('#bdX').click();openProma({luogo:'proma',full:'Piazzale Roma',k:'bus'})}",6000)],
 'aerei':[(X,200),("()=>{const e=document.querySelector('#prPg');e&&e.remove();openStation({k:'aerei',full:'Aeroporto Marco Polo',luogo:''})}",3000)],
 'ospcerca':[("()=>ospSheet()",2500)],
 'food':[("()=>setMode('food')",2500)],'market':[("()=>setMode('market')",2500)],
 'impost':[(ly(velox=True,benzinai=True,webcam=True),300),("()=>document.querySelector('#fabSet').click()",1200)],
 'sat0':[(X,300)],
})
MV="()=>onPos({coords:{latitude:45.42905,longitude:12.32960,accuracy:4,speed:3,heading:75},timestamp:Date.now()})"
D['plan']=[(SET,50),(MV,800),("()=>openPlan({name:'San Marco',lat:45.4326,lng:12.3408})",13000)]
CS="()=>{try{closeSheet()}catch(e){}}"
D['plan'].append((CS,800)); D['piedi'].append((CS,800))
D['secca']=[(OP,50),(ly(),100),("()=>{INST.water=true;drawChart();fondoShow();layerVis()}",3000),("()=>{INST.water=true;drawChart();layerVis()}",3500)]
D['nav']=[("()=>document.querySelector('#rbGo').click()",5000),(MV,6000)]
D['navalto']=[("()=>{setFirstPerson(false)}",1500),("()=>{setFollow(false);map.jumpTo({center:[12.3345,45.4305],zoom:15.1,bearing:0,pitch:0})}",2500)]
for k in ('benz2','fermata','officina','servizi','ospedale','segnala','impost','taxi','piedi'): D[k]=[(SET,50)]+D[k]
if __name__=='__main__':
  LS2=dict(LS); pts=[]
  import math
  def line(a,b,off):
    n=int(math.hypot((b[0]-a[0])*111320,(b[1]-a[1])*78300)/70)
    for i in range(n+1):
        f=i/max(1,n); la=a[0]+(b[0]-a[0])*f; lo=a[1]+(b[1]-a[1])*f; dx=(b[1]-a[1])*78300; dy=(b[0]-a[0])*111320; l=math.hypot(dx,dy)
        for q in (-1,1): pts.append([round(la-q*dx/l*off/111320,7),round(lo+q*dy/l*off/78300,7),'red' if q<0 and i%4==0 else 'green' if i%4==0 else ''])
  line((45.4285,12.3480),(45.4275,12.3640),45); line((45.4275,12.3640),(45.4330,12.3800),45); line((45.4262,12.3440),(45.4180,12.3390),40)
  LS2['ln_bricole_v1']={'t':int(time.time()*1000),'p':pts}
  LS2['ln_boat_std']=False; LS2['ln_bbask']=1; LS2['ln_profile']={"clickname":"marco","name":"Marco"}; LS2['ln_age']=30
  with sync_playwright() as pw:
   for g in GR:
    if SOLO and not SOLO&set(g): continue
    L=dict(LS2)
    if 'my' not in g and 'segnala' not in g and 'lavora' not in g: L.pop('ln_profile')
    b,p=apri(pw,s=2.5 if not os.environ.get('LO') else 1,ls=L,wait=7000,geo={'latitude':45.4297,'longitude':12.3290,'accuracy':6}); p.evaluate("()=>{const s=document.createElement('style');s.textContent='.maplibregl-ctrl-bottom-right,.maplibregl-ctrl-bottom-left{display:none!important}';document.head.append(s)}")
    for n in g:
        try:
            for js,w in D[n]: p.evaluate(js); p.wait_for_timeout(w)
            p.evaluate("()=>{try{['water','terraferma'].forEach(i=>map.setLayoutProperty(i,'visibility','visible'))}catch(e){}}"); p.wait_for_timeout(500)
            p.screenshot(path=f'{OUT}/{n}.png',timeout=60000)
        except Exception as e: print(n,str(e).split('\n')[0][:180])
    b.close()
