"""python -X utf8 paint.py [sheet names] [clean] [worn]. Laboratory island: dark taupe resin and enamel, white steel blocks, dark middle, satin pulls."""
from math import pi
from pathlib import Path
exec(compile((Path.cwd().parents[1]/'casework_paint.py').read_text(encoding='utf8'),'casework_paint.py','exec'))
BASE=True;TOPZ=750.;PROP='004181';TAPES={'tape0':'GLOVES M','tape6':'EMPTY'};PULLS=[];DENTS=((-2700,210,24,.9),(-2330,120,18,.7),(2620,260,20,.8))
CARDS={'card1':'SWABS','card3':'SLIDES','card5':'SYRINGES'}
RINGS=((-2050,-310,52,.55),(-1985,-262,52,.35),(-900,240,41,.5),(-420,-420,66,.5),(300,330,41,.6),(352,300,41,.3),(980,-240,75,.45),(1500,120,52,.5),(1560,164,41,.45),(2300,-380,38,.6),(2362,-340,38,.4),(-2600,260,60,.45))
def resin(p,w):
 "Cast resin, once even and satin: scoured dull, scratched pale, ringed and stained."
 a=n(p.S('Plastic010','Roughness',4,4));b=n(p.S('SurfaceImperfections016',k=1.,i=5));g=n(p.S('Leather032','Roughness',7,3));x,y,z=p.x,p.y,p.z;c=full(p,(96,91,89))*(1+.02*a+.016*g)[...,None];r=.42+.025*a+.02*g;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.012*g;s=p.slope('Leather032',9,5.,3)+.5*p.slope('Plastic010',4,5.,4)
 for X in(-1000,1000):k=step(np.abs(x-X),1.6,1.2);h=h-.22*k;c=mix(c,.85*k,(58,56,54));r=r+.2*k # sealed joint
 if not w:return c,sat(r),m,h,s
 q=soil(p);up=step(p.N[...,2],.8,.97);f0,f1,f2=cl(p,.35,20),cl(p,.8,21),cl(p,1.8,22);sg=np.where(y<0,1.,-1.);xs=x*sg;ys=y*sg;c=c*(1+.022*f0+.025*b+.012*q.cloud)[...,None]
 lane=np.exp(-np.maximum(np.abs(np.abs(y)-560)-60,0)/110)*sat(.45+.5*f0+.3*f1)*up;c=mix(c,.14*lane,(124,118,114));r=r+.13*lane;s=s*(1-.35*lane[...,None]) # where forearms and trays slide
 k=sat(.25+.5*f1)*up;c=mix(c,.07*k,(112,106,102));r=r+.08*k
 d=np.hypot((x+430)/1.35,y-60)+22*f1+9*f2;k=step(d,215,120);c=mix(c,.5*k,(64,53,46));k2=ga(d-200,17)*sat(.55+.6*f2);c=mix(c,.72*k2,(122,74,48));k3=ga(d-236,20)*sat(.3+.6*f1);c=mix(c,.30*k3,(134,104,80));r=r+.16*k-.05*k2;h=h-.05*k # a hotplate stood too long here: dark heart, rust-brown rim
 for X,Y,R_ in((-470,40,92),):d=np.hypot((x-X)/1.25,y-Y)+16*f1+9*f2;k=step(d,R_,R_*.35);c=mix(c,.42*k,(36,30,27));h=h-.08*k;r=r+.12*k # blisters in the burn
 for X,Y,R_,t in RINGS:
  d=np.hypot(x-X,y-Y)+1.6*f2;k=ga(d-R_,1.6)*sat(.55+.5*f1)+.35*ga(d-R_+5,1.)*sat(f2);c=mix(c,1.25*t*sat(k),(176,172,164));r=r+.16*sat(k)*t*2;c=c*(1+.06*step(d,R_,R_-4)*t)[...,None]
 for X,Y,R_,t in((-1720,-120,96,.8),(1880,-60,110,.7)):d=np.maximum(np.abs(x-X)-R_*1.4,np.abs(y-Y)-R_)+3*f2;k=ga(d,3.)*sat(.5+.6*f1);c=mix(c,.55*k*t,(62,56,54));k=step(d,2,-8);c=c*(1-.09*k*t)[...,None];r=r-.07*k*t # apparatus stood here for years, the resin kept its shade
 gz=step(cl(p,.35,27),.5,1.3);k=step(spots(p,21,26,.006),0,.5)*up*gz;c=mix(c,.4*k,(140,132,122));r=r+.15*k;k=step(spots(p,22,9,.012),0,.35)*up*gz;c=mix(c,.5*k,(60,52,46)) # acid drops, iodine drops
 k=step(ga(np.hypot(x-2050,y+80),190)*.9+.45*spots(p,23,6,.5)-.95,0,.25)*up;c=mix(c,.85*k,(42,30,24));h=h-.10*k;r=r+.2*k;e=sat(cv.GaussianBlur(k,(0,0),3.*p.s)*1.6-k);c=mix(c,.5*e,(116,92,70)) # burner spits
 use=sat(.35+.8*lane);k=arcs(p,x,y-560*np.sign(y),51,260,2950,190,(20,260),(.4,1.3),.9)*use*up;c=mix(c,.52*k,(148,141,138));h=h-.07*k;r=r+.1*k
 k=arcs(p,x,y,52,150,2950,740,(30,420),(.5,1.6),1.4)*up;c=mix(c,.40*k,(144,137,134));h=h-.06*k;r=r+.08*k
 k=arcs(p,x-1480,y-470,53,60,170,110,(20,140),(.4,.9),.18)*up;c=mix(c,.7*k,(168,161,157));h=h-.10*k # slides scored and cut here
 k=arcs(p,x,y,54,22,2900,700,(180,620),(14,46),.5)*up;r=r-.06*k;c=mix(c,.10*k,(120,113,112)) # last wipes of the cloth
 for X in(-1000,1000):k=np.exp(-np.abs(x-X)/7)*sat(.45+.6*f2);c=mix(c,.55*k,(58,52,46));r=r+.15*k;h=h-.10*np.exp(-np.maximum(np.abs(x-X)-1,0)/1.1)*sat(f2)
 ed=1-up;k=ed*sat(.35+.5*f1);c=mix(c,.14*k,(118,112,108));k=arcs(p,np.where(np.abs(x)>2990,y,x),z-862,55,300,2950,14,(8,120),(.4,1.8),.08)*ed;c=mix(c,.6*k,(152,145,141));h=h-.09*k
 rim=np.exp(-((z-871)/5.)**2)*(1-step(p.N[...,2],.995,.999));k=sat(step(spots(p,24,8,.012)+.35*sat(p.crest)-.3,0,.3)*ed*step(f1,.3,1.)+step(.9*spots(p,26,15,.16)+.55*sat(f1)-.62,0,.22)*rim);c=mix(c,.30*rim*sat(.5+.5*f1),(146,141,134));h=h-.30*k;c=mix(c,.85*k,(176,170,160));r=r+.2*k # knocks: the resin breaks pale
 k=sat(q.speck*.9-.2)*up*sat(.4+.5*f1);c=mix(c,.22*k,(140,133,122));r=r+.12*k;q.grime=q.grime*.6;q.dust=q.dust*.45;return dirt(p,q,c,sat(r),m,h,s)
