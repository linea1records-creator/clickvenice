import numpy as np, cv2, math, cairocffi as cairo, io
from PIL import Image
def noise(w,h,cells,seed,octv=5,per=True):
    R=np.random.RandomState(seed);o=np.zeros((h,w),np.float32);a=1;s=0
    for k in range(octv):
        c=cells*2**k;cy=max(1,round(c*h/w))
        if c>w//2:break
        g=R.rand(cy,c).astype(np.float32);g=np.pad(g,2,mode='wrap');q=cv2.resize(g,None,fx=w/c,fy=h/cy,interpolation=cv2.INTER_CUBIC);x,y=int(2*w/c),int(2*h/cy);q=q[y:y+h,x:x+w];o+=a*q;s+=a;a*=.52
    return o/s
def blur(a,s): 
    p=int(s*3)+1;b=np.pad(a,p,mode='wrap');return cv2.GaussianBlur(b,(0,0),s)[p:-p,p:-p]
def cv(w,h,f,sup=1):
    S=cairo.ImageSurface(cairo.FORMAT_A8,w,h);c=cairo.Context(S);f(c);return np.frombuffer(S.get_data(),np.uint8).reshape(h,S.get_stride())[:,:w].astype(np.float32)/255
def marble(w,h,seed,base,vein,amt=.5,cells=3):
    n=noise(w,h,cells,seed,6);n2=noise(w,h,cells*2,seed+9,6);v=np.exp(-np.abs(np.sin((n*5+n2*2)*3.1))*9)*noise(w,h,4,seed+3,3);k=np.clip(v*amt*1.6,0,1)[...,None];b=np.array(base,np.float32);t=(noise(w,h,5,seed+5,6)-.5)[...,None]
    return b*(1+.16*t)*(1-k)+np.array(vein,np.float32)*k
def relief(h,col,k=2.2,ao=6,amb=.62,wrap=True):
    B=blur if wrap else (lambda a,s:cv2.GaussianBlur(a,(0,0),s))
    gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);n=np.sqrt((gx*k)**2+(gy*k)**2+1);L=(-gx*k*-.45*-1-gy*k*.75*-1*-1+.65)/n
    L=(gx*k*.40+gy*k*.72+.66)/n  # luce dall'alto a sinistra
    a=np.clip(1-(B(h,ao)-h)*1.3,.45,1.15);return np.clip(col*(amb+(1-amb)*L*1.5)[...,None]*a[...,None],0,255)
def leaf(c,x,y,a,l,w,curl=.6,lob=4,fill=True,gap=7,pr=.24):
    w=min(w,l*.27)
    # foglia d'acanto: contorno a lobi lungo un asse che si arriccia
    def ax(t):
        t=max(0,t)
        k=curl*t*t*1.6;return (l*(t-.18*k*t),l*.42*curl*t**2.4*(1 if w>0 else 1))
    P=[]
    for S in(-1,1):
        L=[]
        for i in range(lob*8+1):
            t=i/(lob*8);q=(t*lob)%1;e=min(1,1.75*(t+.03)**.5*max(0,1-t)**.62);wd=w*1.2*e*(1-pr+pr*max(0,math.sin(math.pi*q))**.6);dt=.05*(q-.3)
            X,Y=ax(min(1,t+dt*.8));X2,Y2=ax(min(1,t+.02)+1e-3);dx,dy=X2-X+1e-6,Y2-Y;n=math.hypot(dx,dy);L.append((X-S*dy/n*wd*0-S*0+(-dy/n)*S*wd,Y+(dx/n)*S*wd))
        P.append(L)
    c.save();c.translate(x,y);c.rotate(a);c.move_to(0,0)
    for p in P[0]:c.line_to(*p)
    for p in reversed(P[1]):c.line_to(*p)
    c.close_path();c.restore()
    if fill:
        if gap:c.set_operator(cairo.OPERATOR_CLEAR);c.set_line_width(gap);c.stroke_preserve();c.set_operator(cairo.OPERATOR_OVER)
        c.fill()
