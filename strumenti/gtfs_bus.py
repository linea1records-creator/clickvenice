# Orari ACTV di autobus e tram (GTFS aperto actv_aut.zip) ridotti alle corse che passano da Piazzale Roma o dal Tronchetto.
# Uso: python3 strumenti/gtfs_bus.py actv_aut.zip dati/actv-bus.json  — poi la funzione gtfs-bus lo carica nel database.
import zipfile, csv, io, json, math, sys
z = zipfile.ZipFile('sys.argv[1] if len(sys.argv) > 1 else 'actv_aut.zip'')
def rd(n):
    name = [f for f in z.namelist() if f.endswith(n)][0]
    return csv.DictReader(io.TextIOWrapper(z.open(name), encoding='utf-8-sig'))
hav = lambda a,b,c,d: math.hypot((a-c)*111000,(b-d)*78000)
HUBS = [(45.4386,12.3179,450),(45.4405,12.3065,500)]
allS = [[s['stop_id'].strip(), s['stop_name'].strip(), round(float(s['stop_lat']),6), round(float(s['stop_lon']),6)] for s in rd('stops.txt')]
sidx = {s[0]:i for i,s in enumerate(allS)}
hub = [any(hav(s[2],s[3],h[0],h[1])<h[2] for h in HUBS) for s in allS]
routes = [[r['route_id'].strip(), (r.get('route_short_name') or r.get('route_long_name') or '').strip(), (r.get('route_color') or '').strip(), (r.get('route_long_name') or '').strip()] for r in rd('routes.txt')]
ridx = {r[0]:i for i,r in enumerate(routes)}
services = {}
for c in rd('calendar.txt'):
    services[c['service_id'].strip()] = {'g':[1 if c[d].strip()=='1' else 0 for d in ['monday','tuesday','wednesday','thursday','friday','saturday','sunday']], 'da':c['start_date'].strip(), 'a':c['end_date'].strip(), 'piu':[], 'meno':[]}
try:
    for c in rd('calendar_dates.txt'):
        s = services.setdefault(c['service_id'].strip(), {'g':[0]*7,'da':'','a':'','piu':[],'meno':[]})
        (s['piu'] if c['exception_type'].strip()=='1' else s['meno']).append(c['date'].strip())
except IndexError: pass
trips = {}
for t in rd('trips.txt'):
    trips[t['trip_id'].strip()] = [ridx.get(t['route_id'].strip()), t['service_id'].strip(), (t.get('trip_headsign') or '').strip(), [], False]
mins = lambda x: (lambda p: int(p[0])*60+int(p[1])+round(int(p[2] if len(p)>2 else 0)/60))(x.strip().split(':'))
for st in rd('stop_times.txt'):
    t = trips.get(st['trip_id'].strip()); 
    if not t: continue
    si = sidx.get(st['stop_id'].strip())
    if si is None: continue
    a = st['arrival_time'] or st['departure_time']; d = st['departure_time'] or st['arrival_time']
    if not a.strip(): continue
    t[3].append((int(st['stop_sequence']), si, mins(a), mins(d)))
    if hub[si]: t[4] = True
used, stops, heads, hidx, out, usv = {}, [], [], {}, [], set()
n = 0
for tid, t in trips.items():
    if not t[4] or len(t[3]) < 2: continue
    t[3].sort()
    if t[2] not in hidx: hidx[t[2]] = len(heads); heads.append(t[2])
    flat = []
    for seq, si, a, d in t[3]:
        if si not in used: used[si] = len(stops); stops.append(allS[si])
        flat += [used[si], a, d]; n += 1
    out.append([t[0], t[1], hidx[t[2]], flat]); usv.add(t[1])
pack = {'t':0,'fonte':'ACTV — autobus e tram da/per Piazzale Roma (GTFS aperto)','stops':stops,'routes':routes,'heads':heads,'services':{k:services[k] for k in usv if k in services},'trips':out,'size':len(out),'orari':n}
s = json.dumps(pack, ensure_ascii=False, separators=(',',':'))
open(sys.argv[2] if len(sys.argv) > 2 else 'dati/actv-bus.json','w').write(s)
print(len(out), n, len(stops), len(s), sorted({routes[t[0]][1] for t in out})[:80], min(v['da'] for v in pack['services'].values() if v['da']), max(v['a'] for v in pack['services'].values() if v['a']))