def enamel2(p,w,col,prime):
 a=n(p.S('PaintedMetal014','Roughness',6,61));b=n(p.S('SurfaceImperfections016',k=1.1,i=5));c=full(p,col)*(1+.025*a+.012*b)[...,None];return c,.40+.035*a+.02*b,np.zeros(p.shape,'f'),np.full(p.shape,.5,'f')+.008*a,1.2*p.slope('Plastic013B',9,9.,64)+.5*p.slope('PaintedMetal014',4,6.,65)
def apron(p,w):
 c,r,m,h,s=enamel2(p,w,(80,75,73),0);x,y,z=p.x,p.y,p.z;out=step(1-np.abs(p.N[...,2]),.5,.9);u=np.where(np.abs(x)>2980,y,x)
 for X in(-1000,1000):k=step(np.abs(x-X),.7,.4)*(np.abs(y)>740);h=h-.3*k;c=mix(c,.8*k,(26,24,24))
 if not w:return c,sat(r),m,h,s
 q=soil(p);f1,f2=cl(p,.8,21),cl(p,2.,22);c=c*(1+.045*q.cloud+.04*cl(p,.4,20))[...,None]
 k=runs(u,z,31,2950,150,850,(20,95),(.8,2.4))*out;c=mix(c,.42*sat(k),(142,134,124));r=r+.18*sat(k);k=np.exp(-np.maximum(849-z,0)/6)*sat(.5+.6*f2)*out;c=mix(c,.6*k,(56,50,46));r=r+.18*k
 k=np.exp(-((z-757)/13)**2)*sat(.3+.7*f1)*out;c=mix(c,.38*k,(118,110,110));r=r-.08*k # knees and chair arms polish it
 k=arcs(p,u,z-790,32,170,2950,45,(20,220),(.4,2.),.07)*out;c=mix(c,.55*k,(136,128,126));h=h-.07*k
 c,r,m,h=chipped(p,q,c,r,m,h,.95*sat(p.crest)*sat(.1+.8*f2)+.5*np.exp(-np.maximum(z-750,0)/5)*sat(-.1+.9*f1)*out,-.05,4.2,(150,146,140));k=sat(p.crease)*.7;c=mix(c,.5*k,(48,44,40));return dirt(p,q,c,sat(r),m,h,s)
