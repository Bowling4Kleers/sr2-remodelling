"""Eight old bottles in cream enamel with brown rust and thin dark runs, on dull steel bars and greyed plywood. Colors and the amount of rust are the old model's; the red flammable gas sign is on its bottles too, set again. Two painted bottles serve all eight, each turned another way. See guide/paint.md."""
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
_S={}
def sign():
 "Class 3 sign: white flame, FLAMMABLE, 3. A square of 800 pixels, set on its point later."
 if 'c' in _S:return _S['c'],_S['a']
 n=1200;im=Image.new('RGB',(n,n),(176,34,38));A_=Image.new('L',(n,n),0);d=ImageDraw.Draw(im);D=lambda e:[(n/2,e),(n-e,n/2),(n/2,n-e),(e,n/2)];ImageDraw.Draw(A_).polygon(D(6),fill=255);W=(232,226,212)
 d.polygon(D(44),fill=W);d.polygon(D(56),fill=(176,34,38));f=font('arialbd.ttf',118);b=f.getbbox('FLAMMABLE');d.text((n/2-(b[0]+b[2])/2,560),'FLAMMABLE',fill=W,font=f);f=font('arialbd.ttf',170);b=f.getbbox('3');d.text((n/2-(b[0]+b[2])/2,830),'3',fill=W,font=f)
 P=np.array([(600,250),(628,300),(622,340),(650,318),(664,280),(700,340),(706,400),(684,452),(650,486),(664,440),(640,404),(622,436),(602,396),(576,440),(560,470),(566,492),(520,460),(500,410),(512,356),(540,310),(548,350),(572,330),(588,292)],float);P[:,0]=600+(P[:,0]-600)*1.05;q=np.float32([(np.convolve(np.r_[P[-2:,k],P[:,k],P[:2,k]],[.15,.7,.15],'same')[2:-2]) for k in(0,1)]).T
 d.polygon([tuple(v) for v in q],fill=W);d.rectangle((490,508,710,522),fill=W);_S['c']=np.asarray(im,'f');_S['a']=np.asarray(A_,'f')/255;return _S['c'],_S['a']
def rust(p,G2,G3,G4):
 a=n(p.S('Metal049B','Roughness',2.,31));c=full(p,(84,60,53))*(1+.05*a+.06*G3+.04*G4)[...,None];c=mix(c,.5*step(G2+.5*G3,.2,1.5),(100,72,60));return mix(c,.55*step(-G2+.5*G4,.2,1.6),(62,46,44)),.80+.04*G3+.02*a
