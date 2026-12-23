"""Clean and worn surface sets for the monitor. Coordinates are real millimetres from form.py; every surface starts from library scans."""
import sys,json,cv2 as cv,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from pbr import write_set
import scans as sc,form as q
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Brand'));import brand
cv.setNumThreads(4)
D=Path(__file__).resolve().parent;BASE=np.array([207,198,174],'f');sat=lambda a:np.clip(a,0,1);n=sc.norm
SIZE={'Bezel':(4096,4096,440),'Cowl':(4096,2048,880),'Stand':(2048,2048,250),'Screen':(2048,1536,325)}
def setup(name):
 global w,h,mm,s,g,U,Z,k
 w,h,mm=SIZE[name];k=w/mm;s=6.1/(k/q.S);g=np.random.default_rng(700+list(SIZE).index(name))
 Z,U=np.mgrid[:h,:w].astype('f');U=(U+.5)/k-mm/2;Z=(h/2-Z-.5)/k
def S(id,kind='Opacity',m=1.,**o):return sc.grab(id,kind,w,h,s*m,**o)
def noise(a,b=None):return cv.resize(g.standard_normal((b or a,a),dtype='f'),(w,h),interpolation=cv.INTER_CUBIC)
def bell(a,b,sx,sz,r=0.):
 c,d=np.cos(r),np.sin(r);u=U-a;v=Z-b;return np.exp(-((c*u+d*v)/sx)**2-((c*v-d*u)/sz)**2)
def frame(a,b,sx,sz,t):return np.exp(-abs(np.maximum(abs(U-a)-sx/2,abs(Z-b)-sz/2))/t)
def smear(a,b,rx,rz,r):
 u=(U-a)*np.cos(r)+(Z-b)*np.sin(r);v=(Z-b)*np.cos(r)-(U-a)*np.sin(r)+.005*u*u if 0 else (Z-b)*np.cos(r)-(U-a)*np.sin(r);return np.exp(-(u/rx)**2-(v/rz)**2)*(.68+.16*np.sin(v*2.4+.03*u)+.12*np.sin(v*6.1+.7))
def blank():return Image.new('L',(w,h),0)
def xy(a,b):return ((a+mm/2)*k,h/2-b*k)
def text(im,a,b,t,size,face='arialbi',an='mm'):ImageDraw.Draw(im).text(xy(a,b),t,255,ImageFont.truetype(f'C:/Windows/Fonts/{face}.ttf',round(size*k)),anchor=an)
def draw(lines,width):
 im=np.zeros((h,w),np.uint8)
 for l in lines:cv.polylines(im,[np.int32(np.round(np.array([xy(*p) for p in l])*16))],False,255,max(1,round(width*k)),cv.LINE_AA,4)
 return im.astype('f')/255
def strokes(rows,seed):
 """Rubber or dirt drags: (x,z,length,angle,width,strength,count)"""
 r=np.random.default_rng(seed);out=np.zeros((h,w),'f')
 for x,z,l,a,wide,amount,count in rows:
  for i in range(count):
   o=r.normal(0,wide*1.6)*(i>0);x0=x+r.normal(0,.15*l)*(i>0)-np.sin(a)*o;z0=z+np.cos(a)*o;L=l*r.uniform(.45,1.1);b=r.uniform(-.07,.07)*L;one=np.zeros((h,w),np.uint8);last=None
   for t in np.linspace(0,1,22):
    p=(x0+(t-.5)*L*np.cos(a)-np.sin(a)*b*np.sin(np.pi*t),z0+(t-.5)*L*np.sin(a)+np.cos(a)*b*np.sin(np.pi*t));p=tuple(round(c*16) for c in xy(*p))
    if last:cv.line(one,last,p,int(255*np.sin(np.pi*min(1,t*1.15))**.6),max(1,round(wide*k*r.uniform(.5,1.1))),cv.LINE_AA,4)
    last=p
   out=np.maximum(out,cv.GaussianBlur(one,(0,0),max(.4,.2*k)).astype('f')/255*amount*r.uniform(.5,1))
 return out
def cuts(rows,seed,num=60,box=(1,1)):
 """Fine tapered scratches. rows: (x,z,length,angle,count,spread,strength)"""
 r=np.random.default_rng(seed);out=np.zeros((h,w),'f')
 def one(x,z,l,a,v,wd=1):
  b=r.uniform(-.03,.03)*l;old=xy(x,z);old=tuple(round(c*16) for c in old)
  for t in np.linspace(.1,1,10):
   e=xy(x+t*l*np.cos(a)-np.sin(a)*b*np.sin(t*np.pi),z+t*l*np.sin(a)+np.cos(a)*b*np.sin(t*np.pi));e=tuple(round(c*16) for c in e);cv.line(out,old,e,float(v*min(1,5*t,5*(1.1-t))*r.uniform(.5,1.1)),wd,shift=4);old=e
 for i in range(num):one(r.uniform(-mm/2,mm/2),r.uniform(-h/k/2,h/k/2),1+r.exponential(3),r.uniform(0,6.28),r.uniform(.1,.43))
 for x,z,l,a,c,sp,v in rows:
  for j in range(c):o=r.normal()*sp;one(x+r.normal()*.14*l-o*np.sin(a),z+o*np.cos(a),l*r.uniform(.35,1.2),a+r.normal()*.05,v*r.uniform(.35,1),2 if not j else 1)
 return cv.GaussianBlur(out,(3,3),.535)
