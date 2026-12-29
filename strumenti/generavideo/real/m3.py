# monumenti veri dell'app (glb) fotografati da soli, per la scena "mon"
import sys,os,mimetypes,base64
from playwright.sync_api import sync_playwright
R='/home/claude/clickvenice/'
H='''<body style="margin:0"><canvas id=c width=1300 height=1300></canvas><script type="importmap">{"imports":{"three":"/vendor/three.module.min.js"}}</script><script type=module>
import * as T from "/vendor/three.module.min.js"; import {GLTFLoader} from "/vendor/GLTFLoader.js";
const R=new T.WebGLRenderer({canvas:c,antialias:true,preserveDrawingBuffer:true}); R.outputColorSpace=T.SRGBColorSpace;
window.info=async f=>{const g=await new GLTFLoader().loadAsync("/gtvenice/"+f); window.M=g.scene; const nomi=[];M.traverse(o=>{if(o.name&&nomi.length<14)nomi.push(o.name); if(o.name==='lon')o.visible=false; if(o.isMesh){const m=o.material; if(m&&m.isMeshStandardMaterial){o.material=new T.MeshLambertMaterial({map:m.map,color:m.color,vertexColors:m.vertexColors,transparent:m.transparent,alphaTest:m.alphaTest,opacity:m.opacity,side:m.side,emissive:m.emissive,emissiveMap:m.emissiveMap})}}});const b=new T.Box3().setFromObject(M);return [b.min.toArray().map(Math.round),b.max.toArray().map(Math.round),nomi]};
window.foto=(cam,look,fov,acqua,sole,cielo)=>{const S=new T.Scene();const cv=document.createElement('canvas');cv.width=4;cv.height=256;const x=cv.getContext('2d'),G=x.createLinearGradient(0,0,0,256);G.addColorStop(0,cielo[0]);G.addColorStop(.6,cielo[1]);G.addColorStop(1,cielo[1]);x.fillStyle=G;x.fillRect(0,0,4,256);const tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;S.background=tx;S.fog=new T.Fog(cielo[1],150,900);
 S.add(new T.HemisphereLight(0xdfeeff,0xb59a80,1.7));const d=new T.DirectionalLight(0xfff0d8,2.6);d.position.set(...sole);S.add(d);S.add(M);
 for(const a of acqua){const m=new T.Mesh(new T.PlaneGeometry(a[2],a[3]),new T.MeshLambertMaterial({color:a[5]}));m.rotation.x=-Math.PI/2;m.position.set(a[0],a[4],a[1]);S.add(m)}
 const C=new T.PerspectiveCamera(fov,1,.5,2000);C.position.set(...cam);C.lookAt(...look);R.clippingPlanes=acqua[0][6]?[new T.Plane(new T.Vector3(0,0,-1),acqua[0][6])]:[];R.render(S,C);return document.getElementById('c').toDataURL('image/webp',.86)};window.ok=1;
</script>'''
def route(r):
    p=r.request.url.split('://',1)[1].partition('/')[2].split('?')[0]
    if not p: return r.fulfill(body=H,content_type='text/html')
    f=R+p; r.fulfill(path=f,content_type='text/javascript' if p.endswith('.js') else mimetypes.guess_type(f)[0] or 'application/octet-stream') if os.path.isfile(f) else r.fulfill(status=404,body='')
import json
JOB=json.load(open(sys.argv[1]))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    p=b.new_page(); p.on('pageerror',lambda e:print('ERR',str(e)[:300])); p.route('**/*',route); p.goto('http://localhost/'); p.wait_for_function('window.ok'); u=''
    for n,f,*a in JOB:
        if f!=u: print(f,p.evaluate('f=>info(f)',f)); u=f
        open(f'/tmp/m3/{n}.webp','wb').write(base64.b64decode(p.evaluate('a=>foto(...a)',a).split(',')[1])); print(n,os.path.getsize(f'/tmp/m3/{n}.webp')//1024)
    b.close()