def spiral(c,x,y,r,s,w0,w1,turn=1.35,a0=0,n=40):
    px=py=None
    for i in range(n+1):
        t=i/n;a=a0+s*t*turn*2*math.pi;q=r*(1-t)**.8+.02*r;X,Y=x+q*math.cos(a),y+q*math.sin(a)
        if i:c.set_line_width(w0+(w1-w0)*t);c.move_to(px,py);c.line_to(X,Y);c.stroke()
        px,py=X,Y
    c.arc(x,y,w1*1.6+r*.05,0,7);c.fill()
def damask_mask(w=512,h=1024):
    leaf=lambda *a,**k:globals()['leaf'](*a,**dict(dict(pr=.45),**k))
    def half(c):
        c.set_line_cap(1);c.rectangle(w/2,-10,w/2+10,h+20);c.clip()
        for cy in(-h*.25,h*.25,h*.75,h*1.25):
            X=w/2
            for i,(a,l,g) in enumerate([(-1.57,205,46),(-1.05,170,38),(-.55,150,34),(-.02,118,28)]):leaf(c,X,cy-10,a,l,g,-.5 if i else 0)
            spiral(c,X+105,cy+70,64,1,17,8,1.25,2.7);spiral(c,X+165,cy-95,50,-1,14,6,1.2,1.4);spiral(c,X+60,cy+185,42,-1,13,6,1.2,3.6)
            leaf(c,X+150,cy+20,-1.0,110,26,.7);leaf(c,X+165,cy+85,.1,105,26,-.7);leaf(c,X+120,cy+125,1.1,130,30,-.6);leaf(c,X,cy+90,1.57,150,34,0);leaf(c,X+25,cy+65,.8,120,26,.7);leaf(c,X+80,cy+210,.2,95,22,.8);leaf(c,X+190,cy-135,-1.9,100,24,.7)
            leaf(c,X+90,cy+200,1.5,75,20,.4)
            for k in range(6):c.arc(X+22+k*12,cy+265-6*math.sin(k*.6),6.5-.6*k,0,7);c.fill()
            for k in range(5):c.arc(X+215-k*4,cy+180+k*13,6,0,7);c.fill()
        for cy in(0,h/2,h):
            for i,(a,l,g) in enumerate([(-1.57,95,26),(-2.2,100,26),(-2.85,105,26),(2.6,100,24),(1.9,95,24),(1.57,90,24)]):leaf(c,w,cy,a,l,g,.4*(1 if i>3 else -1)*(0 if i in(0,5) else 1))
    m=cv(w,h,half);m=np.maximum(m,m[:,::-1])
    def dig(c):   # nervature e centri chiari
        c.set_line_cap(1);c.set_line_width(5)
        for S in(1,-1):
            c.save();c.translate(w/2,0);c.scale(S,1)
            for cy in(-h*.25,h*.25,h*.75,h*1.25):
                for a,l in((-1.05,120),(-.55,105),(-.02,78),(-1.57,150),(1.57,0)):
                    if l:c.move_to(26*math.cos(a),cy-10+26*math.sin(a));c.line_to(l*math.cos(a),cy-10+l*math.sin(a));c.stroke()
                c.move_to(0,cy+110);c.line_to(0,cy+200);c.stroke();c.move_to(128,cy+140);c.line_to(160,cy+215);c.stroke();c.move_to(180,cy+88);c.line_to(240,cy+90);c.stroke()
                c.arc(0,cy-10,17,0,7);c.fill()
            c.restore()
    return m*(1-cv(w,h,dig))
