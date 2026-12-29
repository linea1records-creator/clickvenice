import sys; sys.path.insert(0,'/home/claude/gv/real'); from cap import *
import time
OUT='/tmp/cap'; os.makedirs(OUT,exist_ok=True)
SOLO=set(sys.argv[1].split(',')) if len(sys.argv)>1 and sys.argv[1] else None
B={"id":"b1","name":"Laguna","margin":30,"share":True,"bb":1,"bbCat":"Cofani","bbBrand":"Mardegan / Cantiere MT","model":"Cofano MT 530","colorHull":"#ffffff","colorStripe":"#1fb5a8","colorDeck":"#c89b62","engType":"Fuoribordo","engBrand":"Yamaha","engModel":"F40/70","hp":70,"parts":{"deck":True,"pl":True,"ws":False},"liftType":"Manuale","ztl":"Sì, sono residente a Venezia o nelle isole","hullDraft":25,"engDraft":45,"airDraft":130,"loa":5.3,"beam":2.1,"fuel":"Benzina","misManuali":True}
OFF={"correnti":False,"bricole":False,"velox":False,"boat":True,"d3":True,"cantieri":False,"canali":False,"benzinai":False,"tesori":False,"webcam":False,"actv":False,"alilaguna":False,"gondole":False}
LS={"ln_boats":[B],"ln_boat_active":"b1","ln_ztl_asked":1,"ln_layers":OFF,"ln_inst":{"water":False,"velox":True,"speed":True},"ln_travel":"barca"}
FUEL['s']=[{"id":1,"nome":n,"ind":i,"lat":a,"lng":o,"p":p,"dt":time.strftime('%d/%m/%Y 08:30:00'),"marca":m} for n,i,a,o,p,m in [("Fondamente Nove","Cannaregio",45.445038,12.336954,{"b":1.89,"d":1.79},"Vulcano"),("Sacca Fisola","Giudecca",45.4285,12.3135,{"b":1.93,"d":1.82},"Eni"),("Sant'Elena","Castello",45.4268,12.3632,{"b":1.95,"d":1.85},"Eni"),("Tronchetto","Tronchetto",45.4405,12.3035,{"b":1.87,"d":1.77},"IP")]]
def ly(**k): return "()=>{try{closeSheet()}catch(e){};Object.assign(LY,%s,%s);layerVis();try{paintSet()}catch(e){};try{webcamLayer&&0}catch(e){}}"%(json.dumps(OFF),json.dumps(k))
def go(z,la,lo,b=0,pi=0): return "()=>{try{setFollow(false)}catch(e){};map.jumpTo({center:[%f,%f],zoom:%f,bearing:%f,pitch:%f})}"%(lo,la,z,b,pi)
X="()=>{try{document.querySelector('#txX,#wzX').click()}catch(e){};try{closeSheet()}catch(e){};try{wzClose()}catch(e){};try{document.querySelector('#swX').click()}catch(e){};try{closeDashView()}catch(e){};try{closePlan()}catch(e){};try{closePopups()}catch(e){};try{fsClose()}catch(e){}}"
C=[ # nome, passi (js, attesa)
 ('base',[(ly(),500),(go(13.6,45.4372,12.3335),1500)]),
 ('velox',[(ly(velox=True),1500)]),
 ('webcam',[(ly(webcam=True),1500)]),
 ('benz',[(ly(benzinai=True),500),("()=>loadFuel(true)",2000)]),
 ('cantieri',[(ly(cantieri=True),1500)]),
 ('canali',[(ly(canali=True),500),(go(12.3,45.437,12.35),2000)]),
 ('basel',[(ly(),1500)]),
 ('secca',[("()=>{INST.water=true;drawChart&&drawChart();layerVis()}",3000)]),
 ('secca2',[("()=>{INST.water=true;fondoShow();layerVis()}",4000)]),
 ('correnti',[("()=>{INST.water=false;layerVis();corrShow()}",25000)]),
 ('bric0',[("()=>{corrToggle&&(LY.correnti=false);try{corrHide()}catch(e){}}",500),(ly(),500),(go(16.4,45.4305,12.3445),2000)]),
 ('bric',[(ly(bricole=True),3000)]),
 ('sat',[(X,300)]),
 ('notte',[(ly(),200),(go(13.6,45.4372,12.3335),500),("()=>{store.set('ln_night','on');NIGHT=true;applyNight(true)}",2500)]),
 ('giorno',[("()=>{store.set('ln_night','off');applyNight(true)}",1500)]),
 ('swp',[("()=>openTA()",3500)]),('meteo',[("()=>taMeteoOpen()",2500)]),('umid',[("()=>taUmidOpen()",2500)]),('vento',[("()=>taVentoOpen()",3000)]),('marea',[("()=>taTideOpen()",3000)]),('pescaTA',[("()=>taFishOpen()",3000)]),('soste',[("()=>taStopOpen()",2500)]),('colore',[("()=>{let t=document.querySelector('#taTP');t&&t.remove();taColore('#1fb6ff')}",800)]),('pannello',[("()=>swOpen()",2500)]),
 ('dash',[(X,300),("()=>openDash()",2500)]),
 ('sos',[(X,300),("()=>document.querySelector('#fabSos').click()",1500)]),
 ('assist',[(X,300),("()=>openAssist()",1500)]),
 ('plan',[(X,300),("()=>openPlan({name:'San Marco',lat:45.4335,lng:12.3400})",12000)]),
 ('nav',[("()=>document.querySelector('#rbGo').click()",7000)]),
]
if __name__=='__main__':
  with sync_playwright() as pw:
    b,p=apri(pw,ls=LS,geo={'latitude':45.4395,'longitude':12.3085,'accuracy':6}); p.evaluate("()=>{const s=document.createElement('style');s.textContent='.maplibregl-ctrl-bottom-right,.maplibregl-ctrl-bottom-left{display:none!important}';document.head.append(s)}")
    for n,S in C:
        if SOLO and n not in SOLO: continue
        try:
            for js,w in S: p.evaluate(js); p.wait_for_timeout(w)
            p.screenshot(path=f'{OUT}/{n}.png',timeout=60000)
        except Exception as e: print(n,str(e)[:180])
    b.close()
