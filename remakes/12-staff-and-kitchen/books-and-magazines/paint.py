"""Red brown library buckram: fine weave, white printed title on both covers as on the old model, two gold bands and the title on the round back, cream page block of uneven sheets. Rubbed pale at corners, edges and joints, darker where hands hold it. See guide/paint.md."""
from painter import *
from functools import lru_cache
from PIL import Image,ImageDraw
from math import radians,sin,cos,pi
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
CA,SA=cos(radians(62)),sin(radians(62));ZM=34.;Q=8
def own(p):"Place in the book's own frame: x toward the spine, y toward the head.";return p.x*CA+p.y*SA,-p.x*SA+p.y*CA
def line(im,t,f,x0,x1,y0,y1):
 "One line of letters stretched into its box, as the old cover has them."
 F_=font(f,600);b=F_.getbbox(t);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),t,fill=255,font=F_);im.paste(g.resize((int((x1-x0)*Q),int((y1-y0)*Q)),Image.LANCZOS),(int(x0*Q),int(y0*Q)))
@lru_cache(1)
def cover():
 "Title block, millimetres from its upper left corner (-113, 102); boxes read from the old picture."
 im=Image.new('L',(248*Q,175*Q),0);B='BOOKOSB.TTF'
 for t,x0,x1,y0,y1 in(('THE LEGAL',5,202,0,21),('CASES THAT',4,227,35,56),('FORMED OUR',0,247,70,91),('NATION',33,172,105,126),('by',81,105,132.5,147),('Rubabius Magud',7,207,152,171)):line(im,t,B,x0,x1,y0,y1)
 return cv.GaussianBlur(np.asarray(im,'f')/255,(0,0),.5)
@lru_cache(1)
def spine():
 "Title across the back, 46 mm wide, 210 mm high."
 im=Image.new('L',(46*Q,222*Q),0);B='BOOKOSB.TTF'
 for t,x0,x1,y0 in(('THE',14,32,0),('LEGAL',4,42,15),('CASES',4,42,30),('THAT',9,37,45),('FORMED',1,45,60),('OUR',13,33,75),('NATION',2,44,90)):line(im,t,B,x0,x1,y0,y0+9.5)
 line(im,'MAGUD',B,9,37,128,134.5);line(im,'ULTOR',B,13,33,206,210);line(im,'PRESS',B,13,33,213,217);return cv.GaussianBlur(np.asarray(im,'f')/255,(0,0),.5)
def look(a,x,y):return cv.remap(a,np.float32(np.clip(x*Q-.5,-2,1e4)),np.float32(np.clip(y*Q-.5,-2,1e4)),cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=0)
def buckram(p,w,inner=False):
 X,Y=own(p);nz=p.N[...,2];up,low=nz>.75,nz<-.75;G=[grain(p,i,g) for i,g in((3,190),(5,70),(6,26),(7,9),(8,3.4))];f=grain(p,9,1.3)
 back=p.key.startswith('back');a=n(p.S('Fabric030','Color',5,3).mean(2) if p.S('Fabric030','Color',5,3).ndim==3 else p.S('Fabric030','Color',5,3))
 A_=np.where(np.abs(nz)>.5,X,p.z);wv=np.sin(A_*2*pi/1.25+.5*G[4])*np.sin(Y*2*pi/1.25+.5*f) # threads
 c=full(p,(140,68,44))*(1+.022*a+.02*wv+.03*G[1]+.025*G[2]+.018*G[3])[...,None];c=mix(c,.22*step(G[0]+.6*G[1]+.3*G[2],.1,1.8),(112,66,42));r=.68+.02*a+.02*G[3];m=np.zeros(p.shape,'f');H=.030*wv+.030*f+.05*G[4]+.03*G[3];h=.5+.02*wv;s=folds(p,H)+.8*p.slope('Fabric030',5,9.,3)
 ink=np.zeros(p.shape,'f');gold=ink.copy()
 if not inner and not back:ink=look(cover(),(X+7)/.95+113,102-Y)*(up&(p.z>40))+look(cover(),(-X-7)/.95+113,102-Y)*(low&(p.z<30))
 if back:
  t=np.arcsin(np.clip((p.z-ZM)/58.,-1,1))*58.;out=(X>147)&(p.N[...,0]*CA+p.N[...,1]*SA>.3);ink=look(spine(),23-t,130-Y)*out
  for y in(163.,-165.):gold=np.maximum(gold,step(np.abs(Y-y),2.9,2.5)*out);d=np.abs(np.abs(Y-y)-6.);k=step(d,1.4,.7)*out;c=mix(c,.45*k,(72,40,30));H=H-.12*k
 rub=np.zeros(p.shape,'f')
 if w:rub=step(.55*G[3]+.6*G[4]+.5*f+.35*G[2],.95,1.9)
 k=ink*(1-.45*rub);c=mix(c,.94*k,(219,214,206));r=r-.10*k;k=gold*(1-.6*rub);c=mix(c,.92*k,(203,128,58));r=r-.26*k;m=m+.35*k;s=folds(p,H)*(1-.35*np.maximum(ink,gold))[...,None]+.8*p.slope('Fabric030',5,9.,3)
 if not w:return c,sat(r),m,h,s
 p.ao=np.where(low&(p.z<1.),.95,np.maximum(p.ao,.42))
 dx=np.minimum(X+156,400);dy=187-np.abs(Y);side=np.minimum(dx,dy) if not back else dy;corner=np.hypot(dx,dy) if not back else 1e3
 hold=step(side+10*G[2]+5*G[3],62,2);c=mix(c,.38*hold*(1-.5*ink),(84,48,35)) # hands have darkened the borders
 j=step(np.abs(X-139)+2*G[3],16,1)*(np.abs(nz)>.5);c=mix(c,.34*j,(74,43,33))
 near=sat(p.crest+ga(corner,16.)+step(side,14,1));e=.62*p.crest+.95*ga(corner,15.)+.35*step(side,3.2,.4)+(.24*G[3]+.30*G[4]+.22*f+.12*G[2])*(.35+.65*near);k=step(e,.72,1.30);c=mix(c,.62*k,(173,116,88));r=r+.08*k # threads worn pale
 k=step(e+.35*ga(corner,9.),1.42,1.75);c=mix(c,.8*k,(158,146,126));r=r+.10*k;H=H-.18*k # grey board shows at the corners
 if back:k=step(np.abs(X-156)+1.2*G[3],5.,1.)*step(G[1]+.6*G[2],-.6,1.4);c=mix(c,.26*k*(1-ink)*(1-gold),(168,104,76))
 q=soil(p);t=step(q.scr,.5,.95)*step(G[1]+.4*G[2],.1,1.4);c=mix(c,.22*t,(182,130,104));r=r+.05*t
 k=step(G[2]+.7*G[3]-.3*G[1],1.5,2.2)*(1-.6*ink);c=mix(c,.22*k,(76,46,34));r=r-.12*sat(q.hand)*up # old stains, shine from fingers
 q.dust=.25*q.dust;q.grime=.7*q.grime;return dirt(p,q,c,sat(r),sat(m),h,folds(p,H)*(1-.35*ink)[...,None]+.8*p.slope('Fabric030',5,9.,3),grime=(60,38,30),dust=(150,132,114))
