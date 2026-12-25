"""Weathered oak staves, light and dark, with iron stains and a leak under the bung; dark steel hoops with rust. See guide/paint.md."""
from painter import *
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field at the given coordinates, one unit is one patch."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+130)%255),np.float32((v*2+130)%255),cv.INTER_LINEAR)
def ring_tone(q,sharp=3.):
 f=q%1;return f**sharp*(1-step(f,.93,1.))
HOOPS=[(3.,47.),(156.,194.),(306.,344.),(547.,585.),(697.,735.),(844.,888.)]
LIGHT=[.55,1.,.15,.62,.3,.95,.1,.45,.8,.2,.7,.05,.9,.35,.6,.12,.85,.4,.25,1.,.5,.15,.75,.3,.92,.08]
def tone(k):return np.array((106,91,73),'f')*(1-k)+np.array((176,156,127),'f')*k
def steel(p,a,z,w):
 "Colour, roughness, metal of the hoops; a is the place along the band."
 R=n(p.S('Rust004','Color',3,3).mean(2)) if p.S('Rust004','Color',3,3).ndim==3 else n(p.S('Rust004','Color',3,3));c=full(p,(74,75,74))*(1+.05*R)[...,None];r=.5+.03*R;m=np.full(p.shape,.7,'f')
 if not w:return c,r,m,R
 G=soft(31,a/85,z/40);H=soft(32,a/26,z/12);K=soft(33,a/7,z/6);e=np.min([np.minimum(np.abs(p.z-u),np.abs(p.z-v)) for u,v in HOOPS],0);k=step(.6*G+.45*H+.25*K+.3*R+.9*np.exp(-e/3.5),.8,1.9);c=mix(c,.85*k,(76,57,46));c=mix(c,.4*k*step(H+.6*K,.6,1.9),(112,74,50));c=mix(c,.35*step(-G+.4*H,.5,1.9),(48,47,45));r=r+.32*k;m=m*(1-.8*k)
 return c,r,m,R
def oak(p,u,v,sd,t,W):
 "Quarter sawn oak: narrow straight lines along u, pores and silver flecks."
 g=np.random.default_rng(sd);wav=9*soft(sd+1,u/420,v*0+3)+2.2*soft(sd+2,u/130,v/40);q=(v+wav+g.uniform(0,40))/g.uniform(6.5,9.)+.22*soft(sd+3,u/90,v/9);late=ring_tone(q,2.);fib=n(p.S('Wood051','Color',2.6,3,True));fine=soft(sd+4,u/38,v/1.1);pore=step(soft(sd+5,u/9,v/.8),1.1,1.9)
 c=full(p,t)*(1+.09*fib+.06*fine)[...,None];c=mix(c,.34*late,tuple(np.array(t)*.62));c=mix(c,.4*pore,tuple(np.array(t)*.45));ht=.5+.03*late+.02*fib+.022*fine-.05*pore;return c,.8+.03*fib-.03*late,ht,fib
def weather(p,c,r,ht,u,v,sd,W,up):
 A=soft(sd+9,u/240,v/60);B=soft(sd+10,u/80,v/20);C=soft(sd+11,u/26,v/8);L=soft(sd+12,u/190,v/4.)
 c=mix(c,.42*step(.6*A+.4*B+.45*L+.5*up,-.5,1.8),(158,152,140));c=mix(c,.46*step(-.7*A+.5*B+.5*L,.0,1.8),(74,60,47));c=mix(c,.42*step(A*.6+.8*B+.3*C,.9,1.8),(50,43,36))
 crack=step(np.abs(soft(sd+14,u/380,v/7)),.08,.0)*step(soft(sd+15,u/200,v/18),.5,1.2);c=mix(c,.82*crack,(30,25,20));return c,r,ht-.14*crack,B,C,L
