"""python -X utf8 paint.py [sheet names] [clean] [worn]. Light switch for any wall: light aged plastic, wiped, with brown lines in the seams."""
from math import pi,radians
from pathlib import Path
_s=(Path.cwd().parents[1]/'AirSupply/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'air_paint','exec'))
A_=lambda q,b=1:font('arialbd.ttf' if b else 'arial.ttf',int(q))
Q=1.46
def body(p,w,col,relief=3.):
 "Moulded urea plastic: smooth and fairly shiny, with the faint waviness of the die."
 c,r,m,h,s=plastic(p,w and 0,col,.30,relief=relief);return c,r,m,h,s
def clean_soil(p):
 "Indoor plate: dirt stays in the seams, the open faces are wiped."
 q=soil(p);q.grime=sat(p.crease*.8+1.1*sat(.80-p.ao)*(.5+.6*q.film));q.dust=q.dust*.25;return q
def touch(p,q,c,r,k):
 "Fingers over the years: a soft tone, and prints that show in the shine more than in the colour."
 g=sat(p.S('Fingerprints002',k=7,i=7)*1.5);k=sat(k);c=mix(c,.26*k,(116,96,72));c=mix(c,.16*k*g,(90,73,53));return c,r+.17*k*g-.04*k
def face0(p):return (p.N[...,1]<-.9)&p.on if hasattr(p,'on') else p.N[...,1]<-.9
def urea(p,w):
 c,r,m,h,s=body(p,w,(176,165,154));x,z,out=p.x,p.z,-p.y
 if not w:return c,sat(r),m,h,s
 for sz,t in((1,.18),(-1,1.35)): # under each screw head: the head itself, for far levels that leave the screw out
  X,Z=x,z-sz*30.15*Q;R=np.hypot(X,Z);k=face0(p)*(R<3.7*Q);p.ao=np.where(k,1.,p.ao);p.crease=p.crease*(1-k);d=np.abs(X*np.cos(t)-Z*np.sin(t));c=mix(c,k*1.,(170,159,147));c=mix(c,k*(d<.62*Q)*.85,(84,68,52));c=mix(c,k*(R>3.2*Q)*.6,(104,86,64))
 q=clean_soil(p);f=cl(p,1.6,81);face=step(p.N[...,1],-.75,-.95);up=sat(p.N[...,2]);dn=sat(-p.N[...,2])
 c=c*(1-sat(.35+.3*f)[...,None]*np.array([.015,.025,.055],'f'));r=r+.05*sat(q.film)+.03*f
 c,r=touch(p,q,c,r,np.exp(-(x/27)**2-((z+4)/34)**2)*(.8+.25*f));c,r=touch(p,q,c,r,.7*np.exp(-((x-30)/15)**2-((z-4)/26)**2))
 ho=np.maximum(np.abs(x)-5.15*Q,np.abs(z)-11.95*Q);k=np.exp(-np.maximum(ho,0)/.8)*(ho>-1.5)*sat(.6+.5*q.film);c=mix(c,.85*k,(78,57,38));r=r+.2*k # brown line where cloth never gets
 for sz in(1,-1):R=np.hypot(x,z-sz*30.15*Q);k=np.exp(-np.maximum(R-3.6*Q,0)/.85)*sat(.5+.5*q.film);c=mix(c,.6*k*face,(86,68,50))
 k=arcs(p,x,z,41,16,105,170,(4,30),(.08,.25),1.1)*face;c=mix(c,.3*k,(222,217,206));h=h-.04*k;r=r+.15*k
 for x0,z0,t in((9,47.5,.5),(-7,-40.5,-.35)):d=(x-x0)*np.sin(t)-(z-z0)*np.cos(t);a=(x-x0)*np.cos(t)+(z-z0)*np.sin(t);k=ga(d-.012*a*a,.13)*step(np.abs(a),6.5,4.);c=mix(c,.55*k,(126,112,92));h=h-.12*k # screwdriver slipped here
 k=sat(p.crest*1.1)*sat(.3+.5*q.cloud);c=mix(c,.25*k,(216,211,199));r=r-.05*k
 e=(out<1.05*Q)*step(cl(p,5.,22),.35,.8);c=mix(c,.8*e,(206,206,199));r=r+.2*e # a little wall paint on the rim
 k=up*(1-face)*sat(.5+.5*q.film);c=mix(c,.30*k,(140,130,114));r=r+.25*k;k=dn*(1-face);c=mix(c,.16*k,(104,90,72));k=step(out,3.*Q,1.7*Q)*sat(.35+.45*q.film+.3*f);c=mix(c,.30*k,(118,100,76))
 return dirt(p,q,c,sat(r),sat(m),h,s,grime=(84,66,48))
def dark(p,w):
 c=full(p,(24,22,20));return c,np.full(p.shape,.9,'f'),np.zeros(p.shape,'f'),.5+.01*n(p.S('SurfaceImperfections008',k=4,i=3)),np.zeros((*p.shape,2),'f')
def lever(p,w):
 c,r,m,h,s=body(p,w,(204,199,189));x,z,out=p.x,p.z,-p.y;a=radians(28.);C0=4.8*Q;L=z*np.sin(a)+(out-C0)*np.cos(a);V=z*np.cos(a)-(out-C0)*np.sin(a) # along the lever, across it
 on=p.key.startswith('lever')
 if on: # moulded ON under the root, read while the lever stands up
  k=60;im=Image.new('L',(9*k,5*k),0);ImageDraw.Draw(im).text((4.5*k,2.5*k),'ON',font=A_(4.1*k),fill=255,anchor='mm');im=im.resize((int(5.2*k),5*k));t=stamp(p,im,5.2,5.,np.clip(x/Q+2.6,0,5.2),np.clip(z/Q+4.0,0,5))/255*(out<C0+2.1*Q)*(np.abs(p.N[...,0])<.5)*(p.N[...,1]<-.7);h=h+.55*t;c=c*(1+.05*t)[...,None]
 if w:
  q=clean_soil(p);c=c*(1-sat(.4+.3*cl(p,1.8,81))[...,None]*np.array([.02,.04,.09],'f'))
  if on:
   k=step(L/Q,6.,12.)*sat(.7+.3*q.cloud);c=mix(c,.13*k,(140,116,84));r=r-.09*k # polished by thumbs
   c=mix(c,.5*step(L/Q,2.6,-.4)*sat(.55+.5*q.film),(92,69,46));k=ga(z-1.5*Q,.55)*(out<C0+3*Q)*sat(.5+.6*q.film);c=mix(c,.45*k,(104,76,48));p.crease=p.crease*.15 # dirt at the neck and in the letters
   k=arcs(p,x,L,9,6,8,18,(3,10),(.08,.2),1.);c=mix(c,.3*k,(222,217,205))
  elif p.key.startswith('drum'):k=sat(np.abs(z)/(5.6*Q))**3*sat(.5+.4*q.film);c=mix(c,.5*k,(82,60,40));r=r+.2*k
  else: # frame: brown at the outer hair gap and packed in the lower end, clean on its ridge
   ho=np.maximum(np.abs(x)-4.93*Q,np.abs(z)-11.7*Q);hi=np.maximum(np.abs(x)-2.95*Q,np.abs(z)-9.*Q);k=np.exp(-np.abs(ho)/.45)+.7*np.exp(-np.abs(hi)/.4)+.45*step(-z,7.5*Q,9.*Q)*(hi<0);c=mix(c,sat(.62*k)*sat(.6+.45*q.film),(88,65,43));r=r+.2*sat(k)
  c,r,m,h,s=dirt(p,q,c,sat(r),m,h,s,grime=(84,64,46))
 return c,sat(r),m,h,s
def screw(p,w):
 c,r,m,h,s=body(p,w,(174,163,152))
 if w:
  q=clean_soil(p);sl=p.key.split('/')[1].startswith('slot');k=sat(p.crest*1.5)*sat(.5+.6*q.cloud);c=mix(c,.30*k,(172,160,124));m=m+.3*k;r=r+.05*k # paint gone where the driver bites
  k=sat(p.crease*1.2+.9*sl)*sat(.65+.4*q.film);c=mix(c,.78*k,(74,56,40));r=r+.3*k
 return c,sat(r),sat(m),h,s
if __name__=='__main__':run(globals())
