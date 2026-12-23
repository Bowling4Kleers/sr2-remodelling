"""python -X utf8 paint.py [sheet names] [clean] [worn]. Scrub station: satin stainless with splash, lime and scratches, blue moulded rails, brown doors, chrome taps, lit red windows."""
from math import pi
from pathlib import Path
BASE=True;TOPZ=1510.;PROP='';TAPES={};PULLS=[];DENTS=[]
_s=(Path.cwd().parents[1]/'casework_paint.py').read_text(encoding='utf8');exec(compile(_s,'case_paint','exec'))
FAUC=((-437.5,-437.),(437.5,437.))
def runs(u,z,seed,W_,n_,ztop,L,b=(1.2,3.5)):
 "Water that ran down and dried: a thin pale or brown line with a darker rim and a blunt foot."
 g=np.random.default_rng(seed);k=np.zeros(u.shape,'f')
 for _ in range(n_):
  X,l,w,t,z0=g.uniform(-W_,W_),g.uniform(*L),g.uniform(*b),g.uniform(.35,1.),ztop-g.uniform(0,60);a=g.uniform(0,6);d=u-X-2.2*np.sin(z/37+a)-1.1*np.sin(z/13+2*a);k=np.maximum(k,t*(ga(np.abs(d)-w,.7)+.35*step(np.abs(d),w,w*.4))*step(z,z0-l,z0-l+6)*step(z,z0,z0-8))
 return k
def drops(p,seed,mm,cover):
 "Dried drops: a rim of lime round a nearly clean middle."
 a=spots(p,seed,mm,cover);return sat(ga(a-.05,.16)+.25*step(a,0,.3))