def tank(p,w):
 second='tankb' in p.key;cx,cy,z0,t0=(803.,0.,184.,108.) if second else (-827.,5.,184.,75.);sd=100 if second else 0
 x,y,z=p.x-cx,p.y-cy,p.z-z0;R=np.hypot(x,y);an=np.arctan2(y,x);a_=(np.degrees(an)-t0+180)%360-180;X,Y=195*np.cos(an),195*np.sin(an);s_=a_*np.pi/180*195 # round the side, 0 at the sign
 o=n(p.S('Plastic012A','Roughness',3,4));b=n(p.S('SurfaceImperfections008',k=2.,i=5));c=full(p,(177,177,161))*(1+.016*o+.01*b)[...,None];r=.50+.03*o+.02*b;m=np.zeros(p.shape,'f');h=.6+.006*o;s=p.slope('Plastic004',2.6,24.,6)
 d=2.6*grain(p,61+sd,150)+.5*grain(p,63+sd,45);s=s+folds(p,d) # knocks
 S,A_=sign();q=.090*np.sqrt(2)/1200*1000;k=np.zeros(p.shape,'f')
 if 'bside' in p.key:
  px,py=s_/q+600,(278-z)/q+600;f=.45/max(p.s*q,.1);im=cv.GaussianBlur(S,(0,0),f) if f>.5 else S;al=cv.GaussianBlur(A_,(0,0),f) if f>.5 else A_;k=cv.remap(al,np.float32(px),np.float32(py),cv.INTER_LINEAR,borderValue=0);col=np.dstack([cv.remap(im[...,i].copy(),np.float32(px),np.float32(py),cv.INTER_LINEAR,borderValue=0) for i in range(3)])
 if not w:return (c*(1-k)[...,None]+col*k[...,None] if 'bside' in p.key else c),r,m,h,s
 p.ao=np.maximum(p.ao,.55);G0,G1,G2,G3,G4=[grain(p,i+sd,g) for i,g in((3,330),(5,130),(7,46),(9,17),(11,6))]
 c=c*(1+.03*G0+.02*G1)[...,None];c=mix(c,.22*step(G1+.5*G2,.2,1.8),(150,146,118)) # yellowed clouds
 # runs: noise round the bottle that hardly changes with height, laid on a circle so it has no seam
 v=soft(13+sd,(X+.05*z)/30,(Y+.04*z)/30)+.45*soft(14+sd,(X+.02*z)/9,Y/9);dn=np.maximum(400-z,0);u=.4*soft(15+sd,X/60,(Y+z*.35)/60)
 c=mix(c,.42*step(v+u,.75,1.9)*np.exp(-dn/420),(62,68,54));fine=soft(16+sd,(X+.03*z)/5,(Y+.03*z)/5)+.6*u+.35*G2;c=mix(c,.42*step(fine,1.3,2.1),(64,68,56));cr=step(soft(17+sd,(s_+z*.2)/70,z/5.)+.5*G2,1.5,2.2);c=mix(c,.30*cr*('bside' in p.key),(74,72,58))
 if 'bside' in p.key:
  ed=step(.8*G3+.5*G4+.5*G2,1.45,1.8);k=k*(1-ed);c=c*(1-k)[...,None]+(col*(1+.03*G2)[...,None])*k[...,None];c=mix(c,.14*k*step(v,.3,1.6),(80,60,48));r=r*(1-k)+(.40+.02*o)*k
 # rust: shoulder, along the weld, lower edge, and a few fields on the side
 e=.62*G1+.5*G2+.36*G3+.34*G4+.20*grain(p,18+sd,2.4)+.55*ga(z-206,16)+.75*ga(z-366,34)*step(G0,-1.,.8)+.85*ga(z-20,36)+.35*step(v,.4,1.6)+.4*p.crest-.9*ga(np.hypot(s_,z-278)/86,1.)*('bside' in p.key);g=step(e,1.22,1.33);halo=step(e,.72,1.14)*(1-g)
 c=mix(c,.42*halo,(134,104,78));rc,rr=rust(p,G2,G3,G4);c=c*(1-g)[...,None]+rc*g[...,None];r=r*(1-g)+rr*g;h=h-.05*g;s=s+folds(p,-.30*cv.GaussianBlur(g,(0,0),1.))+.6*g[...,None]*p.slope('Metal049B',2.,10.,31)
 drip=np.zeros(p.shape,'f')+step(v+.2*G2,.5,1.7)*ga(z-150,75)*step(G1,-.3,1.);c=mix(c,.30*drip*(1-g),(120,82,60))
 q=soil(p);q.dust=.6*q.dust;return dirt(p,q,c,sat(np.clip(r,.25,.95)),m,h,s,grime=(50,46,36),dust=(140,132,112))
def boss(p,w):
 G2,G3,G4=grain(p,45,24),grain(p,46,9),grain(p,47,4);c,r=rust(p,G2,G3,G4);k=step(G2+.6*G3,-.1,.4);c=mix(c,.8*k,(160,158,142));r=r*(1-.35*k);m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=p.slope('Metal049B',2.,8.,31)
 return (c,r,m,h,s) if not w else dirt(p,soil(p),c,r,m,h,s,grime=(46,40,32),dust=(130,122,102))
