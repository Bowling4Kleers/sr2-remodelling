"""One-piece PVC road cone: orange plastic that browns toward the foot, two sheeting collars, street wear. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
BANDS=((352.,403.),(429.,492.));SL=108.9/517.
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def noise(p,seed,i=0,k=3.):return n(p.S('SurfaceImperfections008',k=k,i=seed+i))
def around(p):
 "Angle from the back of the cone, and the wall's radius at this height."
 return np.arctan2(-p.x,p.y),131.5-(p.z-32)*SL
def grainy(x,y,fx,fy,seed):
 "Soft random streaks, fx by fy mm each, at any position."
 g=np.random.default_rng(seed);t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.);t/=t.std();return cv.remap(t,np.float32((x/fx*2+90)%255),np.float32((y/fy*2+90)%255),cv.INTER_LINEAR)
def drag(p,x,y,w,h,seed):
 "Black rubber dragged along y: ragged streaks of different length that thin out at both ends."
 l=np.where(y>0,grainy(x,y*0+seed,2.2,9,seed),grainy(x,y*0+seed,2.6,9,seed+5));e=h*np.clip(.72+.36*l,.12,1.5);k=ga(x+.10*w*grainy(x,y,9,26,seed+1),w)*step(np.abs(y),e,e*.35)
 f=.55*grainy(x,y,1.5,34,seed+2)+.40*grainy(x,y,5.,16,seed+3)+.35*n(p.S('SurfaceImperfections016',k=3.4,i=seed%9+40));return sat(k*1.25+.42*f*sat(k*2.5)-.42)
def smear(p,spots,seed):
 "Rubber marks on the wall: each (angle, height, half width mm, half length mm, lean, weight)."
 a,r=around(p);k=np.zeros(p.shape,'f')
 for i,(ang,z,w,h,lean,s) in enumerate(spots):
  d=(a-np.radians(ang)+np.pi)%(2*np.pi)-np.pi;x=d*r;y=p.z-z;c,t=np.cos(lean),np.sin(lean);k=np.maximum(k,s*drag(p,x*c-y*t,x*t+y*c,w,h,seed+7*i))
 return k
RUBS=[(150,240,15,52,.45,.8),(-128,262,12,44,-.35,.65),(-108,200,15,44,1.1,.8),(38,190,15,55,.25,.7),(-25,275,9,62,-.2,.5),(172,92,13,44,1.25,.55),(75,85,16,55,-1.1,.75),(-150,318,8,36,.3,.7),(112,522,6,26,.2,.8),(-60,516,5,28,.1,.7)]
def plastic(p,w,tone=1.):
 "Smooth moulded PVC. The color runs from bright at the top to brown orange at the foot, as on the old model."
 a=n(p.S('Plastic012A','Roughness',5,3));f=step(p.z,30,430);c=full(p,(196,79,17))*(1-f[...,None])+full(p,(229,96,14))*f[...,None];c=c*tone*(1+.02*a)[...,None]
 r=.44+.03*a+.03*noise(p,20);h=np.full(p.shape,.5,'f')+.005*a;return c,r,np.zeros(p.shape,'f'),h,p.slope('Plastic010',6,7.,4)
def wear(p,q,c,r,m,h,s):
 cl=q.cloud;c=c*(1+.045*cl+.03*noise(p,31,0,1.4))[...,None]
 fade=sat(.35+.4*noise(p,33,0,1.2))*step(p.z,180,520)*.16;c=mix(c,fade,(236,140,84)) # sun has bleached the upper part in patches
 rub=sat(p.crest*(.5+.5*cl));c=mix(c,.5*rub,(232,150,104));r=r+.10*rub
 k=sat(q.scr*(.55+.45*cl));c=mix(c,.42*k,(238,158,112));r=r+.08*k;h=h-.03*k
 r=r+.085*noise(p,35,0,1.3)+.065*n(p.S('SurfaceImperfections016',k=2.2,i=36))-.10*sat(q.hand)
 low=step(p.z,120,18)*sat(.30+.55*q.film+.22*cl);c=mix(c,.42*low,(92,62,40));r=r+.14*low
 return c,r,m,h,s
def orange(p,w):
 if 'wall' in p.key: # the collars shade the wall below them, but the far levels show that wall
  for b in BANDS:p.ao=np.maximum(p.ao,step(p.z,b[0]-3.5,b[0]-1.)*step(p.z,b[1]+3.5,b[1]+1.))
 c,r,m,h,s=plastic(p,w);wall='wall' in p.key;foot='foot' in p.key or 'edge' in p.key;a,rad=around(p)
 if wall:
  for t in(0,180):d=(a-np.radians(t))*rad;l=ga(d,.35);h=h-.05*l;c=c*(1-.10*l)[...,None] # mould line up both sides
  for z in(347.,408.,424.,497.):l=ga(p.z-z,.4);h=h-.06*l;c=c*(1-.14*l)[...,None] # fine lines that mark where the collars go
 if w:
  q=soil(p);c,r,m,h,s=wear(p,q,c,r,m,h,s)
  if wall:
   k=smear(p,RUBS,40);c=mix(c,.78*k,(58,42,32));r=r+.12*k
   k=ga(p.z-549,9)*sat(.45+.5*q.cloud);c=mix(c,.5*k,(236,160,120));r=r+.12*k # top end scuffed pale
   
  if wall or 'lip' in p.key or 'hole' in p.key: # short split from the hole down
   x=(a-np.radians(128))*np.hypot(p.x,p.y)+.05*(557-p.z)+.30*grainy(p.z,p.z*0,4.,9,91)+.5*grainy(p.z,p.z*0,17.,9,92);x=np.where(np.abs(a-np.radians(128))<1,x,99);l=step(p.z,505,514);k=ga(x,.62*sat((p.z-500)/50)+.14)*l;halo=ga(x,2.6)*l*sat(.45+.5*q.cloud);c=mix(c,.35*halo,(238,168,128));c=mix(c,.92*k,(58,26,12));h=h-.12*k;r=r+.1*halo
  if 'foot' in p.key:
   k=np.zeros(p.shape,'f')
   for x,y,b,l,an,g in((-120,-130,17,40,.7,.9),(118,95,14,44,-.5,.8),(60,-150,10,46,.1,.6),(-140,60,12,34,1.4,.6)):
    u=(p.x-x)*np.cos(an)+(p.y-y)*np.sin(an);v=-(p.x-x)*np.sin(an)+(p.y-y)*np.cos(an);k=np.maximum(k,g*drag(p,v,u,b,l*1.3,int(300+x)))
   c=mix(c,.78*k,(46,37,32));r=r+.12*k
   edge=ga(np.hypot(p.x,p.y)-143,9)*sat(.55+.4*q.cloud);c=mix(c,.42*edge,(82,56,38));r=r+.12*edge # dirt settles where the cone meets the foot
  if foot:
   out=sat((np.abs(p.x)/175+np.abs(p.y)/182-1.70)/.14)*sat(.5+.6*noise(p,61,0,3.5));c=mix(c,.45*out,(226,150,110));r=r+.12*out;h=h-.04*out # corners are knocked most
  c,r,m,h,s=dirt(p,q,c,r,m,h,s,grime=(74,56,42),dust=(150,134,114))
 if wall: # the farther levels have no separate collars, their white is here
  k=np.zeros(p.shape,'f')
  for b in BANDS:k=np.maximum(k,step(p.z,b[0]-.4,b[0]+.4)*step(p.z,b[1]+.4,b[1]-.4))
  C,Q,_,H,S=sheeting(p,w);j=k[...,None];c=c*(1-j)+C*j;r=r*(1-k)+Q*k;h=h*(1-k)+H*k;s=s*(1-j)+S*j
 return c,sat(r),m,h,s
def sheeting(p,w):
 "White reflective sheeting: tiny lenses sealed in cells, glued on with its ends overlapped at the back."
 a,rad=around(p);g=int(p.z.mean()>416);lo=np.where(p.z<416,BANDS[0][0],BANDS[1][0]);hi=np.where(p.z<416,BANDS[0][1],BANDS[1][1]);mid=np.where(p.z<416,74.,50.)
 b=n(p.S('Plastic010','Roughness',5,71));u=a*mid;v=p.z/np.cos(np.arctan(SL));e=np.zeros(p.shape,'f')
 for t in(np.pi/6,-np.pi/6):d=(u*np.cos(t)+v*np.sin(t))/3.4;d=np.abs(d-np.round(d))*3.4;e=np.maximum(e,ga(d,.33))
 c=full(p,(208,212,211))*(1+.015*b+.02*noise(p,72))[...,None];c=c*(1-.13*e)[...,None];r=.36+.03*b+.10*e;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.030*e;s=p.slope('Plastic010',5,4.,71)
 x=a*rad;lap=step(x,8.6,8.2)*step(x,-.2,.2);line=ga(x-8.6,.45);h=h+.05*lap;c=c*(1-.38*line)[...,None];r=r+.1*line
 if not w:return c,r,m,h,s
 q=soil(p);cl=q.cloud;edge=np.minimum(p.z-lo,hi-p.z)
 c=c*(1+.03*cl)[...,None];c=mix(c,.30*sat(.3+.5*noise(p,74,0,1.3)),(186,184,170)) # yellowed a little
 k=smear(p,[(152,462,9,24,.25,.8),(-140,378,17,14,.5,.75),(-95,455,12,26,-.2,.6),(60,380,22,12,.3,.7),(20,470,8,22,.1,.55),(-40,372,14,16,-.4,.5)],76);c=mix(c,.62*k,(70,64,58));r=r+.14*k
 k=sat(q.scr*(.6+.4*cl));c=mix(c,.45*k,(120,114,106));h=h-.03*k;r=r+.1*k
 k=e*sat(.35+.5*cl);c=mix(c,.25*k,(120,112,98)) # dirt in the cell lines
 near=ga(np.maximum(edge,0),1.6)*sat(.4+.5*noise(p,77,0,4.));c=mix(c,.45*near,(126,110,92))
 rag=.62*noise(p,78,0,5.)+.5*noise(p,79,0,11.);tear=np.zeros(p.shape,'f')
 for ang,z,wd,ht in((157,486,5,17),(163,435,4,8),(-88,404,9,6),(-150,352,12,5),(28,493,6,6),(95,352,7,7),(-20,430,8,4)):
  d=(a-np.radians(ang)+np.pi)%(2*np.pi)-np.pi;tear=np.maximum(tear,ga(d*rad,wd)*ga(p.z-z,ht))
 t=step(tear*(1+.35*rag)+.20*rag*(tear>.12),.46,.56);rim=sat(cv.GaussianBlur(t,(0,0),.9*p.s)*1.8-t);glue=sat(.45+.5*noise(p,81,0,6.));o=mix(plastic(p,w)[0]*.86,.5*glue,(150,112,84));c=c*(1-t[...,None])+o*t[...,None];c=mix(c,.5*rim,(150,140,126));h=h-.06*t;r=r*(1-t)+.62*t;r=r+.08*noise(p,82,0,1.5)+.05*n(p.S('SurfaceImperfections016',k=2.4,i=83))
 return dirt(p,q,c,sat(r),m,h,s,grime=(98,88,76),dust=(158,150,136))
def inside(p,w):
 c,r,m,h,s=plastic(p,w,.80);r=r+.10
 if not w:return c,r,m,h,s
 q=soil(p);c=c*(1+.05*q.cloud)[...,None];d=sat(.30+.4*q.film+.2*q.cloud);c=mix(c,.38*d,(112,82,60));r=r+.1*d;return dirt(p,q,c,sat(r),m,h,s,grime=(70,52,40))
def under(p,w):
 p.ao=.45+.55*sat(p.ao) # open to the light whenever it can be seen
 c,r,m,h,s=plastic(p,w,1.05);r=r+.12
 if not w:return c,r,m,h,s
 q=soil(p);d=sat(.40+.5*q.film+.25*q.cloud);c=mix(c,.26*d,(122,88,62));r=r+.1*d;k=sat(q.scr*(.7+.4*q.cloud));c=mix(c,.4*k,(206,140,104));return dirt(p,q,c,sat(r),m,h,s,grime=(128,74,42))
if __name__=='__main__':run(globals())