def steel(p,w):
 k0,pc=p.key.split('/')[0],p.key.split('/')[-1];x,y,z=p.x,p.y,p.z;N=p.N;trough=k0=='trough';g=p.S('Metal009','Color',2.2,11,True);m0=float(sc.raw('Metal009','Color').mean());b=n(p.S('Metal055A','Roughness',1.,12))
 # No. 4 finish: one-way brush lines, light satin
 c=full(p,(214,215,212))*(1+.55*np.clip(g/m0-1,-.25,.25)+.008*b)[...,None];r=.42+.18*(1-g/m0)+.028*b+.025*cl(p,.5,20)*trough;m=np.full(p.shape,.9,'f');h=np.full(p.shape,.5,'f')+.03*(g/m0-1);s=1.*p.slope('Metal009',2.2,4.,11,True)
 if k0=='back':d=np.abs(x);k=np.exp(-d/.8);h=h-.25*k;c=c*(1-.35*k)[...,None]
 if trough: # ground welds where the ends meet the sheet, a drawn line at each cove
  e=870-np.abs(x);k=ga(e-9,6);c=c*(1-.05*k)[...,None];r=r+.10*k;h=h+.03*k*np.sin(y*.9+z*.9)
 if not w:return c,sat(r),m,h,s
 q=soil(p);f0,f1,f2=cl(p,.5,20),cl(p,1.,21),cl(p,2.2,22);front=step(-N[...,1],.5,.9);side=step(np.abs(N[...,0]),.6,.9);u=x*(1-side)+y*side;c=c*(1+.022*q.cloud+.02*f0)[...,None]
 inner=trough or k0=='back' or (k0.startswith('side') and pc=='inner');c=mix(c,.10*sat(.5+.4*f0),(176,166,146));r=r+.05*sat(.4+.5*f0)
 # cloth marks: broad arcs of dull film
 k=arcs(p,u,z if not trough else z+y,61,26,900,700,(160,520),(8,30),.5);r=r+.07*k;c=mix(c,.10*k,(206,205,198))
 if inner:
  hi=530. if trough else 560.;band=np.exp(-np.maximum(z-hi,0)/260);splash=np.zeros(p.shape,'f')
  for X,D in FAUC:splash=np.maximum(splash,np.exp(-((x-X)/300)**2)*np.exp(-np.maximum(z-560,0)/330))
  k=drops(p,5,3.4,.035)*sat(.05+.95*splash);c=mix(c,.42*k,(226,224,214));r=r+.30*k;m=m*(1-.55*k);h=h+.04*k # lime spots
  k=drops(p,6,1.8,.05)*sat(.03+.9*splash);c=mix(c,.4*k,(224,222,212));r=r+.25*k;m=m*(1-.4*k)
  if not trough:
   k=runs(u,z,71,880,40,1150,(120,560),(.6,1.8))*sat(.05+.8*splash+.2*f1);c=mix(c,.34*sat(k),(218,215,204));r=r+.24*sat(k);m=m*(1-.4*sat(k))
   k=runs(u,z,72,880,9,1290,(80,300),(.7,1.7))*sat(.4+.5*f1);c=mix(c,.36*sat(k),(150,126,92));r=r+.2*sat(k);m=m*(1-.4*sat(k)) # rusty water from the plate screws and seams
   k=np.exp(-np.maximum(z-562,0)/16)*sat(.45+.6*f2);c=mix(c,.62*k,(120,106,80));r=r+.25*k;m=m*(1-.6*k) # scum over the sealant
   if k0=='back':
    k=np.exp(-np.abs(np.abs(x)-1.5)/6)*(np.abs(x)<60)*sat(.3+.6*f2);c=mix(c,.4*k,(118,100,74));r=r+.15*k
    for X,_ in FAUC:
     d=np.hypot(x-X,z-1167.5);k=np.exp(-np.maximum(d-26,0)/7)*sat(.5+.6*f2);c=mix(c,.7*k,(206,200,182));r=r+.25*k;m=m*(1-.6*k);k=np.exp(-((x-X-6*np.sin(z/60))/11)**2)*step(z,1150,1120)*np.exp(-(1150-z)/230)*sat(.5+.6*f1);c=mix(c,.42*k,(196,186,160));r=r+.2*k;m=m*(1-.35*k)
     k=np.exp(-((x-X-70)/64)**2-((z-1160)/70)**2)*sat(q.hand*1.4+.15*f2);r=r+.12*k;c=mix(c,.16*k,(150,142,126))
    k=np.exp(-((x+2)/24)**2)*step(z,1240,1215)*np.exp(-(1240-z)/210)*sat(.55+.5*f2);c=mix(c,.55*k,(216,196,190));r=r-.05*k;m=m*(1-.6*k);h=h+.05*k # soap that dripped past the nozzle
    k=np.exp(-np.maximum(1423-z,0)/7)*sat(.4+.6*f2);c=mix(c,.5*k,(108,98,80));r=r+.2*k
  else:
   # floor and coves: worn film, scum rings, tea stain toward each drain, scour marks
   k=sat(.35+.45*f1)*(1-front*.4);c=mix(c,.20*k,(172,166,150));r=r+.10*k
   for X,_ in FAUC:
    d=np.hypot(x-X,(y-69)*1.1)+9*f1;k=np.exp(-np.maximum(d-30,0)/60)*sat(.45+.5*f2);c=mix(c,.52*k,(128,114,88));r=r+.22*k;m=m*(1-.45*k);k=ga(d-122,5.)*sat(.4+.6*f2);c=mix(c,.4*k,(214,210,196));r=r+.2*k;k=np.exp(-((x-X-.12*(y-69))/16)**2)*(y>69)*sat(.5+.6*f2)*step(y,69,110);c=mix(c,.4*k,(158,128,90))
   k=ga(z-(566+3*f1),2.4)*sat(.3+.7*f2);c=mix(c,.55*k,(208,204,190));r=r+.2*k;m=m*(1-.4*k) # height the water stands at
   e=870-np.abs(x);k=np.exp(-np.maximum(e,0)/9)*sat(.4+.6*f2);c=mix(c,.52*k,(142,108,72));r=r+.2*k;m=m*(1-.5*k)
   k=np.exp(-((y+134)/16)**2)+np.exp(-((y-283)/9)**2);k=k*sat(.3+.6*f2)*(z<552);c=mix(c,.5*k,(116,104,80));r=r+.2*k
   k=arcs(p,x,y+z*.7-300,51,150,880,420,(12,150),(.25,.9),1.2);c=mix(c,.42*k,(222,222,218));h=h-.06*k;r=r+.06*k
 else:
  low=np.exp(-np.maximum(z-4,0)/60);k=low*sat(.5+.5*f2);c=mix(c,.46*k,(130,116,92));r=r+.22*k;m=m*(1-.5*k);k=ga(z-(82+9*f1),3.)*sat(.3+.7*f2);c=mix(c,.42*k,(120,104,78)) # mop water
  k=step(spots(p,15,2.4,.03)+1.*low*sat(.2+.7*f2)-.55,0,.4);c=mix(c,.8*k,(122,78,48));r=r+.35*k;m=m*(1-.8*k) # tea rust near the floor
  k=arcs(p,u,z-120,41,34,330 if side.max()>.5 else 880,130,(20,120),(.5,2.),.12);c=mix(c,.5*k,(70,67,62));r=r+.15*k;m=m*(1-.5*k)
  if k0=='skirt':
   k=runs(x,z,73,860,7,885,(40,160),(.5,1.4));c=mix(c,.15*sat(k),(214,210,198));r=r+.25*sat(k);m=m*(1-.4*sat(k));k=np.exp(-np.maximum(880-z,0)/20)*sat(.4+.6*f2);c=mix(c,.5*k,(112,100,80));r=r+.2*k;k=np.exp(-np.maximum(z-534,0)/7)*sat(.5+.6*f2);c=mix(c,.55*k,(120,104,78));r=r+.2*k
   for X in(-560,-330,300,520):k=np.exp(-((x-X)/70)**2-((z-690)/80)**2);h=h-.10*k;r=r+.08*k*sat(.5+.5*f2) # knees
  for z0,dy in((470,0),(930,0)):pass
 k=arcs(p,u,z,81,70,900,760,(10,130),(.2,.7),.9);c=mix(c,.42*k,(224,224,220));h=h-.05*k;r=r+.05*k
 k=sat(p.crest*(.5+.5*q.cloud));c=mix(c,.35*k,(214,214,210));r=r-.08*k;q.grime=q.grime*.75;q.dust=q.dust*(.3 if inner else .7);return dirt(p,q,c,sat(r),sat(m),h,s)