def cloth(p,w):return buckram(p,w)
def inner(p,w):return buckram(p,w,True)
def pages(p,w):
 "Edges of many sheets: groups of uneven depth, lines run along the block."
 X,Y=own(p);side=np.abs(p.N[...,0]*CA+p.N[...,1]*SA)>.6;L=np.where(side,Y,X);z=p.z+.35*soft(20,L/120,p.z/40);G=[grain(p,i,g) for i,g in((23,60),(24,20),(25,6),(26,2.2))]
 A_=soft(31,z/5.2,L/900);B_=soft(32,z/1.9,L/500);C_=soft(33,z/.75,L/160);t=np.clip(.5*A_+.6*B_+.5*C_,-2.2,2.2)
 c=full(p,(221,216,200))*(1+.052*t+.012*G[1])[...,None];gap=step(-B_-.6*C_+.2*G[2],1.1,2.1);c=mix(c,.46*gap,(142,132,112));r=.86+.02*C_;m=np.zeros(p.shape,'f');H=.16*A_+.16*B_+.07*C_-.12*gap+.02*G[3];h=.5+.02*B_;s=folds(p,H)
 if not w:return c,sat(r),m,h,s
 p.ao=np.maximum(p.ao,.55);e=np.minimum(p.z-4,64-p.z);c=mix(c,.20*step(e+2*G[1],9,0),(186,166,130));c=mix(c,.15*step(G[0]+.6*G[1],.2,1.7),(200,182,148))
 if True:k=ga(Y+20,62)*side*step(G[1]+.6*G[2]+.5,-.8,1.2)*step(e,2,14);c=mix(c,.17*k,(150,136,114)) # thumbs
 k=step(G[1]+.7*G[2]+.4*G[3],1.7,2.2);c=mix(c,.18*k,(170,146,110));q=soil(p);q.grime=.75*q.grime;return dirt(p,q,c,sat(r),m,h,s,grime=(96,80,60),dust=(150,138,118))
def band(p,w):
 X,Y=own(p);k=step(np.sin(p.z*2*pi/3.2),-.35,.35);g=grain(p,41,.9);c=full(p,(196,182,150))*(1+.04*g)[...,None];c=mix(c,.9*k,(124,42,36));z=np.zeros(p.shape,'f');s=folds(p,.08*g+.07*np.sin(p.z*2*pi/1.6));q=(c,.66+.03*g,z,.5+.02*g,s);return dirt(p,soil(p),*q) if w else q
if __name__=='__main__':run(globals())
