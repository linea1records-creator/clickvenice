import time
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    c=pw.chromium.launch_persistent_context('/tmp/prof%d'%time.time(),executable_path='/usr/bin/google-chrome',headless=True,args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-audio-capture=/tmp/voce.wav','--autoplay-policy=no-user-gesture-required'],viewport={'width':390,'height':844})
    p=c.pages[0]; p.on('pageerror',lambda e:print('ERR',str(e)[:300])); p.on('console',lambda m:m.type=='error' and print('CON',m.text[:300]))
    p.goto('http://localhost:8123/generavideo/'); p.wait_for_function('window.GV'); p.wait_for_timeout(2500); p.context.set_offline(True)
    p.click('#esi [data-f="806"]'); p.wait_for_timeout(1200)
    tx=lambda: p.eval_on_selector_all('#cop p','L=>L.map(x=>x.textContent)')
    print(tx()); print(p.inner_text('#nAlt')); p.click('#bAlt'); print(tx())
    def reg():
        p.click('#bReg'); p.wait_for_timeout(500); n=0
        while p.is_visible('#tele'):
            p.click('#teR'); p.wait_for_selector('#teZ [data-t=ok]',timeout=30000); p.click('#teZ [data-t=ok]'); p.wait_for_timeout(300); n+=1
        return n
    print('registrate',reg()); p.click('#bAlt'); print(tx(), p.inner_text('#bReg'))
    print('registrate',reg()); p.click('#bAlt'); print('mancano?',p.is_visible('#bReg'),tx()); p.wait_for_timeout(900); p.screenshot(path='/tmp/w1.png',full_page=True); print('cinque',p.inner_text('#bCin'))
    # voce finta su tutte le frasi del tema, poi cinque video insieme in formato leggero
    p.evaluate('''async()=>{const v=Array.from(VOCI.values())[0];for(const f of [GV.TEMIV[5]])for(const b of frasiT(f))if(!voceDi(b.txt))await voceSalva(b.txt,v);GV.rifai(true)}'''); print('cinque',p.inner_text('#bCin'))
    p.evaluate("QUAL='720'"); t=time.time(); p.click('#bCin'); p.wait_for_timeout(500); p.wait_for_function("document.querySelector('#lav').hidden",timeout=500000); print('5 video',round(time.time()-t)); print(p.evaluate('[ARCH.map(v=>[v.titolo,v.dur]),GV.USATI]'))
    p.click('nav [data-v=voce]'); p.wait_for_timeout(400); p.screenshot(path='/tmp/w2.png'); print(p.inner_text('#voN'))
    p.click('nav [data-v=crea]'); p.click('#mod [data-k="1"]'); p.wait_for_timeout(300); 
    while p.query_selector('#sel button'): p.click('#sel button'); p.wait_for_timeout(150)
    p.click('#esi [data-un]'); p.wait_for_timeout(1200); print(tx()); p.screenshot(path='/tmp/w3.png',full_page=True)
    p.reload(); p.wait_for_function('window.GV'); print('ricarica',p.evaluate('[VOCI.size,GV.P.fun,GV.P.comb,GV.USATI,document.documentElement.scrollWidth]')); c.close()
