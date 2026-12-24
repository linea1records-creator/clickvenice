"""Rimpicciolisce le immagini dentro un glb: python3 alleggerisci.py entra.glb esce.glb 2048=1536 1536=768 …
(lato lungo di partenza = lato lungo nuovo). Una texture occupa larghezza × altezza × 5,3 byte di memoria grafica: su iPhone oltre un certo totale Safari ricarica la pagina."""
import sys,json,struct,io
from PIL import Image
a,b=sys.argv[1:3];M={int(x.split('=')[0]):int(x.split('=')[1]) for x in sys.argv[3:]}
D=open(a,'rb').read();n=struct.unpack('<I',D[12:16])[0];j=json.loads(D[20:20+n]);B=D[28+n:];new={}
for i in j['images']:
    v=j['bufferViews'][i['bufferView']];o=v.get('byteOffset',0);im=Image.open(io.BytesIO(B[o:o+v['byteLength']]));L=max(im.size)
    if L in M:
        k=M[L]/L;im=im.convert('RGBA' if im.mode=='RGBA' else 'RGB').resize((round(im.width*k),round(im.height*k)),Image.LANCZOS);f=io.BytesIO();im.save(f,'WEBP',quality=88,method=6);new[i['bufferView']]=f.getvalue();i['mimeType']='image/webp'
out=bytearray()
for q,v in enumerate(j['bufferViews']):
    while len(out)%4:out.append(0)
    o=v.get('byteOffset',0);d=new.get(q,B[o:o+v['byteLength']]);v['byteOffset']=len(out);v['byteLength']=len(d);out+=d
while len(out)%4:out.append(0)
j['buffers'][0]['byteLength']=len(out);J=json.dumps(j,separators=(',',':')).encode();J+=b' '*(-len(J)%4)
open(b,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(out))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(out),0x4E4942)+bytes(out))
