"""Olive moulded plastic, rubbed pale on ribs and edges, brown film from the floor, black sprayed lettering in the typewriter face of the old texture, worn yellow zinc latches, black handles. Colors are the game's: its grey picture times its olive tint. See guide/paint.md."""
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
_T={};Q=3
def lettering():
 "Lid seen from above, read from the rear: 1200 x 806 mm; and the upright number of the end wall: 60 x 320 mm."
 if _T:return _T
 def word(t,w,h,squeeze=1.):
  f=font('courbd.ttf',400);b=f.getbbox(t);im=Image.new('L',(b[2]-b[0]+40,b[3]-b[1]+40),0);ImageDraw.Draw(im).text((20-b[0],20-b[1]),t,fill=255,font=f,stroke_width=9,stroke_fill=255);return im.resize((int(w*Q),int(h*Q)),Image.LANCZOS)
 im=Image.new('L',(1200*Q,806*Q),0)
 for t,w,h,cy in(('050702',325,84,-184),('DANGER',214,42,146),('EXPLOSIVE MATERIALS',540,42,206)):q=word(t,w,h);im.paste(q,(int(600*Q-q.width/2),int((403+cy)*Q-q.height/2)))
 _T['lid']=np.asarray(im,'f')/255;im=Image.new('L',(60*Q,320*Q),0)
 for i,t in enumerate('050702'):q=word(t,24,33);im.paste(q,(int(30*Q-q.width/2),int((320-(292-50*i))*Q-q.height/2)))
 _T['end']=np.asarray(im,'f')/255;return _T
def look(im,p,x,y):
 k=max(1e-3,.45*Q/max(p.s,.2));im=cv.GaussianBlur(im,(0,0),k) if k>.5 else im;return cv.remap(im,np.float32(x*Q),np.float32(y*Q),cv.INTER_LINEAR,borderValue=0)
SLOT=[(-140.,56.),(-46.5,56.),(46.5,56.),(140.,56.)]
def recess(p):
 "Where a far level closes a flute or end panel: how deep the near one is there, and its shaded side."
 long=np.abs(p.N[...,1])>.9;end=np.abs(p.N[...,0])>.9;d=np.full(p.shape,-99.,'f')
 def slot(u,v,w,z0,z1,r):a=np.abs(u)-w/2+r;b=np.abs(v-(z0+z1)/2)-(z1-z0)/2+r;return r-np.hypot(np.maximum(a,0),np.maximum(b,0))-np.minimum(np.maximum(a,b),0)
 for x,w in SLOT:d=np.where(long&(np.abs(np.abs(p.y)-403)<2),np.maximum(d,slot(p.x-x,p.z,w,30,335,20)),d)
 for y in(-195.,195.):d=np.where(end&(np.abs(np.abs(p.x)-601)<2),np.maximum(d,slot(p.y-y,p.z,122,60,306,20)),d)
 return d