def grooves(cx,y0,y1,holes,out,to=lambda y:y,g=None):
 """One vent column: ribs beside a shallow channel, dark openings where it is pierced."""
 g=g or q.GW;a=round((cx-g+mm/2)*k);b=round((cx+g+mm/2)*k);r=lambda z:round(h/2-z*k)
 out[0][r(y1):r(y0),a:b]=1
 for y in holes:out[1][r(to(y+q.HOLE)):r(to(y-q.HOLE)),a:b]=1
def lean(H):
 """Relief in real millimetres to the slope a normal map holds."""
 a,b=np.gradient(H);return np.dstack([-b*k,a*k])
def base(tone=1.):
 c=np.zeros((h,w,3),'f')+BASE;c+=(n(S('Plastic013B','Color'))*1.5*tone)[...,None]+(noise(5,9)*1.1)[...,None]*np.array([.7,1,1.7],'f')
 r=.47+.05*n(S('Plastic013B','Roughness'))+.022*n(S('Plastic004','Height',1.6));return c,r,sc.relief(S('Plastic004','Normal',2.0),13)
def art(name):
 """Layout masks shared by clean and worn passes."""
 A={'groove':np.zeros((h,w),'f'),'hole':np.zeros((h,w),'f'),'print':np.zeros((h,w),'f'),'paper':np.zeros((h,w),'f'),'edge':np.zeros((h,w),'f'),'gap':np.zeros((h,w),'f'),'mark':np.zeros((h,w),'f')};G=(A['groove'],A['hole'])
 if name=='Bezel':
  t0=90-q.ZC # rear t = Z + t0
  for c in [c for c in q.GROOVES if abs(c)<112]:
   if abs(c)>51:grooves(c,q.RT[0]-t0,q.RT[1]-t0,[t-t0 for t in q.ROWST],G)
   else:grooves(c,q.RT[0]-t0,q.LABEL[2]-4.4-t0,[],G,g=q.GN)
  A['print'][:]=0;brand.onto(A['print'],'wordmark',*xy(0,-141.5),6.2*k);brand.onto(A['print'],'lockup',*xy(0,152-t0),12.*k)
  a=np.asarray(Image.open(D/'art/label_ink.png').resize((round(98*k),round(76*k)),Image.LANCZOS)).astype('f')/255
  x0=round((-49+mm/2)*k);y0=round(h/2-(q.LABEL[3]-t0)*k);A['ink']=np.zeros((h,w),'f');A['ink'][y0:y0+a.shape[0],x0:x0+a.shape[1]]=a
  A['paper']=((abs(U)<49)&(abs(Z-(86-t0))<38)).astype('f')
  # Serial strip with rounded corners and widely spaced printer type (photo crt-m780-16); batch sticker of the base (photo crt-m780-19)
  rr=lambda a,b,w_,h_,r:np.hypot(np.maximum(abs(U-a)-w_+r,0),np.maximum(abs(Z-b)-h_+r,0))-r+np.minimum(np.maximum(abs(U-a)-w_+r,abs(Z-b)-h_+r),0)
  sx,sz=q.STICK;A['tagd']=np.minimum(rr(-150,205,29.5,4.75,1.5),rr(sx,sz,15.5,6.,.15));A['tag']=sat(.5-A['tagd']*k).astype('f');im=blank()
  for i,a in enumerate('4917SR06XK'):text(im,-173.6+i*3.86,205,a,4.7,'lucon')
  for i,a in enumerate('83'):text(im,-130.6+i*3.86,205,a,4.7,'lucon')
  for i,a in enumerate(('ABS+PC','NH1000TG','C7536')):text(im,sx-14.4,sz+3.7-i*3.7,a,2.9,'arialbd','lm')
  for a,b,c_,d_,e_ in ((6.6,3.6,'제조일',3.1,'malgun'),(7.6,0,'99. 6.29',3.,'segoesc'),(8.6,-3.7,'C3512',2.7,'arialbd')):text(im,sx+a,sz+b,c_,d_,e_) # date of make in pen, then the printed number
  A['ink']=np.maximum(A['ink'],np.asarray(im).astype('f')/255)
  # Moulded number boxes of the underside: a raised frame and two raised lines. Numbers are the readable ones on the rating label
  im=blank()
  for x,z in q.CAST:
   ImageDraw.Draw(im).rectangle([*xy(x-13.4,z+4.1),*xy(x+13.4,z-4.1)],outline=255,width=round(.42*k));text(im,x-12.1,z+1.75,'BH68-30701A 8',2.9,'arialbd','lm');text(im,x-12.1,z-1.75,'S780.EL',2.9,'arialbd','lm')
  # Moulded marks under the base (photo crt-m780-19). The photo leaves only BH72-40.21 readable of the part number and nothing of the line above it, which takes the model number of the rating label
  (ax,az),(bx,bz),(cx,cz),(dx,dz)=q.MOULD;dr=ImageDraw.Draw(im);wd=lambda a:max(1,round(a*k));P_=lambda l:[xy(*p) for p in l];turn=lambda x,z,r_,a:(x+r_*np.cos(a),z+r_*np.sin(a))
  for i,a in enumerate('BH72-40821'):text(im,ax-19.5+i*4.1,az-2.6,a,5.,'arial')
  for i,a in enumerate('S780.EL'):text(im,ax-16+i*3.3,az+3.2,a,3.6,'arial')
  text(im,bx-6.2,bz+8.3,'ABS+PC',3.3,'arialbd','lm')
  for i in range(3): # three chasing arrows
   a=np.pi/2+i*2*np.pi/3;A0,B0=turn(bx,bz+1.2,4.6,a),turn(bx,bz+1.2,4.6,a+2*np.pi/3);l=lambda s:(A0[0]+(B0[0]-A0[0])*s,A0[1]+(B0[1]-A0[1])*s);dr.line(P_([l(.2),l(.72)]),255,wd(.55));n_=np.array([B0[1]-A0[1],A0[0]-B0[0]])/8.;e=l(.68);dr.polygon(P_([(e[0]+n_[0],e[1]+n_[1]),l(.9),(e[0]-n_[0],e[1]-n_[1])]),255)
  text(im,bx,bz+1.0,'7',2.7,'arialbd')
  dot=lambda x,z,r_,wide:dr.ellipse([*xy(x-r_,z+r_),*xy(x+r_,z-r_)],outline=255,width=wd(wide))
  dot(bx-1.6,bz-7.3,3.7,.4);dr.line(P_([turn(bx-1.6,bz-7.3,1.9,4.1),turn(bx-1.6,bz-7.3,1.,1.)]),255,wd(.7));dr.polygon(P_([turn(bx-1.6,bz-7.3,2.4,1.),turn(bx-1.6,bz-7.3,1.7,2.2),turn(bx-1.6,bz-7.3,1.7,-.2)]),255)
  dot(dx,dz,2.6,.22)
  A['cast']=cv.GaussianBlur(np.asarray(im).astype('f')/255,(0,0),.13*k)
  im=blank();dr=ImageDraw.Draw(im);text(im,cx-5.4,cz,'N',4.6,'arial')
  for a,b,l in ((2.,-1.5,7.6),(0,-1.2,3.4),(-1.,-2.4,9.2),(-2.2,-2.6,5.)):dr.line(P_([(cx+b,cz+a-.7),(cx+b+l,cz+a+.5)]),255,wd(.35)) # cut by hand into the mould wall
  A['cut']=cv.GaussianBlur(np.asarray(im).astype('f')/255,(0,0),.13*k)
  d=Z+163.3;t_=sat((57-abs(U))/34);A['crease']=t_*t_*(3-2*t_)*np.where(d>0,np.exp(-np.maximum(d,0)/6.5),sat(1+d/.8)) # shallow fold that runs out both ways from the buttons (photos crt-m780-09, crt-r11-m780)
  A['slim']=((abs(U)<51)&(Z<q.LABEL[2]-t0)&(Z>q.RT[0]-t0-1)).astype('f')*A['groove']
  for key in ('menu','enter','power','led'):
   x,z,r=q.BUTTONS[key];A['gap']=np.maximum(A['gap'],np.exp(-((np.hypot(U-x,Z-z)-r-.1)/.42)**2))
  e=np.hypot(U/10.6,(Z+163)/4.7);A['gap']=np.maximum(A['gap'],np.exp(-((e-1)*6/.42)**2));A['gap']=np.maximum(A['gap'],(np.exp(-((abs(U)-.62)/.28)**2))*(abs(Z+163)<4.5))
  for m in json.loads((D/'art/marks.json').read_text()):A['mark']=np.maximum(A['mark'],draw(m['lines'],m['width']))
  A['edge']=np.exp(-abs(np.maximum(abs(U)-q.A,abs(Z-q.ZC)-q.B))/1.6)*(np.maximum(abs(U)-q.A,abs(Z-q.ZC)-q.B)>-1)
 if name=='Cowl':
  X=U-220;col=lambda x:q.column(x)
  for c in q.GROOVES:
   p=col(c);j=p[9];top=lambda y:j[2]+(y-j[0])*1.008;grooves(c+220,p[4][2]+q.LEDGE+64-220,top(329.5)+64-220,q.rowsY(c) if abs(c)>17 else [],G,lambda y:top(y)+64-220)
  L=Z+220-64;xs=np.linspace(-138,138,60);jl=np.array([col(x)[9][2] for x in xs]);J=np.interp(X[0],xs,jl)
  right=U>0;A['edge']=np.where(right,np.exp(-abs(L-J[None])/2.2)*(abs(X)<139),0)
  lx=np.linspace(-200,200,81);lb=np.interp(X[0],lx,[col(a)[4][2] for a in lx]);A['ledge']=np.where(right,np.exp(-abs(L-lb[None]-1.2)/1.3)*np.interp(abs(X),[0,120,190],[1,1,0]),0)
  z=Z+220-185;ss=U+440-70;zz=np.linspace(-150,75,40);js=np.array([q.arc(q.Ysep(a),a) for a in zz]);Js=np.interp(z[:,0],zz,js)
  A['edge']=np.where(right,A['edge'],np.exp(-abs(ss-Js[:,None])/2.6)*(z<80));A['seam']=np.where(right,np.exp(-abs(L)/.8),np.exp(-abs(ss)/.8))
  y0,y1,z0,z1=q.SLOT;zc=(z0+z1)/2;d=np.where(ss<q.TIP[0],abs(z-zc)-4.6,np.hypot((ss-q.TIP[0])/q.TIP[1]*4.6,z-zc)-4.6);A['slot']=((d<0)&(ss>8)&~right).astype('f');A['slotrim']=np.exp(-abs(np.maximum(d,8-ss))/1.2)*~right
  A.update(X=X,L=L,ss=ss,z=z,right=right)
 return A
