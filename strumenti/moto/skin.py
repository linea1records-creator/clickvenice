# livrea «Polizia Locale» della moto d'acqua: stessa immagine del modello di Pietro (gtvenice/moto-acqua.glb), cambiano solo colori e scritte.
# uso: python3 skin.py ../../gtvenice/moto-acqua.glb ../../gtvenice/moto-vigili.webp
import sys,json,struct,io,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
b=open(sys.argv[1],'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);v=j['bufferViews'][j['images'][0]['bufferView']];o=28+n+v.get('byteOffset',0)
A=np.array(Image.open(io.BytesIO(b[o:o+v['byteLength']])).convert('RGB'))
def via(x0,y0,x1,y1,scura=False):   # toglie una scritta: chiara sull'azzurro o blu sul grigio
    R=A[y0:y1,x0:x1];H=cv2.cvtColor(R,cv2.COLOR_RGB2HSV);m=(H[...,1]>70) if scura else ((H[...,1]<115)&(H[...,2]>165))
    A[y0:y1,x0:x1]=cv2.inpaint(R,cv2.dilate(m.astype(np.uint8)*255,np.ones((5,5),np.uint8)),4,cv2.INPAINT_TELEA)
via(366,254,534,296);via(1340,268,1566,313);via(482,608,706,652);via(1514,594,1682,632);via(148,874,364,930);via(1276,38,1400,88,True);via(648,378,772,428,True)
H=cv2.cvtColor(A,cv2.COLOR_RGB2HSV).astype(int);h,s,V=H[...,0],H[...,1],H[...,2];F=A.astype(float);no=np.zeros(h.shape,bool);no[682:812,1618:1706]=True;no[682:790,1810:2020]=True   # lampeggianti e cruscotto restano
# azzurro e blu → blu notte dei vigili (la luce del disegno resta)
blu=(h>95)&(h<118)&(s>70)&(V>100)&~no;k=(V/197.)[...,None];chiaro=np.array([34,54,110.]);W=np.clip((s-60)/60.,0,1)[...,None]*blu[...,None]
F=F*(1-W)+chiaro*np.clip(k,.55,1.35)*W
# tricolore → fascia verde e bianca
rosso=(((h<8)|(h>172))&(s>110)&~no).astype(np.uint8);rosso[682:]=0;rosso=(cv2.dilate(rosso,np.ones((5,3),np.uint8))>0)&((h<20)|(h>150))&(s>8);verde=(h>55)&(h<90)&(s>90)&~no;verde[682:]=False
F[rosso]=[240,243,246];F[verde]=[46,139,87]
im=Image.fromarray(np.clip(F,0,255).astype(np.uint8));d=ImageDraw.Draw(im)
def scritta(t,cx,cy,alt,col,taglio=True,sk=.2,larg=None):
    f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",160);bb=f.getbbox(t);L=Image.new('L',(bb[2]-bb[0]+80,bb[3]-bb[1]),0);ImageDraw.Draw(L).text((-bb[0]+40,-bb[1]),t,font=f,fill=255)
    if taglio: y=int(L.height*.5);ImageDraw.Draw(L).rectangle([0,y-5,L.width,y+5],fill=0)
    L=L.transform(L.size,Image.AFFINE,(1,sk,-sk*L.height/2,0,1,0),Image.BICUBIC);w=int(L.width*alt/L.height) if not larg else larg;L=L.resize((w,alt),Image.LANCZOS);im.paste(Image.new('RGB',L.size,col),(int(cx-w/2),int(cy-alt/2)),L)
B=(255,255,255)
if len(sys.argv)>3 and sys.argv[3]=="yacht":   # moto dello yacht: python3 skin.py ../../gtvenice/moto-acqua.glb ../../gtvenice/moto-yacht.webp yacht
    A2=np.array(im);A2[verde]=[201,164,92];im=Image.fromarray(A2);d=ImageDraw.Draw(im)
    scritta("SERENISSIMA",1330,291,36,B,False);scritta("SERENISSIMA",716,632,36,B,False);scritta("SERENISSIMA",256,890,34,B,False);scritta("VENEZIA",452,273,27,B,False);scritta("VENEZIA",1598,613,27,B,False)
    im.resize((1024,512),Image.LANCZOS).save(sys.argv[2],quality=88,method=6);sys.exit()
scritta("POLIZIA LOCALE",1330,291,36,B);scritta("POLIZIA LOCALE",716,632,36,B);scritta("VENEZIA",452,273,27,B,False);scritta("VENEZIA",1598,613,27,B,False)
scritta("POLIZIA",256,866,40,B);scritta("LOCALE",256,916,40,B)
scritta("PL 07",1338,64,38,(34,54,110),False);scritta("PL 07",710,404,38,(34,54,110),False)
im.save(sys.argv[2],quality=90,method=6);im.save('/home/claude/lav/vig.png') if len(sys.argv)>3 else None
