"""python -X utf8 paint.py [sheet names] [clean] [worn]. Electrosurgical unit: off-white enamel, grey-green panel with silk print, lit windows, black back plate, scuffed steel cart with rust."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'AirSupply/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'air_paint','exec'))
SL_=np.hypot(141.,144.);DS=np.array([-141.,0,144.])/SL_;SO=np.array([141.5,0,888.])
def slope(p):
 "Place on the sloped front: right from the middle, up from the middle of the panel."
 return p.y,(p.x-SO[0])*DS[0]+(p.z-SO[2])*DS[2]+5
def sheet_im(W_,H_,k):im=Image.new('L',(int(W_*k),int(H_*k)),0);return im,ImageDraw.Draw(im),(lambda X,Y:((X+W_/2)*k,(H_/2-Y)*k)),(lambda mm,b=1:font('arialbd.ttf' if b else 'arial.ttf',int(mm*k)))
def lay(p,im,W_,H_,X,Y):return stamp(p,im,W_,H_,np.clip(X+W_/2,0,W_),np.clip(Y+H_/2,0,H_))/255
def white(p,w):
 c,r,m,h,s=paintc(p,w,(217,211,191));x,y,z=p.x,p.y,p.z;N=p.N;k0=p.key
 bl=1.*(k0.startswith('body') or k0.split('/')[-1] in('bed','front','slope'))*(np.abs(y)<249.6);c=c*(1-bl[...,None])+c*np.array([26/217,70/211,156/191],'f')*bl[...,None] # blue body, cream hood as in the game
 up=step(N[...,2],.8,.95);left=step(-N[...,1],.6,.9);right=step(N[...,1],.6,.9);fr=step(N[...,0],.9,.97)
 # printed words under the front sockets
 im,d,P,f=sheet_im(500,90,14);tx=lambda X,Y,t,a='mm',mm=3.9:d.text(P(X,Y),t,font=f(mm),fill=255,anchor=a)
 tx(-183,-22.5,'POWER');tx(-118.6,-19,'ACCESSORY');tx(-46,-19.5,'MONOPOLAR');tx(32,-19,'FOOTSWITCH');tx(105,-19.5,'BIPOLAR');tx(-183,22.6,'ON',mm=2.4)
 X,Y=P(68,-2);S=5.2*14;d.polygon([(X,Y-S),(X-S*.95,Y+S*.7),(X+S*.95,Y+S*.7)],outline=255,width=8);d.text((X,Y+.1*S),'!',font=f(6.),fill=255,anchor='mm')
 a=lay(p,im,500,90,y,z-767)*fr*(z<815)
 if w:a=a*(1-.3*step(spots(p,17,1.6,.16),0,.4))
 c=c*(1-.86*a[...,None])+(np.array([208,208,196],'f')*bl[...,None]+np.array([52,54,54],'f')*(1-bl[...,None]))*.86*a[...,None];h=h+.01*a
 # inspection sticker and warning label, both lying flat
 def lab(im,W_,H_,X,Y,on,rough):
  nonlocal c,r,h,s
  e=np.maximum(np.abs(X)-W_/2,np.abs(Y)-H_/2);t=step(e,.12,-.12)*on;q=stamp(p,im,W_,H_,np.clip(X+W_/2,0,W_),np.clip(Y+H_/2,0,H_));c=c*(1-t[...,None])+q*t[...,None];r=r*(1-t)+rough*t;s=s*(1-.8*t)[...,None];h=h+.05*t;c=mix(c,.4*ga(e-.25,.35)*on,(92,84,68));return t,e
 im=Image.new('RGB',(1000,600),(206,201,184));d=ImageDraw.Draw(im);d.rectangle((0,0,1000,150),fill=(48,104,74));F=lambda s,b=1:font('arialbd.ttf' if b else 'arial.ttf',s);d.text((500,76),'ELECTRICAL SAFETY CHECK',font=F(64),fill=(214,212,200),anchor='mm')
 for i,(t,v) in enumerate((('DATE','11-14-05'),('DUE','11-06'),('BY','R. Moss'))):y0=235+i*120;d.text((60,y0),t,font=F(58),fill=(40,60,50),anchor='lm');d.line((260,y0+42,940,y0+42),fill=(90,100,92),width=4);d.text((300,y0+4),v,font=font('segoesc.ttf',84),fill=(36,48,110),anchor='lm')
 th=np.radians(2.2);X,Y=x-24,z-918;X,Y=X*np.cos(th)+Y*np.sin(th),-X*np.sin(th)+Y*np.cos(th);t1,e1=lab(im,50,30,X,Y,left*(z>884),.44)
 im=Image.new('RGB',(1700,760),(34,52,96));d=ImageDraw.Draw(im);d.text((850,80),'WARNING',font=F(100),fill=(222,190,60),anchor='mm')
 for i,t in enumerate(('EXPLOSION HAZARD. DO NOT USE IN THE PRESENCE','OF FLAMMABLE ANESTHETICS. ELECTRIC SHOCK','HAZARD. DO NOT REMOVE COVER. REFER SERVICING','TO QUALIFIED PERSONNEL. DO NOT PLACE LIQUIDS','ON TOP OF THE GENERATOR.')):d.text((850,200+i*100),t,font=F(60,0),fill=(206,208,204),anchor='mm')
 X,Y=y-96,-(x+250);t2,e2=lab(im,170,76,X,Y,up*(z>950),.36)
 if not w:return c,sat(r),m,h,s
 lb=sat(t1+t2);q=soil(p);far=cl(p,.7,81);f2=cl(p,2.2,22);f8=cl(p,8.,23);ye=sat(.42+.30*far+.2*q.cloud);c=c*(1-ye[...,None]*np.array([.012,.035,.12],'f'));c=c*(1+.02*q.cloud+.02*far)[...,None]
 cap=z>881;e=np.minimum.reduce([256-np.abs(y),x+368,np.where(cap,960-z,99)]);co=np.exp(-((np.abs(y)-256)**2+(z-816)**2+(x-212)**2)/16**2)+np.exp(-((np.abs(y)-256)**2+(z-960)**2+(x-71)**2)/13**2)+.8*np.exp(-((np.abs(y)-256)**2+(z-960)**2+(x+368)**2)/20**2)
 lo=ga(z-882,3.)*(np.abs(N[...,1])>.5);c,r,m,h=chipped(p,q,c,r,m,h,1.05*p.crest*(.42+.42*q.cloud)+1.0*co*sat(.6+.4*f2)+.5*lo*sat(.1+.6*f2),-.3,2.2,(142,142,136))
 k=arcs(p,x+148,y,5,60,215,240,(20,190),(.18,.7),.8)*up*(1-.6*lb);c=mix(c,.5*k,(120,118,108));h=h-.03*k;r=r+.06*k
 k=arcs(p,x,z-850,9,26,280,110,(20,170),(.3,2.4),.05)*(left+right)*(1-lb);c=mix(c,.6*k,(66,64,60));r=r+.04*k
 for X0,Y0,R,t in((-160,-120,37,.9),(-128,-88,37,.5),(-20,150,43,.55)):dx,dy=x-X0,y-Y0;an=np.arctan2(dy,dx);d=np.hypot(dx,dy)+.6*np.sin(3*an+X0);k=t*(ga(d-R,1.1)+.5*ga(d-R+2,.5))*sat(.5+.6*np.sin(an+X0)+.35*f2)*up*(1-lb);c=mix(c,.62*k,(124,92,54));r=r+.15*k
 X,Y=x+40,y+168;d=np.maximum(np.abs(X*.98+Y*.2)-34,np.abs(-X*.2+Y*.98)-10)+.5*f8;k=step(d,.8,-.8)*up;c=mix(c,.24*k,(176,158,116));r=r+.2*k;c=mix(c,.5*ga(d,.8)*up,(112,96,68)) # glue of a torn-off label
 k=up*sat(.22+.45*q.film+.15*far);c=mix(c,.30*k,(148,142,124));r=r+.12*k
 lv=np.minimum(np.maximum(np.abs(x+285)-30,0),np.maximum(np.abs(x+150)-30,0));k=np.exp(-np.maximum(lv,np.maximum(np.abs(z-802)-52,0))/9)*(left+right)*(z<882)*sat(.3+.5*q.film);c=mix(c,.42*k,(122,111,88)) # warm air leaves dust round the louvres
 k=step(z,752,727)*(1-up)*sat(.35+.55*q.film);c=mix(c,.45*k,(104,94,74));r=r+.1*k;k=ga(z-880,2.2)*(np.abs(y)>200)*(z<882)*(left+right)*sat(.6+.4*q.film);c=mix(c,.55*k,(84,77,62))
 k=fr*(ga(np.hypot(y+183,z-767)-24,9)+.8*ga(np.hypot(y+118.6,z-765)-20,9)+.5*ga(np.hypot(y-32,z-765)-19,8))*sat(.4+.5*q.film);c=mix(c,.38*k,(126,112,86));r=r-.05*k # hands at switch and plug
 k=arcs(p,y,z-765,21,30,200,30,(4,26),(.12,.5),1.)*fr*(z<815)*(1-a);c=mix(c,.55*k,(96,94,88));h=h-.04*k
 u,v=slope(p);k=np.exp(-np.maximum(np.minimum(249.5-np.abs(u),np.minimum(v+95,89-v)),0)/2.2)*fr*0
 for X0,Z0 in((-330,899),(20,899)):k=np.exp(-np.maximum(np.hypot(x-X0,z-Z0)-3.8,0)/1.6)*(left+right);c=mix(c,.55*k*sat(.5+.5*q.film),(96,74,48))
 k=sat(p.crease)*.8*(1-lb);c=mix(c,.7*k,(64,60,50));r=r+.15*k;k=t1*sat(.3+.5*q.film);c=mix(c,.25*k,(148,128,88));k=t2*sat(arcs(p,x+250,y-96,31,14,80,40,(10,60),(.2,.6),1.2));c=mix(c,.7*k,(188,188,178));return c,sat(r),sat(m),h,s
def louvre(p,w):
 c,r,m,h,s=paintc(p,w,(26,70,156))
 if w:q=soil(p);c=c*np.array([.985,.965,.90],'f');k=sat(p.N[...,2])*sat(.6+.4*q.film);c=mix(c,.62*k,(112,102,84));r=r+.2*k;k=sat(p.crest*(.5+.5*q.cloud))*.5;c=mix(c,k,(146,146,140))
 return c,sat(r),m,h,s
def panel_print():
 "Everything silk-printed on the green face and its two green modules, 470 x 170."
 im,d,P,f=sheet_im(470,170,13);t=lambda X,Y,s,mm=2.9,a='mm',b=1:d.text(P(X,Y),s,font=f(mm,b),fill=255,anchor=a);ln=lambda *q:d.line([P(*a) for a in q],fill=255,width=5)
 for X0,s in((63.5-19.5,'CUT'),(63.5+13,'COAG')):t(X0,73.4,s,3.3)
 M=[(63.5+u-42.5,4+74-v) for u,v in((25.7,75.7),(57,75),(56.5,119))]
 for (X,Y),s in zip(M,('BLEND','CUT','COAG')):
  for i in range(11):
   a=np.radians(225-27*i);ln((X+13.4*np.cos(a),Y+13.4*np.sin(a)),(X+(15.6 if i%5==0 else 14.6)*np.cos(a),Y+(15.6 if i%5==0 else 14.6)*np.sin(a)))
  t(X,Y-15.6,s,2.7);t(X-11.6,Y-14.6,'0',2.3);t(X+11.8,Y-14.6,'10',2.3)
 X,Y=63.5+25.7-42.5,4+74-120;t(X,Y+15.4,'READY',2.7);t(X,Y-15.6,'STANDBY',2.5)
 B=[(185+u-38,-6.5+71.5-v) for u,v in((24.4,35),(53.6,35),(24.4,106),(53.6,106))]
 for (X,Y),s in zip(B,('LOW','HIGH','MONO','BI')):t(X,Y+13.4,s,2.7)
 t(185.2,-6.5+71.5-51,'BIPOLAR  W',2.9);t(185,-6.5+71.5-12.5,'POWER',3.2);ln((157,-6.5+71.5-17),(213,-6.5+71.5-17))
 ln((-226,-39),(-104,-39));t(-165,-44.6,'FOOTSWITCH SELECTOR',2.7);t(-165,62.5,'MONOPOLAR OUTPUT',3.);ln((-226,58.2),(-104,58.2))
 t(-36.5,58,'PATIENT CIRCUIT',2.8);t(-36.5,-76.6,'ALARM',2.6)
 return im
def green(p,w):
 a0=n(p.S('PaintedMetal014','Roughness',9,61));c=full(p,(88,93,76))*(1+.012*n(p.S('Metal041A','Color',5,62))+.012*a0)[...,None];r=.42+.04*a0;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.006*a0;s=1.1*p.slope('Plastic013B',10,8.,64);u,v=slope(p);on=step(p.N[...,0],.6,.68)
 a=lay(p,panel_print(),470,170,u,v)*on;tag=0
 # dark name plate at the lower left
 lg=Image.open(LB/'blue2-science-technology.png').convert('RGB');lg=lg.crop((3,3,lg.width-5,lg.height-4)).resize((1500,520),Image.LANCZOS);e=np.maximum(np.abs(u+178)-28,np.abs(v+65)-9.7);t=step(e,.12,-.12)*on;q_=stamp(p,lg,56.,19.4,np.clip(u+206,0,56),np.clip(v+74.7,0,19.4))
 im,d,P,f=sheet_im(60,20,20);d.text(P(-28,4),'ESU 2100',font=f(5.4),fill=255,anchor='lm');d.text(P(-28,-3.2),'ELECTROSURGICAL',font=f(2.8),fill=255,anchor='lm');d.text(P(-28,-7),'GENERATOR',font=f(2.8),fill=255,anchor='lm');a=np.maximum(a,lay(p,im,60,20,u+112,v+65)*on*(np.abs(u+112)<30)*(np.abs(v+65)<10))
 if w:
  hand=np.zeros(p.shape,'f')
  for X,Y in((42.7,2.3),(78,3),(77.5,-41),(46.7,-42),(171.4,30),(200.6,30),(171.4,-41),(200.6,-41)):hand=np.maximum(hand,ga(np.hypot(u-X,v-Y)-13,6))
  a=a*(1-.3*step(spots(p,17,1.4,.16),0,.4))*(1-.25*hand*sat(.4+.5*cl(p,5.,9)))
 c=mix(c,.95*a,(226,226,210));h=h+.012*a;c=c*(1-t[...,None])+q_*t[...,None]*.92;r=r*(1-t)+.34*t;h=h+.05*t;s=s*(1-.8*t)[...,None]
 if not w:return c,sat(r),m,h,s
 q=soil(p);far=cl(p,1.1,81);f2=cl(p,5.,22);c=c*(1+.03*q.cloud+.025*far)[...,None];c=c*(1-sat(.35+.4*far)[...,None]*np.array([.0,.02,.07],'f'));ed=np.minimum(233.5-np.abs(u),83-np.abs(v))
 c,r,m,h=chipped(p,q,c,r,m,h,.55*np.exp(-np.maximum(ed,0)/1.1)*sat(.35+.6*f2)+.7*p.crest*sat(.3+.5*f2),-.6,1.,(150,150,144))
 c=mix(c,.34*hand*sat(.5+.5*q.film),(104,94,70));r=r-.09*hand
 g=np.maximum(0,ed);k=np.exp(-g/1.6)*sat(.5+.5*q.film);c=mix(c,.6*k,(78,72,56));r=r+.15*k
 for X,Y,W2,H2 in((-165,10.5,61,43.5),(-36.5,-9.5,36.5,60.5),(63.5,4,42.5,74),(185,-6.5,38,71.5)):e=np.maximum(np.abs(u-X)-W2,np.abs(v-Y)-H2);k=np.exp(-np.abs(e-.2)/.9)*sat(.45+.55*q.film);c=mix(c,.62*k,(72,66,51));r=r+.12*k # grime the cloth leaves along the modules
 k=arcs(p,u,v,15,60,225,78,(4,46),(.1,.4),.9)*on*(1-t);c=mix(c,.45*k,(186,188,174));h=h-.03*k;r=r+.05*k;k=arcs(p,u,v,18,12,225,78,(8,50),(.3,1.2),.4)*on*(1-t);c=mix(c,.45*k,(80,78,68))
 k=step(v,-66,-84)*sat(.3+.55*q.film);c=mix(c,.32*k,(112,102,80));k=sat(p.crease)*.7;c=mix(c,.6*k,(66,61,48));return c,sat(r),sat(m),h,s
def black(p,w):
 c,r,m,h,s=plastic(p,w,(40,40,40),.5,relief=8.);k0=p.key.split('/')[0]
 if k0=='black_module':
  u,v=slope(p);u,v=u+165,v-10.5;im,d,P,f=sheet_im(122,87,24);T=lambda X,Y,t,mm=2.5,a='mm':d.text(P(X,Y),t,font=f(mm),fill=255,anchor=a);ln=lambda *q:d.line([P(*a) for a in q],fill=255,width=9)
  for i in(0,1):
   o=61*i-61;X,Y=o+18.5,43.5-28.6
   for j in range(11):a=np.radians(225-27*j);ln((X+13.6*np.cos(a),Y+13.6*np.sin(a)),(X+(15.8 if j%5==0 else 14.8)*np.cos(a),Y+(15.8 if j%5==0 else 14.8)*np.sin(a)))
   T(X,Y+17.,('PURE','SPRAY')[i]);T(o+43,43.5-9.2,'MODE',2.3);T(o+37,43.5-48.6,'1',2.2);T(o+43,43.5-32.6,'2',2.2);T(o+55.6,43.5-51.5,'IN',2.)
   ln((o+8,-16),(o+8,-35.5),(o+28,-35.5),(o+28,-16));ln((o+39.5,-16),(o+39.5,-35.5),(o+59,-35.5),(o+59,-16));T(o+18,-39.4,'LIMIT',2.4);T(o+49.3,-39.4,'RESET',2.4)
  ln((0,40),(0,-41));a=lay(p,im,122,87,u,v)*(p.N[...,0]>.62)
  if w:
   q=soil(p);kn=np.zeros(p.shape,'f')
   for X,Y,R in((-42.5,14.9,12),(18.5,14.9,12),(-43,-26,6),(-11.6,-24.5,6),(18,-27.6,6),(49.4,-24.5,6)):kn=np.maximum(kn,ga(np.hypot(u-X,v-Y)-R-3,4.5))
   a=a*(1-.3*step(spots(p,17,1.2,.16),0,.4))*(1-.2*kn);r=r-.14*kn*sat(.5+.5*q.film);c=mix(c,.22*kn,(92,86,72));e=np.minimum(61-np.abs(u),43.5-np.abs(v));k=np.exp(-np.maximum(e,0)/1.4)*sat(.5+.5*q.film);c=mix(c,.5*k,(122,115,98));k=arcs(p,u,v,15,34,58,40,(3,26),(.1,.3),1.)*(p.N[...,0]>.62);c=mix(c,.55*k,(120,119,112));h=h-.03*k
  c=mix(c,.88*a,(196,196,186));h=h+.012*a;return c,sat(r),m,h,s
 if k0.startswith('rocker') and k0!='rocker_frame':
  u,v=p.y+183,p.z-767;im,d,P,f=sheet_im(24,36,26);d.line((*P(0,12),*P(0,6)),fill=255,width=26);X,Y=P(0,-9);d.ellipse((X-80,Y-80,X+80,Y+80),outline=255,width=22);a=lay(p,im,24,36,u,v)*(p.N[...,0]>.5);c=mix(c,(.6 if w else .9)*a,(198,198,190))
 if k0.startswith('socket'):
  u=p.y-(-46 if k0=='socket0' else 105);v=p.z-765
  if w:q=soil(p);k=arcs(p,u,v,15+int(k0[-1]),46,30,11,(3,13),(.1,.35),1.2)*(p.N[...,0]>.5);c=mix(c,.6*k,(128,126,118));h=h-.05*k;k=np.exp(-np.abs(np.minimum.reduce([np.hypot(u-x_,v) for x_ in((-19,0,19) if k0=='socket0' else (-19,-3,19))])-2.6)/1.2);c=mix(c,.5*k,(146,142,130))
 if w:
  q=soil(p);k=sat(p.N[...,2])*sat(.5+.5*q.film);c=mix(c,.40*k,(124,116,100));r=r+.12*k;k=sat(p.crest*(.7+.5*q.cloud));c=mix(c,.5*k,(118,116,108));k=sat(p.crease)*.7;c=mix(c,.5*k,(104,97,82))
 return c,sat(r),m,h,s
def knob_(p,w,base,line,rough=.44,soil_=.5):
 c,r,m,h,s=plastic(p,w,base,rough,relief=7.);q0=p.key.split('/')[0]
 if line is not None:
  X,Y=slope(p) if p.x.mean()>0 else (-p.y,p.z);o=(X.max()+X.min())/2,(Y.max()+Y.min())/2;a=np.radians(dict(big_knob0=20,big_knob1=130,small_knob0=-30,small_knob1=48,small_knob2=95).get(q0,-20));dx,dy=X-o[0],Y-o[1];u=dx*np.cos(a)+dy*np.sin(a);v=-dx*np.sin(a)+dy*np.cos(a);top=step(np.abs(p.N[...,0]),.6,.68) if p.x.mean()>0 else step(-p.N[...,0],.8,.9);k=step(np.abs(v),.75,.5)*step(u,2.,2.6)*top;c=mix(c,(.72 if w else .95)*k,line)
 if w:q=soil(p);k=sat(.3+.5*q.film)*sat(1-.7*p.crest);c=mix(c,soil_*k,(96,88,72));k=sat(p.crest*(.6+.5*q.cloud));r=r-.1*k;c=c*(1+.12*k)[...,None];k=sat(p.crease)*.9;c=mix(c,.7*k,(60,54,42));r=r+.1*k
 return c,sat(r),m,h,s
def knobgrey(p,w):return knob_(p,w,(132,135,133),(226,224,212),.46,.42)
def knobblack(p,w):return knob_(p,w,(38,38,39),(220,218,206),.42,.38)
def ivory(p,w):return knob_(p,w,(206,203,190),None,.40,.36)
def redknob(p,w):return knob_(p,w,(158,34,32),None,.36,.34)
def teal(p,w):return knob_(p,w,(24,140,136),None,.32,.30)
def redbutton(p,w):
 c,r,m,h,s=knob_(p,w,(176,30,32),None,.30,.28)
 if w:X,Y=slope(p);k=ga((X-200.6)*.8+(Y-30)*.6+.7*np.sin((Y-30)*1.1),.16)*step(np.abs(Y-30),6.6,5.);c=mix(c,.7*k,(72,14,14));h=h-.10*k # cracked cap
 return c,r,m,h,s
def blackbutton(p,w):return knob_(p,w,(40,41,42),None,.34,.36)
def bluebutton(p,w):return knob_(p,w,(24,62,148),None,.32,.28)
def bluerim(p,w):return knob_(p,w,(98,146,172),None,.44,.45)
def bluecore(p,w):return knob_(p,w,(28,74,150),None,.42,.36)
def bluecable(p,w):
 c,r,m,h,s=plastic(p,w,(44,98,164),.46,'Plastic018B',relief=5.)
 if w:q=soil(p);f=cl(p,1.2,21);k=sat(.30+.45*q.film+.2*f);c=mix(c,.36*k,(94,92,82));r=r+.1*k
 return c,sat(r),m,h,s
def bluepen(p,w):return knob_(p,w,(38,92,160),None,.40,.30)
def yellowkey(p,w):return knob_(p,w,(204,170,40),None,.40,.34)
def blackscrew(p,w):
 c,r,m,h,s=metal(p,w,(56,56,56),'Metal041A',5.,2.,.42,.05,.4,.3,.6);m=m*.7
 if w:q=soil(p);k=sat(p.crest*(.8+.5*q.cloud));c=mix(c,.7*k,(146,144,136))
 return c,sat(r),sat(m),h,s
def backp(p,w):
 c,r,m,h,s=plastic(p,w,(42,42,43),.5,relief=7.);x,z=-p.y,p.z-804;im,d,P,f=sheet_im(440,140,13);T=lambda X,Y,t,mm=2.8,a='mm',b=1:d.text(P(X,Y),t,font=f(mm,b),fill=255,anchor=a)
 T(-120,49.5,'MONOPOLAR',2.7);T(-120,46,'FOOTSWITCH',2.7);T(-120,-36.6,'BIPOLAR',2.7);T(-120,-40.2,'FOOTSWITCH',2.7);T(128,57.5,'VOLUME',2.8);T(96,35.5,'ON',2.4);T(96,-49,'120 V~  60 HZ  9 A',2.6);T(96,-53,'FUSE F 10 A',2.4);T(-52,-57,'EQUIPOTENTIAL',2.3)
 for i,t in enumerate(('WARNING: RISK OF FIRE.','REPLACE FUSE AS MARKED.','CAUTION: ELECTRIC SHOCK','HAZARD. DO NOT OPEN.')):T(8,-30-i*3.9,t,2.6,'lm',0)
 X,Y=P(52,8);R=11.6*13;d.ellipse((X-R,Y-R,X+R,Y+R),outline=255,width=13);d.ellipse((X-R*.68,Y-R*.68,X+R*.68,Y+R*.68),outline=255,width=8);d.text((X-R*.14,Y+R*.13),'U',font=f(7.6),fill=255,anchor='mm');d.text((X+R*.22,Y+R*.32),'L',font=f(7.6),fill=255,anchor='mm')
 for i,ch in enumerate('LISTED'):a=np.radians(140-i*20);d.text((X+R*.84*np.cos(a),Y-R*.84*np.sin(a)),ch,font=f(2.6),fill=255,anchor='mm')
 on=p.N[...,0]<-.6;a=lay(p,im,440,140,x,z)*on
 if w:a=a*(1-.3*step(spots(p,17,1.5,.16),0,.4))
 c=mix(c,.86*a,(188,187,178));h=h+.01*a
 F=lambda q,b=1:font('arialbd.ttf' if b else 'arial.ttf',q);im=Image.new('RGB',(1560,800),(158,157,150));d=ImageDraw.Draw(im);d.rectangle((40,40,1520,200),fill=(38,40,44));d.text((780,122),'BLUE2 SCIENCE-TECHNOLOGY',font=F(92),fill=(202,202,194),anchor='mm')
 for i,(t,v) in enumerate((('ELECTROSURGICAL GENERATOR',''),('MODEL','ESU 2100'),('VOLTS  HZ  AMPS','120   60   9'),('SERIAL NO.','24417'),('MFD.','SEP 1996'))):y0=276+i*112;d.text((60,y0),t,font=F(66),fill=(40,40,40),anchor='lm');d.text((1500,y0),v,font=font('cour.ttf',84),fill=(30,30,34),anchor='rm')
 th=np.radians(-.8);X,Y=x+38,z-34;X,Y=X*np.cos(th)+Y*np.sin(th),-X*np.sin(th)+Y*np.cos(th);e=np.maximum(np.abs(X)-39,np.abs(Y)-20);t=step(e,.12,-.12)*on;c=c*(1-t[...,None])+stamp(p,im,78.,40.,np.clip(X+39,0,78),np.clip(Y+20,0,40))*t[...,None];r=r*(1-t)+.34*t;m=m+.45*t;h=h+.05*t;s=s*(1-.8*t)[...,None]
 if w:
  q=soil(p);f2=cl(p,5.,22);k=arcs(p,x,z,15,60,215,66,(6,60),(.12,.5),.7)*on;c=mix(c,.5*k,(116,115,108));h=h-.03*k;r=r+.05*k
  for X0,Y0 in((-190,46),(190,46),(190,-46),(-190,-46)):d_=np.hypot(x-X0,z-Y0);k=ga(d_-23.4,1.8)*sat(.5+.5*q.film);c=mix(c,.5*k,(124,117,102))
  k=step(z,-46,-70)*sat(.45+.5*q.film);c=mix(c,.42*k,(124,116,100));r=r+.15*k;k=t*sat(.35+.5*q.film);c=mix(c,.35*k,(120,108,82));m=m*(1-.4*k);k=ga(e,.5)*on;c=mix(c,.5*k,(110,102,84));d_=np.hypot(X-39,Y-20)+1.2*f2;k=step(d_,5.6,4.6)*t;c=mix(c,.85*k,(172,166,148));m=m*(1-k);r=r+.25*k
 return c,sat(r),sat(m),h,s
def chrome(p,w):
 c,r,m,h,s=metal(p,w,(178,177,171),'Metal049B',5.,1.8,.22,.05,.3,.5,.5)
 if w:q=soil(p);k=sat(.15+.4*q.film);c=mix(c,.45*k,(116,104,84));r=r+.18*k;k=sat(p.crease)*.8;c=mix(c,.7*k,(58,51,40));m=m*(1-.6*k);r=r+.2*k
 return c,sat(r),sat(m),h,s
def brass(p,w):
 c,r,m,h,s=metal(p,w,(186,150,84),'Metal041A',5.,1.6,.28,.05,.3,.2,.5);return c,sat(r),m,h,s
def zinc(p,w):
 c,r,m,h,s=metal(p,w,(154,154,149),'Metal041A',5.,2.2,.40,.06,.5,1.2,.8)
 if w and p.z.mean()<180:q=soil(p);k=sat(.3+.5*q.film)*step(p.z,170,60);c=mix(c,.42*k,(92,84,71));m=m*(1-.4*k);r=r+.14*k;k=ga(p.z-126,2.6)*sat(.6+.5*q.cloud)*p.key.startswith('race');c=mix(c,.8*k,(38,33,27));m=m*(1-.7*k)
 return c,sat(r),sat(m),h,s
def rubber(p,w):
 c,r,m,h,s=rubberlike(p,w,(42,41,40),1.)
 if w:
  q=soil(p);f=cl(p,1.8,21);k=sat(.35+.45*f);c=mix(c,.38*k,(98,93,83));r=r+.06*k
  if p.key.startswith('back_foot'):c=mix(c,.6*k,(52,50,47))
  if p.key.startswith('back_foot'):k=step(p.x,-394,-398)*sat(.4+.5*f);c=mix(c,.6*k,(150,146,134))
 return c,sat(r),m,h,s
WH_=((300,-212,168),(300,212,-166),(-258,-214,14),(-258,214,-31))
def tread(p,w):
 "Dark tire with the game's light ring, grey dished wheel."
 i=int(np.argmin([np.hypot(p.x.mean()-(a-27*np.cos(np.radians(t))),p.y.mean()-(b-27*np.sin(np.radians(t)))) for a,b,t in WH_]));X,Y,t=WH_[i];t=np.radians(t);u=(p.x-X)*np.cos(t)+(p.y-Y)*np.sin(t)+27;R=np.hypot(u,p.z-52);ax=np.abs(-(p.x-X)*np.sin(t)+(p.y-Y)*np.cos(t));rg=step(R,36.6,37.4)*step(R,43.2,42.4);hb=step(R,37.4,36.6);c,r,m,h,s=rubberlike(p,w,(44,43,41),1.)
 c=c*(1-rg[...,None])+full(p,(150,146,130))*rg[...,None];c2,r2,m2,h2,s2=plastic(p,w,(78,79,77),.5,relief=9.);c=c*(1-hb[...,None])+c2*hb[...,None];r=r*(1-hb)+r2*hb;s=s*(1-hb[...,None])+s2*hb[...,None]
 if w:
  q=soil(p);f=cl(p,.9,21);T=step(R,50.4,51.4);k=T*sat(.55+.45*f);c=mix(c,.55*k,(98,92,82));r=r+.05*k;an=np.arctan2(p.z-52,u);k=T*ga(((an-2.+pi)%(2*pi))-pi,.16);r=r-.12*k;c=mix(c,.4*k,(62,59,54)) # flat spot
  k=rg*sat(.35+.5*q.film);c=mix(c,.5*k,(98,88,70));k=step(R,24,10)*sat(.6+.4*q.cloud);c=mix(c,.6*k,(74,67,57));b=n(cv.GaussianBlur(np.random.default_rng(4).standard_normal(p.shape,dtype='f'),(0,0),sigmaX=max(.4,.3*p.s),sigmaY=max(.5,3*p.s)));c=mix(c,.45*k*sat(b),(130,123,110));r=r+.15*k;k=(1-T)*sat(.2+.5*q.film);c=mix(c,.4*k,(96,88,75));k=arcs(p,u,p.z-52,13+i,30,48,48,(8,36),(.3,1.4),1.4)*(1-T);c=mix(c,.5*k,(128,123,112));h=h-.04*k
 return c,sat(r),m,h,s
def steel(p,w):
 "Pale scuffed steel of the game, grain along the cart, rust from the edges."
 c,r,m,h,s=metal(p,w,(137,134,125),'Metal009',5.,2.4,.38,.05,.35,0.,.9);x,y,z=p.x,p.y,p.z;k0=p.key.split('/')[0]
 if k0 in('mid_shelf','base'):t=step(p.N[...,2],.8,.55)*step(p.N[...,2],-.8,-.55);c=c*(1-t[...,None])+paintc(p,w,(26,70,156))[0]*t[...,None];m=m*(1-t);r=r+.06*t # blue edges
 if not w:return c,r,m,h,s
 q=soil(p);far=cl(p,.5,81);f2=cl(p,1.3,22);up=step(p.N[...,2],.6,.9);pl=k0 in('top_plate','mid_shelf','base');fr=k0.startswith('frame')
 cx,cy,hx,hy=dict(top_plate=(-68.5,0,307,260),mid_shelf=(-87.5,0,240,174),base=(6,0,398,274)).get(k0,(0,0,900,900));e=np.minimum(hx-np.abs(x-cx),hy-np.abs(y-cy));dull=sat(.34+.32*far+.3*q.film);c=mix(c,.36*dull,(126,123,113));r=r+.17*dull;m=m*(1-.25*dull)
 if pl:
  k=arcs(p,x-cx,y,3,110,hx,hy,(30,260),(.25,.8))*up;c=c*(1+.15*k)[...,None];r=r+.1*k;h=h-.03*k;k=arcs(p,x-cx,y,15,60 if k0=='base' else 20,hx,hy,(24,190),(.8,3.6),.7)*up;c=mix(c,.52*k,(70,68,64));m=m*(1-.3*k);r=r+.12*k
  k=np.exp(-np.maximum(e,0)/34)*sat(.25+.5*q.film+.25*far)*up;c=mix(c,.36*k,(104,93,76));m=m*(1-.35*k)
 ed=np.exp(-np.maximum(e,0)/(16 if pl else 1))*pl;co=np.exp(-np.maximum(np.hypot(np.maximum(np.abs(x-cx)-hx+40,0),np.maximum(np.abs(y-cy)-hy+40,0))*-1+44,0)/10)*pl
 ru=step(spots(p,21,5.,.05)+.9*ed*sat(.3+.6*f2)+.5*co+.7*sat(p.crease)-.72+(.35*step(z,300,190) if fr else .12*(k0=='base')),0,.6)*sat(.45+.6*q.film);tr=n(p.S('PaintedMetal012','Color',3.,22)) ;c=mix(c,.85*ru,(124,78,44));c=mix(c,.6*ru*step(tr,.1,-1.2),(78,46,28));m=m*(1-.9*ru);r=r+.35*ru;h=h+.03*ru;hl=sat(cv.GaussianBlur(ru,(0,0),3.*p.s)*1.6-ru);c=mix(c,.42*hl,(146,112,78));r=r+.08*hl
 if k0=='top_plate':
  for X0,Y0 in((-296,-207.5),(-296,206.5),(125,-207.5),(125,206.5)):d=np.hypot(x-X0,y-Y0);k=ga(d-15.5,1.6)*up*sat(.5+.5*q.film);c=mix(c,.7*k,(58,52,44));m=m*(1-.6*k);r=r+.2*k
  d=np.maximum(np.abs(x+99)-277,np.abs(y)-256);k=step(d,4,-14)*up*sat(.5+.45*q.film);c=mix(c,.45*k,(108,100,86));m=m*(1-.45*k);r=r+.2*k # dust under the case
 if k0=='mid_shelf':
  for X0,Y0,R,t in((84,-108,38,.9),(102,-70,38,.45),(-240,96,31,.6)):dx,dy=x-X0,y-Y0;an=np.arctan2(dy,dx);d=np.hypot(dx,dy)+.7*np.sin(3*an+X0);k=t*ga(d-R,1.4)*sat(.55+.6*np.sin(an+X0)+.3*np.sin(3*an))*up;c=mix(c,.85*k,(96,70,44));m=m*(1-.7*k);r=r+.25*k
 if k0=='base':
  for X0,Y0 in((-265,-196.5),(-35,-196.5),(-265,196.5),(-35,196.5)):d=np.maximum(np.abs(x-X0)-24,np.abs(y-Y0)-23);k=np.exp(-np.maximum(d,0)/5)*up*sat(.5+.5*q.film);c=mix(c,.7*k,(72,58,42));m=m*(1-.7*k);r=r+.25*k
  k=arcs(p,x-300,y,27,40,95,250,(30,140),(2.,7.),.5)*up*sat(.4+.5*q.film);c=mix(c,.6*k,(58,55,51));r=r+.12*k;m=m*(1-.4*k) # shoes on the ramp
  k=(1-up)*step(z,176,140)*sat(.35+.55*q.film);c=mix(c,.45*k,(92,82,66));m=m*(1-.4*k)
 if fr:
  k=ga(z-430,120)*arcs(p,x+150,z-430,9,60,138,250,(10,120),(.3,1.6),.5);c=mix(c,.6*k,(78,76,70));r=r+.08*k;we=np.minimum(np.abs(np.abs(x+150)-np.abs(z-(231 if 0 else 230.5))*0-95),50);k=ga(np.abs(np.abs(x+150)-95)-0,1.6)*((np.abs(z-206)<26)+(np.abs(z-671)<26))*(np.abs(p.N[...,1])>.7);c=c*(1+.10*k)[...,None];h=h+.05*k;r=r-.06*k # weld ground flat
 k=sat(p.crest*(.5+.5*q.cloud))*(1-ru);c=c*(1+.14*k)[...,None];r=r-.09*k;return c,sat(r),sat(m),h,s
def under(p,w):
 c,r,m,h,s=metal(p,w,(124,126,123),'Metal041A',4.,2.,.48,.05,.4,1.4,.5)
 if w:q=soil(p);k=sat(.42+.4*q.film+.2*q.cloud);c=mix(c,.45*k,(94,87,75));m=m*(1-.5*k);r=r+.18*k
 return c,sat(r),sat(m),h,s
# lit things
def lit(p,w,c,e,r=.16,dust=.35):
 m=np.zeros(p.shape,'f');h=.5+.004*n(p.S('Plastic010','Roughness',6,4));s=p.slope('Plastic010',6,1.,4);r=np.full(p.shape,r,'f')
 if w:q=soil(p);k=sat(.15+.5*q.film+.5*q.hand*.5);c=mix(c,dust*.6*k,(116,110,96));r=r+.22*k;e=e*(1-.30*k)[...,None];k=sat(p.crease)*.7;e=e*(1-.6*k)[...,None]
 return c,sat(r),m,h,s,None,e
def bulb(col,on):
 def f(p,w):c=full(p,[.35*a+10 for a in col] if not on else [.6*a+20 for a in col]);return lit(p,w,c,full(p,col)*(1. if on else .02),.22)
 return f
lampgreen=bulb((90,235,120),True);lampgreen_off=bulb((60,130,70),False);lampyellow=bulb((250,200,70),True);lampteal=bulb((60,215,200),True);lampred=bulb((250,60,44),True);lampblue=bulb((90,150,255),True);greenlit=bulb((60,215,110),True)
SEG=dict(zip('0123456789',('abcdef','bc','abged','abgcd','fgbc','afgcd','afgedc','abc','abcdefg','abcdfg')))
def seg(d,x,y,W_,H_,t,on,off):
 a=H_*.12;q=lambda x0,y0,x1,y1:[(x0+H_*.10*(1-2*(y0+y1)/2/H_)*.5+x,y0+y),(x1+H_*.10*(1-2*(y0+y1)/2/H_)*.5+x,y1+y)];S=dict(a=q(a,0,W_-a,0),b=q(W_,a,W_,H_/2-a*.6),c=q(W_,H_/2+a*.6,W_,H_-a),d=q(a,H_,W_-a,H_),e=q(0,H_/2+a*.6,0,H_-a),f=q(0,a,0,H_/2-a*.6),g=q(a,H_/2,W_-a,H_/2))
 for k,l in S.items():d.line(l,fill=on if k in SEG.get(t,'') else off,width=max(2,int(H_*.13)))
def windowed(W_,H_,X0,Y0,bg,draw):
 def f(p,w):
  k=24;im=Image.new('RGB',(int(W_*k),int(H_*k)),bg);draw(ImageDraw.Draw(im),k);b=np.asarray(im).astype('f');b=cv.addWeighted(b,1.,cv.GaussianBlur(b,(0,0),.5*k),.35,0);u,v=slope(p);e=stamp(p,Image.fromarray(np.uint8(np.clip(b,0,255))),W_,H_,np.clip(u-X0+W_/2,0,W_),np.clip(v-Y0+H_/2,0,H_));return lit(p,w,full(p,[.25*a+12 for a in bg]),e.copy(),.12)
 return f
def d0(d,k):
 for i,t in enumerate('45'):seg(d,(3.8+8.6*i)*k,4.6*k,5.4*k,10.4*k,t,(255,66,44),(52,12,12))
 for i,t in enumerate('30'):seg(d,(3.8+8.6*i)*k,20.*k,5.4*k,9.4*k,t,(235,54,38),(48,11,11))
def d1(d,k):
 for j,s in enumerate(('PURE  060','BLEND 035','COAG  030','SPRAY 000')):d.text((2.4*k,(5.4+7.4*j)*k),s,font=font('consolab.ttf',int(5.*k)),fill=(178,205,214),anchor='lm')
def dw(d,k):
 for i,t in enumerate('18'):seg(d,(3.2+9.2*i)*k,7.6*k,6.2*k,14.6*k,t,(255,60,40),(64,14,12))
digits0=windowed(22.2,33.2,63.5+23-42.5,4+74-29.5,(30,8,9),d0);digits1=windowed(27.7,33.2,63.5+55.5-42.5,4+74-29.5,(26,38,46),d1);window=windowed(22.2,30.2,185.2,-6.5+71.5-72.5,(74,12,11),dw)
def ds(d,k):
 L=(120,205,225);W_=65.6;X=lambda a:(W_/2+a)*k;Y=lambda b:b*k;ln=lambda *q,wd=.5:d.line([(X(a),Y(b)) for a,b in q],fill=L,width=int(wd*k))
 d.text((X(23),Y(6)),'OK',font=font('arialbd.ttf',int(4.6*k)),fill=L,anchor='mm');d.text((X(-29),Y(6)),'RETURN',font=font('arialbd.ttf',int(3.6*k)),fill=L,anchor='lm');ln((-30,10),(30,10),wd=.35)
 d.rounded_rectangle((X(-16),Y(18),X(16),Y(76)),radius=4*k,outline=L,width=int(.7*k))
 for b in(34,57):
  for R,wd in((9.4,.7),(5.8,.4)):d.ellipse((X(-R),Y(b-R),X(R),Y(b+R)),outline=L,width=int(wd*k))
  d.ellipse((X(-2.2),Y(b-2.2),X(2.2),Y(b+2.2)),fill=(170,235,245))
 ln((0,43.4),(0,47.6),wd=.7);ln((-24,34),(-9.4,34));ln((9.4,57),(24,57));ln((-24,34),(-24,70),(-16,70));ln((24,57),(24,24),(16,24))
 for b in range(20,76,6):ln((27.5,b),(30,b),wd=.35)
 d.text((X(0),Y(84)),'IMPEDANCE 42 OHM',font=font('consolab.ttf',int(4.6*k)),fill=L,anchor='mm');ln((-30,90),(30,90),wd=.35)
 for a,s in((-28.5,'PWR'),(-13,'RDY'),(3,'FLT'),(20,'NET')):d.text((X(a*.92+2),Y(107)),s,font=font('arialbd.ttf',int(3.*k)),fill=(104,170,190),anchor='mm')
screen=windowed(65.6,113.6,-36.5,-9.5,(12,50,82),ds)
if __name__=='__main__':run(globals())
