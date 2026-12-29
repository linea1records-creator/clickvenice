import json,sys,os,mimetypes
from playwright.sync_api import sync_playwright
R='/home/claude/clickvenice'; NM='/home/claude/gv/real/node_modules'
STYLE={"version":8,"name":"x","sources":{"acqua":{"type":"geojson","data":{"type":"Feature","properties":{},"geometry":{"type":"Polygon","coordinates":[[[11,44.5],[14,44.5],[14,46.5],[11,46.5],[11,44.5]]]}}},"terra":{"type":"geojson","data":"http://localhost/terra.json","maxzoom":17,"tolerance":.1}},
 "layers":[{"id":"background","type":"background","paint":{"background-color":"#f4f1ea"}},{"id":"water","type":"fill","source":"acqua","paint":{"fill-color":"#8ec5e5"}},{"id":"terraferma","type":"fill","source":"terra","paint":{"fill-color":"#c97a63","fill-antialias":False}}]}
CSS=open(NM+'/maplibre-gl/dist/maplibre-gl.css').read(); JS=open(NM+'/maplibre-gl/dist/maplibre-gl.js').read()
import glob
FONT=[f for f in glob.glob(NM+'/@fontsource-variable/plus-jakarta-sans/files/*latin-wght-normal.woff2') if 'ext' not in f][0]
def route(r):
    u=r.request.url; p=u.split('://',1)[1]; host,_,path=p.partition('/'); path=path.split('?')[0].split('#')[0]
    if host=='localhost':
        if path=='terra.json': return r.fulfill(path='/home/claude/gv/real/terra.json',content_type='application/json')
        f=os.path.join(R,path or 'index.html')
        if not os.path.exists(f) and os.path.exists(f+'.html'): f+='.html'
        return r.fulfill(path=f,content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream') if os.path.isfile(f) else r.fulfill(status=404,body='')
    if 'openfreemap.org/styles' in u: return r.fulfill(json=STYLE)
    if 'maplibre-gl' in u: return r.fulfill(body=CSS if '.css' in u else JS,content_type='text/css' if '.css' in u else 'text/javascript',headers={'access-control-allow-origin':'*'})
    if 'fonts.googleapis' in u: return r.fulfill(body="@font-face{font-family:'Plus Jakarta Sans';font-weight:200 800;src:url(https://fonts.gstatic.com/pjs.woff2) format('woff2')}",content_type='text/css')
    if 'pjs.woff2' in u: return r.fulfill(path=FONT,content_type='font/woff2',headers={'access-control-allow-origin':'*'})
    if 'open-meteo' in u: return r.fulfill(json=meteo(u),headers={'access-control-allow-origin':'*'})
    if 'supabase' in u:
        H={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
        if r.request.method=='OPTIONS': return r.fulfill(status=204,headers=H)
        if 'tipo=marea' in u: return r.fulfill(json={'cm':38,'stazione':'Punta Salute'},headers=H)
        if 'tipo=previsione' in u: return r.fulfill(json=prev(),headers=H)
        if 'carburanti' in u: return r.fulfill(json=FUEL,headers=H)
        for k,v in STUB.items():
            if k in u: return r.fulfill(json=v,headers=H)
        return r.fulfill(status=404,body='{}',headers=H)
    r.abort()
STUB={}
FUEL={'at':0,'s':[]}
def meteo(u):
    from urllib.parse import urlparse,parse_qs
    import datetime,math,random
    q={k:v[0] for k,v in parse_qs(urlparse(u).query).items()}; la=q['latitude'].split(','); now=datetime.datetime.now(datetime.timezone.utc) if q.get('timezone')=='GMT' else datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1)))
    def val(k,h):
        d=math.sin((h-9)/24*6.283); return {'temperature_2m':round(16+4*d,1),'apparent_temperature':round(15+4*d,1),'relative_humidity_2m':round(66-9*d),'weather_code':[2,1,2,3,2][h%5],'wind_speed_10m':round(13+5*d,1),'wind_direction_10m':52,'wind_gusts_10m':round(22+6*d,1),'pressure_msl':1012+round(d*2),'surface_pressure':1012+round(d*2),'visibility':24000,'precipitation_probability':[0,5,10,0][h%4],'dew_point_2m':8,'cloud_cover':35,'is_day':1 if 6<h%24<18 else 0,'uv_index':3}.get(k,0)
    def one(i):
        o={}; 
        if 'current' in q: o['current']={'time':now.strftime('%Y-%m-%dT%H:00'),**{k:val(k,11+i%4) for k in q['current'].split(',')}}
        if 'hourly' in q:
            b=now.replace(minute=0)-datetime.timedelta(hours=int(q.get('past_hours',now.hour))); n=int(q.get('forecast_hours',168))+8; o['hourly']={'time':[(b+datetime.timedelta(hours=j)).strftime('%Y-%m-%dT%H:00') for j in range(n)],**{k:[val(k,(b.hour+j)) for j in range(n)] for k in q['hourly'].split(',')}}
        if 'daily' in q:
            c={'weather_code':[2,1,61,3,2,0,1],'temperature_2m_max':[20,21,17,18,20,22,21],'temperature_2m_min':[12,12,11,10,11,12,13],'precipitation_probability_max':[5,0,80,20,5,0,5],'wind_speed_10m_max':[18,14,31,22,15,11,12],'wind_gusts_10m_max':[27,21,46,33,24,18,19],'relative_humidity_2m_min':[55,56,70,61,58,54,57],'relative_humidity_2m_max':[78,80,93,85,79,77,82],'precipitation_sum':[0,0,8,1,0,0,0],'wind_direction_10m_dominant':[50]*7}
            o['daily']={'time':[(now+datetime.timedelta(days=j)).strftime('%Y-%m-%d') for j in range(7)],**{k:c.get(k,[now.strftime('%Y-%m-%dT07:10')]*7) for k in q['daily'].split(',')}}
        return o
    return [one(i) for i in range(len(la))] if len(la)>1 else one(0)
def apri(pw,w=430,h=860,s=2,ls=None,geo=None,url='http://localhost/',wait=9000):
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--disable-background-networking','--disable-component-update','--disable-sync'])
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=s,service_workers='block',locale='it-IT',timezone_id='Europe/Rome',is_mobile=True,has_touch=True,geolocation=geo,permissions=['geolocation'] if geo else [])
    c.route('**/*',route); P={"n":"prova"}
    c.add_init_script("try{if(!localStorage.ln_iv){localStorage.ln_iv=1;const o=%s;for(const k in o)localStorage.setItem(k,typeof o[k]==='string'?o[k]:JSON.stringify(o[k]))}}catch(e){}"%json.dumps(ls or {}))
    p=c.new_page(); p.on('pageerror',lambda e:print('ERR',str(e)[:160])); p.goto(url); p.wait_for_timeout(wait); return b,p

def prev():
    import datetime
    n=datetime.datetime.now().replace(minute=0,second=0,microsecond=0)+datetime.timedelta(hours=1); L=[]
    for i,(h,cm,t) in enumerate([(-10,-18,'min'),(-3,-22,'min'),(3,78,'max'),(9,5,'min'),(15,62,'max'),(21,-25,'min'),(28,74,'max'),(34,2,'min'),(40,58,'max'),(47,-20,'min')]): L.append({'when':(n+datetime.timedelta(hours=h)).strftime('%Y-%m-%d %H:%M:%S'),'cm':cm,'tipo':t})
    return {'pts':L[1:]}
