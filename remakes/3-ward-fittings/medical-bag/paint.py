"""python -X utf8 paint.py [sheet names] [clean] [worn]. Wrapped sterile pack: washed green cotton with sewn hems, creases and old stains; crepe indicator tape with brown steam stripes and pen writing."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
ga=lambda d,s:np.exp(-(np.asarray(d,'f')/s)**2)
def yarn(p,seed,ln,wd):
 "Threads: noise drawn out ln mm along and wd mm across."
 g=np.random.default_rng(p.seed+seed);a=g.standard_normal(p.shape,dtype='f');return n(cv.GaussianBlur(a,(0,0),sigmaX=max(.35,ln*p.s),sigmaY=max(.35,wd*p.s)))
def crease(p,seed,mm,L,ang,amp):
 "Slept-in and ironed creases: long, thin, slightly crooked ridges. Height in millimetres."
 g=np.random.default_rng(p.seed+seed);f=.5;H_,W_=p.shape;hh,ww=max(4,int(H_*f)),max(4,int(W_*f));a=g.standard_normal((hh,ww),dtype='f');k=p.s*f;sz=int(L*k)|1;sz=max(3,min(sz,min(hh,ww)*2-1|1,301));ker=np.zeros((sz,sz),'f');cv.line(ker,(int(sz/2-sz/2*np.cos(ang)),int(sz/2-sz/2*np.sin(ang))),(int(sz/2+sz/2*np.cos(ang)),int(sz/2+sz/2*np.sin(ang))),1.);ker/=max(1e-6,ker.sum())
 b=n(cv.filter2D(cv.GaussianBlur(a,(0,0),max(.6,mm*k*.6)),-1,ker,borderType=cv.BORDER_REFLECT));r=np.exp(-(b/.35)**2)-.35;return amp*cv.resize(cv.GaussianBlur(r,(0,0),max(.5,mm*k*.18)),(W_,H_),interpolation=cv.INTER_CUBIC)
def cotton(p,w):
 k=p.key.split('/')[1].split('.')[0];fl=k=='flap';base=k=='base'
 if k.startswith('side') or k in('top','crown'): # cloth under flap and pleats: far levels show some of it, so it is not left dark
  fl_=np.maximum(step(np.abs(p.x),88,98)*step(p.z,3,22),step(p.y,30,16)*step(p.z,66,76));p.ao=p.ao*(1-fl_)+np.maximum(p.ao,.74)*fl_;p.crease=p.crease*(1-fl_*step(p.ao,.84,.76))
 if fl:un=step(p.N[...,2],.25,-.05)*(np.abs(p.N[...,1])<.8);p.ao=p.ao*(1-un)+.62*un;p.crease=p.crease*(1-un);p.crest=p.crest*(1-un) # hems turned under: far levels close the open ends with them
 a=n(p.S('Fabric032','Color',15,1));b=n(p.S('Fabric032','Roughness',15,1));y1,y2=yarn(p,1,1.6,.2),yarn(p,2,.2,1.6);far=n(p.S('SurfaceImperfections008',k=1.1,i=41));mid=n(p.S('SurfaceImperfections008',k=3.,i=42))
 c=np.broadcast_to(np.array([100,143,128],'f'),(*p.shape,3))*(1+.040*a+.028*y1+.028*y2+.012*far)[...,None];r=.85+.035*b+.045*mid+.035*far;m=np.zeros(p.shape,'f');s=p.slope('Fabric032',15,6.,1)
 top=sat(p.N[...,2]*2-.3);mask=sat(.5+.45*far);hm=mask*crease(p,1,6,150,.3,1.35)+sat(.5-.45*far)*crease(p,2,5.5,130,1.9,1.2)+.7*crease(p,3,3.6,85,2.6,.45)+.6*crease(p,4,3.2,70,1.0,.32)
 # pulls that run up from the lower corners, tray edge pressed through the top
 dx,dy=np.abs(p.x),np.abs(p.y);q=np.hypot(111-dx,95-dy);an=np.arctan2(p.z-2,np.minimum(q,90)+1e-3);wall=1-top
 hm=hm+wall*(1.6*np.sin(an*17+1.7*np.sin(p.x/40)+np.sign(p.x)+2*np.sign(p.y))*step(q,85,12)*step(p.z,2,14)*step(p.z,74,50))
 rim=np.minimum(97-dx,82-dy);hm=hm+.8*ga(rim,2.4)*top*(not fl)*sat(.4+.5*mid)+.35*ga(rim,2.4)*top*fl*sat(.3+.5*mid)
 st=np.zeros(p.shape,'f')
 if fl: # double hem at the free edge and both ends, two rows of stitches; ironed cross fold
  e=20+2.2*np.sin(p.x/33+.5)+1.1*np.sin(p.x/14)-p.y;ex=111-dx;up=top
  for d_,ax in((e,p.x),(ex,p.y)):
   hm=hm+.35*step(d_,12.6,11.6)*up
   for o in(2.2,10.):l=ga(d_-o,.55)*up;hm=hm-.30*l;st=np.maximum(st,l*(np.sin(ax*2*np.pi/3.2)>-.35))
  for d_ in(p.y+34-1.2*np.sin(p.x/30),p.x-9-1.2*np.sin(p.y/25)):hm=hm+(.9*ga(d_,1.1)-.35*ga(d_-3,2.4))*up
 if k.startswith('fold'):
  p.ao=np.maximum(p.ao,.78*step(p.z,40,62));p.crease=p.crease*(1-step(p.z,40,62)*.7)
  z=np.clip((p.z-4)/74.5,1e-3,1);e=dy-(86-(8+46*z**.85))
  for o in(2.2,10.):l=ga(e-o,.6);hm=hm-.3*l;st=np.maximum(st,l*(np.sin(p.z*2*np.pi/3.4)>-.35))
  hm=hm+.3*step(e,12.6,11.6)
 c=mix(c,.42*st,(150,182,168));ridge=sat(hm*1.1);low_=cv.GaussianBlur(hm,(0,0),max(.6,3*p.s));val=sat((low_-hm)*1.1);c=c*(1-.20*val)[...,None];c=mix(c,.20*ridge,(160,190,178)) # washed pale on every ridge, darker in the folds
 if w:
  so=soil(p);c=mix(c,sat(.10+.10*far+.06*mid),(140,160,148))
  for x0,y0,R,t in((-30,-44,21,.8),(38,-22,13,.7),(-78,-8,9,.6),(64,58,17,.7),(-52,66,10,.6)):
   d=np.hypot(p.x-x0,(p.y-y0)*1.2)+.16*R*mid+.08*R*np.sin(np.arctan2(p.y-y0,p.x-x0)*4+R);c=mix(c,.55*t*ga(d-R,1.1)*top,(104,92,66));c=mix(c,.17*t*step(d,R,R*.6)*top,(118,112,84)) # old washed-out stains
  g=sat(p.crease*.6+.8*sat(.7-p.ao))*(.5+.4*so.film);c=mix(c,.30*g,(66,82,72));hand=ga(p.y-18,20)*ga(p.x+4,60)*sat(.3+.5*mid)*fl;c=mix(c,.16*hand,(110,106,88))
  lo=step(p.z,16+5*mid,3)*wall;c=mix(c,.26*lo*sat(.5+.5*far),(104,102,90));cr=sat(p.crest*.9)*sat(.4+.5*mid);c=mix(c,.26*cr,(168,192,180))
  li=step(n(cv.GaussianBlur(np.random.default_rng(p.seed+77).standard_normal(p.shape,dtype='f'),(0,0),max(.5,.35*p.s))),3.3,3.6);c=mix(c,.7*li,(206,212,204));hm=hm+.12*li # lint
  if base:c=mix(c,.30*sat(.4+.4*mid),(112,110,100));c=mix(c,.4*ga(np.minimum(97-dx,82-dy),4)*sat(.5+.5*mid),(96,94,84))
 h=np.clip(.5+hm*p.s/5.,0,1);return c,sat(r),m,h,s
def tape(p,w):
 i=0 if p.key.endswith('t0') or '/t0' in p.key else 1;x0,t0=((-61.,.03),(60.,-.05))[i];dx,dy=p.x-x0,p.y-20.;u=dx*np.cos(t0)+dy*np.sin(t0);v=-dx*np.sin(t0)+dy*np.cos(t0);fine=patches(p,3,1.2);g=patches(p,5,7)
 a=n(p.S('Paper004','Roughness',4,2)) if 'Paper004' in sc.ROWS else fine;c=np.broadcast_to(np.array([208,200,176],'f'),(*p.shape,3))*(1+.02*a+.02*g)[...,None];r=.72+.02*a;m=np.zeros(p.shape,'f')
 cr=np.sin(v*2*np.pi/.95+.9*fine+.5*np.sin(u/2.))*sat(.7+.3*g);h=.5+.045*cr+.01*fine;c=c*(1+.030*cr)[...,None];s=np.zeros((*p.shape,2),'f') # crepe wrinkles across the strip
 t=((u+v+(3 if i else 0))/np.sqrt(2.))%8.5;bar=step(np.abs(t-4.2)-.12*fine,1.35,1.05);c=mix(c,bar*sat(.86+.10*g+.08*fine),(64,54,46));r=r-.06*bar # bars turn dark in the steam
 if i==0: # contents and date by hand
  q=26;im=Image.new('L',(78*q,19*q),0);d=ImageDraw.Draw(im);f1=font('segoepr.ttf' if Path('C:/Windows/Fonts/segoepr.ttf').exists() else 'ariali.ttf',int(6.2*q));d.text((36*q,5.6*q),'MINOR TRAY',font=f1,fill=255,anchor='mm',stroke_width=int(.16*q));d.text((35*q,13.6*q),'10-12-06  JH',font=f1,fill=255,anchor='mm',stroke_width=int(.16*q))
  T=cv.GaussianBlur(cv.remap(np.asarray(im).astype('f'),np.float32((37.-v)*q),np.float32((9.5-u)*q),cv.INTER_LINEAR,borderValue=0)/255,(0,0),max(.4,.08*p.s));c=mix(c,.93*T,(20,20,26))
 if w:
  e=9.5-np.abs(u);c=mix(c,.42*ga(e,.5)*sat(.5+.4*g),(120,112,96));c=mix(c,.14*sat(.4+.5*g),(170,154,120));end=np.minimum(np.abs(v+41),np.abs(v-37));c=mix(c,.3*ga(end,1.2)*sat(.5+.5*fine),(130,120,100))
  st=.35*ga(v+1.5+.4*g,.5)+.3*ga(v-4-.4*g,.4);c=mix(c,st,(150,138,112));h=h-.05*st # bent over the flap edge
 return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