def stave(p,w):
 i=int(p.key.split('/s')[-1].split('.')[0]);sd=300+17*i;u,v=p.u,p.v;W=float(v.max());c,r,ht,fib=oak(p,u,v,sd,tone(LIGHT[i%26]),W);m=np.zeros(p.shape,'f');s=p.slope('Wood051',2.6,17.,3,True);an=np.arctan2(p.y,p.x);arc=an*340
 on=np.max([step(np.minimum(p.z-a,b-p.z),-.4,.4) for a,b in HOOPS],0)*step(np.hypot(p.x,p.y),296,300) # hoops painted for the far levels, hidden under the real ones near
 joint=step(np.minimum(v,W-v),2.2,.4);c=mix(c,.8*joint,(28,23,19));ht=ht-.12*joint
 hc,hr,hm,_=steel(p,arc,p.z,w)
 if w:
  p.ao=np.maximum(p.ao,.45);G=soil(p);up=step(p.z,350,850);c,r,ht,B,C,L=weather(p,c,r,ht,u,v,sd,W,.4*up)
  dz=np.min([np.where(p.z>b,p.z-b,np.where(p.z<a,(a-p.z)*.7,0)) for a,b in HOOPS],0);k=np.exp(-dz/17)*sat(.55+.5*L+.3*B);c=mix(c,.62*k,(56,42,33));c=mix(c,.2*np.exp(-dz/40)*sat(.5+.6*L),(120,78,48)) # iron bleeds into the wood
  if i in(0,1,25): # leak from the bung down to the ground
   x=(an+np.pi/2)*367;k=step(np.abs(x+6*soft(77,p.z/70,x*0))-24-10*soft(78,p.z/60,x/9)-.05*(440-p.z),14,-6)*step(-p.z,-440,-425)*sat(.95+.4*soft(79,p.z/160,x/6)+.2*L);c=mix(c,.88*k,(38,30,25));r=r-.22*k
  k=np.exp(-p.z/70)*sat(.8+.3*B);c=mix(c,.55*k,(62,56,40)) # damp foot
  rub=sat(p.crest*(.7+.3*B));c=mix(c,.35*rub,(172,152,122))
 c=c*(1-on)[...,None]+hc*on[...,None];r=r*(1-on)+hr*on;m=hm*on;ht=ht*(1-on)+.6*on
 if not w:return c,r,m,ht,s
 return dirt(p,G,c,sat(r),sat(m),ht,s,grime=(46,38,31),dust=(150,138,118))
def board(p,w):
 "Lid of five boards, or the bung."
 if 'bung' in p.key:c,r,ht,_=oak(p,p.x+p.z,p.x*.7,91,(150,124,92),50.);m=np.zeros(p.shape,'f');s=p.slope('Wood051',2.6,14.,3,True);return (c,r,m,ht,s) if not w else dirt(p,soil(p),mix(c,.55*step(np.hypot(p.x,p.z-445.4),16,26),(48,38,30)),sat(r),m,ht,s,grime=(46,38,31),dust=(140,128,108))
 E=np.array([-300,-172,-66,48,158,300.]);b=np.clip(np.searchsorted(E,p.x)-1,0,4);c=full(p,(0,0,0));r=np.zeros(p.shape,'f');ht=r.copy();low=p.z.mean()<400
 for k in range(5):
  q=b==k
  if q.any():a,r_,h_,_=oak(p,p.y+320,p.x-E[k],500+23*k+low,tone((.5,.72,.4,.62,.3)[k]),110.);c[q],r[q],ht[q]=a[q],r_[q],h_[q]
 m=np.zeros(p.shape,'f');s=p.slope('Wood051',2.6,17.,3);d=np.min([np.abs(p.x-e) for e in E[1:-1]],0);j=step(d,1.7,.5);c=mix(c,.88*j,(24,20,17));ht=ht-.2*j;R=np.hypot(p.x,p.y);hole=0*R if low else step(np.hypot(p.x+35,p.y-205),25.6,24.8);c=mix(c,.95*hole,(14,12,11))
 if not w:return c,r,m,ht,s
 p.ao=np.maximum(p.ao,.45);G=soil(p);c,r,ht,B,C,L=weather(p,c,r,ht,p.y+320,p.x+300,640+low,600.,.7*(not low));k=np.exp(-(279-R)/22);c=mix(c,.62*sat(k*(.9+.3*B)),(44,37,30))
 ring_=np.exp(-((np.hypot(p.x-60,p.y+40)-128-7*soft(5,np.arctan2(p.y+40,p.x-60)*2,R*0))/5)**2)*step(B,-1.2,.6);c=mix(c,.4*ring_,(52,42,33));k=np.exp(-np.maximum(np.hypot(p.x+35,p.y-205)-25,0)/9)*(not low);c=mix(c,.6*k*(1-hole),(46,36,28));c=mix(c,.95*hole,(14,12,11))
 if low:c=mix(c,.4,(58,50,38))
 return dirt(p,G,c,sat(r),m,ht,s,grime=(46,38,31),dust=(158,148,130))
def char(p,w):a=n(p.S('Rubber004','Roughness',4,91));return np.array([22,19,17],'f')*(1+.12*a)[...,None],.9+.02*a,0*a,.5+.02*a,p.slope('Rubber004',4,8,91)
def hoop(p,w):
 p.ao=np.maximum(p.ao,.72) if 'hoop' in p.key.split('/')[0] else p.ao;a=np.arctan2(p.y,p.x)*340;c,r,m,R=steel(p,a,p.z,w);h=.5+.03*R;s=p.slope('Rust004',3.,13.,3)
 if not w:return c,r,m,h,s
 c=mix(c,.35*p.crest,(128,124,118));return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(42,36,31),dust=(134,122,106))
if __name__=='__main__':run(globals())
