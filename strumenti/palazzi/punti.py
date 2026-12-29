"""gtvenice/palazzi.json: [lat, lng, stile] di un punto dentro ogni palazzo del Canal Grande (nomi e piante OpenStreetMap, ODbL; risposta di Overpass salvata in un file). Stili scelti a mano dal nome.
0 gotico fiorito, 1 gotico in mattoni, 2 marmo coi tondi, 3 rinascimentale bianco. python3 punti.py risposta.json"""
import sys,json,re
from shapely.geometry import Polygon,LineString
from shapely.ops import polygonize,unary_union
G0="Cavalli-Franchetti|Pisani Moretta|Pisani Gritti|Ca' d'Oro|Ca' D'oro|Loredan dell'Ambasciatore|Barbaro|Contarini Fasan|Brandolin|Morosini Brandolin|Bragadin|Sagredo|Falier|Donà della Madoneta|Orio Semitecolo|Genovese|Salviati|Foscari del Prà|Giovannelli|Tiepolo Passi|Gritti|Marcello dei Leoni"
G1="Giustinian|Bernardo|Bembo|Erizzo|Contarini degli Scrigni|Da Mula|Ca' da Mosto|Michiel|Corner Gheltof|Mainella|Nani Mocenigo|Garzoni|Masieri|Wolkoff|Favretto|Duodo|Fondaco del Megio|Priuli Bon|Lanfranchi|Donà|Remer|Querini Dubois|Ca' Foscari|Barbarigo|Fortuny|Foscari Contarini|Zulian|Soranzo|Barzizza|Ca' Farsetti|Ca' Loredan"
G2="Dario|Corner Spinelli|Dal Zaffo|Contarini delle Figure|Camerlenghi|Vendramin Grimani|Manzoni|Malipiero|Ca' del Duca|Gussoni|Fontego dei Turchi|Treves"
SK="Casa Artom|Casa Sicher|Casa Sanlorenzo|Casa Gatti|Casa Volpi|Perducci|Regione Veneto|Biondetti|Venier dei Leoni|Adoldo"
raw=json.load(open(sys.argv[1]));t=raw if 'elements' in raw else None
out=[];nm=[]
for e in t['elements']:
    n=e['tags']['name']
    if re.search(SK,n):continue
    if e['type']=='way':P=Polygon([(p['lon'],p['lat']) for p in e['geometry']])
    else:
        L=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in e['members'] if m['role']=='outer' and len(m.get('geometry',[]))>1];Q=list(polygonize(unary_union(L)))
        if not Q:continue
        P=max(Q,key=lambda p:p.area);H=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in e['members'] if m['role']=='inner' and len(m.get('geometry',[]))>1]
        for h in polygonize(unary_union(H)) if H else []:P=P.difference(h)
    c=P.buffer(0).representative_point();st=0 if re.search(G0,n) else 1 if re.search(G1,n) else 2 if re.search(G2,n) else 3
    if any(abs(c.y-o[0])<2e-5 and abs(c.x-o[1])<2e-5 for o in out):continue
    out.append([round(c.y,6),round(c.x,6),st]);nm.append(n)
json.dump(out,open(sys.argv[2],'w'),separators=(',',':'));print(len(out),[sum(o[2]==k for o in out) for k in range(4)])
