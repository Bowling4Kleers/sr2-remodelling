"""Clean and worn surfaces for the printer. Every surface starts from library scans; positions are real millimetres from form.py."""
import sys,cv2 as cv,numpy as np
from pathlib import Path
from pbr import write_set
import scans as sc,form as q,art
cv.setNumThreads(4)
D=Path(__file__).resolve().parent;BASE=np.array([208,205,193],'f');sat=lambda a:np.clip(a,0,1);n=sc.norm
FILMS=[(9,5,89,41.6,(214,215,212)),(99.5,5,144.5,21,(226,226,220)),(99.5,31.6,144.5,39,(230,229,222))]
INKS=dict(t=(186,160,104),k=(30,30,38),c=(38,120,160),m=(150,44,92),y=(206,176,52))
class Sheet:
 def __init__(s,w,h,k,seed):s.w,s.h,s.k=w,h,k;s.g=np.random.default_rng(seed);s.V,s.U=np.mgrid[:h,:w].astype('f');s.U=(s.U+.5)/k;s.V=(s.V+.5)/k
 def S(s,id,kind='Opacity',m=1.,**o):return sc.grab(id,kind,s.w,s.h,6.1/s.k*m,**o)
 def noise(s,mm):a=max(2,round(s.w/s.k/mm));b=max(2,round(s.h/s.k/mm));return cv.resize(s.g.standard_normal((b,a),dtype='f'),(s.w,s.h),interpolation=cv.INTER_CUBIC)
 def bell(s,a,b,x,y,r=0.):c,d=np.cos(r),np.sin(r);u=s.U-a;v=s.V-b;return np.exp(-((c*u+d*v)/x)**2-((c*v-d*u)/y)**2)
 def box(s,a,b,c,d,r=0.):x=np.maximum(np.maximum(a-s.U,s.U-c),0);y=np.maximum(np.maximum(b-s.V,s.V-d),0);i=np.maximum(np.maximum(a-s.U,s.U-c),np.maximum(b-s.V,s.V-d));return np.where(i>0,np.hypot(x,y),i)
 def away(s,shapes):
  """Distance in mm to the nearest outline, negative inside, capped at 14 mm. shapes are closed outlines in sheet millimetres. Measured to the true lines, so slanted edges stay smooth."""
  g=2 if s.w>2048 else 1;k=s.k/g;D_=np.full((s.h//g,s.w//g),14.,'f')
  for P in shapes:
   P=np.array(P,float);(x0,y0),(x1,y1)=P.min(0)-14,P.max(0)+14;a0,b0=max(0,int(x0*k)),max(0,int(y0*k));a1,b1=min(D_.shape[1],int(x1*k)+1),min(D_.shape[0],int(y1*k)+1)
   if a1<=a0 or b1<=b0:continue
   y,x=np.mgrid[b0:b1,a0:a1].astype('f');x=(x+.5)/k;y=(y+.5)/k;d=np.full(x.shape,1e9,'f');ins=np.zeros(x.shape,bool)
   for (ax,ay),(bx,by) in zip(P,np.roll(P,-1,0)):
    ux,uy=bx-ax,by-ay;l=ux*ux+uy*uy
    if l<1e-9:continue
    w=np.clip(((x-ax)*ux+(y-ay)*uy)/l,0,1);np.minimum(d,(x-ax-w*ux)**2+(y-ay-w*uy)**2,out=d)
    if ay!=by:ins^=((ay>y)!=(by>y))&(x<ax+(y-ay)*ux/uy)
   d=np.minimum(np.sqrt(d),14);S_=D_[b0:b1,a0:a1];np.minimum(S_,np.where(ins,-d,d),out=S_)
  return cv.resize(D_,(s.w,s.h),interpolation=cv.INTER_LINEAR)
 def draw(s,lines,width):
  im=np.zeros((s.h,s.w),np.uint8)
  for l in lines:cv.polylines(im,[np.int32(np.round(np.array(l)*s.k*16))],False,255,max(1,round(width*s.k)),cv.LINE_AA,4)
  return im.astype('f')/255
 def strokes(s,rows,seed,blur=.18):
  """Dragged marks: (x, y, length, angle, width, strength, count)"""
  r=np.random.default_rng(seed);out=np.zeros((s.h,s.w),'f')
  for x,y,l,a,wd,amt,cnt in rows:
   for i in range(cnt):
    o=r.normal(0,wd*1.6)*(i>0);x0=x+r.normal(0,.12*l)*(i>0)-np.sin(a)*o;y0=y+np.cos(a)*o;L=l*r.uniform(.45,1.1);b=r.uniform(-.07,.07)*L;one=np.zeros((s.h,s.w),np.uint8);last=None
    for t in np.linspace(0,1,20):
     p=(x0+(t-.5)*L*np.cos(a)-np.sin(a)*b*np.sin(np.pi*t),y0+(t-.5)*L*np.sin(a)+np.cos(a)*b*np.sin(np.pi*t));p=tuple(round(c*s.k*16) for c in p)
     if last:cv.line(one,last,p,int(255*np.sin(np.pi*min(1,t*1.15))**.6),max(1,round(wd*s.k*r.uniform(.5,1.1))),cv.LINE_AA,4)
     last=p
    out=np.maximum(out,cv.GaussianBlur(one,(0,0),max(.4,blur*s.k)).astype('f')/255*amt*r.uniform(.5,1))
  return out
 def cuts(s,rows,seed,num=60):
  r=np.random.default_rng(seed);out=np.zeros((s.h,s.w),'f')
  def one(x,y,l,a,v,wd=1):
   b=r.uniform(-.03,.03)*l;old=(round(x*s.k*16),round(y*s.k*16))
   for t in np.linspace(.1,1,10):
    e=(x+t*l*np.cos(a)-np.sin(a)*b*np.sin(t*np.pi),y+t*l*np.sin(a)+np.cos(a)*b*np.sin(t*np.pi));e=tuple(round(c*s.k*16) for c in e);cv.line(out,old,e,float(v*min(1,5*t,5*(1.1-t))*r.uniform(.5,1.1)),wd,shift=4);old=e
  for i in range(num):one(r.uniform(0,s.w/s.k),r.uniform(0,s.h/s.k),1+r.exponential(4),r.uniform(0,6.28),r.uniform(.12,.45))
  for x,y,l,a,c,sp,v in rows:
   for j in range(c):o=r.normal()*sp;one(x+r.normal()*.14*l-o*np.sin(a),y+o*np.cos(a),l*r.uniform(.35,1.2),a+r.normal()*.05,v*r.uniform(.35,1),2 if not j else 1)
  return cv.GaussianBlur(out,(3,3),.535)
 def prints(s,P):
  out=np.zeros((s.h,s.w),'f')
  for i,(a,b,z,v) in enumerate(P):
   e=int(20*z*s.k);x,y=int(a*s.k),int(b*s.k);X0,X1,Y0,Y1=max(0,x-e),min(s.w,x+e),max(0,y-e),min(s.h,y+e)
   if X1<=X0 or Y1<=Y0:continue
   l=sat(1.7*sc.grab('Fingerprints009','Opacity',X1-X0,Y1-Y0,6.1/s.k*1.9,ox=137*i,oy=401*i)+1.1*sc.grab('Fingerprints006','Opacity',X1-X0,Y1-Y0,6.1/s.k*1.2,ox=733*i,oy=211*i))
   d=np.hypot(s.U[Y0:Y1,X0:X1]-a,s.V[Y0:Y1,X0:X1]-b);out[Y0:Y1,X0:X1]=np.maximum(out[Y0:Y1,X0:X1],np.exp(-(d/(9.5*z))**4)*v*l)
  return out
def plastic(s,seed=0):
 """Moulded, faintly speckled office plastic: colour, roughness, fine spark texture. The original prop is speckled the same way."""
 fleck=n(cv.GaussianBlur(s.g.standard_normal((s.h,s.w),dtype='f'),(0,0),max(.5,.09*s.k)));warm=n(cv.GaussianBlur(s.g.standard_normal((s.h,s.w),dtype='f'),(0,0),max(.8,.5*s.k)))
 c=np.zeros((s.h,s.w,3),'f')+BASE;c+=(n(s.S('Plastic013B','Color',ox=seed))*1.5+fleck*1.5)[...,None]+warm[...,None]*np.array([1.1,.2,-1.2],'f')+(s.noise(70)*1.1)[...,None]*np.array([.7,1,1.6],'f')
 r=.50+.05*n(s.S('Plastic013B','Roughness',ox=seed))+.02*n(s.S('Plastic004','Height',3.6));return c,r,sc.relief(s.S('Plastic004','Normal',4.4,ox=seed),11)
def filth(s,o=0):return dict(film=sat(s.S('SurfaceImperfections016',ox=o)*1.5),speck=sat(s.S('SurfaceImperfections014',ox=611+o,oy=207)*1.5),lint=s.S('SurfaceImperfections013',ox=300+o,oy=900),blot=n(s.S('SurfaceImperfections008',m=1.4,ox=77+o,oy=1300)),hair=np.maximum(s.S('Scratches003',ox=90+o,oy=1200),.9*s.S('Scratches002',ox=800+o,oy=350)),fine=s.S('Scratches005',ox=o)*.6,touch=s.S('Fingerprints002',m=1.35,ox=o),
 tone=n(s.S('Plastic018B','Color',m=1.15,ox=250+o,oy=640)),stain=n(s.S('Plastic018B','Roughness',m=1.15,ox=250+o,oy=640)))
def worn(s,c,r,grain,h,ao,mt,z,age,dust,rub,haze,grime,P,scr,black,ink=(),clean=None):
 """Lay years of use over a clean surface. clean=1 protects printed film from the plastic's own ageing."""
 kp=1-(clean if clean is not None else 0.);f=z['film'];lay=lambda c,a,col:c*(1-a[...,None])+a[...,None]*np.array(col,'f')
 dust=sat(dust*(.28+1.05*f*(.55+.45*z['speck']))+.10*f+.4*sat(z['lint']-.25));oil=sat(sat(1.15*rub+.95*haze+.07)*(.25+z['touch']));pr=s.prints(P);age=sat(age+.02*z['blot']);low=sat(.5-.5*n(cv.GaussianBlur(s.S('Plastic004','Height',1.4),(0,0),.8)))
 busy=np.zeros_like(c[...,0])
 for a,b,l,t,ct,sp,v in scr:busy=np.maximum(busy,np.exp(-((((s.U-a-.5*l*np.cos(t))*np.cos(t)+(s.V-b-.5*l*np.sin(t))*np.sin(t))/(.75*l))**2+(((s.V-b)*np.cos(t)-(s.U-a)*np.sin(t))/(3.2*sp+5))**2))*v)
 scratch=sat((.16+.95*busy)*(1.25*z['hair']+.45*z['fine'])+.6*s.cuts(scr,51+len(scr),90));gunk=sat(grime*(.25+.75*f+.45*z['speck']+.12*z['blot']));rubbed=sat(rub*(.75+.5*sat(.5+.3*z['blot'])));hand=sat(sat(rub+haze)*(.35+.4*sat(.5+.35*z['blot'])));veil=sat(.32+.07*z['blot']+.32*f)
 c=c+((z['tone']*1.9+z['blot'])*kp)[...,None]*np.array([.92,1,1.12],'f')-(age*kp)[...,None]*np.array([13,25,54],'f')-((oil*.55+hand*.5+pr*.25)*kp)[...,None]*np.array([40,46,52],'f')-(veil*(.4+.6*kp))[...,None]*np.array([12,15,20],'f')
 c=lay(c,.46*dust,[150,144,130]);c=lay(c,.62*gunk,[84,74,58]);soil=sat((f*.8+z['speck']*.6+.06*z['blot']-.42)*1.3)*(.25+.75*low);c=lay(c,.17*soil*kp,[88,78,61]);bk=sat(black*(.35+.75*(1-low))*(.65+.5*z['speck']));c=lay(c,.8*bk,[46,43,40]);wet=0
 for m_,col in ink:a=sat(m_*(.55+.6*(1-low))*(.75+.35*z['speck']));c=lay(c,.72*a,INKS[col]);wet=np.maximum(wet,a)
 c=c+(scratch*17*(.5+.5*kp))[...,None]-(np.roll(scratch,1,0)*9)[...,None]
 r=r+(.062*z['stain']+.036*z['blot'])*(.4+.6*kp)+.24*dust-.17*oil-.15*pr-.13*rubbed+.17*scratch+.13*gunk-.05*bk+.05*veil-.08*wet
 return c,np.clip(r,.16,.93),mt*(1-.4*dust),sat(h-.14*scratch+.03*dust-.02*gunk),sat(ao-.16*dust-.05*hand),grain*(1-.45*rubbed-.35*sat(dust*1.1)-.2*pr)[...,None]
def meet(s,c,r):
 """The rolled edge joins two places on the sheet. Bring their slow tone together along that line so no seam shows."""
 L=q.top.length;E=[q.edge(a) for a in np.linspace(4,L-4,420)];m=1024;k=m/q.WIDE;f=np.dstack([c,r*255]).astype('f');lo=cv.GaussianBlur(cv.resize(f,(m,m),interpolation=cv.INTER_AREA),(0,0),2.6*k);D_=np.zeros((m,m,4),'f')
 for sg in(1,-1):
  a=np.array([(195+sg*(e[0][0]+7),q.TALL-e[0][1]) for e in E],'f');b=np.array([(393+e[1][0],(112 if sg>0 else 226)-e[1][1]) for e in E],'f')
  at=lambda p:lo[np.clip(np.int32(p[:,1]*k),0,m-1),np.clip(np.int32(p[:,0]*k),0,m-1)]
  va,vb=at(a),at(b);t=(va+vb)/2
  for p,v in((a,va),(b,vb)):
   dv=cv.blur((t-v)[None],(9,1))[0];im=np.full((m,m),255,np.uint8);cv.polylines(im,[np.int32(p*k)],False,0,1);d,lab=cv.distanceTransformWithLabels(im,cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
   lut=np.zeros((lab.max()+1,4),'f');ys,xs=np.nonzero(im==0);near=((xs[:,None]/k-p[None,:,0])**2+(ys[:,None]/k-p[None,:,1])**2).argmin(1);lut[lab[ys,xs]]=dv[near];w=np.exp(-(d/(9*k))**2)[...,None]
   D_=D_*(1-w)+cv.GaussianBlur(lut[lab],(0,0),1.5)*w
 D_=cv.resize(D_,(s.w,s.h),interpolation=cv.INTER_LINEAR);return c+D_[...,:3],np.clip(r+D_[...,3]/255,.16,.93)
def nickel():
 """Bright plated shell, latch wire, screws and blades: dulled plating, fine rubs, dirt in the lows, a few rust pin points. The border fades into the opposite side, so it repeats without a mirror line."""
 e=128;N=1024+e;k=1024/84;s=Sheet(N,N,k,77);z=filth(s,1500);dull=n(s.S('Metal048C','Roughness'));h=np.full((N,N),.5,'f')
 cut=s.cuts([(5,8,30,.2,14,8,.7),(10,30,26,-.15,12,6,.7),(48,20,28,.9,14,7,.7),(40,58,30,-.5,14,8,.7),(66,74,24,.1,12,6,.7)],5,200);tar=sat(.45+.22*z['blot']+.1*s.noise(12));rust=sat((z['speck']-.55)*2.2)*sat(.2+.6*z['film'])*.4;dirt=sat(.35*z['film']+.25*z['speck']-.12)
 c=np.zeros((N,N,3),'f')+np.array([186,183,174],'f');cl=c+(dull*2)[...,None];c=c-(tar*30)[...,None]*np.array([.8,1,1.35],'f')+(dull*3)[...,None]+(cut*14)[...,None];lay=lambda c,a,col:c*(1-a[...,None])+a[...,None]*np.array(col,'f');c=lay(c,.5*dirt,[74,64,50]);c=lay(c,.75*rust,[112,66,36])
 r=.30+.05*dull+.12*tar+.25*dirt+.3*rust+.08*cut;mt=1-.55*dirt-.8*rust;ao=1-.1*dirt;hh=h-.06*cut+.03*rust+.01*dull;f=np.linspace(0,1,e,dtype='f');f=f*f*(3-2*f)
 def M(a):
  a=np.array(a,'f');y=f.reshape(-1,1,*[1]*(a.ndim-2));x=f.reshape(1,-1,*[1]*(a.ndim-2));a[:,:e]=a[:,:e]*x+a[:,1024:]*(1-x);a[:e]=a[:e]*y+a[1024:]*(1-y);return a[:1024,:1024]
 write_set(D/'Clean','Nickel',M(cl),M(.27+.03*dull),M(0*h+1),M(h+.01*dull),M(0*h+1),1.4,levels=1);write_set(D,'Nickel',M(c),M(np.clip(r,.2,.85)),M(sat(mt)),M(hh),M(ao),1.8);print('Painted Nickel',flush=True)
def save(name,s,clean,rest,far=None):
 c,r,g,h,ao,mt=clean;write_set(D/'Clean',name,c,np.clip(r,.1,.95),mt,h,ao,2.25,levels=1,slope=g)
 c,r,mt,h,ao,g=worn(s,c,r,g,h,ao,mt,*rest[:-1],**rest[-1]);c,r=meet(s,c,r) if name=='Case' else (c,r);write_set(D,name,c,r,mt,h,ao,2.5,slope=g,far=far);print('Painted',name,flush=True)
def standins(s,A):
 """What the far shapes no longer have, painted at its true outline: windows, port, inlet, switch, slots, wells, panels and labels."""
 T=q.TALL;K=s.k*16;REAR=lambda P,x0,z0:[(195+x0+x,T-q.sr(z0+z)) for x,z in P];SK=lambda P:[(195+x,T-b) for x,b in P];circle=lambda x,y,r:[(x+r*np.cos(a),y+r*np.sin(a)) for a in np.linspace(0,6.283,40)[:-1]]
 text=[]
 for k in('panel','left','label','caution','badge'):
  a0,b1,m=q.DETAIL[k][3],q.DETAIL[k][4],q.DETAIL[k][2];B=A[k][:,::-1] if k=='label' else A[k];B=np.dstack([B[...,:3]*B[...,3:],B[...,3]]);B=cv.resize(B,(round(B.shape[1]*s.k/m),round(B.shape[0]*s.k/m)),interpolation=cv.INTER_AREA)
  if k=='caution':B=B[::-1,::-1]*.45;x0,y0=195+q.CAUTION[0],T-q.sr(q.CAUTION[2])
  elif k=='label':B=B[::-1];x0,y0=195+q.LABEL[0],T-q.sr(q.LABEL[2])   # the skin's rows run down the back wall
  elif k=='badge':x0,y0=195+q.BADGE[0]-q.BADGE[2]/2,T-q.sy(q.BADGE[1])-q.BADGE[3]/2
  else:x0,y0=195+a0,T-q.sf(b1)
  text.append((B,round(x0*s.k),round(y0*s.k)))
 def paint(c):
  c=c.copy()
  def fill(P,col,gain=None):cv.fillPoly(c,[np.int32(np.round(np.array(P)*K))],col,cv.LINE_8,4)
  def shade(P,g):
   im=np.zeros(c.shape[:2],np.uint8);cv.fillPoly(im,[np.int32(np.round(np.array(P)*K))],255,cv.LINE_8,4);c[im>0]*=g
  hl,wl=q.LABEL[3]-q.LABEL[2],q.LABEL[1]-q.LABEL[0]
  for a1,b1,a2,b2,col in FILMS:fill([(195+q.LABEL[1]-a,T-q.sr(q.LABEL[3]-b)) for a,b in((a1,b1),(a2,b1),(a2,b2),(a1,b2))],col)
  x,y,w,h=q.BADGE;y=q.sy(y);fill([(195+x+i*w/2,T-y+j*h/2) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],(222,223,225))
  for B,x0,y0 in text:S_=c[y0:y0+B.shape[0],x0:x0+B.shape[1]];S_[:]=S_*(1-B[...,3:])+B[...,:3]
  F=lambda x,z,r:circle(195+x,T-q.sf(z),r);pill=lambda x,z,a,r:cv.line(c,tuple(int((195+x-a)*K) if i==0 else int((T-q.sf(z))*K) for i in(0,1)),(int((195+x+a)*K),int((T-q.sf(z))*K)),r[1],round(r[0]*s.k),cv.LINE_8,4)
  fill(F(*q.POWER,10.3),(26,26,28));fill(F(*q.POWER,7.7),(214,213,206))
  for x,z in q.OVAL:pill(x,z,3.3,(5.8,(120,118,112)));pill(x,z,3.3,(4.7,(212,211,204)))
  for i,(x,z) in enumerate(q.LEDS):fill(F(x,z,1.3),(30,62,36) if i==0 else (74,22,18))
  for x,z in q.LAMP:P=lambda a,b:[(195+x+i,T-q.sf(z)+j) for i,j in q.bend([(a,b),(-a,b),(-a,-b),(a,-b)],1.,3)];fill(P(4.8,2.9),(20,18,18));fill(P(4.3,2.4),(78,22,18))
  for x,y in q.WELLS:fill(circle(195+x,T-q.sy(y),4.7),(136,134,128));fill(circle(195+x,T-q.sy(y),3.2),(150,148,142))
  for P in q.VENTS:fill([(393+x,112-z) for x,z in P],(112,111,107))
  # foot windows, finger hole
  for k in(0,1):fill(SK(q.notch(k)),(128,127,122))
  for sg in(-1,1):fill(REAR(circle(0,0,3.),q.NOTCH[0][0]+sg*16.5,8.2),(176,174,168))
  shade(SK(q.hole()),.86)
  x,z,_,_=q.PORT;d=lambda W,H,r:q.bend([(W/2,H/2),(-W/2,H/2),(-W/2+2.2,-H/2),(W/2-2.2,-H/2)],r,4)
  fill(REAR(d(62.,15.7,1.5),x,z),(152,150,144))
  for sg in(-1,1):fill(REAR([(sg*27.6+a,b) for a,b in((2.7,6.7),(-2.7,6.7),(-2.7,-6.7),(2.7,-6.7))],x,z),(176,174,168));fill(REAR(circle(sg*27.6,0,2.2),x,z),(96,94,90))
  fill(REAR(d(48.1,12.1,3.),x,z),(196,194,187));fill(REAR(d(47.,11.,2.5),x,z),(38,38,40));fill(REAR([(21.5,3.1),(-21.5,3.1),(-21.5,-3.1),(21.5,-3.1)],x,z),(9,9,10))
  for i in range(18):
   for sg in(-1,1):a=(i-8.5)*2.159;fill(REAR([(a+.55,sg*3.),(a-.55,sg*3.),(a-.55,sg*2.),(a+.55,sg*2.)],x,z),(150,124,72))
  # inlet in its block
  x,z=q.INLET;shade(SK(q.seat()),.80);fill(REAR(q.ear(),x,z),(40,40,42));fill(REAR([(14.8,11.2),(-14.8,11.2),(-14.8,-11.2),(14.8,-11.2)],x,z),(50,50,53));fill(REAR([(12.2,4.1),(8.1,8.2),(-8.1,8.2),(-12.2,4.1),(-12.2,-8.2),(12.2,-8.2)],x,z),(10,10,11))
  for sg in(-1,1):fill(REAR(circle(sg*20.,0,2.9),x,z),(66,66,69))
  for a,b in((-7,-2),(7,-2),(0,2)):fill(REAR([(a+1,b+2),(a-1,b+2),(a-1,b-2),(a+1,b-2)],x,z),(150,148,142))
  # rocker switch with its line and ring, seen from behind
  x,z,w,h=q.SWITCH;bx=lambda a,b,o=0:[(a,b+o),(-a,b+o),(-a,-b+o),(a,-b+o)];fill(REAR(bx(w/2,h/2),x,z),(34,34,36));fill(REAR(bx(5.9,11.2),x,z),(14,14,15));fill(REAR(bx(5.5,5.3,-5.4),x,z),(62,62,65));fill(REAR(bx(5.5,5.3,5.4),x,z),(46,46,49));fill(REAR(bx(.5,2.2,5.6),x,z),(216,216,210));fill(REAR(circle(0,-5.6,2.4),x,z),(216,216,210));fill(REAR(circle(0,-5.6,1.5),x,z),(62,62,65))
  return c
 return paint
def case():
 N=4096;s=Sheet(N,N,N/q.WIDE,701);U,V=s.U,s.V;z=filth(s);c,r,g=plastic(s);h=np.full((N,N),.5,'f')+.012*n(s.S('Plastic013B','Height'));ao=np.ones((N,N),'f');T=q.TALL
 X=U-195;L=T-V;skin=(abs(X)<196)&(L>=-1)&(L<360);ls=np.linspace(0,q.top.length,1200);pr=np.array([[*q.top.at(a)[0],*q.top.at(a)[2]] for a in ls]);at=lambda i:np.interp(L[:,0],ls,pr[:,i]).astype('f')[:,None]+0*X
 Y,Z,nz=at(0),at(1),at(3);S=q.SEAM;s1,s3,s4=q.doortop()+.4,q.sy(14.6),q.sr(q.BACK)-q.GAP;s0=q.sf(q.DOOR[0])-3.4;SK=lambda P:[(195+x,T-b) for x,b in P];sl0,sl1=q.sy(q.SLOT[0]),q.sy(q.SLOT[1])
 inside=s.away([SK(q.door(.2)+[(S,s4+.2),(-S,s4+.2)])]);door=skin&(inside<0)&(L<s1);line=lambda d,w:np.exp(-(d/w)**2);gap=np.maximum.reduce([line(inside,.42),line(L-s1,.42)*(abs(X)<S),line(L-s3,.42)*(abs(X)<S)])*skin;near_=np.maximum.reduce([np.exp(-abs(inside)/1.7),np.exp(-abs(L-s1)/1.7)*(abs(X)<S),np.exp(-abs(L-s3)/1.7)*(abs(X)<S)])*skin
 def lap(kx,ky,x0,x1,l0,l1,rr):return s.box(195+x0,T-l1,195+x1,T-l0)-rr
 # rows of the skin run over the back upside down, so back wall text is set turned round
 c*=(1-.72*gap)[...,None];ao-=.35*gap+.12*near_
 px,pz,pw,ph=q.PORT;A=art.make()
 slot=s.box(195-118.6,T-sl1,195+118.6,T-sl0)
 # ---- years of use
 right=(U>392)&(V<113);left=(U>392)&(V>=113)&(V<227);uu=U-393;zs=np.where(right,112-V,226-V);side=right|left;plate=(U>393)&(V>=229)&(V<435);blue=(U>393)&(V>=511);base=(U<391)&(V>376);bx=U-195;by=92-(V-378)
 cloud=s.noise(90);up=np.where(skin,sat(nz)**1.5,0);lid=skin&(abs(X)<S)&(L>s1)&(L<s3)
 age=np.where(skin,.30+.38*up+.12*cloud+.10*lid-.06*door,np.where(side,.30+.25*sat(zs/110)+.12*cloud,.22+.1*cloud))
 foot=np.where(skin,np.exp(-Z/5.)*(up<.1),0)+np.where(side,np.exp(-zs/5.),0)
 dust=.62*up*(.75+.25*cloud)+.8*np.exp(-np.maximum(slot,0)/9.)*skin*(slot>0)+.55*near_+.35*foot+np.where(plate,.3+.2*sat((330-V)/80),0)+np.where(base,.45+.2*cloud,0)
 # things set on the lid and wiped by a sleeve: cleaner patches with a dusty border
 sq=sat(.5-s.box(195-96,T-168,195-28,T-128)/1.6)*lid;wipe=s.bell(195+45,T-120,60,15,.12)*lid;dust=dust*(1-.7*sq)*(1-.75*wipe)+.5*np.exp(-abs(sq-.5)/.16)*(sq>.02)
 scoop=s.bell(195,T-s1+2,34,9);corner=s.bell(195+171,T-60,14,24)+s.bell(195-171,T-60,14,24);grip=s.bell(195+S+6,T-95,16,26)+s.bell(195-S-6,T-95,16,26)
 rub=np.where(skin,.85*scoop+.55*corner+.5*s.bell(195,T-70,120,7)+.35*grip+.45*s.bell(195+145,T-40,26,22),0)+np.where(side,.5*s.bell(393+60,60 if 1 else 0,40,20)*right+.5*s.bell(393+60,174,40,20)*left,0)+np.where(plate,.5*s.bell(492,247,60,9),0)
 haze=np.where(skin,.8*s.bell(195+20,T-s1-7,60,7,.05)+.5*s.bell(195-150,T-100,18,30,.3)+.6*s.bell(195+150,T-90,18,36,-.2),0)+np.where(side,.5*s.bell(470,70,60,18,.2)+.5*s.bell(470,190,60,18,-.2),0)
 grime=sat(.9*near_*(.55+.45*sat(.5+.5*cloud))+.8*foot+.55*np.exp(-np.maximum(slot,0)/2.)*skin+np.where(base,.25*sat(cloud),0))
 # dirt gathers along the true outline of every opening, slot and screw well
 rows=[(s.away([[(393+x,112-z) for x,z in P] for P in q.VENTS]),.75,1.),(s.away([[(195+x+4.8*np.cos(a),T-q.sy(y)+4.8*np.sin(a)) for a in np.linspace(0,6.2,30)] for x,y in q.WELLS]),.75,.9)]
 rnd=lambda a,b,c1,d1,r:q.bend([(a,q.sr(d1)),(b,q.sr(d1)),(b,q.sr(c1)),(a,q.sr(c1))],r,8);sx,sz,sw,sh=q.SWITCH;a,b,c1,d1=q.LABEL
 rows+=[(s.away([SK(q.notch(0)),SK(q.notch(1)),SK(q.hole()),SK(q.seat()),SK(rnd(sx-sw/2,sx+sw/2,sz-sh/2,sz+sh/2,1.))]),.6,1.),(s.away([SK(rnd(a,b,c1,d1,12.)),SK(rnd(*q.CAUTION,1.5))]),.45,.9)]
 a,b,c1,d1=q.PANEL;rows+=[(s.away([SK(q.bend([(e,q.sf(c1)),(f,q.sf(c1)),(f,q.sf(d1)),(e,q.sf(d1))],2.5,6)) for e,f in((a,b),(-b,-a))]),.45,.8)];lump=.55+.6*sat(.5+.35*z['blot'])
 for d,amt,wd in rows:grime=np.maximum(grime,amt*np.exp(-np.maximum(abs(d),0)/wd)*lump)
 t=T-s1;P=[(195-8,t-7,1.,.95),(195+13,t-9,1.,.85),(195-30,t-10,.9,.6),(195+4,t+9,1.,.7),(195+60,t-26,1.1,.6),(195-120,t-30,1.1,.75),(195-136,t-42,1.,.7),(195+138,t-34,1.1,.8),(195+128,t-55,1.,.65),(195+90,T-150,1.1,.6),(195-60,T-150,1.,.55),(393+70,50,1.1,.8),(393+88,42,1.,.7),(393+70,170,1.1,.8),(393+52,178,1.,.6),(195+150,T-215,1.,.6),(480,250,1.,.8),(505,248,1.,.7),(195+40,T-300,1.,.5)]
 scr=[(195-70,T-110,90,.1,8,4,.75),(195+30,T-140,70,-.35,7,3,.7),(195-165,T-90,50,1.2,7,3,.8),(195+168,T-52,30,1.4,6,2,.8),(195-40,T-46,70,.03,7,2,.7),(195+100,T-180,40,.8,5,2,.6),(420,80,80,.1,8,4,.7),(430,200,90,-.12,8,4,.75),(195-100,T-310,90,.05,8,4,.6),(60,470,150,.3,12,9,.85),(230,440,120,-.2,12,9,.85),(195-150,T-225,40,.4,5,2,.6),(440,320,60,1.3,6,3,.6)]
 black=s.strokes([(195-174,T-22,18,1.5,1.3,.8,3),(195+80,T-14,40,.02,1.5,.75,4),(195-60,T-12,30,-.03,1.4,.7,3),(393+30,96,40,.05,1.6,.75,4),(393+120,212,50,-.04,1.7,.8,4),(195+178,T-140,22,1.3,1.2,.6,3),(195-90,T-335,46,.02,1.6,.7,4),(100,430,60,.6,1.8,.6,4),(300,520,50,-.3,1.8,.6,4)],31)
 blob=lambda x,y,a,sd:sat((1.15-np.hypot((U-x)/a,(V-y)/(a*.8))+.16*s.noise(3.+sd))*3)
 # ink from changing cartridges: thumb prints and a wiped smear at the lid's lower edge
 ik=[(sat(.9*s.prints([(195+34,t-8,.9,1.),(195+47,t-13,.8,.8)])+.55*s.strokes([(195+40,t-16,26,-.25,3.4,.8,3)],7,.7)),'k'),(.42*s.prints([(195-40,t-9,.8,1.)])+.8*blob(195-52,t+7,1.5,1),'c'),(.8*s.strokes([(195-36,t-13,15,.4,2.,.8,2)],9,.5)+.7*blob(195+22,t+10,1.1,2),'m')]
 # old tape on the right shoulder: yellowed glue, dirty at its edge
 tk=s.box(195+128,T-178,195+166,T-163);tack=sat(.5-tk*2);rim=np.exp(-abs(tk)/.3)*sat(.3+.7*z['film']);age=age*(1-.75*tack*skin);dust=dust*(1-.5*tack*skin);im=np.zeros((N,N),np.uint8)
 for l in q.ARROW:cv.polylines(im,[np.int32([[(q.GUIDE[0][0]+y-16)*s.k*16,(q.GUIDE[0][1]+80-(z_-60)+q.BLUE)*s.k*16] for y,z_ in l])],False,255,round(.75*s.k),cv.LINE_AA,4)
 ar=cv.GaussianBlur(im.astype('f')/255,(0,0),.12*s.k);h=(h+.30*ar).astype('f');ao-=.14*sat(cv.GaussianBlur(ar,(0,0),.6*s.k)*2-ar);grime=np.maximum(grime,.5*sat(cv.GaussianBlur(ar,(0,0),.6*s.k)*2.2-1.2*ar)) # moulded arrow
 navy=np.array([62,67,108],'f');c=np.where(blue[...,None],navy+(c-BASE)*.8,c);d=(c,r,g,h,ao,np.zeros((N,N),'f'))
 write=(z,age,dust,rub,haze,grime+.30*rim*skin,P,scr,black,dict(ink=ik,clean=.6*blue));
 save('Case',s,d,write,standins(s,A))
def detail():
 N=q.PX;A=art.make();C=np.zeros((N,N,3),'f')+BASE;R_=np.full((N,N),.5,'f');M=np.zeros((N,N),'f');H=np.full((N,N),.5,'f');O=np.ones((N,N),'f');G=np.zeros((N,N,2),'f');out={k:[a.copy() for a in(C,R_,G,H,O,M)] for k in('clean','worn')}
 size=dict(panel=(q.PANEL[1]-q.PANEL[0],q.PANEL[3]-q.PANEL[2]),left=(q.PANEL[1]-q.PANEL[0],q.PANEL[3]-q.PANEL[2]),rocker=(11.2,22.4),label=(q.LABEL[1]-q.LABEL[0],q.LABEL[3]-q.LABEL[2]),badge=(46,14),caution=(q.CAUTION[1]-q.CAUTION[0],q.CAUTION[3]-q.CAUTION[2]),red=(3.4,3.4),green=(3.4,3.4),key=(17.2,17.2))
 for i,(k,(wm,hm)) in enumerate(size.items()):
  x,y,m=q.DETAIL[k][:3];e=8;w,h=round(wm*m)+2*e,round(hm*m)+2*e;s=Sheet(w,h,m,900+i);s.U-=e/m;s.V-=e/m;U,V=s.U,s.V;z=filth(s,i*900+100);c,r,g=plastic(s,300*i);hh=np.full((h,w),.5,'f');ao=np.ones((h,w),'f');mt=np.zeros((h,w),'f');P=[];scr=[];black=0*U;clean=0*U;ink=[]
  edge=np.exp(np.minimum(s.box(0,0,wm,hm),0)/1.3);age=.34+.1*s.noise(30);dust=.25*edge+.12;rub=0*U;haze=0*U;grime=.75*edge
  a=np.zeros((h,w,4),'f')
  if k in A:
   b=A[k][:,::-1] if k in('label','caution') else A[k];hh_,ww_=min(h-2*e,b.shape[0]),min(w-2*e,b.shape[1]);a[e:e+hh_,e:e+ww_]=b[:hh_,:ww_]
  if k=='panel':
   X=lambda x:x-q.PANEL[0];Z=lambda v:q.PANEL[3]-v;px,pz=X(q.POWER[0]),Z(q.POWER[1]);d=np.hypot(U-px,V-pz);rub=.9*np.exp(-((d-11)/6)**2)+sum(.7*s.bell(X(o[0]),Z(o[1]),9,5) for o in q.OVAL);grime=np.maximum(grime,.95*np.exp(-abs(d-10.8)/.9))
   for o in q.OVAL:l=np.hypot(np.maximum(abs(U-X(o[0]))-3.3,0),V-Z(o[1]));grime=np.maximum(grime,.95*np.exp(-abs(l-3.1)/.6))
   for o in q.LEDS:grime=np.maximum(grime,.8*np.exp(-abs(np.hypot(U-X(o[0]),V-Z(o[1]))-1.5)/.4))
   P=[(px+8,pz-9,.9,.9),(px-10,pz+3,.9,.8),(X(q.OVAL[0][0])+4,Z(q.OVAL[0][1])+5,.8,.8),(X(q.OVAL[1][0])-5,Z(q.OVAL[1][1])+4,.8,.7)];scr=[(4,40,26,.1,6,2,.8),(24,12,16,.6,5,2,.7)];black=s.strokes([(6,43,12,.05,.8,.8,3),(38,20,7,1.2,.6,.6,2)],41);ink=[(.75*s.prints([(X(q.OVAL[0][0])-1,Z(q.OVAL[0][1])-7,.6,1.)]),'k'),(.7*s.strokes([(9,17,6,.3,.9,.9,2)],5,.3),'c')]
  if k=='left':
   for x_,z_ in q.LAMP:grime=np.maximum(grime,.9*np.exp(-abs(s.box(x_+q.PANEL[1]-4.8,q.PANEL[3]-z_-2.9,x_+q.PANEL[1]+4.8,q.PANEL[3]-z_+2.9))/.8))
   P=[(20,16,1.,.75),(12,24,.9,.5)];haze=.6*s.bell(20,18,16,10,.4);scr=[(3,12,30,.5,7,3,.8),(10,38,22,-.1,5,2,.7)];black=s.strokes([(30,40,12,.2,.9,.8,3),(5,8,9,1.4,.7,.6,2)],43)
  if k=='rocker':c=c*0+np.array([33,33,35],'f')+n(s.S('Plastic013B','Color'))[...,None]*1.2;r=r*0+.46+.03*z['stain'];age*=0;rub=.7*s.bell(5.6,16,5,5)+.6*s.bell(5.6,6,5,5);P=[(5,17,.5,.8),(6,5,.5,.7)];scr=[(1,18,8,.3,5,1.,.8)];clean=0*U+.9
  if k=='badge':
   d=s.box(.6,.6,45.4,13.4)-.0;foil=sat(.5-(d)*m);br=n(cv.blur(np.random.default_rng(6).standard_normal((h,w)).astype('f'),(71,1)));c=c*(1-foil[...,None])+foil[...,None]*(np.array([212,213,214],'f')+(br*2.)[...,None]);r=np.where(foil>.5,.30+.012*br,r);mt=foil*.35;clean=foil*.95;g=g*(1-.92*foil)[...,None];age=.15*(1-foil);scr=[(4,4,34,.05,9,2.4,1.),(20,9,20,-.3,6,2,.9)];P=[(33,8,.8,.8)]
  if k=='label':
   # two paper-backed films stuck flat on the recess floor
   flat_=np.zeros((h,w),'f');fx=lambda x0,x1:(wm-x1,wm-x0);rows=FILMS;lift=0*U
   for x0,y0,x1,y1,col in rows:
    x0,x1=fx(x0,x1);d=s.box(x0+1.2,y0+1.2,x1-1.2,y1-1.2)-1.2;t=sat(.5-d*m);br=n(cv.blur(np.random.default_rng(int(x0)).standard_normal((h,w)).astype('f'),(61,1)));c=c*(1-t[...,None])+t[...,None]*(np.array(col,'f')+(br*1.6)[...,None]);r=r*(1-t)+t*(.27+.012*br);g=g*(1-.92*t)[...,None];flat_=np.maximum(flat_,t);grime=np.maximum(grime,.85*np.exp(-np.maximum(d,0)/.8)*(d>-.12)*.8);hh-=.10*np.exp(-(d/.18)**2);lift=np.maximum(lift,np.exp(np.minimum(d,0)/1.)*(.35+.8*z['film'])*t)
   clean=flat_*.86;grime=np.maximum(grime,.55*sat(lift));dust=dust+.5*sat((V-hm+7)/7)+.2;scr=[(30,12,60,.08,12,5,.95),(70,30,50,-.12,12,5,.95),(8,34,34,.2,8,3,.9)];P=[(60,30,1.,.8),(100,14,1.,.6)];mt=flat_*.12
  if k=='caution':
   em=cv.GaussianBlur(a[...,3],(0,0),.7);hh+=.34*em;g=g*.30;near_=sat(cv.GaussianBlur(a[...,3],(0,0),3.)*1.9-a[...,3]);ao-=.16*near_;grime=np.maximum(grime*.8,.85*cv.GaussianBlur(near_,(0,0),.7));c=c+(em*5)[...,None];rub=.35*em;scr=[(12,8,34,.1,7,3,.7)];P=[(40,14,1.,.5)];a=a*0
  if k=='key':g=g*.45;r=r-.06;age*=.8;edge*=0;grime*=0;dust*=.3;rub=.6*s.bell(8.6,8.6,6,6);P=[(8,9,.7,.9)];scr=[(3,5,9,.6,4,1.5,.6)]
  if k in('red','green'):c=c*0+np.array((74,17,15) if k=='red' else (24,62,30),'f');r=r*0+.20;age*=0;dust*=.4;clean=0*U+.9;grime*=.4;g*=.2
  if k in A and k!='caution':
   fade=1-.3*sat((z['film']+.25*z['blot']-.45)*1.3) if k in('panel','left','rocker') else 1-.25*sat(z['hair']);al=a[...,3]*(1 if k in('label','badge') else .97)
   c=c*(1-al[...,None])+al[...,None]*a[...,:3];cw=c.copy()
   if k!='label':
    pc,_,_=plastic(s,300*i) if k!='rocker' else (c*0+np.array([52,52,54],'f'),0,0);wr=al*(1-fade)*(1 if np.ndim(fade) else 0);cw=c*(1-wr[...,None])+wr[...,None]*pc
  else:cw=c
  sl=(slice(y-e,y-e+h),slice(x-e,x-e+w))
  for t,v in zip(out['clean'],(c,r,g,hh,ao,mt)):t[sl]=v
  c2,r2,m2,h2,a2,g2=worn(s,cw,r,g,hh,ao,mt,z,age,dust,rub,haze,grime,P,scr,black,ink=ink,clean=clean)
  if k in('label','badge'):
   f_=clean/ .9;hr=sat(1.5*z['hair']+.5*z['fine'])*f_;r2=r2*(1-f_)+f_*np.clip(.25+.03*z['stain']+.13*z['film']+.22*hr,.16,.8);c2+=(hr*16)[...,None];c2-=(f_*(.35+.2*s.noise(25)))[...,None]*np.array([8,14,32],'f')
  for t,v in zip(out['worn'],(c2,r2,g2,h2,a2,m2)):t[sl]=v
 for kind,root,lv in(('clean',D/'Clean',1),('worn',D,4)):c,r,g,h,o,m=out[kind];write_set(root,'Detail',c,np.clip(r,.1,.95),m,h,o,2.4,levels=lv,slope=g)
 print('Painted Detail',flush=True)
def paper():
 """Copier paper: left half front, right half back, bottom strip the cut edges of the stack."""
 w,h=2048,1024;k=1024/222.;s=Sheet(w,h,k,960);U,V=s.U,s.V;W=222.;back=U>W;x=np.where(back,U-W,U);z=filth(s,400);fib=n(cv.GaussianBlur(s.g.standard_normal((h,w),dtype='f'),(0,0),1.1));c=np.zeros((h,w,3),'f')+np.array([236,235,229],'f')+(fib*1.3)[...,None];r=np.full((h,w),.78,'f')+.03*fib;hh=.5+.02*n(sc.grab('Plastic004','Height',w,h,2.))+.012*fib;hh=hh.astype('f');strip=V>W*.052*0+h/k*.945*0+ (h/k-12.4)
 # v runs up the sheet, so the picture's top row is the edge strip's place mirrored: strip sits at v .945 to 1
 strip=V<12.4;ln=n(cv.blur(np.random.default_rng(8).standard_normal((h,w)).astype('f'),(181,1)))
 # cut edges of about thirty sheets: thin dark gaps of uneven depth that run the whole length, a few sheets standing proud, and the brown that creeps in from the outside
 e_=np.random.default_rng(81);gap=np.zeros(h,'f')
 for y_ in np.cumsum(e_.uniform(1.35,2.3,60)):
  if y_<58:gap=np.maximum(gap,e_.uniform(.35,1)*np.exp(-((np.arange(h)-y_)/.55)**2).astype('f'))
 gap=gap[:,None]*sat(.75+.3*n(cv.GaussianBlur(e_.standard_normal((h,w),dtype='f'),(0,0),40,sigmaY=.8)));brown=sat(.62+.22*n(cv.GaussianBlur(e_.standard_normal((h,w),dtype='f'),(0,0),90,sigmaY=5)))
 c=np.where(strip[...,None],np.array([226,222,209],'f')+(ln*6)[...,None]-gap[...,None]*np.array([62,64,66],'f')-brown[...,None]*np.array([10,20,44],'f'),c);hh=np.where(strip,.5+.02*ln-.10*gap,hh)
 up=sat((60-V)/50)*~strip;sidee=np.minimum(x,W-2-x);side_=np.exp(-np.maximum(sidee,0)/7)*~strip;age=(.30*up+.35*side_+.08+.06*s.noise(60));dust=.35*up+.25*side_;bend=np.exp(-(((x-U*0-196)+(V-34))/1.1)**2)*((x>176)&(V<56)&~strip&~back);hh=(hh-.10*bend).astype('f')
 A=(c,r,np.zeros((h,w,2),'f'),hh,1-.1*side_,np.zeros((h,w),'f'));P=[(200,60,1.,.9),(188,76,1.,.7),(24,90,1.,.6),(W+30,60,1.,.7)];black=.6*s.strokes([(150,70,22,.2,.7,.6,2),(60,120,16,-.4,.6,.5,2)],55,.3);ink=[(.5*s.prints([(192,50,.8,1.)]),'k')]
 write_set(D/'Clean','Paper',A[0],A[1],A[5],A[3],A[4],1.6,levels=1)
 z['film']*=.55;z['speck']*=.6;c2,r2,m2,h2,a2,g2=worn(s,*A[:2],A[2],A[3],A[4],A[5],z,age*1.45+.14*sat(s.noise(38)),dust*.8,0*U,.35*s.bell(195,60,26,30),.25*side_,P,[],black,ink=ink,clean=0*U+.55);c2-=(bend*10)[...,None];r2=r2.mean()+1.45*(r2-r2.mean());write_set(D,'Paper',c2,np.clip(r2,.5,.95),m2,h2,a2,1.8,slope=g2);print('Painted Paper',flush=True)
def small():
 """Black plastic, dark inside, steel and contact metal: the tower's finished worn sets, 168 mm to the repeat."""
 import shutil
 for d in('game/textures','maps','Clean/maps'):
  src=D/'../../Dimension/R2'/d
  for f in src.glob('*'):
   if f.name.split('_')[0] in('Carbon','Ink','Brass'):(D/d).mkdir(parents=True,exist_ok=True);shutil.copy2(f,D/d/f.name)
 print('Copied small sets',flush=True)
if __name__=='__main__':
 for a in sys.argv[1:] or('case','detail','paper','small','nickel'):globals()[a]()
