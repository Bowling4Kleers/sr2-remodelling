"""Brushed stainless cart of the prison infirmary: wiped clean on top, grey haze and scratches on the sides, black wheels, ivory outlets on a black strip. See guide/paint.md."""
from painter import *
X0,X1,YH,Z0,Z1=-225.,186.,337.5,463.,860.;OUT=(13.,51.5,91.5,130.)
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
 return o
def rusted(p,G2,G3,G4):c=full(p,(88,63,49))*(1+.08*G3+.05*G4)[...,None];c=mix(c,.4*step(G2+.5*G4,.2,1.6),(124,83,55));return mix(c,.4*step(-G2+.6*G3,.3,1.6),(58,45,39))
def sc1(p,name,kind,k,i):
 a=p.S(name,kind,k,i);return n(a.mean(2) if a.ndim==3 else a)
def G_(p):return [grain(p,i,k) for i,k in((3,300),(5,95),(6,32),(7,11),(8,3.8))]
def brushed(p,w,tone,rough,k=5.,deg=.9):
 a=p.S('Metal009','Color',k,11,True);a=a.mean(2) if a.ndim==3 else a;a=n(a) if False else np.clip((a-a[p.on].mean())/(a[p.on].std()+1e-6),-3,3);b=sc1(p,'Metal055A','Roughness',2.6,12)
 return full(p,tone)*(1+.022*a)[...,None],rough+.015*a+.025*b,np.ones(p.shape,'f'),.55+.01*a,p.slope('Metal009',k,deg,11,True)
def steel(p,w):
 c,r,m,h,s=brushed(p,w,(178,177,173),.33);G0,G1,G2,G3,G4=G_(p)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);top=p.N[...,2]>.8;leg=('leg' in p.key) or ('rail' in p.key);riv='rivet' in p.key;wall=(p.N[...,2]<.5)&(p.z>Z0)&(not leg)&(not riv)
 c=mix(c,.32*step(G0+.5*G1,-.3,1.5),(150,150,149));c=mix(c,.28*step(-G0+.6*G1,.1,1.6),(188,186,180));r=r+.08*step(G0+.4*G2,-.2,1.5) # clouds where the finish is dulled
 k=step(q.scr,.45,.95);c=mix(c,.30*k,(200,199,195));r=r+.10*k
 # wiping leaves arcs, disinfectant leaves dull runs
 if top.any():
  T=top.astype('f')
  for i,(x,y,R) in enumerate(((-90.,-430.,300.),(120.,60.,210.),(-60.,480.,260.))):d=np.hypot(p.x-x,p.y-y)-R;k=T*ga(d+10*G2,34)*step(G1+.5*G2+.5,-.8,1.2);c=mix(c,.14*k,(192,191,187));r=r+.10*k
  for x,y,a_,b_ in((-120,-190,74,52),(60,150,60,60)):d=np.hypot((p.x-x)/a_,(p.y-y)/b_)-1;k=T*(ga(d,.035)+.22*step(-d,0,.1))*step(G2+.6*G3+.8,-.6,1.);c=mix(c,.42*k,(118,112,102));r=r+.10*k
  k=T*step(np.maximum(np.abs(p.x+19.5)-176,np.abs(p.y)-308)+4*G2,0,14);c=mix(c,.36*k,(104,98,88));r=r+.12*k # dirt in the sunk edge
 if wall.any():
  W_=wall.astype('f');along_=np.where(np.abs(p.N[...,0])>.5,p.y,p.x+900);t=cv.GaussianBlur(np.random.default_rng(21).standard_normal((40,700),dtype='f'),(0,0),1.3);t/=t.std();dr=cv.remap(t,np.float32((along_+400)/3.%690),np.float32(np.clip((p.z-440)/14,0,38)),cv.INTER_LINEAR);k=W_*step(dr+.35*G2,1.2,2.6)*step(Z1-p.z,10,80);c=mix(c,.13*k,(134,130,122));r=r+.09*k
  k=W_*step(Z0+42+14*G2+6*G3-p.z,-10,44);c=mix(c,.34*k,(98,91,81));r=r+.14*k # splashes from mopping
  k=W_*step(np.abs(p.z-560-10*np.sin(along_/90)),16,3)*step(grain(p,31,130),.55,1.2)*step(.6*G3+.6*G4,-.3,1.);c=mix(c,.45*k,(72,70,68));r=r+.10*k # rubber from door bumpers
  for y0,s0 in((-1,1),):
   e_=(np.abs(p.y)>YH-2)&wall;k=e_*ga(np.hypot((p.x+9)/125,(p.z-742)/34),1.)*step(G2+.6*G3+.6,-.8,1.);c=mix(c,.30*k,(112,105,95));r=r+.10*k # hands round the grip
  b_=(p.x>X1-2)&wall
  for yy in(25.,-232.):k=b_*ga(p.y-yy-14-3*G3,9)*(p.z<748)*np.exp(-np.maximum(748-p.z,0)/70.);c=mix(c,.34*k,(110,96,82));r=r+.08*k
  d=np.maximum(np.abs(p.y-61)-104.5,np.abs(p.z-523)-18);k=b_*np.exp(-np.maximum(d,0)/7.);c=mix(c,.42*k,(70,65,59));r=r+.10*k
  for x,y,z,R in((X1,-250.,560.,46.),(X0,200.,846.,9.)):k=wall*ga(np.sqrt((p.x-x)**2+(p.y-y)**2+(p.z-z)**2),R);h=h-.35*k
 if leg:k=step(230-p.z+30*G2,0,110);c=mix(c,.42*k*step(G2+.6*G3+.8,-.6,1.),(104,97,87));r=r+.14*k
 k=step(p.crest+.3*G2+.25*G3,.9,1.4);c=mix(c,.35*k,(200,199,195));r=r-.06*k
 k=riv*step(.6*G2+.6*G3,-.2,1.);c=mix(c,.4*k,(122,100,82));r=r+.12*k
 return dirt(p,q,c,sat(np.clip(r,.2,.95)),sat(m),h,s,grime=(58,52,46),dust=(146,141,131))
