"""Red cabinet enamel that has gone patchy, chipped to primer and rust at the edges, scraped white words, black strap handle, dull chrome lock. See guide/paint.md."""
from painter import *
from PIL import Image,ImageDraw
import os
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
def runs(p,seed,wide,tall):
 "Streaks that hang down, by real position."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a=np.where(np.abs(p.N[...,0])>.6,p.y+300,p.x);return cv.remap(t,np.float32((a/wide*2+130)%255),np.float32((p.z/tall*2+30)%255),cv.INTER_LINEAR)*(np.abs(p.N[...,2])<.6)
def words():
 "FIRE HOSE, 390 x 62 mm at 8 pixels per mm."
 im=Image.new('L',(3280,640),0);d=ImageDraw.Draw(im);f=font('arialbd.ttf',690);q=d.textbbox((0,0),'FIRE HOSE',font=f);t=Image.new('L',(q[2]-q[0],q[3]-q[1]),0);ImageDraw.Draw(t).text((-q[0],-q[1]),'FIRE HOSE',font=f,fill=255);im.paste(t.resize((3120,496)),(80,72));return np.asarray(im).astype('f')/255
def font(f,s):
 from PIL import ImageFont
 return ImageFont.truetype(f,s)
DENTS=((205,560,58,3.2),(-215,640,40,2.2),(95,262,54,2.8),(-60,120,34,2.),(290,210,30,2.4),(-140,430,75,1.6)) # x, z, size, depth in mm
def dents(p):
 "Knocks in the door, as a height field: a shallow bowl with a slightly raised rim."
 H=np.zeros(p.shape,'f')
 for i,(x,z,s_,d) in enumerate(DENTS):a=.5*i;u,v=(p.x-x)*np.cos(a)+(p.z-z)*np.sin(a),-(p.x-x)*np.sin(a)+(p.z-z)*np.cos(a);r=np.hypot(u/1.35,v)/s_;H+=-d*np.exp(-(r*1.5)**2)+.16*d*np.exp(-((r-1.25)/.35)**2)
 return H
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def red(p,w):
 X,Z=p.x,p.z;front=step(-p.N[...,1],.6,.85);face='door/face' in p.key;door='door' in p.key;o=n(p.S('PaintedMetal009','Roughness',3,4))
 c=full(p,(168,30,30))*(1+.02*o)[...,None];r=.40+.04*o;m=np.zeros(p.shape,'f');h=np.full(p.shape,.62,'f')+.012*o;s=p.slope('PaintedMetal009',2.2,7.5,3)
 wd=np.zeros(p.shape,'f')
 if face:
  im=words();u,v=np.float32((X+12+205)*8),np.float32((378+40-Z)*8);k=max(.6,8*p.s*.4) if p.s<4 else .6;wd=cv.remap(cv.GaussianBlur(im,(0,0),max(.6,8/max(p.s,.5)*.35)),u,v,cv.INTER_LINEAR)
  H=dents(p);h=h+.03*H;s=s+folds(p,H)*2.2
 if not w:c=mix(c,wd,(214,208,196));return c,r,m,h,s
 p.ao=np.maximum(p.ao,.42);q=soil(p);G0=grain(p,3,240);G1=grain(p,5,90);G2=grain(p,6,30);G3=grain(p,7,11);G4=grain(p,8,4);a1=runs(p,11,40,260);a2=runs(p,12,12,170)
 c=mix(c,.42*step(.8*G0+.35*G1,-.1,1.7),(136,24,44));c=mix(c,.40*step(-.8*G0+.4*G1+.3*a1,.1,1.8),(188,48,26)) # the old picture's purple and orange patches: sun and old touch-up paint
 c=mix(c,.30*step(-.5*G1+.5*a1,.5,1.9),(92,20,20));r=r+.06*G1+.05*step(G0,-.5,1.5)
 sc=step(p.S('Scratches003',i=5,k=2.2),.42,.9)*step(G1+.3*G2,.1,1.5)*front;c=mix(c,.40*sc,(200,104,92));r=r+.10*sc
 # white words: thin paint, scraped along with the door
 if face:
  gone=step(.62*G2+.55*G3+.35*G4+.5*step(X,120,200)+.35*step(-Z,-352,-340),1.35,1.9);thin=wd*(1-.7*gone)*(1-.25*step(G3+.6*G4,.1,1.6));c=mix(c,.93*thin,(212,204,190));r=r+.10*thin;h=h+.010*thin
 # chips at edges and round the grip
 ex=402.5-np.abs(X);ez=np.minimum(Z,795.4-Z);e2=np.sort(np.stack([np.maximum(ex,0),np.maximum(ez,0),np.where(p.y<0,np.maximum(p.y+135,0),60)]),0);rim=np.exp(-e2[1]/5.)
 dd=np.minimum(np.abs(np.abs(X)-379.3),np.abs(np.abs(Z-397.7)-374.5));lip=np.exp(-dd/4.)*front*(np.abs(X)<384)*(np.abs(Z-397.7)<379);grip=np.exp(-(np.hypot((X+318)/46,(Z-235)/170))**4)*face;low=step(-Z,-70,-5)
 hx=np.exp(-np.hypot((X-380.8)/14,np.minimum(np.abs(Z-157),np.abs(Z-679))/48)**2)*front
 e=1.35*rim+.95*lip+.75*p.crest+.52*G2+.40*G3+.16*G4+.22*G1+.42*low+.45*hx+.30*grip*(X<-300);e=e-.55*(1-np.maximum(rim,lip))-.22;gone=step(e,1.62,1.72);soft=step(e,1.05,1.65);prim=step(e,1.45,1.55)
 c=mix(c,.24*soft,(110,34,28));c=c*(1-prim)[...,None]+full(p,(142,126,112))*(1+.05*o)[...,None]*prim[...,None];r=r+.18*prim
 R0=n(p.S('Rust004','Color',3,3).mean(2)) if p.S('Rust004','Color',3,3).ndim==3 else n(p.S('Rust004','Color',3,3));b=full(p,(96,62,42))*(1+.15*R0)[...,None];b=mix(b,.5*step(G3+.4*R0,.2,1.7),(146,88,48));b=mix(b,.5*step(-G2+.4*G3,.3,1.7),(52,38,31))
 c=c*(1-gone)[...,None]+b*gone[...,None];r=r*(1-gone)+.84*gone;h=h-.05*prim-.05*gone+.03*R0*gone
 k=step(a2+.4*a1+.9*np.exp(-np.abs(Z-20)/40),.9,2.1)*(1-gone)*(np.abs(p.N[...,2])<.6);c=mix(c,.22*k,(84,38,26)) # brown runs
 # darker field where hands have held the door for years, as in the old picture
 k=grip*step(G1+.5*G2+.9,-.6,1.2);c=mix(c,.42*k*(1-gone),(70,24,24));r=r-.10*k
 k=step(p.N[...,2],.7,.95)*step(G2+.6*G1+.8,-.5,1.3);c=mix(c,.30*k,(132,112,98));r=r+.2*k # dust on top
 return dirt(p,q,c,sat(r),m,h,s,grime=(48,28,24),dust=(150,112,98))