def wob(m,amp,seed):
    h,w=m.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32));return cv2.remap(m,X+(noise(w,h,10,seed)-.5).astype(np.float32)*amp,Y+(noise(w,h,10,seed+1)-.5).astype(np.float32)*amp,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def mix(a,b,k):return a*(1-k[...,None])+b*k[...,None]
def webp(a,q=84):
    f=io.BytesIO();Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f,'WEBP',quality=q,method=6);return f.getvalue()
W_,G_=(226,226,218),(74,88,84)
def damask():
    m=damask_mask();bg=marble(512,1024,3,(226,227,220),(168,172,170),.4);dk=marble(512,1024,8,(92,103,99),(146,156,151),.7);return mix(bg,dk,m)
def fringe():
    # pannello alto 2.0 m: damasco con i lambrecchini dorati in alto
    d=cv2.resize(damask(),(512,1024));w,h=512,512;d=d[:h].copy()
    def f(c):
        c.rectangle(0,0,w,70);c.fill()
        for i in range(2):
            x=w*(i+.5)/2;c.move_to(x-w/4,60);c.line_to(x+w/4,60);c.line_to(x+w/4-8,150);c.curve_to(x+90,190,x+75,240,x+40,250);c.curve_to(x+30,310,x+12,325,x,350);c.curve_to(x-12,325,x-30,310,x-40,250);c.curve_to(x-75,240,x-90,190,x-w/4+8,150);c.close_path();c.fill()
    m=cv(w,h,f)
    def g(c):
        c.set_line_width(9)
        for i in range(2):
            x=w*(i+.5)/2;spiral(c,x-50,130,40,1,9,4,1.2);spiral(c,x+50,130,40,-1,9,4,1.2,3.14);leaf(c,x,150,1.57,150,30);leaf(c,x,200,.9,60,18);leaf(c,x,200,2.2,60,18)
        for i in range(17):c.arc(i*32,40,10,0,7);c.fill()
        c.rectangle(0,0,w,14);c.rectangle(0,62,w,9);c.fill()
    o=cv(w,h,g);hh=(m*.5+blur(o,1.5)*.6)*6
    ed=np.clip(m-cv2.erode(m,np.ones((9,9))),0,1);hh+=blur(ed,1.5)*4
    gold=marble(w,h,4,(176,130,58),(110,78,30),.4);gl=relief(hh,gold,.9,5,.55,False);dk=(120,84,38);gl=mix(gl*.62,gl*1.1,np.clip(o+ed,0,1));return mix(d,gl,m)
def floor(N=1024):
    cream=marble(N,N,5,(203,178,134),(172,136,92),.8,4);cr2=marble(N,N,15,(214,196,160),(176,146,108),.8,4);dk=marble(N,N,6,(44,50,46),(92,104,96),.55,5);wt=marble(N,N,7,(216,206,186),(160,150,130),.6,4)
    Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N
    def D(cx,cy):
        dx=np.abs((X-cx+.5)%1-.5);dy=np.abs((Y-cy+.5)%1-.5);return dx+dy
    a,b=D(.5,.5),D(0,0);aa=lambda v:np.clip(v*N/1.5+.5,0,1)   # a: rombo centrale, b: rombi agli angoli
    im=mix(cream,cr2,aa(b*0+.5-b))
    band=lambda d,r0,r1:aa(d-r0)*aa(r1-d)
    im=mix(im,dk,np.maximum(band(a,.445,.5),0));im=mix(im,dk,band(b,.445,.5)*0+band(b,.478,.5)*0);im=mix(im,dk,band(b,.375,.392))
    # croce a gradini nel rombo centrale (come nella foto)
    ax,ay=np.abs(X-.5),np.abs(Y-.5)
    def cross(L,w):return np.maximum(aa(L-ax)*aa(w-ay),aa(L-ay)*aa(w-ax))
    c1=np.maximum(cross(.235,.085),aa(.150-ax)*aa(.150-ay));c2=np.maximum(cross(.190,.045),aa(.108-ax)*aa(.108-ay));c3=np.maximum(cross(.172,.030),aa(.092-ax)*aa(.092-ay));c4=np.maximum(cross(.160,.018),aa(.080-ax)*aa(.080-ay))
    im=mix(im,dk,c1);im=mix(im,wt,c2);im=mix(im,dk,c3);im=mix(im,wt,c4);im=mix(im,dk,band(a,.392,.402))
    # rombi piccoli agli incroci delle fasce
    for cx,cy in((.5,0),(0,.5)):
        d=D(cx,cy);im=mix(im,cream,aa(.085-d));im=mix(im,dk,band(d,.052,.066));im=mix(im,wt,aa(.03-d))
    im*= (1+.12*(noise(N,N,3,31,5)-.5))[...,None];return im
