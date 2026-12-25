"""Moulded blue plastic, sun-faded above and brown with splash and grime near the ground, white roof with green dirt in its ribs, old wood skids, stained bench. Four pale yellow company signs and the raised maker's name are the game's own; both are set again from the old picture. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def word(t,name,w,h,bold=6):
 f=font(name,400);b=f.getbbox(t);im=Image.new('L',(b[2]-b[0]+60,b[3]-b[1]+60),0);ImageDraw.Draw(im).text((30-b[0],30-b[1]),t,fill=255,font=f,stroke_width=bold,stroke_fill=255);return im.crop(im.getbbox()).resize((int(w),int(h)),Image.LANCZOS)
_T={}
# The same outlines as in shape.py: they are drawn on the flat walls, which only the farthest levels show.
FIELD=[(-690,1766),(0,1812),(690,1766),(690,2440),(-690,2440)];LOW=[(-690,176),(-80,214),(-80,1790),(-690,1750)];POST=[(-712,250),(-598,250),(-598,2606),(-712,2574)]
MID=[(-451,102),(451,102),(451,262),(100,840),(100,1736),(451,2288),(451,2530),(430,2578),(360,2628),(200,2676),(0,2696),(-200,2676),(-360,2628),(-430,2578),(-451,2530),(-451,2288),(-100,1736),(-100,840),(-451,262)];EDGE=[(-451,560),(-256,876),(-256,1704),(-451,1960)]
mir=lambda P:[(-x,y) for x,y in P]
S_=2. # millimetres per pixel of the maps: x -800..800, z 0..2900
def maps():
 if _T:return _T
 def hill(P,h,b):
  m=np.zeros((1450,800),'u1');cv.fillPoly(m,[np.int32([((x+800)/S_,(2900-z)/S_) for x,z in P])],1);return np.clip(cv.distanceTransform(m,cv.DIST_L2,5)*S_/b,0,1)*h
 wall=np.maximum.reduce([hill(FIELD,24,44),hill(LOW,17,16),hill(mir(LOW),17,16)]);fr=np.maximum(hill(POST,11,9),hill(mir(POST),11,9));dr=np.maximum.reduce([hill(MID,14,9),hill(EDGE,14,9),hill(mir(EDGE),14,9)])
 sq=lambda x0,x1,z0,z1:[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
 dr=dr-hill(sq(-31,37,750,1820),9,5)-hill(sq(299,391,1350,1500),12,8)
 lou=np.maximum(hill(sq(-656,-100,2484,2616),1,4),hill(sq(100,656,2484,2616),1,4))
 im=Image.new('L',(800,1450),0);q=word('Porta-Dump','BOOKOSB.TTF',1010/S_,186/S_,14);im.paste(q,(int((800-505)/S_),int((2900-2162)/S_)));let=cv.GaussianBlur(np.asarray(im,'f')/255,(0,0),.8)
 g=np.zeros((1450,800),'f');cv.rectangle(g,(int((800-586)/S_),int((2900-2274)/S_)),(int((800+586)/S_),int((2900-1870)/S_)),1.,3);let=let*5-cv.GaussianBlur(g,(0,0),1.)*5
 _T.update(wall=wall.astype('f'),frame=fr.astype('f'),door=dr.astype('f'),lou=lou.astype('f'),let=let.astype('f'));Q=4;im=Image.new('L',(534*Q,362*Q),0);d=ImageDraw.Draw(im)
 d.rounded_rectangle((38*Q,24*Q,496*Q,328*Q),14*Q,outline=255,width=int(3.4*Q))
 for t,n,w,h,y,b in(('Smith & Son','BOOKOSB.TTF',432,58,44,13),('Sanitation Supply','BOOKOSB.TTF',378,38,118,8),("We're proud of dealing",'BOOKOSBI.TTF',408,40,198,0),("with people's crap.",'BOOKOSBI.TTF',350,40,254,0)):q=word(t,n,w*Q,h*Q,b);im.paste(q,(int(267*Q-q.width/2),y*Q))
 d.line((86*Q,176*Q,450*Q,176*Q),fill=200,width=int(1.6*Q));_T['sign']=np.asarray(im,'f')/255
 Q=6;im=Image.new('RGB',(120*Q,108*Q),(30,32,33));d=ImageDraw.Draw(im);c=lambda x,z:(x*Q,(106-z)*Q);x,z=c(60,46)
 d.pieslice((x-46*Q,z-46*Q,x+46*Q,z+46*Q),180,360,fill=(206,202,190));d.pieslice((x-42*Q,z-42*Q,x+42*Q,z+42*Q),180,318,fill=(52,128,78));d.pieslice((x-42*Q,z-42*Q,x+42*Q,z+42*Q),318,360,fill=(168,44,36));d.pieslice((x-17*Q,z-17*Q,x+17*Q,z+17*Q),180,360,fill=(30,32,33))
 w=word('VACANT','arialbd.ttf',38*Q,8*Q,4);im.paste((226,224,214),(int(x-w.width/2-6*Q),int(z-34*Q)),w);d.ellipse((x-12*Q,z+4*Q,x+12*Q,z+28*Q),fill=(118,116,110));d.rectangle((x-9*Q,z+14.5*Q,x+9*Q,z+17.5*Q),fill=(34,33,32))
 for a,b in((9,10),(111,10),(9,56),(111,56)):e,g_=c(a,b);d.ellipse((e-3.4*Q,g_-3.4*Q,e+3.4*Q,g_+3.4*Q),fill=(132,130,122))
 _T['dial']=np.asarray(im,'f');return _T
def look(im,x,y,k=0):
 im=cv.GaussianBlur(im,(0,0),k) if k>.5 else im;return cv.remap(im,np.float32(x),np.float32(y),cv.INTER_LINEAR,borderValue=0)
def flat_u(p):return np.where(np.abs(p.N[...,0])>np.abs(p.N[...,1]),np.sign(p.N[...,0])*p.y,-np.sign(p.N[...,1])*p.x)
def plastic(p,w,tone,ins=False):
 a=n(p.S('Plastic012A','Roughness',3,4));b=n(p.S('SurfaceImperfections008',k=2.,i=5));c=full(p,tone)*(1+.016*a+.01*b)[...,None];r=.46+.03*a+.03*b;m=np.zeros(p.shape,'f');h=.6+.006*a;s=p.slope('Plastic004',3.,28.,6);T=maps();far='_far' in p.key
 if far:p.ao=np.full(p.shape,.96,'f')
 u=flat_u(p);X,Y=(u+800)/S_,(2900-p.z)/S_;H=np.zeros(p.shape,'f');lo=H.copy();wall=np.abs(p.N[...,2])<.5
 if not ins:
  if 'pan' in p.key:H=look(T['let'],X,Y)*wall
  base=[q for q in('pan','frame','door') if q in p.key and p.key.split('/')[-1].split('_')[0].split('.')[0]=='w']
  if base:H=H+look(T[{'pan':'wall'}.get(base[0],base[0])],X,Y);lo=look(T['lou'],X,Y) if base[0]=='pan' else lo
  s=s+folds(p,H);gz=cv.GaussianBlur(np.gradient(H,axis=0),(0,0),1.)*p.s
  if base:e=np.hypot(*np.gradient(cv.GaussianBlur(H,(0,0),1.)))*p.s;c=c*(1-.30*sat(1.2*e))[...,None]
  c=mix(c,.9*lo,(24,88,114))
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.40)
 if not ins and base:k=H>3.;p.ao=np.where(k,.96,p.ao);p.crease=np.where(k,0,p.crease) # under a raised field: only the farthest level shows it
 q=soil(p);G0,G1,G2,G3,G4=[grain(p,i,z) for i,z in((3,420),(5,140),(7,46),(9,15),(11,5))]
 c=c*(1+.03*G0+.022*G1+.01*G2)[...,None];sun=step(p.z,1500,2700)*(.55+.25*G1+.15*G2);k=.20*sat(sun)*(0 if ins else 1);c=mix(c,k,(112,178,200));r=r+.12*k+.03*G1
 # the game darkens the lower half: road film, then splashed mud with a ragged upper edge
 z=np.maximum(p.z-70,0);film=np.exp(-z/620)*(.8+.16*G1+.1*G2);c=mix(c,.50*sat(film),(38,74,78));mud=step(np.exp(-z/210)+.10*G2+.13*G3+.09*G4,.42,.95);c=mix(c,.55*mud,(92,82,62));r=r+.22*mud+.06*sat(film)
 run=soft(13,u/26,p.z/900)+.4*soft(14,u/9,p.z/500);c=mix(c,.20*wall*step(run,.6,2.)*step(p.z,2700,900),(52,92,98))
 for x in(-742,742):c=mix(c,.30*ga(u-x,5)*step(soft(15,p.z/55,0*u),.1,1.),(110,92,72)) if not ins else c # drip marks under the screws
 e=1.05*p.crest+.24*G2+.2*G3;rub=step(e,.75,1.7);c=mix(c,.34*rub,(136,190,206));r=r+.06*rub
 sc=p.S('Scratches003',i=5,k=1.8);kick=ga(p.z-420,330)*(np.abs(u)<470);t=step(sc,.45,.92)*step(G1+.9*kick,.2,1.5);c=mix(c,.36*t,(150,198,210));r=r+.05*t
 q.dust=.6*q.dust;return dirt(p,q,c,sat(np.clip(r,.28,.95)),m,h,s,grime=(34,44,42),dust=(122,118,100))
def blue(p,w):return plastic(p,w,(26,140,184))
def inner(p,w):return plastic(p,w,(30,112,142),True)
def ceil(p,w):
 c,r,m,h,s=roof(p,w);return c*np.array((.82,.86,.86),'f'),r,m,h,s
def roof(p,w):
 a=n(p.S('Plastic012A','Roughness',3,7));c=full(p,(214,212,204))*(1+.012*a)[...,None];r=.44+.03*a;m=np.zeros(p.shape,'f');h=.6+.006*a;s=.8*p.slope('Plastic004',3.,26.,9)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);q=soil(p);G1,G2,G3,G4=[grain(p,i,z) for i,z in((25,170),(27,50),(29,16),(31,5))];c=c*(1+.02*G1+.012*G2)[...,None]
 foot=np.zeros(p.shape,'f')
 for i in range(8):foot=np.maximum(foot,ga(np.abs(p.y-(-717+i*205.))-55,11))
 up=step(p.N[...,2],.5,.9);film=up*(.40*foot*(.6+.4*step(G2+.5*G3,-.6,1.))*(np.abs(p.x)<720)+.12*step(G1+.5*G2,-.2,1.6));c=mix(c,sat(film),(138,138,112));eave=step(np.abs(p.x),700,860)*up*(.5+.3*G2);c=mix(c,.26*sat(eave),(124,126,100))
 d=(1-up)*step(soft(33,(p.x+p.y)/30,p.z/300)+.3*G3,.3,1.7);c=mix(c,.15*d,(120,120,98));k=up*step(G2+.5*G1,.4,2.2);c=mix(c,.16*k,(120,120,98));r=r+.16*sat(film)+.1*k
 q.dust=.6*q.dust;return dirt(p,q,c,sat(np.clip(r,.3,.95)),m,h,s,grime=(82,82,64),dust=(150,146,126))
def signe(p,w):return sign(p,w,False)
def sign(p,w,ink=True):
 a=n(p.S('Plastic012A','Roughness',3,3));c=full(p,(222,210,112))*(1+.012*a)[...,None];r=.42+.03*a;m=np.zeros(p.shape,'f');h=.6+.005*a;s=.35*p.slope('Plastic004',4.,16.,3);k=0
 if ink:Q=4;k=look(maps()['sign'],(p.u+2)*Q,(360-p.v)*Q,.45*Q/max(p.s,.2))
 if not w:return mix(c,.9*k,(38,36,30)),r,m,h,s
 G1,G2,G3,G4=[soft(i,p.u/z,p.v/z) for i,z in((41,120),(43,38),(45,12),(47,4))];c=c*(1+.02*G1)[...,None];c=mix(c,.2*step(G1+.4*G2,.0,1.6),(226,220,158));worn=step(.6*G2+.7*G3+.5*G4,2.3,3.);c=mix(c,k*(.88-.45*worn),(42,40,34))
 t=step(p.S('Scratches003',i=5,k=2.),.5,.95);c=mix(c,.4*t,(236,230,182));e=step(1.1*p.crest+.4*G3,.6,1.5);c=mix(c,.4*e,(150,138,92));z=step(soft(49,p.u/14,p.v/190)+.3*G3,.8,2.);c=mix(c,.2*z,(120,108,72));r=r+.06*G2+.08*worn;return dirt(p,soil(p),c,sat(np.clip(r,.25,.9)),m,h,s,grime=(74,66,42),dust=(168,158,118))
def dial(p,w):
 c=np.dstack([look(maps()['dial'][...,i].copy(),p.u*6,(106-p.v)*6,.45*6/max(p.s,.3)) for i in range(3)]);r=np.full(p.shape,.36,'f');m=np.zeros(p.shape,'f');h=np.full(p.shape,.6,'f');s=.2*p.slope('Plastic004',4.,16.,3)
 if not w:return c,r,m,h,s
 t=step(p.S('Scratches003',i=5,k=3.),.5,.95);c=mix(c,.3*t,(150,148,140));return dirt(p,soil(p),c,sat(r+.1*t),m,h,s,grime=(34,32,28),dust=(120,114,98))
def metal(p,w,tone,rusty):
 a=n(p.S('Plastic012A','Roughness',4.,4));c=full(p,tone)*(1+.01*a)[...,None];r=.44+.015*a
 if p.key.split('/')[-1].startswith('z'):p.ao=np.full(p.shape,.95,'f')
 m=np.full(p.shape,.8,'f');h=.5+.01*a;s=p.slope('Plastic004',4.,10.,4)
 if not w:return c,r,m,h,s
 G2,G3,G4=grain(p,51,24),grain(p,52,8),grain(p,53,3);k=step(.5*G2+.6*G3+.35*G4+.7*p.crease+rusty,1.0,2.);c=mix(c,.45*k,(96,74,58));r=r+.34*k;m=m*(1-.85*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(44,40,32),dust=(134,128,110))
def steel(p,w):return metal(p,w,(146,145,140),.15)
def stud(p,w):return metal(p,w,(170,169,162),-.1)
def dark(p,w,tone,seed,rough=.5):
 a=n(p.S('Plastic012A','Roughness',4,seed));c=full(p,tone)*(1+.03*a)[...,None];r=rough+.04*a;m=np.zeros(p.shape,'f');h=.5+.01*a;s=p.slope('Plastic004',4.,16.,seed)
 if not w:return c,r,m,h,s
 G2,G3=grain(p,60+seed,18),grain(p,61+seed,6);k=step(.9*p.crest+.4*G2+.3*G3,.5,1.5);c=mix(c,.3*k,(110,110,104));return dirt(p,soil(p),c,sat(r+.05*G2),m,h,s,grime=(36,33,26),dust=(120,114,96))
def black(p,w):return dark(p,w,(40,41,40),2)
def vent(p,w):return dark(p,w,(34,48,54),3,.7)
def chequer(p):
 "Raised diamonds of tread plate, 0 to 1."
 a,b=(p.x+p.y)/38.,(p.x-p.y)/38.;i=(np.floor(a)+np.floor(b))%2;x,y=a%1-.5,b%1-.5;return np.where(i>0,sat(1.6-np.hypot(x/.40,y/.13)*1.3),sat(1.6-np.hypot(x/.13,y/.40)*1.3)).astype('f')
def tank(p,w,tone=(104,104,101)):
 a=n(p.S('Plastic012A','Roughness',4,8));up=(p.N[...,2]>.95)*(1 if 'seat' not in p.key else 0);D=chequer(p)*up;front=(p.N[...,1]<-.9);seat='seat' in p.key;c=full(p,(56,56,54) if seat else tone)*(1+.02*a)[...,None];c=mix(c,1.*front,(158,142,112)) if not seat else c;c=mix(c,.25*D,(134,134,128));r=(.42 if seat else .56)+.04*a;m=np.zeros(p.shape,'f');h=.5+.01*a;s=p.slope('Plastic004',4.,16.,8)+folds(p,2.2*D)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);G1,G2,G3,G4=[grain(p,i,z) for i,z in((71,210),(73,70),(75,22),(77,7))]
 d=np.hypot(p.x,p.y-365);st=step(np.exp(-np.maximum(d-250,0)/170)+.18*G2+.12*G3,.42,.95)*up+front*step(ga(p.x-60,300)*(.55+.45*step(p.z,200,780))+.2*G2+.14*G3,.42,.9);c=mix(c,.72*sat(st),(84,56,34));c=mix(c,.5*step(st*(1+.3*G3),.75,1.1),(54,36,24));r=r-.14*sat(st)
 c=c*(1+.03*G1)[...,None];return dirt(p,soil(p),c,sat(np.clip(r,.25,.95)),m,h,s,grime=(44,36,24),dust=(128,118,94))
def floor(p,w):
 c,r,m,h,s=tank(p,w,(92,92,89))
 if not w:return c,r,m,h,s
 G2,G3=grain(p,81,80),grain(p,83,24);k=step(np.exp(-np.abs(p.y+140)/220)*ga(p.x,420)+.2*G2+.15*G3,.4,.95);c=mix(c,.65*k,(72,50,32));k=step(G2+.5*G3,-.2,1.4);return mix(c,.35*k,(86,76,58)),r,m,h,s
def pit(p,w):
 z=step(p.z,430,790);c=full(p,(30,34,38))*(.4+.7*z)[...,None];return c,.35+.3*z,np.zeros(p.shape,'f'),np.full(p.shape,.5,'f'),.6*p.slope('Plastic004',4.,16.,8)
def paper(p,w):
 a=n(p.S('Paper004','Color',3.,2).mean(2) if p.S('Paper004','Color',3.,2).ndim==3 else p.S('Paper004','Color',3.,2));c=full(p,(222,219,210))*(1+.012*a)[...,None];e=(np.abs(p.N[...,1])>.8);R=np.hypot(p.x-612,p.z-1082);c=mix(c,.22*e*(.5+.5*np.sin(R*2.2)),(170,165,152));return c,np.full(p.shape,.92,'f'),np.zeros(p.shape,'f'),.5+.01*a,p.slope('Paper004',3.,8.,2)
def wood(p,w):
 al=np.abs(p.N[...,0])>.0;t=p.S('Wood066','Color',2.2,6,True);t=t if t.ndim==3 else np.dstack([t]*3);g=n(t.mean(2));c=full(p,(118,98,78))*(1+.16*g)[...,None];r=.82+.03*g;m=np.zeros(p.shape,'f');s=p.slope('Wood066',2.2,14.,6,True)
 if not w:return c,r,m,.5+.03*g,s
 G1,G2,G3=grain(p,91,160),grain(p,92,40),grain(p,93,12);c=mix(c,.4*step(G1+.5*G2,-.2,1.5),(88,82,72));c=mix(c,.45*step(np.exp(-np.maximum(p.z,0)/22)+.2*G2+.15*G3,.4,.95),(62,52,38));return dirt(p,soil(p),c,sat(r),m,.5+.03*g,s,grime=(40,33,24),dust=(128,116,92))
def under(p,w):
 c,r,m,h,s=wood(p,w);return c*.8,r,m,h,s
if __name__=='__main__':run(globals())
