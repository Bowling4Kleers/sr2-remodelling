"""python -X utf8 paint.py [sheet names] [clean] [worn]. Fire extinguisher case: cream enamel, clear acrylic pane in black rubber, chromed pull, red sticker."""
from math import pi
from pathlib import Path
from PIL import ImageFilter
_s=(Path.cwd().parents[1]/'AirSupply/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'air_paint','exec'))
cl=lambda p,k,i:n(p.S('SurfaceImperfections008',k=k,i=i))
CREAM=(214,209,184)
def lay_(p,im,x0,z0,W,H,on):
 "Printed or sprayed text on a flat front or back face, as a 0..1 mask. im is white on black."
 u,v=p.x-x0,p.z-z0;k=((u>0)&(u<W)&(v>0)&(v<H)&on).astype('f');return stamp(p,im,W,H,np.clip(u,0,W),np.clip(v,0,H))/255*k
def coat_(p,w,base,peel=1.):
 a=n(p.S('PaintedMetal014','Roughness',6,61));b=n(p.S('PaintedMetal010','Normal',3,60).mean(-1)) if 0 else a;c=full(p,base)*(1+.011*n(p.S('Metal041A','Color',5,62))+.009*a)[...,None];r=.40+.035*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.006*a;s=peel*(1.*p.slope('Plastic010',3,8.,64)+.5*p.slope('PaintedMetal014',6,5.,61));return c,r,m,h,s
def enamel(p,w):
 k0=p.key.split('/')[0];x,y,z=p.x,p.y,p.z;c,r,m,h,s=coat_(p,w,CREAM);fr_=p.N[...,1]<-.7;top=p.N[...,2]>.7;bot=p.N[...,2]<-.7;sd=np.abs(p.N[...,0])>.7
 seam=np.zeros(p.shape,'f')
 if k0=='case':
  seam=np.maximum(seam,(top|bot)*ga(np.abs(x)-202,.45));dg=np.minimum(np.abs((z-733)-(np.abs(x)-192)*.25),np.abs((24-z)-(np.abs(x)-192)));seam=np.maximum(seam,.55*fr_*ga(dg,.4)*step(np.abs(x),191.6,192.2)) # lap seams, ground mitres
  h=h-.30*seam+.10*(top|bot)*step(np.abs(x),203.5,202.6);ho=np.minimum(np.hypot(y-30,z-196),np.hypot(y-30,z-586));k=step(ho,2.7,2.4)*sd;c=mix(c,k,(26,24,22));h=h-.5*k;m=m*(1-k);r=r+.3*k;sp=np.minimum.reduce([np.hypot(np.abs(x)-209,y-q) for q in(-90,-30,30,90)]);h=h-.12*step(sp,3.4,2.6)*(top|bot)
 if k0=='hinge':seam=ga(((z-26)/25.)%1-.5,.012)*1.;seam=np.maximum(seam,ga((((z-26)/25.)%1-.5)*25,.45));h=h-.45*seam
 if not w:return c,sat(r),m,h,s
 q=soil(p);f=cl(p,1.2,81);f2=cl(p,3.2,22);ye=sat(.5+.3*f+.12*q.cloud);c=c*(1-ye[...,None]*np.array([.03,.05,.11],'f'))*(1+.02*q.cloud)[...,None]
 # chips: right edge where the door is pulled, lower corners knocked by trolleys, hinge edge flaking
 b=.85*p.crest*(.5+.45*f2);knock=np.zeros(p.shape,'f')
 for X,Z,R in((214,30,26),(190,60,16),(-214,8,20),(192,452,10),(192,300,15),(214,560,12),(-120,2,14),(60,738,18)):knock=np.maximum(knock,step(np.hypot(x-X,(z-Z)*.8)+3.*f2,R,R*.45))
 b=b+.62*knock*sat(p.crest*1.4+.18+.25*f2);b=b+(.35*seam*sat(.3+.7*f2) if k0=='hinge' else 0);c,r,m,h=chipped(p,q,c,r,m,h,b,.35*step(z,140,20)-.15,3.,(156,152,140))
 # rust out of the lower seams and hinge, drawn down in short runs
 k=(seam*bot+(.7*(1-bot)*step(z,5,0)+.5*bot*sat(p.crest+p.crease))*sat(.2+.6*f2))*sat(.55+.6*f);c=mix(c,.75*sat(k),(112,66,36));r=r+.2*sat(k)
 if k0=='hinge':k=seam*sat(.35+.6*f);c=mix(c,.8*k,(86,54,34));r=r+.2*k
 # hands: grey cloud beside the pull and along the right rail, fading up and down
 g=np.exp(-((x-184)/22)**2-((z-372)/88)**2)+.6*np.exp(-((x-200)/14)**2-((z-300)/170)**2);k=sat(g*(.62+.35*q.film+.16*f2));c=mix(c,.62*k,(108,94,74));r=r+.10*k;pr=sat(p.S('Fingerprints002',k=6,i=7)*1.4)*sat(g*1.3);c=mix(c,.4*pr,(84,72,56));r=r-.06*pr
 # shoe-black arcs and long marks low on the front and sides, wiped streaks
 L_=(x if fr_.mean()>.4 else y);k=arcs(p,L_,z-60,13+int(sd.mean()>.5),9,200,60,(15,80),(.3,1.5),.6)*(1-top);c=mix(c,.42*k,(52,49,45));r=r-.02*k;k=arcs(p,L_,z-370,23,40,210,360,(16,150),(.25,.9),.9);c=mix(c,.3*k,(142,132,110));r=r+.08*k
 dr=n(cv.GaussianBlur(np.random.default_rng(6).standard_normal(p.shape,dtype='f'),(0,0),sigmaX=max(.5,2.2*p.s),sigmaY=max(1,34*p.s)));k=.6*sat(step(dr,.9,2.1)*step(z,739,560)*sat(.35+.5*q.film))*(1-top)*(1-bot);c=mix(c,.34*k,(120,104,74))
 # dust and rings on top, dirt line where the case meets the wall
 if top.any():k=top*sat(.62+.4*q.film+.1*f2);c=mix(c,.58*k,(128,119,101));r=r+.35*k;t=top*(1-step(np.hypot((x-70)*.9,(y+20)*1.1)+7*f,52,38))*0+top*step(np.hypot((x-90)*.5,y+40)+5*f,40,30);c=mix(c,.35*t,(196,190,168))
 k=step(y,122,133)*(1-fr_)*sat(.55+.5*q.film);c=mix(c,.6*k,(84,75,60));r=r+.2*k
 if fr_.mean()>.5 and k0=='door':
  k=(ga(z-93,3.5)*step(z,87,90)+0)*0+step(z,84,90)*step(np.abs(x),166,163)*sat(.5+.6*q.film);c=mix(c,.5*k,(104,94,76))
 k=sat(p.crease*.9)*sat(.45+.6*q.film);c=mix(c,.7*k,(60,52,41));r=r+.2*k;return dirt(p,q,c,sat(r),sat(m),h,s)
def inner(p,w):
 x,y,z=p.x,p.y,p.z;c,r,m,h,s=coat_(p,w,(206,201,178),.9);back=(p.N[...,1]<-.7)&(y>120);fl=p.N[...,2]>.7;lf=p.N[...,0]>.7
 if back.mean()>.5:
  k=22;im=Image.new('L',(96*k,40*k),0);d=ImageDraw.Draw(im);T_=lambda yy,t,s_,f='arialbd.ttf':d.text((2*k,yy*k),t,font=font(f,int(s_*k)),fill=255,anchor='lm');T_(8,'ULTOR',13);T_(18,'EXTINGUISHER CASE  MODEL 1013',4.6);T_(25,'FOR 5 LB TO 10 LB UNITS.  FASTEN TO A SOLID WALL',3.1,'arial.ttf');T_(30,'WITH FOUR NO. 10 SCREWS.',3.1,'arial.ttf');T_(36,'INSPECT CONTENTS MONTHLY',3.6);T=lay_(p,im,-122,676,96,40,back);c=mix(c,.85*T,(48,48,47));r=r+.05*T
 if not w:return c,sat(r),m,h,s
 q=soil(p);f=cl(p,1.2,81);f2=cl(p,3.,22);c=c*(1-sat(.45+.3*f)[...,None]*np.array([.03,.05,.1],'f'))*(1+.025*q.cloud)[...,None]
 b=.55*p.crest*(.4+.5*f2)
 if back.mean()>.5: # round the wall screws, and two bright scrapes where the bottle's valve and foot touch
  sc_=np.minimum.reduce([np.hypot(x-a,z-b_) for a in(-150,150) for b_ in(150,676)]);b=b+.5*ga(sc_-11,3.)*sat(.3+.6*f2);k=ga(sc_-10,2.6)*sat(.4+.6*q.film);c=mix(c,.6*k,(112,74,44))
  k=arcs(p,x-10,z-230,41,26,110,130,(10,90),(.5,2.4),.25);c=mix(c,.55*k,(150,60,52));h=h-.03*k;k=arcs(p,x+120,z-280,43,16,50,150,(20,120),(.8,3.),1.5);c=mix(c,.55*k,(58,56,53))
  k=np.exp(-((z-90)/16)**2)*sat(.5+.5*q.film);c=mix(c,.55*k,(112,100,80))
 if lf.mean()>.5:k=arcs(p,z-270,y+10,47,20,170,60,(20,110),(.4,1.8),.3);c=mix(c,.42*k,(56,54,52));r=r-.03*k # horn rubs here
 if fl.mean()>.5:k=sat(.5+.4*q.film+.15*f);e=np.maximum(np.abs(x-6)-150,np.abs(y-10)-90);k=k*step(e,-6,3);c=mix(c,.6*k,(124,114,96));r=r+.35*k;k=ga(e-1.5,2.4)*sat(.6+.4*q.film);c=mix(c,.5*k,(78,68,54))
 c,r,m,h=chipped(p,q,c,r,m,h,b,.1,2.6,(150,147,136));k=sat(p.crease)*sat(.45+.6*q.film);c=mix(c,.7*k,(70,61,48));r=r+.2*k;return dirt(p,q,c,sat(r),sat(m),h,s)
def rubber(p,w):
 c,r,m,h,s=rubberlike(p,w,(36,35,34),1.);x,y,z=p.x,p.y,p.z
 if p.key.startswith('mat'):
  t=p.N[...,2]>.7;k=.5+.5*np.sin(2*pi*(x*.9986-y*.05)/6.);h=h+.4*k*t*step(np.abs(x-6),146,144);c=c*(1+.10*(k-.5))[...,None]
  if w:q=soil(p);f=cl(p,1.6,21);R=np.hypot(x-1,y-22);e=t*(1-step(R,113,108))*sat(.55+.5*q.film);c=mix(c,.62*e,(124,115,98));r=r+.12*e;k=ga(R-103,7)*t*sat(.4+.5*f);c=mix(c,.5*k,(150,54,46));k=t*(1-k)*sat(.4*q.film);c=mix(c,.3*k,(104,96,82))
  return c,sat(r),m,h,s
 j=ga(x-4,.7)*step(z,100,96);c=mix(c,j,(12,12,12));h=h-.6*j
 if w:
  q=soil(p);f=cl(p,2.,21);k=sat(.22+.45*q.film+.2*f)*step(z,560,100);c=mix(c,.5*k,(112,106,94));r=r+.1*k;k=step(z,99,92)*sat(.6+.4*q.film);c=mix(c,.55*k,(128,118,100));k=sat(ga(np.hypot(np.abs(x)-162,z-(716 if 1 else 0)),14))*sat(.5+.5*f);c=mix(c,.4*k,(128,124,114))
 return c,sat(r),m,h,s
def chrome(p,w):
 c,r,m,h,s=metal(p,w,(180,179,173),'Metal049B',5.,1.6,.18,.05,.3,.6,.5)
 if w:
  q=soil(p);f=cl(p,3.,31);z=p.z;k=ga(z-370,40)*sat(p.crest*1.3+.12)*sat(.6+.5*f);c=mix(c,.8*k,(186,150,88));r=r+.05*k;k=sat(.16+.4*q.film+.25*f);c=mix(c,.42*k,(116,105,86));r=r+.2*k;m=m*(1-.2*k);k=step(spots(p,21,1.2,.05),-.1,.4)*step(z,345,322)*sat(.6+.5*f);c=mix(c,.85*k,(104,64,38));m=m*(1-.7*k);r=r+.3*k;h=h-.06*k;k=sat(p.crease)*.9;c=mix(c,.7*k,(56,48,37));m=m*(1-.6*k);r=r+.25*k
 return c,sat(r),sat(m),h,s
def zinc(p,w):return metal(p,w,(158,157,150),'Metal041A',5.,2.2,.40,.06,.5,1.4,.8)
def roller(p,w):return plastic(p,w,(58,57,54),.45,relief=6.)
def pane(p,w):
 "Acrylic: nearly invisible in the middle, dull and scratched where hands and cloths reach."
 x,z=p.x,p.z;c=full(p,(206,212,206));al=np.full(p.shape,.045,'f');r=np.full(p.shape,.06,'f');h=np.full(p.shape,.5,'f')+.004*cl(p,.4,2);s=np.zeros((*p.shape,2),'f');e=np.minimum(161-np.abs(x),np.minimum(z-93,716-z))
 if w:
  q=soil(p);f=cl(p,1.,9);f2=cl(p,3.,10)
  for sd,cx,cz,N_,wd in((3,40,330,46,(.12,.45)),(5,-40,560,30,(.1,.4)),(7,20,180,34,(.12,.6))):k=arcs(p,x-cx,z-cz,sd,N_,130,120,(30,190),wd,.5);al=al+.26*k;r=r+.12*k;c=mix(c,.5*k,(226,226,216))
  k=np.exp(-np.maximum(e,0)/9.)*sat(.5+.5*q.film+.15*f);c=mix(c,k,(150,138,112));al=al+.30*k;r=r+.4*k;k=np.exp(-np.maximum(z-93,0)/34.)*sat(.45+.5*q.film);c=mix(c,.8*k,(150,138,112));al=al+.20*k;r=r+.3*k
  k=sat(.22+.35*q.film+.14*f2);al=al+.06*k;r=r+.12*k;c=mix(c,.5*k,(168,158,130));g=np.exp(-((x-118)/46)**2-((z-380)/110)**2);k=sat(p.S('Fingerprints002',k=5,i=7)*1.5)*sat(g*1.4);al=al+.26*k;r=r+.35*k;c=mix(c,.6*k,(196,190,172));k=g*sat(.3+.5*q.film);al=al+.12*k;r=r+.2*k
  # crack running in from the upper left corner, with a short branch
  t=np.clip(((x+161)*.62+(716-z)*.78)/58,0,1);d=np.abs((x+161)*.78-(716-z)*.62+3.4*np.sin(t*3.1)+.25*np.sin(t*23));k=ga(d,.28)*step(t,.99,.9);u=np.clip((x+140)/26,0,1);d2=np.abs((716-z)-25-9*u*u+.2*np.sin(u*19));k=np.maximum(k,.8*ga(d2,.24)*step(np.abs(u-.5),.5,.42));al=al+.75*k;c=mix(c,k,(228,232,226));r=r+.2*k;h=h-.3*k;s[...,0]+=.4*ga(d-.8,.5)*step(t,.99,.9)
  # old tape mark
  k=step(np.maximum(np.abs(x+96)-24,np.abs(z-452)-9)+1.3*f,1,-.6)*sat(.5+.4*f2);al=al+.20*k;c=mix(c,.7*k,(178,152,98));r=r+.4*k
 return c,sat(r),np.zeros(p.shape,'f'),h,s,sat(al)
def pane_in(p,w):c=full(p,(196,200,190));k=sat(.4+.4*soil(p).film) if w else 0*p.x;return c,.12+.3*k,np.zeros(p.shape,'f'),.5+.004*cl(p,.4,3),np.zeros((*p.shape,2),'f'),sat(.02+.07*k)
def sign(p,w):
 k=16;W,H=200,66;R_=(170,34,32);WH_=(228,226,217);im=Image.new('RGB',(W*k,H*k),R_);d=ImageDraw.Draw(im);B='arialbd.ttf';T=lambda x,y,t,s_,f=B:d.text((x*k,y*k),t,font=font(f,int(s_*k)),fill=WH_,anchor='mm')
 T(76,13,'FIRE',20,'ARIALNB.TTF');T(76,31.6,'EXTINGUISHER',21,'ARIALNB.TTF');d.line((8*k,43*k,150*k,43*k),fill=WH_,width=int(.9*k));T(79,52.6,'In Case Of Fire Break Glass',11,'ARIALNB.TTF');d.line((168*k,56.4*k,192*k,56.4*k),fill=WH_,width=int(.9*k))
 E=lambda *q,**a:d.polygon([(x*k,y*k) for x,y in q],**a);d.rounded_rectangle((171*k,24*k,187*k,56*k),5*k,fill=WH_);d.rectangle((176*k,18*k,182*k,25*k),fill=WH_);E((174,16),(190,11),(191,13),(182,19),(176,19),fill=WH_);d.arc((160*k,14*k,180*k,42*k),170,285,fill=WH_,width=int(2.2*k));E((159,30),(162.6,30),(164.4,43),(157.4,43),fill=WH_);d.rounded_rectangle((174*k,33*k,184*k,45*k),1*k,fill=R_)
 c=stamp(p,im,200.,66.);al=np.ones(p.shape,'f');r=np.full(p.shape,.34,'f');h=np.full(p.shape,.5,'f')+.01*cl(p,2.,4);s=p.slope('Paper004',7,2.,95)
 if w:
  q=soil(p);f=cl(p,2.,5);u,v=p.u,p.v;c=c*np.array([1.02,1.0,.95],'f')*.94+np.array([14,12,10],'f');c=c*(1+.04*q.cloud)[...,None];k=arcs(p,u-100,v-33,9,20,100,33,(12,90),(.2,.8),.5);c=mix(c,.6*k,(206,150,140));h=h-.04*k;e=np.minimum(np.minimum(u,200-u),np.minimum(v,66-v));k=np.exp(-np.maximum(e,0)/1.4)*sat(.4+q.film);c=mix(c,.6*k,(92,72,56));r=r+.2*k
  dc=u+v*.9+1.6*f;t=step(dc,13,12.4);al=al*(1-.86*t);c=mix(c,t,(176,156,120));k=ga(dc-14.4,1.4);c=mix(c,.85*k,(226,220,206));h=h+.12*k;t=ga((v-52+.16*(u-60)),.7)*step(np.abs(u-74),34,30)*sat(.6+.6*f);c=mix(c,.9*t,(214,206,190));h=h-.05*t;k=step(v,20,0)*sat(.3+.5*q.film);c=mix(c,.35*k,(120,96,74));r=r+.15*k
 return c,sat(r),np.zeros(p.shape,'f'),h,s,sat(al)
if __name__=='__main__':run(globals())
