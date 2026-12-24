"""Security light: old white enamel with orange peel, bare screws with rust rings, pry marks, dust and smoke toward the ceiling; yellowed prism lens lit by two tubes, brown at its rim and ends, with flies inside. See guide/paint.md."""
from painter import *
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
def soft(seed,u,v):
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def enamel(p,w,rgb,heat=0.):
 a=n(p.S('PaintedMetal014','Roughness',5,61));G0,G1,G2,G3,G4=G_(p);c=full(p,rgb)*(1+.012*a)[...,None];r=.38+.035*a;m=np.zeros(p.shape,'f');h=.6+.02*a;s=p.slope('Plastic010',3.,3.5,64)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);q=soil(p);c=mix(c,.34*step(.7*G0+.6*G1,-.3,1.5),(188,180,154));r=r+.05*step(G1,-.5,1.5)
 e=.55*G2+.6*G3+.45*G4+1.55*p.crest-.50;chip=step(e,1.62,1.74);thin=step(e,1.15,1.6)*(1-chip);c=mix(c,.25*thin,(178,172,156));R=rusted(p,G2,G3,G4);c=c*(1-.92*chip)[...,None]+R*.92*chip[...,None];r=r+.34*chip;h=h-.14*chip;halo=sat(cv.GaussianBlur(chip,(0,0),max(1.,3.5*p.s))*1.5)*(1-chip);c=mix(c,.32*halo,(158,118,78))
 sc_=step(q.scr,.42,.9);c=mix(c,.26*sc_,(150,144,130));r=r+.06*sc_
 return c,r,m,h,s
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s

_en=enamel
SX=[(x,-198.4) for x in(-920,-657,-394,-131,131,394,657,920)]+[(-979.4,0),(979.4,0)]
_T=[]
def words():
 "Listing label, 8 pixels per mm, 78 by 40."
 i=Image.new('L',(624,320),0);d=ImageDraw.Draw(i);d.rectangle((5,5,618,314),outline=255,width=5)
 for t,y,z,b in(('ULTOR LIGHTING',20,66,1),('TYPE SD-2  120V 60HZ  1.6A',100,38,0),('LAMPS 2-40W T12 RAPID START',150,34,0),('SUITABLE FOR DAMP LOCATIONS',200,34,0),('DISCONNECT BEFORE OPENING',250,36,1)):
  f=font('arialbd.ttf' if b else 'arial.ttf',z);d.text((22,y),t,255,font=f)
 return np.array(i,'f')/255