def brass(p,w):
 a=n(p.S('Plastic012A','Roughness',4.,3));c=full(p,(122,100,62))*(1+.02*a)[...,None];r=.46+.03*a;m=np.full(p.shape,.75,'f');h=.5+.01*a;s=p.slope('Plastic004',4.,10.,3)
 if not w:return c,r,m,h,s
 G2,G3=grain(p,51,16),grain(p,52,5);k=step(G2+.6*G3-.6*p.crest,-.5,1.2);c=mix(c,.7*k,(74,64,46));r=r+.2*k;m=m*(1-.6*k);k=step(.8*G3+.9*p.crease,.9,1.8);c=mix(c,.4*k,(84,110,92));m=m*(1-k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(40,34,26),dust=(124,114,92))
def steel(p,w):
 a=n(p.S('Plastic012A','Roughness',3.,7));b=n(p.S('SurfaceImperfections008',k=2.,i=5));c=full(p,(96,91,87))*(1+.02*a+.01*b)[...,None];r=.50+.035*a+.03*b;m=np.full(p.shape,.55,'f');h=.5+.01*a;s=p.slope('Plastic004',3.,7.,7)
 if '_far' in p.key:p.ao=np.full(p.shape,.95,'f')
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);G0,G1,G2,G3,G4=[grain(p,i,g) for i,g in((71,420),(72,130),(73,38),(74,12),(75,4.5))];c=c*(1+.035*G0+.03*G1+.015*G2)[...,None]
 k=step(.8*p.crest+.5*G2+.4*G3+.2*G1,.9,1.7);c=mix(c,.4*k,(130,126,120));r=r-.08*k;k=step(.55*G1+.55*G2+.4*G3+.25*G4+.7*p.crease+.6*np.exp(-np.maximum(p.z,0)/60),1.45,1.75);rc,rr=rust(p,G2,G3,G4);c=c*(1-.8*k)[...,None]+rc*(.8*k)[...,None];r=r*(1-k)+rr*k;m=m*(1-k)
 sc=step(p.S('Scratches003',i=5,k=2.),.5,.95)*step(G1+.4*G2,.0,1.4);c=mix(c,.35*sc,(140,136,130));z=step(.8*G1+.5*G2,.0,1.8);c=mix(c,.22*z,(72,62,52));m=m*(1-.4*z);r=r+.08*z;return dirt(p,soil(p),c,sat(np.clip(r,.28,.95)),sat(m),h,s,grime=(42,37,31),dust=(128,119,104))
def bolt(p,w):
 c,r,m,h,s=steel(p,w);return c*.86,r,m,h,s
def timber(p,w,x,y,tone=(118,105,95),ply=False,sd=0):
 "Rotary cut birch faces: wide lazy grain along x, greyed and trodden."
 if '_far' in p.key:p.ao=np.full(p.shape,.95,'f')
 W=30*soft(21+sd,x/520,y/230)+8*soft(22+sd,x/170,y/90);f=.6*soft(23+sd,x/900,(y+W)/20)+.45*soft(24+sd,x/420,(y+W)/5.2);fi=soft(25+sd,x/70,(y+W)/1.6);cl=soft(26+sd,x/300,(y+.5*W)/120);kn=step(soft(28+sd,x/60,(y+W)/28),2.05,2.7)
 t=sat(.5+.21*f+.12*cl);c=np.array(tone,'f')*(.80+.40*t)[...,None]*(1+.05*fi)[...,None];c=mix(c,.5*kn,(66,52,42));r=.80+.02*fi;m=np.zeros(p.shape,'f');h=.5+.03*f+.01*fi;s=folds(p,.10*f+.035*fi)+p.slope('Plastic004',3.,10.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);G0,G1,G2,G3=[grain(p,i+sd,g) for i,g in((81,380),(82,130),(83,40),(84,13))];c=c*(1+.04*G0+.025*G1)[...,None];c=mix(c,.36*step(G1+.5*G2+.3*f,.1,1.7),(76,66,58));c=mix(c,.30*step(-G1+.4*G2,.3,1.8),(140,128,116))
 k=step(p.S('Scratches003',i=5,k=2.),.45,.92)*step(G1+.5*G0,.2,1.6);c=mix(c,.3*k,(152,138,122));return c,r,m,h,s