def clean(name):
 setup(name)
 if name=='Screen':
  c=np.zeros((h,w,3),'f')+np.array([35,38,40],'f')+(n(S('Plastic013B','Color'))*.5)[...,None];r=.10+.012*n(S('Plastic013B','Roughness'));height=np.full((h,w),.5,'f')+.0008*n(S('Plastic004','Height'))
  rim=np.maximum(abs(U)-161.2,abs(Z)-119.7);tape=sat(rim*4);c=c*(1-tape[...,None])+tape[...,None]*np.array([9,9,10],'f');r=r+.42*tape;write_set(D/'Clean',name,c,r,0*r,height,1-.2*tape,1.,levels=1);return
 A=art(name);c,r,grain=base();height=np.full((h,w),.5,'f')+.012*n(S('Plastic013B','Height'));ao=1-.18*A['groove'];mt=np.zeros((h,w),'f')
 height-=.30*cv.GaussianBlur(A['groove'],(0,0),.7);c*=(1-.10*A['groove'])[...,None]
 ho=cv.GaussianBlur(A['hole'],(0,0),.5);c=c*(1-ho[...,None])+ho[...,None]*np.array([22,20,17],'f');r=r*(1-ho)+.9*ho;ao=ao*(1-.7*ho);height-=.15*ho
 ao=ao*(1-.3*A['edge'])*(1-.35*A['gap']);c*=(1-.55*A['gap'])[...,None]
 if name=='Bezel':
  grain=grain+lean(-1.25*A['crease'])+lean(.42*A['cast'])+lean(-.35*A['cut']);ao=ao*(1-.30*A['crease'])
  height+=.16*cv.GaussianBlur(A['mark'],(0,0),.8)
  ink=A['print'][...,None];c=c*(1-ink)+ink*np.array([118,117,113],'f');r-=.05*A['print']
  P=A['paper'];brush=n(cv.blur(np.random.default_rng(5).standard_normal((h,w)).astype('f'),(61,1)));silver=np.array([182,183,190],'f')+(brush*2.6)[...,None];c=np.where(P[...,None]>0,silver,c);T=A['tag'];c=c*(1-T[...,None])+T[...,None]*(np.array([232,230,222],'f')+(brush*1.2)[...,None])
  i=A['ink'][...,None];c=c*(1-i)+i*np.array([24,24,27],'f');F=np.maximum(P,T);r=np.where(F>0,.30+.012*brush,r);mt=P*(.62-.6*A['ink']);grain=grain*(1-.9*F)[...,None]
  height-=.10*frame(0,86-90+q.ZC,98.4,76.4,.35)
 if name=='Cowl':
  ao=ao*(1-.6*A['slot']);c*=(1-.35*A['slot'])[...,None]
 write_set(D/'Clean',name,c,r,mt,height,ao,2.25,levels=1,slope=grain)
