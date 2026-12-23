"""python -X utf8 paint.py [sheet names] [clean] [worn]. Diagnostic station: white laminate board, cream housings gone yellow, black dial, rubber cords, nylon cuff."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'BenchScale/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'scale_paint','exec'))
HX=(240.,312.)
def black_(p,w,base=(37,37,38),rough=.46,relief=9.):
 c,r,m,h,s=plastic(p,w,base,rough,relief=relief)
 if w:q=soil(p);k=sat(p.crest*(.7+.5*q.cloud));c=mix(c,.5*k,(112,110,104));k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.55*k,(112,104,87));r=r+.1*k;k=sat(.15+.4*q.film);c=mix(c,.24*k,(112,105,92));r=r+.09*k
 return c,sat(r),m,h,s
def board(p,w):
 a=n(p.S('Plastic013B','Roughness',5,3));c=full(p,(205,205,198))*(1+.008*a)[...,None];r=.38+.03*a;m=np.zeros(p.shape,'f');h=np.full(p.shape,.5,'f')+.004*a;s=p.slope('Plastic013B',5,5.,3);x,z=p.x,p.z;fr=step(-p.N[...,1],.8,.95)
 # engraved-look card screwed on by nobody: a plain sticker of the infirmary
 im=Image.new('RGB',(1240,560),(38,70,112));d=ImageDraw.Draw(im);WH=(214,214,206);d.rounded_rectangle((18,18,1222,542),radius=30,outline=WH,width=8);d.text((620,120),'EXAM ROOM 1',font=A_(128),fill=WH,anchor='mm');d.line((90,204,1150,204),fill=WH,width=6)
 for i,t in enumerate(('RETURN INSTRUMENTS TO CRADLE','TURN POWER OFF AFTER USE','STILWATER MEMORIAL HOSPITAL')):d.text((620,276+i*92),t,font=A_(62 if i<2 else 52),fill=WH,anchor='mm')
 th=np.radians(-.9);X,Z=x-2,z-40;X,Z=X*np.cos(th)+Z*np.sin(th),-X*np.sin(th)+Z*np.cos(th);c,r,m,h,s,t,e=lab(p,c,r,m,h,s,im,62.,28.,X,Z,fr,.30)
 if not w:return c,sat(r),m,h,s
 q=soil(p);f=cl(p,.7,81);f2=cl(p,3.,22);f8=cl(p,8.,23);K=1-t;c=c*(1+.03*q.cloud+.025*f)[...,None];c=c*(1-(sat(.4+.4*f))[...,None]*np.array([.0,.015,.07],'f'))
 k=t*sat(.3+.4*q.film);c=mix(c,.35*k,(120,118,106));r=r+.16*k;k=ga(e-.4,.6)*fr;c=mix(c,.5*k,(122,112,92));k=step(-X+Z-42.6+.8*f2,-.4,.4)*t;c=mix(c,.92*k,(190,187,176));k=arcs(p,X,Z,3,20,31,14,(4,24),(.1,.35),.4)*t;c=mix(c,.6*k,(176,184,192))
 # swinging cords and handles have drawn grey arcs, hands have greased the bare places
 g=np.random.default_rng(5);A=np.zeros(p.shape,'f')
 for i in range(46):
  X0=HX[i%2]+g.normal(-10,16);R=g.uniform(95,205);W_=g.uniform(.35,1.5);aa=np.arctan2(x-X0,175-z);k=ga(np.hypot(x-X0,z-175)-R,W_)*np.exp(-((aa-g.normal(0,.16))/g.uniform(.08,.3))**4);A=np.maximum(A,k*g.uniform(.25,1.))
 k=A*fr*sat(.45+.4*f2);c=mix(c,.52*k,(98,96,90));r=r+.05*k
 k=(ga(np.hypot(x-276,(z-60)*.8),84)+.8*ga(np.hypot(x+318,(z-62)*1.2),70)+.6*ga(np.hypot(x+205,z-40),40))*fr*sat(.35+.45*f+.2*f2);c=mix(c,.30*k,(126,118,101));r=r-.06*k
 # shadow line of dust around everything that is screwed to it
 bx=np.maximum(np.maximum(45-x,x-350),np.maximum(175-z,z-287));ga_=np.maximum(np.abs(x+308)-36,np.abs(z-214)-46);pl=np.maximum(np.abs(x+110)-32,np.abs(z-226)-23);ed=np.minimum.reduce([np.where(q_>0,q_,99.) for q_ in(bx,ga_,pl)]);k=np.exp(-ed/2.6)*fr*sat(.5+.5*q.film);c=mix(c,.62*k,(112,102,82));r=r+.12*k
 k=np.exp(-ed/16)*fr*(z<175)*(x>40)*sat(.3+.5*f2);c=mix(c,.22*k,(128,120,103))
 # square of old tape and its pencil line, two unused holes with brown dust runs
 e1=np.maximum(np.abs(x-378)-15,np.abs(z-262)-22)+.6*f2;k=(step(e1,.6,-.6)*.4+.8*ga(e1,.7))*fr;c=mix(c,.42*k,(160,142,102));r=r+.16*k*sat(.5+f8)
 k=ga(z-171-.012*(x+0),.22)*((x>30)*(x<44)+(x>352)*(x<402)+(x>-72)*(x<-40))*fr*sat(.6+.5*f8);c=mix(c,.55*k,(92,92,94))
 for x0,z0 in((372,214),(372,128)):d_=np.hypot(x-x0,z-z0);k=np.exp(-np.maximum(d_-2.4,0)/1.6)*fr+.45*np.exp(-((x-x0+.6*f2)/1.7)**2)*(z<z0)*np.exp(-(z0-z)/15)*fr;c=mix(c,.7*sat(k),(116,86,56))
 for x0,z0 in((-389,22),(389,22),(-389,320),(389,320)):k=ga(np.hypot(x-x0,z-z0)-7.3,1.1)*fr;c=mix(c,.5*k,(120,108,84))
 k=arcs(p,x,z-171,15,70,390,150,(14,130),(.15,.7),.12)*fr*K;c=mix(c,.42*k,(158,155,146));h=h-.05*k
 k=fr*np.exp(-np.maximum(342-z,0)/5)*sat(.5+.5*q.film);c=mix(c,.5*k,(130,121,102));r=r+.16*k;k=sat(p.crest*(.4+.6*q.cloud));c=mix(c,.45*k,(150,136,110))
 for x0,l in((-250,46),(120,30),(-60,64)):t_=170-z if x0!=120 else 172-z;k=np.exp(-((x-x0-.8*np.sin(z*.12))/2.)**2)*step(t_,l,l-8)*step(t_,0,4)*fr;c=mix(c,.24*k,(146,120,80))
 return c,sat(r),m,h,s
def band(p,w):
 c,r,m,h,s=plastic(p,w,(196,194,183),.42,relief=5.);seam=ga(p.x-118,.5)*(p.z<4);c=mix(c,.7*seam,(92,82,64));h=h-.1*seam
 if w:q=soil(p);k=step(p.N[...,2],.6,.9)*sat(.55+.45*q.film);c=mix(c,.7*k,(128,119,101));r=r+.2*k;k=sat(p.crest*(.6+.6*q.cloud));c=mix(c,.55*k,(126,104,74));k=np.exp(-np.maximum(-p.y-3,0)/3)*sat(.4+.5*q.film);c=mix(c,.4*k,(118,109,90))
 return c,sat(r),m,h,s
def cap(p,w):
 c,r,m,h,s=plastic(p,w,(198,196,186),.38,relief=4.)
 if w:q=soil(p);k=sat(p.crease);c=mix(c,.6*k,(110,99,78));k=sat(.2+.4*q.film);c=mix(c,.2*k,(136,126,104))
 return c,sat(r),m,h,s
def cream(p,w):
 c,r,m,h,s=mould(p,w,(196,192,177),12.);x,y,z=p.x,p.y,p.z;N=p.N;k0=p.key.split('/')[0];box_=k0 in('transformer','box');fr=step(-N[...,1],.55,.75);X,Z=x-122.5,z-175
 if box_:
  # name on the lower front, groove along the ridge, seam behind
  im,d,P,f=sheet_im(160,60,22);d.text(P(74,-13),'BLUE2',font=font('ariblk.ttf',int(8.*22)),fill=255,anchor='rm');d.text(P(74,-21),'767 SERIES TRANSFORMER',font=f(2.7),fill=255,anchor='rm')
  a=lay(p,im,160,60,X,Z-28)*fr*(x<199)*(z<231)
  if w:a=a*(1-.8*step(cl(p,3.,22)+.5*cl(p,9.,23),.85,1.3))
  c=mix(c,.88*a,(48,58,70));g=ga(z-(ZB_+57.9),.45)*fr*(x<199.4)*(k0=='transformer');h=h-.16*g;c=mix(c,.45*g,(92,87,72));g=ga(y+30,.35)*(np.abs(N[...,1])<.3)*(k0=='transformer');h=h-.14*g;c=mix(c,.5*g,(88,82,68))
  # check sticker on the sloped upper face, pen number between the cradles
  im=Image.new('RGB',(920,400),(178,182,178));d=ImageDraw.Draw(im);B_=(28,36,60);d.rectangle((0,0,920,112),fill=B_);d.text((460,58),'APPROVED FOR USE',font=A_(76),fill=(206,208,202),anchor='mm');d.text((40,184),'INF. BIOMED',font=A_(60),fill=B_,anchor='lm');d.text((880,184),'NO. 3167',font=A_(60),fill=B_,anchor='rm')
  for i,(t,v) in enumerate((('DATE','2-14-05'),('DUE','2-06'))):d.text((40+i*450,316),t,font=A_(52),fill=B_,anchor='lm');d.line((190+i*430,350,440+i*430,350),fill=B_,width=5);d.text((204+i*430,308),v,font=font('segoesc.ttf',74),fill=(30,32,82),anchor='lm')
  sl=np.hypot(14.5,52);v=((-y-92.5)*-14.5+(z-ZB_-60)*52)/sl;c,r,m,h,s,t,e=lab(p,c,r,m,h,s,im,46.,20.,x-88,v-31,step(N[...,2],.15,.25)*(N[...,2]<.6)*(x<198)*(k0=='transformer'),.30)
  im=Image.new('L',(700,320),0);ImageDraw.Draw(im).text((350,160),'3167',font=font('segoescb.ttf',230),fill=255,anchor='mm');a=stamp(p,im,34.,15.,np.clip(x-(276-17),0,34),np.clip(z-(ZB_+76),0,15))/255*fr*(z>ZB_+72)*(x>201)*(k0=='transformer');a=a*sat(.85-.5*step(cl(p,3.,22),.2,.9)) if w else a;c=mix(c,.75*a,(44,46,66))
 else:t=np.zeros(p.shape,'f');e=t+9
 if not w:return c,sat(r),m,h,s
 q=soil(p);f=cl(p,1.2,81);f2=cl(p,3.,22);f8=cl(p,8.,23);up=step(N[...,2],.8,.95);K=1-t;c=c*(1+.04*q.cloud+.03*f)[...,None]
 ye=(.55*sat(.5+.4*f)+.55*ga(x-46,34)*box_+.3*up)*K;c=c*(1-ye[...,None]*np.array([-.02,.03,.20],'f'))
 k=t*sat(.3+.4*q.film);c=mix(c,.4*k,(140,130,100));k=ga(e-.35,.5);c=mix(c,.5*k,(112,102,80));xx=(x-88)+(v-31) if box_ else x*0;k=step(xx-31+.8*f2,-.3,.3)*t;c=mix(c,.9*k,(166,163,150))
 k=up*sat(.3+.45*q.film+.2*f2);c=mix(c,.5*k,(140,131,111));r=r+.18*k
 k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.62*k,(96,86,66));r=r+.12*k;k=sat(p.crest*(.35+.5*q.cloud+.3*f2));c=mix(c,.4*k,(132,120,96))
 if box_:
  # handles have rubbed the cradles grey-brown, fingers the switch, trolleys the lower edge
  d_=np.minimum(np.hypot(x-HX[0],y+76),np.hypot(x-HX[1],y+76));k=np.exp(-np.maximum(d_-11.4,0)/3.2)*(np.abs(z-ZB_-57)<13)*(k0=='rail')*sat(.55+.5*f2);c=mix(c,.72*k,(74,68,58));r=r-.10*k
  k=ga(np.hypot(x-166,(z-ZB_-74)*1.2)-10,15)*fr*(x<199)*sat(.45+.45*q.film);c=mix(c,.42*k,(112,101,80));r=r-.08*k
  k=arcs(p,x-196,z-ZB_-10,9,90,156,14,(16,90),(.3,1.6),.04)*fr;c=mix(c,.6*k,(66,64,62));k=arcs(p,x-196,z-ZB_-40,19,50,156,48,(8,60),(.12,.5),.3)*fr;c=mix(c,.5*k,(154,146,126));h=h-.05*k
  for x0,l in((62,34),(330,40)):k=np.exp(-((x-x0-.7*np.sin(z*.2))/1.7)**2)*step(z-ZB_,56-l,60-l)*(z<ZB_+56)*fr;c=mix(c,.34*k,(140,108,66))
 else:
  X,Z=x+308,z-214;k=(ga(np.hypot(X-80,Z+82),30)+ga(np.hypot(X+84,Z+20),26))*sat(.4+.5*f2);c=mix(c,.38*k,(112,101,80));r=r-.06*k;k=arcs(p,X,Z,9,40,90,90,(4,30),(.15,.8),.6);c=mix(c,.5*k,(96,92,84));h=h-.05*k
 return c,sat(r),m,h,s
ZB_=175.
def _dial():
 k=20;W_=156;im=Image.new('RGB',(W_*k,W_*k),(24,25,27));d=ImageDraw.Draw(im);c=W_*k/2;WH=(214,214,206)
 def at(v,r):a=np.radians(-90-1.125*v);return c+r*k*np.cos(a),c-r*k*np.sin(a)
 for v in range(0,301,2):L_=v%10==0;d.line((*at(v,64.6),*at(v,72.4 if L_ else 69.4)),fill=WH,width=int(k*(.62 if L_ else .36)))
 for v in range(20,301,20):d.text(at(v,56.4),str(v),font=A_(int(8.2*k)),fill=WH,anchor='mm')
 d.text((c,c-34*k),'BLUE2',font=font('ariblk.ttf',int(8.*k)),fill=WH,anchor='mm')
 for i,(t,q) in enumerate((('JEWEL MOVEMENT',2.7),('SER. 0412-884',2.2))):d.text((c,c+(17+i*4)*k),t,font=A_(int(q*k)),fill=WH,anchor='mm')
 d.text((c-9*k,c+47*k),'mm',font=A_(int(3.4*k)),fill=WH,anchor='mm');d.text((c+9*k,c+47*k),'Hg',font=A_(int(3.4*k)),fill=WH,anchor='mm');d.rectangle((c-2.6*k,c+58*k,c+2.6*k,c+63*k),outline=WH,width=int(.4*k));d.text((c-70*k,c+72*k),'MADE IN U.S.A.',font=A_(int(2.6*k)),fill=WH,anchor='lm')
 for sx in(-1,1):d.ellipse((c+sx*27*k-1.3*k,c-1.3*k,c+sx*27*k+1.3*k,c+1.3*k),fill=(96,96,92),outline=(12,12,12),width=6)
 return im
_di=_dial();_tg=np.radians(-.8)
def gface(p):X,Z=p.x+308,p.z-214;return X*np.cos(_tg)+Z*np.sin(_tg),-X*np.sin(_tg)+Z*np.cos(_tg)
def dial(p,w):
 u,v=gface(p);c=stamp(p,_di,156.,156.,np.clip(u+78,0,156),np.clip(v+78,0,156));a=n(p.S('SurfaceImperfections014',k=3,i=3));r=.62+.03*a;h=np.full(p.shape,.5,'f')+.006*a;s=p.slope('Plastic013B',6,3.,4)
 if w:q=soil(p);e=np.maximum(np.abs(u),np.abs(v))-78;k=np.exp(e/3.4)*sat(.45+.5*q.film);c=mix(c,.5*k,(104,97,82));k=sat(.10+.25*q.film)*(1+.8*(v<-50));c=mix(c,.24*k,(112,106,92));c=mix(c,.10,(150,128,84))
 return c,sat(r),np.zeros(p.shape,'f'),h,s
def needle(p,w):
 u,v=gface(p);a=np.radians(1.6);u,v=u*np.cos(a)+v*np.sin(a),-u*np.sin(a)+v*np.cos(a);o=step(v,7.,6.);c=mix(full(p,(34,34,35)),o,(214,88,34));wd=np.interp(v,(8,46),(1.6,3.6));k=step(np.abs(u),wd-.75,wd-.5)*(v>8);c=mix(c,k,(206,206,198));r=np.full(p.shape,.5,'f')
 if w:c=mix(c,.10+.0*u,(150,132,96))
 return c,r,np.zeros(p.shape,'f'),np.full(p.shape,.5,'f'),np.zeros((*p.shape,2),'f')
def glass(p,w):
 u,v=gface(p);c=full(p,(196,200,196));r=np.full(p.shape,.06,'f');al=np.full(p.shape,.045,'f');h=.5+.004*n(p.S('Fingerprints002',k=16,i=7))
 if w:
  q=soil(p);k=arcs(p,u,v,9,46,78,78,(5,60),(.06,.22),.5);al=al+.34*k;k=arcs(p,u-40,v+40,29,30,34,30,(3,14),(.05,.12),.9);al=al+.3*k;e=np.maximum(np.abs(u),np.abs(v))-78;k=np.exp(np.minimum(e,0)/2.4)*sat(.4+.5*q.film);al=al+.45*k;c=mix(c,k,(128,118,98));k=sat(p.S('Fingerprints002',k=16,i=7))*(ga(np.hypot(u-46,v-44),22)+ga(np.hypot(u+52,v+30),16));r=r+.3*k;al=al+.10*k;k=sat(p.S('SurfaceImperfections013',k=2.,i=5)-.2);r=r+.16*k;al=al+.05*k
 return c,sat(r),np.zeros(p.shape,'f'),h,np.zeros((*p.shape,2),'f'),sat(al)
def black(p,w):
 k0=p.key.split('/')[0];hd=k0.startswith(('ear','eye'));c,r,m,h,s=black_(p,w,(39,40,42) if hd else (36,36,36),.40 if hd else .48,11. if hd else 6.);x,z=p.x,p.z
 if k0=='switch':
  im=Image.new('L',(480,480),0);ImageDraw.Draw(im).ellipse((130,130,350,350),outline=255,width=44);sl=np.hypot(14.5,52);v=((-p.y-92.5)*-14.5+(z-ZB_-60)*52)/sl-15;t=stamp(p,im,10.,10.,np.clip(x-160.1+5,0,10),np.clip(v+5,0,10))/255*(np.abs(x-160.1)<4.9)*(np.abs(v)<4.9);c=mix(c,.85*t,(204,204,196));h=h-.1*t
 if k0=='eye_head':
  im,d,P,f=sheet_im(34,70,30);d.text(P(0,-29.5),'BLUE2',font=f(3.2),fill=255,anchor='mm');a=np.radians(-14);u=(x-312)/np.cos(a);t=lay(p,im,34,70,u,z-309)*(p.N[...,1]<-.8);c=mix(c,.8*t,(176,176,168));g=ga(np.abs(-p.y-76)-8.4,.01)*0;h=h+g
 if w and hd:
  q=soil(p);f2=cl(p,2.,22);k=arcs(p,x,z-300,15,70,90,40,(3,26),(.08,.4),.6);c=mix(c,.55*k,(132,131,126));h=h-.05*k;k=ga(z-324,16)*(k0=='eye_head')*sat(.5+.4*f2);r=r+.16*k;c=mix(c,.16*k,(120,112,96)) # skin grease at the brow
  k=sat(p.crest*(.9+.5*q.cloud));r=r-.08*k
 return c,sat(r),m,h,s
def rubber(p,w):return rubberlike(p,w,(46,46,47))
def grip(p,w):
 c,r,m,h,s=black_(p,w,(35,35,36),.44,6.);x0=np.where(p.x<276,HX[0],HX[1]);a=np.arctan2(p.y+76,p.x-x0);R=np.hypot(p.y+76,p.x-x0);on=(p.z>97)*(p.z<191)*step(R,9.5,10.2);g=np.sin(a*30);h=h+.16*g*on;c=c*(1+.14*g*on)[...,None];e=(ga(p.z-95.5,.6)+ga(p.z-192.5,.6));h=h-.2*e
 if w:q=soil(p);k=on*sat(.5-.6*g)*sat(.4+.5*q.film);c=mix(c,.5*k,(110,103,88));k=on*sat(.4+.6*g)*ga(p.z-150,40)*sat(.6+.4*q.cloud);r=r-.16*k;c=mix(c,.12*k,(88,86,82));k=arcs(p,p.x-x0,p.z-140,21,24,14,60,(3,24),(.12,.5),.4);c=mix(c,.5*k,(126,124,118))
 return c,sat(r),m,h,s
def knurl(p,w):
 c,r,m,h,s=black_(p,w,(36,36,37),.42,5.);k0=p.key.split('/')[0]
 if k0.startswith('dimmer'):
  x0=np.where(p.x<276,HX[0],HX[1]);a=np.arctan2(p.y+76,p.x-x0);on=(p.z>245)*(p.z<258)*(np.abs(p.N[...,2])<.4);g=np.sin(a*36);h=h+.26*g*on;c=c*(1+.22*g*on)[...,None]
  t=ga(((a+pi/2+.5+pi)%(2*pi)-pi)*13.9,.6)*(np.abs(p.z-251.5)<4.5)*on;c=mix(c,.85*t,(198,198,190))
  if w:q=soil(p);k=on*sat(-.2-.8*g)*sat(.5+.5*q.film);c=mix(c,.6*k,(116,107,88))
 elif k0=='side_wheel':g=np.sin(2*pi*p.gu/1.7)*(np.abs(p.N[...,0])<.5);h=h+.24*g;c=c*(1+.2*g)[...,None]
 else:
  a=np.radians(-14);u,v=(p.x-312)/np.cos(a),p.z-294;R=np.hypot(u,v);an=np.arctan2(v,u);k=0*R
  for i in range(5):t=pi/2+i*2*pi/5;k=np.maximum(k,step(np.hypot(u-5.1*np.cos(t),v-5.1*np.sin(t)),1.15 if i else 1.5,.9))
  k=k*(p.N[...,1]<-.7);c=mix(c,.8*k,(188,188,180));g=np.sin(an*30)*(R>7.9);h=h+.2*g
 return c,sat(r),m,h,s
def chrome(p,w):
 c,r,m,h,s=metal(p,w,(174,175,175),'Metal049B',5.,1.6,.20,.03,.25,0.,.5);k0=p.key.split('/')[0]
 if w:
  q=soil(p);f2=cl(p,2.,22);k=sat(.12+.4*q.film);c=mix(c,.4*k,(118,108,90));r=r+.16*k;m=m*(1-.25*k);k=sat(p.crease)*.8;c=mix(c,.7*k,(58,51,40));m=m*(1-.6*k)
  if k0.startswith('shank'):k=(ga(p.z-ZB_-47,2.4)+ga(p.z-ZB_-67,2.))*sat(.5+.5*f2);c=mix(c,.5*k,(104,99,90));r=r+.18*k;k=.5+.5*np.sin(p.z*5.2+1.5*f2);r=r+.05*k;k=step(spots(p,9,1.1,.12),0,.4);c=mix(c,.8*k,(104,68,42));m=m*(1-.8*k)
  if k0.startswith('valve_wheel'):g=np.sin(2*pi*p.gu/1.5)*(np.abs(p.N[...,1])<.5);h=h+.2*g
 return c,sat(r),sat(m),h,s
def cone(p,w):
 c,r,m,h,s=plastic(p,w,(112,116,120),.36,relief=3.)
 if w:q=soil(p);k=sat(.2+.4*q.film);c=mix(c,.25*k,(128,118,96))
 return c,sat(r),m,h,s
def lens(p,w):
 c=full(p,(20,22,26));r=np.full(p.shape,.09,'f');h=.5+.004*n(p.S('Fingerprints002',k=16,i=7))
 v=p.z-301;c=mix(c,.35*step(v,-10,14),(70,78,88))
 if w:k=sat(p.S('Fingerprints002',k=14,i=7))*.9;r=r+.3*k;c=mix(c,.16*k,(130,128,120));k=sat(p.crease)*.9;c=mix(c,.6*k,(104,96,80));r=r+.4*k
 return c,sat(r),np.zeros(p.shape,'f'),h,np.zeros((*p.shape,2),'f')
def window(p,w):
 im=Image.new('RGB',(640,420),(26,44,30));d=ImageDraw.Draw(im);d.text((320,214),'0',font=A_(330),fill=(136,214,140),anchor='mm');a=np.radians(-14);u=(p.x-312)/np.cos(a);c=stamp(p,im,6.4,4.2,np.clip(u+3.2,0,6.4),np.clip(p.z-305.4+2.1,0,4.2));return c,np.full(p.shape,.16,'f'),np.zeros(p.shape,'f'),np.full(p.shape,.5,'f'),np.zeros((*p.shape,2),'f')
def cord(p,w):
 c,r,m,h,s=rubberlike(p,w,(43,43,44));q=soil(p);k0=p.key.split('/')[0]
 if w:
  f2=cl(p,2.,22);k=sat(.25+.5*q.film+.25*f2);c=mix(c,.26*k,(112,108,99));k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.5*k,(116,108,91))
  if k0.startswith('relief11') or k0.startswith('relief01'):k=ga(p.z-52-1.1*f2,.8)*(f2>-.2);c=mix(c,.85*k,(172,166,150));h=h-.4*k # cracked cover, pale core
  if k0.startswith(('gauge_hose','cuff_hose','bulb_hose')):k=arcs(p,p.x+p.y,p.z-150,25,40,260,150,(3,20),(.2,.9),1.);c=mix(c,.45*k,(118,115,107))
 return c,sat(r),m,h,s
def coil(p,w):
 c,r,m,h,s=rubberlike(p,w,(45,45,46))
 if w:q=soil(p);f2=cl(p,2.,22);f=cl(p,.8,81);k=sat(p.crease*1.2)*sat(.55+.45*q.film);c=mix(c,.55*k,(124,116,98));r=r+.1*k;k=sat(p.crest*1.2+.2)*sat(.4+.4*f2+.3*f);c=mix(c,.30*k,(104,102,97));k=ga(p.z+165,46)*sat(.4+.5*f);c=mix(c,.25*k,(134,126,108)) # the lowest bend has swept the wainscot
 return c,sat(r),m,h,s
def bulb(p,w):
 c,r,m,h,s=rubberlike(p,w,(44,44,45));X=p.x-9;Y=p.y+62;a=np.arctan2(Y,X);e=(ga(np.minimum(np.abs(a),np.abs(np.abs(a)-pi))*np.hypot(X,Y),.5));h=h+.3*e;c=mix(c,.2*e,(90,89,85))
 if w:f=cl(p,1.2,81);k=ga(np.hypot(p.z-154,(a+pi/2)*24),20)*sat(.7+.3*f);r=r-.2*k;c=mix(c,.2*k,(78,75,69));k=(1-k)*sat(.3+.4*f+.3*step(p.N[...,2],.2,.8));c=mix(c,.36*k,(122,117,105));k=arcs(p,X,p.z-150,17,24,24,50,(3,18),(.1,.4),.7);c=mix(c,.5*k,(22,21,20));h=h-.12*k
 return c,sat(r),m,h,s
def wire(p,w):
 c,r,m,h,s=paintc(p,0,(34,34,35));r=r*0+.44
 if w:
  q=soil(p);f2=cl(p,3.,22);z=p.z;c,r,m,h=chipped(p,q,c,r,m,h,1.1*p.crest*(.5+.5*q.cloud)+.9*step(z,256,262)*sat(.3+.7*f2),-.1,2.4,(140,138,132));k=(ga(z-262,5)+ga(z-134,5))*sat(p.crease*1.5)*sat(.4+.6*f2);c=mix(c,.7*k,(104,62,36));r=r+.2*k;m=m*(1-k);k=sat(-.1+.4*q.film+.8*step(p.N[...,2],.3,.8));c=mix(c,.45*k,(126,118,101));r=r+.15*k
 return c,sat(r),sat(m),h,s
def cloth(p,w):
 "Coated nylon: fine plain weave, stitched hems, creases, white print; faded on the folds and linty."
 x,y,z=p.x,p.y,p.z;k0=p.key.split('/')[0];tail=k0.startswith('cuff_tail');a=n(p.S('Fabric030','Color',5,1));b=n(p.S('Fabric030','Roughness',5,1));c=full(p,(49,55,68))*(1+.07*a)[...,None];r=.78+.03*b;m=np.zeros(p.shape,'f');hm=np.zeros(p.shape,'f');s=p.slope('Fabric030',5,13.,1);f1=n(p.S('SurfaceImperfections008',k=.5,i=41))
 hm+=.9*crease(p,1,9,60,.25,1.1)+.8*crease(p,2,7,44,1.75,.9)+.6*crease(p,3,6,30,2.5,.6)
 e=np.minimum(p.v,p.t['h']-p.v) if not tail else np.minimum(46-np.abs(x+92),np.where(y<-109,z-124,99.));u=x+z if tail else p.u
 st=np.zeros(p.shape,'f')
 for q0 in(3.,6.5):l=ga(e-q0,.42);t=step(np.sin(2*pi*(np.where(np.abs(np.abs(x+92)-46+q0)<1,z,x) if tail else p.u)/2.6),-.35,.1);st=np.maximum(st,l*t);hm-=.35*l
 hm+=.5*step(e,8.4,7.4);c=mix(c,.6*st,(96,102,114))
 if tail:
  im,d,P,f=sheet_im(92,90,22);d.text(P(0,26),'BLUE2',font=font('ariblk.ttf',int(10*22)),fill=255,anchor='mm');d.text(P(0,13),'ADULT',font=f(6.4),fill=255,anchor='mm');d.line((*P(-32,7),*P(32,7)),fill=255,width=12);d.text(P(0,1),'RANGE  29 - 42 cm',font=f(4.6),fill=255,anchor='mm');d.text(P(0,-7),'DURABLE TWO-PIECE',font=f(3.6),fill=255,anchor='mm');d.text(P(0,-12.4),'BLOOD PRESSURE CUFF',font=f(3.6),fill=255,anchor='mm');d.rectangle((*P(-12,-18),*P(12,-25)),outline=255,width=8);d.text(P(0,-21.5),'LATEX',font=f(3.8),fill=255,anchor='mm')
  t=lay(p,im,92,90,x+92.5,z-200)*(p.N[...,1]<-.4)*(y<-108);t=t*(1-.9*step(cl(p,4.,22)+.9*sat(-hm),.75,1.15)) if w else t;c=mix(c,.86*t,(198,198,190));r=r-.2*t
 else: # hook tape along the outer end of the strap
  t=step(np.abs(z-218),19,18.2)*(p.u<34)*(p.key.split('/')[-1].startswith('o'));g=np.sin(p.u*4.2)*np.sin(z*4.2);c=mix(c,.7*t,(30,32,38));c=c*(1+.3*g*t)[...,None];hm+=t*(.5+.4*g)
 h=np.clip(.5+.11*hm,0,1);s=s*1.
 if w:
  q=soil(p);f2=cl(p,2.,22);k=sat(.6*hm+.1)*sat(.5+.4*f1);c=mix(c,.34*k,(108,114,124));k=sat(p.crest*1.3)*sat(.6+.4*q.cloud);c=mix(c,.42*k,(122,126,132));k=sat(-.7*hm)*sat(.5+.5*q.film);c=mix(c,.3*k,(84,80,72))
  k=step(spots(p,31,1.5,.3),0,.5)*sat(.5+.6*f2);c=mix(c,.35*k,(142,140,134)) # lint
  if tail:R=np.hypot(x+118,(z-146)*1.1)+2.2*f2;k=(.8*ga(R-21,1.4)+.22*step(R,21,18))*(y<-100);c=mix(c,.55*k,(134,126,108));k=sat(1-e/3)*step(f2,.1,.7);c=mix(c,.55*k,(128,130,132))
  c=mix(c,.10+.10*sat(f1),(116,110,98))
 return c,sat(r),m,h.astype('f'),s
def hem(p,w):
 a=n(p.S('Fabric030','Color',5,1));c=full(p,(40,45,56))*(1+.06*a)[...,None];r=np.full(p.shape,.84,'f')
 if w:k=sat(.45+.5*cl(p,3.,22));c=mix(c,.45*k,(112,114,116))
 return c,r,np.zeros(p.shape,'f'),np.full(p.shape,.5,'f')+.02*a,p.slope('Fabric030',5,9.,1)
def green(p,w):
 sl=np.hypot(14.5,52);v=((-p.y-92.5)*-14.5+(p.z-ZB_-60)*52)/sl-15;X=p.x-171.85;bar=step(np.abs(X),.75,.55)*step(np.abs(v),2.9,2.6);e=full(p,(46,196,92))*(1.05-.35*np.minimum(np.hypot(X/7,v/6),1))[...,None];e=mix(e,.8*bar,(214,250,220));return lit(p,w,full(p,(30,92,48)),e,.2)
def warm(p,w):e=full(p,(255,226,170))*.8;return lit(p,0,full(p,(190,170,130)),e,.3)
if __name__=='__main__':run(globals())
