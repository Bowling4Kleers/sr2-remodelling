"""python -X utf8 paint.py [sheet names] [clean] [worn]. Alarm horn: brick red enamel over a grainy casting, faded and dusty on top, grimy inside the mouths, chipped to grey zinc on lips and edges; grey wall box, foil label."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'AirSupply/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'air_paint','exec'))
ZM=7.5
def along_horn(p):
 "Distance along the horn this piece belongs to, height from its middle, sideways place."
 s=1. if p.x.mean()>0 else -1.;return (s*p.x-p.y)/np.sqrt(2),p.z-ZM,(s*p.x+p.y)/np.sqrt(2)+18
RED=(109,45,36)
def cast_red(p,w):
 "Sprayed enamel (99,47,39 in the game with its grime) on die-cast metal: the grain of the casting shows through."
 a=n(p.S('PaintedMetal014','Roughness',5,61));b1=n(p.S('SurfaceImperfections016',k=2.2,i=5));c=full(p,RED)*(1+.02*a+.025*b1)[...,None];r=.48+.045*a+.02*b1;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.012*a;s=1.*p.slope('Plastic010',4,20.,64)+.6*p.slope('PaintedMetal014',7,5.,61);return c,r,m,h,s
def aged(p,w,c,r,m,h,s,lipk=0.,chipk=0.,topk=1.):
 q=soil(p);f=cl(p,2.,81);f2=cl(p,6.,22);up=sat(p.N[...,2]);dn=sat(-p.N[...,2])
 # sun and lamp fading toward pink brown, mostly on faces that look up and out
 k=sat(.16+.30*up+.16*f+.10*sat(-p.N[...,1]));c=mix(c,.42*k,(150,98,84));r=r+.10*k
 # olive film the game lays over it, in clouds
 k=sat(.22+.24*q.film+.18*q.cloud+.12*f);c=mix(c,.42*k,(74,60,42));r=r+.08*k
 c,r,m,h=chipped(p,q,c,r,m,h,1.25*p.crest*(.5+.45*q.cloud)+lipk+chipk,-.75,4.2,(150,149,142))
 # settled dust, thick on top because nobody reaches up here, with wiped and dropped-off patches
 k=up**1.5*sat(.42+.40*q.film+.22*f-.35*step(f2,.7,1.4))*topk;c=mix(c,.62*k,(142,131,114));r=r+.30*k;h=h+.03*k;s=s*(1-.35*k)[...,None]
 k=sat(p.crease*1.2)*sat(.5+.5*q.film);c=mix(c,.70*k,(52,42,33));r=r+.15*k
 return q,f,f2,c,r,m,h,s
def runs(p,c,r,X,Z,pts,col=(98,58,34),on=1.):
 "Rust and dirty water that ran down from a point: X sideways, Z height."
 g=np.random.default_rng(5);w1=cl(p,3.,33)
 for x0,z0,l,b,a in pts:
  t=z0-Z;k=ga(X-x0-1.6*w1*sat(t/60),b*(1+.3*w1))*step(t,0,5)*np.exp(-np.maximum(t,0)/l)*a*on;c=mix(c,sat(k),col);r=r+.1*k
 return c,r
def red(p,w):
 c,r,m,h,s=cast_red(p,w);k0=p.key.split('/')[0];pc=p.key.split('/')[-1];d,z,u=along_horn(p);horn_=k0.startswith('horn');box_=k0=='housing'
 if horn_ and pc.startswith('out'): # parting line of the die along top and bottom middle
  k=ga(u,.55)*(np.abs(p.N[...,2])>.55);h=h+.10*k;c=c*(1+.05*k)[...,None]
 if k0=='cap':
  im=Image.new('L',(1000,300),0);dr=ImageDraw.Draw(im);dr.text((500,112),'HEN08',font=font('rockb.ttf' if Path(FONT+'rockb.ttf').exists() else 'georgiab.ttf',170),fill=255,anchor='mm');dr.text((500,238),'SECURITY',font=font('arialbd.ttf',74),fill=255,anchor='mm')
  t=stamp(p,im,66.,19.8,np.clip(p.z-ZM+33,0,66),np.clip(-p.x+9.9,0,19.8))/255*(p.N[...,1]<-.6)*(np.abs(p.z-ZM)<32.8)*(np.abs(p.x)<9.8);h=h+.30*t # letters stand on the casting
 if not w:return c,sat(r),m,h,s
 lp=0.;ck=0.
 if horn_:e=np.exp(-np.maximum(396-d,0)/5);lp=.34*e*sat(.5+.5*cl(p,3.,14))+.10*step(d,330,400)
 if horn_ and pc.startswith('lip'):lp=.36
 if box_:ck=.26*step(np.abs(p.x),134,150)
 if k0.startswith('plug'):ck=.05
 q,f,f2,c,r,m,h,s=aged(p,w,c,r,m,h,s,lp,ck)
 if k0=='cap':k=t*sat(.55+.4*q.cloud);c=mix(c,.55*k,(158,148,134));r=r-.08*k
 if horn_ and pc.startswith('out'):
  k=arcs(p,u,d-290,int(p.seed%97),26,130,110,(12,120),(.3,1.6),1.1);c=mix(c,.55*k,(170,140,126));h=h-.05*k;r=r+.06*k # ladder and pole scrapes
  k=arcs(p,u,d-300,int(p.seed%89)+3,9,130,90,(20,90),(1.2,4.),.9)*(np.abs(p.N[...,2])<.8);c=mix(c,.45*k,(46,36,30))
  k=sat(-p.N[...,2])*sat(.25+.5*q.film);c=mix(c,.35*k,(58,42,32))
 if horn_ and pc.startswith('lip'):
  k=arcs(p,u,z,17,60,140,140,(6,46),(.3,1.4),1.5);c=mix(c,.6*k,(168,140,126));h=h-.05*k
  k=np.exp(-((z+134)/16)**2)*sat(.35+.6*q.film+.2*f);c=mix(c,.5*k,(66,52,38));r=r+.12*k
  c,r=runs(p,c,r,u,z,[(-62,128,40,2.2,.6),(37,130,64,3.,.55),(96,127,30,1.8,.6)],(78,56,38))
 if horn_ or k0.startswith(('flange','plug','web')):c=c*(1-.18*sat(.8-p.ao))[...,None]
 if k0.startswith('flange'):
  pts=[(x,zz,30,2.,.75) for x,zz in((-54,-49),(54,-49),(54,49),(-54,49))];c,r=runs(p,c,r,u,z,pts)
  for x,zz,*_ in pts:R=np.hypot(u-x,z-zz);k=step(R,7.6,6.2)*sat(.6+.4*f);c=mix(c,.7*k,(92,60,42));m=m+.2*k;k=ga(R-7.,.8);c=mix(c,.5*k,(48,38,30))
 if box_:
  X=p.x;fr=step(-p.N[...,1],.4,.6);c,r=runs(p,c,r,X,z+ZM,[(-104,46,60,3.,.5),(112,30,70,3.4,.5),(-38,84,50,2.4,.45),(22,80,46,2.,.5)],(86,56,36),fr)
  up=step(p.N[...,2],.6,.9);k=arcs(p,X,p.y+95,41,40,150,85,(20,130),(.4,2.4),1.4)*up;c=mix(c,.5*k,(108,70,58));r=r-.08*k # finger wipes in the dust
  dn=step(-p.N[...,2],.6,.9);R=np.hypot(X+62,p.y+96);k=ga(R-8.5,2.4)*dn;c=mix(c,.5*k,(150,132,118));k=sat(np.exp(-np.abs(np.maximum(np.abs(X-26)-38,np.abs(p.y+92)-19)-.4)/.9))*dn;c=mix(c,.5*k,(60,48,38))
  k=arcs(p,X,p.y+95,43,34,140,80,(8,70),(.3,1.3),1.4)*dn;c=mix(c,.5*k,(164,136,122));h=h-.04*k
 q.grime=q.grime*.8;return dirt(p,q,c,sat(r),sat(m),h,s,(52,42,32),(136,126,110))
def inner(p,w):
 "Inside of the flare: darker toward the throat, dust bank on the lower side, a cobweb line or two."
 c,r,m,h,s=cast_red(p,w);d,z,u=along_horn(p)
 if not w:return c,sat(r),m,h,s
 ed=np.exp(-np.maximum(398-d,0)/6);q,f,f2,c,r,m,h,s=aged(p,w,c,r,m,h,s,.30*ed*sat(.5+.5*cl(p,2.,81)),0.,1.1)
 k=sat((330-d)/130)*sat(.5+.4*q.film+.2*f);c=mix(c,.62*k,(40,32,26));r=r+.15*k
 up=sat(p.N[...,2]);k=up*np.exp(-((d-300)/60)**2)*sat(.35+.6*q.film*q.speck+.35*f);c=mix(c,.55*k,(148,136,118));r=r+.2*k;h=h+.05*k
 k=arcs(p,u,d-310,23,20,100,70,(10,60),(.3,1.1),1.2);c=mix(c,.45*k,(158,124,110));h=h-.04*k
 k=sat(-p.N[...,2])*np.exp(-((d-355)/50)**2);c,r=mix(c,.2*k*sat(.4+f),(96,70,48)),r
 return dirt(p,q,c,sat(r),sat(m),h,s,(44,36,28),(140,130,114))
def plate(p,w):
 "Pressed steel throat plate, painted with the horn, rusting at the slot ends."
 c,r,m,h,s=cast_red(p,w);c=c*.72;d,z,u=along_horn(p)
 for a in(28.5,39.):
  for x,y,W2,H2 in((0,a,a-7,2.5),(0,-a,a-7,2.5),(a,0,2.5,a-7),(-a,0,2.5,a-7)):
   e=np.maximum(np.abs(u-x)-W2,np.abs(z-y)-H2);c=mix(c,.92*step(e,.3,-.3),(20,18,17)) # dark where the far levels have no real slot
   if w:k=np.exp(-np.maximum(e,0)/1.2)*sat(.4+.6*cl(p,4.,9));c=mix(c,.7*k,(94,56,34));r=r+.1*k
 if w:q=soil(p);k=sat(.35+.5*q.film+.2*q.cloud);c=mix(c,.5*k,(44,37,30));r=r+.2*k
 return c,sat(r),m,h,s
def grey(p,w):
 "Cast wall box in its own grey enamel, wall paint brushed over its rear edge."
 c,r,m,h,s=paintc(p,w,(134,137,134));s=s+1.*p.slope('Plastic010',4,10.,64);X=p.x;Z=p.z-ZM;back=-p.y
 if not w:return c,r,m,h,s
 q=soil(p);f=cl(p,3.,81);t=step(back+1.6*cl(p,7.,22)+1.1*f,7.,4.6);c=mix(c,.9*t,(176,176,163));r=r*(1-t)+.62*t;h=h+.08*t
 c,r,m,h=chipped(p,q,c,r,m,h,1.1*p.crest*(.5+.45*q.cloud),-.4,3.2,(150,149,142));k=sat(p.N[...,2])*sat(.5+.5*q.film);c=mix(c,.55*k,(138,128,112));r=r+.2*k
 k=sat(-p.N[...,2])*sat(.3+.5*q.film);c=mix(c,.4*k,(82,72,58));k=sat(p.crease)*.8;c=mix(c,.7*k,(56,49,40))
 k=arcs(p,X,back-10,19,18,100,10,(5,40),(.3,1.2),.5);c=mix(c,.5*k,(78,76,70));return dirt(p,q,c,sat(r),sat(m),h,s)
def rubber(p,w):return rubberlike(p,w,(40,39,38))
def label(p,w):
 "Foil rating label, wording after the photographed Edwards and Federal labels, the game's own security firm."
 k=14;W_,H_=76,38;im=Image.new('RGB',(W_*k,H_*k),(176,176,170));d=ImageDraw.Draw(im);A=lambda q,b=1:font('arialbd.ttf' if b else 'arial.ttf',int(q*k));I=(34,34,36)
 d.rounded_rectangle((.8*k,.8*k,(W_-.8)*k,(H_-.8)*k),2*k,outline=I,width=int(.3*k));d.rounded_rectangle((3*k,2.8*k,45*k,10.2*k),1.*k,fill=(138,34,28));d.text((24*k,6.4*k),'HEN08 security',font=font('rockb.ttf' if Path(FONT+'rockb.ttf').exists() else 'georgiab.ttf',int(4.9*k)),fill=(224,218,206),anchor='mm')
 d.text((73*k,6.6*k),'872-2P',font=A(5.),fill=I,anchor='rm')
 for i,(a,b) in enumerate((('AUDIBLE SIGNAL','VIBRATING HORN, DOUBLE PROJECTOR'),('VOLTS','120 AC   60 Hz'),('AMPS','0.13'),('SERIES','B4     DATE  06 02'))):y=(14.2+4.1*i)*k;d.text((3.4*k,y),a,font=A(2.1),fill=I,anchor='lm');d.text((25*k,y),b,font=A(2.3,0),fill=I,anchor='lm');d.line((3*k,y+2.*k,73*k,y+2.*k),fill=(110,110,106),width=int(.12*k))
 d.text((3.4*k,31.6*k),'CAUTION: DISCONNECT SUPPLY BEFORE OPENING.  FOR GENERAL SIGNALING USE.',font=A(1.62),fill=(150,32,26),anchor='lm');d.text((3.4*k,34.8*k),'VOLUME: TURN SCREW IN HOLE AT LEFT',font=A(1.55,0),fill=I,anchor='lm')
 c,r,m,h,s=metal(p,w,(176,175,170),'Metal009',7.,1.,.33,.05,.25,0.,.5);u=p.x-26+W_/2;v=H_/2-(-p.y-92);t=stamp(p,im,W_,H_,np.clip(u,0,W_),np.clip(-p.y-92+H_/2,0,H_));q_=t/np.array([176,176,170],'f');ink=sat(1.05-q_.min(-1));c=c*(1-ink[...,None])+t*ink[...,None];m=m*(1-ink);r=r+.10*ink
 if w:
  q=soil(p);f=cl(p,3.,9);e=np.minimum(np.minimum(u,W_-u),np.minimum(v,H_-v));k=sat(.30+.45*q.film+.15*f);c=mix(c,.38*k,(112,94,68));r=r+.16*k;m=m*(1-.4*k);k=ga(np.maximum(e,0),1.1)*sat(.5+.5*q.film);c=mix(c,.7*k,(70,56,42));m=m*(1-.6*k)
  k=step(np.hypot(u-74,v-37)+1.6*f,8,6.4);c=mix(c,.9*k,(104,84,66));m=m*(1-.8*k);r=r+.3*k # corner torn off, old glue
  k=arcs(p,p.x-26,p.y+92,7,24,40,20,(4,30),(.12,.5),.7);c=mix(c,.7*k,(196,192,182));h=h-.05*k;k=step(u+1.2*f,4.4,2.2)*sat(.6+.5*q.speck);c=mix(c,.6*k,(119,55,45));m=m*(1-.6*k) # red overspray
 return c,sat(r),sat(m),h,s
if __name__=='__main__':run(globals())
