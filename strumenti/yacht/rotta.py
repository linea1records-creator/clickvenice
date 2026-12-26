# Rotta dello yacht Zattere -> Isola della Certosa: prima acqua.py, poi questo; nuova.json va in gtvenice/inizio.json (alzare ?v=)
import json,numpy as np,math
from scipy.interpolate import splprep,splev
from scipy.ndimage import distance_transform_edt
from acqua import *
M=np.load('M.npy');D=distance_transform_edt(M==1);O=np.array((500,1300.))
def ll(x,y):
    n=16384;return math.degrees(math.atan(math.sinh(math.pi*(1-2*(y/512+5862)/n)))),(x/512+8752)/n*360-180
MP=40075016.686*math.cos(math.radians(45.43))/16384/512
s=-.2085;H=math.degrees(math.atan2(1,-s))
# retta della riva: la più esterna che tocca la sponda dove sta lo scafo
X=np.arange(1545,1600);Y=np.array([next(y for y in range(2000,1900,-1) if M[y,x]!=1)+1 for x in X],float)
b=np.max(Y-s*(X+.5))-.35      # scarto mezzo pixel della griglia
n=np.array((-s,1.))/math.hypot(s,1);C=np.array((1572.,s*1572+b))+n*(10.5/MP)
f=np.array((1,s))/math.hypot(1,s)
fine=[C-f*q for q in (42,28,14,0)];fine[0]=fine[0]+n*2.2;fine[1]=fine[1]+n*.6
P=[(505,776),(560,794),(620,803),(690,797),(760,760),(830,720),(900,685),(985,672),(1040,672)]   # ritaglio 500,1300
old=[px(a[0],a[1]) for a in json.load(open('../../gtvenice/inizio.json' if not __import__('os').path.exists('vecchia.json') else 'vecchia.json'))['p']]
old=[q for q in old if 640<=q[0]<=1455 and q[1]>1900][::-1]
W=[O+q for q in ((8,757),(30,768),(62,784),(100,802))]+old[2::9]+[O+q for q in ((995,937),(1032,900),(1046,850),(1030,795),(1002,757),(984,722),(993,695))]+fine
W=np.array([tuple(w) for w in W],float)
tck,u=splprep(W.T,s=3,k=3);uu=np.linspace(0,1,6000);xy=np.array(splev(uu,tck)).T;xy[-1]=C
ds=np.hypot(*np.diff(xy,axis=0).T)*MP;S=np.r_[0,np.cumsum(ds)];L=S[-1]
q=np.arange(0,L,8.);q=np.r_[q,L];xs=np.interp(q,S,xy[:,0]);ys=np.interp(q,S,xy[:,1])
h=np.unwrap(np.arctan2(np.gradient(xs),-np.gradient(ys)));h[-4:]=math.radians(H);from scipy.ndimage import gaussian_filter1d;h2=gaussian_filter1d(h,2.5,mode='nearest');h2[-3:]=math.radians(H);h=np.degrees(h2)%360
VM=13.2/1
def v(d):return max(.35,min(VM*.5 if d>L-420 else VM,math.sqrt(2*.055*d+.12),math.sqrt(2*.045*(L-d)+.1)))
t=[0]
for a,b_ in zip(q,q[1:]):t.append(t[-1]+(b_-a)/((v(a)+v(b_))/2))
# distanza minima dello scafo dalla terra
mn=9e9;bad=[]
for x,y,a in zip(xs,ys,np.radians(h)):
    fx,fy=math.sin(a),-math.cos(a);rx,ry=math.cos(a),math.sin(a)
    m=min(D[int(y+(fy*k+ry*z)/MP),int(x+(fx*k+rx*z)/MP)] for k in range(-45,46,5) for z in ((-7.5,0,7.5) if k<30 else (-4,0,4)))*MP
    if m<9:bad.append((round(x-500),round(y-1300),round(m,1)))
print('L',round(L),'durata reg',round(t[-1]),'in gioco s',round(t[-1]/4),'rotta finale',round(H,1),'vicini',bad[:12],len(bad))
turn=np.abs(np.diff(np.unwrap(np.radians(h))))/np.diff(q);print('raggio minimo m',round(1/turn.max()))
R=[[round(ll(x,y)[0],6),round(ll(x,y)[1],6),round(a,2),round(tt,1)] for x,y,a,tt in zip(xs,ys,h,t)]
print('riva di partenza m',round(D[int(ys[0]),int(xs[0])]*MP),'rotta',round(h[0]));print('ormeggio',R[-1],'inizio',R[0]);R=[[float(x) for x in r] for r in R];json.dump(R,open('rotta.json','w'))
def nome(n,la,lo):
    i=min(range(len(R)),key=lambda i:math.hypot((R[i][0]-la)*111320,(R[i][1]-lo)*78100));return [R[i][3],n]
T=[[0,'Zattere'],nome('San Giorgio e la Salute',45.4301,12.3395),nome('Riva degli Schiavoni',45.4315,12.3465),nome('Giardini della Biennale',45.4275,12.3545),nome("Sant'Elena",45.4232,12.3600),nome('Isola della Certosa',45.4275,12.3700)];print(T)
json.dump(dict(p=R,tappe=T),open('nuova.json','w'),separators=(',',':'),ensure_ascii=False)
im=img(M);d=ImageDraw.Draw(im);d.line([tuple(a) for a in zip(xs,ys)],fill=(255,220,0),width=2)
for i in list(range(0,len(xs),25))+[len(xs)-1]:
    a=math.radians(h[i]);F=np.array((math.sin(a),-math.cos(a)))/MP;Rr=np.array((math.cos(a),math.sin(a)))/MP;c=np.array((xs[i],ys[i]));d.polygon([tuple(c+F*k+Rr*z) for k,z in((-45,-7.5),(30,-7.5),(45,0),(30,7.5),(-45,7.5))],outline=(255,120,40))
im.crop((480,1850,1280,2300)).resize((1600,900)).save('m.png')
