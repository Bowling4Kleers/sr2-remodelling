"""Clean and worn surface sets for the mouse. Coordinates are millimetres on each part's own flat map; grain, stains, scratches and prints come from library scans."""
import sys,json,cv2 as cv,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from pbr import write_set
import scans as sc,form as q
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Brand'));import brand
cv.setNumThreads(4)
D=Path(__file__).resolve().parent;LIB=Path.home()/'Desktop/coding brah/PrisonNext/Library';sat=lambda a:np.clip(a,0,1);n=sc.norm
O=json.loads((D/'art/outlines.json').read_text());MK=np.load(D/'art/marks.npz')
SIZE={**{k:(a,b,m,c) for k,(a,b,m,c) in q.SIZE.items()},'Parts':(1024,1024,60.,(30,30)),'Metal':(1024,1024,60.,(30,30)),'Cord':(256,2048,13.823,(6.9115,55.29)),'Plug':(1024,1536,44.,(22,33)),'Ink':(512,512,30.,(15,15))}
GRAPHITE=np.array([64,65,68],'f');PUTTY=np.array([201,197,184],'f')
def setup(name):
 global w,h,mm,cx,cy,k,g,U,Z,LOOP,seed
 w,h,mm,(cx,cy)=SIZE[name];k=w/mm;seed=list(SIZE).index(name);g=np.random.default_rng(900+seed);LOOP=name=='Cord'
 Z,U=np.mgrid[:h,:w].astype('f');U=(U+.5)/k-mm/2+cx;Z=(h/2-Z-.5)/k+cy
def S(id,kind='Opacity',m=1.,i=0):
 """Library scan, 8.9 scan pixels to a millimetre as on the PC and monitor, m times finer."""
 s=8.9*m/k;ox,oy=517*i+331*seed,701*i+149*seed
 if not LOOP:return sc.grab(id,kind,w,h,s,ox=ox,oy=oy).astype('f')
 a,b=32,200;v=sc.grab(id,kind,w+a,h+b,s,ox=ox,oy=oy).astype('f').copy();e=(1,)*(v.ndim-2);x=np.linspace(0,1,a,dtype='f').reshape(1,-1,*e);y=np.linspace(0,1,b,dtype='f').reshape(-1,1,*e);v[:,:a]=v[:,:a]*x+v[:,w:]*(1-x);v[:b]=v[:b]*y+v[h:]*(1-y);return v[:h,:w]
