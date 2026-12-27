"""python -X utf8 paint.py [sheet names] [clean] [worn]. Measuring cylinder: clear glass with a white scale, brown plastic foot."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
FRONT=-90.
def scale():
 V=list(range(100,1001,10));Z=marks_at(V);g=Print(204,Z[0]-4,Z[-1]+44,15)
 for v,z in zip(V,Z):
  if v%100==0:g.line(-101 if v%100==0 else 0,z,24,z,.42);g.line(34,z,52,z,.42);g.text(25.5,z,str(v),4.3,anchor='lm')
  elif v%50==0:g.line(-12,z,22,z,.4)
  else:g.line(-6,z,16,z,.36)
 t=Z[-1];g.text(4,t+33,'ULTOR',6.2,'GOTHICB.TTF');g.text(4,t+24,'1000:10 mL',5.);g.text(4,t+16.5,'B    TC 20\u00b0C',3.6);g.text(4,t+10,'ASTM E1272',3.4);return g
def glass(p,w):
 g=scale();k=g.on(p,FRONT)
 if w:k=k*step(np.hypot(around(p,FRONT)/26,(p.z-marks_at((555,))[0])/15)+.35*patches(p,3,6),.75,1.15) # rubbed off by the hand that holds it
 return glassy(p,w,k,None,lime=((marks_at((210,))[0],1.2,.45),(marks_at((640,))[0],.8,.25)),rim=(100,464.6,(2.8,1.5)))
def amber(p,w):c,r,m,h,s,a=fluid(p,w,(118,66,26),31.7,seed=31,bubbles=0,grains=0);k=step(patches(p,7,5),1.1,1.3)*w;return mix(c,.6*k,(66,36,16)),sat(r+.12*k),m,h,s,a
def brown(p,w):
 c,r,m,h,s=plastic(p,w,(66,47,37),.46,relief=20.);a_,R=polar(p);z=p.z;r=r+(.035*patches(p,61,14) if w else 0);seam=np.exp(-((np.abs((a_+180)%180-0)*pi/180*R)/.25)**2)*(z>24)*(np.abs(p.N[...,2])<.5);h=h+.10*seam
 if w:
  q=soil(p);g=patches(p,21,9);w1=sat(np.exp(-((((a_-30+180)%360-180))/9.)**2)*step(R,54,62)*(.7+.5*g));c=mix(c,.55*w1,(134,112,94));r=r+.12*w1;e=sat(p.crest*(.7+.5*g));c=mix(c,.45*e,(126,106,90));gl=step(z,97.5,99.6)*(R<36.5);c=mix(c,.6*gl,(176,166,144));k=sat(p.N[...,2])*sat(.3+.3*g);c=mix(c,.35*k,(128,117,100));sc_=sat(q.scr*step(g,-.1,.8));c=mix(c,.35*sc_,(124,104,88));sp=step(patches(p,23,4),1.6,1.9)*(z<60);c=mix(c,.6*sp,(38,26,20));r=r-.12*sp
 x=around(p,-118.);k=(np.abs(x)<21+.4*patches(p,41,1.)*w)&(np.abs(z-61)<6)&(np.abs(p.N[...,2])<.5)&(R>37)
 if k.any():
  g=Print(42,55,67,26);g.text(0,61,'WARD 2',5.6,'segoeprb.ttf');t=stamp(p,g.im,42,12,np.clip(x+21,0,42),np.clip(z-55,0,12))/255.;b=full(p,(207,194,158));f=patches(p,43,5)
  if w:b=mix(b,sat(.25+.25*f),(150,130,92));e=np.minimum(21-np.abs(x),6-np.abs(z-61));b=mix(b,.6*np.exp(-np.maximum(e,0)/.8),(128,106,74))
  b=mix(b,.9*t,(30,29,33));k_=k.astype('f');c=c*(1-k_[...,None])+b*k_[...,None];r=r*(1-k_)+.72*k_;h=h+.05*k_
 return c,sat(r),m,h,s
if __name__=='__main__':run(globals())