def case(p,w):
 a=n(p.S('Plastic012A','Roughness',3,4));b=n(p.S('SurfaceImperfections008',k=2.,i=5));c=full(p,(76,84,70))*(1+.018*a+.012*b)[...,None];r=.56+.03*a+.02*b;m=np.zeros(p.shape,'f');h=np.full(p.shape,.6,'f')+.006*a;s=p.slope('Plastic004',4.5,30.,6)
 d=recess(p);k=step(d,0.,2.);c=c*(1-k*(.16+.24*ga(d,7.)))[...,None];up=step(p.N[...,2],.6,.95)
 rib=(np.maximum(np.abs(p.x)-601,np.abs(p.y)-403)>7)*(np.abs(p.N[...,2])<.6);j=rib*ga(p.z-470,2.4);c=c*(1-.62*j)[...,None];h=h-.12*j # joint runs over the ribs
 P=lettering();ink=look(P['lid'],p,600-p.x,403+p.y)*up*(p.z>590)+look(P['end'],p,p.y-101+30,320-p.z)*(p.N[...,0]>.9)*(p.z<330)*(p.x>598)
 if not w:c=mix(c,.85*ink,(27,28,26));return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);G0,G1,G2,G3,G4=[grain(p,i,z) for i,z in((3,320),(5,100),(7,34),(9,11),(11,4))]
 side=step(np.abs(p.N[...,2]),.75,.4);run=soft(17,(p.x+p.y)/16,p.z/230)*side
 c=c*(1+.035*G0+.035*G1+.025*G2)[...,None];c=mix(c,.20*step(G1+.5*G2,.1,1.7),(98,106,88));c=mix(c,.18*step(-G1+.6*G2,.2,1.7),(58,66,56))
 worn=step(G2+.7*G3+.5*G4,1.35,1.8);wet=step(G3+.6*G4+.4*G2,-1.7,-1.1) # sprayed through a stencil, thin in places
 k=ink*(.72+.16*wet)*(1-.75*worn);c=mix(c,k,(27,28,26));r=r-.03*k
 film=side*np.exp(-np.maximum(p.z,0)/150)*(.55+.25*G1+.16*G2+.22*run);c=mix(c,sat(.62*film),(83,76,54));r=r+.08*sat(film)
 e=1.25*p.crest+.42*G2+.36*G3+.2*G4+.14*G1+.55*rib*(1-j)+.18*up;rub=step(e,1.15,2.1);c=mix(c,.26*rub,(116,124,104));r=r+.07*rub
 g=p.S('SurfaceImperfections013',k=2.,i=8);g=n(g.mean(2) if g.ndim==3 else g);r=r+.055*G1+.04*G2+.022*G3+.03*g*(.6+.4*step(G1,-.5,1.));k=step(-G1+.7*G2,.6,1.7);r=r-.09*k;c=c*(1-.03*k)[...,None] # handled places shine, dry ones are dull
 t=step(p.S('Scratches003',i=5,k=2.),.44,.92)*step(G1+.4*up+.5*rib,.1,1.5);c=mix(c,.42*t,(140,146,126));r=r+.05*t;h=h-.02*t
 z=soft(21,(p.x+p.y)/80,p.z/9);k=side*(p.z<210)*step(z,1.15,1.8)*step(G1,-.2,1.);c=mix(c,.5*k,(34,35,31))
 k=(p.N[...,2]<-.6)*step(G2+.6*G3,.1,1.4);c=mix(c,.4*k,(46,45,39))
 q.dust=.75*q.dust;return dirt(p,q,c,sat(np.clip(r,.3,.95)),m,h,s,grime=(38,37,29),dust=(126,122,100))
def zinc(p,w):
 a=n(p.S('Metal041A','Roughness',2.,4));c=full(p,(150,142,112))*(1+.05*a)[...,None];r=.42+.05*a;m=np.full(p.shape,.85,'f');h=.5+.02*a;s=p.slope('Metal041A',2.,5.,4)
 if not w:return c,r,m,h,s
 G2,G3,G4=grain(p,21,20),grain(p,22,7),grain(p,23,2.6);k=step(1.1*p.crest+.4*G2+.3*G3,.5,1.4);c=mix(c,.6*k,(150,150,146));r=r-.05*k;k=step(.5*G2+.6*G3+.4*G4+.5*p.crease,.95,1.6);c=mix(c,.6*k,(92,68,48));r=r+.3*k;m=m*(1-.85*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(42,36,26),dust=(130,120,98))
def black(p,w):
 a=n(p.S('Plastic012A','Roughness',4,2));c=full(p,(40,41,39))*(1+.03*a)[...,None];r=.52+.04*a;m=np.zeros(p.shape,'f');h=.5+.01*a;s=p.slope('Plastic004',5.,16.,3)
 if not w:return c,r,m,h,s
 G2,G3=grain(p,31,16),grain(p,32,6);k=step(.9*p.crest+.4*G2+.3*G3,.5,1.5);c=mix(c,.35*k,(84,84,78));r=r-.06*k;return dirt(p,soil(p),c,sat(r),m,h,s,grime=(34,31,24),dust=(118,112,94))
if __name__=='__main__':run(globals())
