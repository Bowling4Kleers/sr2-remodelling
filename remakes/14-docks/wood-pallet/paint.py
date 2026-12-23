"""Old softwood pallet: flat sawn grain with knots, sawn ends, grey weathering, dirt and rust from the nails. See guide/paint.md."""
from painter import *
TONE=dict(wA=(206,178,140),wB=(150,121,90),wC=(163,136,104),wD=(190,162,127),wL=(158,134,103),wM=(144,120,92))
H=dict(L=141.,M=141.)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field at the given coordinates, one unit is one patch."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+130)%255),np.float32((v*2+130)%255),cv.INTER_LINEAR)
def ring_tone(q,sharp=3.):
 f=q%1;return f**sharp*(1-step(f,.93,1.))
def wood(p,w):
 b=p.key.split('/')[0];sd=zlib.crc32(b.encode())%9999;low=p.key.endswith('low');u=p.u;h=H.get(b[1],42.);v=p.v-(0 if low else h) # v runs over the upper face from 0, the narrow sides lie beyond it
 W=76. if b[1] in'LM' else 284.;g=np.random.default_rng(sd+7*low);dep=g.uniform(35,70);cen=W*g.uniform(.25,.75);lean=g.uniform(-.05,.05)
 across=v-cen+26*soft(sd+1,u/620,v*0+3);deep=dep+lean*(u-900)+34*soft(sd+2,u/540,v*0+7)+5*soft(sd+3,u/160,v/60)
 q=np.sqrt(across**2+deep**2)/10.5+.10*soft(sd+4,u/60,v/7);knot=np.zeros(p.shape,'f');halo=knot.copy()
 for k in range(3 if W>100 else 4):
  ku,kv,r=g.uniform(120,1800),g.uniform(.12,.88)*W if W>100 else g.uniform(-110,W+110),g.uniform(9,17);d=np.hypot((u-ku)/1.35,v-kv)*(1+.10*soft(sd+20+k,u/14,v/14));m=np.exp(-(d/(2.3*r))**2);q=q*(1-m)+m*(d/5.5+k);knot=np.maximum(knot,step(d,r*1.04,r*.86));halo=np.maximum(halo,np.exp(-((d-r)/5)**2))
 late=ring_tone(q);fib=n(p.S('Wood051','Color',2.4,3,True));fine=soft(sd+5,u/46,v/1.15);c=full(p,TONE[b]);c=c*(1+.10*fib+.07*fine-.05)[...,None];c=mix(c,.66*late,(92,65,42));c=mix(c,.72*knot,(74,50,33));c=mix(c,.38*halo,(60,41,28))
 r=.80+.04*fib-.06*late;m=np.zeros(p.shape,'f');ht=.5+.05*late+.02*fib+.018*fine+.03*knot;s=p.slope('Wood051',2.4,15.,3,True)
 if W<100 or low:saw=np.sin(u/7.5*2*np.pi+2*soft(sd+6,u/90,v/60))*step(soft(sd+8,u/240,v/90),-.5,.9);ht=ht+.028*saw;c=c*(1+.035*saw)[...,None]
 if not w:return c,r,m,ht,s
 p.ao=np.maximum(p.ao,.42);G=soil(p);A=soft(sd+9,u/300,v/75);B=soft(sd+10,u/95,v/26);C=soft(sd+11,u/30,v/9);L=soft(sd+12,u/170,v/4.5);wet=soft(sd+13,u/130,v/70)
 up=np.zeros(p.shape,'f') if low else step(v,-8,3)*step(v,W+8,W-3)
 c=mix(c,(.16+.16*up)*step(.7*A+.4*B+.35*L,-.4,1.7),(168,160,144)) # silver grey where sun and rain reach
 c=mix(c,.46*step(-.8*A+.5*B+.45*L,.1,1.9),(82,62,45)) # brown weathered streaks
 c=mix(c,.38*step(wet+.35*C,.7,1.7),(66,55,44));k=np.exp(-((step(wet+.35*C,.4,1.6)-.5)/.16)**2);c=mix(c,.13*k,(48,40,32)) # old water marks
 end=np.minimum(u,(2145 if W<100 else 1880)-u);k=np.exp(-end/55)*sat(.65+.4*B+.3*L);c=mix(c,.55*k,(62,50,39)) # ends drink water
 crack=step(np.abs(soft(sd+14,u/420,v/9)),.07,.0)*step(soft(sd+15,u/260,v/22)+.9*np.exp(-end/160),.75,1.4);c=mix(c,.80*crack,(38,29,22));ht=ht-.14*crack
 rub=sat(p.crest*(.75+.35*B+.2*C));c=mix(c,.5*rub,(190,168,136));r=r-.07*rub+.050*B+.046*C
 raw=step(soft(sd+16,u/70,v/16)+.8*rub,1.55,2.);c=mix(c,.5*raw,(176,152,118)) # fresh splinters
 scr=step(p.S('Scratches003',i=5,k=2.2),.35,.8)*up;c=mix(c,.25*scr,(172,156,132))
 for x in(-856.,858.,None): # nails: rust halo and a stain that follows the grain; the shared lower boards get the same
  if W<100:break
  for j,t in enumerate((.16,.52,.85)):
   X=x if x is not None else -61+75*(1077-p.y)/2143;du=p.x-X-(0 if x is None else 3)
   dv=(p.v-(t*W if low else t*W+h));X0=(14,-16,9);i=0 if x==-856. else 2 if x==858. else 1;du=p.x-X-X0[(j+i)%3];d=np.hypot(du,dv);k=np.exp(-(d/11)**2)+.55*np.exp(-(np.abs(du)/48)-(dv/6.5)**2)
   c=mix(c,.72*sat(k*(.9+.25*C)),(54,37,27));c=mix(c,.28*np.exp(-(d/21)**2),(112,68,40));
   if low:hd=step(d,7.,6.);c=mix(c,.85*hd,(88,64,48));ht=ht+.05*hd
 c=c*(1+dict(wA=.42,wB=.12,wC=.16,wD=.32).get(b,0)*up)[...,None]
 return dirt(p,G,c,sat(r),m,ht,s,grime=(54,45,36),dust=(172,158,134))