def inner(p,w):
 c,r,m,h,s=brushed(p,w,(166,165,161),.40);G0,G1,G2,G3,G4=G_(p)
 if w:
  q=soil(p);up=step(p.N[...,2],.6,.95);c=mix(c,.3*step(G0+.5*G1,-.3,1.5),(128,127,124));k=step(q.scr,.4,.9)*(.5+.5*up);c=mix(c,.4*k,(188,187,183));r=r+.09*k
  k=up*step(np.sin(p.y*.021+1.3*G1)+.7*G2,.4,1.6);c=mix(c,.36*k,(112,105,95));r=r+.12*k;k=up*step(-p.x,205,214)*step(G2+.8,-.5,1.);c=mix(c,.4*k,(192,190,186));r=r-.08*k
  return dirt(p,q,c,sat(np.clip(r,.2,.95)),m,h,s,grime=(54,48,42),dust=(140,134,123))
 return c,r,m,h,s
def polish(p,w):
 c,r,m,h,s=brushed(p,w,(182,180,174),.26,3.,1.5);_,G1,G2,G3,G4=G_(p)
 if w:
  c=mix(c,.35*step(G2+.6*G3,-.1,1.5),(146,142,134));r=r+.13*step(G2+.5*G3,-.3,1.4);w0=step(18-np.abs(np.abs(p.y)-344),0,14) if 'handle' in p.key else 0*r;c=mix(c,.55*w0*step(G3+.8,-.5,1.),(116,98,84));r=r+.14*w0
  return dirt(p,soil(p),c,sat(np.clip(r,.15,.9)),m,h,s,grime=(54,48,41),dust=(144,138,127))
 return c,r,m,h,s
def zinc(p,w):
 a=sc1(p,'PaintedMetal014','Roughness',3.,3);_,G1,G2,G3,G4=G_(p);c=full(p,(148,149,148))*(1+.03*a)[...,None];r=.38+.05*a;m=np.full(p.shape,.95,'f');h=.55+.015*a;s=p.slope('PaintedMetal014',3.,6.,3)
 if w:
  q=soil(p);c=mix(c,.4*step(G2+.6*G3,-.2,1.5),(118,117,113));r=r+.12*step(G2+.5*G4,-.3,1.4);k=step(.5*G2+.6*G3+.35*G4+.9*q.grime-.2*p.crest,1.,1.9);c=c*(1-.75*k)[...,None]+rusted(p,G2,G3,G4)*(.75*k)[...,None];r=r+.25*k;m=m*(1-.8*k)
  k=step(70-p.z+14*G3,0,50)*step(G2+.8,-.6,1.);c=mix(c,.42*k,(74,67,59));r=r+.12*k;return dirt(p,q,c,sat(np.clip(r,.2,.95)),sat(m),h,s,grime=(48,42,36),dust=(140,133,121))
 return c,r,m,h,s
def dark_(p,w,tone,rough,k=1.):
 a=sc1(p,'Rubber004','Color',1.8,3);_,G1,G2,G3,G4=G_(p);c=full(p,tone)*(1+.05*a)[...,None];r=rough+.04*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Rubber004',1.8,6.,3)
 return c,r,m,h,s,G1,G2,G3,G4