def gold(N=1024):
    # volta: fondo oro-arancio a mosaico, girali e cornici di stucco bianco (tessera ripetibile)
    def f(c):
        c.set_line_cap(1)
        for S in(1,-1):
            c.save();c.translate(N/2,0);c.scale(S,1)
            for cy in(-N*.25,N*.25,N*.75,N*1.25):
                spiral(c,150,cy+30,112,1,20,8,1.2,3.5);spiral(c,372,cy-40,86,-1,17,7,1.2,.4)
                leaf(c,20,cy+150,-.2,220,44,-.6);leaf(c,250,cy-80,-.7,170,38,.6);leaf(c,440,cy+90,1.2,170,36,.5);leaf(c,0,cy-120,-1.57,140,40,0);leaf(c,30,cy-105,-.7,130,32,.6)
                c.set_line_width(9);c.move_to(20,cy+245);c.curve_to(150,cy+205,330,cy+300,512,cy+250);c.stroke()
            c.restore()
    m=cv(N,N,f);h=blur(m,2.5)*9;n=noise(N,N,90,2,2)
    g=marble(N,N,12,(196,132,44),(150,88,22),.5,6)*(0.86+.28*n)[...,None];col=mix(g,np.array((234,214,172),np.float32)*np.ones((N,N,1),np.float32),np.clip(m*1.2,0,1)*.88);return relief(h*.75,col,.45,7,.68)
def goldplain(N=256):
    return marble(N,N,21,(205,146,56),(160,100,30),.5,4)*(0.9+.2*noise(N,N,60,2,2))[...,None]
def strip(N=1024,H=256):
    # fascia: stucco bianco a foglie su oro (sottarchi) in alto; ovuli in basso
    def f(c):
        c.set_line_cap(1)
        for i in range(4):
            x=(i+.5)*N/4;spiral(c,x-60,66,40,1,10,4,1.2,3.14);spiral(c,x+60,66,40,-1,10,4,1.2,0);leaf(c,x,112,-1.57,96,24);leaf(c,x-30,100,-2.5,70,18);leaf(c,x+30,100,-.6,70,18)
            c.arc(x+N/8,64,15,0,7);c.fill();leaf(c,x+N/8,64,1.57,50,12);leaf(c,x+N/8,64,-1.57,50,12)
        c.rectangle(0,0,N,8);c.rectangle(0,120,N,8);c.fill()
        for i in range(32):
            x=(i+.5)*N/32;c.save();c.translate(x,190);c.scale(10,40);c.arc(0,0,1,0,7);c.restore();c.fill()
        c.rectangle(0,134,N,9);c.rectangle(0,240,N,12);c.fill()
    m=cv(N,H,f);h=blur(m,2)*7;g=np.ones((H,N,1),np.float32)*np.array((190,128,44),np.float32);w=np.ones((H,N,1),np.float32)*np.array((238,228,206),np.float32);w[128:]=np.array((226,176,86),np.float32)
    return relief(h,mix(g,w,m),.6,6,.6)