def runs(u,z,seed,W_,n_,ztop,L,b=(1.2,3.5)):
 g=np.random.default_rng(seed);k=np.zeros(u.shape,'f');lo,hi=u.min()-12,u.max()+12
 for _ in range(n_):
  X,l,w,t,z0,a=g.uniform(-W_,W_),g.uniform(*L),g.uniform(*b),g.uniform(.35,1.),ztop-g.uniform(0,10),g.uniform(0,6)
  if not lo<X<hi:continue
  d=u-X-1.4*np.sin(z/23+a);k=np.maximum(k,t*(ga(np.abs(d)-w,.7)+.35*step(np.abs(d),w,w*.4))*step(z,z0-l,z0-l+6))
 return k
def taupe(p,w):
 i=int(p.key.split('/')[0][6:]);s_=1 if i<4 else -1;e=-1 if i%4<2 else 1;zc=(435.5,621.5)[i%2];c,r,m,h,s=enamel2(p,w,(80,75,73),0);X=p.x*s_-e*2480;Z=p.z-zc;f_=step(-p.N[...,1]*s_,.6,.95)
 if not w:return c,sat(r),m,h,s
 q=soil(p);f1,f2=cl(p,1.1,21),cl(p,2.6,22);c=c*(1+.016*q.cloud+.02*cl(p,.7,20))[...,None];r=r+.035*q.cloud+.03*f1;K_=(1.,1.25,.7,1.05,.8,1.15,.6,.95)[i]
 g=np.exp(-(X/88)**2-((Z+16)/40)**2)*K_*sat(.55+.5*f2)*f_;c=mix(c,.55*sat(g),(50,43,40));r=r-.12*sat(g);nl=np.exp(-(X/52)**2-((Z+20)/12)**2)*K_*f_;s=s*(1-.4*sat(nl)[...,None])
 k=arcs(p,X,Z+18,70+i,60,62,22,(6,34),(.15,.5),.6)*f_;c=mix(c,.75*k,(150,142,138));h=h-.07*k # nails
 k=arcs(p,X,Z,80+i,70,265,75,(12,150),(.2,.8),.8)*f_;c=mix(c,.52*k,(140,132,129));h=h-.05*k;r=r+.05*k
 k=runs(X,Z,90+i,260,9,72,(30,130),(.8,1.8))*f_;c=mix(c,.38*sat(k),(138,130,120));r=r+.15*sat(k)
 e_=np.minimum(267-np.abs(X),75.5-np.abs(Z))
 c,r,m,h=chipped(p,q,c,r,m,h,.1+1.15*sat(p.crest)*sat(.3+.75*f2)+.95*np.exp(-np.hypot(np.abs(X)-265,np.abs(Z)-74)/8)*sat(.3+.6*f2)+.5*sat(nl)*sat(f2-.2)+.4*np.exp(-np.maximum(e_,0)/3)*sat(f1),0.,3.4,(156,152,146))
 k=step(p.N[...,2],.5,.9)*sat(.6+.5*q.film);c=mix(c,.6*k,(138,128,112));r=r+.25*k;return dirt(p,q,c,sat(r),m,h,s)
