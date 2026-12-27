"""python -X utf8 paint.py [sheet names] [clean] [worn]. Ruled legal pad kept as sick call log: blue rules, double red margin line, green header strip with pale print, pen entries, cut block edge, chipboard back, steel wire staples."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
ga=lambda d,s:np.exp(-(np.asarray(d,'f')/s)**2)
Q=12
@lru_cache(4)
def text(rows,w,h):
 "Rows of (text, font, size mm, x mm, y mm, stroke mm) on a field w by h mm."
 im=Image.new('L',(int(w*Q),int(h*Q)),0);d=ImageDraw.Draw(im)
 for t,f,s,x,y,k in rows:d.text((x*Q,y*Q),t,font=font(f,int(s*Q)),fill=255,anchor='ls',stroke_width=int(k*Q))
 return np.asarray(im).astype('f')/255
def lay(p,T,u,v):return cv.remap(cv.GaussianBlur(T,(0,0),max(.3,.30*Q/max(p.s,1e-3))),np.float32(u*Q),np.float32(v*Q),cv.INTER_LINEAR,borderValue=0)
TOP=164.;R1,DR=134.,8.64;LX=-125+32. # first rule 30 mm below the strip, legal ruling 0.34 in, margin 1 1/4 in
CX=(-120.,-90,-42,3,52,81) # columns of the log
HEAD=('Date','Name','Dispos.','Complaint','Prior.','Appt.')
LOG=(('3/12','MORRIS','given lozenges','sore throat','III','3/14'),('3/12','REYES','dressed','cut hand','II','3/12'),('3/13','DUNN','to pharmacy','refill','III','3/15'),('3/13','COLE','rest 2 days','back pain','III','3/16'),('3/14','HALE','to E.R.','burn, kitchen','I','3/14'),('3/15','PRICE','listed','dental','III','3/19'))
def rows():
 g=np.random.default_rng(4);y=lambda i:TOP-(R1-i*DR)-1.3;o=[('SICK CALL LOG','segoeprb.ttf',8.6,7,y(0),.05),('Facility: STILWATER','segoepr.ttf',6.6,92,y(0),.05),('Year: 2007','segoepr.ttf',6.6,185,y(0),.05)]
 for x,t in zip(CX,HEAD):o.append((t,'segoeprb.ttf',5.4,x+125,y(1)-.4,0.))
 for i,e in enumerate(LOG):
  l=3+i*2+(i>2)
  for x,t in zip(CX,e):o.append((t,'segoepr.ttf',5.9 if len(t)<11 else 5.1,x+125+g.uniform(-.6,1.6),y(l)+g.uniform(-.5,.4),.04))
 return tuple(o)
def fibres(p):
 g=np.random.default_rng(p.seed+3).standard_normal(p.shape,dtype='f');return n(cv.GaussianBlur(g,(0,0),sigmaX=max(.4,.5*p.s),sigmaY=max(.35,.16*p.s)))
def sheetpaper(p,w,first,back=False):
 G1,G2,G3=patches(p,3,70),patches(p,5,22),patches(p,7,5);p.ao=np.maximum(p.ao,.99 if first and not back else .74);x,y=p.x,p.y;b=n(p.S('Paper001','Roughness',9,1));fi=fibres(p)
 c=np.broadcast_to(np.array([216,214,203],'f'),(*p.shape,3))*(1+.008*fi+.010*G1+.006*b)[...,None];r=.76+.05*b+.04*G2+.04*G1;s=p.slope('Paper001',4,10.2,1);hm=.12*patches(p,21,40)+.03*patches(p,23,12);m=np.zeros(p.shape,'f')
 sh=step(p.key.startswith('page')*0+1,0,1);thru=.35 if back else 1.
 k_=(R1-y)/DR;i=np.round(k_);d=np.abs(k_-i)*DR;ln=ga(d,max(.22,.42/max(p.s,1e-3)))*(i>-.5)*sat(.82+.18*fi);c=mix(c,.78*thru*ln,(94,124,184))
 for q in(0,1.8):c=mix(c,.85*thru*ga(x-LX-q,max(.22,.42/max(p.s,1e-3))),(196,70,84))
 pf=ga(y-161.,.3)*step(np.sin(x*2*np.pi/2.),-.1,.3);c=mix(c,.45*pf,(120,116,106));hm=hm-.05*pf # perforation below the strip
 if first and not back:
  T=text(rows(),252,180);u,v=x+125,TOP-y;t=lay(p,T,u+.25*G2,v+.35*G2);ink=sat(1.06-.30*step(G3,.8,1.8));c=mix(c,.96*t*ink,(12,18,62));hm=hm-.06*t
  yy=R1-DR-2.9;pl=ga(y-yy+.006*x,.22)*step(np.abs(x),121,120);c=mix(c,.8*pl,(22,28,72)) # drawn with a ruler
  for cx in CX[1:]:pl=ga(x-cx+2.2-.004*y,.20)*step(y,-20,-17)*step(y,R1-1.5,R1-3.);c=mix(c,.7*pl,(22,28,72))
 if first and not back:c=mix(c,step(y,164.,164.3),(30,68,40)) # far levels wear the strip as a picture
 if w:
  so=soil(p);e=np.minimum(125-np.abs(x),np.where(y<0,187.5+y,99));c=mix(c,.30*ga(e,9)*sat(.6+.4*G2),(196,184,146));c=mix(c,.24*ga(e,2.)*sat(.5+.5*G3),(150,142,122))
  hand=ga(np.hypot((x-96)*1.1,y+150)-6*G2,34);c=mix(c,.20*hand*sat(.6+.4*G3),(132,126,112));r=r-.05*hand
  c=mix(c,sat(.07*so.film+.05*G1),(168,160,138))
  if first and not back:
   R=np.hypot(x-62,y+88)+.5*G3;an=np.arctan2(y+88,x-62);k=ga(R-37,.9)*(.3+.7*step(np.sin(an*.5+2.)+.25*G2,.1,.7))+.25*step(37-R,0,3)*step(R,30,37)*sat(.2+.3*G2);c=mix(c,.42*k,(150,112,72));hm=hm+.05*k*G3
   for A_,B_,C_,W in((.75,-1.,-196,1.6),(.2,-1.,-40,1.3)): # corner bent back once, soft crease
    q=np.hypot(A_,B_);d=(A_*x+B_*y+C_)/q+.35*G3+.8*G2;ru=sat(.45+.55*patches(p,int(abs(C_))+31,60));hm=hm+.5*ga(d,W)*ru;c=mix(c,.16*ga(d,.6)*ru,(160,154,140))
  sk=step(patches(p,91,2.2)+.4*G1,2.7,3.1);c=mix(c,.4*sk,(140,128,104))
 return c,sat(r),m,np.clip(.5+hm*p.s/6.,0,1),s
def paper(p,w):return sheetpaper(p,w,p.key.split('/')[0].startswith('page'),'_back' in p.key)
def paper2(p,w):return sheetpaper(p,w,False,'_back' in p.key)
def stub(p,w):
 c,r,m,h,s=sheetpaper(p,w,False);G3=patches(p,9,1.6);e=ga(np.random.default_rng(3).standard_normal(1)[0]*0+p.y-161.5+.5*G3,2.2);return mix(c,.30*sat(.5+.4*G3),(236,234,226)),r,m,h,s
def lay_z(p):return np.where(np.abs(p.N[...,2])<.7,p.z if hasattr(p,'z') else p.P[...,2],0)
def edges(p,w):
 "Cut edge of forty sheets: fine lines, some sheets a little darker."
 z=lay_z(p);G1,G2,G3=patches(p,3,60),patches(p,5,14),patches(p,7,4);al=np.where(np.abs(p.N[...,0])>.6,p.y,p.x);f=z/.27+.35*G1;i=np.floor(f);j=(np.sin(i*91.7)*43758.5)%1.;ln=ga((f-i-.5),.30)*sat(p.s/2.2)
 p.ao=np.maximum(p.ao,.62);c=np.broadcast_to(np.array([206,203,190],'f'),(*p.shape,3))*(1+.05*(j-.5)*sat(p.s/1.5)-.10*ln)[...,None];gap=step(j,.90,.97)*sat(p.s/2.);c=mix(c,.38*gap,(120,114,100));hm=.10*(j-.5)+.03*ln
 if w:c=mix(c,.26*sat(.5+.5*G2),(170,158,130));th=ga(np.hypot(al-70,0)-6*G2,34)*(np.abs(p.N[...,1])>.6);c=mix(c,.34*th,(128,118,98));c=mix(c,.35*step(patches(p,17,3)+.5*G2,2.3,2.9),(120,104,78))
 c=mix(c,.40*ga(z-1.7,.9),(128,118,100));c=mix(c,step(p.N[...,1],.6,.8),(30,68,40));r=.80+.05*G3+.04*G2;return c,sat(r),np.zeros(p.shape,'f'),np.clip(.5+hm*p.s/6.,0,1),p.slope('Paper001',4,10.2,1)
def binding(p,w):
 "Green embossed strip paper, pale print, rubbed along the fold."
 G1,G2,G3=patches(p,3,60),patches(p,5,14),patches(p,7,3.2);x,y,z=p.x,p.y,p.P[...,2];b=n(p.S('Paper004','Roughness',11,1));mo=n(patches(p,31,1.3)+.8*patches(p,33,.7)+.25*patches(p,35,5));p.ao=np.maximum(p.ao,.7)
 c=np.broadcast_to(np.array([28,66,38],'f'),(*p.shape,3))*(1+.055*mo+.05*G1+.03*b)[...,None];r=.56+.045*b+.045*mo+.04*G2+.03*G1;hm=.014*mo;m=np.zeros(p.shape,'f');up=(p.N[...,2]>.5)
 T=text((('ULTOR','arialbd.ttf',7.6,2,8.4,.12),('MEDICAL FORMS','arialbd.ttf',5.6,35,8.1,.0)),90,12);t=lay(p,T,x+33,180.2-y)*up;c=mix(c,.90*t*sat(1.05-.5*step(G3+.4*mo,.9,2.)),(196,210,190))
 if w:
  so=soil(p);fold=ga(np.minimum(np.hypot(y-187.2,z-12.2),np.hypot(y-187.9,z-.9)*2),1.1);c=mix(c,.60*fold*sat(.45+.6*G2+.25*G3),(168,176,150));cor=np.hypot(125-np.abs(x),np.minimum(np.abs(y-187),30));c=mix(c,.75*step(cor+1.6*G3,7,3),(176,172,146));lo=ga(y-164.6,.55)*(np.abs(p.N[...,2])>.4);c=mix(c,.45*lo*sat(.6+.4*G2),(150,164,136))
  v=x*.5+y*1.1;sc_=ga(np.abs(np.sin(v*.21+2*G1))*6,.10)*step(patches(p,41,9),.7,1.2);c=mix(c,.45*sc_,(150,168,140));wear=step(patches(p,51,5.)+.9*mo,2.3,3.1)*step(x,20,60);c=mix(c,.0*wear,(96,124,96));c=mix(c,sat(.18*so.film+.10*G1),(60,62,48));r=r+.10*fold
 for sx in(-60,60):d=np.hypot(np.maximum(np.abs(x-sx)-6.,0),y-175.4);c=mix(c,.38*ga(d-.9,.9),(20,40,24));c=mix(c,.30*ga(d-1.6,1.3)*step(G3,-.6,.8)*w,(110,72,40))
 return c,sat(r),m,np.clip(.5+hm*p.s/6.,0,1),p.slope('Paper004',4,11.,1)
def board(p,w):
 "Grey-brown chipboard of pressed waste paper."
 G1,G2,G3=patches(p,3,70),patches(p,5,20),patches(p,7,4);b=n(p.S('Paper004','Roughness',9,1));fi=fibres(p);x,y=p.x,p.y;un=p.N[...,2]<-.5;p.ao=np.maximum(p.ao,.7)
 c=np.broadcast_to(np.array([132,102,72],'f'),(*p.shape,3))*(1+.05*fi+.03*b+.03*G1)[...,None];c=mix(c,.45*step(fi+.4*G3,2.1,2.7),(182,160,126));c=mix(c,.40*step(-fi-.4*G3,2.2,2.8),(70,54,42));r=.80+.05*b+.04*G2+.03*fi;hm=.02*fi+.10*patches(p,21,34)
 if w:
  e=np.minimum(125-np.abs(x),187.5-np.abs(y));c=mix(c,.42*ga(e,1.6)*sat(.55+.45*G3),(186,164,132));cor=np.hypot(125-np.abs(x),187.5-np.abs(y));c=mix(c,.45*step(cor+2*G3,11,4),(178,156,124))
  R=np.hypot(x+38,y+70)+.5*G3;an=np.arctan2(y+70,x+38);k=ga(R-42,1.1)*(.3+.7*step(np.sin(an*.5+.6)+.25*G2,.1,.7))+.3*step(42-R,0,3)*step(R,34,42);c=mix(c,.50*k*un,(70,48,32))
  sc_=step(np.sin((x*.8-y*.35)*.6+2.*G1)*.5+.6*patches(p,61,10),1.25,1.5)*0;c=mix(c,sat(.14*G2+.10),(100,80,60));q=np.abs(x*.35+y-20+.6*G2);c=mix(c,.5*ga(q,.35)*step(x,-60,-50)*step(-x,-50,-40)*un,(190,168,134))
  c=mix(c,.35*step(patches(p,71,3)+.4*G1,2.4,2.9),(74,58,44))
 return c,sat(r),np.zeros(p.shape,'f'),np.clip(.5+hm*p.s/6.,0,1),p.slope('Paper004',4,11.,1)
def wire(p,w):
 G2,G3=patches(p,5,3),patches(p,7,.8);c=np.broadcast_to(np.array([176,174,168],'f'),(*p.shape,3))*(1+.03*G3)[...,None];r=.34+.05*G2+.05*G3;m=np.ones(p.shape,'f')
 if w:k=step(np.abs(np.abs(p.x)-60)+.5*G3,5.6,6.6)*.8+.25*step(G3,1.2,2.);c=mix(c,.6*k,(118,74,44));r=r+.30*k;m=m-.7*k
 return c,sat(r),sat(m),np.full(p.shape,.5,'f'),p.slope('Paper001',11,1.,1)
if __name__=='__main__':run(globals())
