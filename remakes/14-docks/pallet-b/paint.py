"""Grey brown pallet wood with the old picture's tone for every single board, raw pale fibre at the torn ends, black stains and rust round the nails. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def timber(p,a,b,seed,knots,tone):
 "Sawn softwood: a along the grain, b across, in mm. Lines bend round the knots. Returns color and relief height in mm."
 W=9*soft(seed,a/700,b/160)+3*soft(seed+1,a/210,b/70);q=b+W;kn=np.zeros(p.shape,'f');ring=kn.copy()
 for a0,b0,R in knots:
  da,db=(a-a0)/2.4,b-b0;d=np.hypot(da,db);k=np.exp(-(d/(2.6*R))**2);q=q*(1-k)+(b0+np.tanh(db/7)*d*1.25+W)*k;e=np.hypot((a-a0)/1.15,db);kn=np.maximum(kn,step(R*.62-e+1.2*soft(seed+9,a/5,b/5),-1.2,1.6));ring=np.maximum(ring,ga(e-R*.8,R*.20))
 g1=soft(seed+2,a/1500,q/15);g2=soft(seed+3,a/800,q/5.);g3=soft(seed+4,a/260,q/1.7);po=step(soft(seed+5,a/34,q/.95),1.1,2.2);cl=soft(seed+6,a/240,b/70)
 t=.5+.13*g1+.10*g2+.05*g3+.06*cl;c=np.array(tone,'f')*(.62+.76*np.clip(t,0,1))[...,None];c=mix(c,.34*po,(48,42,35));c=mix(c,.6*ring,(64,52,41));c=mix(c,.85*kn,(50,39,30));cr=step(soft(seed+7,a/300,q/3.4),2.05,2.6);c=mix(c,.7*cr,(30,25,20)) # drying cracks
 return c,.16*g1+.20*g2+.11*g3-.25*po-.9*cr+.5*kn-.2*ring,g2
def age(p,c,H,a,b,light=1.):
 "Greying, worn pale streaks along the grain, grime clouds."
 G0,G1,G2,G3=[grain(p,i,g) for i,g in((3,360),(5,120),(7,38),(9,12))];c=c*(1+.05*G0+.03*G1)[...,None]
 k=step(soft(11,a/230,b/34)+.5*soft(12,a/70,b/11)+.35*G1,1.0,2.2);c=mix(c,.34*light*k,(168,152,126));k=step(-G1+.5*G2+.4*G0,.4,2.);c=mix(c,.36*k,(64,56,44));k=step(G1-.4*G0+.4*G3,.9,2.1);return mix(c,.16*k,(96,102,80)),G1,G2,G3
def lift(o,k):
 "Brings the finished color back to the tone measured on the old picture; the grime layers take about a third of it."
 c=o[0]*(k if np.isscalar(k) else k[...,None]);return (np.minimum(c,235).astype('f'),*o[1:])
def finish(p,o,k):
 c,r,m,h,s=o;q=soil(p);q.dust=.35*q.dust;return lift(dirt(p,q,c,sat(np.clip(r,.4,.97)),m,h,s,grime=(40,34,27),dust=(128,118,98)),k)
# size of each piece (length, width, height), then tone of upper face, long sides and lower face, read from the old picture
SIZE=dict(A=(1880,285,43),B=(1880,284,43),C=(1880,325,43),D=(1880,285,42),E=(1880,285,42),F=(1440,274,42),L=(2145,76,141),M=(2145,76,141))
TONE=dict(A=[(147,131,109),(125,110,90),(110,96,80)],B=[(97,84,68),(122,107,88),(107,94,77)],C=[(108,95,78),(119,104,86),(108,95,78)],D=[(114,101,82),(118,104,86),(126,112,92)],E=[(147,131,110),(122,107,88),(142,127,106)],F=[(115,102,84),(112,98,80),(99,85,69)],L=[(100,87,71),(153,136,114),(100,87,71)],M=[(100,87,71),(103,89,73),(100,87,71)])
KNOT=dict(A=[(410,120,17),(1120,250,13),(1560,90,12)],B=[(700,140,20),(1330,230,15),(1010,75,11)],C=[(560,150,25),(1050,215,24),(1540,100,12)],D=[(330,220,13),(1390,110,16),(880,60,10)],E=[(520,90,16),(1210,240,18)],F=[(620,200,15),(1130,100,13)],L=[(480,60,15),(1010,265,18),(1650,90,13),(820,180,10),(1900,300,12)],M=[(700,250,16),(1360,70,14),(300,180,9),(1750,270,11)])
# nails driven flush (MIL-P-15943D: head 11.1 mm, four at each bearing point): board, mm along it, share of its width
NAIL=[(b,a+da,t) for b,A_ in(('A',(82,935,1796)),('B',(36,930,1797)),('C',(980,1795)),('D',(84,935,1798)),('E',(84,935,1798)),('F',(493,1356))) for a in A_ for t,da in((.12,14),(.38,-16),(.63,9),(.88,-12))]+[('C',28,.08),('C',21,.2)]
PINS=dict(L=[(1951,141+44),(2015,141+28),(2083,141+43),(1939,141+30),(2008,141+45),(2079,141+34)],M=[(2010,141+38),(1922,141+36)])
EDGE=dict(C=[((-878,216),(937,-197)),((-720,500),(937,131))],F=[((-498,717),(941,758)),((-506,991),(933,1042))]) # long edges of the torn boards
RAW=dict(C=(0,150),F=(0,230),M=(2145,190)) # torn ends: place, reach
def wood(p,w):
 b_=p.key.split('/')[0][-1];LEN,W,HH=SIZE[b_];low=p.key.split('/')[-1].startswith('low');a=p.u;b=-p.v if low else p.v;sd_=p.key.split('/')[-1]
 if sd_.startswith('side'):e=int(sd_[4]);q0,q1=EDGE[b_][e];v=np.array(q1,'f')-q0;a=((p.x-q0[0])*v[0]+(p.y-q0[1])*v[1])/(v@v)*LEN;b=p.v+e*(HH+W)
 sd=900+37*ord(b_)
 T=np.array(TONE[b_],'f');side=np.zeros(p.shape,'f') if low else np.maximum(step(HH-b,-2,2),step(b-HH-W,-2,2));t=np.broadcast_to(T[2],(*p.shape,3)) if low else T[0]*(1-side[...,None])+T[1]*side[...,None]
 c,H,g2=timber(p,a,b,sd,KNOT[b_] if not low else [(x,-y%W-W,r) for x,y,r in KNOT[b_][:2]],(116,102,83));c=c*(t/np.array([110,97,80],'f'));r=.85-.02*g2;mt=np.zeros(p.shape,'f');h=.5+.04*H;s=folds(p,.95*H)+p.slope('Plastic004',3.,9.,3)
 cl=step(soft(sd+51,a/420,b/3.)-.004*np.minimum(a,LEN-a),.55,1.1);c=mix(c,.7*cl,(32,27,21)) # drying cracks from the ends
 if b_ in RAW:
  e,l=RAW[b_];d=np.abs(a-e)/l;k=step(1-d+.25*soft(sd+52,a/90,b/5.)+.1*soft(sd+53,a/40,b/2.),.15,.85);c=mix(c,.55*k,(170,149,118));fb=soft(sd+54,a/70,b/1.6);c=c*(1+.13*k*fb)[...,None];s=s+folds(p,.7*k*fb)
 if not w:return c,r,mt,h,s
 p.ao=np.maximum(p.ao,.5);c,G1,G2,G3=age(p,c,H,a,b,.9);st=np.zeros(p.shape,'f');hd=st.copy()
 for q,x,y in NAIL:
  if q==b_ and low==(b_ in 'DEF'):
   dv=-b-y*W if low else b-HH-y*W;d=np.hypot(a-x,dv);st=np.maximum(st,ga(np.hypot((a-x)/2.1,dv),12)*(.7+.3*G3));k=step(d,6.1,5.1);hd=np.maximum(hd,k);h=h+.05*k-.04*ga(d-6.6,1.1) # flat head in a small dent
 if not low:
  for x,y in PINS.get(b_,[]):st=np.maximum(st,ga(np.hypot((a-x)/2.,b-y),13)*(.8+.3*G3))
  if b_=='L':k=step(a-1868+5*G2,-4,8)*step(2132-a+5*G2,-4,8)*(1-side);c=mix(c,.42*k,(158,138,110)) # clean print of the lost board
 c=mix(c,.6*sat(st),(48,36,28));q=np.maximum(p.crest-.25,0);c=mix(c,.28*step(q+.3*G3,.3,.9),(160,143,116))
 k=step(26-p.z+14*G2,0,30)*(p.z<44);c=mix(c,.25*k,(64,58,46)) # damp from the ground
 r=r-.07+.075*G1+.05*G2-.10*step(-G1+.5*G2,.6,1.8) # dry bleached areas against handled, smoother ones
 c=mix(c,.92*hd,(74,58,48));mt=mt+.4*hd;r=r-.06*hd
 return finish(p,(c,r,mt,h,s),1.12)
def end(p,w):
 b_=p.key.split('/')[0][-1];g_=np.random.default_rng(ord(b_)*7+(1 if 'end1' in p.key else 0));cx,cy=g_.uniform(-.2,1.2)*SIZE[b_][1],-g_.uniform(30,110);R=np.hypot(p.u-cx,p.v-cy)+2.5*grain(p,91,40);g=np.sin(R/2.1);G2,G3=grain(p,92,30),grain(p,93,6)
 raw=(b_=='F' and 'end0' in p.key) or (b_=='M' and 'end1' in p.key);c=full(p,(140,122,96) if raw else (104,91,74))*(1+.10*g+.05*G3)[...,None];ck=step(np.cos(np.arctan2(p.v-cy,p.u-cx)*11)+.5*G2,1.05,1.3);c=mix(c,.7*ck,(38,32,26));m=np.zeros(p.shape,'f');H=.25*g-.7*ck+.15*G3+(.6*soft(5,p.u/4,p.v/3) if raw else 0)
 o=(c,.9-.02*G3,m,.5+.04*H,folds(p,H)+p.slope('Plastic004',3.,9.,3));return finish(p,o,1.05) if w else o
def nail(p,w):
 "Wire nail left in the rain: brown rust all over, matt, darker in the corners. Color read off photos/nail-wire.jpg, taken in daylight."
 G1,G2,G3=[grain(p,i,g) for i,g in((71,70),(73,24),(74,9))];c=full(p,(104,66,46))*(1+.035*G2+.025*G3)[...,None];H=.10*G2+.06*G3;r=.84+.02*G3;m=np.zeros(p.shape,'f');h=.5+.02*G2;s=folds(p,H)
 if '_far' in p.key:p.ao=np.full(p.shape,.95,'f')
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);c=mix(c,.25*step(.6*G1+.5*G2+.5*p.crease,.5,1.6),(62,42,33));c=mix(c,.12*step(p.crest+.3*G3,.6,1.5),(128,82,56));return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
