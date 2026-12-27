"""python -X utf8 paint.py [sheet names] [clean] [worn]. Ward screen: washed cotton with two woven stripes, old off-white enamel, gray moulded hinge clips, aluminium rods, black twin castors. Enamel, zinc and plastic come from the ward bed."""
from pathlib import Path
from PIL import ImageFilter
_s=(Path.cwd().parents[1]/'Bed/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'bed_paint.py','exec'))
PAN=[((-1908,-157),(-1001,174)),((-939,158),(-33,-176.5)),((33,-174.5),(940,156.5)),((1002,140),(1908,-194.5))];Z1,Z2=624.,2022.
def place(p,i):
 a,b=np.array(PAN[i][0],float),np.array(PAN[i][1],float);L=np.linalg.norm(b-a);d=(b-a)/L;return ((p.x-a[0])*d[0]+(p.y-a[1])*d[1]).astype('f'),p.z,float(L)
def rim(v):return 26+11*np.sin(np.pi*v)+1.5*np.sin(v*17)
FADE=(.10,.34,.16,.30)
def cloth(p,w):
 "One washed cotton panel: scanned weave, double-stitched channels, side hems, laundry folds, two woven stripes; worn: rings, yellow hem, hands, a mend."
 k0=p.key.split('/')[0];i=int(''.join(c for c in k0 if c.isdigit())[0]);s_,z,L=place(p,i);side=k0.startswith('side')
 a=n(p.S('Fabric032','Color',6,1));b=n(p.S('Fabric032','Roughness',6,1));c=full(p,(130,162,183))*(1+.045*a)[...,None];r=.83+.075*b+.05*n(p.S('SurfaceImperfections008',k=.35,i=41));m=np.zeros(p.shape,'f');hm=np.zeros(p.shape,'f');s=p.slope('Fabric032',6,9.,1)+.5*p.slope('cotton_jersey',11,5.,2);g=np.random.default_rng(410+i)
 v=np.clip((z-Z1)/(Z2-Z1),0,1);e0=s_-rim(v);e1=L-rim(v)-s_;e=np.minimum(e0,e1);f1=n(p.S('SurfaceImperfections008',k=.35,i=41));f2=n(p.S('SurfaceImperfections008',k=1.1,i=42))
 # two dark bands woven in, their edges one thread uneven
 st=np.zeros(p.shape,'f')
 for z0 in(656.,720.):d=np.abs(z-z0-1.2*np.sin(s_/140+i)-.5*np.sin(s_/31))+.45*a;st=np.maximum(st,step(d,13.4,12.4))
 fd=FADE[i] if w else .04;c=mix(c,st*(1-fd*(1+.35*f2)),(42,47,50));c=c*(1+.06*st*a)[...,None]
 if not side:
  mk=sat(.45+.45*f2);hm+=mk*crease(p,1,8,170,1.5,1.0)+sat(.5-.4*f2)*crease(p,2,6,90,.35,.8)+.6*crease(p,3,4,50,2.4,.6)
  for x0 in(L*.25,L*.5,L*.75):hm+=.7*ga(s_-x0-2*np.sin(z/110),2.4)-.35*ga(s_-x0-6,4.5) # folded flat at the laundry
  for z0 in(985,1330,1675):hm+=.8*ga(z-z0-2*np.sin(s_/120),2.4)-.4*ga(z-z0-6,4.5)
  gath=np.sin(s_/8.5+2.2*np.sin(s_/53+i))*(.6+.4*np.sin(s_/21+2*i));hm+=.55*gath*(np.exp(-np.maximum(0,Z2-38-z)/34)*(z<Z2-24)+np.exp(-np.maximum(0,z-Z1-38)/30)*(z>Z1+24))
 stitch=np.zeros(p.shape,'f')
 for z0 in(Z1+34,Z1+50,Z2-34,Z2-50):l=ga(z-z0-.5*np.sin(s_/60),.95);hm-=1.0*l;stitch=np.maximum(stitch,l*(np.sin(s_*2.1)>-.2))
 l=ga(e-10.5,.95);hm+=-1.*l+.45*step(e,11,9.5);stitch=np.maximum(stitch,l*(np.sin(z*2.1)>-.2)*(z>Z1+40)*(z<Z2-40))
 c=mix(c,.55*stitch,(214,214,204));low=cv.GaussianBlur(hm,(0,0),max(.6,5*p.s));valley=sat((low-hm)*.45);c=c*(1-.16*valley)[...,None]
 for z0 in(Z1,Z2):k=ga(z-z0,13);c=c*(1-.10*k*(.8+.3*a))[...,None] # the tube shows through the thin channel
 if w:
  q=soil(p);c=c*(1+.02*q.cloud+.025*f1)[...,None]
  ye=sat(.22+.13*f1+.55*np.exp(-np.maximum(0,z-Z1+10)/150)*(.7+.35*f2)+.18*np.exp(-np.maximum(0,Z2-z)/60));c=c*(1-ye[...,None]*np.array([.05,.085,.21],'f'))
  k=ga(z-Z1,15)*(.55+.45*f2);c=mix(c,.42*sat(k),(150,133,104)) # sweat of mops and wet floors in the lower channel
  for sx in(e0,e1):k=np.exp(-np.maximum(sx,0)/np.maximum(8,26+9*f2))*ga(z-1290-40*(1 if sx is e0 else -1),190)*sat(.45+.5*q.film+.25*f2);c=mix(c,.42*k,(126,117,101))
  rings={0:((250,1120,30,.45),),1:((330,1010,46,.95),(382,968,27,.7),(700,1540,60,.45)),2:((600,880,44,.9),(648,905,24,.7),(210,1450,34,.4)),3:((520,1240,25,.45),(760,820,52,.6))}[i]
  for x0,z0,R,t in rings:d=np.hypot(s_-x0,(z-z0)*.9)+.13*R*n(p.S('SurfaceImperfections008',k=2.6,i=int(R)))+.05*R*np.sin(np.arctan2(z-z0,s_-x0)*5+R);c=mix(c,.50*t*ga(d-R,2.2),(150,116,70));c=mix(c,.14*t*step(d,R,R*.5),(166,138,94))
  if i==1: # something was thrown at it once; it ran down and was washed out twice
   for x0,z0,l_,b in((338,970,210,3.4),(356,980,130,2.6),(318,985,90,2.2)):t=z0-z;c=mix(c,.36*ga(s_-x0-3*np.sin(z/37),b)*step(t,0,10)*step(t,l_,l_*.55),(150,116,74))
  if i==2: # mended tear, 60 mm: patch behind, zigzag thread over it
   x,y=s_-430,z-1180;t=np.radians(24);X,Y=x*np.cos(t)+y*np.sin(t),-x*np.sin(t)+y*np.cos(t);pt=step(np.abs(X),45,44)*step(np.abs(Y),24,23);c=mix(c,.22*pt,(212,212,206));hm+=.55*pt;zz=np.abs(((X/5)%2)-1)*9-4.5;k=ga(Y-zz,.75)*(np.abs(X)<31);c=mix(c,.8*k,(222,220,210));hm+=.5*k;k=ga(Y,.55)*(np.abs(X)<30);c=mix(c,.7*k,(96,92,84));o=np.maximum(np.abs(X)-41,np.abs(Y)-20);k=ga(o,.7)*(np.sin((X+Y)*1.9)>-.1);c=mix(c,.55*k,(120,116,106));hm-=.4*ga(o,1.)
  if i==3:k=ga(s_-(705+16*np.sin(z/19)+.02*(z-700)),.6)*(z>600)*(z<676);c=mix(c,.7*k,(214,212,202));hm+=.4*k # loose thread of the hem
  pl=step(spots(p,9,2.2,.035),0,.4)*sat(.4+f2);hm+=.3*pl;c=c*(1+.02*pl)[...,None];thin=(ga(z-Z1+9,4)+ga(z-Z2-9,4))*sat(.4+.6*f2);c=c*(1-.13*sat(thin))[...,None]
  gk=sat(p.crease*.4+.7*sat(.72-p.ao))*(.5+.5*q.film);c=mix(c,.30*gk,(104,97,86));c=mix(c,.12*sat(q.film*q.speck),(148,140,124));c=mix(c,.22*step(q.lint,.62,.9),(120,115,107))
 h=np.clip(.5+hm*p.s/7,0,1);return c,sat(r),m,h,s
def label(p,im,w,scan=8.):
 a=n(p.S('Fabric032','Color',scan,1));W,H=p.t['w'],p.t['h'];c=stamp(p,im,W,H)*(1+.05*a)[...,None];r=.82+.02*a;m=0*a;h=.5+.02*a;s=p.slope('Fabric032',scan,7.,1)
 if w:
  q=soil(p);c=mix(c,.16+.08*q.film,(150,138,114));o=np.minimum(np.minimum(p.u,W-p.u),np.minimum(p.v,H-p.v));c=mix(c,.45*np.exp(-o/.9),(112,102,86));c=mix(c,.25*sat(.2+.4*q.cloud),(178,172,156));return dirt(p,q,c,r,m,h,s)
 return c,r,m,h,s
LABEL_=label
def label(p,w):
 "Sewn care label: blue print on white tape, maker, article, washing signs."
 k=16;im=Image.new('RGB',(78*k,34*k),(214,214,208));d=ImageDraw.Draw(im);B=(44,58,108)
 T=lambda x,y,s,h,a='lm',f='arialbd.ttf':d.text((x*k,y*k),s,font=font(f,int(h*k)),fill=B,anchor=a)
 d.rectangle((3*k,3*k,18*k,18*k),outline=B,width=int(.9*k));T(10.5,10.5,'U',12,'mm');T(22,6.2,'ULTOR',8.2);T(22,12.8,'WARD SCREEN CURTAIN',4.1);T(22,17.1,'4 SECTION  FIRE RETARDANT',2.9,f='arial.ttf')
 d.line((3*k,20.8*k,75*k,20.8*k),fill=B,width=int(.4*k))
 for n,s in enumerate(('60','','','')): # tub, triangle, iron, circle
  x=6+n*11;y=27.4
  if n==0:d.line([(x*k-2*k,(y-3)*k),((x-1)*k,(y+3)*k),((x+6)*k,(y+3)*k),((x+7)*k,(y-3)*k)],fill=B,width=int(.5*k));T(x+2.5,y+.3,'60',3.6,'mm')
  if n==1:d.polygon([((x+3)*k,(y-3.4)*k),((x-1)*k,(y+3)*k),((x+7)*k,(y+3)*k)],outline=B,width=int(.5*k));d.line(((x-1)*k,(y-3)*k,(x+7)*k,(y+3.4)*k),fill=B,width=int(.5*k))
  if n==2:d.rectangle(((x-.5)*k,(y-3)*k,(x+6)*k,(y+3)*k),outline=B,width=int(.5*k));d.ellipse(((x+.2)*k,(y-2.5)*k,(x+5.3)*k,(y+2.5)*k),outline=B,width=int(.5*k))
  if n==3:d.ellipse(((x-.2)*k,(y-3)*k,(x+5.8)*k,(y+3)*k),outline=B,width=int(.5*k));T(x+2.8,y+.2,'P',4,'mm')
 T(74,27.4,'WS-4',4.2,'rm');im=im.filter(ImageFilter.GaussianBlur(.12*k));return LABEL_(p,im,w,11.)
def labelback(p,w):
 a=n(p.S('Fabric032','Color',11,1));c=full(p,(206,205,197))*(1+.05*a)[...,None];r=.85+.02*a
 if w:q=soil(p);c=mix(c,.2+.1*q.film,(150,138,114))
 return c,r,0*a,.5+.02*a,p.slope('Fabric032',11,7.,1)
def alu(p,w):
 c,r,m,h,s=metal(p,w,(200,200,198),'Metal009',7.,1.4,.27,.03,.12,0.,.4)
 return c,sat(r),m,h,s
def clip(p,w):
 c,r,m,h,s=plastic(p,w,(214,213,205),.42,relief=5.)
 if w:q=soil(p);c=mix(c,.16*sat(q.film+.6*sat(.8-p.ao)),(140,128,106))
 return c,sat(r),m,h,s
def clamp(p,w):
 "Gray moulded hinge clip."
 c,r,m,h,s=plastic(p,w,(138,140,142),.47,relief=2.6)
 if w:q=soil(p);f=n(p.S('SurfaceImperfections008',k=1.1,i=44));k=sat(p.crest)*sat(.5+.4*f);c=.45*c+.55*np.array((138,140,142))/255. if c.max()<=1.01 else .45*c+.55*np.array((138,140,142));c=mix(c,.3*k,(170,171,171));c=mix(c,.3*sat(.6*q.film*sat(1.15-p.ao)+.8*sat(.75-p.ao)),(92,85,74));r=r+.08*f+.12*sat(.8-p.ao)
 return c,sat(r),m,h,s
def enamel(p,w):
 if p.key.startswith('bead'):p.crease=p.crease*.25;p.ao=sat(.6+.4*p.ao) # painted-over weld, not a black ring
 c,r,m,h,s=coat(p,w,(190,193,186),1.1)
 if w:
  z=p.z;f=n(p.S('SurfaceImperfections008',k=1.1,i=90));top=sat(p.N[...,2])*(z>2250);sc_=sat(n(p.S('Scratches003',k=5,i=91))*.5)*top;c=mix(c,.7*sc_,(134,132,126)) # stacked against the wall hoop on hoop
  k=np.exp(-np.maximum(0,z-134)/26)*sat(.35+.5*f)*(z>134);c=mix(c,.65*sat(k),(110,72,44));r=r+.2*sat(k) # rust creeping up from the foot sleeve
  for z0 in(512.,609.,2030.,2127.):k=ga(z-z0,3.4)*sat(.4+.6*f)*(np.abs(p.N[...,2])<.5);c=mix(c,.55*k,(92,84,72));r=r-.05*k # ring worn by the hinge clips
  hand=ga(z-1290,170)*sat(.35+.5*f)*(np.abs(p.N[...,2])<.5);c=mix(c,.30*hand,(146,134,112));r=r-.09*hand
 return c,sat(r),m,h,s
def caster(p,w):
 c,r,m,h,s=plastic(p,w,(41,42,43),.56,relief=6.)
 if w:q=soil(p);k=step(spots(p,33,6,.12)+.8*p.crest,.1,.8);c=mix(c,.15*k,(92,91,88));r=r+.1*k;k=sat(.45*q.film+.5*sat(.85-p.ao)+.25*sat(p.N[...,2]));c=mix(c,.17*k,(108,102,92));r=r+.2*k;li=step(q.lint,.5,.85)*sat(1.1-p.ao);c=mix(c,.4*li,(150,144,132))
 return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
