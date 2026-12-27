"""python -X utf8 paint.py [sheet names] [clean] [worn]. Wall telephone: ash beige moulding, grey keys, chrome cradle, zinc steel base, coil cord."""
from math import pi
from pathlib import Path
_s=(Path.cwd().parents[1]/'DiagnosticStation/R1/paint.py').read_text(encoding='utf8');exec(compile(_s[:_s.rindex("if __name__")],'station_paint','exec'))
_F=lambda z:np.interp(z,(0,8,28,50,88,126.5,167,200,222,230),(40.8,43.,47.6,51.8,56.2,57.,54.4,47.6,41.4,39.))
P_=19.05;KX=(-P_,0.,P_);KZ=(155.,136.,117.,98.)
def along_(p):a=p.z+12.;return a,118.-.029*(184-a)+p.y # place along the handset, depth from its back
def capframe(p,mo):
 (a0,n0),(a1,n1)=((69,32.4),(1,54)) if mo else ((162.3,37.3),(222.4,53.6));a,n_=along_(p);L=np.hypot(a1-a0,n1-n0);ta,tn=(a1-a0)/L,(n1-n0)/L;oa,on=(a0+a1)/2,(n0+n1)/2;sg=1 if mo else -1
 return p.x,(a-oa)*ta+(n_-on)*tn,((a-oa)*tn-(n_-on)*ta)*sg # across, along the face, out of the seam
def paperlabel(p,c,r,m,h,s,im,W_,H_,X,Y,on,w,seed,rough=.40,torn=3.4,age=(150,130,90)):
 c,r,m,h,s,t,e=lab(p,c,r,m,h,s,im,W_,H_,X,Y,on,rough)
 if w:
  q=soil(p);f=cl(p,6.,seed);f2=cl(p,2.5,22);k=t*sat(.25+.45*q.film);c=mix(c,.34*k,age);k=np.exp(np.minimum(e,0)/1.6)*t*sat(.4+.5*f2);c=mix(c,.45*k,(104,90,64));k=ga(e-.3,.45)*on;c=mix(c,.55*k,(92,82,62))
  for sx,sy,tt in((1,1,torn),(-1,-1,torn*.6)):k=step(sx*X+sy*Y-(W_+H_)/2+tt+.7*f,-.3,.3)*t;c=mix(c,.92*k,(176,168,146));r=r+.2*k
  k=arcs(p,X,Y,seed,12,W_/2,H_/2,(3,W_*.4),(.08,.35),.5)*t;c=mix(c,.7*k,(186,178,156))
 return c,r,m,h,s,t