def blue(p,w):
 a=n(p.S('Plastic013B','Roughness',6,3));c=full(p,(46,88,190))*(1+.02*a)[...,None];r=.40+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.006*a;s=p.slope('Plastic013B',6,9.,4);x,y,z=p.x,p.y,p.z
 k=np.exp(-np.abs(x-3)/.5);h=h-.3*k;c=mix(c,.8*k,(18,28,52))
 if not w:return c,r,m,h,s
 q=soil(p);f1,f2=cl(p,1.,21),cl(p,2.4,22);top=p.key.startswith('top');up=step(p.N[...,2],.4,.9);c=c*(1+.04*q.cloud)[...,None];k=sat(.45+.4*f1);c=mix(c,.14*k,(96,122,168));r=r+.05*k
 if not top:
  use=np.exp(-((x+437)/230)**2)+np.exp(-((x-437)/230)**2);k=sat(use)*sat(.55+.4*f1);c=mix(c,.30*k,(110,142,196));r=r-.09*k;s=s*(1-.4*k[...,None]) # bellies and forearms rub it pale and smooth
  k=arcs(p,x,y+z-600,51,90,870,40,(8,120),(.25,1.),.35);c=mix(c,.62*k,(150,174,212));h=h-.07*k;k=arcs(p,x,z-896,52,16,870,18,(20,90),(1.,3.),.05);c=mix(c,.6*k,(38,42,52));r=r+.08*k # trolley bumps
  k=np.exp(-(np.abs(x-744)/1.6)**2)*(p.N[...,2]>.2);h=h-.4*k;c=mix(c,.7*k,(22,34,66));k=step(spots(p,9,5.,.02)+.9*p.crest-.9,0,.2);h=h-.12*k;c=mix(c,.6*k,(130,156,200))
  k=drops(p,5,5.,.07)*sat(.4+use);c=mix(c,.45*k,(196,206,220));r=r+.2*k
 else:k=up*sat(.55+.5*q.film);c=mix(c,.6*k,(142,136,122));r=r+.3*k;k=arcs(p,x,z-1466,53,40,880,40,(8,60),(.25,.7),.6);c=mix(c,.45*k,(140,164,206));h=h-.05*k;k=runs(x,z,74,890,18,1510,(30,80));c=mix(c,.35*sat(k),(150,150,140));r=r+.15*sat(k)
 k=np.exp(-np.abs(x-3)/4)*sat(.5+.6*f2);c=mix(c,.55*k,(40,40,42));k=step(-p.N[...,2],.4,.9)*sat(.4+.5*q.film);c=mix(c,.4*k,(60,62,66));q.grime=q.grime*.7;return dirt(p,q,c,sat(r),m,h,s)
