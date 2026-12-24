"""Dark painted steel plate, bare rusty wire, porcelain and a frosted bulb that is switched off: the game brings its own light. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
def steel(p,w):
 o=n(p.S('PaintedMetal014','Roughness',3,4));c=full(p,(74,72,69))*(1+.03*o)[...,None];r=.55+.05*o;m=np.zeros(p.shape,'f');h=.55+.012*o;s=p.slope('PaintedMetal009',3.4,15.,4);R=np.hypot(p.x,p.y);d=234-p.z
 slot=np.zeros(p.shape,'f')
 if 'screw' in p.key:t=.7071;q=np.abs((p.x-p.x[p.on].mean())*t-(p.y-p.y[p.on].mean())*t) if p.on.any() else p.x*0+9;slot=step(q,.9,.6);h=h-.4*slot
 if not w:return c*(1-.7*slot)[...,None],r,m,h,s
 p.ao=np.maximum(p.ao,.35);G0=grain(p,3,90);G1=grain(p,5,40);G2=grain(p,6,14);G3=grain(p,7,5);G4=grain(p,8,2.)
 c=mix(c,.35*step(G0+.5*G1,-.3,1.5),(92,88,82));c=mix(c,.30*step(-G0+.4*G1,.1,1.6),(56,54,53))
 e=1.25*p.crest+.42*G2+.34*G3+.18*G4-.45*(1-p.crest);gone=step(e,1.18,1.3);rim=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.4*p.s))*1.7)*(1-gone);rust_=step(G2+.6*G3+.5*G4,.2,1.2)
 met=full(p,(132,128,122))*(1+.06*G3)[...,None];met=mix(met,.85*rust_,(104,62,38));c=mix(c,.45*rim,(46,40,37));c=mix(c,gone,met);r=r*(1-gone)+(.45+.3*rust_)*gone;m=.85*gone*(1-.85*rust_);h=h-.16*gone
 # rust breaks out in the grooves and round the rivets and runs a little
 groove=ga(R-148,2.2)+ga(R-143,2.)+.8*ga(R-60,3.);a=np.arctan2(p.y,p.x);near=np.abs((np.degrees(a)+22.5)%45-22.5)*pi_/180*R;riv=np.exp(-(np.hypot(near,(R-133.75)*1.28)/6.5)**2)*(d<34)*(R>120)
 k=sat(.75*groove*step(G1+.7*G2,-.3,1.2)+.8*riv*step(G2+.5*G3+.5,-.4,1.))*(1-gone);c=mix(c,.7*k,(98,58,37));r=r+.2*k
 k=step(G1+.6*G2+.5*G3+.3*G4,1.75,2.2)*(1-gone);c=mix(c,.75*k,(104,64,42));r=r+.2*k;h=h+.10*k*(1+G4)+.03*step(G0+.5*G1,-.1,.1)
 heat=ga(d-108,17)*(R<34);c=mix(c,.5*heat,(70,50,37));r=r+.08*heat # the lamp has browned the mouth of the neck
 knurl=ga(d-89,4.)*(R<36)*(R>28);h=h+.10*knurl*np.sign(np.sin(a*46));c=c*(1-.18*knurl*(np.sin(a*46)<0))[...,None]
 c=c*(1-.75*slot)[...,None];ceil=step(d+1.1*G2+.8*G3,3.4,2.5)*(R>150);c=mix(c,.8*ceil,(168,163,150));r=r+.2*ceil # ceiling paint slopped over the rim
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(44,38,32),dust=(120,112,100))
pi_=np.pi
def wire(p,w):
 a=n(p.S('Metal009','Roughness',4,3));c=full(p,(122,118,112))*(1+.05*a)[...,None];r=.42+.05*a;m=np.ones(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,8.,3);R=np.hypot(p.x,p.y);ang=np.degrees(np.arctan2(p.y,p.x));off=np.abs((ang+22.5)%45-22.5)*pi_/180*R
 zz=np.minimum(np.minimum(np.abs(p.z-190),np.abs(p.z-80)),np.abs(p.z-4));weld=np.exp(-((off/4.2)**4+(zz/4.2)**4)) # a flat weld at every crossing
 h=h+.25*weld
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);G1=grain(p,5,40);G2=grain(p,6,13);G3=grain(p,7,4.5);G4=grain(p,8,1.8)
 paint=step(G1+.7*G2+.5*G3-1.2*(p.z<14)-.5*p.crest+.15,-.35,.0);c=mix(c,paint,(78,75,71));r=r*(1-paint)+.58*paint;m=m*(1-paint);h=h+.06*paint # dark paint, worn off the wire in places
 rs=step(G2+.7*G3+.5*G4+1.1*weld-.5*(p.z<8),.55,1.5);c=mix(c,.88*rs,(104,62,38));c=mix(c,.5*rs*step(G4,.2,1.2),(140,86,48));r=r+.32*rs;m=m*(1-.9*rs)
 k=step(p.N[...,2],.35,.9);c=mix(c,.35*k,(126,118,106));r=r+.12*k;c=mix(c,.35*weld*(1-rs),(58,52,48))
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(48,40,33),dust=(124,116,103))
def strap(p,w):
 a=n(p.S('Metal009','Roughness',4,3));c=full(p,(116,113,108))*(1+.05*a)[...,None];r=.45+.05*a;m=np.ones(p.shape,'f')*.9;h=.5+.02*a;s=p.slope('Plastic004',4.,8.,3)
 if w:G2=grain(p,6,12);G3=grain(p,7,4.);G4=grain(p,8,1.7);rs=step(G2+.7*G3+.5*G4,.1,1.2);c=mix(c,.85*rs,(100,60,38));r=r+.3*rs;m=m*(1-.9*rs);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(48,40,33),dust=(124,116,103))
 return c,r,m,h,s
def zinc(p,w):
 c,r,m,h,s=strap(p,w)
 if p.on.any():q=np.abs((p.x-p.x[p.on].mean())*.8-(p.y-p.y[p.on].mean())*.6);k=step(q,.75,.5);h=h-.4*k;c=c*(1-.75*k)[...,None]
 return c,r,m,h,s
def porcelain(p,w):
 a=n(p.S('Plastic004','Roughness',4,3));c=full(p,(208,203,190))*(1+.02*a)[...,None];r=.24+.05*a;m=np.zeros(p.shape,'f');h=.5+.01*a;s=p.slope('Plastic004',4.,4.,3);R=np.hypot(p.x,p.y)
 if w:G3=grain(p,7,6);k=step(R+G3,21.6,19.2);c=mix(c,.6*k,(128,92,58));k=step(R+.5*G3,22.4,23.4);c=mix(c,.45*k,(96,84,70));r=r+.15*k
 return c,sat(r),m,h,s
@lru_cache(1)
def stamp():
 im=Image.new('L',(520,300),0);d=ImageDraw.Draw(im);f=font('arialbd.ttf',92);g=font('arial.ttf',62)
 for t,y,q in(('ULTOR',20,f),('100W 120V',150,g)):w=d.textlength(t,font=q);d.text((260-w/2,y),t,fill=255,font=q)
 return np.asarray(im).astype('f')/255
def glass(p,w):
 a=n(p.S('Plastic004','Roughness',4,3));R=np.hypot(p.x,p.y);d=234-p.z;brass=step(d,113.6,113.);c=full(p,(206,203,196))*(1+.012*a)[...,None];c=mix(c,brass,(150,116,62));r=.42+.075*a;m=.9*brass;h=.5+.01*a+.15*brass*np.sin(d*2.4);s=p.slope('Plastic004',4.,3.,3)
 ca,sa=np.cos(np.radians(-22.5)),np.sin(np.radians(-22.5));X_,Y_=p.x*ca-p.y*sa,p.x*sa+p.y*ca;up=np.degrees(np.arctan2(X_,-Y_));u=np.float32((up*pi_/180*39/13+.5)*520);v=np.float32((d-189.75)/7.5*300);ink=cv.remap(stamp(),u,v,cv.INTER_AREA if 0 else cv.INTER_LINEAR)*(Y_<0) # maker's mark burnt on the front of the globe
 if w:G1=grain(p,5,30);G2=grain(p,6,10);k=step(d,160,126)*(1-brass);c=mix(c,.4*k,(140,126,108));k=step(G1+.5*G2,.2,1.6);c=mix(c,.2*k,(160,148,130));r=r+.16*k+.03*G2;c=mix(c,.4*brass*step(G2,-.4,1.),(92,70,44))
 c=mix(c,.7*ink,(84,80,78));return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