def enamel(p,w):
 k,nm=p.key.split('/')[:2];nm=nm.split('.')[0];c,r,m,h,s=_en(p,w,(196,195,186))
 G0,G1,G2,G3,G4=G_(p);op=soft(41,p.u/2.4,p.v/2.4)+.5*soft(42,p.u/1.1,p.v/1.1);s=s+folds(p,.030*op);r=r+.012*op;h=h+.012*op
 if not w:return c,r,m,h,s
 q=soil(p);dn=step(-p.N[...,2],.6,.95);x,y,z=p.x,p.y,p.z
 if k=='frame':
  # mitred, ground corners; rust and dirt gather there first
  for sx in(-1,1):
   for sy in(-1,1):t=(sx*x-1000+42)/42.;d=((sx*x-1000)-(sy*y-219))/1.414;kk=ga(d,.6)*dn*step(t,-.05,.02);c=mix(c,.65*kk,(92,80,62));h=h-.09*kk;c=mix(c,.30*ga(d,6)*dn*step(t,-.05,.02)*step(G3+.5,-.3,1.),(140,112,78))
  for i,(a,b) in enumerate(SX):
   d=np.hypot(x-a,y-b);g=np.random.default_rng(70+i);an=np.arctan2(y-b,x-a);e=d+2.2*G3+1.4*G4;bare=dn*step(e,11.5,9.5)*(g.random()<.75);c=mix(c,.85*bare,(126,122,114));m=m+.6*bare;r=r-.02*bare;ru=dn*ga(np.maximum(e-9.5,0),4+5*g.random())*step(G4+.6*G3+.5,-.4,1.);c=mix(c,.72*ru,(120,74,44));r=r+.25*ru*(1-bare);m=m*(1-.8*ru);c=mix(c,.30*dn*ga(d,26)*step(G2+.5,-.6,1.),(120,108,86))
   # slips of the wrong screwdriver
   if i in(2,3,6):
    for j in range(5):
     t=g.uniform(0,6.28);l=g.uniform(14,38);u=(x-a)*np.cos(t)+(y-b)*np.sin(t);v=-(x-a)*np.sin(t)+(y-b)*np.cos(t)+.004*u*u*g.uniform(-1,1);kk=dn*step(np.abs(v),.55,.15)*step(u,5,8)*step(u,l,l-6);c=mix(c,.75*kk,(118,112,102));m=m+.4*kk;h=h-.08*kk
  # pry marks beside two screws where somebody tried to open the door
  for a in(-352,612):
   for j in range(4):d=np.maximum(np.abs(x-a-j*11+.12*(y+214))-1.1-.5*j%2,0);kk=ga(d,.6)*step(y,-204-j*1.5,-207-j*1.5);c=mix(c,.8*kk,(104,92,78));h=h-.16*kk;s=s+folds(p,-.5*kk);c=mix(c,.4*ga(d,3)*step(y,-198,-208),(126,82,50))
  hand=dn*step(-y,120,200)*step(q.hand+.35*G1,.35,1.);c=mix(c,.42*hand,(112,100,80));r=r+.06*hand
  inn=step(z,.2,1.2)*step(1-np.abs(p.N[...,2]),.5,.9)*step(np.maximum(np.abs(x)-1000,np.abs(y)-219),-30,-36);c=mix(c,.75*inn*step(G3+.8,-.4,.9),(70,56,38))
 else:
  # sloped body: weld seams ground flat, dust and smoke that grow toward the ceiling, one old leak
  t=(z-31)/94;c=mix(c,.52*step(t+.18*G1+.10*G2,.35,1.15),(116,106,86));r=r+.12*step(t,.3,1.);dr=step(soft(51,(x+y)/13,z/300)+.5*G1,1.0,2.0);c=mix(c,.34*dr,(146,122,84))
  e=np.minimum(np.abs(np.abs(x)-(1000-31*t)),9)+np.minimum(np.abs(np.abs(y)-(219-125*t)),9);wl=step(e,9,3);c=mix(c,.30*wl*step(G3+.5,-.3,1.),(150,124,88));h=h-.03*wl
  d=np.abs(x-700)-40*(1.15-t)-14*G2-7*G3;lk=step(d,6,-6)*step(-y,0,60);c=mix(c,.34*lk,(158,128,82));c=mix(c,.55*ga(d,3.5)*step(-y,0,60),(120,78,42));r=r+.1*lk
  e=step(z,36,32);c=mix(c,.45*e*step(G3+.6*G4+.3,-.3,1.),(128,82,48));c=mix(c,.5*step(z,117,124)*step(G2+.6*G3+.9,-.4,1.),(168,160,142)) # caulk smear at the ceiling
  if not _T:_T.append(words())
  end=step(p.N[...,0],.6,.8);U=(y+150+0)*8;V=(98-z)*8/.95;L=cv.remap(_T[0],np.float32(U),np.float32(V),cv.INTER_LINEAR,borderValue=0);R=end*step(np.maximum(np.maximum(-U,U-624),np.maximum(-V,V-320))/8+.0,.0,-.15);tear=step(((U-560)+(V-250)*.9)/8+2.4*G3+1.2*G4,1.,-.6);R=R*tear;fo_=full(p,(178,177,168))*(1+.02*G4)[...,None];fo_=mix(fo_,.45*step(G2+.5*G3,-.2,1.4),(150,128,92));fo_=mix(fo_,.85*L*step(G4+.6*G3,1.9,.9),(36,38,44));c=mix(c,R,fo_);r=r*(1-R)+.34*R;h=h+.02*R;g2=end*ga(np.maximum(np.maximum(np.maximum(-U,U-624),np.maximum(-V,V-320))/8,0),1.6)*(1-R);c=mix(c,.45*g2,(104,90,66))
 p.ao=np.maximum(p.ao,.5);return dirt(p,q,c,sat(np.clip(r,.22,.95)),sat(m),h,s,grime=(86,76,58),dust=(140,132,116))