def darkpaint(p,w):
 c,r,m,h,s=enamel2(p,w,(90,90,89),0);x,z=p.x,p.z
 if not w:return c,sat(r),m,h,s
 q=soil(p);f0,f1,f2=cl(p,.45,20),cl(p,.9,21),cl(p,2.2,22);fr_=step(-p.N[...,1],.6,.95);c=c*(1+.018*q.cloud+.03*f0)[...,None]
 low=np.exp(-np.maximum(z,0)/75);k=low*sat(.5+.5*f2);c=mix(c,.6*k,(112,102,84));r=r+.25*k;k=ga(z-(104+10*f1),3.)*sat(.3+.7*f2)*fr_;c=mix(c,.4*k,(126,116,98))
 k=arcs(p,x,z-190,41,170,2100,150,(30,240),(.8,3.4),.16)*fr_;c=mix(c,.6*k,(138,136,131));h=h-.05*k;r=r+.06*k;k=arcs(p,x,z-170,42,90,2100,130,(30,190),(1.,3.6),.2)*fr_;c=mix(c,.7*k,(36,35,34));r=r+.1*k # shoes and stool feet
 k=arcs(p,x,z-560,43,60,2100,190,(60,380),(10,26),.3)*fr_;c=mix(c,.16*k,(124,122,116));r=r-.06*k # knees
 k=runs(x,z,44,2100,60,846,(120,520),(1.,3.))*fr_;c=mix(c,.34*sat(k),(134,126,110));r=r+.16*sat(k)
 d=np.hypot((x-300)/1.3,z-430);h=h-1.0*np.exp(-(d/110)**2);k=np.exp(-((d-112)/20)**2)*sat(f1);r=r-.05*k;e_=702.2-np.abs((x+2106.5)%1404.33-702.17)
 bias=.95*sat(p.crest)*sat(.2+.7*f2)+.7*low*sat(-.1+.8*f1)+.6*np.exp(-np.maximum(np.abs((x+2106.5)%1404.33-702.17)*-1+702,0)/4)*sat(-.1+.8*f1);c,r,m,h=chipped(p,q,c,r,m,h,bias*fr_,.8*low-.1,4.6,(150,148,142));k=sat(.8-p.ao)*sat(.5+.6*q.film);c=mix(c,.6*k,(60,55,48));return dirt(p,q,c,sat(r),m,h,s)
def satin(p,w):
 c,r,m,h,s=metal(p,w,(186,186,184),'Metal041A',6.,1.2,.27,.05,.4,.3,.6)
 if w:
  f=cl(p,4.,21);k=sat(.4+.5*f);c=mix(c,.22*k,(122,110,92));r=r+.10*k;k=step(spots(p,9,1.1,.05),0,.4);c=mix(c,.8*k,(98,72,48));r=r+.35*k;m=m*(1-.75*k);h=h-.06*k;k=sat(.9-p.ao)*sat(.6+.5*f);c=mix(c,.65*k,(62,52,42));m=m*(1-.5*k);r=r+.2*k
 return c,sat(r),sat(m),h,s
def darkzinc(p,w):
 c,r,m,h,s=darkpaint(p,0);k=sat(sat(p.crest)*.8+.6*step(spots(p,7,1.2,.18),0,.4))*w;c=mix(c,.7*k,(162,158,150));m=.8*k;r=r*(1-k)+.36*k;return c,sat(r),sat(m),h,s
def card(p,w):
 k=36;W,H=p.t['w'],p.t['h'];im=Image.new('RGB',(int(W*k),int(H*k)),(224,218,200));d=ImageDraw.Draw(im);d.text((W*k/2,H*k*.53),CARDS.get(p.key.split('/')[0],''),font=font('courbd.ttf',int(9.6*k)),fill=(9,9,11),anchor='mm',stroke_width=4);c,r,m,h,s=paperlike(p,im,w,(196,188,164),.6)
 if w:v=p.v;k=np.exp(-np.minimum(v,H-v)/2.2)*sat(.5+.6*cl(p,6.,21));c=mix(c,.5*k,(128,106,72))
 return c,sat(r),m,h,s
def lowered(p):
 "The cases stand on a base: marks that belong to a case's foot start at its lower fold, 4 inches up."
 import copy
 q=copy.copy(p);q.z=p.z-87.6;return q