def fresco(N,seed,pal=0):
    # composizione inventata: cielo dorato, corona di nubi, gruppi di panneggi e figure sfumate
    R=np.random.RandomState(seed);Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N*2-1;r=np.hypot(X,Y);one=np.ones((N,N,3),np.float32)
    n=noise(N,N,4,seed,6);n2=noise(N,N,6,seed+4,6);u=wob(n2,120,seed+2)
    im=mix(one*(150,164,172),one*(250,230,176),np.clip(1.25-r*1.7+(n-.5),0,1));cl=np.clip((n+u-1+.75*(r-.5))*2.6,0,1);im=mix(im,one*(196,170,142),cl);sh=np.clip((u+.6*(r-.75)-.52)*5,0,1)*cl;im=mix(im,one*(110,84,72),sh)
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,N,N);c=cairo.Context(S);cols=[(.60,.24,.18),(.24,.33,.46),(.74,.54,.26),(.46,.32,.24),(.82,.76,.66),(.40,.42,.32)]
    for g in range(9):
        a0=g*.698+R.uniform(-.2,.2);q0=R.uniform(.60,.74)
        for i in range(4):
            a=a0+R.uniform(-.24,.24);q=q0+R.uniform(-.14,.14);x,y=(q*math.cos(a)+1)*N/2,(q*math.sin(a)+1)*N/2;s=N*R.uniform(.055,.085);k=cols[R.randint(6)]
            c.save();c.translate(x,y);c.rotate(a+1.57+R.uniform(-1.1,1.1))
            for j in range(5):
                t=j/5;c.set_source_rgba(*[v*(.55+.75*t) for v in k],.8);leaf(c,-s*.1*j+s*.1,s*.7-.08*j*s,-1.57+R.uniform(-.35,.35),s*(1.25-.12*j),s*(.42-.055*j),R.uniform(-.7,.7),2,True,0)
            f=R.uniform(.82,.95);c.set_source_rgba(f,f*.76,f*.58,1);c.set_line_cap(1)
            for S_ in(-1,1):c.set_line_width(s*.15);c.move_to(S_*s*.12,-s*.38);c.line_to(S_*s*.45,-s*(.45+R.uniform(-.3,.5)));c.stroke()
            c.save();c.translate(0,-s*.42);c.scale(s*.18,s*.24);c.arc(0,0,1,0,7);c.restore();c.fill();c.arc(0,-s*.76,s*.14,0,7);c.fill();c.set_source_rgba(.30,.20,.13,.9);c.arc(0,-s*.80,s*.14,2.8,6.6);c.fill();c.restore()
    b=np.frombuffer(S.get_data(),np.uint8).reshape(N,N,4).astype(np.float32);al=b[...,3]/255;b=b[...,2::-1].copy();b=wob(b,46,seed);al=wob(al,46,seed);al=cv2.GaussianBlur(al,(0,0),1.6);b=cv2.GaussianBlur(b,(0,0),1.6);im=im*(1-al[...,None])+b
    im=cv2.bilateralFilter(np.clip(im,0,255).astype(np.uint8),9,40,7).astype(np.float32);im*=(.72+.56*wob(noise(N,N,14,seed+7,5),60,seed))[...,None];return np.clip(im,0,255)
def frescofoto(N=512):
    # l'affresco vero della cupola, raddrizzato dalla foto di Pietro
    a=cv2.imread('/mnt/user-data/uploads/574c20b9-image.webp')[...,::-1];h,w=a.shape[:2];cx,cy,rx,ry=(434/1150*h),(72/1150*h),(80/1150*h),(56/1150*h)
    t=[(-1,-1),(1,-1),(1,1),(-1,1)];M=cv2.getPerspectiveTransform(np.float32([(cx+u*rx*.86,cy+v*ry*.88) for u,v in t]),np.float32([((u+1)*N/2,(v+1)*N/2) for u,v in t]))
    b=cv2.warpPerspective(a,M,(N,N),flags=cv2.INTER_CUBIC).astype(np.float32);b=cv2.bilateralFilter(np.clip(b,0,255).astype(np.uint8),7,30,5).astype(np.float32);g=cv2.GaussianBlur(b,(0,0),3);b=b+(b-g)*.45;return np.clip(b*(.88+.24*noise(N,N,60,3,3))[...,None],0,255)