def grain(p,w):
 "Sawn end: arcs of the year rings, dark from water, with drying cracks."
 b=p.key.split('/')[0];sd=zlib.crc32(p.key.encode())%9999;g=np.random.default_rng(sd);W=float(p.u.max());pu,pv=W*g.uniform(.3,.7),-g.uniform(25,70);d=np.hypot(p.u-pu,p.v-pv);q=d/6.5+.25*soft(sd,p.u/40,p.v/40);late=ring_tone(q,2.);f=n(p.S('Fabric030','Color',5,3));G=soft(sd+1,p.u/50,p.v/26)
 c=full(p,TONE[b])*(.80+.04*f)[...,None];c=mix(c,.42*late,(76,56,39));an=np.arctan2(p.v-pv,p.u-pu);cr=step(np.abs(soft(sd+2,an*9,d/90)),.05,.0)*step(soft(sd+3,an*3,d/50),.1,.9);r=.88+.03*f;m=np.zeros(p.shape,'f');h=.5+.05*late-.14*cr;s=.5*p.slope('Fabric030',5,14.,3)
 c=mix(c,.8*cr,(36,28,22))
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);c=mix(c,.40*step(G,-.8,1.4),(78,66,53));c=mix(c,.30*step(-G+.4*f,.3,1.8),(128,120,106));return dirt(p,soil(p),c,sat(r),m,h,s,grime=(50,42,34),dust=(140,130,114))
def nail(p,w):
 a=n(p.S('Rust004','Color',5,3));c=full(p,(98,72,54))*(1+.13*a)[...,None];r=.72+.06*a;m=np.zeros(p.shape,'f')+.45;h=.5+.05*a;s=p.slope('Rust004',5,16.,3)
 if not w:return c,r,m,h,s
 k=step(a,.1,1.6);c=mix(c,.5*k,(140,84,46));m=m-.3*k;r=r+.1*k;return c,sat(r),sat(m),h,s
if __name__=='__main__':run(globals())