def wood(p,w):
 g=n(p.S('Wood066','Color',1.6,3,True));g2=n(p.S('Wood066','Color',3.6,4,True));b=n(p.S('Leather032','Roughness',12,3));c=full(p,(62,38,27))*(1+.17*g+.10*g2)[...,None];r=.42+.03*b;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.02*g2+.008*b;s=1.1*p.slope('Wood066',3.6,6.,4,True)+.7*p.slope('Leather032',12,5.,3);x,z=p.x,p.z;face=step(-p.N[...,1],.6,.9)
 if not w:return c,r,m,h,s
 q=soil(p);f1,f2=cl(p,1.,21),cl(p,2.4,22);c=c*(1+.05*q.cloud)[...,None];L=np.where(x<0,-862,12);R=np.where(x<0,-15,859);e=np.minimum(np.minimum(x-L,R-x),np.minimum(z-12,523-z))
 k=np.exp(-np.maximum(z-12,0)/(46+14*f1))*sat(.6+.5*f2)*face;c=mix(c,.55*k,(48,34,26));r=r+.22*k;h=h+.05*k*(1+.4*f2);k=ga(z-(78+10*f1),5.)*sat(.4+.6*f2)*face;c=mix(c,.18*k,(138,116,92));r=r+.15*k # tide of the mop
 k=arcs(p,x,z-110,41,40,860,110,(30,190),(.8,3.),.12)*face;c=mix(c,.62*k,(26,22,20));r=r+.1*k;k=arcs(p,x,z-400,42,30,860,110,(40,260),(6,16),.2)*face;c=mix(c,.24*k,(128,104,86));r=r+.12*k # knees
 k=arcs(p,x,z-260,43,90,860,250,(10,150),(.2,.7),.7)*face;c=mix(c,.55*k,(142,112,88));h=h-.06*k
 for X in(-438,436):k=np.exp(-((x-X)/60)**2-((z-450)/75)**2)*face*sat(.55+.5*f2);c=mix(c,.45*k,(34,26,22));r=r-.10*k;k=np.exp(-((x-X-46)/30)**2-((z-485)/18)**2)*face*sat(.4+.7*f2);c=mix(c,.4*k,(148,118,94))
 bias=.62*np.exp(-np.maximum(e,0)/2.4)*sat(.0+.75*f2)+.8*np.exp(-np.hypot(np.minimum(x-L,R-x),z-12)/16)*sat(.4+.5*f2);t=step(bias+.12*spots(p,11,4.,.5)-.62,0,.12)*face;wd=n(p.S('Rubber004','Color',2.4,7));c=c*(1-t[...,None])+(np.array((158,126,88),'f')*(1+.14*wd)[...,None])*t[...,None];r=r*(1-t)+.85*t;h=h-.22*t # laminate chipped to the board
 k=sat(cv.GaussianBlur(t,(0,0),1.2*p.s)*1.7-t);c=mix(c,.5*k,(38,26,20));return dirt(p,q,c,sat(r),m,h,s)