def painting(N,M,seed):
    # tela scura: figure in piedi appena leggibili, luce dall'alto
    f=fresco(max(N,M),seed);f=f[:M,:N];Y,X=np.mgrid[0:M,0:N].astype(np.float32);k=np.exp(-(((X/N-.5)/.42)**2+((Y/M-.32)/.4)**2));a=f*(.22+.75*k)[...,None]*np.array((1.0,.86,.68),np.float32);return a
def wood(N=512):
    Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N;n=noise(N,N,3,2,5);v=noise(N,N,2,7,2);g=.5+.5*np.sin((Y*14+n*5)*2*math.pi);fi=cv2.resize(np.random.RandomState(1).rand(N//2,8).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC);k=(.45*g+.4*fi+.3*n)
    return mix(np.ones((N,N,3),np.float32)*(74,40,23),np.ones((N,N,3),np.float32)*(142,84,48),np.clip(k,0,1))
def stone(N=1024):
    # pietra d'Istria: lastre grandi appena leggibili, vene e colature leggere (4 m)
    a=marble(N,N,41,(240,236,226),(200,193,180),.3,3);n=noise(N,N,6,44,6);st=blur(cv2.resize(np.random.RandomState(4).rand(4,N//4).astype(np.float32),(N,N)),2);a*=(.93+.10*n+.05*st)[...,None]
    J=np.zeros((N,N),np.float32);R=np.random.RandomState(3);ys=[0,210,450,700,860]
    for i,y in enumerate(ys):
        J[y:y+2]=1;y1=(ys+[N])[i+1]
        for x in sorted(R.choice(np.arange(40,N,90),3,replace=False)):J[y:y1,x:x+2]=1
    for i,y in enumerate(ys):a[y:(ys+[N])[i+1]]*=1+R.uniform(-.02,.02)
    return a*(1-.17*blur(J,.7))[...,None]
def white(N=512):
    return marble(N,N,51,(236,232,223),(196,192,186),.3,3)
def green(N=512):
    return marble(N,N,61,(58,82,70),(168,186,170),.9,5)
def door(W=512,H=1024):
    # due ante di bronzo verde: 3 file x 2 pannelli, cornici, medaglioni ottagonali con girali
    def f(c):
        for i in range(2):
            x0=i*W/2+8;w=W/2-16
            for j in range(3):
                y0=14+j*(H-20)/3;h=(H-20)/3-14;cx,cy=x0+w/2,y0+h/2
                c.set_line_width(9);c.rectangle(x0+22,y0+10,w-44,h-20);c.stroke();c.set_line_width(4);c.rectangle(x0+38,y0+26,w-76,h-52);c.stroke()
                for q,lw in((1,8),(.78,5)):
                    rx,ry=62*q,112*q;c.set_line_width(lw)
                    for k,(a,b) in enumerate([(-.45,-1),(.45,-1),(1,-.6),(1,.6),(.45,1),(-.45,1),(-1,.6),(-1,-.6)]):(c.line_to if k else c.move_to)(cx+a*rx,cy+b*ry)
                    c.close_path();c.stroke()
                for S in(1,-1):spiral(c,cx+S*18,cy-20,17,S,5,2.5,1.2,0 if S>0 else 3.14);spiral(c,cx+S*16,cy+24,13,-S,4,2,1.2,0 if S>0 else 3.14)
                leaf(c,cx,cy+48,-1.57,90,15)
                for a in(-1,1):
                    for b in(-1,1):leaf(c,cx+a*58,cy+b*130,math.atan2(-b*30,-a*40),44,12);c.arc(cx+a*66,cy+b*132,5,0,7);c.fill()
                for a,b in((0,-1),(0,1)):spiral(c,cx-12,cy+b*135,11,1,4,2,1.1);spiral(c,cx+12,cy+b*135,11,-1,4,2,1.1,3.14)
            for j in range(4):
                y=14+j*(H-20)/3-10;c.rectangle(x0+6,y,w-12,9);c.fill()
            for k in range(40):c.arc(x0+8,20+k*25.6,3,0,7);c.fill();c.arc(x0+w-8,20+k*25.6,3,0,7);c.fill()
        c.rectangle(W/2-9,0,7,H);c.rectangle(W/2+2,0,7,H);c.fill()
    m=cv(W,H,f);h=blur(m,1.5)*7;h[:,W//2-1:W//2+1]-=5;n=noise(W,H,6,5,5);g=mix(np.ones((H,W,3),np.float32)*(58,92,78),np.ones((H,W,3),np.float32)*(100,136,118),np.clip(n*1.3-.2,0,1));g=mix(g,np.ones((H,W,3),np.float32)*(70,70,52),np.clip(noise(W,H,9,8,4)*2-1.1,0,.6));return relief(h,g*1.05,.7,5,.55,False)*(1-.25*np.clip(np.linspace(-1.2,1,H),0,1))[:,None,None]
def scritta(t,W=512,H=80,fg=(120,112,100),bg=(224,218,204)):
    from PIL import ImageDraw,ImageFont
    im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im);ln=t.split('\n');f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf',int(H/len(ln)*.62))
    for i,l in enumerate(ln):d.text((W/2,H*(i+.5)/len(ln)),l,font=f,fill=fg,anchor='mm')
    return np.asarray(im,np.float32)
def mattoni(N=512):
    a=np.ones((N,N,3),np.float32)*(196,180,160);R=np.random.RandomState(1);hh=N//32
    for r in range(32):
        for k in range(8):
            x=(k*64+(r%2)*32);c=np.array((168,96,70))*R.uniform(.78,1.14)*np.array((1,R.uniform(.92,1.06),R.uniform(.9,1.08)))
            for q in(0,-N):cv2.rectangle(a,(x+q+2,r*hh+2),(x+q+61,r*hh+hh-2),c.tolist(),-1)
    return a*(.85+.3*noise(N,N,5,4,6))[...,None]
def coppi(N=256):
    Y,X=np.mgrid[0:N,0:N].astype(np.float32)/N;p=np.abs(np.sin(X*8*math.pi));R=np.random.RandomState(2).rand(8,8).astype(np.float32);t=cv2.resize(R,(N,N),interpolation=cv2.INTER_NEAREST);row=(Y*8)%1;return (np.array((176,104,72),np.float32)*(.42+.62*p**.6)[...,None])*(.8+.4*t)[...,None]*(1-.35*np.clip(1-row*6,0,1))[...,None]
def intonaco(N=512):
    return np.array((222,206,178),np.float32)*(.92+.15*noise(N,N,4,3,6))[...,None]
if __name__=='__main__':
    L=[cv2.resize(damask(),(256,512)).repeat(1,1) if 0 else np.tile(cv2.resize(damask(),(256,512)),(1,2,1)),fringe(),floor(512) if 0 else cv2.resize(floor(),(512,512)),cv2.resize(gold(),(512,512)),frescofoto(),door()[:512],cv2.resize(strip(),(512,128)),stone(512) if 0 else cv2.resize(stone(),(512,512)),fresco(512,3),green(),wood(),painting(512,512,9)]
    P=np.zeros((512*3,512*4,3),np.float32)
    for i,a in enumerate(L):h,w=a.shape[:2];y,x=i//4*512,i%4*512;P[y:y+h,x:x+w]=a[:512,:512]
    Image.fromarray(np.clip(P,0,255).astype(np.uint8)).resize((1536,1152)).save('tex.png')