def beige(p,w):
 c,r,m,h,s=mould(p,w,(196,188,168),3.5);r=r-.17;x,z,C=p.x,p.z,-p.y;N=p.N;k0=p.key.split('/')[0];hs=k0=='handset';cp=k0.endswith('_cap');fr=step(-N[...,1],.75,.9)*(k0=='housing')*(C>36);a,nn_=along_(p);t=np.zeros(p.shape,'f')
 if k0=='housing':
  im,d,P,f=sheet_im(60,24,40);d.text(P(0,-6.6),'Superphone',font=font('arialbi.ttf',int(3.6*40)),fill=255,anchor='mm');q_=lay(p,im,60,24,x,z-63.9)*fr;h=h+.24*q_;c=mix(c,.16*q_,(150,142,122))
  e=np.maximum(np.abs(x)-27.75,np.abs(z-63.9)-10.75);k=ga(e,.32)*fr;h=h-.4*k;c=mix(c,(.6 if w else .35)*k,(96,86,66)) # seam of the panel that carries window and name
 if hs:
  im=Image.new('RGB',(2200,420),(206,200,182));d=ImageDraw.Draw(im);O_=(178,86,34);d.rectangle((0,0,640,420),fill=O_);d.rectangle((1640,0,2200,420),fill=O_);WH=(214,206,186)
  for i in range(3):d.polygon([(660+i*34,420),(720+i*34,0),(738+i*34,0),(678+i*34,420)],fill=O_)
  d.text((320,120),'INFIRMARY',font=A_(92),fill=WH,anchor='mm');d.text((320,250),'EXT. 241',font=A_(104),fill=WH,anchor='mm');d.text((1200,130),'STAFF PHONE',font=A_(112),fill=O_,anchor='mm');d.text((1200,250),'DIAL 9 FOR AN',font=A_(78),fill=O_,anchor='mm');d.text((1200,350),'OUTSIDE LINE',font=A_(78),fill=O_,anchor='mm');d.text((1920,130),'KEEP IT',font=A_(84),fill=WH,anchor='mm');d.text((1920,250),'SHORT',font=A_(104),fill=WH,anchor='mm')
  on=(nn_<9)*(np.abs(x)<13)*1.;c,r,m,h,s,t=paperlabel(p,c,r,m,h,s,im,112.,21.,a-106,-x,on,w,44,torn=2.2)
  g=(np.abs(x)<7.4)*(np.abs(a-112)<16)*(nn_>18);e=np.maximum(np.abs(x)-6.2,np.abs(a-112)-14.4);h=h-.22*g*ga(e,.35) # name pressed into the inner side of the grip
  im,d,P,f=sheet_im(29,13,40);d.text(P(0,2.6),'Superphone',font=f(3.4),fill=255,anchor='mm');d.text(P(0,-2.6),'HANDSET',font=f(2.8),fill=255,anchor='mm');q_=lay(p,im,29,13,a-112,x)*g;h=h+.2*q_;c=mix(c,.14*q_,(146,138,118))
 if cp:
  mo=k0=='mouth_cap';u,v,q_=capframe(p,mo);on=(np.hypot(u,v)<(21 if mo else 9));H_=np.zeros(p.shape,'f');pts=[(0,0)]
  if mo:pts+=[(5.6*np.cos(q),5.6*np.sin(q)) for q in np.arange(6)*pi/3+pi/6]+[(11.2*np.cos(q),11.2*np.sin(q)) for q in np.arange(12)*pi/6]+[(17.*np.cos(q),17.*np.sin(q)) for q in np.arange(18)*pi/9]
  else:pts+=[(4.7*np.cos(q),4.7*np.sin(q)) for q in np.arange(6)*pi/3]
  for u_,v_ in pts:H_=np.maximum(H_,step(np.hypot(u-u_,v-v_),1.3,1.05))
  H_=H_*on;c=mix(c,.95*H_,(16,15,13));h=h-.5*H_;r=r+.3*H_
 if not w:return c,sat(r),m,h,s
 q=soil(p);f=cl(p,1.2,81);f2=cl(p,3.,22);f8=cl(p,8.,23);K=1-t;c=c*(1+.02*q.cloud+.012*f)[...,None]
 ye=sat(.42+.10*f+.35*step(z,150,230)+.3*step(x,20,54))*K;c=c*(1-.8*ye[...,None]*np.array([-.02,.04,.16],'f'))
 k=sat(p.crest*(.35+.5*q.cloud+.3*f2))*K;c=mix(c,.22*k,(150,136,108));k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.62*k,(88,76,56));r=r+.12*k
 k=step(N[...,2],.7,.95)*(.12*sat(.5+.2*f2+.1*f) if hs else sat(.35+.45*q.film+.2*f2));c=mix(c,.42*k,(140,129,106));r=r+.18*k
 if k0=='housing':
  k=(ga(np.maximum(np.abs(x)-28,np.abs(z-126)-38),7)+.6*(np.maximum(np.abs(x)-28,np.abs(z-126)-38)<0))*fr*sat(.4+.45*q.film);c=mix(c,.34*k,(112,99,76));r=r-.08*k
  k=arcs(p,x-0,z-184,45,44,56,40,(6,40),(.15,.6),.3)*fr*K;c=mix(c,.55*k,(120,112,98));h=h-.05*k;k=arcs(p,x,z-22,46,60,54,40,(6,44),(.15,.7),.2)*fr*K;c=mix(c,.5*k,(110,102,86))
  # brown glue left by a strip of tape near the upper corner, as on the rose phone
  k=step(np.abs(x+38)-8.,1.,-1.)*step(np.abs(z-213)-5.5,1.,-1.)*step(cl(p,2.6,64)+.35*f,.05,.3)*fr;c=mix(c,.62*k,(152,112,62));r=r+.22*k;h=h+.05*k
  sd=step(np.abs(N[...,0]),.7,.9)
  for z0,c0,th,L_,co in((158,30,.5,7,0),(153,34,.62,9,0),(150,29,-.35,4,0),(141,40,1.1,5,1),(163,42,.2,3.4,0),(136,26,.75,6,1)): # ballpoint strokes on the side under the cradle
   u_=(z-z0)*np.cos(th)+(C-c0)*np.sin(th);v_=-(z-z0)*np.sin(th)+(C-c0)*np.cos(th)+.5*np.sin(u_*.33+z0);k=ga(v_,.17)*(np.abs(u_)<L_)*sd*(x<0)*sat(.55+.4*f);c=mix(c,.5*k,(62,66,110) if co else (66,66,70))
  k=arcs(p,z-100,C-30,47,46,120,30,(6,60),(.15,.9),.05)*sd;c=mix(c,.45*k,(132,122,102));h=h-.05*k;k=np.exp(-np.maximum(C-7.3,0)/4)*sat(.4+.5*q.film)*(1-fr);c=mix(c,.5*k,(108,97,75))
 if hs:
  q.film=np.full(p.shape,.3,'f');q.dust=.25*q.dust # dust must run on across the seams of the handset's strips
  hd=ga(a-111,44)*sat(.55+.35*f2);r=r-.14*hd*K;c=mix(c,.18*hd*K,(150,132,100));k=arcs(p,x,a-111,48,60,22,100,(4,34),(.12,.5),1.5)*K;c=mix(c,.5*k,(120,111,94));h=h-.05*k
  k=step(np.abs(N[...,0]),.5,.8)*ga(np.abs(x)-16.2,.5)*step(a,60,75)*step(a,165,150)*sat(.5+.6*q.film);c=mix(c,.5*k,(110,90,58)) # dirt along the edge of the grip
 if cp:u,v,q_=capframe(p,k0=='mouth_cap');k=step(np.hypot(u,v),24,8)*(q_>4)*sat(.4+.4*f);c=mix(c,.4*k,(120,104,78));r=r+.12*k;k=ga(np.hypot(u,v)-24.5,1.6)*(q_>8)*step(f2,.1,.7);c=mix(c,.45*k,(122,104,70))
 return c,sat(r),m,h,s