def chrome(p,w):
 c,r,m,h,s=metal(p,w,(200,201,200),'Metal041A',6.,.8,.13,.03,.3,.2,.25);k0=p.key.split('/')[0];x,y,z=p.x,p.y,p.z
 if w:
  q=soil(p);f=cl(p,4.,21);i=1 if x.mean()>0 else 0;k=sat(q.hand*1.3+.15*f);r=r+.16*k;c=mix(c,.10*k,(150,142,128));k=drops(p,5,3.,.14);c=mix(c,.5*k,(224,222,212));r=r+.3*k;m=m*(1-.4*k)
  k=np.maximum(np.exp(-np.maximum(z-1262,0)/7)*(y<110)*(k0[:5]=='aerat'),np.exp(-np.maximum(285-y,0)/2.4)*(k0[:5]=='flang'))*sat(.7+.4*f)*(1.1 if i==0 else .7);k=np.maximum(k,.75*sat(1.05-p.ao)*sat(.5+.6*f));c=mix(c,.82*sat(k),(206,202,184));r=r+.5*sat(k);m=m*(1-.8*sat(k));h=h+.12*sat(k)*(1+.4*f) # lime crust
  k=step(spots(p,9,.9,.025),0,.4);c=mix(c,.75*k,(84,76,62));r=r+.35*k;m=m*(1-.7*k);h=h-.05*k;k=sat(p.crest*.8)*sat(.3+.6*f)*(k0[:3] in('han','arm'));c=mix(c,.45*k,(178,150,96)) # brass showing where hands turn it
 return c,sat(r),sat(m),h,s
def drain(p,w):
 c,r,m,h,s=metal(p,w,(178,178,174),'Metal041A',6.,1.,.24,.04,.4,.3,.4);X=-437 if p.x.mean()<0 else 437;x,y=p.x-X,p.y-69;d=np.hypot(x,y);a=np.arctan2(y,x);hole=np.zeros(p.shape,'f')
 for R_,N_,o in((19.5,14,0),(12.2,9,.2)):aa=(a+o)/(2*pi/N_);u=(aa-np.round(aa))*2*pi/N_*R_;hole=np.maximum(hole,step(np.hypot(u,d-R_),2.6,2.1))
 hole=hole*(d<25);slot=(np.abs(x*.6+y*.8)<.55)*(d<3.6);ring=ga(d-3.9,.25);k=np.maximum(hole,slot);h=h-.8*k-.3*ring;c=mix(c,.95*k,(10,10,10));c=mix(c,.6*ring,(40,36,30));r=r*(1-k)+.9*k;m=m*(1-k)
 if w:
  f=cl(p,5.,21);k=sat(.25+.6*f+.5*np.exp(-np.abs(d-26)/2))*(1-hole);c=mix(c,.5*k,(120,104,76));r=r+.25*k;m=m*(1-.5*k);k=ga(np.hypot(x,y)-2.8,.6)*hole*0+sat(cv.GaussianBlur(hole,(0,0),.6*p.s)*1.8-hole)*sat(.4+.6*f);c=mix(c,.6*k,(214,208,190));m=m*(1-.5*k);k=ga(d-29.6,.8)*sat(.4+.6*f);c=mix(c,.75*k,(124,74,42));r=r+.3*k;m=m*(1-.7*k)
  if X<0: # hair caught in the left one
   g=np.random.default_rng(3);k=np.zeros(p.shape,'f')
   for _ in range(9):A,B,C_=g.uniform(0,6.3),g.uniform(8,19),g.uniform(5,13);cx,cy=B*np.cos(A),B*np.sin(A);k=np.maximum(k,ga(np.hypot(x-cx,(y-cy)*g.uniform(.7,1.4))-C_,.11)*(np.sin(np.arctan2(y-cy,x-cx)+A)>g.uniform(-.5,.5)))
   c=mix(c,.9*k,(38,30,24));m=m*(1-.8*k);r=r+.2*k
 return c,sat(r),sat(m),h,s
