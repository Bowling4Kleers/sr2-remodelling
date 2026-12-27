"""Shared paint of the ward's steel cabinets: brushed-over white enamel, grey fronts, brown pulls, laminate counter. The model's own paint.py sets PULLS [(x, z, upright)], TOPZ and BASE (stands on the floor)."""
from math import pi
_s=(Path.cwd().parents[1]/'AirSupply/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'air_paint','exec'))
A_=lambda q,b=1:font('arialbd.ttf' if b else 'arial.ttf',int(q))
HAND=lambda q:font('segoeprb.ttf' if Path(FONT+'segoeprb.ttf').exists() else 'comicbd.ttf',int(q))
def arcs(p,x,y,seed,n_,W_,H_,L,b,ang=.5):
 "Same marks as the shared helper, but each one is only worked out where it crosses this piece."
 g=np.random.default_rng(seed);k=np.zeros(p.shape,'f');F=8;sx,sy=x[::F,::F],y[::F,::F];x0a,x1a,y0a,y1a=sx.min(),sx.max(),sy.min(),sy.max();hit=False
 for _ in range(n_):
  x0,y0,l,w,an,cu,t=g.uniform(-W_,W_),g.uniform(-H_,H_),g.uniform(*L),g.uniform(*b),g.normal(0,ang),g.normal(0,.0012),g.uniform(.3,1.);R=l*.55+4*w+abs(cu)*l*l*.3+3*F/max(p.s,.3)
  if x0+R<x0a or x0-R>x1a or y0+R<y0a or y0-R>y1a:continue
  o=(np.abs(sx-x0)<R)&(np.abs(sy-y0)<R);r_=np.flatnonzero(o.any(1));c_=np.flatnonzero(o.any(0))
  if not len(r_):continue
  B=np.s_[max(0,(r_[0]-1)*F):(r_[-1]+2)*F,max(0,(c_[0]-1)*F):(c_[-1]+2)*F];X,Y=x[B],y[B];u=(X-x0)*np.cos(an)+(Y-y0)*np.sin(an);v=-(X-x0)*np.sin(an)+(Y-y0)*np.cos(an)-cu*u*u;k[B]=np.maximum(k[B],t*ga(v,w)*step(np.abs(u),l*.5,l*.3));hit=True
 return k*sat(.45+.4*cl(p,2.2,seed)) if hit else k
def enamel_(p,w,base,relief=9.):
 a=n(p.S('PaintedMetal014','Roughness',6,61));b=n(p.S('SurfaceImperfections016',k=1.1,i=5));c=full(p,base)*(1+.006*n(p.S('Metal041A','Color',5,62))+.006*a+.006*b)[...,None];return c,.31+.036*a+.036*b,np.zeros(p.shape,'f'),np.full(p.shape,.5,'f')+.006*a,p.slope('Plastic013B',9,relief,64)+.5*p.slope('PaintedMetal014',4,6.,65)
def panel(p,w,base,fr):
 """fr: this is a door or drawer front. Everything is laid out in the room's own millimetres so marks run on over neighbouring pieces."""
 c,r,m,h,s=enamel_(p,w,base);x,y,z=p.x,p.y,p.z;N=p.N;front=step(-N[...,1],.6,.9);side=step(np.abs(N[...,0]),.6,.9);k0=p.key.split('/')[0]
 if not fr: # ground weld where a rail meets a stile, spot welds along the end panel
  if k0.startswith('rail'):e=np.minimum(p.u,p.t['w']-p.u);k=ga(e-1.2,1.6);h=h+.05*k*np.sin(z*1.1);
  if k0.startswith('stile') and p.t['w']>300:
   e=ga(((z-60)%150)-75,3.2)*np.maximum(ga(y+288,3.2),ga(y-286,3.2))*side;h=h-.55*e;c=c*(1-.10*e)[...,None]
 if not w:return c,sat(r),m,h,s
 q=soil(p);f0,f1,f2=cl(p,.45,20),cl(p,.8,21),cl(p,1.6,22);c=c*(1+.012*q.cloud+.012*f0)[...,None]
 k=sat(.55+.22*f0);c=mix(c,.22*k,(176,168,146));r=r+.05*k # smoke and age
 k=sat(cl(p,.33,33)-.35)*(front+side);c=mix(c,.22*k,(150,140,120)) # a few broad wiped smears
 u=x*front+y*side
 run=ga(((u+1.6*np.sin(z/240)+.7*np.sin(z/47))%211)-86,2.2)*sat(-.25+.9*cl(p,.45,31))+.5*ga(((u+.9*np.sin(z/110))%83)-30,1.2)*sat(-.45+.9*cl(p,.5,32));run=run*(front+side)*sat((z-120)/300)*(TOPZ-z<620);c=mix(c,.34*sat(run),(138,122,94));r=r+.14*sat(run)
 k=np.exp(-np.maximum(TOPZ-z,0)/(26 if BASE else 40))*sat(.35+.6*f2)*(front+side)*(0 if fr else 1);c=mix(c,.40*k,(120,106,84));r=r+.08*k # grime under the top edge
 bias=np.zeros(p.shape,'f');rust=np.full(p.shape,.05,'f')
 if BASE:
  lo=np.exp(-np.maximum(z-10,0)/52);k=lo*sat(.45+.5*f2)*(front+side);c=mix(c,.62*k,(108,94,72));r=r+.2*k # mop water
  k=ga(z-(74+9*f1),3.2)*sat(.2+.7*f2)*(front+side);c=mix(c,.42*k,(112,96,70))
  k=arcs(p,u,z-110,41,46,1900,120,(30,210),(.6,2.8),.10)*(front+side);c=mix(c,.72*sat(k*1.2),(46,43,40));r=r+.12*k # shoes
  k=arcs(p,u,z-430,42,26,1900,360,(60,420),(.4,1.2),.06)*(front+side);c=mix(c,.5*k,(104,101,95));h=h-.06*k # trolleys pushed along
  bias=bias+.55*np.exp(-np.maximum(z-10,0)/22)*sat(.1+.8*f2);rust=rust+1.1*np.exp(-np.maximum(z-10,0)/55)
 else:
  k=arcs(p,u,z-240,42,22,1800,260,(40,300),(.4,1.1),.3)*(front+side);c=mix(c,.4*k,(118,114,106));h=h-.05*k
  k=np.exp(-np.maximum(z,0)/18)*sat(.3+.6*f2)*(front+side);c=mix(c,.42*k,(122,110,90));bias=bias+.45*np.exp(-np.maximum(z,0)/12)*sat(.1+.8*f2);rust=rust+.5*np.exp(-np.maximum(z,0)/20)
 if fr: # hands: a grey-brown cloud round every pull, worn thin beside it, finger streaks downward
  g=np.zeros(p.shape,'f');nl=np.zeros(p.shape,'f')
  for i,(X,Z,up) in enumerate(PULLS):
   if np.min(np.hypot(x-X,z-Z))>120:continue
   dx,dz=x-X,z-Z;K=(.8,1.15,.95,1.3,.9,1.1)[i%6];g=np.maximum(g,K*(np.exp(-((dx-14)/46)**2-((dz+8)/82)**2) if up else np.exp(-(dx/84)**2-((dz+10)/44)**2)));e=np.exp(-((dx-20)/13)**2-(dz/40)**2) if up else np.exp(-(dx/44)**2-((dz+15)/11)**2);nl=np.maximum(nl,K*e);g=np.maximum(g,.55*K*np.exp(-((dx-20)/26)**2)*np.exp(-np.abs(dz+110)/90)*(dz<0)*sat(.3+.7*f2))
   s0=arcs(p,dx-(18 if up else 0),dz,70+i,26,34 if up else 60,48 if up else 20,(8,34),(.15,.5),.5);c=mix(c,.7*s0*front,(142,140,133));h=h-.07*s0*front
  g=g*sat(.62+.4*f2)*front;c=mix(c,.66*sat(g),(98,84,64));r=r-.08*sat(g);s=s*(1-.35*sat(nl)[...,None]);bias=bias+.55*sat(nl)*sat(.15+.8*f2)*front
  e=np.minimum(np.abs(p.crest)*1.,1.);ed=np.exp(-np.minimum(p.u,p.t['w']-p.u)/5.)+np.exp(-np.minimum(p.v,p.t['h']-p.v)/5.);low_=np.exp(-np.maximum(z-(40 if BASE else 28),0)/70);bias=bias+.95*p.crest*sat(.1+.7*f2)+.62*sat(ed-.25)*sat(-.1+.9*f1)*(.45+.75*low_);rust=rust+.7*low_;k=sat(p.crest*(.5+.5*q.cloud));c=mix(c,.30*k,(150,148,141))
  k=step(p.N[...,2],.5,.9)*sat(.5+.5*q.film);c=mix(c,.55*k,(128,118,98));r=r+.2*k # dust on the upper edge
 else:bias=bias+.7*p.crest*sat(.1+.8*f2)
 for i,(X,Z,R,D) in enumerate(DENTS):
  d=np.hypot(x-X,(z-Z)*1.15)*(front>.5)+1e4*(front<=.5)
  if d.min()<R*2:h=h-D*np.exp(-(d/R)**2);c=c*(1-.05*np.exp(-(d/R)**2))[...,None];bias=bias+.55*np.exp(-(d/(R*.4))**2)*sat(.3+.6*f2)
 qc=type('q',(),{})();qc.cloud=q.cloud*0-1.2;c,r,m,h=chipped(p,qc,c,r,m,h,bias,rust,5.2,(152,150,143)) # chips where things strike, hardly any loose specks
 k=np.exp(-np.maximum(0,p.ao*0+1-sat(1.15-p.ao))*0)*sat(.62-p.ao)*sat(.6+.5*q.film);c=mix(c,.55*k,(78,70,58));r=r+.12*k
 sc_=arcs(p,u,z-TOPZ/2,81,60,1900,TOPZ/2,(12,120),(.2,.55),.9)*(front+side);c=mix(c,.42*sc_,(150,148,142));h=h-.05*sc_;q.grime=q.grime*.7;q.dust=q.dust*.8;return dirt(p,q,c,sat(r),m,h,s)
def white(p,w):return panel(p,w,(191,195,191),False)
def door(p,w):return panel(p,w,(172,173,172),True)
def floor(p,w):
 "Under side of the hung cabinets: paint never wiped, spider dust in the corners, one leak ring."
 c,r,m,h,s=enamel_(p,w,(184,188,184))
 if w:
  q=soil(p);f0,f2=cl(p,.5,20),cl(p,1.6,22);k=sat(.4+.5*f0);c=mix(c,.34*k,(150,140,118));r=r+.1*k;k=sat(1.05-p.ao)*sat(.6+.5*q.film);c=mix(c,.6*k,(96,88,74));d=np.hypot(p.x-300,(p.y+60)*1.2)+7*f2;c=mix(c,.5*ga(d-92,2.6)+.18*step(d,92,60),(134,104,64));d=np.hypot(p.x-352,(p.y+20)*1.1)+6*f2;c=mix(c,.4*ga(d-55,2.),(134,104,64))
  c,r,m,h=chipped(p,q,c,r,m,h,.5*ga(p.x-300,120)*sat(.2+.6*f2),np.full(p.shape,.6,'f'),4.);return dirt(p,q,c,sat(r),m,h,s)
 return c,sat(r),m,h,s
def roof(p,w):
 c,r,m,h,s=floor(p,w)
 if w:k=sat(.72+.10*cl(p,1.1,51)+.06*cl(p,3.,52));c=mix(c,.55*k,(142,137,125));r=r+.35*k
 return c,sat(r),m,h,s
def hinge(p,w):
 c,r,m,h,s=metal(p,w,(158,155,148),'Metal041A',6.,1.2,.42,.05,.5,.3,.5);b=p.key.endswith('0') or '/b' in p.key
 if p.key.startswith('hinge') and max(p.t['w'],p.t['h'])>50:
  a=(p.gv/p.t['h'] if p.t['h']>p.t['w'] else p.gu/p.t['w'])*5;k=np.zeros(p.shape,'f')
  for i in(.815,1.975,3.025,4.185):k=np.maximum(k,ga((a-i)*13,.45))
  h=h-.45*k;c=mix(c,.85*k,(38,35,31));r=r+.3*k
 if w:
  q=soil(p);f=cl(p,3.,21);k=sat(.4+.4*f);c=mix(c,.35*k,(98,84,64));r=r+.12*k;low=np.exp(-np.maximum(p.z-40,0)/130) if BASE else .25;pit=np.maximum(step(spots(p,5,1.1,.02)+.35*low*sat(.2+.8*f),.1,.5),.8*step(spots(p,6,2.6,.012)*sat(.5+f),.1,.6));c=mix(c,.8*pit,(94,60,40));r=r+.35*pit;m=m*(1-.8*pit);h=h-.08*pit
  if (p.seed%4)==0:k=step(spots(p,9,3.,.16),0,.25);c=c*(1-k[...,None])+full(p,(190,193,189))*k[...,None];m=m*(1-k);r=r*(1-k)+.45*k;h=h+.06*k # slips of the brush
 return c,sat(r),sat(m),h,s
def brown(p,w):
 a=n(p.S('PaintedMetal014','Roughness',9,61));c=full(p,(88,72,67))*(1+.03*a)[...,None];r=.38+.04*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.01*a;s=p.slope('Plastic010',8,6.,4)
 if w:
  q=soil(p);f=cl(p,3.,21);out=step(-p.N[...,1],.1,.7);d=np.full(p.shape,1e3,'f')
  for X,Z,up in PULLS:d=np.minimum(d,np.hypot(p.x-X,p.z-Z))
  k=np.exp(-(d/30)**2);c=mix(c,.4*k*sat(.5+.4*f),(122,102,92));r=r-.12*k;cut=step(1.0*k*out*sat(.45+.6*f)+.4*p.crest+.4*spots(p,11,2.4,.5)-.92,0,.14);c=c*(1-cut[...,None])+full(p,(158,154,146))*cut[...,None];m=m+.85*cut;r=r*(1-cut)+.32*cut;h=h-.07*cut;ed=sat(cv.GaussianBlur(cut,(0,0),1.*p.s)*1.7-cut);c=mix(c,.5*ed,(60,46,40))
  k=sat(.8-p.ao)*sat(.7+.4*q.film);c=mix(c,.6*k,(52,44,37));r=r+.2*k;k=sat(p.N[...,2])*sat(.3+.5*q.film);c=mix(c,.3*k,(134,124,106));r=r+.2*k
 return c,sat(r),sat(m),h,s
def chrome(p,w):
 p.ao=np.maximum(p.ao,.8);c,r,m,h,s=metal(p,w,(186,184,178),'Metal041A',6.,1.2,.24,.05,.5,.3,.5)
 if '_plug' in p.key:
  im=Image.new('L',(600,600),0);d=ImageDraw.Draw(im);d.text((300,85),'ULTOR',font=A_(66),fill=255,anchor='mm');d.text((300,520),'4172',font=A_(60),fill=255,anchor='mm');D=2*8.1;t=stamp(p,im,D,D,np.clip(p.u,0,D),np.clip(p.v,0,D))/255;h=h-.35*t;r=r+.16;c=mix(c,.75*t,(54,50,44))
 return c,sat(r),m,h,s
def laminate(p,w):
 "Matt brown plastic laminate: twenty years of trays, spilled disinfectant and cups."
 edge=p.key.startswith('edge');a=n(p.S('Leather032','Roughness',12,3));b=n(p.S('SurfaceImperfections016',k=1.5,i=5));g=n(p.S('Plastic010','Roughness',9,4));c=full(p,(114,96,91))*(1+.030*b+.028*g)[...,None];r=.46+.04*g;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.01*g;s=p.slope('Leather032',13,6.,3)+.5*p.slope('Plastic010',7,5.,4);x,y=p.x,p.y
 if not edge:k=np.exp(-np.abs(x)/.5);h=h-.3*k;c=mix(c,.8*k,(44,37,34))
 if not w:return c,r,m,h,s
 q=soil(p);f0,f1,f2=cl(p,.4,20),cl(p,.8,21),cl(p,1.6,22);c=c*(1+.05*q.cloud+.04*f0)[...,None]
 if not edge:
  k=np.exp(-np.maximum(y+349,0)/95)*sat(.35+.5*f0+.3*f1);c=mix(c,.30*k,(134,119,112));r=r+.10*k;s=s*(1-.4*k[...,None]) # rubbed pale along the front
  use=sat(ga(x+950,420)+ga(x-1050,360)+.25);k=arcs(p,x,y,51,150,1890,320,(20,240),(.25,.8),.9)*use;c=mix(c,.55*k,(160,143,136));h=h-.06*k;r=r+.12*k
  k=arcs(p,x+760,y+130,52,46,160,110,(20,130),(.25,.5),.16);c=mix(c,.7*k,(172,156,148));h=h-.10*k # blade cuts where dressings are trimmed
  for X,Y,R,t in((-820,-170,41,.55),(-742,-128,41,.4),(560,-40,46,.45),(1240,-210,38,.6),(1290,-150,38,.35),(-1500,-60,55,.35)):
   d=np.hypot(x-X,y-Y)+1.5*f2;c=mix(c,t*ga(d-R,1.3)*sat(.6+.5*f1)+.10*step(d,R,R-3),(66,52,46));r=r-.1*ga(d-R,1.6)
  d=np.hypot((x-180)/1.5,y-20)+16*f1+7*f2;k=step(d,74,60);c=mix(c,.34*k,(178,150,140));c=mix(c,.38*ga(d-72,3.),(186,160,150));r=r+.12*k;k=step(spots(p,17,14.,.03),0,.3)*ga(np.hypot(x-260,y),260);c=mix(c,.45*k,(186,158,148)) # bleach
  for X,Y,A in((1420,-250,.4),(1466,-262,1.1)):u=(x-X)*np.cos(A)+(y-Y)*np.sin(A);v=-(x-X)*np.sin(A)+(y-Y)*np.cos(A);k=np.exp(-(v/4.)**2)*step(np.abs(u),17,12);c=mix(c,.85*k,(34,27,23));h=h-.16*k;r=r+.2*k # cigarette burns
  k=np.exp(-np.abs(310-y)/16)*sat(.6+.5*q.film);c=mix(c,.55*k,(70,62,52));r=r+.2*k;k=np.exp(-np.abs(x)/5)*sat(.5+.6*f2);c=mix(c,.6*k,(58,49,43));h=h+.35*np.exp(-(np.abs(x)-6)**2/60)*np.exp(-np.maximum(y+349,0)/140) # swollen joint
  k=sat(.35+.45*f1)*sat(q.speck+.2);c=mix(c,.20*k,(142,132,116));r=r+.12*k
  for X,Y,R in((-1240,-30,150),(900,40,170)):d=np.maximum(np.abs(x-X)-R*.8,np.abs(y-Y)-R*.62)+2*f2;c=mix(c,.30*ga(d,2.4),(62,54,46));c=c*(1-.05*step(d,2,-6))[...,None] # where a machine stood for years
  k=np.exp(-np.maximum(y+348.6,0)/1.2)*sat(.3+.6*f2);c=mix(c,.8*k,(66,48,38))
 else:
  z=p.z;fr=step(-p.N[...,1],.6,.9);u=x*fr+y*(1-fr);k=np.exp(-np.abs(z-891)/1.)*sat(.5+.6*f2);c=mix(c,.8*k,(70,50,40));k=arcs(p,u,z-881,53,70,1890,10,(8,90),(.3,1.1),.05);c=mix(c,.6*k,(162,146,138));h=h-.07*k;k=sat(.4+.4*f1);c=mix(c,.25*k,(146,130,122))
  D=np.maximum(np.abs(x-1792-3*f2)-36,-1e3)+1e4*(fr<.5);t=step(D+1.6*n(p.S('SurfaceImperfections008',k=16,i=9)),.5,-.5);wd=n(p.S('Rubber004','Color',2.4,7));ch=n(p.S('PaintedMetal014','Rust',7,3));c=c*(1-t[...,None])+(np.array((122,98,70),'f')*(1+.16*ch+.10*wd)[...,None])*t[...,None];r=r*(1-t)+.88*t;h=h-.75*t+.12*t*ch;c=mix(c,.55*t*sat(.3+.6*f2),(92,72,50));k=ga(D,.7);c=mix(c,.7*k,(50,38,32))
  k=np.exp(-np.abs(x)/3.)*fr;c=mix(c,.7*k,(54,44,38));h=h-.2*np.exp(-np.abs(x)/.6)*fr
 k=sat(n(p.S('Fingerprints002',k=2.2,i=7))*.5);r=r-.05*k;q.grime=q.grime*.6;q.dust=q.dust*.55;return dirt(p,q,c,sat(r),m,h,s)
edge=laminate
def build(p,w):
 c,r,m,h,s=plastic(p,w,(60,54,52),.5,relief=9.)
 if w:q=soil(p);k=arcs(p,p.x,p.z-862,53,60,1890,9,(8,70),(.3,1.4),.05);c=mix(c,.6*k,(122,112,104));k=sat(.3+.5*cl(p,1.4,22));c=mix(c,.25*k,(96,86,74));r=r+.1*k
 return c,sat(r),m,h,s
def under(p,w):return plastic(p,w,(58,54,50),.8,relief=6.)
def plain(p,w):return metal(p,w,(138,139,136),'Metal041A',6.,1.8,.44,.06,.5,.4,.6)
def rubber(p,w):return rubberlike(p,w,(38,38,37),1.)
def sealant(p,w):
 a=n(p.S('Rubber004','Roughness',7,3));c=full(p,(186,184,174))*(1+.02*a)[...,None];r=.44+.04*a;h=np.full(p.shape,.5,'f')+.03*a;s=p.slope('Rubber004',6,5.,3);m=np.zeros(p.shape,'f')
 if w:q=soil(p);f2=cl(p,1.3,22);k=sat(.35+.5*f2);c=mix(c,.45*k,(128,112,86));k=step(spots(p,5,1.6,.16)+.9*ga(p.x+700,300)+.9*cl(p,.5,31)-1.15,0,.5);c=mix(c,.85*k,(38,38,34));k=ga(p.x-640,100)*sat(p.N[...,2]);c=mix(c,.6*k,(92,82,68));h=h-.2*k
 return c,sat(r),m,h,s
def tape(p,w):
 t=TAPES[p.key.split('/')[0]];k=26;W,H=p.t['w'],p.t['h'];im=Image.new('RGB',(int(W*k),int(H*k)),(196,186,152));d=ImageDraw.Draw(im);q=int(H*k*.66);f=HAND(q)
 while d.textlength(t,font=f)>W*k*.88:q-=6;f=HAND(q)
 g=Image.new('L',im.size,0);ImageDraw.Draw(g).text((W*k/2,H*k*.50),t,font=f,fill=255,anchor='mm');g=g.rotate(1.2,Image.BICUBIC);im.paste(Image.new('RGB',im.size,(34,34,44)),(0,0),g);c,r,m,h,s=paperlike(p,im,w,(176,164,130),.62);cr=n(p.S('Fabric030','Color',8,3));h=h+.05*np.sin(p.u*2.6+.8*np.sin(p.v*.7))+.03*cr;c=c*(1+.03*cr)[...,None];return c,sat(r),m,h,s
def sticker(p,w):
 "Inventory tag as hospitals print it: owner, name in a black bar, bar code, number in a black box."
 k=30;W,H=50,32;im=Image.new('RGB',(W*k,H*k),(206,204,194));d=ImageDraw.Draw(im);I=(30,31,34);P=(206,204,194);g=np.random.default_rng(int(PROP))
 d.text((25*k,3.*k),'STILWATER PRISON (360)',font=A_(2.8*k,0),fill=I,anchor='mm');d.rectangle((1.4*k,5.9*k,48.6*k,10.3*k),fill=I);d.text((25*k,8.1*k),'ULTOR  INFIRMARY',font=A_(3.6*k),fill=P,anchor='mm');x=7.
 while x<43:a,z=g.choice([.3,.3,.7]),g.choice([.3,.3,.7]);d.rectangle((x*k,12.6*k,(x+a)*k,25.4*k),fill=I);x+=a+z
 d.rectangle((17.6*k,26.*k,32.6*k,30.2*k),fill=I);d.text((25*k,28.1*k),PROP,font=A_(3.5*k),fill=P,anchor='mm');return paperlike(p,im,w,(184,176,154),.34)