def _keys():
 k=40;im=Image.new('L',(60*k,80*k),0);d=ImageDraw.Draw(im);T=(('','1'),('ABC','2'),('DEF','3'),('GHI','4'),('JKL','5'),('MNO','6'),('PRS','7'),('TUV','8'),('WXY','9'),('','*'),('OPER','0'),('','#'))
 for i,(l,n_) in enumerate(T):
  x=30*k+KX[i%3]*k;y=(40-(KZ[i//3]-126.5)-.3)*k
  if l:d.text((x,y-2.3*k),l,font=A_(int((3.9 if len(l)<4 else 2.9)*k)),fill=255,anchor='mm')
  if n_=='*':
   for q in range(3):a=q*pi/3+pi/6;d.line((x-3.1*k*np.cos(a),y-3.1*k*np.sin(a),x+3.1*k*np.cos(a),y+3.1*k*np.sin(a)),fill=255,width=int(.62*k))
  elif n_=='#':
   for q in(-1,1):d.line((x+q*1.1*k-.3*k,y+2.7*k,x+q*1.1*k+.3*k,y-2.7*k),fill=255,width=int(.6*k));d.line((x-2.8*k,y+q*1.1*k,x+2.8*k,y+q*1.1*k),fill=255,width=int(.6*k))
  else:d.text((x,y+2.*k),n_,font=A_(int(5.4*k)),fill=255,anchor='mm')
 return im
_ki=_keys()
def key(p,w):
 c,r,m,h,s=black_(p,w,(82,87,94),.42,7.);x,z=p.x,p.z;f2=cl(p,1.6,22);on=step(-p.N[...,1],.9,.97)*(-p.y>_F(z)+3.4);t=stamp(p,_ki,60.,80.,np.clip(x+30,0,60),np.clip(z-126.5+40,0,80))/255*on
 if w:
  hot=np.zeros(p.shape,'f')
  for a,b in((0,KZ[0]),(0,KZ[1]),(0,KZ[3])):hot=np.maximum(hot,ga(np.hypot(x-a,(z-b)),5.5))
  t=t*(1-.55*hot*step(f2,.2,.9));r=r-.16*on*(.5+.5*hot);q=soil(p);k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.4*k,(120,108,84));c=mix(c,.14*hot*on,(120,118,108));k=(1-on)*(p.N[...,1]<-.6)*sat(.4+.5*q.film);c=mix(c,.4*k,(112,98,72))
 c=mix(c,.92*t,(214,212,196));h=h+.05*t;return c,sat(r),m,h,s
def card(p,w):
 im=Image.new('RGB',(1530,420),(212,206,184));d=ImageDraw.Draw(im);d.text((765,132),'INFIRMARY',font=font('courbd.ttf',150),fill=(36,34,42),anchor='mm');d.text((765,292),'EXT. 241',font=font('courbd.ttf',150),fill=(36,34,42),anchor='mm');X,Y=p.x,p.z-67.;c=stamp(p,im,51.,14.,np.clip(X+25.5,0,51),np.clip(Y*1.15+7,0,14));r=np.full(p.shape,.14,'f')
 if w:q=soil(p);e=np.maximum(np.abs(X)-25.5,np.abs(Y)-5.7);k=np.exp(np.minimum(e,1.)/1.5)*sat(.5+.5*q.film);c=mix(c,.5*k,(120,98,60));r=r+.3*k;c=mix(c,np.full(p.shape,.16,'f'),(170,138,76));k=arcs(p,X,Y,51,22,24,6,(3,26),(.06,.2),.4);c=mix(c,.4*k,(230,226,212));r=r+.25*k
 return c,sat(r),np.zeros(p.shape,'f'),.5+.004*n(p.S('Fingerprints002',k=16,i=7)),np.zeros((*p.shape,2),'f')
def clear(p,w):
 c,r,m,h,s=plastic(p,w,(188,186,172),.18,relief=2.)
 if w:q=soil(p);k=sat(.2+.5*q.film);c=mix(c,.4*k,(140,122,86));k=sat(p.crease);c=mix(c,.6*k,(86,74,54))
 return c,sat(r),m,h,s
def slotscrew(p,w):
 c,r,m,h,s=metal(p,w,(158,157,150),'Metal041A',5.,1.6,.36,.05,.4,.2,.8);sl=step(np.abs((-p.x-np.where(p.z>196,-2.,-40.))*.8+(p.z-np.where(p.z>196,211.,180.))*.6),.55,.4)*(p.N[...,1]>.5);c=mix(c,.9*sl,(30,27,22));h=h-.4*sl;m=m*(1-sl)
 if w:q=soil(p);k=sat(p.crease);c=mix(c,.6*k,(70,58,42))
 return c,sat(r),sat(m),h,s
def lever_word(p,c,h):
 im,d,P,f=sheet_im(12,5,60);d.text(P(-.6,0),'LOUD',font=f(2.4),fill=255,anchor='mm');q_=lay(p,im,12,5,p.x-57.4,p.z-195)*(p.N[...,1]<-.6);u=p.x-61.6;v=p.z-195;t=(u<.1)*(u>-1.)*0;k=np.maximum(q_,step(np.abs(p.x-57.4)-(1.1-(v+2.5)*0-np.maximum(v-2.,0)*1.2),.1,-.1)*(v>2.)*(v<2.6)*(p.N[...,1]<-.6));return mix(c,.7*k,(70,66,56)),h+.2*k
_clear=clear
def clear(p,w):
 c,r,m,h,s=_clear(p,w)
 if p.key.split('/')[0]=='lever':c,h=lever_word(p,c,h)
 return c,r,m,h,s
def bar(p,w):
 c,r,m,h,s=black_(p,w,(96,101,104),.45,6.)
 if w:q=soil(p);k=ga(p.x,16)*(p.N[...,1]<0);r=r-.15*k;c=mix(c,.2*k,(140,140,132));k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.5*k,(84,72,52))
 return c,sat(r),m,h,s
def black(p,w):return black_(p,w,(52,54,52),.5,6.)
def plugblue(p,w):
 c,r,m,h,s=plastic(p,w,(34,48,128),.4,relief=3.);im,d,P,f=sheet_im(24,30,40);d.text(P(0,9.4),'TOP',font=f(5.6),fill=255,anchor='mm');q_=lay(p,im,24,30,-p.x,p.z-113.5)*(p.N[...,1]>.6);h=h+.22*q_;c=mix(c,.2*q_,(70,84,160))
 x,z=-p.x,p.z-113.5
 for i,col in enumerate(((150,60,46),(176,140,52),(58,110,66),(40,40,42))):k=ga(x+2.25-1.5*i,.32)*(np.abs(z+6.4)<3.4)*(p.N[...,1]>.6);c=mix(c,.95*k,(176,142,70));m=m+.9*k;r=r-.1*k
 if w:q=soil(p);k=sat(.2+.45*q.film);c=mix(c,.3*k,(116,108,96));r=r+.12*k
 return c,sat(r),sat(m),h,s
def jackgray(p,w):
 "Gray plastic body of the handset jack, as on the photo of the lower edge."
 c,r,m,h,s=mould(p,w,(112,112,100),5.)
 if w:q=soil(p);k=sat(p.crease)*sat(.6+.4*q.film);c=mix(c,.55*k,(62,56,44));k=sat(.15+.45*q.film);c=mix(c,.3*k,(92,84,66));r=r+.12*k
 return c,sat(r),m,h,s
def gold(p,w):return metal(p,w,(196,158,80),'Metal049B',5.,1.,.22,.03,.25,0.,.3)
def inside(p,w):
 "What the openings of the base show: dark space and the colored wires of the set."
 c=np.full((*p.shape,3),(20,19,18),'f');r=np.full(p.shape,.7,'f');h=np.full(p.shape,.3,'f');x,z=-p.x,p.z;f=cl(p,9.,31)
 for i,(x0,sl,b_,col) in enumerate(((-9,.05,1.,(152,46,42)),(-6,.12,.8,(60,120,74)),(-3,-.08,.9,(190,160,62)),(0,.1,1.1,(150,150,148)),(3,-.12,.7,(52,82,150)),(6,.06,.9,(170,60,52)),(8.5,-.05,.8,(62,116,72)),(20,.1,1.,(150,148,146)),(22,-.06,1.1,(60,120,74)),(33,.4,1.,(64,120,76)),(36,.3,1.1,(176,142,60)))):
  u=x-x0-sl*(z-113)-2.2*np.sin((z+i*17)*.09*b_);k=sat(1.15-np.abs(u)/.75);q_=np.sqrt(sat(1-(u/.85)**2));c=mix(c,(k>.15)*1.,np.array(col)*.62);c=c*(1-.55*(k>.15)*(1-q_))[...,None];h=np.maximum(h,.3+.5*q_*(k>.15));r=np.where(k>.15,.42,r)
 return c,sat(r),np.zeros(p.shape,'f'),h,p.slope('Plastic010',4,.4,9)
_b=lambda L:[((x-1240)/3.99,(930-y)/3.99) for x,y in L]
RIBS=[_b(L) for L in([(1200,224),(1105,224),(1074,262),(1086,303),(1132,315),(1143,350),(1143,596),(1084,606),(1072,632),(1088,652),(1122,658),(1130,690),(1132,768),(1084,862)],[(1272,232),(1342,236),(1362,292),(1412,312),(1420,382),(1366,420),(1350,452),(1354,488),(1412,510),(1420,560)],[(1200,655),(1178,640),(1182,604),(1345,604),(1352,630),(1322,740),(1300,752),(1290,680)],[(1132,768),(1345,768),(1398,868)],[(1165,912),(1184,892)])]
RIV=_b([(1270,192),(1425,175),(1370,268),(1105,335),(1105,465),(1370,465),(1318,680),(1415,660),(1100,695),(1090,805),(1398,858)]);DOT=[(x,z,R) for (x,z),R in zip(_b([(1263,47),(1425,233),(1425,353),(1115,407),(1105,535),(1108,573),(1155,147),(1165,730)]),(2.5,1.8,1.8,2.1,3.,2.6,1.7,1.2))]
def pan(p,w):
 "Pressed zinc steel base: stamped ribs, rivets, small holes and ink number."
 c,r,m,h,s=metal(p,w,(168,166,152),'Metal041A',5.,2.,.34,.06,.35,.2,.7);x,z=-p.x,p.z;bk=step(p.N[...,1],.6,.9)*(p.key.split('/')[0]=='base');rib=np.zeros(p.shape,'f')
 for L in RIBS:
  for (x0,z0),(x1,z1) in zip(L,L[1:]):d_=np.array([x1-x0,z1-z0],float);l_=np.hypot(*d_);d_/=l_;u_=np.clip((x-x0)*d_[0]+(z-z0)*d_[1],0,l_);rib=np.maximum(rib,ga(np.hypot(x-x0-u_*d_[0],z-z0-u_*d_[1]),1.7))
 h=h-.45*rib*bk;ho=np.zeros(p.shape,'f')
 for x0,z0,R in DOT:e=np.hypot(x-x0,z-z0);ho=np.maximum(ho,step(e,R+.1,R-.3));h=h-.2*ga(e-R-1.2,.8)*bk
 for x0,z0 in RIV:e=np.hypot(x-x0,z-z0);k=np.sqrt(sat(1-(e/2.4)**2));h=h+.35*k*bk;c=mix(c,.4*ga(e-2.5,.35)*bk,(60,56,48))
 u,v=(x+9.3)*.82+(z-178)*.57,-(x+9.3)*.57+(z-178)*.82;ho=np.maximum(ho,step(np.hypot(np.maximum(np.abs(u)-5,0),v),3.,2.7))
 ho=ho*bk;c=mix(c,.95*ho,(14,13,12));m=m*(1-ho);h=h-.4*ho
 im,d,P,f=sheet_im(60,12,30);d.text(P(0,0),'SUPERPHONE',font=f(4.),fill=255,anchor='mm');q_=lay(p,im,60,12,x-18,z-192)*bk;h=h+.3*q_;c=mix(c,.2*q_,(110,104,82))
 im,d,P,f=sheet_im(40,16,30);d.text(P(0,3.6),'2554BMP',font=f(5.2),fill=255,anchor='mm');d.text(P(0,-3.),'1-PTY',font=f(5.2),fill=255,anchor='mm');q_=lay(p,im,40,16,x-24.5,z-141)*bk;c=mix(c,.75*q_*sat(.7+.5*cl(p,1.,5)),(44,42,40))
 on=step(np.maximum(np.abs(x+45.)-4.4,np.abs(z-129)-24.5),.15,-.15)*bk;im=Image.new('RGB',(49*30,264),(196,196,190));d=ImageDraw.Draw(im)
 for i,t_ in enumerate(('COMPLIES WITH PART 68, FCC RULES','FOR USE ON STANDARD WALL PLATE','RINGER EQUIVALENCE 1.0A')):d.text((30,48+i*80),t_,font=A_(62),fill=(40,70,150),anchor='lm')
 T_=stamp(p,im,49.,8.8,np.clip(z-129+24.5,0,49),np.clip(x*-1-45+4.4,0,8.8));c=c*(1-on[...,None])+T_*on[...,None];m=m*(1-on);r=r*(1-on)+.45*on
 sl=(1-bk)*(p.key.split('/')[0]=='base')*step(np.abs(p.N[...,0]),.6,.8)*(np.abs(-p.y-4.6)<1.7)*np.maximum((np.abs(z-172)<34),(np.abs(z-66)<9));c=mix(c,.93*sl,(16,15,14));m=m*(1-sl);h=h-.3*sl # openings in the rim of the base
 if w:q=soil(p);k=sat(.25+.5*q.film);c=mix(c,.3*k,(130,120,98));m=m*(1-.25*k);r=r+.12*k;k=sat(p.crease);c=mix(c,.5*k,(80,72,56))
 return c,sat(r),sat(m),h,s
def chrome(p,w):
 c,r,m,h,s=metal(p,w,(196,197,196),'Metal049B',4.,1.,.22,.03,.12,0.,.3)
 if w:
  q=soil(p);f2=cl(p,2.,22);C=-p.y-52.6;k=step(spots(p,9,.6,.05),0,.4)*sat(.1+step(C,24,36)+1.*(C<1.5));c=mix(c,.7*k,(108,72,44));m=m*(1-.7*k);r=r+.3*k;k=sat(.05+.32*q.film);c=mix(c,.24*k,(124,114,96));r=r+.10*k;k=sat(p.crease)*.8;c=mix(c,.7*k,(56,49,38));m=m*(1-.6*k)
  k=arcs(p,p.y,p.z-184,52,24,30,12,(3,24),(.08,.3),.2);c=mix(c,.3*k,(108,106,100));r=r+.12*k
 return c,sat(r),sat(m),h,s
def _cordlike(p,w,fine):
 c,r,m,h,s=plastic(p,w,(188,180,160),.46,relief=5.)
 if w:
  q=soil(p);f=cl(p,.8,81);f2=cl(p,2.,22);k=sat(p.crease*1.3)*sat(.6+.4*q.film);c=mix(c,.66*k,(96,84,62));r=r+.12*k;k=sat(.25+.45*q.film+.3*f);c=mix(c,.34*k,(142,126,94));k=(ga(p.z+250,34)+.7*ga(p.z+150,26)*sat(.3+f2))*sat(.5+.4*f);c=mix(c,.38*k,(112,99,76));r=r-.06*k;k=sat(p.crest+.2)*sat(.3+.5*f2);c=mix(c,.2*k,(128,114,88))
 return c,sat(r),m,h,s
def cord(p,w):return _cordlike(p,w,1)
def coil(p,w):return _cordlike(p,w,0)
if __name__=='__main__':run(globals())