def back(p,w):
 c,r,m,h,s=_en(p,w,(188,187,178))
 if w:
  G0,G1,G2,G3,G4=G_(p);q=soil(p);x,y=p.x,p.y
  for a in(-584,584):
   for b in(-46,46):d=np.hypot(x-a,y-b);c=mix(c,step(d,17,16.4),(132,130,124));m=m+.7*step(d,17,16.4);c=mix(c,step(d,7.4,6.9),(18,17,16));h=h-.3*step(d,7.4,6.9);c=mix(c,.6*ga(np.maximum(d-17,0),7)*step(G3+.5,-.4,1.),(124,78,46))
  d=np.hypot(x-140,y);k=step(d,28.8,28.2);c=mix(c,k,(20,19,18));h=h-.35*k;m=m*(1-k);c=mix(c,.7*ga(np.maximum(d-28.5,0),4)*(1-k),(128,122,112))
  c=mix(c,.62*step(G1+.5*G2+.8,-.5,1.1),(116,108,92));r=r+.25;p.ao=np.maximum(p.ao,.5);c,r,m,h,s=dirt(p,q,c,sat(np.clip(r,.2,.95)),sat(m),h,s,grime=(86,76,58),dust=(140,132,116))
 return c,sat(r),sat(m),h,s
def gasket(p,w):
 a=sc1(p,'Rubber004','Color',2,3);c=full(p,(38,37,35))*(1+.10*a)[...,None];return c,sat(.82+.04*a),np.zeros(p.shape,'f'),.5+.03*a,p.slope('Rubber004',2.,3.,3)
def screw(p,w):
 c,r,m,h,s=brushed(p,w,(142,141,138),.36);G0,G1,G2,G3,G4=G_(p)
 if w:
  R=np.min([np.hypot(p.x-a,p.y-b) for a,b in SX],0);k=step(p.z,-1.4,-.6)*step(R,3.4,3.);c=mix(c,.85*k,(22,20,18));m=m*(1-.8*k);r=r+.4*k;e=step(G4+.7*G3+.5*step(R,5,7),.3,1.);c=mix(c,.7*e,(112,72,46));m=m*(1-.75*e);r=r+.35*e;p.ao=np.maximum(p.ao,.45)
 return c,sat(r),sat(m),h,s
