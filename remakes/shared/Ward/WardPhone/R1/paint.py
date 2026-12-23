"""python -X utf8 paint.py [sheet names] [clean] [worn]. Wall telephone: ash beige moulding, grey keys, chrome cradle, coil cord."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'DiagnosticStation/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'station_paint','exec'))
_ad=np.array([160.,18.5]);_ad=_ad/np.hypot(*_ad)
_F=lambda z:6+np.interp(z,(-5,9,50,86,164,206,227,241),(47.5,51.5,60,65.4,68.6,66.4,63,59))
def along_(p):Z=p.z-(26-31*_ad[0]);C=-p.y-(_F(26)+2.2-31*_ad[1]);return Z*_ad[0]+C*_ad[1],-Z*_ad[1]+C*_ad[0]
def paperlabel(p,c,r,m,h,s,im,W_,H_,X,Y,on,w,seed,rough=.40,torn=3.4,age=(150,130,90)):
 c,r,m,h,s,t,e=lab(p,c,r,m,h,s,im,W_,H_,X,Y,on,rough)
 if w:
  q=soil(p);f=cl(p,6.,seed);f2=cl(p,2.5,22);k=t*sat(.25+.45*q.film);c=mix(c,.34*k,age);k=np.exp(np.minimum(e,0)/1.6)*t*sat(.4+.5*f2);c=mix(c,.45*k,(104,90,64));k=ga(e-.3,.45)*on;c=mix(c,.55*k,(92,82,62))
  for sx,sy,tt in((1,1,torn),(-1,-1,torn*.6)):k=step(sx*X+sy*Y-(W_+H_)/2+tt+.7*f,-.3,.3)*t;c=mix(c,.92*k,(176,168,146));r=r+.2*k
  k=arcs(p,X,Y,seed,12,W_/2,H_/2,(3,W_*.4),(.08,.35),.5)*t;c=mix(c,.7*k,(186,178,156))
 return c,r,m,h,s,t
def beige(p,w):
 c,r,m,h,s=mould(p,w,(192,187,173),5.);r=r-.10;x,z,C=p.x,p.z,-p.y;N=p.N;k0=p.key.split('/')[0];hs=k0=='handset';cp=k0.endswith('_cap');fr=step(-N[...,1],.75,.9)*(k0=='case')*(C>40);a,nn_=along_(p);t=np.zeros(p.shape,'f')
 if k0=='case':
  im,d,P,f=sheet_im(60,24,40);d.text(P(0,-7.6),'Superphone',font=font('arialbi.ttf',int(3.8*40)),fill=255,anchor='mm');q_=lay(p,im,60,24,x,z-66.5)*fr;h=h+.22*q_;c=mix(c,.16*q_,(150,142,122))
  e=np.maximum(np.abs(x)-30,np.abs(z-66.5)-10.5);k=step(e,.25,-.25)*fr;h=h-.55*k;k=ga(e+.3,.45)*fr;c=mix(c,(.6 if w else .35)*k,(96,86,66)) # sunk frame round the number card
 if hs:
  im=Image.new('RGB',(2200,420),(206,200,182));d=ImageDraw.Draw(im);O_=(178,86,34);d.rectangle((0,0,640,420),fill=O_);d.rectangle((1640,0,2200,420),fill=O_);WH=(214,206,186)
  for i in range(3):d.polygon([(660+i*34,420),(720+i*34,0),(738+i*34,0),(678+i*34,420)],fill=O_)
  d.text((320,120),'INFIRMARY',font=A_(92),fill=WH,anchor='mm');d.text((320,250),'EXT. 241',font=A_(104),fill=WH,anchor='mm');d.text((1200,130),'STAFF PHONE',font=A_(112),fill=O_,anchor='mm');d.text((1200,250),'DIAL 9 FOR AN',font=A_(78),fill=O_,anchor='mm');d.text((1200,350),'OUTSIDE LINE',font=A_(78),fill=O_,anchor='mm');d.text((1920,130),'KEEP IT',font=A_(84),fill=WH,anchor='mm');d.text((1920,250),'SHORT',font=A_(104),fill=WH,anchor='mm')
  on=(nn_>52)*step(nn_,54,57);c,r,m,h,s,t=paperlabel(p,c,r,m,h,s,im,112.,21.,a-111,-x+.4,on,w,44,torn=5.)
  g=(np.abs(x)<7.4)*(np.abs(a-111)<15)*(nn_<41);e=np.maximum(np.abs(np.abs(x)-0)-7,np.abs(a-111)-14);h=h-.22*g*ga(e+.4,.4)
  im,d,P,f=sheet_im(28,14,40);d.text(P(0,2.6),'Superphone',font=f(3.4),fill=255,anchor='mm');d.text(P(0,-2.6),'G3A  11-77',font=f(2.8),fill=255,anchor='mm');q_=lay(p,im,28,14,a-111,x)*g;h=h+.2*q_;c=mix(c,.14*q_,(146,138,118))
 if cp:
  mo=k0=='mouth_cap';R=np.hypot(x,a-(31 if mo else 195));on=(nn_<6);H_=np.zeros(p.shape,'f');pts=[(0,0)]+[(5.2*np.cos(q),5.2*np.sin(q)) for q in np.arange(6)*pi/3]
  if mo:pts+=[(10.*np.cos(q),10.*np.sin(q)) for q in np.arange(12)*pi/6+.2]+[(14.8*np.cos(q),14.8*np.sin(q)) for q in np.arange(18)*pi/9]
  else:pts=[(0,0)]+[(4.*np.cos(q),4.*np.sin(q)) for q in np.arange(6)*pi/3]
  for u_,v_ in pts:H_=np.maximum(H_,step(np.hypot(x-u_,a-(31 if mo else 195)-v_),1.25,.95))
  H_=H_*on;c=mix(c,.95*H_,(16,15,13));h=h-.5*H_;r=r+.3*H_
 if not w:return c,sat(r),m,h,s
 q=soil(p);f=cl(p,1.2,81);f2=cl(p,3.,22);f8=cl(p,8.,23);K=1-t;c=c*(1+.035*q.cloud+.03*f)[...,None]
 ye=sat(.35+.4*f+.35*step(z,150,236)+.3*step(x,20,56))*K;c=c*(1-.8*ye[...,None]*np.array([-.02,.04,.16],'f'))
 k=sat(p.crest*(.35+.5*q.cloud+.3*f2))*K;c=mix(c,.4*k,(150,136,108));k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.62*k,(88,76,56));r=r+.12*k
 k=step(N[...,2],.7,.95)*sat(.35+.45*q.film+.2*f2);c=mix(c,.42*k,(140,129,106));r=r+.18*k
 if k0=='case':
  k=(ga(np.maximum(np.abs(x)-28,np.abs(z-125)-38),7)+.6*(np.maximum(np.abs(x)-28,np.abs(z-125)-38)<0))*fr*sat(.4+.45*q.film);c=mix(c,.34*k,(112,99,76));r=r-.08*k
  k=arcs(p,x-0,z-187,45,44,56,40,(6,40),(.15,.6),.3)*fr*K;c=mix(c,.55*k,(120,112,98));h=h-.05*k;k=arcs(p,x,z-26,46,60,54,40,(6,44),(.15,.7),.2)*fr*K;c=mix(c,.5*k,(110,102,86))
  g=np.random.default_rng(6);sd=step(np.abs(N[...,0]),.7,.9)
  for z0,c0,th,L_,co in((158,34,.5,7,0),(153,38,.62,9,0),(150,33,-.35,4,0),(141,44,1.1,5,1),(163,47,.2,3.4,0),(136,30,.75,6,1)): # ballpoint strokes on the side under the cradle
   u_=(z-z0)*np.cos(th)+(C-c0)*np.sin(th);v_=-(z-z0)*np.sin(th)+(C-c0)*np.cos(th)+.5*np.sin(u_*.33+z0);k=ga(v_,.17)*(np.abs(u_)<L_)*sd*(x<0)*sat(.55+.4*f);c=mix(c,.5*k,(62,66,110) if co else (66,66,70))
  k=arcs(p,z-100,C-34,47,46,120,30,(6,60),(.15,.9),.05)*sd;c=mix(c,.45*k,(132,122,102));h=h-.05*k;k=np.exp(-np.maximum(C-6,0)/4)*sat(.4+.5*q.film)*(1-fr);c=mix(c,.5*k,(108,97,75))
  cr=ga(x-24-1.8*np.sin(z*.5)-.15*z,.22)*(z<17)*(z>-1)*(C>10);c=mix(c,.85*cr,(62,54,42));h=h-.3*cr # crack from the cover screw
 if hs:
  hd=ga(a-111,44)*sat(.55+.35*f2);r=r-.14*hd*K;c=mix(c,.18*hd*K,(150,132,100));k=arcs(p,x,a-111,48,60,22,100,(4,34),(.12,.5),1.5)*K;c=mix(c,.5*k,(120,111,94));h=h-.05*k;d_=np.maximum(np.abs(np.abs(x)-31),0);k=ga(a-190,6)*sat(np.abs(N[...,0])*1.3-.4)*sat(.5+.5*f2);c=mix(c,.55*k,(116,110,100))
 if cp:k=step(np.hypot(x,a-(31 if k0=='mouth_cap' else 195)),20,8)*(nn_<6)*sat(.4+.4*f);c=mix(c,.4*k,(120,104,78));r=r+.12*k
 return c,sat(r),m,h,s
def _keys():
 k=40;im=Image.new('L',(56*k,76*k),0);d=ImageDraw.Draw(im);T=(('','1'),('ABC','2'),('DEF','3'),('GHI','4'),('JKL','5'),('MNO','6'),('PRS','7'),('TUV','8'),('WXY','9'),('','*'),('OPER','0'),('','#'))
 for i,(l,n_) in enumerate(T):
  x=28*k+(-18,0,18)[i%3]*k;y=(38-(153.,134.4,115.8,97.2)[i//3]+125-.3+.6)*k
  if l:d.text((x,y-2.4*k),l,font=A_(int((2.7 if len(l)<4 else 2.2)*k)),fill=255,anchor='mm');d.text((x,y+1.5*k),n_,font=A_(int(5.2*k)),fill=255,anchor='mm')
  elif n_=='*':
   for q in range(3):a=q*pi/3+pi/6;d.line((x-2.8*k*np.cos(a),y-2.8*k*np.sin(a),x+2.8*k*np.cos(a),y+2.8*k*np.sin(a)),fill=255,width=int(.7*k))
  else:d.text((x,y),n_,font=A_(int((6.2 if n_=='#' else 5.6)*k)),fill=255,anchor='mm')
 return im
_ki=_keys()
def key(p,w):
 c,r,m,h,s=black_(p,w,(78,82,83),.46,7.);x,z=p.x,p.z;f2=cl(p,1.6,22);on=step(-p.N[...,1],.9,.97);t=stamp(p,_ki,56.,76.,np.clip(x+28,0,56),np.clip(z-125+38,0,76))/255*on
 if w:
  hot=np.zeros(p.shape,'f')
  for a,b in((0,153.),(0,134.4),(0,97.2)):hot=np.maximum(hot,ga(np.hypot(x-a,(z-b)),5.5))
  t=t*(1-.55*hot*step(f2,.2,.9));r=r-.16*on*(.5+.5*hot);q=soil(p);k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.4*k,(120,108,84));c=mix(c,.14*hot*on,(120,118,108))
 c=mix(c,.9*t,(206,206,198));h=h+.05*t;return c,sat(r),m,h,s
def card(p,w):
 im=Image.new('RGB',(1530,420),(212,206,184));d=ImageDraw.Draw(im);d.text((765,132),'INFIRMARY',font=font('courbd.ttf',150),fill=(36,34,42),anchor='mm');d.text((765,292),'EXT. 241',font=font('courbd.ttf',150),fill=(36,34,42),anchor='mm');X,Y=p.x,p.z-68.6;c=stamp(p,im,51.,14.,np.clip(X+25.5,0,51),np.clip(Y+7,0,14));r=np.full(p.shape,.14,'f')
 if w:q=soil(p);e=np.maximum(np.abs(X)-25.5,np.abs(Y)-7);k=np.exp(np.minimum(e,1.)/1.5)*sat(.5+.5*q.film);c=mix(c,.5*k,(120,98,60));r=r+.3*k;c=mix(c,np.full(p.shape,.16,'f'),(170,138,76));k=arcs(p,X,Y,51,22,24,6,(3,26),(.06,.2),.4);c=mix(c,.4*k,(230,226,212));r=r+.25*k
 return c,sat(r),np.zeros(p.shape,'f'),.5+.004*n(p.S('Fingerprints002',k=16,i=7)),np.zeros((*p.shape,2),'f')
def clear(p,w):
 c,r,m,h,s=plastic(p,w,(188,186,172),.18,relief=2.)
 if w:q=soil(p);k=sat(.2+.5*q.film);c=mix(c,.4*k,(140,122,86));k=sat(p.crease);c=mix(c,.6*k,(86,74,54))
 return c,sat(r),m,h,s
def slotscrew(p,w):
 c,r,m,h,s=metal(p,w,(158,157,150),'Metal041A',5.,1.6,.36,.05,.4,.2,.8);sl=step(np.abs((p.x-24)*.8+(p.y+22)*.6),.55,.4)*(p.N[...,2]<-.5);c=mix(c,.9*sl,(30,27,22));h=h-.4*sl;m=m*(1-sl)
 if w:q=soil(p);k=sat(p.crease);c=mix(c,.6*k,(70,58,42))
 return c,sat(r),sat(m),h,s
def bar(p,w):
 c,r,m,h,s=black_(p,w,(70,74,76),.5,6.);C=-p.y-_F(186)-1.5;an=np.arctan2(C,p.z-188);g=np.sin(an*14)*(np.abs(p.N[...,0])<.5);h=h+.22*g;c=c*(1+.18*g)[...,None]
 if w:k=ga(p.x,14)*(C>0);r=r-.15*k;c=mix(c,.2*k,(120,120,114))
 return c,sat(r),m,h,s
def pan(p,w):
 "Pressed zinc steel back: stamped ribs, rivets, ink number. It faces the wall."
 c,r,m,h,s=metal(p,w,(158,152,122),'Metal041A',5.,2.2,.42,.06,.45,.2,.9);x,z=-p.x,p.z
 rib=np.zeros(p.shape,'f')
 for x0,z0,x1,z1 in((-34,210,34,210),(-36,64,-18,34),(36,64,18,34),(-38,150,-38,96),(38,150,38,96),(-12,30,12,30)):
  d_=np.array([x1-x0,z1-z0],float);L=np.hypot(*d_);d_/=L;u_=np.clip((x-x0)*d_[0]+(z-z0)*d_[1],0,L);rib=np.maximum(rib,ga(np.hypot(x-x0-u_*d_[0],z-z0-u_*d_[1]),2.6))
 h=h-.4*rib;c=c*(1-.12*rib)[...,None];ho=np.zeros(p.shape,'f')
 for x0,z0,R in((30,214,5),(-32,60,5),(30,218,2.6)):ho=np.maximum(ho,step(np.hypot(x-x0,z-z0),R,R-.5))
 c=mix(c,.95*ho,(14,13,12));m=m*(1-ho);im,d,P,f=sheet_im(100,40,24);d.text(P(12,8),'Superphone',font=f(6),fill=255,anchor='mm');q_=lay(p,im,100,40,x,z-190);h=h+.25*q_;c=mix(c,.2*q_,(110,104,82));im,d,P,f=sheet_im(100,40,24);d.text(P(38,6),'2554BMP',font=f(4.4),fill=255,anchor='rm');d.text(P(38,0),'77154',font=f(4.4),fill=255,anchor='rm');c=mix(c,.8*lay(p,im,100,40,x,z-150),(40,38,36))
 if w:q=soil(p);k=sat(.25+.5*q.film);c=mix(c,.35*k,(120,110,88));m=m*(1-.3*k);r=r+.12*k
 return c,sat(r),sat(m),h,s
def chrome(p,w):
 c,r,m,h,s=metal(p,w,(176,177,176),'Metal049B',5.,1.4,.14,.03,.25,0.,.4)
 if w:
  q=soil(p);f2=cl(p,2.,22);C=-p.y-_F(186);inn_=step(-p.N[...,0]*np.sign(p.x),.5,.8);k=inn_*ga(C-27,7)*sat(.6+.4*f2);c=mix(c,.4*k,(120,114,102));r=r+.2*k;k=step(spots(p,9,1.,.14),0,.4)*step(C,24,38);c=mix(c,.8*k,(104,66,40));m=m*(1-.8*k);k=sat(.1+.35*q.film);c=mix(c,.32*k,(124,114,96));r=r+.12*k;k=sat(p.crease)*.8;c=mix(c,.7*k,(56,49,38));m=m*(1-.6*k)
  k=arcs(p,p.y,p.z-186,52,24,30,12,(3,24),(.08,.3),.2);c=mix(c,.4*k,(108,106,100));r=r+.15*k
 return c,sat(r),sat(m),h,s
def _cordlike(p,w,fine):
 c,r,m,h,s=plastic(p,w,(188,180,160),.46,relief=5.)
 if w:
  q=soil(p);f=cl(p,.8,81);f2=cl(p,2.,22);k=sat(p.crease*1.3)*sat(.6+.4*q.film);c=mix(c,.66*k,(96,84,62));r=r+.12*k;k=sat(.25+.45*q.film+.3*f);c=mix(c,.34*k,(142,126,94));k=(ga(p.z+250,34)+.7*ga(p.z+150,26)*sat(.3+f2))*sat(.5+.4*f);c=mix(c,.38*k,(112,99,76));r=r-.06*k;k=sat(p.crest+.2)*sat(.3+.5*f2);c=mix(c,.2*k,(128,114,88))
 return c,sat(r),m,h,s
def cord(p,w):return _cordlike(p,w,1)
def coil(p,w):return _cordlike(p,w,0)
if __name__=='__main__':run(globals())
