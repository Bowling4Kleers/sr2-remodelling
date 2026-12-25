"""Framed certificate: dark red brown mahogany under satin lacquer, cream certificate printed anew after the old picture (black script, gold seal, gold rules) behind slightly dusty glass, brown paper back. No glow, no hand writing: the name is printed on every copy. See guide/paint.md."""
from painter import *
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,a,b):
 "Soft random field, a and b already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((a*2+256)%510),np.float32((b*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.7));return np.stack([-gx,gy],-1)*p.s
def wood(p,w,way,sd=0,tone=(127,78,52),wear=1.,extra=None,lack=1.):
 "way: axis the grain runs along. extra(p) gives (dark lines 0..1, relief in mm, more rubbing)."
 X,Y,Z=[np.abs(p.N[...,i]) for i in range(3)];q=[p.x,p.y,p.z];l=q[way];o=[i for i in range(3) if i!=way];b=np.where(np.abs(p.N[...,o[0]])>np.abs(p.N[...,o[1]]),q[o[1]],q[o[0]]);end=step(np.abs(p.N[...,way]),.7,.9)
 l=np.where(end>.5,q[o[0]],l);b=np.where(end>.5,q[o[1]],b);k=1-.92*end # end grain shows no long lines
 b=b+16*soft(11+sd,l/700,b/240)+4*soft(12+sd,l/190,b/70)
 f1=soft(13+sd,l/(1100*k+20),b/26);f2=soft(14+sd,l/(520*k+10),b/8.5);f3=soft(15+sd,l/(190*k+5),b/3.2);cl=soft(16+sd,l/430,b/130);fl=soft(17+sd,l/60,b/170)
 pore=step(soft(18+sd,l/(24*k+2),b/1.7),1.25,2.2)
 t=sat(.52+.10*f1+.072*f2+.05*f3+.10*cl+.05*fl);T=np.array(tone,'f');c=(T*np.array([.70,.64,.60],'f'))*(1-t)[...,None]+(T*np.array([1.27,1.33,1.38],'f'))*t[...,None];c=mix(c,.34*pore,T*.45)
 a=n(p.S('SurfaceImperfections008',k=2.,i=4));r=.43+.022*a+.02*f2+.05*pore;m=np.zeros(p.shape,'f');H=.19*f3+.13*f2-.36*pore;ln,re,rub=extra(p) if extra else (0*l,0*l,0*l);h=.5-.1*ln;s=folds(p,H*lack+re)+p.slope('Plastic004',2.2,3.5,5);c=mix(c,.72*ln,(44,25,16));r=r+.1*ln
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.5);G=[grain(p,31+i,g) for i,g in enumerate((420,120,34,11,4.))]
 c=c*(1+.035*G[0]+.02*G[1])[...,None];r=r+.03*G[1]+.015*G[2]
 e=1.25*p.crest+.40*G[2]+.34*G[3]+.2*G[4]+.25*G[1]+rub;g1=step(e,.95,2.1)*wear*(.35+.65*step(p.crest+.6*sat(rub),.05,.4));c=mix(c,.42*g1,(166,114,78));r=r+.12*g1
 g2=step(e,1.85,2.0)*wear*step(p.crest+.35*sat(rub),.12,.4);c=mix(c,.75*g2,(168,126,92));r=r+.12*g2;s=s+folds(p,-.25*g2) # lacquer gone, dry pale wood
 z=step(p.S('Scratches002',k=2.,i=6),.42,.92)*step(G[1]+.5*G[2],.0,1.5)*wear;c=mix(c,.26*z,(170,120,86));r=r+.05*z
 d=step(soft(41+sd,l/19,b/6)+.5*G[3],2.5,3.0)*(1-end)*wear;c=mix(c,.22*d,(78,45,29));s=s+folds(p,-.4*d) # pressed marks
 q_=soil(p);q_.dust=.55*q_.dust;q_.grime=q_.grime*.8;return dirt(p,q_,c,sat(np.clip(r,.3,.95)),m,h,s,grime=(40,25,17),dust=(140,122,106))

OO=np.array([-393,187,11],'f');AX=np.array([761,-402,-11],'f');AX/=np.linalg.norm(AX);AY=np.array([9,-2,748],'f');AZ=np.cross(AX,AY);AZ/=np.linalg.norm(AZ);AY=np.cross(AZ,AX)
def own(p):
 "The picture's own directions: x to the right, y up, z out of the wall, from the lower left corner."
 if getattr(p,'done',0):return p
 P=np.stack([p.x,p.y,p.z],-1)-OO;N=p.N.copy();p.x,p.y,p.z=P@AX,P@AY,P@AZ;p.N=np.stack([N@AX,N@AY,N@AZ],-1).astype('f');p.done=1;return p
def frame_(p,w):
 k=int(p.key.split('/s')[1][0]);own(p);t=(72,31,14);d=np.minimum(np.minimum(p.x,861-p.x),np.minimum(p.y,748-p.y))
 x=lambda p:(.75*ga(d-46.5,1.3)*(p.z>-4)+.35*step(-p.z,8,15)*(d>55),0*d,-.35+0*d)
 return wood(p,w,k%2,100*k,t,wear=.55,extra=x,lack=.6)