def noise(a,b):
 if LOOP:
  v=g.standard_normal((b,a),dtype='f');v=np.pad(v,2,'wrap');v=cv.resize(v,(w*(a+4)//a,h*(b+4)//b),interpolation=cv.INTER_CUBIC);return v[2*h//b:2*h//b+h,2*w//a:2*w//a+w]
 return cv.resize(g.standard_normal((b,a),dtype='f'),(w,h),interpolation=cv.INTER_CUBIC)
blur=lambda a,s:cv.GaussianBlur(np.asarray(a,'f'),(0,0),max(.3,s*k))
def bell(a,b,sx,sz,r=0.):c,d=np.cos(r),np.sin(r);u=U-a;v=Z-b;return np.exp(-((c*u+d*v)/sx)**2-((c*v-d*u)/sz)**2)
def smear(a,b,rx,rz,r):u=(U-a)*np.cos(r)+(Z-b)*np.sin(r);v=(Z-b)*np.cos(r)-(U-a)*np.sin(r);return np.exp(-(u/rx)**2-(v/rz)**2)*(.7+.18*np.sin(v*4.4+.09*u)+.12*np.sin(v*11.+.7))
px=lambda x,y:((np.asarray(x)-cx+mm/2)*k,h/2-(np.asarray(y)-cy)*k)
def fill(poly):p=np.asarray(poly,float);m=np.zeros((h,w),np.uint8);cv.fillPoly(m,[np.int32(np.round(np.stack(px(p[:,0],p[:,1]),-1)*16))],255,cv.LINE_AA,4);return m.astype('f')/255
def away(m):return cv.distanceTransform(np.uint8(m>.5),cv.DIST_L2,5)/k       # mm inside a mask to its edge
def lines(rows,width):
 m=np.zeros((h,w),np.uint8)
 for r in rows:p=np.asarray(r,float);cv.polylines(m,[np.int32(np.round(np.stack(px(p[:,0],p[:,1]),-1)*16))],False,255,max(1,round(width*k)),cv.LINE_AA,4)
 return m.astype('f')/255
def text(rows,flip=False):
 """rows: x, y, string, cap height mm, font, anchor. Drawn four times larger, then reduced. flip for faces seen from below."""
 f=3;im=Image.new('L',(w*f,h*f),0);d=ImageDraw.Draw(im)
 for x,y,t,s,face,an in rows:
  a,b=px(x if not flip else x+2*(cx-x) if 0 else x,y);d.text((float(a)*f,float(b)*f),t,255,ImageFont.truetype(f'C:/Windows/Fonts/{face}.ttf',round(s*1.39*k*f)),anchor=an)
 m=np.asarray(im.resize((w,h),Image.LANCZOS)).astype('f')/255;return m[:,::-1] if flip else m
def stamp(key,x,y,high,m):
 """Photographed mark, centred at x, y as read from below."""
 a=cv.GaussianBlur(MK[key].astype('f'),(0,0),3);a=sat((a-.42)/.16);t=round(high*k);a=cv.resize(a,(round(a.shape[1]*t/a.shape[0]),t),interpolation=cv.INTER_AREA);i,j=[int(round(float(v))) for v in px(x,y)];i-=a.shape[1]//2;j-=t//2;m[j:j+t,i:i+a.shape[1]]=np.maximum(m[j:j+t,i:i+a.shape[1]],a)
def cuts(rows,sd,num=60,big=1.):
 r=np.random.default_rng(sd);out=np.zeros((h,w),'f')
 def one(x,z,l,a,v,wd=1):
  b=r.uniform(-.05,.05)*l;P=[np.array(px(x+t*l*np.cos(a)-np.sin(a)*b*np.sin(t*np.pi),z+t*l*np.sin(a)+np.cos(a)*b*np.sin(t*np.pi)))*16 for t in np.linspace(0,1,11)]
  for i in range(10):t=(i+1)/10;cv.line(out,tuple(int(c) for c in P[i]),tuple(int(c) for c in P[i+1]),float(v*min(1,5*t,5*(1.1-t))*r.uniform(.5,1.1)),wd,cv.LINE_4,4)
 for i in range(num):one(r.uniform(cx-mm/2,cx+mm/2),r.uniform(cy-h/k/2,cy+h/k/2),(.6+r.exponential(2.2))*big,r.uniform(0,6.28),r.uniform(.12,.5))
 for x,z,l,a,c,sp,v in rows:
  for j in range(c):o=r.normal()*sp;one(x+r.normal()*.14*l-o*np.sin(a),z+o*np.cos(a),l*r.uniform(.35,1.2),a+r.normal()*.07,v*r.uniform(.4,1),2 if j<2 else 1)
 return cv.GaussianBlur(out,(3,3),.55)
def prints(P):
 """Fingerprints: x, y, size, strength"""
 out=np.zeros((h,w),'f')
 for i,(a,b,z,v) in enumerate(P):
  loops=sat(1.8*sc.grab('Fingerprints009','Opacity',w,h,26/k,ox=137*i,oy=401*i)+1.1*sc.grab('Fingerprints006','Opacity',w,h,14/k,ox=733*i,oy=211*i));out=np.maximum(out,np.exp(-(np.hypot((U-a)/(6.6*z),(Z-b)/(8.6*z)))**4)*v*loops)
 return out
def scan():
 """Wear fields shared by every part."""
 W=dict(film=sat(S('SurfaceImperfections016',i=1)*1.5),speck=sat(S('SurfaceImperfections014',m=1.4,i=2)*1.5),lint=S('SurfaceImperfections013',m=1.2,i=3),blot=n(S('SurfaceImperfections008',m=1.7,i=4)),hair=np.maximum(S('Scratches003',m=1.3,i=5),.9*S('Scratches002',m=1.3,i=6)),fine=S('Scratches005',m=1.4,i=7)*.6,touch=S('Fingerprints002',m=2.,i=8),stain=n(S('Plastic018B','Color',m=2.2,i=9)),low=sat(.5-.5*n(S('Plastic004','Height',2.4))))
 globals().update(W)
def lay(c,a,col):a=np.asarray(a,'f')[...,None]*np.ones((h,w,1),'f');return c*(1-a)+a*np.asarray(col,'f')
def plastic(base,deg=12.,tone=1.):
 c=np.zeros((h,w,3),'f')+np.asarray(base,'f');c+=(n(S('Plastic013B','Color',2.))*1.3*tone+noise(4,5)*.9*tone)[...,None]
 return c,.46+.045*n(S('Plastic013B','Roughness',2.))+.02*n(S('Plastic004','Height',2.7)),sc.relief(S('Plastic004','Normal',2.7),deg)
def case(name):
 """Palm shell and buttons."""
 setup(name);scan();P=name=='Shell';m=fill(O['shell'][0]) if P else np.maximum(fill(O['left'][0]),fill(O['right'][0]));d=away(m)
 rim=np.hypot(U,Z)/(q.K*q.R(np.arctan2(Z,U)));low_edge=(1-rim)*q.K*q.R(np.arctan2(Z,U));cutd=np.where(low_edge<d+.9,9.,d) # distance to a seam, not to the lower edge
 c,r,sl=plastic(GRAPHITE if P else PUTTY,17 if P else 15,.55 if P else 1.);H=.5+.01*n(S('Plastic004','Height',2.7));ao=1-.45*np.exp(-d/.35);pr0=np.zeros((h,w),'f')
 if P:a_,b_=px(0,0.6);brand.onto(pr0,'lockup',float(a_),float(b_),6.6*k)
 X=q.F(np.stack([U,Z],-1),False);sunk=np.zeros((h,w),'f')
 if not P:sunk=-q.dish(X[...,0],X[...,1]);v=np.zeros_like(U);lip=np.clip(np.hypot(*np.gradient(sunk))*k/.55,0,1);slot=np.hypot(X[...,0],np.maximum(0,abs(X[...,1]-q.WY)-(q.SLOT[1]-q.SLOT[0])/2))/(q.SLOT[0]/2+.05);near=np.where(slot>.9,np.exp(-np.maximum(slot-1,0)*4.4/.7),1)
 ink=np.array([176,177,174],'f');cc=lay(c,pr0*.95,ink);write_set(D/'Clean',name,cc,r-.05*pr0,0*r,sat(H),ao,2.,levels=1,slope=sl*(1-.5*pr0[...,None]))
 seam=np.exp(-cutd/.55);seam2=np.exp(-cutd/1.9);foot=np.exp(-np.maximum(low_edge,0)/1.6);foot2=np.exp(-np.maximum(low_edge,0)/7.)
 if P:
  # The heel of the hand has polished the crown; grease collects round that patch and down the thumb side
  rub=sat(1.05*bell(3,-26,17,20,.2)+.45*bell(-2,-52,20,10)+.35*bell(28,-6,8,17,.1));haze=sat(.9*smear(-31,-4,9,20,.15)+.75*smear(30,-20,10,22,-.2)+.55*smear(2,-20,28,34,.3)+.4*bell(0,-58,30,8));ring=sat(np.exp(-((np.hypot((U-3)/17,(Z+26)/20)-1.35)/.33)**2)*(.35+.6*sat(.5+.4*blot)))
  T=[(-33,2,1.,.9),(-30,-13,.95,.75),(33,0,.95,.8),(34,-14,.9,.6),(-8,-46,1.1,.5),(12,-8,1.,.45)];sr=[(0,-60,24,.06,9,2.2,.9),(-24,-46,18,-.7,7,1.4,.8),(24,-44,15,.8,6,1.3,.7),(8,-30,16,.5,4,1.,.55),(-14,-12,9,1.1,4,.8,.6),(-36,-10,14,1.45,6,1.,.8),(38,-22,12,1.7,5,1.,.7),(17,3,8,.2,3,.6,.7)]
 else:
  rub=sat(1.1*bell(-17,49,7.5,11,.12)+.95*bell(17,50,7.5,10,-.12)+.25*bell(-26,30,8,12));haze=sat(.9*smear(-17,45,12,17,.1)+.75*smear(18,46,12,16,-.1)+.6*smear(-37,34,6,17,.05)+.5*smear(38,34,6,16,0));ring=sat((np.exp(-((np.hypot((U+17)/7.5,(Z-49)/11)-1.5)/.4)**2)+.85*np.exp(-((np.hypot((U-17)/7.5,(Z-50)/10)-1.5)/.4)**2))*(.35+.6*sat(.5+.4*blot)))
  T=[(-17,51,1.,1.),(-15,38,.95,.6),(18,52,1.,.9),(19,37,.9,.5),(-39,40,.8,.7),(40,38,.8,.6)];sr=[(-26,64,16,.35,6,1.2,.7),(25,63,15,-.4,6,1.2,.7),(-20,30,9,.5,4,.8,.5),(22,24,8,-.3,4,.7,.6),(-40,46,10,1.5,5,.8,.7),(41,44,10,1.55,5,.8,.7),(0,68,20,.03,6,1.2,.7)]
 oil=sat((1.1*rub+.9*haze+.08)*(.22+1.05*touch));fp=prints(T);rubbed=sat(rub*(.78+.35*sat(.5+.3*blot)))
 busy=blur(cuts(sr,71+seed,0),1.6);busy/=max(1e-3,busy.max());sc_=sat((.10+.9*busy)*(1.1*hair+.45*fine)+.8*cuts(sr,71+seed,90,.8))
 dust=sat(.10*film+.42*sat(lint-.26)+.28*seam2*(.4+.8*film)+.22*foot2*film+.2*(1-rubbed)*film*speck)
 gunk=sat((1.05*seam+.55*foot+(0 if P else .85*near+.16*lip*(slot>1)))*(.3+.7*film+.45*speck+.12*blot))
 if P:
  c+=(stain*1.7+blot*1.2)[...,None]*np.array([1,.97,.9],'f');c=lay(c,.30*sat(.35+.35*film+.2*blot)*(1-.7*rubbed),[96,92,84]);c=lay(c,sat(ring*.55+.42*haze*(.35+touch)),[86,77,64]);c=lay(c,.55*dust,[137,130,117]);c=lay(c,.42*rubbed,[45,45,47]);c=lay(c,.75*gunk,[104,93,75])
  thin=sat((.25+.9*film+.7*speck+.3*blot+.5*sc_-.62)*1.7)*pr0;c=lay(c,pr0*.80,[158,156,147]);c=lay(c,thin*.8,[78,76,73]);c+=(sc_*44)[...,None]-(np.roll(sc_,1,0)*12)[...,None];worn=np.exp(-d/.32)*sat(.3+.7*film+.4*blot);c=lay(c,.5*worn,[108,107,103])
 else:
  age=sat(.40+.13*noise(5,5)+.10*blot+.22*bell(28,40,20,30));c+=(stain*1.7+blot)[...,None]*np.array([.92,1,1.1],'f');c-=age[...,None]*np.array([10,18,36],'f');c-=(.25*film+.12)[...,None]*np.array([13,15,18],'f')
  c=lay(c,sat(.34*ring+.32*haze*(.3+touch)),[136,122,99]);c=lay(c,.30*rubbed,[178,165,136]);c=lay(c,.5*dust,[146,138,122]);c=lay(c,.72*gunk,[72,62,48]);c=lay(c,.30*sat((film*.8+speck*.6+.06*blot-.42)*1.4)*low,[92,80,62]);c+=(sc_*17)[...,None]-(np.roll(sc_,1,0)*12)[...,None]
  bk=sat(cuts([(30,58,7,.3,5,.5,1.),(-33,56,6,-.5,5,.5,1.),(-6,66,5,.1,4,.4,.9)],5,0)*1.4)*(.4+.6*(1-low));c=lay(c,.75*bk,[52,49,46])
 deep=sat((away(1-m)-.15)/.6)*(rim<1.);c*=(1-.72*deep)[...,None]
 r2=r+.05*stain+.035*blot+.24*dust-.19*rubbed-.15*oil-.13*fp+.16*sc_+.14*gunk;c-=(fp*(5 if P else 9)+oil*(3 if P else 7))[...,None]
 H2=H-.10*sc_+.03*dust+.02*gunk;write_set(D,name,c,np.clip(r2,.17,.93),0*r,sat(H2),sat(ao-.2*gunk-.1*dust),2.,slope=sl*(1-.62*rubbed-.3*sat(gunk+.6*dust)-.45*pr0)[...,None])
def legends():
 """Moulded lettering and marks of the sunken panel, laid out as on the photographed M-S69, read from below."""
 A=[(-7.4,32.7,'M/N: S-M69',1.05,'arial','lm'),(-7.4,31.,'PAT. PENDING',1.05,'arial','lm'),(-7.4,29.3,'Rating: 5V',1.05,'arial','lm'),(1.55,29.3,'25mA',1.05,'arial','lm')]
 # class notice in its box, small approval box and radio box, set out as on mouse-ms69-dell-under
 A+=[(10.7,31.75,'FCC PART 15',.74,'arial','mm'),(10.7,30.45,'CLASS B',.74,'arial','mm'),(10.7,29.15,'MADE IN CHINA',.74,'arial','mm'),(14.8,17.35,'M-S69',.8,'arial','lm'),(14.8,15.75,'2001.4.12',.8,'arial','lm'),(17.1,11.9,'N231',.85,'arial','lm')]
 m=text(A);lo=np.zeros_like(m);x_,y_=px(-15.2,31.);brand.onto(lo,'lockup',float(x_),float(y_),2.5*k);m=np.maximum(m,sat(lo))
 for key,x,y,t in(('gs',-16.4,25.6,3.5),('vci',-16.4,21.7,2.),('ce',-16.4,17.6,3.3),('pct',18.3,30.6,2.9),('nom',15.6,25.6,3.1),('ul',15.6,21.4,2.9),('mic',12.3,16.5,2.75),('tick',15.7,11.9,2.)):stamp(key,x,y,t,m)
 box=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]
 l=lines([box(5.9,28.2,15.5,32.7),box(-9.3,18.0,9.3,27.6),box(9.9,14.2,21.,18.8),box(14.1,10.6,20.8,13.2),[(-.35,29.55),(1.25,29.55)],[(-.35,29.05),(.05,29.05)],[(.25,29.05),(.65,29.05)],[(.85,29.05),(1.25,29.05)]],.13);return np.maximum(m,l)[:,::-1]
def arrows():
 rows=[]
 for s in(0,np.pi):
  c0,rr=q.RING[1],12.9;at=lambda t,r:(r*np.cos(t+s),c0+r*np.sin(t+s));a=np.radians(np.linspace(20,-8,16));p=[at(t,rr-1.) for t in a]+[at(a[-1],rr-2.3),at(np.radians(-23),rr),at(a[-1],rr+2.3)]+[at(t,rr+1.) for t in a[::-1]];rows.append(p+[p[0]])
 return lines(rows,.2)
STICKER=(0,22.8,16.6,7.6,.7)
def tray():
 name='Tray';setup(name);scan();c,r,sl=plastic(GRAPHITE-2,17,.55);H=.5+.01*n(S('Plastic004','Height',2.7));f=np.arctan2(Z,U);R=np.hypot(U,Z);fl=q.R(f)-q.inset(f);wall=(R-fl)/(np.hypot(q.inset(f),q.ZP-q.ZF)*1.12);floor=sat((-wall*fl/8+.02)*20) if 0 else (wall<0).astype('f');wt=sat(wall)
 panel=fill(O['panel_in']);pd=away(panel);pe=away(1-panel);lg=legends();ar=arrows();x,y,sw,sh,sr=STICKER;e=np.hypot(np.maximum(abs(U+x)-sw/2+sr,0),np.maximum(abs(Z-y)-sh/2+sr,0))-sr;st=sat(-e*k+.5);lg=lg*(1-st)
 stick=text([(x-sw/2+1.2,y+2.25,'SP/N: 4917-M69',1.22,'arialbd','lm'),(x-sw/2+1.2,y,'P/N: 851741-0000',1.22,'arialbd','lm'),(x-sw/2+1.2,y-2.25,'S/N: SRA31507646',1.22,'arialbd','lm')])[:,::-1]*st
 emb=blur(np.maximum(lg,ar),.022);ink_=0
 rx,ry,rr=q.RING;ro=np.hypot(U-rx,Z-ry);groove=np.exp(-((ro-rr-.35)/.5)**2);mouth=sat((8.9-ro)/1.2);feet=np.minimum.reduce([np.hypot(U-a,Z-b)-d_ for a,b,d_ in q.FEET]);ft=np.exp(-np.maximum(feet,0)/.7);sx,sy,s_=q.SCREW;hole=np.exp(-np.maximum(np.hypot(U-sx,Z-sy)-s_,0)/.6)
 th=np.degrees(abs(np.arctan2(U-rx,abs(Z-ry))));sect_=((ro<16.7)&(ro>9.6)&(th<41)).astype('f') # finger grips: fine ribs along the mouse, 1 mm apart, and a plain raised strip down both sides
 ed_=ro*np.sin(np.radians(np.maximum(41-th,0)));strip=sat((ed_-.12)*k*.6)*sat((1.0-ed_)*k*.6)*sect_;u_=((U-rx)+.25)%1.;rib=sat((.25-abs(u_-.5))*k*.55+.5)*sat((ed_-1.12)*k*.6)*sect_*sat((16.55-ro)*k*.5)*sat((ro-9.75)*k*.5);ribs=sat(sect_-strip-rib)
 sl=sl*(1-.88*panel-.95*sat(sect_-strip))[...,None];r=r-.10*panel;c=lay(c,.18*panel,[50,51,54]);c=lay(c,.5*sat(sect_-strip),[46,47,50]);H=H*(1-.7*sat(panel+sect_))+.15*sat(panel+sect_)+.62*emb+.62*rib+.62*strip
 ao=1-.45*np.exp(-pe/.4)*(1-panel)-.35*np.exp(-pd/.5)*panel-.4*groove-.3*ft-.35*hole-.45*mouth-.42*ribs
 def put(col,rough,hgt,sl_,tone,ink,shade):
  cs=lay(col,st,tone);cs=lay(cs,stick*ink,[30,30,33]);rs=rough*(1-st)+st*(.20+shade);return cs,rs,hgt*(1-st)+st*.5,sl_*(1-.94*st)[...,None]
 cc,rc,hc,sc0=put(c,r,H,sl,[234,233,227],1.,.012*n(S('Plastic013B','Roughness',2.)));write_set(D/'Clean',name,cc,rc,0*r,sat(hc),sat(ao),2.4,levels=1,slope=sc0)
 # --- wear: the whole underside slides on a gritty pad, the walls are gripped by thumb and little finger
 grip=sat(1.*bell(-33,4,9,20)+.9*bell(33,6,9,20)+.45*bell(0,-46,24,8))*wt;edge=np.exp(-(wall/.10)**2);oil=sat(grip*(.3+touch))
 sr=[(-20,12,26,1.5,14,3.,.8),(20,4,26,1.62,14,3.,.8),(0,-24,22,.1,12,3.,.8),(0,39,28,.04,12,1.8,.9),(-14,-34,16,.6,8,1.6,.8),(14,-34,16,-.5,8,1.6,.8),(0,20,30,.25,6,5.,.6),(4,-12,14,.9,5,2.,.5)]
 b=blur(cuts(sr,41,0),1.8);b/=max(1e-3,b.max());scr=sat((.14+.9*b)*(1.15*hair+.5*fine)+.75*cuts(sr,41,150,1.1))*(1-.55*panel)
 dust=sat(.14*film+.5*sat(lint-.24)+.35*panel*(.35+.8*film)*(.5+.7*np.exp(-pd/2.4))+.12*ribs*film+.35*np.exp(-pe/2.)*film*(1-panel));gunk=sat((.95*groove+1.1*ft+.9*hole+.9*mouth+.55*np.exp(-pd/.35)*panel+.6*np.exp(-pe/.5)*(1-panel)+.32*ribs*(.4+.6*low)+.35*sat((wall-.9)/.1)+.75*sat(blur(emb,.22)*2-emb)*panel)*(.25+.7*film+.45*speck+.12*blot))
 dust=dust*(1-.55*sect_-.45*panel*(1-np.exp(-pd/1.2)));
 c+=((stain*1.7+blot*1.2)*(1-.6*sat(panel+sect_)))[...,None]*np.array([1,.97,.9],'f');c=lay(c,.30*(1-.55*sat(panel+sect_))*sat(.35+.35*film+.2*blot),[93,89,81]);c=lay(c,.5*dust,[134,127,113]);c=lay(c,.40*grip*(.3+touch),[84,74,60]);c=lay(c,.72*gunk,[112,99,78]);c=lay(c,.55*edge*sat(.25+.8*film+.3*blot),[116,114,108]);c=lay(c,.38*rib*sat(.2+.9*film+.3*blot),[112,109,103]);c+=(scr*46)[...,None]-(np.roll(scr,1,0)*12)[...,None];c+=(emb*(30+18*film))[...,None]
 r2=r+.05*stain+.035*blot+.22*dust-.16*oil-.12*edge*.6+.16*scr+.14*gunk
 rubink=sat((.9*film+.7*speck+.35*blot+.8*scr-.55)*1.6);dirtst=sat(np.exp(np.minimum(e,0)/.55)*(.35+.9*film)+.30*film+.22*speck+.5*sat(scr-.25));lift=st*sat((1-np.hypot(U-(-x+sw/2-.2)*1,Z-(y-sh/2+.2))/2.6)*2.5)
 cw,rw,hw,sw_=put(c,r2,H-.10*scr+.03*dust+.02*gunk,sl*(1-.4*sat(gunk+.6*dust)-.4*edge)[...,None],[219,214,199],sat(1-.62*rubink),.16*film+.14*scr+.05*touch);cw=lay(cw,st*dirtst*.55,[132,116,88]);cw=lay(cw,.55*lift*sat(.35+.8*speck+.4*film),[168,164,154]);rw=rw+.28*lift;halo=np.exp(-np.maximum(e,0)/.35)*(1-st)*sat(.3+.9*film);cw=lay(cw,.55*halo,[116,103,80])
 write_set(D,name,cw,np.clip(rw,.14,.93),0*r,sat(hw+.03*lift*speck),sat(ao-.18*gunk-.08*dust),2.4,slope=sw_)
def parts():
 name='Parts';setup(name);scan();c,r,sl=plastic([66,68,72],15,.6);H=.5+.012*n(S('Plastic004','Height',2.7));ao=np.ones((h,w),'f');wheel=((U>29)&(U<42)&(Z<42)&(Z>.5)).astype('f');rb=np.hypot(U-14,Z-14);ball=(rb<12.8).astype('f');fd=np.minimum.reduce([np.hypot(U-8-13*i,Z-48) for i in range(4)]);foot=(fd<5.4).astype('f');col=((U>42.4)&(Z<28.5)).astype('f');hr=np.hypot(U-52,Z-36.3)/.7;hub=((hr<9.4)&(U>44.5)).astype('f')
 c=lay(c,wheel,[43,43,45]);c=lay(c,ball,[122,123,117]);c=lay(c,foot,[150,159,157]);c=lay(c,hub,[37,38,41]);H=H+.10*hub*np.exp(-((hr-7.6)/.18)**2);c+=(n(S('Plastic013B','Color',2.))*1.*(wheel+ball+foot))[...,None];r=r+.16*wheel+.10*ball-.16*foot;sl=sl*(1+.25*ball-.55*foot-.5*col-.35*hub)[...,None];r=r+.06*hub
 write_set(D/'Clean',name,c,r,0*r,sat(H),ao,2.,levels=1,slope=sl)
 # wheel: tread polished grey by the fingertip in the middle, skin and lint packed at both edges
 t=U-35.6+ .2;mid=np.exp(-(t/2.2)**4)*wheel;side=wheel*sat((abs(t)-2.6)/1.4);pitch=2*np.pi*q.WR/28;ph=((Z-1.5)%pitch)/pitch;val=np.exp(-((ph-.78)/.16)**2)*wheel
 c=lay(c,.40*mid*(1-val)*sat(.5+.5*film+.2*blot),[84,82,78]);c=lay(c,sat(.75*side*(.3+.8*film)+.62*val*(.45+.7*film)),[116,103,83]);r=r-.20*mid*(1-val)+.10*side
 # ball: picks up everything: dark tracks, lint, pale bald spots
 hairs=sat(sum(np.exp(-((((U-14)*np.cos(a)+(Z-14)*np.sin(a)-o)+.7*np.sin(((Z-14)*np.cos(a)-(U-14)*np.sin(a))*.5+o))/wd)**2)*v for a,o,wd,v in((.4,1.5,.7,.6),(1.5,-3.,.5,.5),(2.4,3.6,.6,.5),(.9,-5.5,.45,.45),(2.9,.5,.4,.4))));c=lay(c,ball*sat(.30*blur(hairs,.5)*(.2+.9*film)+.42*film*(.4+.6*speck)+.16),[72,66,57]);c=lay(c,ball*.4*sat(lint-.2),[170,163,150]);r=r-.10*ball*blur(hairs,.5)+.14*ball*film
 # glides: milky plastic scratched to a haze, black dirt packed round the rim
 sr=[(8+13*i,48,6,a,9,1.6,.9) for i,a in enumerate((1.4,.2,1.8,.7))]+[(8+13*i,48,5,a,6,1.6,.7) for i,a in enumerate((.3,1.5,.6,2.2))];s_=cuts(sr,13,40)*1.;scr=sat(s_+.6*hair*foot);c=lay(c,foot*sat(.24+.35*film),[142,140,124]);c=lay(c,.75*foot*sat((fd-3.05)/.7)*sat(.45+.6*film+.2*speck),[62,55,44]);c+=(foot*scr*34)[...,None];r=r+foot*(.26*scr+.12*film)
 c=lay(c,col*sat(.12*film+.05+.4*np.exp(-abs(Z-6.9)/.5)*(.4+.6*film)),[98,91,78]);c=lay(c,hub*sat(.12+.3*film+.45*np.exp(-np.maximum(9.1-hr,0)/.9)*(.4+.6*speck)),[96,88,74]);oth=(1-foot)*(1-.6*col);dust=sat(.16*film+.45*sat(lint-.25))*oth;c=lay(c,.4*dust,[140,132,118]);c+=(scr*oth*20)[...,None];c+=(stain*1.5+blot)[...,None]
 write_set(D,name,c,np.clip(r+.05*stain+.035*blot+.18*dust+.12*scr*oth,.17,.93),0*r,sat(H-.12*scr),ao-.1*dust,2.,slope=sl*(1-.5*mid-.35*side)[...,None])
def metal():
 name='Metal';setup(name);LOOPB=0;scan();br=((U>33)&(U<41)&(Z<20)).astype('f');scw=(np.hypot(U-54,Z-54)<6).astype('f');a=n(S('Metal041A','Color',1.6));b_=n(S('Metal048C','Color',1.6));c=np.zeros((h,w,3),'f')+np.array([196,192,183],'f');c+=(a*4)[...,None];c=lay(c,br,[201,164,92]);c+=(b_*4*br)[...,None];c=lay(c,scw,[178,178,176]);r=.27+.05*n(S('Metal041A','Roughness',1.6));mt=np.ones((h,w),'f');H=.5+.02*n(S('Metal041A','Roughness',1.6));sl=sc.relief(S('Metal041A','Normal',1.6),5)
 write_set(D/'Clean',name,c,r,mt,sat(H),mt,2.,levels=1,slope=sl)
 # shell rubbed bright in stripes along the insertion direction, tarnish and brown specks behind
 stripes=n(cv.blur(g.standard_normal((h,w),dtype='f'),(1,121)));shell=(Z<16)&(U<32);rubs=sat(.35+.3*stripes)*shell;tar=sat(.42+.35*film+.24*blot);rust=sat((film*.7+speck*.8+.12*blot-1.02)*2.6);d_=sat(.25*film+.45*sat(lint-.25)+.45*scw*film)
 c=lay(c,.55*tar,[128,117,97]);c=lay(c,.7*rust*(1-br),[96,62,38]);c=lay(c,.55*br*sat(.3+.5*film+.2*blot),[122,92,52]);c=lay(c,.5*d_,[122,114,100]);scr=sat(hair+.5*fine+.6*cuts([(12,9,6,1.55,24,8,.8),(54,54,4,.3,14,2,.9)],3,30));c+=(scr*26+rubs*12)[...,None]
 write_set(D,name,c,np.clip(r+.14*tar+.045*stain+.05*blot+.3*rust+.2*d_-.10*rubs+.12*scr,.14,.93),sat(1-.75*rust-.5*d_),sat(H-.1*scr+.05*rust),mt-.15*rust,2.,slope=sl)
def cord():
 name='Cord';setup(name);scan();c,r,sl=plastic([74,77,84],6,.6);r=r-.10;lay3=np.sin(2*np.pi*(3*U/mm+Z*4/(h/k)));H=.5+.010*n(S('Plastic004','Height',2.7))+.012*lay3;ao=np.ones((h,w),'f');write_set(D/'Clean',name,c,r,0*r,sat(H),ao,2.,levels=1,slope=sl)
 band=sat(.5+.45*noise(3,9));dust=sat(.20*film+.35*band*film+.5*sat(lint-.24));gr=sat(band*(.35+.5*touch)+.2*film);scr=sat(1.1*hair*(.35+.7*sat(.5+.5*noise(3,8)))+.4*fine)
 c+=(stain*1.6+blot*1.4)[...,None];c=lay(c,.45*sat(.35+.5*film+.2*blot),[101,98,90]);c=lay(c,.6*gr,[86,75,59]);c=lay(c,.7*dust,[142,133,117]);c+=(scr*40)[...,None]
 write_set(D,name,c,np.clip(r+.05*stain+.04*blot+.24*dust-.08*gr+.15*scr,.16,.93),0*r,sat(H-.05*scr+.02*dust),sat(ao-.1*dust),2.,slope=sl*(1-.3*sat(dust+gr))[...,None])
def plug():
 name='Plug';setup(name);scan();c,r,sl=plastic([40,172,136],10,1.2);r=r-.06;H=.5+.01*n(S('Plastic004','Height',2.7));face=((Z>50)&(U<18)).astype('f')
 # raised mouse sign in the finger recess, from the shared symbol library
 m=np.zeros((h,w),'f');im=Image.open(LIB/'symbols/mouse.png').convert('RGBA');im=np.asarray(Image.alpha_composite(Image.new('RGBA',im.size,'white'),im).convert('L')).astype('f')/255;im=im/im.max();ys,xs=np.nonzero(im>.5);im=im[ys.min():ys.max()+1,xs.min():xs.max()+1]
 for u0 in(10.9,32.3):
  t=round(6.6*k);a=cv.resize(cv.dilate(im,np.ones((7,7))),(round(im.shape[1]*t/im.shape[0]),t),interpolation=cv.INTER_AREA);x_,y_=[int(round(float(v))) for v in px(u0,15.2)];x_-=a.shape[1]//2;y_-=t//2;m[y_:y_+t,x_:x_+a.shape[1]]=np.maximum(m[y_:y_+t,x_:x_+a.shape[1]],a)
 nk=np.zeros((h,w),'f')
 for u0 in(10.9,32.3):
  for v0 in(25.2,26.7,28.2):nk=np.maximum(nk,np.exp(-((Z-v0-.05*(U-u0)**2)/.2)**2)*sat((2.6-abs(U-u0))/.5))
 emb=blur(m,.05);d1=np.minimum(np.hypot((U-11.4)/4.6,(Z-15)/8.4),np.hypot((U-32.4)/4.6,(Z-15)/8.4));rec=np.exp(-((d1-1)/.07)**2);ribs=sat((Z-34.4)/.5)*(1-face)*(Z<47)
 H=H+.34*emb-.34*nk;ao=1-.25*rec-.25*ribs-.3*nk;write_set(D/'Clean',name,c,r,0*r,sat(H),ao,2.4,levels=1,slope=sl)
 grip=sat(1.05*np.exp(-(d1*.8)**4)+.5*bell(22,22,14,9));T=[(11,16,.8,.9),(32,14,.8,.9),(22,24,.8,.6)];oil=sat(grip*(.3+touch));fp=prints(T);sr=[(22,6,16,.05,8,2,.8),(8,26,12,1.4,6,1.5,.7),(34,24,12,1.5,6,1.5,.7),(22,30,12,.1,6,2,.6),(8,58,8,.4,8,2.,.8)];scr=sat(.5*hair+.35*fine+.8*cuts(sr,21,60))
 gunk=sat((.6*nk+.75*rec+.95*ribs*(.35+.65*low)+.9*np.exp(-np.maximum(Z-.4,0)/1.)*(1-face)+.5*sat(blur(emb,.35)*2-emb)+.5*face)*(.3+.7*film+.45*speck));dust=sat(.16*film+.45*sat(lint-.25)+.2*ribs*film)
 c+=(stain*2.+blot*1.6)[...,None];c=lay(c,.34*sat(.55+.25*blot+.3*film),[96,150,124]);c=lay(c,.42*oil,[42,112,86]);c=lay(c,.5*dust,[142,140,122]);c=lay(c,.72*gunk,[56,64,49]);c+=(scr*30)[...,None]*np.array([1,.9,.95],'f');c+=(emb*8)[...,None]
 bk=sat(cuts([(28,8,6,.1,6,.5,1.),(12,29,6,.5,5,.5,1.)],9,0)*1.3);c=lay(c,.7*bk,[44,46,44])
 write_set(D,name,c,np.clip(r+.05*stain+.035*blot+.22*dust-.15*oil-.12*fp+.15*scr+.14*gunk,.17,.93),0*r,sat(H-.1*scr+.02*gunk),sat(ao-.15*gunk),2.4,slope=sl*(1-.5*grip)[...,None])
def ink():
 "Dark mould black of the insides, dust settled in it."
 name='Ink';setup(name);scan();c,r,sl=plastic([20,20,21],6,.8);H=.5+.012*n(S('Plastic004','Height',2.7));ao=np.full((h,w),.6,'f');write_set(D/'Clean',name,c,r,0*r,sat(H),ao,2.,levels=1,slope=sl)
 dust=sat(.35*film+.5*sat(lint-.2)+.2*blot);c+=(stain*1.4+blot*1.2)[...,None];c=lay(c,.34*dust,[92,86,76]);write_set(D,name,c,np.clip(r+.22*dust+.06*stain+.05*blot,.2,.95),0*r,sat(H+.02*dust),ao,2.,slope=sl)
JOB=dict(Shell=lambda:case('Shell'),Keys=lambda:case('Keys'),Tray=tray,Parts=parts,Metal=metal,Cord=cord,Plug=plug,Ink=ink)
if __name__=='__main__':
 for a in sys.argv[1:] or JOB:JOB[a]();print('Painted',a,flush=True)
