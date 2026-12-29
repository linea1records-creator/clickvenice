import sys; sys.path.insert(0,'/home/claude/gv/real'); import a4; from a4 import *
def run(s,items,out=OUT,extra=None):
  with sync_playwright() as pw:
    L=dict(LS); L.update(extra or {}); b,p=apri(pw,s=s,ls=L,wait=8000,geo={'latitude':45.4297,'longitude':12.3290,'accuracy':6}); p.evaluate("()=>{const s=document.createElement('style');s.textContent='.maplibregl-ctrl-bottom-right,.maplibregl-ctrl-bottom-left{display:none!important}';document.head.append(s)}")
    for n,S in items:
        for js,w in S: print(n,p.evaluate(js)); p.wait_for_timeout(w)
        p.screenshot(path=f'{out}/{n}.png',timeout=90000)
    b.close()
if __name__=='__main__':
  run(2.5,[('barche',[(SET,50),("()=>{INST.water=false;layerVis();bbChooser()}",2500)]),('sos',[(X,300),("()=>{const s=document.createElement('style');s.textContent='.asurg>b{color:#fff!important}';document.head.append(s);document.querySelector('#fabSos').click()}",2000)])])