_white=white
def white(p,w):
 """White case, and the details a real one shows: folded corner seams, the joint of the two half cases, spot welds, rust where water sits in the folds."""
 c,r,m,h,s=_white(lowered(p),w);x,y,z=p.x,p.y,p.z;end_=step(np.abs(p.N[...,0]),.6,.9)*(np.abs(x)>2800);fr_=step(np.abs(p.N[...,1]),.6,.9);f1,f2=cl(p,.9,71),cl(p,2.4,72)
 sm=np.maximum(ga(np.abs(y)-634,1.1)*end_,ga(np.abs(y),1.3)*end_);sm=np.maximum(sm,ga(np.abs(np.abs(x)-2472)-318,1.0)*fr_);sm=np.maximum(sm,ga(z-(ZL+22),1.0)*(end_+fr_)) # folded seams
 h=h-.42*sm+.16*np.maximum(ga(np.abs(y)-641,3.)*end_,ga(np.abs(np.abs(x)-2472)-325,3.)*fr_);c=mix(c,.62*sm,(58,54,48));r=r+.2*sm
 wd=ga(((z-40)%118)-59,4.2)*np.maximum(ga(np.abs(y)-652,4.2)*end_,ga(np.abs(np.abs(x)-2472)-340,4.2)*fr_);h=h-.35*wd;c=c*(1-.09*wd)[...,None]
 if not w:return c,sat(r),m,h,s
 u=np.where(end_>.5,y,x);near_=np.exp(-np.maximum(z-ZL,0)/26.);g_=n(p.S('PaintedMetal014','Rust',7,3));k=step(near_*(.62+.42*cl(p,1.1,74)+.22*cl(p,4.,73))-.52,0,.22)*(end_+fr_);tone=sat(.5+.3*g_);c=c*(1-.88*k[...,None])+.88*k[...,None]*(tone[...,None]*np.array((112,74,48),'f')+(1-tone[...,None])*np.array((66,46,34),'f'));h=h-.12*k+.05*k*g_;r=r+.3*k;e=sat(cv.GaussianBlur(k,(0,0),4.*p.s)*1.4-k);c=mix(c,.38*e,(150,122,90))
 k=np.zeros(p.shape,'f')
 for Y in(-634,634,0):k=np.maximum(k,np.exp(-np.abs(y-Y)/5.)*end_)
 for X in(2154,2790):k=np.maximum(k,np.exp(-np.abs(np.abs(x)-X)/5.)*fr_)
 k=k*step(.6*cl(p,1.3,75)+.5*cl(p,4.,76),.5,1.1);c=mix(c,.6*k,(112,78,52));r=r+.2*k # rust creeping out of the seams
 for X,Z in((470,470),(-300,560),(-560,250),(210,170),(560,640)): # knocks from carts: bare steel, dark star of cracked paint, rust below
  d=np.hypot((y-X)*end_+1e4*(end_<.5),z-Z)*(1+.25*f2);k=step(d,9,6);k2=ga(d-12,5.);c=mix(c,.8*k2,(74,58,46));c=mix(c,.9*k,(140,134,124));m=m+.6*k;h=h-.3*k;t_=ga((y-X)*end_+1e4*(end_<.5),2.4)*step(z,Z,Z-10)*np.exp(-np.maximum(Z-z,0)/70);c=mix(c,.6*t_,(142,98,60))
 g=np.exp(-((np.abs(y)-0)/250)**2)*np.exp(-np.abs(z-395)/22)*end_*sat(.4+.6*f1);c=mix(c,.42*g,(112,104,90));r=r+.15*g # dust the louvres breathe out
 return c,sat(r),sat(m),h,s
