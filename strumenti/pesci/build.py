import json,re
raw=json.load(open('raw.json')); K=json.load(open('key2.json')); G=json.load(open('glos.json'))
slug=lambda s: re.sub(r'[^a-z]+','-',s.lower()).strip('-')
def cap(s): 
    s=s.strip().lower(); return s[:1].upper()+s[1:]
# glossario: correzioni del testo a due colonne
for g in G:
    if g['termine']=='BARBIGLIO/I': g['def']='appendici carnose e '+g['def']
    if g['termine']=='SUBTERMINALE' and 'TENTACOLI' in g['def']:
        a,b=g['def'].split(' TENTACOLI',1); g['def']=a; t,d=b.split(':',1); G.append({'termine':'TENTACOLI'+t,'def':d.strip()})
    if g['termine']=='PINNE PARI' and 'PINNE PELVICHE (O VENTRALI):' in g['def']:
        a,b=g['def'].split(' PINNE PELVICHE (O VENTRALI):',1); g['def']=a; G.append({'termine':'PINNE PELVICHE (O VENTRALI)','def':b.strip()})
G.sort(key=lambda g:g['termine'])
# nomi veneziani già usati nell'app (sezione pesca)
VEN={"Dicentrarchus labrax":"Branzin","Sparus aurata":"Orada","Chelon labrosus":"Bosega","Mugil cephalus":"Cievolo","Liza ramada":"Lotregan","Zosterisessor ophiocephalus":"Go","Platichthys flesus":"Passera","Solea solea":"Sfogio","Anguilla anguilla":"Bisato","Diplodus sargus sargus":"Sparo","Diplodus vulgaris":"Sparo","Scomber scombrus":"Scombro","Lithognathus mormyrus":"Mormora","Sardina pilchardus":"Sardela","Engraulis encrasicolus":"Sardon","Mullus barbatus":"Barbon","Trachurus trachurus":"Suro","Atherina boyeri":"Anguela","Scorpaena porcus":"Scarpena","Belone belone":"Bisigola"}
def taglia(t):
    out=[]
    for a,b,u in re.findall(r'(\d+(?:[.,]\d+)?)(?:\s*-\s*(\d+(?:[.,]\d+)?))?\s*(cm|metri|metro|m)\b',t):
        for x in (a,b):
            if x: out.append(float(x.replace(',','.'))*(1 if u=='cm' else 100))
    return max(out) if out else None
def laguna(t):
    s=' '.join(x for x in re.split(r'(?<=\.)\s',t) if re.search(r'[Ll]aguna',x))
    if not s: return None
    for k,ws in [('abbondante',['abbondant','molto comune','estremamente comun']),('rara',['rara','raro','raramente','sporadic','rari']),('occasionale',['occasional','saltuari']),('comune',['comune','frequente','diffus','stanzial','residen','popolazioni']),('presente',['present','frequenta','entra','si spinge','spingers'])]:
        if any(w in s.lower() for w in ws): return k
    return 'presente'
def tut(t):
    tl=t.lower(); f=[]
    if 'alloctona' in tl or 'alloctono' in tl: f.append('alloctona')
    if 'lista rossa' in tl: f.append('lista_rossa')
    if 'protett' in tl or 'berna' in tl or '92/43' in tl: f.append('protetta')
    if 'cites' in tl: f.append('cites')
    if 'invasiv' in tl: f.append('invasiva')
    return f
specie=[]
for x in raw:
    nomi=[cap(n) for n in re.split(r'\s+o\s+',x['nome'])]
    d={'id':slug(x['sci']),'sci':x['sci'],'autore':x['autore'],'nome':nomi[0],'altri_nomi':nomi[1:]}
    if x['sci'] in VEN: d['ven']=VEN[x['sci']]
    for k in ['dimensioni','distribuzione','habitat','riproduzione','alimentazione','tutela']:
        if x.get(k): d[k]=x[k]
    if x.get('nota_iniziale') and 'dimensioni' not in d: d['dimensioni']=re.sub(r'^Dimensioni e caratteri \w+\s*','',x['nota_iniziale'])
    tg=taglia(d.get('dimensioni','')); 
    if tg: d['taglia_max_cm']=round(tg)
    lg=laguna(d.get('distribuzione','')+' '+d.get('habitat',''))
    if lg: d['in_laguna']=lg
    f=tut(d.get('tutela',''));
    if f: d['stato']=f
    d['foto']='pesci/foto/'+slug(x['sci'])+'.webp'
    specie.append(d)
# chiave: coppie di scelte, ogni scelta porta a un'altra coppia o a una specie
chiave={}
for k,v in K.items():
    chiave[k]=[{**({'vai':o['a']} if 'a' in o else {'specie':re.sub(r'[^a-z]+','-',o['specie'].lower()).strip('-')}),'testo':o['testo'],'img':['pesci/chiave/'+f for f in o['img']]} for o in v]
fonte={"titolo":"Click & Fish – Guida ai pesci della Laguna di Venezia – Alto Adriatico","autore":"Elisa Cenci","foto":"AA.VV. (Luca Boscain, Francesco Chiaromonte, Alessandro Duci, Steve Huskey, Laguna Project, Sacha Lobenstein, Gianfranco Mazza, Roberto Pillon, Federica Poli, Ferdinando Quaranta, Alessandro Raho, Emilio Riginella, Giancarlo Sambo, Sub Rimini “Gianni Neri”)","editore":"EUT – Edizioni Università di Trieste, 2015","isbn":"978-88-8303-629-3","licenza":"CC BY-SA 3.0","licenza_url":"https://creativecommons.org/licenses/by-sa/3.0/","online":"http://dbiodbs.units.it/carso/chiavi_pub21?sc=601","note":"Testi delle schede e del glossario ripresi dalla guida (Università di Padova e di Trieste, progetto SiiT). I campi taglia_max_cm, in_laguna e stato sono ricavati dal testo; ven sono i nomi veneziani usati in clickVenice. Questo file è distribuito con la stessa licenza CC BY-SA 3.0."}
cat={"fonte":fonte,"versione":1,"specie":specie,"chiave":{"inizio":1,"coppie":chiave},"glossario":G}
json.dump(cat,open('pesci-laguna.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(specie),len(chiave),len(G))
import collections
print(collections.Counter(s.get('in_laguna') for s in specie))
print([ (s['nome'],s.get('taglia_max_cm')) for s in specie][:40])
print(collections.Counter(tuple(s.get('stato',[])) for s in specie))
