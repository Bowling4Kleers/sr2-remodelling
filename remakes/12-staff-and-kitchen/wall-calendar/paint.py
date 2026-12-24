"""Cheap printed wall calendar: white coated board with a landscape newly painted after the old model's (deep blue sky, clouds, green meadow), September pad with printed grid, red and black pen rings round some days, no writing, tin strip. Slightly yellowed, thumbed at the lower edge. No maker, no year, no phone number. See guide/paint.md."""
from painter import *
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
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
def fibre(p):return grain(p,31,.9)+.7*grain(p,32,2.6)
Q=8 # picture points per mm
X0,X1,Z0,Z1=-148.5,148.5,200.,345. # landscape
@lru_cache(1)
def landscape():
 h,w=int((Z1-Z0)*Q),int((X1-X0)*Q);u,v=np.meshgrid(np.linspace(0,1,w,dtype='f'),np.linspace(0,1,h,dtype='f'));A_=w/h
 def fb(sd,s,oct=6,sx=1.):return sum(soft(sd+i,u*A_*s*2**i*sx,v*s*2**i)*.55**i for i in range(oct))/1.25
 t=np.clip(v/.81,0,1)[...,None];sky=np.array([8,92,172],'f')*(1-t)**1.2+np.array([152,186,232],'f')*(1-(1-t)**1.2);sky=sky*(1+.05*(u-.5)[...,None])
 puffs=[[(.03,.02,.10,.07),(.12,.05,.10,.09),(.20,.11,.07,.07),(.27,.17,.05,.03)],[(.07,.45,.06,.08),(.13,.38,.075,.11),(.19,.36,.06,.10),(.28,.41,.06,.11),(.37,.50,.05,.07),(.43,.56,.04,.03)],[(.55,.34,.05,.06),(.61,.31,.06,.09),(.68,.33,.06,.09),(.76,.42,.07,.07),(.83,.49,.05,.035)],[(.61,.59,.045,.022)],[(.87,.60,.035,.016)],[(.05,.63,.05,.02)]]
 rn=np.random.default_rng(77);puffs=[[(x+a*q*np.cos(t)*1.0,y+b*(.25-.8*q*np.abs(np.sin(t))),a*z,b*z*.9) for x,y,a,b in g for q,t,z in [(0,0,.8)]+[(rn.uniform(.45,1.05),rn.uniform(0,np.pi),rn.uniform(.28,.55)) for _ in range(9)]] if len(g)>1 else g for g in puffs]
 im=sky.copy();E=.42*fb(3,3.2)+.20*fb(23,13.,4)
 for i,g in enumerate(puffs):
  d=np.full(u.shape,-9.,'f');base=max(y+b*.75 for _,y,_,b in g)
  for x,y,a,b in g:d=np.maximum(d,1-np.sqrt(((u-x)/a)**2+((v-y)/b)**2))
  d=d*1.15+1.05*E-np.clip((v-base)/.05,0,3)*.45;al=step(d,-.10,.42);top=min(y-b for _,y,_,b in g)
  lit=cv.GaussianBlur(d,(0,0),7);sh=np.clip((np.roll(lit,-16,0)-np.roll(lit,16,0))*1.5,-.6,.6);k=sat(.80-.62*np.clip((v-top)/(base-top+.02),0,1)+.95*sh+.10*E)[...,None]
  im=im*(1-al[...,None])+al[...,None]*(np.array([146,168,208],'f')*(1-k)+np.array([253,252,249],'f')*k)
 hz=step(fb(41,2.2,5,.35)-.2,.3,1.7)*ga(v-.67,.10);im=mix(im,.45*hz,(196,211,236)) # low haze banks
 ridge=.808+.006*soft(51,u*5,u*0)+.004*soft(52,u*22,u*0)+.0025*soft(53,u*80,u*0);g=sat((v-ridge)/(1-ridge));land=v>ridge;br=fb(55,7.,5,.35)
 far=np.array([52,104,84],'f');mid=np.array([88,150,66],'f');near=np.array([116,178,62],'f');k1=step(g+.10*br,.10,.34)[...,None];k2=step(g+.12*br,.45,.95)[...,None];G=(far*(1-k1)+mid*k1)*(1-k2)+near*k2
 G=G*(1+.10*fb(61,20.,4,.25)+.07*soft(62,u*A_*260,v*60)*step(g,.35,.9))[...,None];tr=step(soft(63,u*60,v*30)+.5*soft(64,u*150,v*80),.1,1.)*ga(g-.07,.09);G=mix(G,.65*tr,(26,68,48))
 G=mix(G,.5*step(soft(65,u*4.,g*3.)+.4*br,.7,1.6)*step(g,.2,.45),(150,196,70));G=mix(G,.35*step(-soft(66,u*3.,g*4.),.6,1.6)*step(g,.15,.4),(48,112,58));fl=step(soft(67,u*A_*150,v*150),2.1,2.5)*step(g,.45,.8);G=mix(G,.75*fl,(236,214,92))
 im=np.where(land[...,None],G,im);im=cv.GaussianBlur(im,(0,0),1.1);im=im+1.6*np.random.default_rng(9).standard_normal((h,w,1)).astype('f');return np.clip(im,0,255).astype('f')
