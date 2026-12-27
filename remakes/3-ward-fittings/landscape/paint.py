"""python -X utf8 paint.py [sheet names] [clean] [worn]. Framed lake view: mahogany stained open pored wood, print under glass, kraft dust cover, brown board, zinc hangers and wire, felt pads, maker's sticker."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
ga=lambda d,s:np.exp(-(np.asarray(d,'f')/s)**2)
ART=cv.cvtColor(cv.imread(str(Path.cwd()/'art/lake.png')),cv.COLOR_BGR2RGB).astype('f')
def streak(p,seed,ln,wd):
 "Noise drawn out along the grain: ln long, wd wide, millimetres."
 g=cv.GaussianBlur(np.random.default_rng(seed+p.sseed%97).standard_normal((1024,1024),dtype='f'),(0,0),1.);g/=g.std();return cv.remap(g,np.float32((p.gu/ln*2+97)%1022),np.float32((p.gv/wd*2+53)%1022),cv.INTER_LINEAR)
def wood(p,w):
 "Stained ayous: mahogany red as in the game, short open pores, some filled dark and some showing the bright wood; ends of the bars meet in a fine line."
 x,z=p.x,p.z;c=full(p,(112,50,25));G1,G2,G3=patches(p,3,80),patches(p,5,18),patches(p,7,4);b1=streak(p,1,130,5.);b2=streak(p,2,45,1.6);px=1/max(p.s,1e-3);wd=max(.40,.75*px);p.ao=np.maximum(p.ao,.62)
 po=step(np.maximum(streak(p,3,8,wd),streak(p,8,5,wd))+.22*b1,1.75,2.25);po2=step(streak(p,4,9,wd)+.3*b2,2.45,2.9);c=c*(1+.030*b1+.032*b2+.03*G1+.02*streak(p,9,18,wd))[...,None];c=mix(c,.82*po,(50,22,12));c=mix(c,.50*po2,(160,88,44))
 r=.44+.035*b2+.05*G1+.03*G2+.07*po;hm=-.05*po-.03*po2+.02*b2;m=np.zeros(p.shape,'f')
 mi=np.abs(np.abs(x)-356-(np.abs(z)-310.5))/1.414;front=np.abs(p.N[...,1])>.5;q=(x>0)&(z<0);j=ga(mi,np.where(q,.42,.24)+.25*px)*front;c=mix(c,np.where(q,.92,.70)*j,(26,13,9));hm=hm-np.where(q,.22,.10)*j # the lower right mitre has opened half a millimetre
 if w:
  so=soil(p);cr=sat(p.crest);rub=cr*step(patches(p,21,26)+.4*G3,.1,1.);c=mix(c,.55*rub,(168,102,62));r=r+.08*rub
  co=np.hypot(356-np.abs(x),310.5-np.abs(z));k=step(co+3.*G3,13,4)*sat(.35+cr);c=mix(c,.75*k,(168,124,84));r=r+.2*k;hm=hm-.06*k
  d=np.hypot((x-118)*.8,(z+309)*1.1);dn=ga(d,3.4)*(z<-250);hm=hm-.9*dn;c=mix(c,.5*ga(d-3.2,.9)*(z<-250),(126,84,56));c=mix(c,.35*dn,(30,18,14)) # knock on the lower edge
  for x0,z0,L_,a,k_ in((-120,-286,46,.12,.8),(60,-272,30,-.3,.6),(-250,-292,22,.6,.7),(330,60,38,1.4,.5),(-338,120,26,1.7,.5),(205,284,33,.05,.4)):
   u=(x-x0)*np.cos(a)+(z-z0)*np.sin(a);v=-(x-x0)*np.sin(a)+(z-z0)*np.cos(a)+.0045*u*u;s=ga(v,.22+.35*px)*step(np.abs(u),L_/2,L_/2-6)*front;c=mix(c,.7*k_*s*sat(.7+.4*G3),(150,102,70));hm=hm-.12*s
  up=sat(p.N[...,2]);inn=sat(1.1-p.ao)*front;du=up*sat(.45+.35*so.film+.35*G2);du=np.maximum(du,.55*inn*step(-z,200,250));c=mix(c,.62*du,(146,136,120));r=r+.30*du;f=sat(.10+.22*so.film+.07*G1);c=mix(c,.16*f,(120,104,92));r=r+.12*f;ha=ga(np.minimum(np.abs(x+356),np.abs(x-356))-6,26)*ga(z+150,60);r=r-.10*ha
 return c,sat(r),m,np.clip(.5+hm*p.s/6.,0,1),p.slope('Wood066',min(4.,1.3*float(np.median(p.s))),16.,1,True)
def bare(p,w):
 b1=streak(p,1,90,4.);b2=streak(p,2,22,.9);G2=patches(p,5,12);c=full(p,(196,166,122))*(1+.05*b1+.05*b2)[...,None];return mix(c,sat(.2+.1*G2)*w,(130,106,78)),.72+.04*b2,np.zeros(p.shape,'f'),np.clip(.5+.02*b2,0,1),p.slope('Wood066',5.2,7.,1,True)
@lru_cache(2)
def sign():
 Q=12;im=Image.new('L',(60*Q,16*Q),0);d=ImageDraw.Draw(im);d.text((3*Q,12*Q),'E. Marsh',font=font('segoesc.ttf',int(9.2*Q)),fill=255,anchor='ls',stroke_width=1);d.line([(4*Q,int(13.4*Q)),(37*Q,int(12.8*Q))],fill=255,width=4);return np.asarray(im).astype('f')/255
def artwork(p,w):
 "Offset print of the painting, a little faded."
 x,z=p.x,p.z;p.ao=.80+.20*step(np.minimum(300-np.abs(x),254-np.abs(z)),4,20);H,W=ART.shape[:2];sx,sz=W/604.,H/513.;a=cv.GaussianBlur(ART,(0,0),max(.3,.42*sx/p.s));c=cv.remap(a,np.float32(np.clip((x+302)*sx,0,W-2)),np.float32(np.clip((256.5-z)*sz,0,H-2)),cv.INTER_LINEAR);G1,G2,G3=patches(p,3,120),patches(p,5,26),patches(p,7,3)
 T=cv.remap(cv.GaussianBlur(sign(),(0,0),max(.3,3.6/p.s)),np.float32((x+120)*12),np.float32((-226-z)*12),cv.INTER_LINEAR,borderValue=0);c=mix(c,.92*T,(226,206,160))
 e=np.minimum(302-np.abs(x),256.5-np.abs(z));lum=c.mean(2)/255;y=cv.GaussianBlur(lum,(0,0),1.5);r=.58+.05*(1-lum)+.055*G2+.035*G1+.065*n(p.S('Paper001','Roughness',2,1));hm=.25*(lum-y)+.05*G2;m=np.zeros(p.shape,'f')
 if w:
  c=c*.93+np.array([12,12,14],'f');k=.10*ga(e,46)*sat(.7+.3*G2);c=mix(c,k,(206,192,150));c=mix(c,.05,(150,170,196))
  fx=step(patches(p,61,2.4)+.7*G1,3.0,3.5)*step(z,-60,-150)*step(-x,60,160);c=mix(c,.35*fx,(140,100,58));c=mix(c,.10*ga(z+243-3*G2,16)*sat(.4+.5*G2),(150,130,92))
 return c,sat(r),m,np.clip(.5+hm*p.s/6.,0,1),p.slope('Paper001',2.5,9.,1)
def pane(p,w):
 "Picture glass: nearly nothing, dust below, wipe arcs and three finger prints."
 x,z=p.x,p.z;a=np.full(p.shape,.018,'f');c=full(p,(206,214,210));r=np.full(p.shape,.05,'f');G2=patches(p,5,22)
 if w:
  so=soil(p);R=np.hypot(x+30,z+330);wi=ga((R-360)/60,1.)*sat(np.sin(R*.35+1.5*G2)*.5+.3)*sat(.4+.4*G2);lo=ga(z+252-3*G2,14);sp=step(so.speck,.55,.9)*sat(.5+.5*step(-z,-100,240));a=a+.016*wi+.075*lo*sat(.5+.4*G2)+.07*sp+.012*so.film;r=r+.12*wi+.3*lo+.12*sat(so.film)
  for fx,fz in((262,-120),(270,-143),(256,-160)):
   d=np.hypot((x-fx)*1.25,z-fz);k=step(d,9,6);u=ga(np.sin(d*3.2+.5*G2),.6)*k;a=a+.05*u;r=r+.2*k
 return c,sat(r),np.zeros(p.shape,'f'),np.clip(.5+.004*G2,0,1),np.zeros((*p.shape,2),'f'),sat(a)
def paperback(p,w,torn=False):
 "Brown kraft paper: long fibres, glue line showing through round the edge, the opening behind it sunk a little."
 x,z=p.x,p.z;G1,G2,G3=patches(p,3,120),patches(p,5,30),patches(p,7,4);g=np.random.default_rng(p.seed+3).standard_normal(p.shape,dtype='f');fi=n(cv.GaussianBlur(g,(0,0),sigmaX=max(.8,1.6*p.s),sigmaY=.6));b=n(p.S('Paper004','Roughness',4,1))
 p.ao=np.maximum(p.ao,.80);c=full(p,(168,128,84))*(1+.013*fi+.03*b+.03*G1)[...,None];r=.80+.05*b+.03*G2+.03*G1;hm=.006*fi+.10*G2;m=np.zeros(p.shape,'f');dx,dz=302-np.abs(x),256.5-np.abs(z);e=np.minimum(dx,dz)
 if not torn:hm=hm-.55*step(e,-1.5,2.5);c=mix(c,.22*ga(e+1,3.),(96,68,42));F_=np.array([(262.,-236.),(243.,-214.),(247.,-186.),(259.,-170.)])*[-1,1];dd=np.full(p.shape,99.,'f')
 if not torn:
  for a,b_ in zip(F_,F_[1:]):v=b_-a;t=np.clip(((x-a[0])*v[0]+(z-a[1])*v[1])/(v@v),0,1);dd=np.minimum(dd,np.hypot(x-a[0]-t*v[0],z-a[1]-t*v[1]))
  c=mix(c,.42*ga(dd,4.5),(70,48,30))
 if not torn:gl=ga(np.minimum(352-np.abs(x),306.5-np.abs(z))-16-2*G2,5.)*sat(.6+.5*G2);c=mix(c,.26*gl,(100,72,44));r=r-.08*gl
 if w:
  wr=0
  for A_,B_,C_ in((.9,.4,60),(.5,-.86,-90),(.95,-.3,-210),(.2,.98,140)):d=A_*x+B_*z+C_+7*G1+1.2*G2;wr=wr+ga(d,1.6)*sat(patches(p,int(abs(C_)),70)-.1)
  hm=hm+.35*wr;c=mix(c,.16*sat(wr),(186,150,106));R=np.hypot(x-190,(z+140)*1.1)+4*G2+1.5*G3;st=ga(R-62,2.6)*sat(.55+.4*G2)+.35*step(R,62,20);c=mix(c,.38*st,(88,62,40));so=soil(p);c=mix(c,sat(.10+.14*so.film+.05*G1),(112,98,78));c=mix(c,.3*step(patches(p,71,3)+.4*G1,2.7,3.2),(80,58,38))
  if not torn:
   H=np.array([(-298.,-150.),(-291.,-196.),(-293.,-240.),(-272.,-232.),(-261.,-206.),(-268.,-182.),(-281.,-160.),(-298.,-150.)]);d=np.full(p.shape,99.,'f')
   for a,b_ in zip(H,H[1:]):v=b_-a;t=np.clip(((x-a[0])*v[0]+(z-a[1])*v[1])/(v@v),0,1);d=np.minimum(d,np.hypot(x-a[0]-t*v[0],z-a[1]-t*v[1]))
   k=step(d+.7*G3,3.2,.6);c=mix(c,.75*k,(206,178,136));r=r+.08*k
 return c,sat(r),m,np.clip(.5+hm*p.s/6.,0,1),p.slope('Paper004',min(4.,1.3*float(np.median(p.s))),15.,1)
def kraft(p,w):return paperback(p,w)
def kraft_in(p,w):
 c,r,m,h,s=paperback(p,w,True);G3=patches(p,9,2.);p.ao=np.maximum(p.ao,.7);c=mix(c*.86,.25*sat(G3)*w,(190,160,118)) # torn rim: pale fibres; the fold where the flap bends off is rubbed light
 E_=np.array([(262.,-236.),(243.,-214.),(247.,-186.),(259.,-170.)])*[-1,1];d=np.full(p.shape,99.,'f')
 for a,b in zip(E_,E_[1:]):v=b-a;t=np.clip(((p.x-a[0])*v[0]+(p.z-a[1])*v[1])/(v@v),0,1);d=np.minimum(d,np.hypot(p.x-a[0]-t*v[0],p.z-a[1]-t*v[1]))
 k=step(d+.8*G3,3.6,.8);return mix(c,.85*k,(220,194,152)),r+.06*k,m,h,s
def board(p,w):
 G1,G2,G3=patches(p,3,60),patches(p,5,14),patches(p,7,2.5);b=n(p.S('Paper004','Roughness',4,1));c=full(p,(118,98,74))*(1+.05*b+.05*G3+.05*G1)[...,None];p.ao=np.maximum(p.ao,.35)
 if w:t=ga(p.z+212-5*G2,2.2);c=mix(c,.35*t+.18*step(-p.z,212,226),(74,56,38));c=mix(c,.2,(120,110,96))
 return c,.84+.04*b,np.zeros(p.shape,'f'),np.clip(.5+.02*G3,0,1),p.slope('Paper004',4,10.,1)
@lru_cache(2)
def stick():
 "Label 72 by 62 mm: heavy border, name, three ruled boxes with typed entries."
 Q=16;im=Image.new('RGB',(72*Q,62*Q),(196,158,112));d=ImageDraw.Draw(im);F=lambda f,s:font(f,int(s*Q));k=(46,42,38);d.rectangle([0,0,72*Q-1,62*Q-1],outline=k,width=int(1.7*Q))
 d.text((36*Q,14.4*Q),'ULTOR',font=F('arialbd.ttf',10.),fill=(116,26,22),anchor='ms');d.text((36*Q,20.8*Q),'FURNISHINGS',font=F('arialbd.ttf',4.6),fill=k,anchor='ms')
 for y,a,b in((24.5,'TITLE','LAKE VIEW'),(35,'NO.','217'),(45.5,'SIZE','28 x 24 1/2')):d.rectangle([5*Q,int(y*Q),67*Q,int((y+8.6)*Q)],outline=k,width=8);d.text((6.5*Q,(y+5.4)*Q),a,font=F('arialbd.ttf',3.),fill=k,anchor='ls');d.text((18*Q,(y+6.2)*Q),b,font=F('courbd.ttf',5.4),fill=(30,30,46),anchor='ls')
 d.text((36*Q,58.6*Q),'MADE IN STILWATER',font=F('arial.ttf',2.8),fill=k,anchor='ms');return np.asarray(im).astype('f')
def label(p,w):
 p.ao=np.maximum(p.ao,.88)
 a=np.radians(1.2);X,Z=-(p.x-250),p.z+232;u=X*np.cos(a)+Z*np.sin(a);v=-X*np.sin(a)+Z*np.cos(a);c=cv.remap(cv.GaussianBlur(stick(),(0,0),max(.3,4.8/p.s)),np.float32((u+36)*16),np.float32((31-v)*16),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE);G2,G3=patches(p,5,12),patches(p,7,2.5);b=n(p.S('Paper001','Roughness',4,1));r=.62+.04*b+.04*G2
 if w:e=np.minimum(36-np.abs(u),31-np.abs(v));c=mix(c,.22*sat(.5+.4*G2),(150,120,84));c=mix(c,.6*step(e+.9*G3,1.1,.2),(146,110,72))
 return c,sat(r),np.zeros(p.shape,'f'),np.clip(.5+.004*b,0,1),p.slope('Paper001',4,8.,1)

def zinc(p,w):
 G2,G3=patches(p,5,5),patches(p,7,1.);p.ao=np.maximum(p.ao,.82);c=full(p,(200,199,193))*(1+.03*G3+.03*G2)[...,None];r=.30+.05*G2+.03*G3;m=np.ones(p.shape,'f')
 if w:k=sat(.10+.10*G2)+.35*sat(.8-p.ao);c=mix(c,.4*k,(120,114,102));r=r+.25*k;ru=step(patches(p,31,1.6)+.8*sat(.8-p.ao),2.3,2.9);c=mix(c,.7*ru,(122,76,44));m=m*(1-.8*ru);r=r+.35*ru
 return c,sat(r),sat(m),np.full(p.shape,.5,'f'),p.slope('Metal041A',5,2.,1)
def wire(p,w):
 "Fine strands laid together: slanting dark lines."
 G3=patches(p,7,1.4);v=np.sin((p.gu if p.key.startswith('coil') else p.gv)*3.2+(p.gv if p.key.startswith('coil') else p.gu)*2.6)*sat(p.s/3.);p.ao=np.maximum(p.ao,.8);c=full(p,(196,194,186))*(1+.05*G3)[...,None];c=mix(c,.35*step(v,.45,1.),(72,70,66));r=.34+.04*G3+.10*step(v,.4,1.);m=np.ones(p.shape,'f')
 if w:e=step(np.abs(p.x),268,280)*.5;k=step(G3+e,1.5,2.2);c=mix(c,.6*k,(128,80,46));m=m*(1-.75*k);r=r+.3*k
 return c,sat(r),sat(m),np.clip(.5-.03*step(v,.4,1.),0,1),np.zeros((*p.shape,2),'f')
def felt(p,w):
 g=n(cv.GaussianBlur(np.random.default_rng(p.seed).standard_normal(p.shape,dtype='f'),(0,0),.7));G2=patches(p,5,4);c=full(p,(74,70,64))*(1+.12*g+.06*G2)[...,None];c=mix(c,.25*sat(G2)*w,(150,142,128));return c,.93+.02*g,np.zeros(p.shape,'f'),np.clip(.5+.04*g,0,1),p.slope('Paper004',4,8.,1)
if __name__=='__main__':run(globals())