def black(p,w):
 a=n(p.S('Plastic004','Roughness',4,3));c=full(p,(40,37,36))*(1+.05*a)[...,None];r=.50+.05*a;m=np.zeros(p.shape,'f')+.1;h=.5+.02*a;s=p.slope('Plastic004',4.,9.,3)
 if not w:return c,r,m,h,s
 G2=grain(p,6,18);G3=grain(p,7,6);k=ga(p.z-275,62)*step(G2+.5*G3+.9,-.4,1.3)*(p.y<-160);c=mix(c,.55*k,(108,100,94));r=r-.16*k;m=m+.45*k;k=step(G3+.4*G2+.9*p.crest,.9,1.7);c=mix(c,.6*k,(104,74,54));r=r+.2*k
 k=(p.z>372)*step(G2+.6*G3+.3,.2,.5);c=mix(c,.85*k,(150,28,28)) # red smear on the upper foot
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(44,34,29),dust=(132,116,104))
def chrome(p,w):
 a=n(p.S('Metal049B','Roughness',3,4)) if 'Metal049B' in sc.ROWS else n(p.S('Plastic004','Roughness',3,4));c=full(p,(150,147,140))*(1+.03*a)[...,None];r=.36+.06*a;m=np.zeros(p.shape,'f')+.85;h=.5+.02*a;s=p.slope('Plastic004',3.,8.,3)
 if 'lock' in p.key:
  dx,dz=p.x+304,p.z-97.7;k=(p.y<-144)*step(-np.abs(dx*.95+dz*.31),-1.3,-.7)*step(-np.abs(dz*.95-dx*.31),-7.6,-6.8);h=h-.3*k;c=c*(1-.85*k)[...,None];m=m*(1-.6*k)
 if not w:return c,r,m,h,s
 G2=grain(p,6,12);G3=grain(p,7,4);k=step(G2+.6*G3,.1,1.6);c=mix(c,.42*k,(104,92,78));r=r+.22*k;m=m-.3*k;c=mix(c,.3*p.crest,(196,192,184));return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(46,34,28),dust=(132,116,104))
if __name__=='__main__':run(globals())