def ply(p,w):
 lv=int(np.median(p.z)>600)+int(np.median(p.z)>1200);c,r,m,h,s=timber(p,w,p.x+310*lv,p.y,sd=7*lv)
 for X in(-1000,-330,340,1000): # screws, flush with the board
  for Y in(-280,280):d=np.hypot(p.x-X,p.y-Y);k=step(4.8-d,-.5,.6);c=mix(c,k,(92,82,74));r=r*(1-k)+.55*k;m=m+.6*k;cr=np.maximum((np.abs(p.x-X)<.8)*(np.abs(p.y-Y)<2.8),(np.abs(p.y-Y)<.8)*(np.abs(p.x-X)<2.8));c=mix(c,.8*cr,(26,22,19));c=mix(c,.5*ga(d-5.6,1.4),(48,38,30));h=h-.2*ga(d-5.2,1.)
 if not w:return c,r,m,h,s
 G2,G3=grain(p,91,50),grain(p,92,14)
 for X,Y,l in((-827,5,0),(803,0,0),(274,-9,1),(-831,-25,1)): # rust the foot rings left
  if l==lv:d=np.hypot(p.x-X,p.y-Y);k=ga(d-139,5)*step(G2+.5*G3,-1.,.9)+.45*ga(np.maximum(d-139,0),26)*(d>139)*step(G2+.4*G3,.0,1.4);c=mix(c,.6*sat(k),(86,54,40))
 for X,l in((-287,0),(289,0),(-216,1),(799,1)):
  if l==lv:k=ga(p.x-X,16)*(np.abs(p.y-20)<190)*step(G2+.5*G3,-.4,1.2);c=mix(c,.45*k,(88,60,46))
 e=np.minimum(1066-np.abs(p.x),293-np.abs(p.y));c=mix(c,.55*np.exp(-np.maximum(e,0)/9.),(52,44,37));return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(50,42,35),dust=(142,132,118))
def plyu(p,w):
 c,r,m,h,s=timber(p,w,p.x+700,p.y+90,(108,95,85),sd=31);return c,r,m,h,s
def plyv(p,w):
 c,r,m,h,s=timber(p,w,p.z*1.+(0 if p.N[...,0].mean()>0 else 900),p.y,(104,91,82),sd=43);return (c,r,m,h,s) if not w else dirt(p,soil(p),c,sat(r),m,h,s,grime=(48,40,33),dust=(136,126,112))
def edge(p,w):
 "Sawn plywood edge: seven layers, every second one end grain."
 x=np.minimum.reduce([np.abs(p.x-X) *1. for X in(-544,11,546)])
 sx=np.select([np.abs(p.x-X)<=21 for X in(-544,11,546)],[p.x-X for X in(-544,11,546)],0)+20;i=np.floor(sx/5.72);f=soft(int(3),p.z/50,i*7.3);g=soft(5,sx/1.1,p.z/2.);odd=i%2>0;c=full(p,(116,101,89))*(np.where(odd,.74+.05*g,1.+.07*f))[...,None];l=ga((sx/5.72)%1-0.,.09)+ga((sx/5.72)%1-1.,.09);c=mix(c,.45*l,(58,48,40));r=np.full(p.shape,.85,'f');m=np.zeros(p.shape,'f');h=.5-.05*l;s=p.slope('Plastic004',3.,12.,3)+folds(p,-.25*l)
 if not w:return c,r,m,h,s
 G2,G3=grain(p,95,40),grain(p,96,9);k=step(G2+.7*G3+.8*p.crest,1.1,1.6);c=mix(c,.16*k,(150,134,116));c=mix(c,.3*step(-G2+.4*G3,.2,1.6),(70,60,52));return dirt(p,soil(p),c,r,m,h,s,grime=(46,39,32),dust=(134,124,110))
def wedge(p,w):
 c,r,m,h,s=timber(p,w,p.x*1.,p.y+p.z,(134,116,96),sd=57);return (c,r,m,h,s) if not w else dirt(p,soil(p),c,sat(r),m,h,s,grime=(50,42,33),dust=(140,130,112))
if __name__=='__main__':run(globals())