def lit(kind,band,dust,oil,pr,sc_):
 "The switched on picture as an emissive map: bowed a little, soft phosphor glow, brightest in the middle, dimmed by what lies on the glass."
 import picture;a=np.asarray(picture.draw(kind),"f")/255;a=a**2.2
 x=U/161.5;y=Z/120.;px=lambda q,n_:((q+1)*n_/2-.5).astype("f")
 e=cv.remap(cv.erode(cv.resize(a,None,fx=3,fy=3,interpolation=cv.INTER_NEAREST),np.ones((1,3),'u1')),px(x,picture.W*3),px(-y,picture.H*3),cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=(0,0,0))
 e=cv.GaussianBlur(e,(0,0),.10*k);e=.90*e+.05*cv.GaussianBlur(e,(0,0),1.6*k)+.05*cv.resize(cv.GaussianBlur(cv.resize(e,None,fx=.125,fy=.125,interpolation=cv.INTER_AREA),(0,0),14*k/8),(w,h))
 e*=(1-.30*sat((U/165)**2*.55+(Z/125)**2*.45))[...,None]*np.array([1.,.965,.865],"f") # warm white, as the lit screens of the original game
 e*=((1-.62*dust)*(1-.16*oil)*(1-.14*pr)*(1-.10*sc_)*(1-band))[...,None]
 img=np.uint8(np.rint(255*np.clip(e,0,1)**(1/2.2)))[...,::-1];cv.imwrite(str(D/f"maps/Screen_{kind}_Emissive.png"),img)
 for i in range(4):cv.imwrite(str(D/"game/textures"/f"Screen_{kind}_LOD{i}_Emissive.png"),img if not i else cv.resize(img,(w>>i,h>>i),interpolation=cv.INTER_AREA))
