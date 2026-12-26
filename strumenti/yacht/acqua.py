# Mappa dell'acqua (M.npy) per rotta.py. acqua14.json = righe di data_cache con chiave acqua14_x_y (Supabase). Lanciare da questa cartella.
import json,base64,gzip,numpy as np,math
from PIL import Image,ImageDraw
M=None
def px(la,lo):
    n=16384;return ((lo+180)/360*n-8752)*512,((1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n-5862)*512
def carica():
    t=json.load(open('acqua14.json'))['result']
    i=t.index('\n[');j=t.rindex(']');M=np.zeros((5*512,5*512),np.uint8)+2
    for r in json.loads(t[i+1:j+1]):
        _,x,y=r['key'].split('_');x=int(x)-8752;y=int(y)-5862
        b=np.frombuffer(gzip.decompress(base64.b64decode(r['b'])),np.uint8);M[y*512:y*512+512,x*512:x*512+512]=np.unpackbits(b,bitorder='little').reshape(512,512)
    return M
def img(M):return Image.fromarray(np.array([[60,60,60],[60,140,160],[120,0,0]],np.uint8)[M])
if __name__=='__main__':
    M=carica();im=img(M);d=ImageDraw.Draw(im)
    p=json.load(open('../../gtvenice/inizio.json'))['p'];d.line([px(a[0],a[1]) for a in p],fill=(255,220,0),width=3)
    for la in np.arange(45.41,45.45,.005):d.text(px(la,12.3645),'%.3f'%la,fill=(255,255,255))
    for lo in np.arange(12.31,12.39,.005):d.text(px(45.4255,lo),'%.3f'%lo,fill=(255,255,255))
    x,y=px(45.430523,12.367644);d.ellipse((x-6,y-6,x+6,y+6),fill=(255,0,0))
    im.crop((500,1300,2300,2300)).save('m.png')