def lens(p,w):
 "Prism sheet, 4.8 mm pyramids, two tubes behind it; brown at the rim and the ends like an old subway light."
 x,y=p.x,p.y;G0,G1,G2,G3,G4=G_(p);X,Y=x/4.8,y/4.8;fx,fy=np.abs(X%1-.5)*2,np.abs(Y%1-.5)*2;pyr=1-np.maximum(fx,fy);fade=np.clip(p.s*4.8/3-.4,0,1) if np.isscalar(p.s) else 1.;rib=step(np.minimum(1-fx,1-fy),.16,.02)
 bl=lambda b,s_:ga(y-b,s_);tb=bl(58,27)+bl(-58,27);wide=bl(58,70)+bl(-58,70);en_=step(np.abs(x),905,850);L=.40+.22*np.clip(wide,0,1.4)+.46*tb;L=.30*(1-en_)+L*en_
 for b in(-58,58):
  for q in(-1,1):L=L-.30*ga(q*x-868,26)*ga(y-b,24) # darkened tube ends
 L=np.clip(L,.14,1.12);tint=np.array([246,238,204],'f');c=full(p,(216,208,176))*(1-.03*pyr*fade+.05*rib*fade)[...,None];r=.30+.03*G4;m=np.zeros(p.shape,'f');h=.5+.10*pyr*fade;s=folds(p,(.55*pyr-.0*rib)*fade)
 spark=1+fade*(.16*(pyr-.33)-.16*rib);g=tint*(L*spark)[...,None]
 if w:
  q=soil(p);a=np.minimum(959-np.abs(x),178-np.abs(y));dx=959-np.abs(x);rim=step(a+9*G2+6*G3+14*G1,52,2);ends=step(dx+42*G1+26*G2+9*G3,190,20);yel=.45+.35*step(G0+.6*G1,-.8,1.2)
  c=mix(c,.40*yel,(206,178,112));g=g*(1-yel[...,None]*np.array([.02,.10,.34],'f'))
  D=sat(.60*rim+.52*ends+.24*step(G1+.7*G2,.1,1.7));c=mix(c,.85*D,(112,82,46));g=g*(1-D[...,None]*np.array([.52,.70,.90],'f'))
  # tide line of an old leak at the right end, flies lying inside, scratches and one cigarette burn outside
  d=np.hypot((x-640)/1.9,y-70)-62-13*G2-6*G3;ti=ga(d,3.2);c=mix(c,.55*ti,(96,64,32));g=g*(1-ti[...,None]*np.array([.45,.60,.76],'f'));g=g*(1-.16*step(d,0,-12))[...,None]
  R=np.random.default_rng(9);F=np.zeros(p.shape,'f')
  for i in range(46):
   a0=R.choice([-1,1])*(930-abs(R.normal(0,170))) if i<30 else R.uniform(-900,900);b0=np.clip(R.normal(0,95),-168,168);t=R.uniform(0,3.14);l=R.uniform(1.8,5.2);u=(x-a0)*np.cos(t)+(y-b0)*np.sin(t);v=-(x-a0)*np.sin(t)+(y-b0)*np.cos(t);F=np.maximum(F,step(np.hypot(u/l,v/(l*.52))+.12*G4,1.15,.7))
  c=mix(c,.85*F,(44,34,24));g=g*(1-.88*F)[...,None]
  sc_=step(q.scr,.40,.9)+.0;c=mix(c,.30*sc_,(226,222,204));r=r+.16*sc_;h=h+.02*sc_
  for j,(a0,b0) in enumerate(((-812,-96),(-800,-96),(-788,-96),(-776,-96))):kk=step(np.abs(x-a0+.10*(y-b0)),.8,.3)*step(np.abs(y-b0),17,15);c=mix(c,.6*kk,(232,228,212));r=r+.3*kk;g=g*(1-.25*kk)[...,None]
  kk=step(np.abs((x+794)*.86-(y+96)*.5),.9,.3)*step(np.abs(x+794),25,23);c=mix(c,.6*kk,(232,228,212));g=g*(1-.25*kk)[...,None]
  d=np.hypot(x+215,y+112);bu=step(d+.6*G4,4.2,3.);ha=ga(np.maximum(d-3.5,0),4.5);c=mix(c,.65*ha,(92,54,24));c=mix(c,bu,(22,17,13));g=g*(1-.72*ha)[...,None]*(1-.95*bu)[...,None];s=s+folds(p,-1.0*bu+.5*ga(d-4.6,1.1))
  du=.35*step(G1+.5*G2,.2,1.8);c=mix(c,.3*du,(150,140,116));r=r+.25*du;g=g*(1-.10*du)[...,None];p.ao=np.maximum(p.ao,.7)
 return c,sat(np.clip(r,.2,.9)),m,sat(h),s,None,np.clip(g,0,255)
_w=[enamel,back,gasket,screw]
def _g(f):
 def k(p,w):q=f(p,w);return (*q[:5],None,np.zeros((*p.shape,3),'f'))
 return k
enamel,back,gasket,screw=[_g(f) for f in _w]
if __name__=='__main__':run(globals())