ZL=101.6
def vent(p,w):
 "Louver plate: enamel in its own coat, dust under every hood, rust round the six screws."
 y=np.abs(p.y)-344.;z=p.z-300.
 if p.key.endswith('v_top'): # behind the hoods: their shadow must not stand as black bars on the plate where the far levels have no hoods, only a line under each mouth stays
  for i_ in range(6):Z=-85.+30.*i_;k=step(np.abs(y),104.5,101.5)*step(z,Z-7,Z-1)*step(z,Z+23,Z+20);l_=.86-.40*ga(z-Z+2.,2.4);p.ao=np.where(k>.02,p.ao+(np.maximum(p.ao,l_)-p.ao)*k,p.ao);p.crease=p.crease*(1-k)
 c,r,m,h,s=enamel_(p,w,(186,189,184));f2=cl(p,2.2,22);e=np.sign(p.y)*np.sign(p.x)
 if not w:return c,sat(r),m,h,s
 k=np.zeros(p.shape,'f')
 for i_ in range(6):Z=-85.+30.*i_;k=np.maximum(k,np.exp(-np.maximum(Z-z,0)/5.)*step(z,Z+.6,Z-.6)*step(np.abs(y),101,92)*sat(.45+.6*f2)) # dust the air leaves below each mouth
 c=mix(c,.55*k,(104,95,80));r=r+.2*k
 q=soil(p);k=np.zeros(p.shape,'f')
 for Y in(-111.1,111.1):
  for Z in(-94.5,0,94.5):d=np.hypot(y-Y,z-Z)+1.4*f2;k=np.maximum(k,step(d,10,5.5));t_=ga(y-Y,1.7)*step(z,Z,Z-5)*np.exp(-np.maximum(Z-z,0)/16);k=np.maximum(k,.8*t_)
 c=mix(c,.62*k*sat(.6+.5*f2),(138,92,54));r=r+.2*k;c,r,m,h=chipped(p,q,c,r,m,h,.9*sat(p.crest)*sat(.2+.8*f2),.2,3.6,(152,150,143));k=arcs(p,y,z,91,26,115,100,(12,60),(.3,.8),.4);c=mix(c,.5*k,(140,137,128));h=h-.05*k;return dirt(p,q,c,sat(r),m,h,s)
def base(p,w):
 c,r,m,h,s=base_(p,w)
 return c,r,m,h,s
def base_(p,w):
 "Black base strip: mopped and kicked every day."
 c,r,m,h,s=enamel2(p,w,(44,43,42),0);z=p.z;u=np.where(np.abs(p.N[...,0])>.6,p.y,p.x)
 if not w:return c,sat(r),m,h,s
 q=soil(p);f1,f2=cl(p,.9,21),cl(p,2.4,22);k=np.exp(-np.maximum(z-8,0)/16)*sat(.6+.5*f2);c=mix(c,.62*k,(118,108,90));r=r+.25*k;k=ga(z-(36+5*f1),3.)*sat(.2+.7*f2);c=mix(c,.34*k,(112,104,90))
 k=arcs(p,u,z-46,31,150,2100,34,(14,150),(.8,3.2),.16);c=mix(c,.62*k,(122,117,108));r=r+.1*k;c,r,m,h=chipped(p,q,c,r,m,h,.8*sat(p.crest)*sat(.2+.8*f2)+.35*np.exp(-np.maximum(z-8,0)/10)*sat(f1),.5,4.,(142,138,130));return dirt(p,q,c,sat(r),m,h,s)