Q=4 # print points per mm
F=lambda n,s:ImageFont.truetype('C:/Windows/Fonts/'+n,int(s))
X0,X1,Y0,Y1=59.,802.,59.,689.
@lru_cache(1)
def sheet_():
 "Black ink, gold ink and the seal's relief. Places are measured from the old picture."
 S=(int((X1-X0)*Q),int((Y1-Y0)*Q));k,g,h=[Image.new('L',S,0) for _ in range(3)];K,G,H=[ImageDraw.Draw(i) for i in(k,g,h)];X=lambda x:(63+735*x/534-X0)*Q;Y=lambda y:(Y1-(685-622*(y-5)/436))*Q
 def script(t,a,b,y,f='FRSCRIPT.TTF',im=k,hh=1.):
  f=F(f,600);o=f.getbbox(t);W=o[2]-o[0];q=Image.new('L',(W+120,1000),0);ImageDraw.Draw(q).text((60-o[0],700),t,fill=255,font=f,anchor='ls');s=(X(b)-X(a))/W;q=q.resize((int(q.width*s),int(1000*s*hh)),Image.LANCZOS);im.paste(255,(int(X(a)-60*s),int(Y(y)-700*s*hh)),q)
 for t,a,b,y in(('American Law Mail-in Institute',77,460,76),('Certification',172,345,129),('Gitsburg Kentucky',125,400,190),('This is to certify that',175,343,227),('Kim Chang Tang',168,347,271),('Has paid in full to',172,328,306),("receive his lawyer's degree",145,357,349)):script(t,a,b,y)
 for y,m in((9,2.6),(16,.9),(430,.9),(437,2.6)):G.rectangle([0,Y(y)-m*Q/2,S[0],Y(y)+m*Q/2],fill=255)
 cx,cy,r=X(77),Y(375),80*Q;a=np.linspace(0,2*np.pi,721);rr=r*(1+.022*np.cos(48*a));pt=lambda q:[(cx+u*np.cos(v),cy+u*np.sin(v)) for u,v in zip(np.broadcast_to(q,a.shape),a)]
 G.polygon(pt(rr),fill=255);H.polygon(pt(rr),fill=70)
 for u,m,c in((.90,2.2,190),(.84,1.,190),(.60,1.,160)):H.ellipse([cx-u*r,cy-u*r,cx+u*r,cy+u*r],outline=c,width=int(m*Q))
 z=Image.new('L',S,0)
 for t,cap,dy in(('AMLD',27,8),('2006',11,42)):
  f=F('times.ttf',400);b=f.getbbox('H');f=F('times.ttf',400*cap*Q/(b[3]-b[1]));ImageDraw.Draw(z).text((cx,cy+dy*Q),t,fill=255,font=f,anchor='ms')
 h.paste(230,(0,0),z);b=lambda i,s:cv.GaussianBlur(np.asarray(i,'f')/255,(0,0),s);return b(k,.9),b(g,.9),b(h,1.6),b(z,1.)
def print_(p,w):
 own(p);u,v=np.float32((p.x-X0)*Q),np.float32((Y1-p.y)*Q);s=min(1.,p.s/Q*1.1);k,g,h,z=[cv.remap(cv.resize(i,None,fx=s,fy=s,interpolation=cv.INTER_AREA),u*s,v*s,cv.INTER_LINEAR) for i in sheet_()];f=grain(p,31,1.4)+.6*grain(p,32,4.)
 seal=step(h,.1,.2);c=full(p,(240,236,214))*(1+.008*f+.010*grain(p,41,130))[...,None];c=mix(c,.85*g*(1-seal),(150,130,58));c=mix(c,.90*k,(30,28,26))
 gd=full(p,(158,134,62))*(1+.05*grain(p,42,30)+.03*f)[...,None];gd=gd*(1-.38*step(h,.5,.8))[...,None];gd=mix(gd,.55*z,(70,54,22));c=c*(1-seal[...,None])+gd*seal[...,None]
 e=np.minimum(np.minimum(p.x-63,798-p.x),np.minimum(p.y-63,685-p.y));y=step(26-e+9*grain(p,43,40),0,34);c=mix(c,.22*y,(205,182,130))
 r=.17+.045*grain(p,44,60)+.03*grain(p,45,17)+.02*grain(p,46,5.) # glass in front: shiny, a little dust
 if w:q=step(12-e+5*grain(p,47,14),0,16);r=r+.30*q;c=mix(c,.10*q,(150,146,136));m=step(grain(p,48,70)+.5*grain(p,49,16),.8,2.);r=r+.20*m
 return c,sat(r),0*r,.5+.1*h,folds(p,.05*grain(p,50,60))
def kraft(p,w):
 own(p);f=grain(p,61,1.2)+.7*grain(p,62,3.5);W=grain(p,63,70);c=full(p,(150,112,72))*(1+.03*f+.05*W)[...,None];c=mix(c,.35*step(W+.4*grain(p,64,18),.8,2.2),(112,80,50));r=.80+.03*W;return c,sat(r),0*r,.5+.02*f,folds(p,.05*f+.8*grain(p,65,60))
globals().update({'wood':None or wood,'print':print_})
if __name__=='__main__':run({**globals(),'wood':frame_})