F=lambda n,s:ImageFont.truetype('C:/Windows/Fonts/'+n,int(s))
PX,PZ=172.,190. # month sheet: half width, height
def put(im,t,x,z,name,cap,mid=0.,turn_=0.,wide=None):
 "Text with its capitals cap mm high; x and z are the left (mid 0) or middle (.5) of the baseline."
 f=F(name,400);b=f.getbbox('H');a=f.getbbox(t);k=cap*Q/(b[3]-b[1]);g=Image.new('L',(a[2]-a[0]+80,560),0);ImageDraw.Draw(g).text((40-a[0],420-b[3]),t,fill=255,font=f)
 kx=k if wide is None else wide*Q/(a[2]-a[0]);g=g.resize((max(1,int(g.width*kx)),int(g.height*k)),Image.LANCZOS);bx,bz=40*kx,420*k
 if turn_:
  q=Image.new('L',(g.width*2,g.height*4),0);q.paste(g,(g.width//2,g.height*3//2));g=q.rotate(turn_,Image.BICUBIC,center=(g.width//2//1+bx,q.height*3/8+bz));bx+=q.width/4;bz+=q.height*3/8
 w=(a[2]-a[0])*kx;im.paste(255,(int((x+PX)*Q-bx-mid*w),int((PZ-z)*Q-bz)),g)
def ring(im,x,z,a,b,seed,turns=1.09,pen=1.25):
 "Pen ring drawn by hand round a day: never closed exactly, no two alike. a, b: half width and height in mm."
 rn=np.random.default_rng(seed);t0=rn.uniform(.2,1.3);t=np.linspace(t0,t0+2*np.pi*turns,int(150*turns));g=(t-t0)/6;f1,f2=rn.uniform(0,6,2);u=(a+.07*a*np.sin(1.7*t+f1)+.055*a*g)*np.cos(t);v=(b+.08*b*np.cos(2.2*t+f2)+.08*b*g)*np.sin(t);k=np.radians(rn.uniform(-7,9))
 X=(x+u*np.cos(k)-v*np.sin(k)+PX)*Q;Y=(PZ-z-u*np.sin(k)-v*np.cos(k))*Q;w=pen*Q/2*(.92+.13*np.sin(np.linspace(.2,2.9,len(t)))+.05*np.sin(5*t));d=ImageDraw.Draw(im)
 for m_ in range(len(t)-1):
  for q in np.linspace(0,1,1+int(np.hypot(X[m_+1]-X[m_],Y[m_+1]-Y[m_])/2)):e,h=X[m_]+(X[m_+1]-X[m_])*q,Y[m_]+(Y[m_+1]-Y[m_])*q;r=w[m_];d.ellipse([e-r,h-r,e+r,h+r],fill=255)
GX,GW,HZ,TZ,RH=-150.5,43.,146.,134.4,23.76 # grid: left edge, column, top, first row, row height
@lru_cache(1)
def month():
 "Printed black, red pen, black pen."
 S=(int(2*PX*Q),int(PZ*Q));k,r,b=[Image.new('L',S,0) for _ in range(3)];d=ImageDraw.Draw(k);X=lambda x:(x+PX)*Q;Z=lambda z:(PZ-z)*Q;bt=TZ-5*RH
 put(k,'September',0,154.5,'timesbi.ttf',10.5,.5,wide=104)
 d.rounded_rectangle([X(GX),Z(HZ),X(GX+7*GW),Z(bt)],radius=4*Q,outline=255,width=int(1.0*Q))
 for i in range(1,7):d.line([X(GX+i*GW),Z(HZ),X(GX+i*GW),Z(bt)],fill=235,width=int(.55*Q))
 for i in range(5):d.line([X(GX),Z(TZ-i*RH),X(GX+7*GW),Z(TZ-i*RH)],fill=235,width=int((.8 if i<1 else .55)*Q))
 for i,t in enumerate(('Sun','Mon','Tue','Wed','Thu','Fri','Sat')):put(k,t,GX+(i+.5)*GW,138.2,'timesbd.ttf',4.,.5)
 for n_ in range(1,31):
  c=(n_+4)%7;w=(n_+4)//7;put(k,str(n_),GX+c*GW+3.,TZ-w*RH-7.6,'timesbd.ttf',5.)
 at=lambda n_,dx,dz:(GX+((n_+4)%7)*GW+dx,TZ-((n_+4)//7)*RH-dz)
 for im,n_,dx,dz,a,b_,seed,tu,pen in((b,1,8.5,8.6,10.5,7.4,5,1.07,.85),(r,5,10.,9.6,12.8,8.8,10,1.12,1.25),(b,8,9.,9.2,11.6,7.9,7,2.06,.8),(b,18,10.5,9.4,13.2,8.3,8,1.05,.9),(r,22,9.6,9.,11.4,8.6,21,1.10,1.2),(b,27,8.8,8.8,10.2,8.,33,1.13,.85)):ring(im,*at(n_,dx,dz),a,b_,seed,tu,pen)
 x,z=at(14,11,10.);a=np.linspace(.6,.6+2*np.pi*1.09,140);q=[(X(x+(14.5+1.1*np.sin(1.7*t)+.8*(t-.6)/6)*np.cos(t)),Z(z+(8.6+.7*np.cos(2.2*t)+.7*(t-.6)/6)*np.sin(t))) for t in a];ImageDraw.Draw(r).line(q,fill=255,width=int(1.25*Q),joint='curve')
 return [cv.GaussianBlur(np.asarray(i,'f')/255,(0,0),.9) for i in(k,r,b)]
def look(im,p,x,z):return cv.remap(im,np.float32(x*Q),np.float32(z*Q),cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=0)
def finish(p,c,r,m,h,s,lift=1.05,grime=(138,130,116)):
 p.ao=np.maximum(p.ao,.66);q=soil(p);q.dust=.25*q.dust;q.grime=.6*q.grime;o=dirt(p,q,c,sat(np.clip(r,.3,.97)),m,h,s,grime=grime,dust=(186,180,168));return (np.minimum(o[0]*lift,245).astype('f'),*o[1:])
def page(p,w):
 f=fibre(p);G1,G2,G3=[grain(p,i,g) for i,g in((41,95),(42,34),(43,11))];c=full(p,(226,223,214))*(1+.007*f+.010*G1+.008*G2)[...,None];r=.74+.02*f+.02*G1;m=np.zeros(p.shape,'f')
 cr=ga((p.x-p.z*.8)-118+2.5*soft(50,p.x/40,p.z/40),.7)*step(p.x,122,136)*step(-p.z,-50,-34)+.7*ga((p.x+p.z*1.1)+128+3*soft(51,p.x/40,p.z/40),.7)*step(-p.x,118,140)*step(-p.z,-44,-30) # dog-eared corners
 H=.022*f+.30*G1+.09*G2-.25*cr;s=folds(p,H)+.5*p.slope('Paper004',6,6.,2);pr=0.
 if p.key=='leaf2/f':
  k,r_,b=[look(i,p,p.x+PX,PZ-p.z) for i in month()];wr=1-.35*step(G3+.5*grain(p,44,2.),1.,2.);c=mix(c,.90*k*(.96+.04*G3),(34,33,36));c=mix(c,.86*r_*wr,(178,30,34));c=mix(c,.88*b*wr,(26,28,44));r=r-.10*k-.16*(r_+b)
 if not w:return c,r,m,.5+.01*f,s
 ed=np.minimum(170-np.abs(p.x),p.z-6);k=step(13-ed+6*G2+3*G3,0,20);c=mix(c,.26*k,(198,180,146));c=mix(c,.30*cr,(170,162,146));k=np.maximum(ga(p.x-118,42),.7*ga(p.x+100,40))*ga(p.z-12,17)*step(G2+.5*G3+.7,-.3,1.5);c=mix(c,.22*k,(142,132,116));r=r-.06*k # thumbs that lift the page
 return finish(p,c,r,m,.5+.01*f,s,1.06)
def edge(p,w):
 "Stacked sheet edges and the torn stubs of the months gone by."
 l=np.where(np.abs(p.N[...,0])>.7,p.z,p.x);a=soft(71,l/160,p.y/.22);f=soft(73,l/2.,p.y/.2);g=step(-a,1.0,2.);c=full(p,(218,213,200))*(1+.05*a+.012*f)[...,None];c=mix(c,.5*g,(136,128,112));m=np.zeros(p.shape,'f');r=.84+.02*a;s=folds(p,.05*a-.12*g+.02*f)
 if not w:return c,r,m,.5+.01*f,s
 return finish(p,c,r,m,.5+.01*f,s,1.1,(128,118,100))
def board(p,w):
 f=fibre(p);G1,G2,G3=[grain(p,i,g) for i,g in((41,95),(42,34),(43,11))];fr=p.N[...,1]<-.6;m=np.zeros(p.shape,'f')
 if not fr.any(): # grey chipboard behind and at the edges
  fl=soft(81,p.x/3.2,p.z/2.1);c=full(p,(150,142,126))*(1+.05*f+.035*fl+.03*G1)[...,None];c=mix(c,.35*step(fl+.4*f,1.7,2.4),(104,96,82));r=.86+.02*f;s=folds(p,.05*f+.05*fl+.25*G1)+.6*p.slope('Paper004',4,8.,2)
  if not w:return c,r,m,.5+.01*f,s
  k=ga(np.hypot(p.x,p.z-349),9+2*G3)*(p.N[...,1]>.6);c=mix(c,.35*k,(96,72,52));return finish(p,mix(c,.18*step(G1+.5*G2,.5,1.9),(120,108,90)),r,m,.5+.01*f,s,1.05,(92,84,70))
 c=full(p,(230,228,221))*(1+.004*f+.008*G1)[...,None];r=.46+.012*f+.02*G1;s=folds(p,.010*f+.35*G1+.06*G2)+.35*p.slope('Paper004',6,6.,2);u,v=p.x-X0,Z1-p.z;e=np.minimum(np.minimum(u,X1-p.x),np.minimum(v,p.z-Z0));k=step(e,-.07,.07);L=cv.remap(landscape(),np.float32(np.clip(u*Q,0,(X1-X0)*Q-2)),np.float32(np.clip(v*Q,0,(Z1-Z0)*Q-2)),cv.INTER_LINEAR);c=c*(1-k)[...,None]+L*k[...,None];r=r-.05*k
 cap=caption();t=cv.remap(cap,np.float32((p.x-66)*Q),np.float32((199.-p.z)*Q),cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=0);c=mix(c,.8*t,(52,52,54))
 if not w:return c,r,m,.5+.01*f,s
 c=mix(c,(.10+.05*G1)*k*step(-p.x,-60,140),(206,206,196)) # sun has paled the left side
 ed=np.minimum(176-np.abs(p.x),np.minimum(p.z,363-p.z));k=step(9-ed+5*G2+2*G3,0,16);c=mix(c,.26*k,(204,186,150));d=np.hypot(p.x-.6,p.z-349.6);k=ga(d-4.6,1.1);c=mix(c,.35*k,(150,140,124));s=s+folds(p,-.35*ga(d,4.4));c=mix(c,.4*step(-d+3.6+.5*G3,0,.8)+.25*ga(d-5,3)*step(G3,.2,1.5),(116,76,48))
 for x,z in((-168,352),(167.5,351.6)):c=mix(c,.85*step(-np.hypot(p.x-x,p.z-z),-.75,-.5),(60,54,48)) # old pin holes
 z=step(p.S('Scratches003',i=5,k=1.2),.5,.95)*step(G1+.4*G2,.3,1.6);c=mix(c,.14*z,(240,240,236));r=r+.10*z+.02*G2;return finish(p,c,r,m,.5+.01*f,s,1.04)
@lru_cache(1)
def caption():
 im=Image.new('L',(82*Q,6*Q),0);f=F('georgiai.ttf',2.9*Q);t='Late summer in the meadows';d=ImageDraw.Draw(im);d.text((82*Q-d.textlength(t,font=f),1.0*Q),t,fill=255,font=f);return cv.GaussianBlur(np.asarray(im,'f')/255,(0,0),.7)
def tin(p,w):
 a=n(p.S('Metal009','Roughness',2.,4));G=[grain(p,i,g) for i,g in((61,40),(62,9),(63,2.6),(64,1.))];c=full(p,(158,159,157))*(1+.03*a+.03*G[2])[...,None];r=.40+.04*a+.03*G[1];m=np.full(p.shape,.8,'f');H=.02*G[3]+.02*G[2]
 if p.key.startswith('strip'):d=(p.x+6)%12-6;k=ga(d,.75)*(np.abs(p.z-358.4)<3.4);H=H-.28*k;c=mix(c,.30*k,(88,88,86)) # crimps
 s=folds(p,H)+p.slope('Metal009',2.,4.,6)
 if not w:return c,r,m,.5+.01*G[3],s
 k=step(1.0*G[1]+.6*G[2]+.4*G[3]+.8*step(np.abs(p.x),150,176)+.7*ga(p.x,14),1.35,1.75);c=mix(c,.85*k,(112,70,44));r=r+.35*k;m=m*(1-.9*k);k2=sat(p.crest)*(1-k);c=mix(c,.3*k2,(204,204,200));return finish(p,c,r,m,.5+.01*G[3],s,1.0,(70,60,50))
if __name__=='__main__':run(globals())