def index(p,w):
 c,r,m,h,s=plastic(p,w,(214,212,204),.34);X=-437.5 if p.x.mean()<0 else 437.5;x=p.x-X;z=p.z-1167.5;t=np.radians(20 if X<0 else 0);u,v=x*np.cos(t)+z*np.sin(t),-x*np.sin(t)+z*np.cos(t);d=np.hypot(u,v);on=step(np.abs(d-4.3),.95,.75);k=step(np.abs(u),.9,1.1);c=mix(c,on*k*(u<0),(168,42,38));c=mix(c,on*k*(u>=0),(46,82,150)) # red arc for hot, blue arc for cold
 if w:f=cl(p,8.,21);k=step(spots(p,6,.9,.10),0,.4)*on;c=mix(c,.7*k,(196,190,176));k=step(d,5.6,6.6)*sat(.6+.4*f);c=mix(c,.6*k,(110,100,82))
 return c,sat(r),m,h,s
def olive(p,w):
 a=n(p.S('PaintedMetal014','Roughness',8,61));c=full(p,(104,101,90))*(1+.02*a)[...,None];r=.46+.035*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.008*a;s=1.1*p.slope('Plastic010',4,9.,64);cx=-259.5 if p.x.mean()<0 else 645.5;x,z=p.x-cx,p.z-1333.5;face=step(-p.N[...,1],.7,.95);k=14;im=Image.new('L',(200*k,124*k),0);d=ImageDraw.Draw(im);P=lambda X,Z:((X+100)*k,(62-Z)*k)
 L=wordmark((255,255,255),60,16,(0,0,0),.95).convert('L').resize((60*k,16*k));im.paste(L,(int(20*k),int(20*k)));d.text(P(30,-26.5),'WATER ON',font=A_(6.2*k),fill=255,anchor='mm');d.text(P(30,14.5),'BAY '+('1' if cx<0 else '2'),font=A_(6.2*k),fill=255,anchor='mm');d.text(P(-50,-12),'HOLD HANDS',font=A_(6.6*k),fill=255,anchor='mm');d.text(P(-50,-22),'UNDER SPOUT',font=A_(6.6*k),fill=255,anchor='mm');d.rounded_rectangle((*P(3.4,10.2),*P(56.6,-22.2)),3*k,outline=255,width=int(.8*k))
 t=stamp(p,im,200.,124.,np.clip(x+100,0,200),np.clip(z+62,0,124))/255*face
 if w:t=t*(1-.45*step(spots(p,17,1.3,.05),0,.4))
 c=mix(c,.94*t,(222,220,208));h=h+.02*t
 if w:
  q=soil(p);f1,f2=cl(p,2.,21),cl(p,4.,22);c=c*(1+.05*q.cloud)[...,None];c,r,m,h=chipped(p,q,c,r,m,h,.95*p.crest*sat(.2+.7*f2)+.4*np.exp(-np.hypot(np.abs(x)-88,np.abs(z)-51)/6)*sat(.4+.6*f2),-.1,1.8,(150,148,138));k=sat(.35+.45*f1);c=mix(c,.24*k,(84,78,62));k=runs(x,z,7,95,5,50,(15,60),(.5,1.2))*face;c=mix(c,.2*sat(k),(150,132,98));r=r+.15*sat(k);k=np.exp(-np.maximum(np.maximum(np.abs(x-30)-24,np.abs(z+6)-13),0)/6)*sat(.4+.6*f2);c=mix(c,.45*k,(56,52,42));r=r-.05*k;k=arcs(p,x,z,9,24,95,58,(6,50),(.15,.5),.8)*face;c=mix(c,.5*k,(164,160,144));h=h-.05*k;return dirt(p,q,c,sat(r),sat(m),h,s)
 return c,sat(r),m,h,s
def redglass(p,w):
 cx=-259.5 if p.x.mean()<0 else 645.5;x,z=p.x-cx-30,p.z-1333.5+6;d=np.hypot(x/23,z/13);rib=np.sin(p.u*2*pi/1.6);v=.45+.55*np.exp(-(d/.75)**2);dim=.85 if cx<0 else 1.;c=full(p,(196,36,30))*(.75+.25*v+.05*rib)[...,None];r=np.full(p.shape,.22,'f');m=np.zeros(p.shape,'f');h=.5+.12*rib;s=p.slope('Plastic010',6,4.,4);lt=np.array((255,52,34),'f')*(v*(1+.10*rib)*dim)[...,None]
 if w:q=soil(p);e=np.minimum(np.minimum(p.u,p.t['w']-p.u),np.minimum(p.v,p.t['h']-p.v));k=np.exp(-np.maximum(e,0)/1.2)*sat(.6+.5*q.film);c=mix(c,.7*k,(50,34,26));lt=lt*(1-.7*k[...,None]);k=sat(p.S('Scratches003',k=9,i=3)*1.4);c=mix(c,.3*k,(214,120,104));r=r+.2*k;lt=lt*(1-.15*k[...,None])*(1+.04*q.cloud)[...,None]
 return c,sat(r),m,h,s,None,np.clip(lt,0,255)