def wear(name):
 setup(name);G=D/'Clean/maps'
 rd=lambda t:cv.imread(str(G/f'{name}_{t}.png'),-1)
 import tone as house;raw_=house.BACKUP/D.name/D.parent.name/'Clean/maps'/f'{name}_BaseColor.png' # the clean color before the house color, which write_set applies once at the end
 c=(cv.imread(str(raw_)) if raw_.is_file() and name in house.rules(D) else rd('BaseColor'))[...,::-1].astype('f');o=rd('ORM')[...,::-1].astype('f')/255;height=rd('Height').astype('f')/65535;nm=rd('NormalGL')[...,::-1].astype('f')/127.5-1;slope=nm[...,:2]/np.maximum(.05,nm[...,2:])
 film=sat(S('SurfaceImperfections016')*1.5);speck=sat(S('SurfaceImperfections014',ox=611,oy=207)*1.5);lint=S('SurfaceImperfections013',ox=300,oy=900)
 blot=n(S('SurfaceImperfections008',m=1.4,ox=77,oy=1300));hair=np.maximum(S('Scratches003',ox=90,oy=1200),.9*S('Scratches002',ox=800,oy=350));fine=S('Scratches005')*.6
 touch=S('Fingerprints002',m=1.35);loops=lambda i:sat(1.7*S('Fingerprints009',m=1.9,ox=137*i,oy=401*i)+1.1*S('Fingerprints006',m=1.2,ox=733*i,oy=211*i))
 prints=lambda P:np.maximum.reduce([np.exp(-(np.hypot(U-a,Z-b)/(10.5*z))**4)*v*loops(i) for i,(a,b,z,v) in enumerate(P)])
 if name=='Screen':
  # Glass: static dust, fingertips, a dry sweep of a sleeve, and dirt packed along the frame
  rim=-np.maximum(abs(U)-162.5,abs(Z)-121);pack=np.exp(-np.maximum(rim-1.8,0)/3.2)*(.45+.55*film);corner=sat(1.2-np.hypot(np.maximum(0,162-abs(U)),np.maximum(0,121-abs(Z)))/22)
  wipe=sat(.5+.5*np.sin((np.hypot(U+60,Z+260)-255)*.19+.6*blot*.4))*bell(-10,0,120,70,.12)
  # two unrelated patches of the film scan, crossed over, so no feature of one shows whole
  other=sat(S('SurfaceImperfections016',m=1.7,ox=1190,oy=640,turn=True)*1.5);mix=sat(.5+.35*noise(4,3));film=(film*mix+other*(1-mix))*.8
  soft_=cv.GaussianBlur(film,(0,0),h/90);dust=sat(.16*soft_+.05*film+.06*speck+.28*sat(lint-.3)+.12*n(cv.GaussianBlur(film,(0,0),h/22))*.35+.42*pack+.35*corner*film)*(1-.55*wipe);dust=sat(dust+.10*sat((Z+121)/-60+1)*film)
  P=[(96,-72,1.1,.9),(112,-60,1.,.7),(84,-88,.9,.6),(-70,34,1.,.65),(-56,42,.9,.5),(20,-6,1.,.5),(128,70,1.1,.55),(-128,-90,1.,.6)];pr=prints(P);oil=sat((smear(98,-70,34,15,.5)+.8*smear(-62,36,26,11,-.4)+.55*smear(10,10,60,16,.25)+.5*bell(130,66,22,16))*(.3+touch*1.1))
  sc_=sat(.30*hair+cuts([(-30,-50,34,.3,3,1.4,.8),(70,40,20,-.5,2,1,.6)],9,18))
  band=sat(4*np.maximum(abs(U)-161.2,abs(Z)-119.7));dust=dust*(1-.78*band);oil=oil*(1-.6*band);dust=sat(dust+(1-band)*np.exp(-np.maximum(np.minimum(161.2-abs(U),119.7-abs(Z)),0)/7)*(.03+.17*film)) # the black surround stays darker than the glass (photos crt-m780-09, -10)
  veil=(dust*.50)[...,None];c=c*(1-veil)+veil*np.array([148,143,131],'f');c+=(oil*9+pr*13+sc_*22)[...,None]*np.array([1,1.02,1.04],'f')
  r=o[...,1]+.05*sat(soft_)+.02*film+.22*dust+.16*oil+.18*pr+.12*sc_+.035*blot;write_set(D,name,c,np.clip(r,.07,.9),0*r,sat(height+.004*dust-.003*sc_),o[...,0],1.)
  for kind in('register','desktop'):lit(kind,band,dust,oil,pr,sc_)
  return
 A=art(name);tone=n(S('Plastic018B','Color',m=1.15,ox=250,oy=640));stain=n(S('Plastic018B','Roughness',m=1.15,ox=250,oy=640));cloud=noise(6,8);black=np.zeros((h,w),'f');paper=np.zeros((h,w),'f');tack=0*Z;heat=0*Z;spill=0*Z
 if name=='Bezel':
  rear=np.maximum(abs(U)-160,abs(Z-q.ZC)-119)<0;t=Z+90-q.ZC;paper=np.maximum(A['paper'],A['tag'])
  F=~rear;up=sat((Z+20)/190)
  age=np.where(F,.30+.42*up**1.4+.14*cloud*.5+.16*sat((abs(U)-150)/50),.22+.3*sat((t-120)/50)+.1*cloud)
  # Dirt sits in the crease round the glass, in the folded corners and along the lower lip
  d=np.maximum(abs(U)-q.A,abs(Z-q.ZC)-q.B);fold=np.where(F,np.exp(-np.maximum(d,0)/3.4)*(1.+.5*(Z<-100)),0);cx=abs(abs(U)-q.A-abs(Z-q.ZC)+q.B);corner=np.where(F&(d<18)&(abs(U)>q.A-2)&(abs(Z-q.ZC)>q.B-2),np.exp(-cx/2.4)*sat(1.1-d/22),0)
  age=age*(1-.45*(Z>188));dust=.75*fold+.8*corner+.9*A['gap']+.45*np.where(F,sat((-158-Z)/14),0)+.4*np.exp(-abs(Z+163.6)/1.0)*sat((56-abs(U))/30)*F+.25*sat(A['cast']*(1-A['cast'])*4)+.3*A['cut']
  heat=np.where(rear,.75*A['groove']*sat(.45+.5*(t/125))+.9*bell(0,42,130,34)*(1-.6*A['paper']),0)
  heat=heat-.55*A['slim']*heat;dust=dust+np.where(rear,.95*A['groove']-.55*A['slim']+.55*frame(0,86-90+q.ZC,98,76,1.3)+.35*sat((14-t)/14),0)
  rub=.75*bell(100,-161,13,12)+.6*bell(0,-163,32,8)+.45*bell(188,-60,12,60)+.4*bell(-188,-40,12,70)+.25*bell(60,-150,40,14)
  haze=.9*smear(112,-158,24,9,.4)+.7*smear(16,-158,34,6,.1)+.6*smear(186,-20,10,34,.1)+.55*smear(-187,20,9,40,-.1)+.5*smear(-140,150,30,9,.05)+.35*smear(40,150,60,8,0)+np.where(rear,.4*smear(-60,66,30,8,.2),0)
  P=[(101,-160,.9,.95),(113,-150,1.,.75),(21,-158,.9,.7),(-21,-162,.9,.7),(3,-160,.9,.75),(187,-34,1.1,.8),(185,-6,1.,.6),(-188,10,1.1,.7),(-150,150,1.,.6),(72,150,1.,.5),(-90,-148,1.,.5),(70,60,1.,.4)]
  scr=[(60,-168,60,.02,8,2,.8),(-120,-160,50,-.05,7,2.4,.75),(192,90,40,1.5,5,1.4,.7),(-194,-110,60,1.55,7,1.8,.8),(-60,154,40,.1,5,2,.55),(120,148,34,-.15,4,1.4,.6),(90,58,30,.6,4,1.6,.6),(-88,-30,26,-.4,4,1.6,.6)]
  black=strokes([(-198,-120,20,1.5,1.2,.7,3),(-150,-166,26,.03,1.4,.7,3),(158,-164,18,-.08,1.1,.6,2),(197,110,16,1.6,1.,.55,2),(-104,96,17,.5,1.1,.5,2),(96,-68,16,.1,1.3,.6,3),(-60,-74,12,-.2,1.,.5,2)],31)
  # Tape that once held a note: yellowed glue with dirt stuck round its edge
  tack=((abs((U+158)*np.cos(.06)+(Z-153)*np.sin(.06))<15)&(abs((Z-153)*np.cos(.06)-(U+158)*np.sin(.06))<5.4)).astype('f')
  pen=draw([[(150+6*np.sin(i*.9)*(.4+i/30)+i*.55,-148+3.5*np.cos(i*1.3)*(i%5>1)) for i in np.arange(0,15,.4)]],.22)*.8
 elif name=='Cowl':
  R=A['right'];X,L,ss,z=A['X'],A['L'],A['ss'],A['z']
  age=np.where(R,.46+.14*cloud+.12*sat((60-L)/100),.20+.34*sat((z+60)/220)+.12*cloud);flat=np.where(R,sat(.45+.6*sat((L-60)/90)),.0)
  heat=np.where(R,sat(.95*A['groove']*sat((L-150)/60+.35)+.5*bell(220+0,150,130,90)*sat((L-170)/40)),0)
  dust=.55*flat+.8*A['edge']+.55*A['ledge']+.9*A['seam']+.9*A['groove']+np.where(R,0,.5*sat((-120-z)/40)+.8*A['slotrim']+.7*A['slot']+.22*sat((z-60)/90))
  # Something square stood on top for years, and a hand has wiped past it
  foot=np.where(R,((abs((X+62)*.985+(L-20)*.17)<34)&(abs((L-20)*.985-(X+62)*.17)<22)).astype('f'),0);foot=cv.GaussianBlur(foot,(0,0),1.6);wipe=np.where(R,smear(300,-120,46,16,.5),0)
  dust=dust*(1-.75*foot)*(1-.7*sat(wipe))+.45*np.exp(-abs(foot-.5)/.16)*R*(foot>.02)
  rub=np.where(R,.35*bell(220,-205,150,14),.55*bell(-340,60,40,30)+.5*bell(-360,-100,50,26)+.3*bell(-200,-60,60,40))
  haze=np.where(R,.6*smear(160,-196,50,9,.05)+.5*smear(300,-190,36,9,-.1),.8*smear(-338,58,40,16,.2)+.6*smear(-330,-80,30,40,.3)+.4*smear(-170,-30,60,18,-.3))
  P=[(-345,46,1.1,.8),(-328,40,1.,.7),(-312,44,1.,.6),(-350,-92,1.1,.7),(150,-196,1.1,.8),(172,-198,1.,.7),(290,-192,1.1,.7),(312,-60,1.2,.5),(-150,-30,1.1,.5)]
  scr=[(-300,-110,90,.05,12,3,.85),(-180,-90,110,-.1,10,4,.8),(-120,40,60,-.6,6,3,.6),(-330,20,40,.3,5,2,.7),(220,60,90,.1,6,4,.45),(150,-140,50,.7,6,2.4,.6),(330,-20,40,1.2,5,2,.6),(-90,-60,40,1.3,6,2,.8)]
  black=strokes([(-90,-90,40,1.45,1.8,.75,4),(-250,-126,46,.03,1.9,.8,4),(-160,-70,30,.4,1.5,.6,3),(-370,-120,22,.2,1.4,.6,2),(270,-150,24,.2,1.3,.5,2),(120,120,22,1.1,1.3,.45,2),(-200,50,18,-.7,1.2,.45,2)],33);pen=0*Z
 else:
  d=np.hypot(U,Z);age=.25+.35*sat((-Z)/110)+.14*cloud;dust=.35+.35*sat((70-d)/28)+.75*np.exp(-abs(d-47)/3)+.3*sat((Z-20)/70)
  rub=.55*np.exp(-((d-114)/5)**2)*sat((-Z+20)/90);haze=.6*smear(40,-88,26,8,.4)+.5*smear(-60,-78,24,8,-.6)+.4*smear(10,-96,40,6,0)
  P=[(48,-86,1.,.7),(-62,-76,1.,.6),(4,-98,1.,.6),(90,-40,1.,.5)];scr=[(0,-108,70,.02,14,3,.9),(-70,-84,50,-.8,9,3,.8),(74,-82,50,.8,9,3,.8),(105,-20,40,1.4,6,2,.7),(20,-70,30,.3,5,2,.6)]
  black=strokes([(-24,-112,24,.12,1.6,.8,4),(64,-94,20,.7,1.5,.7,3),(-90,-66,18,-.95,1.4,.6,3),(30,-84,14,.2,1.1,.5,2)],35);pen=0*Z
  # Dried drink: a drip that ran down the dome and pooled, darker at its rim
  l=np.hypot((U-52)/9.5,(Z+62)/7)+.13*noise(60);run=np.hypot((U-60-(-Z-80)*.25)/3.2,(Z+86)/22)+.12*noise(70);m=np.minimum(l,run);spill=sat((1-m)*3)*.35+np.exp(-abs(m-1)/.07)*.75
 age=sat(age+.02*blot);dust=sat(dust*(.28+1.05*film*(.55+.45*speck))+.10*film+.4*sat(lint-.25));kp=1-.75*paper
 zone=sat(1.15*rub+.95*haze+.07);oil=sat(zone*(.25+touch+.8*S('Fingerprints008',m=1.1)));pr=prints(P);rubbed=sat(rub*(.75+.5*sat(.5+.3*blot)))
 busy=np.maximum.reduce([np.exp(-((((U-a-.5*l*np.cos(r_))*np.cos(r_)+(Z-b-.5*l*np.sin(r_))*np.sin(r_))/(.75*l))**2+(((Z-b)*np.cos(r_)-(U-a)*np.sin(r_))/(3.2*sp+5))**2))*v for a,b,l,r_,ct,sp,v in scr])
 scratch=sat((.16+.95*busy)*(1.25*hair+.45*fine)+.6*cuts(scr,51+len(name),70));low=sat(.5-.5*n(cv.GaussianBlur(S('Plastic004','Height',1.4),(0,0),.8)))
 raw=sat(A['groove']*.7-.4*A.get('slim',0)+.4*A.get('ledge',0)+A['edge']*.8+A['gap']+(A['seam'] if 'seam' in A else 0)+(fold if name=='Bezel' else 0)+(corner if name=='Bezel' else 0)+(.6*A['slotrim']+.5*A['slot'] if name=='Cowl' else 0)+(np.exp(-abs(np.hypot(U,Z)-47)/2.4) if name=='Stand' else 0));gunk=sat(raw*(.25+.75*film+.45*speck+.12*blot))
 veil=sat(.32+.07*blot+.32*film);grime=sat(zone*(.35+.4*sat(.5+.35*blot)))
 c+=((tone*1.9+blot)*kp)[...,None]*np.array([.92,1,1.12],'f');c-=(age*kp)[...,None]*np.array([12,25,56],'f')
 c-=((oil*.55+grime*.45+pr*.25)*kp)[...,None]*np.array([40,46,52],'f')+(veil*(1-.6*paper))[...,None]*np.array([13,16,21],'f')
 def lay(a,col):
  global c_;a=np.asarray(a,'f')[...,None];return c*(1-a)+a*np.array(col,'f')
 c=lay(.58*dust*(1-.5*A['hole']),[150,143,128]);c=lay(.55*heat*(.4+.6*film)*(1-.6*A['hole']),[142,116,80]);c=lay(.62*gunk*(1-.5*paper),[84,74,58]);c=lay(.88*sat(cv.GaussianBlur(A['hole'],(0,0),.6)),[26,23,19]) # dust and grease lie on plastic, not over an opening
 soil=sat((film*.8+speck*.6+.06*blot-.42)*1.3)*(.25+.75*low);c=lay(.22*soil*kp,[88,78,61])
 bk=sat(black*(.35+.75*(1-low))*(.65+.5*speck));c=lay(.8*bk,[46,43,40]);c+=(scratch*17*kp)[...,None]-(np.roll(scratch,1,0)*9*kp)[...,None]
 r=o[...,1]+(.062*stain+.036*blot)*kp+.24*dust-.17*oil-.15*pr-.13*rubbed+.17*scratch+.13*gunk-.05*bk+.05*veil+.1*heat
 rim=np.exp(-abs(cv.GaussianBlur(tack,(0,0),.5*k)-.5)/.2)*(cv.GaussianBlur(tack,(0,0),.5*k)>.05) if name=='Bezel' else 0*Z
 if name=='Bezel':
  c=lay(tack*(.30+.12*film),[186,160,104]);c=lay(rim*(.3+.8*film+.4*speck)*.55,[84,72,54]);r=r-.12*tack+.1*rim;c=lay(pen*.75,[38,44,92])
  # Printed name rubbed thin by cleaning; label film scuffed, with a lifted, dirty corner
  thin=sat((film+.6*speck+.25*blot-.62)*1.5)*A['print'];c=lay(.55*thin,[170,160,138])
  e=np.maximum(abs(U)-49,abs(Z-(86-90+q.ZC))-38);into=A['paper'];hr=into*sat(1.5*hair+.5*fine);c+=(hr*26)[...,None];r=np.where(into>0,.24+.03*stain+.10*film+.22*hr+.12*pr,r);c=lay(into*sat(np.exp(np.minimum(e,0)/1.1)*(.4+.8*film))*.55,[104,92,72])
  glue=into*sat((1-abs(U+46.2)/1.5)*3)*sat(.35+.8*speck+.3*film)*(Z>-34);c=lay(glue*.5,[205,203,200]);r+=.3*glue
  T=A['tag'];et=A['tagd'];c=lay(T*sat(.16+np.exp(np.minimum(et,0)/.7)*(.4+.7*film)+.25*sat(film-.3))*.75,[142,122,88]);r=np.where(T>0,.34+.1*film,r)
 if spill is not None and np.ptp(spill)>0:c=lay(sat(spill)*.62,[96,62,36]);r-=.12*sat(spill)
 slope=slope*(1-.45*rubbed-.35*sat(dust*1.1)-.2*pr)[...,None];extra=height-.14*scratch+.03*dust-.02*gunk+.02*rim+.02*spill;b=cv.GaussianBlur(height,(0,0),.62);dy,dx=np.gradient(b)
 ao=sat(o[...,0]-.16*dust-.05*grime);write_set(D,name,c,np.clip(r,.16,.93),o[...,2]*(1-.4*dust),sat(extra),ao,2.6,slope=slope-np.dstack([-dx,dy])*2.25)
if __name__=='__main__':
 for a in sys.argv[1:] or SIZE:clean(a);wear(a);print('Painted',a,flush=True)