def rubber(p,w):
 c,r,m,h,s,G1,G2,G3,G4=dark_(p,w,(42,41,41),.72);y=np.abs(p.y)-312;R=np.hypot(y,p.z-57);side=np.abs(p.N[...,0])>.7;h=h-.10*ga(R-48,.7)*side
 if w:q=soil(p);t=step(R,54.5,56.8);c=mix(c,.55*t*step(G2+.6*G3+.9,-.6,1.),(104,99,92));r=r+.10*t;cut=step(G4+.7*G3+.4*t,1.7,2.);h=h-.12*cut;c=mix(c,.4*step(G1+.5*G2,-.2,1.5),(66,63,60));return dirt(p,q,c,sat(r),m,h,s,grime=(56,50,44),dust=(134,127,116))
 return c,r,m,h,s
def hub(p,w):
 c,r,m,h,s,G1,G2,G3,G4=dark_(p,w,(52,51,50),.50);y=np.abs(p.y)-312;R=np.hypot(y,p.z-57);an=np.arctan2(p.z-57,y);rib=step(np.cos(6*an),.80,.92)*step(R,16,18)*step(-R,-39,-37);h=h+.22*rib
 if w:q=soil(p);c=mix(c,.45*step(G2+.6*G3+.8*(1-rib)-.4,-.4,1.3),(92,85,76));r=r+.14*step(G2+.5*G3,-.4,1.2);k=step(17-R+2.5*G3,0,6);c=mix(c,.6*k,(34,29,25));r=r-.10*k;return dirt(p,q,c,sat(r),m,h,s,grime=(56,49,42),dust=(136,128,116))
 return c,r,m,h,s
def cup(p,w):
 c,r,m,h,s,G1,G2,G3,G4=dark_(p,w,(72,72,72),.56)
 if w:c=mix(c,.4*step(G2+.5*G3,-.2,1.4),(94,91,87));k=step(p.crest+.3*G3,.7,1.3);c=mix(c,.5*k,(130,128,123));r=r+.10*step(G1+.5*G3,-.3,1.4);return dirt(p,soil(p),c,sat(r),m,h,s,grime=(50,44,38),dust=(140,133,121))
 return c,r,m,h,s
def faces(p):
 "Where the four outlets sit on the strip, and their slots."
 f=np.full(p.shape,1e3,'f');sl=np.zeros(p.shape,'f');z=p.z-523
 for o in OUT:
  y=p.y-o;f=np.minimum(f,np.maximum(np.hypot(y,z)-13.6,np.abs(z)-11.6));sl=np.maximum(sl,step(np.maximum(np.abs(y+5.2)-.9,np.abs(z-2.2)-3.6),.25,-.25));sl=np.maximum(sl,step(np.maximum(np.abs(y-5.2)-.9,np.abs(z-2.2)-3.1),.25,-.25));sl=np.maximum(sl,step(np.minimum(np.hypot(y,z+6.6)-2.3,np.maximum(np.abs(y)-2.3,np.abs(z+7.8)-1.2)),.25,-.25))
 return f,sl
def strip(p,w):
 c,r,m,h,s,G1,G2,G3,G4=dark_(p,w,(46,46,45),.46);fr=p.N[...,0]>.7;f,_=faces(p)
 b=np.hypot(p.y+27,p.z-523);k=fr*step(-b,-6.6,-6.2);c=mix(c,.9*k,(128,32,26));h=h+.2*k;r=r-.08*k;h=h-.25*fr*ga(b-7.1,.6);under=fr*step(-f,.2,.8);c=mix(c,.95*under,(186,177,152))
 if w:k=step(p.crest+.35*G3+.3*G2,.85,1.25);c=mix(c,.8*k,(138,136,131));r=r-.05*k;m=.7*k;h=h-.05*k;c=mix(c,.4*step(G2+.5*G3,-.1,1.4),(66,64,61));r=r+.12*step(G1+.5*G3,-.3,1.4);c=mix(c,.4*fr*np.exp(-np.maximum(f,0)/2.)*(f>0),(28,26,24));return dirt(p,soil(p),c,sat(r),m,h,s,grime=(40,36,32),dust=(140,133,121))
 return c,r,m,h,s
def ivory(p,w):
 a=sc1(p,'Plastic010','Roughness',3.,3);_,G1,G2,G3,G4=G_(p);c=full(p,(190,181,156))*(1+.015*a)[...,None];r=.42+.05*a;m=np.zeros(p.shape,'f');h=.55+.01*a;s=p.slope('Plastic010',3.,3.,3);_,sl=faces(p);sl=sl*(p.N[...,0]>.7);c=mix(c,.96*sl,(16,14,13));h=h-.5*sl;r=r+.3*sl
 if w:b=sat(cv.GaussianBlur(sl,(0,0),max(1.,1.1*p.s))*1.6)*(1-sl);c=mix(c,.5*b*step(G3+.7,-.6,1.),(112,96,74));c=mix(c,.4*step(G2+.5*G3,-.2,1.4)*(1-sl),(168,154,124));r=r+.10*step(G2,-.4,1.2);return dirt(p,soil(p),c,sat(r),m,h,s,grime=(72,60,47),dust=(146,139,126))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
