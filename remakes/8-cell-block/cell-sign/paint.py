"""Pale green painted steel panel with a white sprayed stencil figure, blue-grey back, worn zinc bolts. See guide/paint.md. NUMBER=1..8 picks the figure."""
import os
from painter import *
NUM=os.environ.get('NUMBER','8');BOLTS=[(-109.,75.),(-109.,291.),(108.,76.),(108.,290.)];Q=4
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
@lru_cache(20)
def noise(seed):t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);return t/t.std()
def flat(seed,x,z,mm):return cv.remap(noise(seed),np.float32((x/mm*2+200)%511),np.float32((z/mm*2+200)%511),cv.INTER_LINEAR)
def patches(p,k=1.):
 e=np.abs(p.N[...,1])<.5;x=np.where(p.N[...,1]>.5,p.x+1700,p.x+p.y*e);z=p.z+p.y*e*.7;return [flat(s,x,z,mm*k) for s,mm in((3,230),(5,90),(6,34),(7,13),(8,5))]
@lru_cache(1)
def figure():
 "Stencil figure on a 400 x 365 mm field: a heavy serif figure cut by the bridges that hold a stencil together."
 w,h=int(400*Q),int(365*Q);f=font('timesbd.ttf',1500);b=f.getbbox(NUM);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),NUM,fill=255,font=f);tw=(200 if NUM=='1' else 262)*Q;g=g.resize((tw,308*Q),Image.LANCZOS);d=ImageDraw.Draw(g);c=lambda x0,z0,x1,z1:d.rectangle([x0*Q,(308-z1)*Q,x1*Q,(308-z0)*Q],fill=0);m=tw/Q/2
 if NUM in '23568':c(m-12,-1,m+12,309)
 if NUM=='1':c(0,34,300,50);c(0,232,300,246)
 if NUM=='4':c(0,104,300,118);c(136,118,150,309)
 if NUM=='7':c(0,214,300,230)
 S=Image.new('L',(w,h),0);S.paste(g,((w-tw)//2,int(28*Q)));a=np.asarray(S).astype('f')/255;return cv.GaussianBlur(a,(0,0),.45*Q),cv.GaussianBlur(a,(0,0),3.2*Q)
def look(p,a):return cv.remap(a,np.float32((p.x+200)*Q-.5),np.float32((365-p.z)*Q-.5),cv.INTER_LINEAR)
def rusty(p,G_,R0):
 G0,G1,G2,G3,G4=G_;c=full(p,(92,65,49))*(1+.12*R0)[...,None];c=mix(c,.5*step(-.7*G2+.5*G3+.4*R0,.1,1.8),(58,45,38));return mix(c,.45*step(.6*G2+.6*G3+.5*R0,.4,1.9),(134,88,55))
def enamel(p,w,rear=False):
 fr=p.N[...,1]<-.6;o=n(p.S('PaintedMetal014','Roughness',2.6,3));c=full(p,(92,103,112) if rear else (122,185,148))*(1+.02*o)[...,None];r=.46+.05*o;m=np.zeros(p.shape,'f');h=.6+.012*o;s=p.slope('PaintedMetal009',2.4,14.,3);ink=np.zeros(p.shape,'f')
 if not rear:a,soft=figure();ink=look(p,a)*fr;mist=look(p,soft)*fr*(1-ink);c=mix(c,.95*ink,(213,216,211));c=mix(c,.22*mist,(190,208,196));r=r+.10*ink;h=h+.02*ink
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);G_=patches(p);G0,G1,G2,G3,G4=G_;R0=np.clip(n(p.S('Rust004','Roughness',2.4,3)),-2.5,2.5);dn=1-ink
 # grime of years: brown film from above, green-grey at the lower edge, as in the game's dirt picture
 top=step(p.z,235,362);low=step(-p.z,-110,-5);streak=flat(41,p.x*4.2,p.z*.35,34)
 c=mix(c,(.42*top*step(streak+.5*G1,-1.2,1.2)*(.4+.6*dn)) ,(126,106,86) if rear else (88,104,78));c=mix(c,.40*low*step(.8*streak+.6*G2,-1.,1.3)*(.4+.6*dn),(104,100,80) if rear else (70,92,68));c=mix(c,.26*step(G1+.7*G2+.4*G3,.1,1.6)*(.4+.6*dn),(146,134,114) if rear else (92,140,110));r=r+.12*top+.12*low
 # the figure is rubbed thin in places and shows the green below
 thin=ink*step(G2+.7*G3+.6*G4-.2,.5,1.3);c=mix(c,.55*thin,(128,178,148))
 d=np.full(p.shape,1e3,'f')
 for x,z in BOLTS:d=np.minimum(d,np.hypot(p.x-x,p.z-z))
 near=1.35*np.exp(-(np.maximum(d-21,0)/9.)**2)*(d>20);e=.36*G2+.42*G3+.32*G4+near+1.15*p.crest-.35;gone=step(e,1.18,1.27);ring_=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.4*p.s))*1.9)*(1-gone);c=mix(c,.6*ring_*step(G3+.7*G4+.6,-.2,.6),(172,212,188) if not rear else (150,156,160))
 stain=sat(cv.GaussianBlur(gone,(0,0),max(1.,5*p.s))*1.5)*(1-gone);c=mix(c,.42*stain*step(G2+.6*G3+.7,-.4,1.2),(138,96,64))
 c=c*(1-gone)[...,None]+rusty(p,G_,R0)*gone[...,None];r=r*(1-gone)+.82*gone;h=h-gone*(.22-.04*R0)
 run=np.zeros(p.shape,'f')
 for i,(x,z) in enumerate(BOLTS):
  for k,L in((-9,30.),(4,62.),(12,24.)):run=np.maximum(run,ga(p.x-x-k-1.8*flat(31+i,p.x*0+x+k*9,p.z,50),2.6)*(p.z<z-8)*np.exp(-(z-18-p.z)/L).clip(0,1))
 c=mix(c,.6*run*(1-gone)*(np.abs(p.N[...,1])>.5),(116,74,48));r=r+.10*run
 q=soil(p);t=step(q.scr,.5,.95)*(1-gone);c=mix(c,.25*t,(150,146,136) if rear else (168,196,178));return dirt(p,q,c,sat(r),m,h,s,grime=(62,52,42),dust=(150,142,126))
def rear(p,w):return enamel(p,w,True)
def bolt(p,w):
 G_=patches(p,.35);G0,G1,G2,G3,G4=G_;a=n(p.S('PaintedMetal014','Roughness',4,3));c=full(p,(148,147,143))*(1+.04*a)[...,None];r=.42+.05*a;m=np.full(p.shape,.9,'f');h=.5+.02*a;s=p.slope('Rust004',4.,10.,3)
 if 'end' in p.key:h=h+.10*np.sin(p.y*2*np.pi/2.5)
 if w:k=step(.6*G1+.6*G2+.5*G3+.3*G4-.3*p.crest,-.5,.8);c=c*(1-.88*k)[...,None]+rusty(p,G_,G3)*(.88*k)[...,None];r=r+.34*k;m=m*(1-.92*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(50,42,36),dust=(140,132,118))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
