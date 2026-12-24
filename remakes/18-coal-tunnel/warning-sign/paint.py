"""Yellow and black enamel with chips to rusty steel, on a rusty plate with rests of grey paint. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
@lru_cache(20)
def noise(seed):t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);return t/t.std()
def flat(seed,x,z,mm):return cv.remap(noise(seed),np.float32((x/mm*2+200)%511),np.float32((z/mm*2+200)%511),cv.INTER_LINEAR)
def place(p):
 "x and z on the faces; edges take their depth along, the back gets its own patches."
 e=np.abs(p.N[...,1])<.5;return np.where(p.N[...,1]>.5,p.x+1700,p.x+p.y*e*1.),p.z+p.y*e*.7
def patches(p,k=1.):x,z=place(p);return [flat(s,x,z,mm*k) for s,mm in((3,230),(5,90),(6,34),(7,13),(8,5))]
Q=3 # pixels per mm
BOLT=[(-46.,534.),(2,512),(-42,434.6),(30,456),(-3,350),(22,348),(-36,296),(-66,365),(-36,356),(-32,402),(-112,378)]
@lru_cache(1)
def art():
 "What is black on the yellow, and where the yellow triangle is: x -334..334, z 0..668."
 k=4;im=Image.new('L',(668*k,668*k),0);d=ImageDraw.Draw(im);xy=lambda q:((q[0]+334)*k,(668-q[1])*k);d.polygon([xy(q) for q in((-238,277),(240,277),(0,594))],fill=255);y=np.asarray(im.resize((668*Q,668*Q),Image.LANCZOS)).astype('f')/255
 im=Image.new('L',(668*k,668*k),0);d=ImageDraw.Draw(im);d.polygon([xy((x+9,z)) for x,z in BOLT],fill=255)
 for t,x0,x1,z0,cap in(('DANGER',-163,158,140.,47.),('High voltage',-246,240,72.,46.)):
  f=font('arialbd.ttf',400);b=f.getbbox('H');a=f.getbbox(t);g=Image.new('L',(a[2]-a[0]+8,a[3]-min(a[1],b[1])+8),0);ImageDraw.Draw(g).text((4-a[0],4-min(a[1],b[1])),t,fill=255,font=f);sx=(x1-x0)*k/(a[2]-a[0]);sz=cap*k/(b[3]-b[1]);g=g.resize((int(g.width*sx),int(g.height*sz)),Image.LANCZOS);X,Z=xy((x0,z0+cap));im.paste(g,(int(X-4*sx),int(Z-4*sz-(b[1]-min(a[1],b[1]))*sz)),g)
 return y,np.asarray(im.resize((668*Q,668*Q),Image.LANCZOS)).astype('f')/255
def look(p,a):
 k=max(1.,Q/max(p.s,1e-3));a=cv.GaussianBlur(a,(0,0),.35*k) if k>1.2 else a;return cv.remap(a,np.float32((p.x+334)*Q-.5),np.float32((668-p.z)*Q-.5),cv.INTER_LINEAR)
SCREWS=[(-274,258),(274,258),(0,624),(-272,43),(272,43),(-272,203),(272,203)]
def rusty(p,G_,R0,R1):
 G0,G1,G2,G3,G4=G_;c=full(p,(98,72,53))*(1+.16*R0+.08*R1)[...,None];c=mix(c,.5*step(-.7*G1+.5*G2+.4*R0,.1,1.8),(60,45,37));c=mix(c,.55*step(.6*G1+.6*G2+.5*R0,.4,1.9),(148,98,56));c=mix(c,.4*step(G3+.5*G2+.5*R1,1.1,2.4),(174,126,76));return c
def enamel(p,w):
 fr=p.N[...,1]<-.6;tri='triangle' in p.key;yel,ink=art();y=look(p,yel) if tri else np.ones(p.shape,'f');k=look(p,ink)
 blk=np.maximum(1-y,k) if tri else k
 if tri:blk=np.where(fr,blk,1.)
 else:blk=np.where(fr,blk,0.)
 o=n(p.S('Plastic004','Roughness',2.4,3));c=full(p,(232,176,14))*(1-blk)[...,None]+np.array((23,23,24),'f')*blk[...,None];c=c*(1+.012*o)[...,None];r=.27+.04*o;m=np.zeros(p.shape,'f');h=.62+.02*blk+.008*o;s=p.slope('PaintedMetal009',1.6,7.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);G_=patches(p);G0,G1,G2,G3,G4=G_;R0=n(p.S('Rust004','Color',2.2,3)[...,1]) if p.S('Rust004','Color',2.2,3).ndim>2 else n(p.S('Rust004','Color',2.2,3));q=soil(p)
 right=step(p.x,-150,120) # the old sign is stained on its right half
 # weather: the yellow goes olive and brown in patches, the black goes grey
 a=step(.8*G2+.7*G3+.5*G1+.3*G4+.9*right,.75,1.35);c=mix(c,.42*a*(1-blk),(150,112,30));a2=step(.7*G2+.8*G3+.5*G4+.5*right,1.35,1.9);c=mix(c,.45*a2*(1-blk),(112,80,34));r=r+.16*a+.10*a2
 c=mix(c,.30*step(G0+.6*G1+.4*G2,-.2,1.6)*blk,(66,64,61));c=mix(c,.4*blk*step(G2+.7*G3+.8*right,1.2,2.2),(66,40,28));r=r+.22*step(G0+.5*G1,-.6,1.5)
 # chips: at the screws, along the edge and the eaten right corner
 e=.34*G2+.42*G3+.30*G4;d=np.full(p.shape,1e3,'f')
 for x,z in SCREWS:d=np.minimum(d,np.hypot(p.x-x,p.z-z))
 near=1.15*np.exp(-(d/17.)**2);edge=(.95 if 1 else 0)*p.crest;eat=2.05*np.exp(-((p.x-298)/72)**2-((p.z-(268 if tri else 196))/(52 if tri else 66))**2)+(.0 if tri else 1.25*np.exp(-((p.x-300)/40)**2-((p.z-90)/50)**2))+(.9*np.exp(-((p.x+60)/40)**2-((p.z-26)/12)**2) if not tri else 0)
 e=e+near+edge+eat-.25-.7*step(-p.x,120,190)*(1-np.minimum(near,1)) ;gone=step(e,1.42,1.50)*fr+(1-fr)*step(e+.5*G2+.35,1.42,1.6);k_=max(1.,1.6*p.s);ring_=sat(cv.GaussianBlur(gone,(0,0),k_)*1.9)*(1-gone);white=step(ring_,.45,.8)*step(G3+.7*G4+.6,-.2,.6)
 stain=sat(cv.GaussianBlur(gone,(0,0),max(1.,7*p.s))*1.6)*(1-gone);c=mix(c,.55*stain*step(G2+.6*G3+.7,-.4,1.2),(134,78,36));c=mix(c,.85*white,(206,200,184))
 st=rusty(p,G_,R0,R0*0)*.8;c=c*(1-gone)[...,None]+st*gone[...,None];r=r*(1-gone)+.84*gone;h=h-gone*(.26-.05*R0-.04*G4)
 # rust running down from the screws and the eaten corner
 run=np.zeros(p.shape,'f')
 for x,z in SCREWS:run=np.maximum(run,ga(p.x-x-2.5*flat(31,p.x*0+x,p.z,60),4.5)*(p.z<z)*np.exp(-(z-p.z)/38.))
 c=mix(c,.55*run*fr*(1-gone),(120,70,36));r=r+.12*run
 t=step(q.scr,.5,.95)*(1-gone);c=mix(c,.25*t,(150,140,118));r=r+.12*t
 k=step(-p.z,-40,-20) if not tri else step(-p.z,-252,-238);c=mix(c,.35*k*step(G2+.5*G3+.6,-.6,1.2),(84,68,46));r=r+.12*k
 return dirt(p,q,c,sat(r),sat(m),h,s,grime=(62,50,36),dust=(150,138,112))
def rust(p,w):
 G_=patches(p);G0,G1,G2,G3,G4=G_;C0=p.S('Rust004','Color',1.6,3);C1=p.S('Rust004','Color',3.4,4);f=lambda a:np.clip(n(a if a.ndim==2 else a.mean(-1)),-2.5,2.5);R0,R1=f(C0),f(C1)
 c=rusty(p,G_,R0,R1);r=.80+.05*R0;m=np.zeros(p.shape,'f');h=.5+.05*R0+.03*R1+.02*G4;s=p.slope('Rust004',2.2,26.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);q=soil(p);e=.55*G1+.50*G2+.34*G3+.18*G4+.28*R0-.4*p.crest;film=step(e,-.30,-.05);soft=step(e,-.9,-.2)
 c=mix(c,.3*soft*(1-film),(126,112,96));g=full(p,(142,147,143))*(1+.05*R0+.03*G2)[...,None];g=mix(g,.5*step(G2+.6*G3+.4*R0,.0,1.7),(134,108,80));c=c*(1-.86*film)[...,None]+g*(.86*film)[...,None];r=r-.14*film;h=h+.06*film;s=s*(1-.5*film)[...,None]
 pit=step(.8*G4+.6*G3-.3*R1,1.3,2.1);c=mix(c,.5*pit,(44,33,27));h=h-.08*pit
 run=np.zeros(p.shape,'f')
 for x,z in((-313.5,205),(313.5,205),(-313.5,26),(313.5,26)):d=np.hypot(p.x-x,p.z-z);run=np.maximum(run,.8*np.exp(-(d/17.)**4));run=np.maximum(run,ga(p.x-x-2*flat(31,p.x*0+x,p.z,50),6.)*(p.z<z)*np.exp(-(z-p.z)/70.))
 c=mix(c,.6*run*(np.abs(p.N[...,1])>.5),(112,64,36));return dirt(p,q,c,sat(r),sat(m),h,s,grime=(48,38,31),dust=(142,126,108))
def steel(p,w):
 G_=patches(p,.35);G0,G1,G2,G3,G4=G_;a=n(p.S('Metal009','Roughness',4,3));c=full(p,(112,106,98))*(1+.05*a)[...,None];r=.5+.05*a;m=np.full(p.shape,.85,'f');h=.5+.02*a;s=p.slope('Rust004',4.,12.,3);slot=np.zeros(p.shape,'f')
 if 'screw' in p.key and p.on.any():
  x=p.x-(p.x[p.on].max()+p.x[p.on].min())/2;z=p.z-(p.z[p.on].max()+p.z[p.on].min())/2;slot=step(np.abs(x*.9+z*.43),1.05,.7)*(np.hypot(x,z)<5.6)*(p.N[...,1]<-.3);h=h-.4*slot
 if w:rs=step(.6*G1+.6*G2+.5*G3+.3*G4,-.9,.5);c=mix(c,.9*rs,(98,62,42));c=mix(c,.4*step(G3+.5*G4,.5,1.8),(150,96,54));r=r+.28*rs;m=m*(1-.9*rs);k=p.crest*step(G2+.5*G3,-.3,1.);c=mix(c,.4*k,(150,140,128))
 c=c*(1-.8*slot)[...,None]
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(48,38,31),dust=(130,118,102)) if w else (c,r,m,h,s)
if __name__=='__main__':run(globals())