def maker(p,w):
 "Slanted aluminium maker's plate: red field with the emblem, red letters and line, number struck in by hand. Laid out after the Hamilton plate."
 k=60;W,H=76.2,18.2;im=Image.new('L',(int(W*k),int(H*k)),0);d=ImageDraw.Draw(im);X=lambda a:(a+W/2)*k;Y=lambda b:(H/2-b)*k;S=lambda a,b:(X(a),Y(b)) # a to the right, b up, from the middle
 d.polygon([S(-39,-9.2),S(-22.9,-9.2),S(-20.6,-7.4),S(-19.4,-5.2),S(-11.9,9.2),S(-39,9.2)],fill=255);d.polygon([S(-32.2,-3.9),S(-29.,3.),S(-18.9,3.),S(-22.1,-3.9)],fill=0) # field and slanted emblem
 for a in(-28.9,-24.6):pass
 d.line((*S(-27.2,-4.2),*S(-26.2,-1.1)),fill=255,width=int(.55*k));d.line((*S(-25.,.2),*S(-23.6,3.2)),fill=255,width=int(.55*k));d.line((*S(-26.,-1.1),*S(-25.2,.3)),fill=255,width=int(.3*k))
 d.line((*S(-16.2,-.35),*S(39,-.35)),fill=255,width=int(.5*k))
 lt=Image.new('L',im.size,0);ld=ImageDraw.Draw(lt);ld.text(S(12.6,5.4),'ULTOR',font=A_(6.2*k),fill=255,anchor='mm',stroke_width=2);ld.text(S(12.6,1.35),'STILWATER U.S.A.',font=A_(2.7*k),fill=255,anchor='mm',stroke_width=4);n_=Image.new('L',im.size,0);ImageDraw.Draw(n_).text(S(.8,-3.9),'LI60 A00217',font=font('lucon.ttf',int(4.6*k)),fill=255,anchor='mm',stroke_width=5)
 c,r,m,h,s=metal(p,.35*w,(220,219,214),'Metal041A',8.,.4,.29,.02,.04,0.,.2);U=np.clip(430-p.y+W/2,0,W);V=np.clip(p.z-660+H/2,0,H);on=step(-p.N[...,0],.7,.95);t=stamp(p,im,W,H,U,V)/255*on;t2=stamp(p,n_,W,H,U,V)/255*on;f2=cl(p,3.,22)
 c=mix(c,t,(150,22,26));m=m*(1-t);r=r*(1-t)+.36*t;h=h+.05*t2+.16*(np.sin(U*.21+.6)+.5*np.sin(U*.47+V*.2))*on;t3=stamp(p,lt,W,H,U,V)/255*on;c=mix(c,.98*t3,(68,2,4));r=r*(1-t3)+.62*t3;h=h-.1*t2;c=mix(c,.99*t2,(7,7,8));r=r*(1-t2)+.7*t2 # letters dyed into the bare aluminium, so no gray veil lies over them; struck-in number filled with black, so that it can be read; on the Hamilton plate it is bare
 k_=step(np.hypot(430-p.y-34.9,p.z-667.3),.85,.6)*on;c=mix(c,k_,(24,23,23));r=r+(.75-r)*k_;m=m*(1-k_);h=h-.3*k_ # small eyelet in the upper right corner, 1.4 mm wide on the photo
 if w:
  q=soil(p);k_=arcs(p,p.y-430,p.z-660,17,26,36,9,(4,30),(.12,.3),.5);c=mix(c,.4*k_*t,(150,146,140));k_=sat(1.-np.minimum(V,H-V)/2.)*sat(.3+.7*f2)*on;c=mix(c,.4*k_,(92,84,72));r=r+.15*k_
  for a in(-32.4,32.8):e=np.hypot(430-p.y-a,p.z-660.1);k_=step(e,3.4,1.7)*sat(.6+.6*f2)*on;c=mix(c,.6*k_,(96,72,52));r=r+.2*k_;m=m*(1-.6*k_)
 return c,sat(r),sat(m),h,s
# own finishes, one for every part
exec(compile((Path.cwd().parents[1]/'partpaint.py').read_text(encoding='utf8'),'partpaint','exec'))
def _clean(p,o,f,t):q=f(p,False)[:5];return tuple(b+(a-b)*t for a,b in zip(o,q)) # t = share of the shared wear that stays
_grain=lambda p,k:np.dstack([n(np.random.default_rng(p.seed+a).standard_normal(p.shape,dtype='f'))*k for a in(7,8)]) # finest molded skin the sheet can hold
@own('frame under the top',['apron*'])
def _(p,w,o):
 c,r,m,h,s=tuned(o,1.,.5,.5,.5,.18);return c/(.45+.55*sat(p.ao*1.25))[...,None],r,m,h,s # the shadow under the top stays in the shadow map, the enamel itself is even
@own('leveling feet',['foot*'])
def _(p,w,o): # black ring of the foot, even and dull
 c,r,m,h,s=o;a=n(cv.GaussianBlur(np.random.default_rng(p.seed+3).standard_normal(p.shape,dtype='f'),(0,0),1.1));return c*.33*(1+.13*a)[...,None],np.clip(r,.5,.9)+.03*a,m,h,s+_grain(p,.1)
@own('wire pulls')
def _(p,w,o): # satin plating, rubbed bright by hands on the outside of the bow, dirt only in the inner corners
 c,r,m,h,s=metal(p,False,(200,199,196),'Metal041A',4.,.8,.21,.03,.06,0.,.5)
 if w:q=soil(p);k=sat(.95-p.ao)*sat(.5+.5*q.film);c=mix(c,.55*k,(70,60,48));r=r+.2*k;m=m*(1-.4*k);k=step(spots(p,9,1.,.004),0,.4);c=mix(c,.7*k,(98,72,48));r=r+.3*k;m=m*(1-.6*k)
 return c,sat(r),sat(m),h,s