def white(p,w):
 c,r,m,h,s=plastic(p,w,(196,195,188),.42,'Plastic013A',.8,9.);x,z=p.x+2,p.z-1318;face=step(-p.N[...,1],.7,.95)*(p.y<245);k=18;im=Image.new('L',(94*k,154*k),0);d=ImageDraw.Draw(im);P=lambda X,Z:((X+47)*k,(77-Z)*k)
 L=wordmark((255,255,255),44,12,(0,0,0),.95).convert('L').resize((44*k,12*k));im.paste(L,(int(25*k),int(13.6*k)));
 for i,t in enumerate(('ANTI-','MICROBIAL','HAND SOAP')):d.text(P(16,30-6.2*i),t,font=A_(4.6*k),fill=255,anchor='mm')
 d.text(P(0,-46) if 0 else P(0,-24.5),'PUSH',font=A_(5*k),fill=255,anchor='mm');t=stamp(p,im,94.,154.,np.clip(x+47,0,94),np.clip(z+77,0,154))/255*face
 if w:t=t*(1-.4*step(spots(p,17,1.2,.04),0,.4))
 c=mix(c,.95*t,(36,64,124))
 if w:
  f=cl(p,3.,21);k=sat(.4+.4*f);c=mix(c,.20*k,(186,166,122));k=np.exp(-(x/24)**2-((z+46)/22)**2)*sat(.4+.6*f)*face;c=mix(c,.34*k,(122,110,92));r=r-.1*k;k=step(p.N[...,2],.5,.9)*sat(.5+.5*soil(p).film);c=mix(c,.5*k,(146,138,122));r=r+.2*k;k=np.exp(-((x-2)/7)**2)*step(z,-60,-66);c=mix(c,.5*k,(206,150,150));r=r-.15*k
 return c,sat(r),m,h,s
def soap(p,w):
 z=p.z-1318-14;t=step(z,-8.6,-9.4);c=full(p,(54,52,50));c=mix(c,t,(196,120,128));k=ga(z+9,.5);c=mix(c,.6*k,(228,176,180));r=np.full(p.shape,.18,'f');h=np.full(p.shape,.5,'f');s=p.slope('Plastic010',6,3.,4);m=np.zeros(p.shape,'f')
 if w:k=sat(p.S('Scratches003',k=9,i=3)*1.3);c=mix(c,.3*k,(170,160,150));r=r+.2*k;k=sat(1.1-p.ao)*.5;c=mix(c,k,(60,52,46))
 return c,sat(r),m,h,s
def soap2(p,w):
 c,r,m,h,s=plastic(p,w,(178,176,168),.4)
 if w:k=step(p.z,1236,1234)*sat(.6+.5*cl(p,6.,21));c=mix(c,.8*k,(204,130,138));r=r-.15*k
 return c,sat(r),m,h,s
def black(p,w):
 c,r,m,h,s=plastic(p,w,(50,50,49),.46,'Plastic012B',1.,11.)
 if w:k=sat(p.crest)*sat(.4+.5*cl(p,5.,21));c=mix(c,.55*k,(112,110,104));r=r-.1*k
 return c,sat(r),m,h,s
def blackzinc(p,w):
 c,r,m,h,s=metal(p,w,(58,57,55),'Metal041A',6.,1.,.42,.05,.4,.4,.4)
 if w:k=sat(p.crest)*.7+.35*step(spots(p,7,1.,.10),0,.4);c=mix(c,.6*sat(k),(134,122,104))
 return c,sat(r),m,h,s
