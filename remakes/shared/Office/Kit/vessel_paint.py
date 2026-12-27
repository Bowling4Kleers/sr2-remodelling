"""Finishes for laboratory glass, sheet steel vessels and blown bottles. Read by a model's paint.py after the shared painter; vessel.py makes the shapes."""
import re
from pathlib import Path
from math import pi
_s=(Path.cwd().parents[1]/'Bed/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'bed_paint','exec'))
_m=re.search(r'PROF=(\[.*?\)\])\n',(Path.cwd()/'shape.py').read_text(encoding='utf8'));PROF=np.array([q[:2] for q in eval(_m[1])],float) if _m else None
def patches(p,seed,mm):
 "Soft random patches of about mm size with finer ones on top: broken edges instead of smears. Laid out by real position."
 o=np.zeros(p.shape,'f');w=0.
 for i,(k,f) in enumerate(((1.,1.),(.42,.45),(.17,.27),(.07,.16))):
  if i and mm*k*p.s<=2.5:break
  g=cv.GaussianBlur(np.random.default_rng(seed+700*i).standard_normal((512,512),dtype='f'),(0,0),1.1);g/=g.std();w+=f*f
  for ax,(a,b) in enumerate(((p.y,p.z),(p.x,p.z),(p.x,p.y))):o+=f*np.abs(p.N[...,ax])*cv.remap(g,np.float32((a/(mm*k)*2+256)%510),np.float32((b/(mm*k)*2+256)%510),cv.INTER_LINEAR)
 return o/w**.5
def inside(z,step_=.05):
 "Radius of the inner wall at height z, off the outline in shape.py."
 top=int(PROF[:,1].argmax());q=PROF[top:][::-1];q=q[np.argsort(q[:,1],kind='stable')];return np.interp(z,q[:,1],q[:,0])
def marks_at(ml):
 "Heights at which the vessel holds so many millilitres."
 z=np.arange(PROF[-1,1],PROF[:,1].max(),.05);v=np.cumsum(pi*inside(z)**2*.05)/1000;return [float(np.interp(a,v,z)) for a in ml]
def polar(p):return np.degrees(np.arctan2(p.y,p.x)),np.hypot(p.x,p.y)
def around(p,front):
 "Millimetres to the right of the front, as one sees it standing before it."
 a,R=polar(p);return np.radians((a-front+180)%360-180)*R
def outside(p):
 a,R=polar(p);k=(p.N[...,0]*p.x+p.N[...,1]*p.y)/np.maximum(R,1e-3);return np.zeros(p.shape,bool) if p.key.endswith('/floor') else np.broadcast_to((p.key.endswith('/under')|(k>0.02)|((p.N[...,2]<0)&(p.z<PROF[-1,1]))),p.shape) # the round of the foot faces down, and lies below the floor
class Print:
 "White or colored print drawn in millimetres: x to the right of the front, z up."
 def __init__(s,W,z0,z1,k=16):s.W,s.z0,s.z1,s.k=W,z0,z1,k;s.im=Image.new('L',(int(W*k),int((z1-z0)*k)),0);s.d=ImageDraw.Draw(s.im)
 def q(s,x,z):return ((x+s.W/2)*s.k,(s.z1-z)*s.k)
 def line(s,x0,z0,x1,z1,w=.45):s.d.line([s.q(x0,z0),s.q(x1,z1)],fill=255,width=max(1,int(w*s.k)))
 def box(s,x,z,w,h,r):a,b=s.q(x-w/2,z+h/2),s.q(x+w/2,z-h/2);s.d.rounded_rectangle([*a,*b],r*s.k,fill=255)
 def text(s,x,z,t,h,f='arial.ttf',anchor='mm',turn=0):
  F=font(f,int(h*s.k/.72))
  if not turn:s.d.text(s.q(x,z),t,font=F,fill=255,anchor=anchor);return
  b=F.getbbox(t);i=Image.new('L',(b[2]+8,b[3]+8),0);ImageDraw.Draw(i).text((4,4),t,font=F,fill=255);i=i.rotate(turn,expand=True);X,Y=s.q(x,z);s.im.paste(255,(int(X-i.width/2),int(Y-i.height/2)),i)
 def on(s,p,front):
  x=around(p,front);k=(np.abs(x)<s.W/2-.1)&(p.z>s.z0+.1)&(p.z<s.z1-.1)&outside(p);return np.where(k,stamp(p,s.im,s.W,s.z1-s.z0,np.clip(x+s.W/2,0,s.W),np.clip(p.z-s.z0,0,s.z1-s.z0))/255.,0).astype('f')
def drops(p,seed,n_,R,z,size=(1.5,4.)):
 "Dried drops: a pale ring with a thin middle, the lower edge heavier."
 g=np.random.default_rng(seed);k=np.zeros(p.shape,'f');a=np.radians(polar(p)[0])
 for _ in range(n_):
  t,h,s=g.uniform(-pi,pi),g.uniform(*z),g.uniform(*size)*.5;u=((a-t+pi)%(2*pi)-pi)*R;v=(p.z-h)*(.8 if g.random()<.6 else .5);d=np.hypot(u,v)/s+.10*patches(p,seed+3,3.);k=np.maximum(k,np.exp(-((d-1)/.17)**2)*(.75-.35*sat(v/s))+.22*(d<1))
 return k
def glassy(p,w,pr=None,level=None,liquid=(74,43,25),film=None,lime=(),rim=None,fill_seed=5,tone=(98,110,104)):
 """Clear glass: a seventh as solid as a wall, thicker looking at rim, foot and floor. What stands inside is painted on the inner face.
 Returns color, roughness, metal, height, slope and how solid each point is."""
 p.ao=np.maximum(p.ao,.9) # light goes through glass, so its corners do not darken as those of a solid thing
 z=p.z;out=outside(p);a_,R=polar(p);top=PROF[:,1].max();c=full(p,tone);r=np.full(p.shape,.05,'f');m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f');s=.25*p.slope('Plastic010',1.2,3.,64)
 a=np.full(p.shape,.042,'f')+.33*step(z,top-5.5,top-1.5)+.10*step(z,16,4)*(R>.55*PROF[:,0].max())+.05*(p.key.endswith('floor'));c=mix(c,.5*step(z,top-5,top-1),(112,140,128))
 wave=p.S('SurfaceImperfections008',k=.8,i=31);a=a+.015*n(wave)
 if w:
  q=soil(p);cl=patches(p,41,16);hand=sat(p.S('Fingerprints002',k=9,i=33)*1.4-.15)*step(cl,.1,.9)*out;haze=sat(.35+.35*cl)*(.6+.4*q.film);dr=drops(p,51,16,R.mean(),(.25*top,.92*top))*(~out)+.6*drops(p,57,7,R.mean(),(.1*top,.8*top))*out
  a=a+.03*haze*step(cl,-.1,1.3)+.15*hand+.42*dr+.12*q.scr*step(cl,.4,1.2);c=mix(c,sat(.5*haze+.6*dr),(164,162,152));r=r+.16*haze+.22*hand+.3*dr
  for z0,ww,k in lime:e=ga(z-z0-.9*patches(p,61,9),ww)*(~out)*sat(.45+.5*patches(p,63,6));a=a+.6*k*e;c=mix(c,.8*e,(190,184,166));r=r+.4*e
  low=step(z,3.2,.4)*out;a=a+.25*low*sat(.6+.3*cl);c=mix(c,.7*low,(150,144,130));r=r+.35*low
 if level is not None:
  li=np.array(liquid,'f');e=.0 if not w else .35*patches(p,71,7);k=step(z,level+.35+e*.4,level-.35+e*.4)*(~out);thin=step(z,PROF[-1,1]+5,PROF[-1,1])*.25;v=li*(1+.05*n(p.S('SurfaceImperfections008',k=2,i=72)))[...,None]
  up=ga(z-level-1.1,.8)*(~out);col=mix(v,.8*ga(z-level,1.6),li*1.6+8);c=c*(1-k[...,None])+col*k[...,None];a=a*(1-k)+(.95-thin*.2)*k;a=np.maximum(a,.55*up);c=mix(c,.6*up*(1-k),li*1.3+10);r=r*(1-k)+.10*k
  if w and film: # brown film left on the wall where it was swirled, broken edge, runs down
   f0,zt,wd=film;t=np.abs((a_-f0+180)%360-180)/wd;edge=level+(zt-level)*np.sqrt(np.clip(1-t*t,0,1))+2.6*patches(p,81,9);fm=step(z,edge+1.2,edge-.6)*(z>level-.5)*(~out)*(t<1.02);rr=sat(.40+.13*patches(p,83,5)+.22*np.exp(-np.maximum(edge-z,0)/7.)+.18*np.exp(-np.maximum(z-level,0)/9.));e2=np.exp(-((z-edge+.6)/1.1)**2)*(~out)*(t<1)*(z>level);a=np.maximum(a,fm*rr);c=mix(c,fm,li*(1.42,1.36,1.25));a=a+.35*e2;c=mix(c,.8*e2,li*1.02);r=r+.15*fm
 if level is not None: # the wall in front of the liquid shows the liquid, not a pale veil
  k=step(z,level+1.5,level-.5)*out;c=mix(c,.72*k,np.array(liquid,'f')*1.5+10);a=a*(1-.45*k)
 if pr is not None:
  k=pr
  if w:k=k*step(patches(p,91,3.2)+.5*patches(p,92,14)+2.5,.0,.35)*(1-.75*sat(q.scr*step(patches(p,94,20),.2,1.)))
  c=c*(1-k[...,None])+full(p,(222,221,211) if not w else (205,203,190))*k[...,None];a=a*(1-k)+.95*k;r=r*(1-k)+.5*k;h=h+.04*k
 if rim is not None: # chip: bright broken glass
  g,zr,sz=rim;x=around(p,g);k=step(np.hypot(x/sz[0],(z-zr)/sz[1])+.18*patches(p,97,1.5),1.,.8)*(R>0)*w;a=np.maximum(a,.62*k);c=mix(c,.8*k,(226,234,230));r=r+.3*k;h=h-.12*k
 return c,sat(r),m,h,s,sat(a)
def fluid(p,w,base,R,seed=5,bubbles=14,grains=0):
 "Level surface of a dark liquid: amber where it climbs at the wall, a ring of bubbles, some dust floating."
 d=np.hypot(p.x,p.y);li=np.array(base,'f');c=li*1.3*(1+.05*n(p.S('SurfaceImperfections008',k=1.4,i=seed)))[...,None];e=step(d,R-6.5,R-.8);c=mix(c,.75*e,li*1.9+14);r=np.full(p.shape,.06,'f');a=.96-.16*e;h=np.full(p.shape,.5,'f')
 g=np.random.default_rng(seed)
 for i in range(bubbles*(w>0)):
  t=g.normal(.9,.5);q=R-g.uniform(1.6,3.6) if i%4 else g.uniform(.2,.9)*R;s_=g.uniform(.5,1.5);k=np.hypot(p.x-q*np.cos(t),p.y-q*np.sin(t))/s_;b=np.exp(-((k-1)/.22)**2);c=mix(c,.6*b,li*2.6+30);h=h+.05*b;r=r+.1*b
 if w:sp=step(patches(p,seed+9,2.2),2.1,2.5);c=mix(c,.7*sp,(150,138,118));r=r+.5*sp;f=sat(.5*patches(p,seed+4,26)-.2);r=r+.12*f;c=mix(c,.12*f,(120,104,86))
 for i in range(grains*(w>0)):
  t,q=g.uniform(-pi,pi),R*.9*g.random()**.5;k=np.hypot(p.x-q*np.cos(t),p.y-q*np.sin(t));c=mix(c,.8*(k<g.uniform(.4,.9)),(30,20,13))
 return c,sat(r),np.zeros(p.shape,'f'),h,p.slope('Plastic010',2,.6,64),sat(a)
def hdpe(p,w,front,level=None,seed=5,base=(214,211,201),dent=None):
 "Blown white polyethylene: orange-peel skin, mould line on both narrow sides, contents seen faintly through the wall."
 p.ao=np.where(p.z<10,np.maximum(p.ao,.78),p.ao) # the foot stands on a table only while it is baked
 c,r,m,h,s=plastic(p,w,base,.46,relief=10.,soilk=.45);x=around(p,front);a_,R=polar(p);side=np.abs((a_-front)%180-90)*pi/180*R;k=np.exp(-(side/.22)**2)*(p.N[...,2]>-.6)*(~p.key.endswith('/under'));h=h+.10*k;c=c*(1+.03*k)[...,None]
 if level:lo=step(p.z,level+.7,level-.7)*(p.z>3);c=c*(1-lo[...,None]*np.array([.10,.105,.13],'f'));c=c*(1-.06*np.exp(-((p.z-level)/.9)**2))[...,None]
 if w:
  g=patches(p,seed+20,9);f=sat(.35+.4*g);c=mix(c,.10*f,(150,138,112));low=step(p.z,5,.3)*sat(.6+.4*g);c=mix(c,.35*low,(130,123,110));r=r+.18*low;sc_=sat(soil(p).scr*step(g,-.2,.9));c=mix(c,.30*sc_,(168,161,146));h=h-.03*sc_
  sm=step(patches(p,seed+30,5)+.35*patches(p,seed+31,22),1.55,1.95);c=mix(c,.45*sm,(128,112,86));r=r+.1*sm;r=r+.070*patches(p,seed+33,28)+.045*patches(p,seed+34,4) # hands polish some spots and leave film on others
 return c,sat(r),m,h,s
def bare(p,mid,half,z0,z1):
 "The bottle right under a label keeps its plain color, so nothing dark peeps out where a far version of the label lies a little differently."
 a=np.abs((polar(p)[0]-mid+180)%360-180);k=(a<half+3)&(p.z>z0-1.5)&(p.z<z1+1.5)&outside(p);p.ao=np.where(k,np.maximum(p.ao,.96),p.ao);p.crease=np.where(k,0,p.crease)
def under_marks(p,c,h,number,oz=None,R=22.):
 "Recycling arrows round a 2, HDPE and the mould number, raised, and the pinched line of the blow mould."
 if not p.key.endswith('/under'):return c,h
 k=40;S_=2*R;im=Image.new('L',(int(S_*k),)*2,0);d=ImageDraw.Draw(im);o=S_*k/2;t=[(o+4.6*k*np.cos(a),o+1.6*k-4.6*k*np.sin(a)) for a in np.radians([90,210,330])]
 for i in range(3):
  a,b=np.array(t[i]),np.array(t[(i+1)%3]);v=b-a;e=a+v*.80;f=a+v*.16;u=v/np.hypot(*v);z=np.array([-u[1],u[0]]);d.line([*f,*e],fill=255,width=int(.62*k));d.polygon([tuple(e+z*.85*k),tuple(a+v*.99),tuple(e-z*.85*k)],fill=255)
 d.text((o,o+2.1*k),'2',font=font('arialbd.ttf',int(3.4*k)),fill=255,anchor='mm');d.text((o,o+6.*k),'HDPE',font=font('arialbd.ttf',int(2.2*k)),fill=255,anchor='mm');d.text((o+9.4*k,o),str(number),font=font('arialbd.ttf',int(3.*k)),fill=255,anchor='mm')
 if oz:d.text((o-11*k,o),oz,font=font('arialbd.ttf',int(2.6*k)),fill=255,anchor='mm')
 a=cv.GaussianBlur(np.asarray(im)[:,::-1].astype('f'),(0,0),3);T=cv.remap(a,np.float32((p.x+R)*k),np.float32((R-p.y)*k),cv.INTER_LINEAR,borderValue=0)/255;pin=np.exp(-((p.y+R*.42)/.3)**2)*(np.abs(p.x)<R*.62);return c*(1-.16*T-.10*pin)[...,None],h+.16*T+.08*pin
def capwhite(p,w,r0,z1,words=None,pen=None,seed=9,dirt_=(96,104,70)):
 "White polypropylene cap: clean crown, grime between the ribs, gate mark in the middle."
 c,r,m,h,s=plastic(p,w,(219,216,207),.38,relief=4.);d=np.hypot(p.x,p.y);top=p.N[...,2]>.7;gate=np.exp(-((d-.75)/.2)**2)*top;ring_=np.exp(-((d-r0*.80)/.22)**2)*top*(words is None);h=h+.07*gate+.07*ring_;c=c*(1-.05*gate-.03*ring_)[...,None]
 if words:
  k=30;S_=2*r0;im=Image.new('L',(int(S_*k),)*2,0);o=S_*k/2;F=font('arialbd.ttf',int(3.1*k))
  for t,mid,up in words:
   W_=[F.getlength(q)*1.12 for q in t];R_=(r0-4.3)*k;a=mid+(sum(W_)/R_/2)*(1 if up else -1)
   for q,l in zip(t,W_):
    a+=-l/2/R_ if up else l/2/R_;i=Image.new('L',(int(4.4*k),)*2,0);ImageDraw.Draw(i).text((2.2*k,2.2*k),q,font=F,fill=255,anchor='mm');i=i.rotate(np.degrees(a)+(-90 if up else 90),resample=Image.BICUBIC);x,y=o+R_*np.cos(a),o-R_*np.sin(a);im.paste(255,(int(x-2.2*k),int(y-2.2*k)),i);a+=-l/2/R_ if up else l/2/R_
  T=cv.remap(cv.GaussianBlur(np.asarray(im).astype('f'),(0,0),2.5),np.float32((p.x+r0)*k),np.float32((r0-p.y)*k),cv.INTER_LINEAR,borderValue=0)/255*top;h=h+.20*T;c=c*(1+.03*T)[...,None]
 if w:
  g=patches(p,seed,7);c=c*(1+.02*g)[...,None];k=sat(p.crease*1.2+1.5*sat(.80-p.ao))*sat(.5+.35*g)*(~top);c=mix(c,.75*k,dirt_);k=top*sat(.15+.25*g);c=mix(c,.35*k,(150,143,126));r=r+.12*k;sc_=sat(soil(p).scr*step(g,-.5,.8))*top;c=mix(c,.4*sc_,(160,153,138));h=h-.03*sc_
 if pen:
  t,turn_,hh=pen;k=30;S_=2*r0;im=Image.new('L',(int(S_*k),)*2,0);i=Image.new('L',im.size,0);ImageDraw.Draw(i).text((S_*k/2,)*2,t,font=font('segoeprb.ttf',int(hh*k)),fill=255,anchor='mm');i=i.rotate(turn_);T=cv.remap(cv.GaussianBlur(np.asarray(i).astype('f'),(0,0),1.5),np.float32((p.x+r0)*k),np.float32((r0-p.y)*k),cv.INTER_LINEAR,borderValue=0)/255*top;T=T*(.88+.1*patches(p,3,2.)) if w else T;c=mix(c,sat(.92*T),(34,34,44));r=r-.08*T
 return c,sat(r),m,h,s
def sheetlabel(p,w,im,W,H,u,v,run=(150,140,96),runs=(),torn=(),seed=15):
 "Paper label on a bottle: printed picture, softened and stained by drips, corners scuffed and torn off."
 c=stamp(p,im,W,H,u,v);r=np.full(p.shape,.46,'f');h=np.full(p.shape,.5,'f');s=p.slope('Paper004',9,2.2,95);m=np.zeros(p.shape,'f')
 if w:
  q=soil(p);g=patches(p,seed,8);c=c*np.array([.985,.965,.90],'f')*(1+.025*g)[...,None];r=r+.045*g+.03*patches(p,seed+9,2.5)
  for x,ww,y0 in runs:
   k=np.exp(-((u-x-.5*np.sin(v/7.)-.35*patches(p,seed+5,5))/ww)**2)*step(v,y0-1,y0+2);e=np.exp(-((np.abs(u-x-.5*np.sin(v/7.)-.35*patches(p,seed+5,5))-ww*1.15)/.35)**2)*step(v,y0-1,y0+2);c=mix(c,sat(.30*k+.32*e),run);r=r+.12*k
  sc_=sat(q.scr*step(g,.0,1.1));c=mix(c,.55*sc_,(196,190,174));e=np.minimum(np.minimum(u,W-u),np.minimum(v,H-v));k=np.exp(-e/.8)*sat(.5+.35*patches(p,seed+2,3));c=mix(c,.6*k,(150,142,122));r=r+.2*k
  for x,y,R in torn:t=step(np.hypot(u-x,v-y)+.8*patches(p,seed+7,3.),R,R-.5);c=mix(c,t,(196,189,172));r=r+.3*t;h=h-.08*t
 return c,sat(r),m,h,s