@own('card frames',['holder?'])
def _(p,w,o): # satin nickel, brushed straight across the whole frame as on the photo, dirt only against the rolled edges
 c,r,m,h,s=metal(p,False,(190,190,184),'Metal041A',2.,.1,.33,.004,.01,0.,.0);tb=np.random.default_rng(p.seed+5).standard_normal((900,40)).astype('f');tb=tb+.8*cv.GaussianBlur(tb,(0,0),sigmaX=.01,sigmaY=3.)*3;a=cv.remap(tb,np.asarray(np.mod(np.abs(p.x)/9.,39),'f'),np.asarray(np.mod(p.z/.07,899),'f'),cv.INTER_LINEAR)*.6;c=np.median(c.reshape(-1,3),0)*(1+.04*a)[...,None];r=.33+.03*a;h=h+.002*a
 if w:q=soil(p);k=sat(.9-p.ao)*sat(.4+.5*q.film);c=mix(c,.5*k,(72,62,50));r=r+.15*k;m=m*(1-.35*k);k=step(spots(p,9,.8,.004),0,.4);c=mix(c,.6*k,(110,90,66));r=r+.2*k
 return c,sat(r),sat(m),h,s
@own('card frames',['card7'])
def _(p,w,o): # the empty one: bare dark drawer behind the frame
 f=np.ones(p.shape,'f');return np.ones((*p.shape,3),'f')*np.array((38,35,34),'f'),.62*f,0*f,.5*f,np.zeros((*p.shape,2),'f')
@own('tape labels')
def _(p,w,o):
 c,r,m,h,s=tuned(o,(.90,.97,1.40),.5,None,1.,.8);k=step(o[0].mean(-1),125,80);return mix(c,k,(8,9,20)),sat(r+.3*k),m,h,s # marker ink nearly black, so that the words can be read
@own('cam locks',['lock*_ring'])
def _(p,w,o):
 c,r,m,h,s=metal(p,False,(208,208,207),'Metal041A',3.,.4,.10,.015,.03,0.,.15)
 if w:q=soil(p);k=sat(p.crease)*sat(.4+.5*q.film);c=mix(c,.5*k,(64,56,46));r=r+.25*k;m=m*(1-.3*k)
 return c,sat(r),sat(m),h,s
@own('cam locks',['lock*_plug'])
def _(p,w,o): # smooth satin face as on the photographed lock: fine turning circles, dirt only at the rim and the keyway
 c,r,m,h,s=metal(p,False,(186,185,181),'Metal041A',3.,.3,.29,.012,.02,0.,.1);R_=np.hypot(p.u-8.1,p.v-8.1);a=np.sin(R_*7.)+.6*np.sin(R_*11.+1.);c=c*(1+.02*a)[...,None];r=r+.02*a;h=h+.004*a-.9*(R_/8.1)**2+.16*np.exp(-((R_-4.3)/.9)**2);r=r+.012 # face slightly crowned, so that it catches the light on one side as on the photo
 if w:q=soil(p);k=sat(.9-p.ao)*sat(.4+.5*q.film)+.35*step(R_,7.2,8.1)*sat(.4+.5*q.film);c=mix(c,.5*k,(70,62,51));r=r+.2*k;m=m*(1-.35*k)
 return c,sat(r),sat(m),h,s
'''cases, drawers, panels, top, louvers, plate and tapes have a finish of their own above'''
@own('cases')
def _(p,w,o):return tuned(o,(1.,1.,1.),.5,.44,.7)
@own('drawers',['drawer?'])
def _(p,w,o):return tuned(o,1.,.45,.43,.8)
@own('kneespace panels',['panel*'])
def _(p,w,o):return tuned(o,1.,.45,.46,.8,.8)
@own('base strip')
def _(p,w,o):return tuned(o,.92,.45,.46,.8)
@own('resin top')
def _(p,w,o):return tuned(o,1.,.42,.40,1.)
if __name__=='__main__':run(globals())
