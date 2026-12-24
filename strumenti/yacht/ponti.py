import json,numpy as np
exec(open('base.py').read().split("class Y(G)")[0]);b=open('base.py').read();exec(b[b.index("def outline"):b.index("def loop")])
F=open('fuori.py').read();exec(F[F.index("xst=PC("):F.index("GA=(-9.")])
J=json.load(open('yacht-solidi.json'));r=lambda v:round(float(v),2)
S1=outline(-32,24,7.42,1.8,.01);S2=outline(-21,16.5,6.75,1.6,8,2.2);S3=outline(-14.5,12.6,5.7,1.5,8,2.2);H1=outline(-27,14,5.75,.6,.01);H2=outline(-20,17.2,5.7,.8,7.5,2.3);H3=outline(-13.2,13.4,4.75,.8,7,2.2);PL=outline(-45.2,-38.5,6.76,1.6,.01)
def smp(w,a,b,n,inn=0):return [[r(x),r(max(0,float(w(np.array([x]))[0])-inn))] for x in np.linspace(a,b,n)]
d4,d72=deckw(4.),deckw(7.2);INT={k:[s for s in v] for k,v in J['solidi'].items() if not k.endswith('_scala')}
box=lambda k:[[r(a),r(b_),r(c_),r(d_),r(y0),r(y1)] for a,b_,c_,d_,y0,y1 in INT[k]]
o=lambda y,L:[[r(a),r(b_),r(c_),r(d_),r(y),r(y+h)] for a,b_,c_,d_,h in L]
sm=lambda a,b_,c_,d_,h:[(a,b_,c_,d_,h),(a,b_,-d_,-c_,h)]
P=[]
P.append(dict(n='acqua',y=.95,c=[dict(y=.95,p=smp(PL,-44.9,-38.3,14,.3)),dict(y=.97,p=[[x,r(w-.24)] for x,w in J['contorno']['acqua']])],sol=box('acqua')+o(.95,sm(-38.65,-38.25,.9,6.8,3)+sm(-44.5,-38.5,6.45,6.9,3)+[(-42.7,-40.5,z-.35,z+.35,.5) for z in(-2.6,-.9,.9,2.6)]),casa=None))
P.append(dict(n='principale',y=4.04,c=[dict(y=4.0,p=smp(d4,-38.25,12.55,26,.26)),dict(y=4.04,p=[[x,r(w-.24)] for x,w in J['contorno']['principale']],dentro=1)],sol=box('principale')+o(4,[(-36.4,-35.35,-3,3,.9),(-34.75,-33.65,-1.35,1.35,.5)]+sm(-32.6,-29.4,2.7,3.75,.9)+[(-32.1,-29.1,-1.4,1.4,1)]+sm(-37.7,-37.1,3.6,4.2,1.3)),casa=dict(a=-27,b=14,p=smp(H1,-27,14,24))))
P.append(dict(n='armatore',y=7.25,c=[dict(y=7.23,p=smp(S1,-31.95,13.1,26,.34)),dict(y=7.2,p=smp(d72,12.6,43.3,22,.3)),dict(y=7.25,p=[[x,r(w-.24)] for x,w in J['contorno']['armatore']],dentro=1)],sol=box('armatore')+o(7.2,[(-28.25,-24.15,-1.55,1.55,1),(-30.95,-29.85,-2.45,2.45,.9),(-29.5,-28.7,-1.15,1.15,.5)]+sm(-31.5,-30.9,3.3,3.9,1.3)+sm(-20.9,-20.3,3.1,3.7,1.3)+sm(19.4,20.5,1.1,4.1,.9)+[(18.5,19.5,-.5,.5,.5)]+sm(38.1,38.9,.5,1.3,1)+sm(38.8,41,.6,1,.4)+sm(35.6,36.4,2.2,2.6,.5)+sm(40.2,41,1.1,1.5,.5)+sm(20.55,22.1,.62,.76,2.6)),casa=dict(a=-20,b=17.2,p=smp(H2,-20,17.2,34))))
P.append(dict(n='comando',y=10.45,c=[dict(y=10.43,p=smp(S2,-20.95,16.2,34,.34)),dict(y=10.45,p=[[x,r(w-.24)] for x,w in J['contorno']['comando']],dentro=1)],sol=box('comando')+o(10.43,[(-20.15,-19.1,-2.15,2.15,.9),(-17.85,-15.35,-1.45,1.45,1)]+sm(-14.2,-13.6,2.9,3.5,1.3)+sm(-11.6,-9.3,5.2,5.5,2.7)),casa=dict(a=-13.2,b=13.4,p=smp(H3,-13.2,13.4,34))))
P.append(dict(n='sole',y=13.63,c=[dict(y=13.63,p=smp(S3,-14.45,12.3,30,.3))],sol=o(13.63,[(-12.35,-5.9,-2.8,2.8,1.1),(-5.95,-4.95,-.62,.62,.85),(-3.98,-3.2,-1.62,1.62,1.15)]+[(-10.6+k*1.9-.36,-10.6+k*1.9+.36,s*4.62-.95,s*4.62+.95,.5) for k in range(3) for s in(1,-1)]+sm(-1.15,3.55,2.2,3.25,.9)+sm(.5,1.9,.9,1.7,.45)+sm(-4,-1.9,3.05,3.35,2.8)+sm(3.1,5.2,3.05,3.35,2.8)),tondi=[[8.9,0,1.78,13.63,14.4]],casa=None))
ramp=lambda xa,xb,z,w,y0,y1,pieno:[[r(xa),r(xb),r(s*z),r(w),r(y0),r(y1),pieno] for s in(1,-1)]
R=ramp(-42.5,-38.4,5.68,.72,.95,4.0,1)+ramp(-36.6,-32.0,5.75,.5,4.0,7.23,0)+ramp(-25.4,-21,5.1,.5,7.23,10.43,0)+ramp(-18.7,-14.5,4.05,.5,10.43,13.63,0)+[[20.55,21.95,0,.55,7.2,8.62,1]]
D=dict(ponti=P,rampe=R,pad=[28.2,0,6.0,8.62],chi=dict(x=-6.25,z=-.3,r=1.16,r1=1.45,r0=.18,y=[.97,4.04,7.25,10.45],buco=[-7.65,-4.85,-1.7,1.1],pian=[-5.62,-4.85,.12,1.1]),lift=[-3.9,-1.45],porte=dict(z=1.62))
js=open('yacht.src.js').read().replace('/*DATI*/',json.dumps(D,separators=(',',':')));open('yacht.js','w').write(js);print(len(js))
