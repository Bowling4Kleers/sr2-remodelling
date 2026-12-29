"""Plain clean ceramic coffee mug: even ochre brown glaze all over, a touch darker at the rim, underside too; only the thin ring it stands on is bare pale clay. No specks, rings or stains. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.8));return np.stack([-gx,gy],-1)*p.s
CY,RAD=-16.,44.5;GIRTH=2*np.pi*RAD;PX=8;TW=int(round(GIRTH*PX));TH=1600
def field(seed,mm,mh=None):
 "Soft random patches on a tile that closes round the mug."
 g=np.random.default_rng(seed);a,b=max(4,round(GIRTH/mm*2)),max(4,round(TH/PX/(mh or mm)*2));t=cv.GaussianBlur(g.standard_normal((b*3,a*3),dtype='f'),(0,0),1.1)[b:2*b,a:2*a];q=g.standard_normal((b,a),dtype='f');q=cv.GaussianBlur(np.tile(q,(3,3)),(0,0),1.1)[b:2*b,a:2*a];q/=q.std();e=np.pad(q,2,mode='wrap')
 y,x=np.mgrid[0:TH,0:TW].astype('f');return cv.remap(e,x*a/TW+2,y*b/TH+2,cv.INTER_CUBIC)
def specks(seed,count,lo,hi):
 "Iron spots: 0 to 1, soft ragged edges."
 g=np.random.default_rng(seed);t=np.zeros((TH,TW),'f')
 for x,y,r,k,e in zip(g.uniform(0,TW,count),g.uniform(0,TH,count),lo+(hi-lo)*g.power(.35,count),g.uniform(.45,1,count),g.uniform(.7,1.4,count)):
  r*=PX;R=int(r*1.8+3);yy,xx=np.mgrid[-R:R+1,-R:R+1];v=k*np.clip(1.4-np.hypot(xx*e,yy/e)/r,0,1)**.8;iy,ix=(int(y)+yy)%TH,(int(x)+xx)%TW;t[iy,ix]=np.maximum(t[iy,ix],v)
 return cv.GaussianBlur(t,(0,0),1.)
_T={}
def tile(key,make):
 if key not in _T:_T[key]=make()
 return _T[key]
def place(p):
 "Where each point lies on the tile: round the mug and up; flat across the bottom; along the strip for the handle."
 k=p.key
 if k.startswith('handle'):return p.u+31.,p.v+17.
 r=np.hypot(p.x,p.y-CY);flat=np.abs(p.N[...,2])>.8
 if np.mean(flat)>.6 and r.min()<20:return p.x+80.,p.y-CY+80.+(60 if p.z.mean()>8 else 0)
 return np.arctan2(p.y-CY,p.x)*RAD%GIRTH,p.z+(0 if r.mean()>42 else 95.)
def look(t,u,v):return cv.remap(t,np.float32(u*PX%TW),np.float32(v*PX%TH),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
def glaze(p,w):
 u,v=place(p);F=lambda s,a,b=None:look(tile((s,a,b),lambda:field(s,a,b)),u,v)
 big,mid,small,fine,peel=F(1,70),F(2,22),F(3,7),F(4,2.4),F(5,1.1);sp=look(tile('s',lambda:specks(6,5200,.13,.62)),u,v);pin=look(tile('p',lambda:specks(7,900,.10,.2)),u,v)
 r_=np.hypot(p.x,p.y-CY);hand=p.key.startswith('handle');inner=(~np.array(hand))&(r_<41.)&(p.z>10);inner=inner.astype('f');under=(0. if hand else 1.)*step(p.z,5.2,4.)*step(-p.N[...,2],-.2,.1)
 c=full(p,(181,137,80))*(1+.014*big+.006*mid)[...,None]
 pass
 lip=0*u if hand else step(p.z+.15*mid,88.5,93.);edge=np.maximum(lip,.55*step(p.crest,.62,.85)*(1. if hand else 0.));c=mix(c,.30*edge,(150,104,56)) # thinner over the rim
 H=.05*mid+.012*small+.003*fine
 r=.20+.020*big+.012*mid
 if w:
  q=n(p.S('SurfaceImperfections008',k=6.,i=11));r=r+.030*q
  c=mix(c,(0. if hand else 0.)*step(p.z+.5*mid,8,3)*(1-inner),(104,72,42))
 clay=0*u if hand else step(p.z+.05*mid,.9,.5);k=look(tile('c',lambda:specks(8,2600,.08,.32)),u,v);b=full(p,(206,184,152))*(1+.03*mid+.05*fine+.05*peel)[...,None];b=mix(b,.12*k,(150,122,94));c=mix(c,clay,b);r=r*(1-clay)+(.74+.03*fine)*clay;H=H+clay*(.05*fine+.03*peel-.10*k)
 z=np.zeros(p.shape,'f');return c,sat(r),z,.5+.05*H,folds(p,H)
if __name__=='__main__':run(globals())