def sealant(p,w):
 a=n(p.S('Rubber004','Roughness',7,3));c=full(p,(190,186,172))*(1+.02*a)[...,None];r=.44+.04*a;h=np.full(p.shape,.5,'f')+.03*a;s=p.slope('Rubber004',6,5.,3);m=np.zeros(p.shape,'f')
 if w:f=cl(p,2.,22);k=sat(.45+.5*f);c=mix(c,.5*k,(128,108,76));k=step(spots(p,5,2.,.22),0,.4);c=mix(c,.85*k,(36,37,33)) # mould
 return c,sat(r),m,h,s
def notice(p,w):
 k=16;W,H=148,96;I=(30,34,44);im=Image.new('RGB',(W*k,H*k),(214,212,202));d=ImageDraw.Draw(im);T=lambda x,y,t,q,b=1,f=I,a='mm':d.text((x*k,y*k),t,font=A_(q*k,b),fill=f,anchor=a)
 d.rectangle((5*k,5*k,(W-5)*k,20*k),fill=(36,74,136));T(74,12.6,'BEFORE EVERY PROCEDURE',7.,1,(224,222,212))
 for i,t in enumerate(('Take off rings and watches.','Wet hands and forearms.','Scrub with soap for three minutes.','Rinse from the fingertips down.','Dry with a clean towel.')):d.ellipse(((8.2)*k,(25.4+11*i)*k,(16.6)*k,(33.8+11*i)*k),fill=(36,74,136));T(12.4,29.7+11*i,str(i+1),6.,1,(224,222,212));T(20,29.7+11*i,t,6.4,0,I,'lm')
 T(74,86.5,'STILWATER CORRECTIONAL  INFIRMARY',4.4,1)
 c,r,m,h,s=paperlike(p,im,w,(206,204,194),.30);u,v=p.u,p.v
 for X,Y in((0,0),(W,0),(0,H),(W,H)):
  a=(1 if (X>0)==(Y>0) else -1);t=(np.abs((u-X)+a*(v-Y)*1.)/1.414);e=step(np.abs(((u-X)-a*(v-Y))/1.414)*0+t,9.5,9.2)*(np.hypot(u-X,v-Y)<24);c=mix(c,.42*e,(188,170,122));r=r+.1*e;h=h+.06*e
 if w:
  f=cl(p,3.,21);k=drops(p,5,5.,.08);c=mix(c,.35*k,(150,142,124));h=h-.04*k;d_=v+4*f;k=ga(d_-15,1.4)+.35*step(d_,15,8);c=mix(c,.42*k,(168,146,104));h=h+.05*np.sin(u/7+f)*step(v,26,6)
 return c,sat(r),m,h,s
def service(p,w):
 k=24;W,H=74,50;I=(28,30,36);im=Image.new('RGB',(W*k,H*k),(206,202,188));d=ImageDraw.Draw(im);L=Image.open(LB/'drain-doctor.png').convert('RGBA');bx=L.getchannel('A').getbbox();L=L.crop(bx) if bx else L;q=min(66*k/L.width,24*k/L.height);L=L.resize((int(L.width*q),int(L.height*q)),Image.LANCZOS);im.paste(L,(int(W*k/2-L.width/2),int(2.6*k)),L)
 d.line((4*k,29*k,70*k,29*k),fill=I,width=int(.4*k));d.text((5*k,34.5*k),'TRAPS CLEARED',font=A_(4.6*k),fill=I,anchor='lm');d.text((5*k,42.5*k),'BY',font=A_(4.*k,0),fill=I,anchor='lm');d.line((12*k,45*k,36*k,45*k),fill=I,width=int(.25*k));d.line((40*k,45*k,70*k,45*k),fill=I,width=int(.25*k));f=HAND(6.*k);d.text((24*k,41.*k),'R.M.',font=f,fill=(34,44,110),anchor='mm');d.text((55*k,40.6*k),'3-14-06',font=f,fill=(34,44,110),anchor='mm')
 return paperlike(p,im,w,(206,202,188),.28)
if __name__=='__main__':run(globals())
